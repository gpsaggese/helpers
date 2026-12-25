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
Load a Markdown file to a tab of a Google Doc.

Tab Selection:
- By default, the tab in the URL is ignored. Use --tabname to specify which tab
  to write to (default: 'new_data')
- With --use_tab_id, the script writes to the tab in the URL (e.g.,
  `?tab=t.abc123`) and --tabname can't be used
- Use `--tabname _ALL_` to upload many Markdown files, one tab for each file

All Tabs:
- --input_file is the prefix of the files `<input_file without .md>.<ID>.<tab_name>.md`,
  e.g., the files saved by `from_gdoc.py --tabname _ALL_`
  - The tab name is the `<tab_name>` of the file, where `%XX` is decoded to the
    character with the hex code `XX`
  - The files are written in the order of `<ID>`
- With --url, the script fails before writing anything if a tab already exists
  and --overwrite is not specified. The tabs that are not in the files are not
  changed and the new tabs are added after them
- All the new tabs are top-level tabs

Temporary Doc:
- If --url is not specified, a new Google Doc named `tmp_file_<timestamp>` is
  created in the temporary Google Drive folder and its first tab is used

Formatting:
- The Markdown is converted to the formatting of Google Docs: headings, bold,
  italic, strikethrough, links, code, lists, block quotes and tables. The other
  elements (e.g., images) are written as plain text
- Overwriting a tab replaces all its content, so images, comment anchors and the
  formatting that Markdown can't represent are lost

Requirements:
- The key of a service account in `~/.config/gspread_pandas/google_secret.json`
- The Google Docs API enabled for the service account
- The Doc shared with the service account with edit access

# Usage Example

- Load Markdown to a new temporary Google Doc and open it in the browser:
> to_gdoc.py --input_file document.md --open

- Load Markdown to a new tab (default tab name: 'new_data'):
> to_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit"

- Overwrite an existing tab:
> to_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname "My Tab" \
    --overwrite

- Overwrite the tab in the URL:
> to_gdoc.py \
    --input_file document.md \
    --url "https://docs.google.com/document/d/ABC123/edit?tab=t.abc123" \
    --use_tab_id \
    --overwrite

- Upload `document.<ID>.<tab_name>.md` to a new temporary Google Doc:
> to_gdoc.py \
    --input_file document.md \
    --tabname _ALL_ \
    --open

Import as:

import dev_scripts_helpers.google.to_gdoc as dshgotogd
"""

import argparse
import dataclasses
import logging
import webbrowser
from typing import Any, Dict, List

import helpers.hdbg as hdbg
import helpers.hgoogle_docs_api as hgodoapi
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hio as hio
import helpers.hparser as hparser
import helpers.hprint as hprint

_LOG = logging.getLogger(__name__)

# Value of `--tabname` to upload all the tabs.
_ALL_TABS = "_ALL_"


# #############################################################################
# Helper functions
# #############################################################################


def _read_input_files(input_file: str, tab_name: str) -> Dict[str, str]:
    """
    Read the Markdown files to upload.

    :param input_file: path to the file or, with all the tabs, prefix of the
        files
    :param tab_name: value of `--tabname`
    :return: map from the tab name to its Markdown, in the order of the tabs
    """
    _LOG.debug(hprint.to_str("input_file tab_name"))
    if tab_name == _ALL_TABS:
        tab_name_to_text = {
            name: hio.from_file(file_name)
            for _, name, file_name in hgodrapi.get_tab_files(input_file, ".md")
        }
    else:
        hdbg.dassert_file_exists(input_file)
        tab_name_to_text = {tab_name: hio.from_file(input_file)}
    return tab_name_to_text


def _check_target_tabs(
    tabs: List[hgodoapi.GdocTab], tab_names: List[str], overwrite: bool
) -> None:
    """
    Check that the tabs can be written, before writing any of them.

    :param tabs: tabs of the document
    :param tab_names: names of the tabs to write
    :param overwrite: whether the existing tabs can be overwritten
    """
    for tab_name in tab_names:
        num_matches = len(hgodoapi.find_tabs(tabs, tab_name))
        hdbg.dassert_lte(
            num_matches, 1, "Many tabs have the name '%s'", tab_name
        )
        hdbg.dassert(
            overwrite or num_matches == 0,
            "Tab '%s' already exists: use --overwrite to replace it",
            tab_name,
        )


def _write_tab(
    credentials: Any, doc_id: str, tab_name: str, markdown: str
) -> str:
    """
    Write Markdown to the tab with a given name, adding it if needed.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param tab_name: name of the tab
    :param markdown: content of the tab
    :return: ID of the tab
    """
    tabs = hgodoapi.get_tabs(credentials, doc_id)
    matches = hgodoapi.find_tabs(tabs, tab_name)
    if not matches:
        _LOG.info("Adding tab '%s'", tab_name)
        hgodoapi.add_tab(credentials, doc_id, tab_name)
        tabs = hgodoapi.get_tabs(credentials, doc_id)
        matches = hgodoapi.find_tabs(tabs, tab_name)
    _LOG.info("Writing tab '%s'", tab_name)
    hgodoapi.write_markdown_to_tab(credentials, doc_id, matches[0], markdown)
    return matches[0].tab_id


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
        "--input_file",
        action="store",
        default="",
        help="Path to the input Markdown file (with `--tabname %s`, the prefix "
        "of the input files). It can be omitted with --rename_tabs_file"
        % _ALL_TABS,
    )
    parser.add_argument(
        "--url",
        action="store",
        default="",
        help="URL of the Google Docs document. If empty, create a new "
        "temporary Google Doc",
    )
    parser.add_argument(
        "--tabname",
        action="store",
        default="",
        help="Name of the tab to write to, or `%s` to write all the files, one "
        "tab for each. If empty, 'new_data' for an existing Doc and the first "
        "tab for a new one" % _ALL_TABS,
    )
    parser.add_argument(
        "--use_tab_id",
        action="store_true",
        help="Write to the tab in the URL instead of using --tabname",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the tabs if they already exist",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        help="Open the tab in the browser after writing it",
    )
    hgodrapi.add_tab_management_args(parser)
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
    hdbg.dassert(
        args.input_file or args.rename_tabs_file,
        "Specify --input_file, --rename_tabs_file, or both",
    )
    hgodrapi.check_tab_management_args(args)
    if args.delete_other_tabs:
        hdbg.dassert_eq(
            args.tabname,
            _ALL_TABS,
            "--delete_other_tabs requires --tabname %s",
            _ALL_TABS,
        )
    if not args.input_file:
        hdbg.dassert(
            not args.tabname and not args.use_tab_id,
            "--tabname and --use_tab_id require --input_file",
        )
    if args.use_tab_id:
        hdbg.dassert_eq(
            args.tabname, "", "Can't use both --use_tab_id and --tabname"
        )
        hdbg.dassert_ne(
            hgodoapi.extract_tab_id(args.url),
            "",
            "--use_tab_id requires a --url with a tab",
        )
    # Read the files before using Google Docs, so that a wrong file does not
    # leave a new temporary Doc behind.
    renames = hgodrapi.read_tab_rename_file(args.rename_tabs_file)
    tab_name_to_text = {}
    if args.input_file:
        tab_name_to_text = _read_input_files(args.input_file, args.tabname)
    # Without a URL, create a new temporary Doc.
    is_tmp_doc = args.url == ""
    credentials = hgodrapi.get_credentials(create_files=is_tmp_doc)
    url = args.url
    if is_tmp_doc:
        url = hgodrapi.create_tmp_gdoc(credentials)
        _LOG.info("Created temporary Google Doc: '%s'", url)
    doc_id = hgodoapi.extract_doc_id(url)
    tabs = hgodoapi.get_tabs(credentials, doc_id)
    # Check the writes against the renamed tabs, before changing the document.
    new_titles = hgodrapi.apply_tab_renames(
        [tab.title for tab in tabs], renames
    )
    tabs = [
        dataclasses.replace(tab, title=title)
        for tab, title in zip(tabs, new_titles)
    ]
    # Resolve the name of a single tab.
    if args.input_file and args.tabname != _ALL_TABS:
        if args.use_tab_id:
            tab_id = hgodoapi.extract_tab_id(url)
            matches = [tab for tab in tabs if tab.tab_id == tab_id]
            hdbg.dassert_eq(len(matches), 1, "Can't find tab '%s'", tab_id)
            tab_name = matches[0].title
        elif args.tabname:
            tab_name = args.tabname
        else:
            tab_name = tabs[0].title if is_tmp_doc else "new_data"
        tab_name_to_text = {tab_name: tab_name_to_text[args.tabname]}
    tab_names = list(tab_name_to_text)
    other_tab_names = []
    # The empty first tab of a new Doc becomes the first tab to write.
    if is_tmp_doc:
        hgodoapi.rename_tab(credentials, doc_id, tabs[0].tab_id, tab_names[0])
    else:
        overwrite = args.overwrite or args.delete_other_tabs
        _check_target_tabs(tabs, tab_names, overwrite)
    if args.delete_other_tabs:
        other_tab_names = [
            tab.title for tab in tabs if tab.title not in tab_names
        ]
        # Fail before writing if a tab to keep would be deleted with its parent.
        hgodoapi.get_delete_tab_ids(tabs, other_tab_names)
    if renames:
        hgodoapi.rename_tabs(credentials, doc_id, renames)
    # Write the tabs in order.
    tab_ids = [
        _write_tab(credentials, doc_id, tab_name, markdown)
        for tab_name, markdown in tab_name_to_text.items()
    ]
    # Delete after writing, since a Doc can't have zero tabs. Reorder before
    # deleting, since deleting the first tab prevents moving the other ones.
    if args.delete_other_tabs:
        hgodoapi.reorder_tabs(credentials, doc_id, tab_names)
        hgodoapi.delete_tabs(credentials, doc_id, other_tab_names)
    tab_url = url
    if tab_ids:
        tab_url = hgodoapi.get_tab_url(doc_id, tab_ids[0])
        _LOG.info("Successfully wrote %d tabs to '%s'", len(tab_ids), tab_url)
    if args.open:
        _LOG.info("Opening '%s' in the browser", tab_url)
        webbrowser.open(tab_url)


if __name__ == "__main__":
    _main(_parse())
