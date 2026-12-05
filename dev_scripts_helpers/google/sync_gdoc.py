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

Workflow for one tab:
- Download the tab with `from_gdoc.py` to `tmp.sync_gdoc.<name>.md`, in the dir
  of the local file
- Print the last modification time of the local file and of the Google Doc
  - Google Drive stores the time of the whole document, not of a single tab
- Stop if the files are identical, ignoring the trailing empty lines
- Otherwise run `vimdiff` with the local file on the left and the downloaded
  tab on the right
  - Only the changes to the local file are uploaded
- If the files still differ, ask for confirmation and replace the content of the
  tab with the local file using `to_gdoc.py`
  - Replacing a tab removes its images and comment anchors
  - Nothing is written if the Google Doc changed after the download
- The downloaded file is not deleted

All Tabs (`--tabname _ALL_`):
- --input_file is the prefix of the local files, one for each tab, named
  `<input_file without .md>.<ID>.<tab_name>.md`
  - Create them the first time with `from_gdoc.py --tabname _ALL_`
- The tabs are downloaded in the dir `tmp.sync_gdoc.<name>/` next to the local
  files, which is emptied at each run
- The tabs are matched by name, and the status of each one is printed
- For each different tab, run `vimdiff` and ask for confirmation
- For each tab with only a local file, ask for confirmation to create it
- The tabs only in the Google Doc are reported and not changed
- A renamed tab is seen as a new tab plus a tab only in the Google Doc
- All the confirmed tabs are written at the end

Requirements:
- The same of `to_gdoc.py`
- To sync one tab, the tab must already exist: create it the first time with
  `to_gdoc.py`
- Selecting the tabs by name, including `_ALL_`, requires the Google Docs API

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

- Sync all the tabs with `document.<ID>.<tab_name>.md`:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_

- Only report the differences:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit?tab=t.abc123" \
    --use_tab_id \
    --dry_run

Import as:

import dev_scripts_helpers.google.sync_gdoc as dshgosygd
"""

import argparse
import datetime
import logging
import os
import shlex
from typing import Any, Dict, List

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hgoogle_docs_api as hgodoapi
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hio as hio
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)

# Value of `--tabname` to sync all the tabs.
_ALL_TABS = "_ALL_"


# #############################################################################
# Helper functions
# #############################################################################


def _get_tmp_file_name(input_file: str) -> str:
    """
    Get the name of the file storing the downloaded tab.

    E.g., `docs/a.md` -> `docs/tmp.sync_gdoc.a.md`

    :param input_file: path to the local file
    :return: path in the same dir of the local file
    """
    dir_name, base_name = os.path.split(input_file)
    tmp_file = os.path.join(dir_name, f"tmp.sync_gdoc.{base_name}")
    return tmp_file


def _build_cmd(
    script_name: str,
    url: str,
    tab_name: str,
    file_opt: str,
    file_name: str,
    log_level: str,
) -> str:
    """
    Build the command line to run `from_gdoc.py` or `to_gdoc.py`.

    :param script_name: name of the script
    :param url: Google Docs URL
    :param tab_name: name of the tab, or empty to use the tab in the URL
    :param file_opt: option selecting the local file, e.g., `--input_file`
    :param file_name: path to the local file
    :param log_level: verbosity of the called script
    :return: command line
    """
    _LOG.debug(hprint.to_str("script_name url tab_name file_opt file_name"))
    cmd = [
        shlex.quote(hgit.find_file_in_git_tree(script_name)),
        f"--url {shlex.quote(url)}",
        f"--tabname {shlex.quote(tab_name)}" if tab_name else "--use_tab_id",
        f"{file_opt} {shlex.quote(file_name)}",
        "--overwrite",
        f"-v {log_level}",
    ]
    cmd = " ".join(cmd)
    return cmd


def _get_tmp_prefix(input_file: str) -> str:
    """
    Get the prefix of the files storing all the downloaded tabs.

    E.g., `docs/a.md` -> `docs/tmp.sync_gdoc.a/a.md`

    :param input_file: prefix of the local files
    :return: prefix in a dir next to the local files
    """
    dir_name, base_name = os.path.split(input_file)
    stem = os.path.splitext(base_name)[0]
    tmp_prefix = os.path.join(dir_name, f"tmp.sync_gdoc.{stem}", base_name)
    return tmp_prefix


def _get_tab_name_to_file(input_file: str) -> Dict[str, str]:
    """
    Find the files `<input_file without .md>.<ID>.<tab_name>.md`.

    :param input_file: prefix of the files
    :return: map from the tab name to its file, in the order of the tabs
    """
    tab_files = hgodrapi.get_tab_files(input_file, ".md")
    return {tab_name: file_name for _, tab_name, file_name in tab_files}


def _are_files_equal(file_name1: str, file_name2: str) -> bool:
    """
    Check whether two files are equal, ignoring the trailing empty lines.
    """
    text1 = hio.from_file(file_name1).rstrip()
    text2 = hio.from_file(file_name2).rstrip()
    return text1 == text2


def _format_time(time: datetime.datetime) -> str:
    """
    Format a time in the local time zone.
    """
    return time.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")


def _get_modification_time(file_name: str) -> datetime.datetime:
    """
    Get the last modification time of a local file, with time zone.
    """
    return datetime.datetime.fromtimestamp(
        os.path.getmtime(file_name), tz=datetime.UTC
    )


def _warn_doc_is_newer() -> None:
    """
    Warn that uploading can remove changes made in the Google Doc.
    """
    _LOG.warning(
        "The Google Doc is newer than the local file: uploading can lose "
        "changes made in the Google Doc"
    )


def _report_modification_times(
    input_file: str, doc_time: datetime.datetime
) -> None:
    """
    Print the last modification time of the local file and of the Google Doc.

    :param input_file: path to the local file
    :param doc_time: modification time of the Google Doc, with time zone
    """
    local_time = _get_modification_time(input_file)
    _LOG.info(
        "Last modification:\n- local file: %s\n- Google Doc: %s (any tab)",
        _format_time(local_time),
        _format_time(doc_time),
    )
    if doc_time > local_time:
        _warn_doc_is_newer()


def _report_tabs(
    local_files: Dict[str, str],
    remote_files: Dict[str, str],
    doc_time: datetime.datetime,
) -> List[str]:
    """
    Print the status and the modification time of all the tabs.

    :param local_files: map from the tab name to the local file
    :param remote_files: map from the tab name to the downloaded file
    :param doc_time: modification time of the Google Doc, with time zone
    :return: names of the local tabs that differ from the doc or are not in it
    """
    lines = [f"Google Doc modified (any tab): {_format_time(doc_time)}"]
    changed_tabs = []
    is_doc_newer = False
    for tab_name, local_file in local_files.items():
        local_time = _get_modification_time(local_file)
        if tab_name not in remote_files:
            status = "only local"
        elif _are_files_equal(local_file, remote_files[tab_name]):
            status = "identical"
        else:
            status = "different"
            is_doc_newer = is_doc_newer or doc_time > local_time
        if status != "identical":
            changed_tabs.append(tab_name)
        lines.append(
            f"- '{tab_name}': {status}, local file modified "
            f"{_format_time(local_time)}"
        )
    # A renamed tab shows up both as only local and only in the doc.
    for tab_name, remote_file in remote_files.items():
        if tab_name not in local_files:
            lines.append(
                f"- '{tab_name}': only in the Google Doc (not changed), "
                f"downloaded to '{remote_file}'"
            )
    _LOG.info("%s", "\n".join(lines))
    if is_doc_newer:
        _warn_doc_is_newer()
    return changed_tabs


def _merge_and_confirm(
    local_file: str,
    remote_file: str,
    upload_cmd: str,
    *,
    dry_run: bool,
) -> bool:
    """
    Show the differences of a tab with `vimdiff` and ask whether to upload it.

    :param local_file: path to the local file
    :param remote_file: path to the downloaded tab, or empty if the tab is not
        in the doc
    :param upload_cmd: command line writing the local file to the tab
    :param dry_run: only report what would be done
    :return: whether the tab must be uploaded
    """
    _LOG.debug(hprint.to_str("local_file remote_file dry_run"))
    do_upload = False
    vimdiff_cmd = f"vimdiff {shlex.quote(local_file)} {shlex.quote(remote_file)}"
    if dry_run:
        if remote_file:
            _LOG.warning("[DRY_RUN] Would run:\n> %s", vimdiff_cmd)
        _LOG.warning(
            "[DRY_RUN] Would ask for confirmation and run:\n> %s", upload_cmd
        )
    else:
        if remote_file:
            # `hsystem.system()` captures the output, but vimdiff needs a
            # terminal.
            os.system(vimdiff_cmd)
        # The user can merge all the changes of the tab into the local file.
        if remote_file and _are_files_equal(local_file, remote_file):
            _LOG.info("The files are now identical: nothing to update")
        else:
            if remote_file:
                question = (
                    "Replace the content of the Google Doc tab with "
                    f"'{local_file}'? The images and the comment anchors of "
                    "the tab are lost"
                )
            else:
                question = f"Create a new Google Doc tab from '{local_file}'?"
            do_upload = hsystem.query_yes_no(question, abort_on_no=False)
    return do_upload


def _upload(
    credentials: Any,
    doc_id: str,
    doc_time: datetime.datetime,
    upload_cmds: List[str],
) -> None:
    """
    Write the confirmed tabs, if the doc did not change after the download.

    All the tabs are written after a single check, since each write changes the
    modification time of the doc.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param doc_time: modification time of the document before the download
    :param upload_cmds: command lines writing the tabs
    """
    if upload_cmds:
        # The user can take a long time, so check for changes of other people.
        new_doc_time = hgodrapi.get_google_file_modified_time(
            credentials, doc_id
        )
        hdbg.dassert_eq(
            new_doc_time,
            doc_time,
            "The Google Doc changed after the download: run the script again",
        )
        for upload_cmd in upload_cmds:
            hsystem.system(upload_cmd, suppress_output=False)
    else:
        _LOG.info("The Google Doc was not changed")


# #############################################################################
# Sync
# #############################################################################


def _sync_tab(
    credentials: Any,
    input_file: str,
    url: str,
    tab_name: str,
    *,
    dry_run: bool,
    log_level: str,
) -> None:
    """
    Compare a local file with a tab and, after confirmation, update the tab.

    :param credentials: Google credentials object
    :param input_file: path to the local Markdown file
    :param url: Google Docs URL
    :param tab_name: name of the tab, or empty to use the tab in the URL
    :param dry_run: only download and compare
    :param log_level: verbosity of the called scripts
    """
    _LOG.debug(hprint.to_str("input_file url tab_name dry_run"))
    doc_id = hgodoapi.extract_doc_id(url)
    tmp_file = _get_tmp_file_name(input_file)
    # Get the time before downloading, so that any later change is detected.
    doc_time = hgodrapi.get_google_file_modified_time(credentials, doc_id)
    download_cmd = _build_cmd(
        "from_gdoc.py", url, tab_name, "--output_file", tmp_file, log_level
    )
    hsystem.system(download_cmd, suppress_output=False)
    _report_modification_times(input_file, doc_time)
    # Compare and, if needed, merge and upload.
    upload_cmds = []
    if _are_files_equal(input_file, tmp_file):
        _LOG.info("The files are identical: nothing to update")
    else:
        _LOG.info("The files are different: '%s' and '%s'", input_file, tmp_file)
        upload_cmd = _build_cmd(
            "to_gdoc.py", url, tab_name, "--input_file", input_file, log_level
        )
        if _merge_and_confirm(input_file, tmp_file, upload_cmd, dry_run=dry_run):
            upload_cmds.append(upload_cmd)
    _upload(credentials, doc_id, doc_time, upload_cmds)


def _sync_all_tabs(
    credentials: Any,
    input_file: str,
    url: str,
    *,
    dry_run: bool,
    log_level: str,
) -> None:
    """
    Compare the local files of the tabs with the doc and update the tabs.

    :param credentials: Google credentials object
    :param input_file: prefix of the local files of the tabs
    :param url: Google Docs URL
    :param dry_run: only download and compare
    :param log_level: verbosity of the called scripts
    """
    _LOG.debug(hprint.to_str("input_file url dry_run"))
    doc_id = hgodoapi.extract_doc_id(url)
    # Fail before downloading if there are no local files.
    local_files = _get_tab_name_to_file(input_file)
    # Start from an empty dir, so that a previous run does not leave the files
    # of tabs that were removed or renamed.
    tmp_prefix = _get_tmp_prefix(input_file)
    hio.create_dir(os.path.dirname(tmp_prefix), incremental=False)
    # Get the time before downloading, so that any later change is detected.
    doc_time = hgodrapi.get_google_file_modified_time(credentials, doc_id)
    download_cmd = _build_cmd(
        "from_gdoc.py", url, _ALL_TABS, "--output_file", tmp_prefix, log_level
    )
    hsystem.system(download_cmd, suppress_output=False)
    remote_files = _get_tab_name_to_file(tmp_prefix)
    changed_tabs = _report_tabs(local_files, remote_files, doc_time)
    # Ask about all the tabs before writing any of them.
    upload_cmds = []
    for tab_name in changed_tabs:
        local_file = local_files[tab_name]
        upload_cmd = _build_cmd(
            "to_gdoc.py", url, tab_name, "--input_file", local_file, log_level
        )
        remote_file = remote_files.get(tab_name, "")
        if _merge_and_confirm(
            local_file, remote_file, upload_cmd, dry_run=dry_run
        ):
            upload_cmds.append(upload_cmd)
    _upload(credentials, doc_id, doc_time, upload_cmds)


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
        help="Path to the local Markdown file (with `--tabname %s`, the "
        "prefix of the files of the tabs)" % _ALL_TABS,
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
        help="Name of the tab to sync, or `%s` to sync all the tabs" % _ALL_TABS,
    )
    tab_group.add_argument(
        "--use_tab_id",
        action="store_true",
        help="Sync the tab in the URL",
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Download and compare, without running vimdiff or changing the "
        "Google Doc",
    )
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    """
    Execute the script workflow.
    """
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    # Check the options.
    hdbg.dassert_file_extension(args.input_file, "md")
    hdbg.dassert_ne(
        args.tabname,
        "_WHOLE_",
        "The whole doc can't be uploaded: use --tabname %s",
        _ALL_TABS,
    )
    if args.tabname != _ALL_TABS:
        hdbg.dassert_file_exists(args.input_file)
    if args.use_tab_id:
        hdbg.dassert_ne(
            hgodoapi.extract_tab_id(args.url),
            "",
            "--use_tab_id requires a --url with a tab",
        )
    else:
        hdbg.dassert_ne(args.tabname, "", "--tabname can't be empty")
    credentials = hgodrapi.get_credentials()
    if args.tabname == _ALL_TABS:
        _sync_all_tabs(
            credentials,
            args.input_file,
            args.url,
            dry_run=args.dry_run,
            log_level=args.log_level,
        )
    else:
        _sync_tab(
            credentials,
            args.input_file,
            args.url,
            args.tabname,
            dry_run=args.dry_run,
            log_level=args.log_level,
        )


if __name__ == "__main__":
    _main(_parse())
