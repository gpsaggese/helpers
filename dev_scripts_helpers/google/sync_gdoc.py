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

The goal is to keep a local copy and a copy on Google Drive: the local file is
uploaded to the Google Doc, and `--accept` and `vimdiff` decide its content.

Workflow for one tab:
- Download the tab with `from_gdoc.py` to `tmp.sync_gdoc.<name>.md`, in the dir
  of the local file
- Print the last modification time of the local file and of the Google Doc
  - Google Drive stores the time of the whole document, not of a single tab
- Stop if the files are identical, ignoring the trailing empty lines
- Otherwise decide the content of the local file, depending on `--accept`
  - `ours`: keep the local file
  - `theirs`: overwrite the local file with the downloaded tab, without asking
    - The uncommitted changes of the local file are lost
  - Not specified: run `vimdiff` with the local file on the left and the
    downloaded tab on the right, to choose what to copy in the local file
    - A local file that doesn't exist is shown as empty, and it is created only
      if you save it in `vimdiff`
- Ask for confirmation and replace the content of the tab with the local file
  using `to_gdoc.py`
  - This happens also when the local file became identical to the tab
  - An empty or missing local file is never uploaded, since it would erase the
    tab
  - Replacing a tab removes its images and comment anchors
  - Nothing is written if the Google Doc changed after the download
- The downloaded file is not deleted

All Tabs (`--tabname _ALL_`):
- --input_file stores all the tabs, where each level 1 heading starts a tab
  with that name, ignoring the case
  - The file doesn't need to exist
  - To be uploaded, it must start with a level 1 heading and the headings must be
    different
  - The headings in fenced code blocks don't start a tab
- Each tab of the Google Doc must start with a level 1 heading equal to its name
  and have no other one
  - The empty tabs are left out
- The tabs are downloaded in the dir `tmp.sync_gdoc.<name>/` next to the local
  file, which is emptied at each run
  - `--download_mode` is passed to `from_gdoc.py`: `all_at_once` (default) makes
    few requests, `one_tab` makes one request for each tab
- The downloaded tabs are joined in `tmp.sync_gdoc.<name>.md`, and the status of
  each tab is printed
- If the files differ, the content of --input_file is decided as for a single
  tab, depending on `--accept`
- Ask for confirmation for each tab to upload:
  - The tabs that differ from the Google Doc before or after deciding the content
  - The tabs only in --input_file, which are created
- The tabs only in the Google Doc are never deleted
- A renamed tab is seen as a new tab plus a tab only in the Google Doc
- All the confirmed tabs are written at the end

No Questions (`--no_confirm`):
- Upload without asking for confirmation
- It requires `--accept`, so `vimdiff` is never run
- All the other checks still apply, e.g., an empty file is not uploaded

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

- Sync all the tabs stored in `document.md`, one for each level 1 heading:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_

- Overwrite the local file with the tabs of the Google Doc and upload them:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --accept theirs

- Upload the local file, without merging the changes of the Google Doc:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --accept ours

- Upload the local file without any question:
> sync_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --accept ours \
    --no_confirm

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
import re
import shlex
import shutil
from typing import Any, Dict, List, Tuple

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


def _read_text(file_name: str) -> str:
    """
    Read a file without the trailing empty lines.

    :param file_name: path to the file
    :return: content of the file, or an empty string if it doesn't exist
    """
    text = ""
    if os.path.exists(file_name):
        text = hio.from_file(file_name).rstrip()
    return text


def _are_files_equal(file_name1: str, file_name2: str) -> bool:
    """
    Check whether two files are equal, ignoring the trailing empty lines.

    A file that doesn't exist is equal to an empty file.
    """
    return _read_text(file_name1) == _read_text(file_name2)


def _get_heading_title(line: str) -> str:
    r"""
    Get the title of a level 1 heading.

    E.g., `# **A\_B**` -> `A_B`

    :param line: line of Markdown
    :return: title without bold and escapes, or an empty string if the line is
        not a level 1 heading
    """
    title = ""
    match = re.match(r"^# +(.*)$", line)
    if match:
        title = match.group(1).replace("**", "")
        # Remove the backslash of the escaped characters.
        title = re.sub(r"\\(.)", r"\1", title).strip()
    return title


def _split_by_tabs(markdown: str) -> List[Tuple[str, str]]:
    """
    Split Markdown storing many tabs, where each level 1 heading starts a tab.

    :param markdown: content of a file
    :return: `(title, text)` of each tab, where the text includes the heading.
        The text before the first heading has an empty title
    """
    sections: List[Tuple[str, List[str]]] = [("", [])]
    is_in_code = False
    for line in markdown.splitlines():
        # A line starting with `#` in a code block is not a heading.
        if line.lstrip().startswith(("```", "~~~")):
            is_in_code = not is_in_code
        title = "" if is_in_code else _get_heading_title(line)
        if title:
            sections.append((title, []))
        sections[-1][1].append(line)
    tabs = [(title, "\n".join(lines).rstrip()) for title, lines in sections]
    tabs = [(title, text) for title, text in tabs if text]
    return tabs


def _read_local_tabs(input_file: str) -> Dict[str, Tuple[str, str]]:
    """
    Read the tabs stored in the local file, checking that they can be uploaded.

    :param input_file: path to the local file, which may not exist
    :return: map from the case-insensitive title to `(title, text)`, in the
        order of the file
    """
    tabs: Dict[str, Tuple[str, str]] = {}
    for title, text in _split_by_tabs(_read_text(input_file)):
        hdbg.dassert_ne(
            title,
            "",
            "'%s' must start with a level 1 heading, since each one is a tab",
            input_file,
        )
        hdbg.dassert_not_in(
            title.casefold(),
            tabs,
            "Two level 1 headings of '%s' have the same title",
            input_file,
        )
        tabs[title.casefold()] = (title, text)
    return tabs


def _read_remote_tabs(tmp_prefix: str) -> Dict[str, Tuple[str, str]]:
    """
    Read the downloaded tabs, checking that they can be stored in a single file.

    :param tmp_prefix: prefix of the downloaded files
    :return: map from the case-insensitive tab name to `(tab_name, text)`, in the
        order of the doc
    """
    tabs: Dict[str, Tuple[str, str]] = {}
    for _, tab_name, file_name in hgodrapi.get_tab_files(tmp_prefix, ".md"):
        key = tab_name.casefold()
        text = _read_text(file_name)
        titles = [title.casefold() for title, _ in _split_by_tabs(text)]
        # An empty tab has no heading.
        hdbg.dassert_in(
            titles,
            [[], [key]],
            "The tab '%s' must start with a level 1 heading equal to its name "
            "and have no other one: see '%s'",
            tab_name,
            file_name,
        )
        hdbg.dassert_not_in(key, tabs, "Two tabs have the same name")
        tabs[key] = (tab_name, text)
    return tabs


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


def _describe_local_file(file_name: str) -> str:
    """
    Describe the last modification of a local file, which may not exist.
    """
    description = "doesn't exist"
    if os.path.exists(file_name):
        description = (
            f"modified {_format_time(_get_modification_time(file_name))}"
        )
    return description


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
    _LOG.info(
        "Last modification:\n- local file: %s\n- Google Doc: modified %s (any tab)",
        _describe_local_file(input_file),
        _format_time(doc_time),
    )
    if os.path.exists(input_file) and doc_time > _get_modification_time(
        input_file
    ):
        _warn_doc_is_newer()


def _report_tabs(
    local_tabs: Dict[str, Tuple[str, str]],
    remote_tabs: Dict[str, Tuple[str, str]],
) -> None:
    """
    Print the status of all the tabs.

    :param local_tabs: map from the case-insensitive title to `(title, text)` of
        the local file
    :param remote_tabs: same as `local_tabs` for the Google Doc
    """
    lines = ["Tabs:"]
    # A renamed tab shows up both as only local and only in the doc.
    for key, (title, text) in {**local_tabs, **remote_tabs}.items():
        if key not in remote_tabs:
            status = "only local"
        elif key not in local_tabs:
            status = "only in the Google Doc"
        elif local_tabs[key][1] == text:
            status = "identical"
        else:
            status = "different"
        lines.append(f"- '{title}': {status}")
    _LOG.info("%s", "\n".join(lines))


def _merge_files(
    local_file: str,
    remote_file: str,
    *,
    accept: str,
    dry_run: bool,
) -> None:
    """
    Decide the content of the local file, depending on `--accept`.

    :param local_file: path to the local file, which may not exist
    :param remote_file: path to the downloaded content of the Google Doc
    :param accept: value of `--accept`: `ours` keeps the local file, `theirs`
        overwrites it with the downloaded one, and empty merges with `vimdiff`
    :param dry_run: only report what would be done
    """
    _LOG.debug(hprint.to_str("local_file remote_file accept dry_run"))
    vimdiff_cmd = f"vimdiff {shlex.quote(local_file)} {shlex.quote(remote_file)}"
    if accept == "theirs":
        if dry_run:
            _LOG.warning(
                "[DRY_RUN] Would copy '%s' to '%s'", remote_file, local_file
            )
        else:
            _LOG.info("Copying '%s' to '%s'", remote_file, local_file)
            shutil.copyfile(remote_file, local_file)
    elif accept == "":
        if dry_run:
            _LOG.warning("[DRY_RUN] Would run:\n> %s", vimdiff_cmd)
        else:
            if not os.path.exists(local_file):
                _LOG.info(
                    "'%s' doesn't exist: `vimdiff` shows it as empty. Save in "
                    "it the content to keep",
                    local_file,
                )
            # `hsystem.system()` captures the output, but vimdiff needs a
            # terminal.
            os.system(vimdiff_cmd)


def _confirm_upload(source: str, *, tab_exists: bool, no_confirm: bool) -> bool:
    """
    Decide whether to upload some content to a tab, asking the user if needed.

    :param source: description of the content to upload
    :param tab_exists: whether the tab is already in the doc
    :param no_confirm: upload without asking
    :return: whether to upload the content
    """
    do_upload = True
    if no_confirm:
        _LOG.info("Uploading %s without asking", source)
    else:
        if tab_exists:
            question = (
                f"Upload {source} and overwrite the Google Doc tab? The images "
                "and the comment anchors of the tab are lost"
            )
        else:
            question = f"Upload {source} to a new Google Doc tab?"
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
    accept: str,
    no_confirm: bool,
    dry_run: bool,
    log_level: str,
) -> None:
    """
    Compare a local file with a tab and, after confirmation, update the tab.

    :param credentials: Google credentials object
    :param input_file: path to the local Markdown file, which may not exist
    :param url: Google Docs URL
    :param tab_name: name of the tab, or empty to use the tab in the URL
    :param accept: value of `--accept`
    :param no_confirm: upload without asking
    :param dry_run: only download and compare
    :param log_level: verbosity of the called scripts
    """
    _LOG.debug(
        hprint.to_str("input_file url tab_name accept no_confirm dry_run")
    )
    doc_id = hgodoapi.extract_doc_id(url)
    # The local file may not exist, but its dir is needed to save it.
    hio.create_enclosing_dir(input_file, incremental=True)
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
        _merge_files(input_file, tmp_file, accept=accept, dry_run=dry_run)
        if dry_run:
            action = "run" if no_confirm else "ask for confirmation and run"
            _LOG.warning("[DRY_RUN] Would %s:\n> %s", action, upload_cmd)
        elif not _read_text(input_file):
            # Uploading it would erase the tab.
            _LOG.warning(
                "'%s' is empty or doesn't exist: nothing to upload", input_file
            )
        elif _confirm_upload(
            f"'{input_file}'", tab_exists=True, no_confirm=no_confirm
        ):
            upload_cmds.append(upload_cmd)
    _upload(credentials, doc_id, doc_time, upload_cmds)


def _confirm_tabs(
    input_file: str,
    url: str,
    upload_prefix: str,
    old_tabs: Dict[str, Tuple[str, str]],
    remote_tabs: Dict[str, Tuple[str, str]],
    log_level: str,
    *,
    no_confirm: bool,
) -> List[str]:
    """
    Ask which tabs of the local file to upload.

    :param input_file: path to the local file storing all the tabs
    :param url: Google Docs URL
    :param upload_prefix: prefix of the files storing the tabs to upload
    :param old_tabs: tabs of the local file before deciding its content
    :param remote_tabs: tabs of the Google Doc
    :param log_level: verbosity of the called scripts
    :param no_confirm: upload without asking
    :return: command lines writing the confirmed tabs
    """
    _LOG.debug(hprint.to_str("input_file url upload_prefix"))
    new_tabs = _read_local_tabs(input_file)
    if not new_tabs:
        _LOG.warning(
            "'%s' is empty or doesn't exist: nothing to upload", input_file
        )
    kept_tabs = [
        tab_name
        for key, (tab_name, _) in remote_tabs.items()
        if key not in new_tabs
    ]
    if kept_tabs:
        _LOG.warning(
            "Not changing the tabs of the Google Doc that are not in '%s': %s",
            input_file,
            kept_tabs,
        )
    upload_cmds = []
    for idx, (key, (title, text)) in enumerate(new_tabs.items()):
        tab_exists = key in remote_tabs
        # An existing tab keeps its name, which can differ in case.
        tab_name, remote_text = remote_tabs.get(key, (title, ""))
        old_text = old_tabs.get(key, ("", ""))[1]
        # Skip the tabs that were equal to the doc and did not change.
        if not tab_exists or not text == old_text == remote_text:
            # `to_gdoc.py` needs a file with only the content of the tab.
            tab_file = hgodrapi.get_tab_file_name(
                upload_prefix, idx, tab_name, ".md"
            )
            hio.to_file(tab_file, text + "\n")
            upload_cmd = _build_cmd(
                "to_gdoc.py",
                url,
                tab_name,
                "--input_file",
                tab_file,
                log_level,
            )
            source = f"the tab '{tab_name}' of '{input_file}'"
            if _confirm_upload(
                source, tab_exists=tab_exists, no_confirm=no_confirm
            ):
                upload_cmds.append(upload_cmd)
    return upload_cmds


def _sync_all_tabs(
    credentials: Any,
    input_file: str,
    url: str,
    *,
    accept: str,
    no_confirm: bool,
    dry_run: bool,
    log_level: str,
    download_mode: str = "all_at_once",
) -> None:
    """
    Compare a local file storing all the tabs with the doc and update the tabs.

    :param credentials: Google credentials object
    :param input_file: path to the local Markdown file, which may not exist
    :param url: Google Docs URL
    :param accept: value of `--accept`
    :param no_confirm: upload without asking
    :param dry_run: only download and compare
    :param log_level: verbosity of the called scripts
    :param download_mode: value of `--download_mode` of `from_gdoc.py`
    """
    _LOG.debug(
        hprint.to_str("input_file url accept no_confirm dry_run download_mode")
    )
    doc_id = hgodoapi.extract_doc_id(url)
    # The local file may not exist, but its dir is needed to save it.
    hio.create_enclosing_dir(input_file, incremental=True)
    # Start from an empty dir, so that a previous run does not leave the files
    # of tabs that were removed or renamed.
    tmp_prefix = _get_tmp_prefix(input_file)
    tmp_dir = os.path.dirname(tmp_prefix)
    hio.create_dir(tmp_dir, incremental=False)
    # Get the time before downloading, so that any later change is detected.
    doc_time = hgodrapi.get_google_file_modified_time(credentials, doc_id)
    download_cmd = _build_cmd(
        "from_gdoc.py", url, _ALL_TABS, "--output_file", tmp_prefix, log_level
    )
    download_cmd += f" --download_mode {download_mode}"
    hsystem.system(download_cmd, suppress_output=False)
    # Join the tabs in a single file, to compare it with the local one.
    remote_tabs = _read_remote_tabs(tmp_prefix)
    tmp_file = _get_tmp_file_name(input_file)
    remote_text = "\n\n".join(text for _, text in remote_tabs.values() if text)
    hio.to_file(tmp_file, remote_text + "\n")
    _report_modification_times(input_file, doc_time)
    # Compare and, if needed, merge and upload.
    upload_cmds: List[str] = []
    if _are_files_equal(input_file, tmp_file):
        _LOG.info("The files are identical: nothing to update")
    else:
        # Read the tabs before the merge, which can make them equal to the doc.
        old_tabs = {
            title.casefold(): (title, text)
            for title, text in _split_by_tabs(_read_text(input_file))
            if title
        }
        _report_tabs(old_tabs, remote_tabs)
        _merge_files(input_file, tmp_file, accept=accept, dry_run=dry_run)
        if dry_run:
            action = "upload" if no_confirm else "ask for confirmation to upload"
            _LOG.warning(
                "[DRY_RUN] Would %s the tabs of '%s'", action, input_file
            )
        else:
            upload_prefix = os.path.join(tmp_dir, "to_upload.md")
            upload_cmds = _confirm_tabs(
                input_file,
                url,
                upload_prefix,
                old_tabs,
                remote_tabs,
                log_level,
                no_confirm=no_confirm,
            )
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
        help="Path to the local Markdown file (with `--tabname %s`, it stores "
        "all the tabs, one for each level 1 heading)" % _ALL_TABS,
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
        "--download_mode",
        action="store",
        choices=["all_at_once", "one_tab"],
        default="all_at_once",
        help="With `--tabname %s`, how `from_gdoc.py` downloads the tabs"
        % _ALL_TABS,
    )
    parser.add_argument(
        "--accept",
        action="store",
        choices=["ours", "theirs"],
        default="",
        help="Content to upload: `ours` keeps the local file, `theirs` "
        "overwrites it with the content of the Google Doc. By default choose "
        "what to copy in the local file with `vimdiff`",
    )
    parser.add_argument(
        "--no_confirm",
        action="store_true",
        help="Upload without asking for confirmation. It requires `--accept`, "
        "so `vimdiff` is not run",
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Download and compare, without running vimdiff or changing the "
        "local file and the Google Doc",
    )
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
        _ALL_TABS,
    )
    if args.no_confirm:
        # Without `--accept`, the content is decided by the user in `vimdiff`.
        hdbg.dassert_ne(
            args.accept,
            "",
            "--no_confirm requires --accept, since `vimdiff` is not run",
        )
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
            accept=args.accept,
            no_confirm=args.no_confirm,
            dry_run=args.dry_run,
            log_level=args.log_level,
            download_mode=args.download_mode,
        )
    else:
        _sync_tab(
            credentials,
            args.input_file,
            args.url,
            args.tabname,
            accept=args.accept,
            no_confirm=args.no_confirm,
            dry_run=args.dry_run,
            log_level=args.log_level,
        )


if __name__ == "__main__":
    _main(_parse())
