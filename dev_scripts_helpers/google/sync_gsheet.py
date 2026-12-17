#!/usr/bin/env -S uv run

# /// script
# dependencies = [
#   "google-api-python-client",
#   "google-auth",
#   "gspread",
#   "pandas",
#   "requests",
#   "tqdm",
# ]
# ///

r"""
Compare local CSV files with the tabs of a Google Sheet and update the tabs.

The goal is to keep a local copy and a copy on Google Drive: the local files are
uploaded to the Google Sheet, and `--accept` and `vimdiff` decide their content.

One Tab (`--tabname <name>` or `--use_gid`):
- --input_file is the CSV file storing the tab

All Tabs (`--tabname _ALL_`):
- --input_file is the prefix of the files
  `<input_file without .csv>.<ID>.<tab_name>.csv`, one for each tab, as in
  `from_gsheet.py`
- The files and the tabs are matched by tab name, ignoring the case
  - `<ID>` only gives the order in which the new tabs are added
- A tab only in the Google Sheet gets a new local file, unless `--accept ours`
- The tabs only in the Google Sheet are never deleted
- A renamed tab is seen as a new tab plus a tab only in the Google Sheet

Phases (`--action`, which can be repeated; by default all of them run):
- `download`: download the tabs
- `compare`: decide the content of the local files
- `upload`: upload the local files to the tabs
- The phases always run in this order
- `compare` and `upload` without `download` use the tabs of the last download

Workflow:
- Download all the tabs with `from_gsheet.py` to the dir
  `tmp.sync_gsheet.<name>/` next to the local files, which is emptied at each
  download
- Print the status of each tab and the last modification times
  - Google Drive stores the time of the whole Google Sheet, not of a single tab
- Skip the tabs that are identical, ignoring the trailing empty lines
- Otherwise decide the content of the local file, depending on `--accept`
  - `ours`: keep the local file
  - `theirs`: overwrite the local file with the downloaded tab, without asking
    - The uncommitted changes of the local file are lost
    - Nothing is written to the Google Sheet
    - The files of the tabs that are not in the Google Sheet are not deleted
  - Not specified: run `vimdiff` with the local file on the left and the
    downloaded tab, read-only, on the right, to choose what to copy in the local
    file
    - A local file that doesn't exist is shown as empty, and it is created only
      if you save it in `vimdiff`
- Ask for confirmation and replace the content of the tab with the local file
  using `to_gsheet.py`
  - Only if the local file is different from the downloaded tab, since writing a
    tab removes its formulas
  - An empty or missing local file is never uploaded, since it would erase the
    tab
  - Nothing is written if the Google Sheet changed after the download, also
    when the download was done by a previous run
- The downloaded files are not deleted

No Questions (`--no_confirm`):
- Upload without asking for confirmation
- With the `compare` phase it requires `--accept`, so `vimdiff` is never run
- All the other checks still apply, e.g., an empty file is not uploaded

Requirements:
- The same of `to_gsheet.py`
- To sync one tab, the tab must already exist: create it the first time with
  `to_gsheet.py`

# Usage Example

- Sync a file with a tab selected by name:
> sync_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
    --tabname "My Tab"

- Sync a file with the tab in the URL:
> sync_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/ABC123/edit?gid=0#gid=0" \
    --use_gid

- Sync all the tabs stored in `data.<ID>.<tab_name>.csv`:
> sync_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
    --tabname _ALL_

- Overwrite the local files with the tabs of the Google Sheet:
> sync_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
    --tabname _ALL_ \
    --accept theirs

- Upload the local files, without merging the changes of the Google Sheet:
> sync_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
    --tabname _ALL_ \
    --accept ours

- Only report the differences:
> sync_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
    --tabname _ALL_ \
    --dry_run

- Run one phase at a time:
> sync_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/ABC123/edit" \
    --tabname _ALL_ \
    --action download
> sync_gsheet.py ... --action compare
> sync_gsheet.py ... --action upload

Import as:

import dev_scripts_helpers.google.sync_gsheet as dshgosygs
"""

import argparse
import logging
import shlex
from typing import Any, List

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem

import dev_scripts_helpers.google.sync_utils as dshgosyut

_LOG = logging.getLogger(__name__)

_DOC_TYPE = dshgosyut.DocType(
    name="Google Sheet",
    script_name="sync_gsheet",
    upload_script_name="to_gsheet.py",
    ext=".csv",
    time_file_name="sheet_time.txt",
    overwrite_warning="The formulas of the tab are lost",
)


# #############################################################################
# Helper functions
# #############################################################################


def _build_cmd(
    script_name: str,
    url: str,
    file_opt: str,
    file_name: str,
    google_auth: str,
    log_level: str,
) -> str:
    """
    Build the command line to run `from_gsheet.py` or `to_gsheet.py`.

    :param script_name: name of the script
    :param url: Google Sheets URL
    :param file_opt: option selecting the local files, e.g., `--input_file`
    :param file_name: prefix of the local files
    :param google_auth: value of `--google_auth`
    :param log_level: verbosity of the called script
    :return: command line
    """
    _LOG.debug(hprint.to_str("script_name url file_opt file_name"))
    cmd = [
        shlex.quote(hgit.find_file_in_git_tree(script_name)),
        f"--url {shlex.quote(url)}",
        f"--tabname {dshgosyut.ALL_TABS}",
        f"{file_opt} {shlex.quote(file_name)}",
        "--overwrite",
        f"--google_auth {google_auth}",
        f"-v {log_level}",
    ]
    cmd = " ".join(cmd)
    return cmd


# #############################################################################
# Sync
# #############################################################################


def _sync(
    credentials: Any,
    input_file: str,
    url: str,
    tab_name: str,
    *,
    actions: List[str],
    accept: str,
    no_confirm: bool,
    dry_run: bool,
    google_auth: str,
    log_level: str,
) -> None:
    """
    Compare the local files with the tabs and, after confirmation, update them.

    See `sync_utils.sync()`.

    :param url: Google Sheets URL
    :param google_auth: value of `--google_auth`
    :param log_level: verbosity of the called scripts
    """
    _LOG.debug(hprint.to_str("url google_auth log_level"))

    def _run(script_name: str, file_opt: str, file_name: str) -> None:
        cmd = _build_cmd(
            script_name, url, file_opt, file_name, google_auth, log_level
        )
        hsystem.system(cmd, suppress_output=False)

    dshgosyut.sync(
        _DOC_TYPE,
        credentials,
        input_file,
        hgodrapi._extract_file_id_from_url(url),
        tab_name,
        lambda prefix: _run("from_gsheet.py", "--output_file", prefix),
        lambda prefix: _run("to_gsheet.py", "--input_file", prefix),
        actions=actions,
        accept=accept,
        no_confirm=no_confirm,
        dry_run=dry_run,
    )


# #############################################################################
# Script
# #############################################################################


def _parse() -> argparse.ArgumentParser:
    """
    Parse command-line arguments.
    """
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    parser.add_argument(
        "-i",
        "--input_file",
        action="store",
        required=True,
        help="Path to the local CSV file (with `--tabname %s`, the prefix of "
        "the CSV files, one for each tab)" % dshgosyut.ALL_TABS,
    )
    parser.add_argument(
        "--url",
        action="store",
        required=True,
        help="URL of the Google Sheets document",
    )
    tab_group = parser.add_mutually_exclusive_group(required=True)
    tab_group.add_argument(
        "--tabname",
        action="store",
        default="",
        help="Name of the tab to sync, or `%s` to sync all the tabs"
        % dshgosyut.ALL_TABS,
    )
    tab_group.add_argument(
        "--use_gid",
        action="store_true",
        help="Sync the tab with the gid in the URL",
    )
    dshgosyut.add_sync_args(parser, _DOC_TYPE)
    hgodrapi.add_google_auth_arg(parser)
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    """
    Execute the script workflow.
    """
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    hgodrapi.parse_google_auth_arg(args)
    # Check the options.
    hdbg.dassert_file_extension(args.input_file, "csv")
    actions = dshgosyut.parse_sync_args(args)
    gid = ""
    if args.use_gid:
        gid = hgodrapi._extract_gid_from_url(args.url)
        hdbg.dassert_is_not(gid, None, "--use_gid requires a --url with a gid")
    else:
        hdbg.dassert_ne(args.tabname, "", "--tabname can't be empty")
    credentials = hgodrapi.get_credentials()
    tab_name = args.tabname
    if args.use_gid:
        file_id = hgodrapi._extract_file_id_from_url(args.url)
        tab_name = hgodrapi.get_tab_name_from_gid(
            file_id, gid, credentials=credentials
        )
    _sync(
        credentials,
        args.input_file,
        args.url,
        tab_name,
        actions=actions,
        accept=args.accept,
        no_confirm=args.no_confirm,
        dry_run=args.dry_run,
        google_auth=args.google_auth,
        log_level=args.log_level,
    )


if __name__ == "__main__":
    _main(_parse())
