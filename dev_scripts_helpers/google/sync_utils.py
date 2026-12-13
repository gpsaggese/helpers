"""
Sync local files with the tabs of a Google document, one file for each tab.

It is the common part of `sync_gsheet.py` and `sync_gdoc.py`, whose docstrings
describe the workflow.

Import as:

import dev_scripts_helpers.google.sync_utils as dshgosyut
"""

import argparse
import dataclasses
import datetime
import logging
import os
import shlex
import shutil
from typing import Any, Callable, List, Tuple

import helpers.hdbg as hdbg
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)

# Value of `--tabname` to sync all the tabs.
ALL_TABS = "_ALL_"

# Phases of the sync, in the order in which they run.
ACTIONS = ["download", "compare", "upload"]


# #############################################################################
# DocType
# #############################################################################


@dataclasses.dataclass(frozen=True)
class DocType:
    """
    Describe a type of Google document to sync.
    """

    # E.g., `Google Sheet`.
    name: str
    # Script syncing the documents, e.g., `sync_gsheet`.
    script_name: str
    # Script writing the tabs, e.g., `to_gsheet.py`.
    upload_script_name: str
    # Extension of the local files, e.g., `.csv`.
    ext: str
    # File storing the modification time of the downloaded document.
    time_file_name: str
    # What is lost by writing a tab.
    overwrite_warning: str


# #############################################################################
# Options
# #############################################################################


def add_sync_args(
    parser: argparse.ArgumentParser, doc_type: DocType
) -> argparse.ArgumentParser:
    """
    Add the options controlling the sync.

    :param parser: parser to add the options to
    :param doc_type: type of document
    :return: the same parser
    """
    parser.add_argument(
        "--action",
        action="append",
        choices=ACTIONS,
        default=[],
        help="Phase to run (can be repeated): `download` the tabs, `compare` "
        "them with the local files, `upload` the local files to the tabs. By "
        "default run all of them",
    )
    parser.add_argument(
        "--accept",
        action="store",
        choices=["ours", "theirs"],
        default="",
        help="Content to keep: `ours` keeps the local files and uploads them, "
        "`theirs` overwrites them with the content of the %s. By default choose "
        "what to copy in the local files with `vimdiff`" % doc_type.name,
    )
    parser.add_argument(
        "--no_confirm",
        action="store_true",
        help="Upload without asking for confirmation. With the `compare` phase "
        "it requires `--accept`, so `vimdiff` is not run",
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Report what would be done, without running vimdiff or changing "
        "the local files and the %s. The tabs are still downloaded"
        % doc_type.name,
    )
    return parser


def parse_sync_args(args: argparse.Namespace) -> List[str]:
    """
    Check the options added by `add_sync_args()`.

    :param args: parsed arguments
    :return: phases to run
    """
    actions = args.action or ACTIONS
    if args.accept == "theirs":
        hdbg.dassert_in(
            "compare",
            actions,
            "--accept theirs changes the local files in the `compare` phase",
        )
    if args.no_confirm and "compare" in actions:
        # Without `--accept`, the content is decided by the user in `vimdiff`.
        hdbg.dassert_ne(
            args.accept,
            "",
            "--no_confirm requires --accept, since `vimdiff` is not run",
        )
    return actions


# #############################################################################
# Helper functions
# #############################################################################


def get_tmp_prefix(input_file: str, script_name: str) -> str:
    """
    Get the prefix of the files storing the downloaded tabs.

    E.g., `docs/a.csv`, `sync_gsheet` -> `docs/tmp.sync_gsheet.a/a.csv`

    :param input_file: path to the local file, or prefix of the local files
    :param script_name: name of the script syncing the files
    :return: prefix in a dir next to the local files
    """
    dir_name, base_name = os.path.split(input_file)
    stem = os.path.splitext(base_name)[0]
    tmp_prefix = os.path.join(dir_name, f"tmp.{script_name}.{stem}", base_name)
    return tmp_prefix


def _read_text(file_name: str) -> str:
    """
    Read a file without the trailing empty lines.

    :param file_name: path to the file
    :return: content of the file, or an empty string if it doesn't exist
    """
    text = ""
    if os.path.exists(file_name):
        # Trailing spaces are part of a CSV cell, but they don't matter in
        # Markdown.
        chars = "\n" if file_name.endswith(".csv") else None
        text = hio.from_file(file_name).rstrip(chars)
    return text


def _get_status(local_file: str, remote_file: str, doc_name: str) -> str:
    """
    Compare a local file with the downloaded tab.

    :param local_file: path to the local file, which may not exist
    :param remote_file: path to the downloaded tab, or empty if the tab is not in
        the document
    :param doc_name: e.g., `Google Sheet`
    :return: status of the tab
        - A missing file is equal to an empty tab
    """
    if not remote_file:
        status = "only local"
    elif _read_text(local_file) == _read_text(remote_file):
        status = "identical"
    elif not os.path.exists(local_file):
        status = f"only in the {doc_name}"
    else:
        status = "different"
    return status


def _match_one_tab(
    input_file: str, tmp_prefix: str, tab_name: str, doc_type: DocType
) -> List[Tuple[str, str, str]]:
    """
    Match the local file with the downloaded tab.

    :param input_file: path to the local file
    :param tmp_prefix: prefix of the downloaded files
    :param tab_name: name of the tab
    :param doc_type: type of document
    :return: `(tab_name, local_file, remote_file)` for the tab
    """
    matches = [
        (name, file_name)
        for _, name, file_name in hgodrapi.get_tab_files(
            tmp_prefix, doc_type.ext
        )
        if name.casefold() == tab_name.casefold()
    ]
    hdbg.dassert_lt(
        0,
        len(matches),
        "The tab is not in the %s: create it with `%s`",
        doc_type.name,
        doc_type.upload_script_name,
    )
    hdbg.dassert_eq(
        len(matches),
        1,
        "Many tabs have the name '%s', ignoring the case",
        tab_name,
    )
    remote_name, remote_file = matches[0]
    return [(remote_name, input_file, remote_file)]


def _match_all_tabs(
    input_file: str, tmp_prefix: str, ext: str
) -> List[Tuple[str, str, str]]:
    """
    Match the local files with the downloaded tabs by tab name.

    :param input_file: prefix of the local files
    :param tmp_prefix: prefix of the downloaded files
    :param ext: extension of the files, e.g., `.csv`
    :return: `(tab_name, local_file, remote_file)` for each tab, first the tabs
        of the document and then the tabs only in local
        - `remote_file` is empty for a tab only in local
        - `local_file` may not exist for a tab only in the document
    """
    files = hgodrapi.get_tab_files(input_file, ext, allow_empty=True)
    local_tabs = {
        tab_name.casefold(): (tab_name, file_name)
        for _, tab_name, file_name in files
    }
    hdbg.dassert_eq(
        len(local_tabs),
        len(files),
        "Two local files store tabs with the same name, ignoring the case",
    )
    remote_files = hgodrapi.get_tab_files(tmp_prefix, ext)
    # A Google Doc can have many tabs with the same name.
    hdbg.dassert_eq(
        len({tab_name.casefold() for _, tab_name, _ in remote_files}),
        len(remote_files),
        "Two tabs have the same name, ignoring the case",
    )
    used_ids = {tab_id for tab_id, _, _ in files}
    tabs = []
    for tab_id, tab_name, remote_file in remote_files:
        key = tab_name.casefold()
        if key in local_tabs:
            _, local_file = local_tabs.pop(key)
        else:
            # Two local files can't have the same ID, and the position of the
            # tab can be taken after the tabs are renamed or moved.
            if tab_id in used_ids:
                tab_id = max(used_ids) + 1
            used_ids.add(tab_id)
            local_file = hgodrapi.get_tab_file_name(
                input_file, tab_id, tab_name, ext
            )
        tabs.append((tab_name, local_file, remote_file))
    tabs.extend(
        (tab_name, local_file, "")
        for tab_name, local_file in local_tabs.values()
    )
    return tabs


def _format_time(time: datetime.datetime) -> str:
    """
    Format a time in the local time zone.
    """
    return time.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")


def _report_tabs(
    tabs: List[Tuple[str, str, str]],
    doc_time: datetime.datetime,
    doc_name: str,
) -> None:
    """
    Print the status and the last modification times of all the tabs.

    :param tabs: `(tab_name, local_file, remote_file)` for each tab
    :param doc_time: modification time of the document, with time zone
    :param doc_name: e.g., `Google Sheet`
    """
    lines = [f"{doc_name} modified {_format_time(doc_time)} (any tab)", "Tabs:"]
    is_doc_newer = False
    for tab_name, local_file, remote_file in tabs:
        status = _get_status(local_file, remote_file, doc_name)
        description = "doesn't exist"
        if os.path.exists(local_file):
            local_time = datetime.datetime.fromtimestamp(
                os.path.getmtime(local_file), tz=datetime.UTC
            )
            description = f"modified {_format_time(local_time)}"
            if status == "different" and doc_time > local_time:
                is_doc_newer = True
        lines.append(
            f"- '{tab_name}': {status}, local file '{local_file}' {description}"
        )
    _LOG.info("%s", "\n".join(lines))
    if is_doc_newer:
        _LOG.warning(
            "The %s is newer than some local files: uploading can lose changes "
            "made in the %s",
            doc_name,
            doc_name,
        )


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
    :param remote_file: path to the downloaded tab
    :param accept: value of `--accept`: `ours` keeps the local file, `theirs`
        overwrites it with the downloaded one, and empty merges with `vimdiff`
    :param dry_run: only report what would be done
    """
    _LOG.debug(hprint.to_str("local_file remote_file accept dry_run"))
    vimdiff_cmd = [
        "vimdiff",
        shlex.quote(local_file),
        shlex.quote(remote_file),
        # Protect the downloaded tab, since only the local file is kept: go to
        # the right window, make it read-only, and go back to the left one.
        "-c 'wincmd b'",
        "-c 'setlocal readonly nomodifiable'",
        "-c 'wincmd t'",
    ]
    vimdiff_cmd = " ".join(vimdiff_cmd)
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


def _confirm_upload(
    tab_name: str,
    local_file: str,
    remote_file: str,
    doc_type: DocType,
    *,
    accept: str,
    no_confirm: bool,
) -> bool:
    """
    Decide whether to upload a local file to its tab, asking the user if needed.

    :param tab_name: name of the tab
    :param local_file: path to the local file, after deciding its content
    :param remote_file: path to the downloaded tab, or empty if the tab is not in
        the document
    :param doc_type: type of document
    :param accept: value of `--accept`
    :param no_confirm: upload without asking
    :return: whether to upload the file
    """
    _LOG.debug(hprint.to_str("tab_name local_file remote_file accept"))
    do_upload = False
    if _get_status(local_file, remote_file, doc_type.name) == "identical":
        _LOG.debug("The tab '%s' already has the content to keep", tab_name)
    elif not _read_text(local_file):
        # Uploading it would erase the tab.
        _LOG.warning(
            "'%s' is empty or doesn't exist: not changing the tab '%s'",
            local_file,
            tab_name,
        )
    elif accept == "theirs":
        # Only a tab not in the document can still be different.
        _LOG.warning(
            "Not uploading '%s', since its tab is not in the %s: delete the "
            "file if the tab was renamed or deleted",
            local_file,
            doc_type.name,
        )
    elif no_confirm:
        _LOG.info("Uploading '%s' without asking", local_file)
        do_upload = True
    else:
        if remote_file:
            question = (
                f"Upload '{local_file}' and overwrite the tab '{tab_name}'? "
                f"{doc_type.overwrite_warning}"
            )
        else:
            question = f"Upload '{local_file}' to a new tab '{tab_name}'?"
        do_upload = hsystem.query_yes_no(question, abort_on_no=False)
    return do_upload


def _upload(
    doc_type: DocType,
    credentials: Any,
    file_id: str,
    doc_time: datetime.datetime,
    upload_tabs: List[Tuple[str, str]],
    tmp_prefix: str,
    upload_fn: Callable[[str], None],
) -> None:
    """
    Write the confirmed tabs, if the document did not change after the download.

    All the tabs are written with a single call after a single check, since each
    write changes the modification time of the document.

    :param doc_type: type of document
    :param credentials: Google credentials object
    :param file_id: ID of the document
    :param doc_time: modification time of the document before the download
    :param upload_tabs: `(tab_name, local_file)` for each tab to write
    :param tmp_prefix: prefix of the downloaded files
    :param upload_fn: write the tabs stored in the files with a given prefix
    """
    if upload_tabs:
        # The user can take a long time, so check for changes of other people.
        new_doc_time = hgodrapi.get_google_file_modified_time(
            credentials, file_id
        )
        hdbg.dassert_eq(
            new_doc_time,
            doc_time,
            "The %s changed after the download: download it again",
            doc_type.name,
        )
        # The upload script needs a set of files with only the tabs to write.
        # The dir is emptied, since a previous `upload` may have left other tabs.
        upload_dir = os.path.join(os.path.dirname(tmp_prefix), "to_upload")
        hio.create_dir(upload_dir, incremental=False)
        upload_prefix = os.path.join(upload_dir, f"to_upload{doc_type.ext}")
        for idx, (tab_name, local_file) in enumerate(upload_tabs):
            tab_file = hgodrapi.get_tab_file_name(
                upload_prefix, idx, tab_name, doc_type.ext
            )
            shutil.copyfile(local_file, tab_file)
        upload_fn(upload_prefix)
    else:
        _LOG.info("The %s was not changed", doc_type.name)


# #############################################################################
# Sync
# #############################################################################


def _download(
    credentials: Any,
    file_id: str,
    tmp_prefix: str,
    time_file: str,
    download_fn: Callable[[str], None],
) -> None:
    """
    Download all the tabs and save the modification time of the document.

    :param credentials: Google credentials object
    :param file_id: ID of the document
    :param tmp_prefix: prefix of the downloaded files
    :param time_file: file to save the modification time to
    :param download_fn: save all the tabs in the files with a given prefix
    """
    _LOG.debug(hprint.to_str("file_id tmp_prefix time_file"))
    # Start from an empty dir, so that a previous run does not leave the files
    # of tabs that were removed or renamed.
    hio.create_dir(os.path.dirname(tmp_prefix), incremental=False)
    # Get the time before downloading, so that any later change is detected.
    doc_time = hgodrapi.get_google_file_modified_time(credentials, file_id)
    download_fn(tmp_prefix)
    # Saved after the download, so that a failed one is not used.
    hio.to_file(time_file, doc_time.isoformat())


def sync(
    doc_type: DocType,
    credentials: Any,
    input_file: str,
    file_id: str,
    tab_name: str,
    download_fn: Callable[[str], None],
    upload_fn: Callable[[str], None],
    *,
    actions: List[str],
    accept: str,
    no_confirm: bool,
    dry_run: bool,
) -> None:
    """
    Compare the local files with the tabs and, after confirmation, update them.

    :param doc_type: type of document
    :param credentials: Google credentials object
    :param input_file: path to the local file, or prefix of the local files with
        `_ALL_`
    :param file_id: ID of the document
    :param tab_name: name of the tab, or `_ALL_`
    :param download_fn: save all the tabs in the files with a given prefix
    :param upload_fn: write the tabs stored in the files with a given prefix
    :param actions: phases to run, from `ACTIONS`
    :param accept: value of `--accept`
    :param no_confirm: upload without asking
    :param dry_run: only report what would be done, after the download
    """
    _LOG.debug(
        hprint.to_str("input_file tab_name actions accept no_confirm dry_run")
    )
    # The local files may not exist, but their dir is needed to save them.
    hio.create_enclosing_dir(input_file, incremental=True)
    tmp_prefix = get_tmp_prefix(input_file, doc_type.script_name)
    time_file = os.path.join(
        os.path.dirname(tmp_prefix), doc_type.time_file_name
    )
    if "download" in actions:
        _download(credentials, file_id, tmp_prefix, time_file, download_fn)
    hdbg.dassert_file_exists(
        time_file, "The tabs are not downloaded: run `--action download` first"
    )
    doc_time = datetime.datetime.fromisoformat(hio.from_file(time_file))
    if tab_name == ALL_TABS:
        tabs = _match_all_tabs(input_file, tmp_prefix, doc_type.ext)
    else:
        tabs = _match_one_tab(input_file, tmp_prefix, tab_name, doc_type)
    _report_tabs(tabs, doc_time, doc_type.name)
    # Compare and, if needed, merge and upload.
    upload_tabs: List[Tuple[str, str]] = []
    for name, local_file, remote_file in tabs:
        status = _get_status(local_file, remote_file, doc_type.name)
        if status == "identical":
            continue
        if "compare" in actions and remote_file:
            _merge_files(local_file, remote_file, accept=accept, dry_run=dry_run)
        if "upload" not in actions:
            continue
        if dry_run:
            if accept != "theirs":
                action = "upload" if no_confirm else "ask to upload"
                _LOG.warning(
                    "[DRY_RUN] Would %s '%s' to the tab '%s'",
                    action,
                    local_file,
                    name,
                )
        elif _confirm_upload(
            name,
            local_file,
            remote_file,
            doc_type,
            accept=accept,
            no_confirm=no_confirm,
        ):
            upload_tabs.append((name, local_file))
    _upload(
        doc_type,
        credentials,
        file_id,
        doc_time,
        upload_tabs,
        tmp_prefix,
        upload_fn,
    )
