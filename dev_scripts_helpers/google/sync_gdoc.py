#!/usr/bin/env -S uv run

# /// script
# dependencies = [
#   "google-api-python-client",
#   "google-auth",
#   "gspread",
#   "markdown-it-py",
#   "pandas",
#   "requests",
#   "tqdm",
# ]
# ///

r"""
Compare local Markdown files with the tabs of a Google Doc and update the tabs.

The goal is to keep a local copy and a copy on Google Drive: the local files are
uploaded to the Google Doc, and `--accept` and `vimdiff` decide their content.

One Tab (`--tabname <name>` or `--use_tab_id`):
- --input_file is the Markdown file storing the tab

All Tabs (`--tabname _ALL_`):
- --input_file is the prefix of the files
  `<input_file without .md>.<ID>.<tab_name>.md`, one for each tab, as in
  `from_gdoc.py`
- The files and the tabs are matched by tab name, ignoring the case
  - `<ID>` only gives the order in which the new tabs are added
- A tab only in the Google Doc gets a new local file, unless `--accept ours`
- The tabs only in the Google Doc are never deleted
- A renamed tab is seen as a new tab plus a tab only in the Google Doc

Phases (`--action`, which can be repeated; by default all of them run):
- `download`: download the tabs
- `compare`: decide the content of the local files
- `upload`: upload the local files to the tabs
- The phases always run in this order
- `compare` and `upload` without `download` use the tabs of the last download

Workflow:
- Download all the tabs with `from_gdoc.py` to the dir `tmp.sync_gdoc.<name>/`
  next to the local files, which is emptied at each download
  - `--download_mode` is passed to `from_gdoc.py`: `all_at_once` (default) makes
    few requests, `one_tab` makes one request for each tab
- Print the status of each tab and the last modification times
  - Google Drive stores the time of the whole document, not of a single tab
- Skip the tabs that are identical, ignoring the trailing empty lines
- Otherwise decide the content of the local file, depending on `--accept`
  - `ours`: keep the local file
  - `theirs`: overwrite the local file with the downloaded tab, without asking
    - The uncommitted changes of the local file are lost
    - Nothing is written to the Google Doc
    - The files of the tabs that are not in the Google Doc are not deleted
  - Not specified: run `vimdiff` with the local file on the left and the
    downloaded tab, read-only, on the right, to choose what to copy in the local
    file
    - A local file that doesn't exist is shown as empty, and it is created only
      if you save it in `vimdiff`
- Ask for confirmation and replace the content of the tab with the local file
  using `to_gdoc.py`
  - Only if the local file is different from the downloaded tab, since writing a
    tab removes its images and comment anchors
  - An empty or missing local file is never uploaded, since it would erase the
    tab
  - Nothing is written if the Google Doc changed after the download, also when
    the download was done by a previous run
- The downloaded files are not deleted

No Questions (`--no_confirm`):
- Upload without asking for confirmation
- With the `compare` phase it requires `--accept`, so `vimdiff` is never run
- All the other checks still apply, e.g., an empty file is not uploaded

Requirements:
- The same of `to_gdoc.py`, including the Google Docs API
- To sync one tab, the tab must already exist: create it the first time with
  `to_gdoc.py`

# Usage Example

- Sync a file with a tab selected by name:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname "My Tab"

- Sync a file with the tab in the URL:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit?tab=t.abc123" \
    --use_tab_id

- Sync all the tabs stored in `document.<ID>.<tab_name>.md`:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_

- Overwrite the local files with the tabs of the Google Doc:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --accept theirs

- Upload the local files, without merging the changes of the Google Doc:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --accept ours

- Only report the differences:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --dry_run

- Run one phase at a time:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --action download
> sync_gdoc.py ... --action compare
> sync_gdoc.py ... --action upload

Import as:

import dev_scripts_helpers.google.sync_gdoc as dshgosygd
"""

import argparse
import logging
import shlex
from typing import Any, List

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hgoogle_docs_api as hgodoapi
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem

import dev_scripts_helpers.google.sync_utils as dshgosyut

_LOG = logging.getLogger(__name__)

_DOC_TYPE = dshgosyut.DocType(
    name="Google Doc",
    script_name="sync_gdoc",
    upload_script_name="to_gdoc.py",
    ext=".md",
    time_file_name="doc_time.txt",
    overwrite_warning="The images and the comment anchors of the tab are lost",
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
    Build the command line to run `from_gdoc.py` or `to_gdoc.py`.

    :param script_name: name of the script
    :param url: Google Docs URL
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


def _get_tab_name(credentials: Any, url: str) -> str:
    """
    Get the name of the tab in a Google Docs URL.

    :param credentials: Google credentials object
    :param url: Google Docs URL with a tab
    :return: name of the tab
    """
    doc_id = hgodoapi.extract_doc_id(url)
    tab_id = hgodoapi.extract_tab_id(url)
    tab_names = [
        tab.title
        for tab in hgodoapi.get_tabs(credentials, doc_id)
        if tab.tab_id == tab_id
    ]
    hdbg.dassert_eq(len(tab_names), 1, "Can't find tab '%s'", tab_id)
    return tab_names[0]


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
    download_mode: str = "all_at_once",
) -> None:
    """
    Compare the local files with the tabs and, after confirmation, update them.

    See `sync_utils.sync()`.

    :param url: Google Docs URL
    :param google_auth: value of `--google_auth`
    :param log_level: verbosity of the called scripts
    :param download_mode: value of `--download_mode` of `from_gdoc.py`
    """
    _LOG.debug(hprint.to_str("url google_auth log_level download_mode"))

    def _run(
        script_name: str, file_opt: str, file_name: str, extra_opts: str
    ) -> None:
        cmd = _build_cmd(
            script_name, url, file_opt, file_name, google_auth, log_level
        )
        hsystem.system(cmd + extra_opts, suppress_output=False)

    dshgosyut.sync(
        _DOC_TYPE,
        credentials,
        input_file,
        hgodoapi.extract_doc_id(url),
        tab_name,
        lambda prefix: _run(
            "from_gdoc.py",
            "--output_file",
            prefix,
            f" --download_mode {download_mode}",
        ),
        lambda prefix: _run("to_gdoc.py", "--input_file", prefix, ""),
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
        help="Path to the local Markdown file (with `--tabname %s`, the prefix "
        "of the Markdown files, one for each tab)" % dshgosyut.ALL_TABS,
    )
    parser.add_argument(
        "--url",
        action="store",
        required=True,
        help="URL of the Google Docs document",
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
        "--use_tab_id",
        action="store_true",
        help="Sync the tab in the URL",
    )
    parser.add_argument(
        "--download_mode",
        action="store",
        choices=["all_at_once", "one_tab"],
        default="all_at_once",
        help="How `from_gdoc.py` downloads the tabs",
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
    hdbg.dassert_file_extension(args.input_file, "md")
    hdbg.dassert_ne(
        args.tabname,
        "_WHOLE_",
        "The whole doc can't be uploaded: use --tabname %s",
        dshgosyut.ALL_TABS,
    )
    actions = dshgosyut.parse_sync_args(args)
    if args.use_tab_id:
        hdbg.dassert_ne(
            hgodoapi.extract_tab_id(args.url),
            "",
            "--use_tab_id requires a --url with a tab",
        )
    else:
        hdbg.dassert_ne(args.tabname, "", "--tabname can't be empty")
    credentials = hgodrapi.get_credentials()
    tab_name = args.tabname
    if args.use_tab_id:
        tab_name = _get_tab_name(credentials, args.url)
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
        download_mode=args.download_mode,
    )


if __name__ == "__main__":
    _main(_parse())
