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
Download a Google Doc, by default as Markdown.

Tab Selection:
- By default (`--tabname _WHOLE_`) the script downloads the whole document,
  with all the tabs, in a single file. The tab in the URL is ignored
- Use --tabname with a tab name to download only that tab
- Use --use_tab_id to download only the tab in the URL (e.g., `?tab=t.abc123`)
- Use `--tabname _ALL_` to download all the tabs, one file per tab
- Only the `service_account` backend can select tabs. The `gws` and `claude`
  backends always download the whole document

All Tabs:
- Each tab is saved in a file named `<output_file without .md>.<ID>.<tab_name>.md`
  - `<ID>` is the position of the tab in the document, starting from 0. The
    child tabs come after their parent
  - `<tab_name>` is the tab name. Only the characters that are not safe in a file
    name (`/ \ : * ? " < > | %` and the control characters) are replaced with
    `%XX`, where `XX` is the hex code. So the tab name can be restored exactly
- The script fails before downloading anything if a file already exists and
  --overwrite is not specified
- `--download_mode` selects how the tabs are downloaded, to limit the number of
  requests, since Google limits the rate of the downloads of single tabs
  - `all_at_once` (default): export the whole doc once and split it into tabs
    - Only for Markdown. The other formats are downloaded one tab at a time
    - The split relies on the heading with the title that starts each tab, in a
      format that Google doesn't document. If a tab doesn't have exactly one such
      heading, all the tabs are downloaded one at a time
    - The export of the whole doc loses the links between tabs and moves the
      definitions of images and footnotes to the end of the doc, so the tabs
      with these elements are downloaded one at a time
    - Google doesn't export docs larger than 10 MB: use `one_tab` for them
  - `one_tab`: download each tab with a separate request
- `to_gdoc.py --tabname _ALL_` uploads these files back

Output Formats:
- The format is inferred from the extension of the output file: `pdf`, `docx`,
  `odt`, `rtf`, `txt`, `html`, `md`, `epub`, `zip` (web page)
- With --to_dir the file name is derived from the document name and the
  extension is --extension

Backends (selected with `--backend`):
- `service_account` (default): Google Drive and Docs APIs
  - The Python packages are installed on the fly by `uv`
  - Save the key in `~/.config/gspread_pandas/google_secret.json`
  - Share the doc with the email of the service account
  - The Google Docs API must be enabled to download a tab by name or all the
    tabs
- `gws`: `gws` CLI, authenticated with `gws auth login`
- `claude`: Google Drive connector of claude.ai through `claude -p`
  - Each call uses LLM tokens

# Usage Example

- Download the whole document as Markdown:
> from_gdoc.py \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --output_file document.md

- Download only the tab in the URL:
> from_gdoc.py \
    --url "https://docs.google.com/document/d/ABC123/edit?tab=t.abc123" \
    --use_tab_id \
    --output_file document.md

- Download a specific tab by name:
> from_gdoc.py \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname "My Tab" \
    --output_file document.md

- Download all the tabs, one file per tab (e.g., `document.0.Tab 1.md`):
> from_gdoc.py \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --output_file document.md

- Download all the tabs with one request for each tab:
> from_gdoc.py \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --tabname _ALL_ \
    --output_file document.md \
    --download_mode one_tab

- Download with another backend:
> from_gdoc.py \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --output_file document.md \
    --backend claude

- Save the images in `document.figs/`:
> from_gdoc.py \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --output_file document.md \
    --extract_images

- Derive the file name from the document name:
> from_gdoc.py \
    --url "https://docs.google.com/document/d/ABC123/edit" \
    --to_dir ./output \
    --extension docx

Import as:

import dev_scripts_helpers.google.from_gdoc as dshgofrgd
"""

import argparse
import base64
import json
import logging
import os
import re
import shlex
import shutil
import string
from typing import Any, Dict, List

import helpers.hdbg as hdbg
import helpers.hgoogle_docs_api as hgodoapi
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hio as hio
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)

# Mapping of file extensions to Google Drive export MIME types.
_FORMAT_MAP = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "odt": "application/vnd.oasis.opendocument.text",
    "rtf": "application/rtf",
    "txt": "text/plain",
    "html": "text/html",
    "md": "text/markdown",
    "epub": "application/epub+zip",
    "zip": "application/zip",
}

# Ways to access Google Drive.
_BACKENDS = ["service_account", "gws", "claude"]

# Value of `--tabname` to download all the tabs, one file per tab.
_ALL_TABS = "_ALL_"

# Value of `--tabname` to download the whole document in a single file.
_WHOLE_DOC = "_WHOLE_"

# #############################################################################
# Helper functions
# #############################################################################


def _get_format_from_suffix(file_path: str) -> str:
    """
    Get export format from file extension.

    :param file_path: output file path
    :return: MIME type for the export
    """
    # Get file extension without the dot.
    _, ext = os.path.splitext(file_path)
    ext = ext.lstrip(".").lower()
    hdbg.dassert_in(
        ext,
        _FORMAT_MAP,
        "Unsupported file format; supported formats are: %s",
        ", ".join(_FORMAT_MAP.keys()),
    )
    mime_type = _FORMAT_MAP[ext]
    return mime_type


def _sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by replacing non-bash-friendly characters with underscores.

    :param filename: original filename
    :return: sanitized filename
    """
    # Keep only alphanumeric characters, dots, and hyphens.
    # Replace everything else (spaces, special chars, etc) with underscores.
    allowed_chars = set(string.ascii_letters + string.digits + ".-")
    sanitized = ""
    for char in filename:
        if char in allowed_chars:
            sanitized += char
        else:
            sanitized += "_"
    # Replace multiple consecutive underscores with single underscore.
    while "__" in sanitized:
        sanitized = sanitized.replace("__", "_")
    # Remove leading/trailing underscores.
    sanitized = sanitized.strip("_")
    return sanitized


def _extract_images(md_file: str) -> None:
    """
    Save the images embedded in a Markdown file as separate files.

    Google exports each image as a base64 reference definition, e.g.,
    ```
    [image1]: <data:image/png;base64,iVBORw0KGgo...>
    ```
    The image is saved in a `<name>.figs` dir next to `<name>.md` and the
    definition is updated to point to it:
    ```
    [image1]: <name.figs/image1.png>
    ```

    :param md_file: path to the Markdown file, modified in place
    """
    _LOG.debug(hprint.to_str("md_file"))
    figs_dir = os.path.splitext(md_file)[0] + ".figs"
    # Match the reference definition of an embedded image.
    image_def_re = re.compile(
        r"""
        ^\[(?P<label>[\w-]+)\]:[ \t]*       # `[image1]: `
        <?data:image/(?P<type>[\w.+-]+);     # `<data:image/png;`
        base64,(?P<data>[A-Za-z0-9+/=]+)>?  # `base64,iVBOR...>`
        [ \t]*$
        """,
        re.MULTILINE | re.VERBOSE,
    )

    def _save_image(match: re.Match) -> str:
        """
        Save one image and return the updated reference definition.
        """
        label = match.group("label")
        image_type = match.group("type")
        # Map the MIME subtypes that differ from the usual file extension.
        ext = {"jpeg": "jpg", "svg+xml": "svg"}.get(image_type, image_type)
        file_name = f"{label}.{ext}"
        hio.create_dir(figs_dir, incremental=True)
        with open(os.path.join(figs_dir, file_name), "wb") as f:
            f.write(base64.b64decode(match.group("data")))
        # The link is relative to the dir of the Markdown file.
        link = f"{os.path.basename(figs_dir)}/{file_name}"
        return f"[{label}]: <{link}>"

    txt = hio.from_file(md_file)
    txt, num_images = image_def_re.subn(_save_image, txt)
    if num_images:
        hio.to_file(md_file, txt)
        _LOG.info("Saved %d images in '%s'", num_images, figs_dir)
    else:
        _LOG.info("No embedded images found in '%s'", md_file)


# #############################################################################
# `gws` backend
# #############################################################################


def _run_gws(cmd: str) -> str:
    """
    Run a `gws` command, asking to log in again on an authorization error.

    :param cmd: `gws` command to run
    :return: output of the command
    """
    _LOG.debug(hprint.to_str("cmd"))
    rc, output = hsystem.system_to_string(cmd, abort_on_error=False)
    # `gws auth status` can succeed with an expired session, so the error can
    # show up only when calling the API.
    if rc != 0 and '"authError"' in output:
        raise PermissionError(
            f"{output}\ngws authorization failed; please run: gws auth login"
        )
    hdbg.dassert_eq(rc, 0, "gws command failed:\n%s", output)
    return output


def _check_gws_authentication() -> None:
    """
    Check if gws is authenticated.

    If not authenticated, log an error and abort with instructions.
    """
    _LOG.debug("Checking gws authentication")
    rc = hsystem.system(
        "gws auth status", suppress_output=True, abort_on_error=False
    )
    hdbg.dassert_eq(
        rc, 0, "gws is not authenticated; please run: gws auth login"
    )
    _LOG.debug("gws authentication verified")


def _get_document_name_with_gws(doc_id: str) -> str:
    """
    Get the document name from Google Drive metadata.

    :param doc_id: Google Docs document ID
    :return: document name
    """
    _LOG.debug("Fetching document metadata for ID: %s", doc_id)
    # Build params to fetch metadata.
    params = {
        "fileId": doc_id,
        "fields": "name",
    }
    params_json = json.dumps(params)
    # Use gws drive files get to fetch metadata.
    cmd = f"gws drive files get --params '{params_json}'"
    output = _run_gws(cmd)
    # Parse JSON output to extract name.
    try:
        metadata = json.loads(output)
        doc_name = metadata.get("name", "document")
    except json.JSONDecodeError:
        _LOG.warning("Failed to parse document metadata; using default name")
        doc_name = "document"
    return doc_name


def _download_doc_with_gws(
    doc_id: str, mime_type: str, output_file: str
) -> None:
    """
    Download Google Doc using gws drive files export command.

    :param doc_id: Google Docs document ID
    :param mime_type: MIME type for export format
    :param output_file: path to save downloaded file
    """
    # Build params JSON.
    params = {
        "fileId": doc_id,
        "mimeType": mime_type,
    }
    params_json = json.dumps(params)
    # Build gws command.
    cmd = (
        f"gws drive files export --params '{params_json}' --output {output_file}"
    )
    _run_gws(cmd)


# #############################################################################
# Service account backend
# #############################################################################


def _get_document_name_with_service_account(doc_id: str) -> str:
    """
    Get the document name using a service account.

    :param doc_id: Google Docs document ID
    :return: document name
    """
    credentials = hgodrapi.get_credentials()
    doc_name = hgodrapi.get_google_file_name(credentials, doc_id)
    return doc_name


def _download_doc_with_service_account(
    doc_id: str, mime_type: str, output_file: str
) -> None:
    """
    Download a Google Doc using a service account.

    :param doc_id: Google Docs document ID
    :param mime_type: MIME type for export format
    :param output_file: path to save downloaded file
    """
    credentials = hgodrapi.get_credentials()
    content = hgodrapi.export_google_file(credentials, doc_id, mime_type)
    with open(output_file, "wb") as f:
        f.write(content)


# #############################################################################
# Claude backend
# #############################################################################


def _parse_claude_output(output: str, tool_name: str) -> List[str]:
    """
    Extract the results of a tool from the output of `claude -p`.

    The results are read from the events, instead of from the reply of the
    model, which can contain extra text.

    :param output: output of `claude` with `--output-format stream-json`
    :param tool_name: name of the tool
    :return: text blocks returned by the successful calls of the tool
    """
    tool_use_ids = set()
    texts: List[str] = []
    for line in output.splitlines():
        # Skip the warnings that are not events.
        if not line.startswith("{"):
            continue
        event = json.loads(line)
        content = event.get("message", {}).get("content", [])
        if not isinstance(content, list):
            continue
        for item in content:
            if item["type"] == "tool_use" and item["name"] == tool_name:
                tool_use_ids.add(item["id"])
            elif (
                item["type"] == "tool_result"
                and item["tool_use_id"] in tool_use_ids
                and not item.get("is_error", False)
            ):
                result = item["content"]
                if isinstance(result, str):
                    texts.append(result)
                else:
                    texts.extend(
                        block["text"]
                        for block in result
                        if block["type"] == "text"
                    )
    hdbg.dassert(
        texts,
        "No successful result for tool '%s' in the output:\n%s",
        tool_name,
        output,
    )
    return texts


def _call_claude_drive_tool(tool: str, tool_input: Dict[str, Any]) -> List[str]:
    """
    Call a tool of the claude.ai Google Drive connector through `claude -p`.

    :param tool: name of the tool without the connector prefix
    :param tool_input: arguments of the tool
    :return: text blocks returned by the tool
    """
    tool_name = f"mcp__claude_ai_Google_Drive__{tool}"
    prompt = (
        f"Call the tool {tool_name} exactly once with the arguments "
        f"{json.dumps(tool_input)}. Then reply only with 'done'."
    )
    cmd = [
        "claude",
        f"-p {shlex.quote(prompt)}",
        # A small model is enough to call a tool.
        "--model haiku",
        # `ToolSearch` is the only built-in tool needed to load the connector.
        "--tools ToolSearch",
        f"--allowedTools {tool_name}",
        "--output-format stream-json",
        "--verbose",
        "< /dev/null",
    ]
    cmd = " ".join(cmd)
    _, output = hsystem.system_to_string(cmd)
    texts = _parse_claude_output(output, tool_name)
    return texts


def _get_document_name_with_claude(doc_id: str) -> str:
    """
    Get the document name using the Claude Google Drive connector.

    :param doc_id: Google Docs document ID
    :return: document name
    """
    texts = _call_claude_drive_tool("get_file_metadata", {"fileId": doc_id})
    metadata = json.loads(texts[0])
    doc_name = metadata["title"]
    return doc_name


def _download_doc_with_claude(
    doc_id: str, mime_type: str, output_file: str
) -> None:
    """
    Download a Google Doc using the Claude Google Drive connector.

    :param doc_id: Google Docs document ID
    :param mime_type: MIME type for export format
    :param output_file: path to save downloaded file
    """
    tool_input = {"fileId": doc_id, "exportMimeType": mime_type}
    texts = _call_claude_drive_tool("download_file_content", tool_input)
    # Claude Code saves the content in a file and reports its path, e.g.,
    # `... Binary content (text/markdown, 28.2KB) saved to /path/to/file.md`.
    result = "\n".join(texts)
    match = re.search(r"saved to (/.+?)\s*$", result, re.MULTILINE)
    hdbg.dassert(match, "Can't find the downloaded file in:\n%s", result)
    downloaded_file = match.group(1)  # type: ignore
    hdbg.dassert_file_exists(downloaded_file)
    shutil.copyfile(downloaded_file, output_file)


# #############################################################################
# Backend selection
# #############################################################################


def _get_document_name(backend: str, doc_id: str) -> str:
    """
    Get the document name using the selected backend.

    :param backend: backend to use, see `_BACKENDS`
    :param doc_id: Google Docs document ID
    :return: document name
    """
    if backend == "gws":
        doc_name = _get_document_name_with_gws(doc_id)
    elif backend == "service_account":
        doc_name = _get_document_name_with_service_account(doc_id)
    elif backend == "claude":
        doc_name = _get_document_name_with_claude(doc_id)
    else:
        raise ValueError(f"Invalid backend='{backend}'")
    _LOG.info("Document name: '%s'", doc_name)
    return doc_name


def _download_doc(
    backend: str, doc_id: str, mime_type: str, output_file: str
) -> None:
    """
    Download a Google Doc using the selected backend.

    :param backend: backend to use, see `_BACKENDS`
    :param doc_id: Google Docs document ID
    :param mime_type: MIME type for export format
    :param output_file: path to save downloaded file
    """
    _LOG.info("Downloading document '%s' with backend '%s'", doc_id, backend)
    if backend == "gws":
        _download_doc_with_gws(doc_id, mime_type, output_file)
    elif backend == "service_account":
        _download_doc_with_service_account(doc_id, mime_type, output_file)
    elif backend == "claude":
        _download_doc_with_claude(doc_id, mime_type, output_file)
    else:
        raise ValueError(f"Invalid backend='{backend}'")
    _LOG.info("Document saved to '%s'", output_file)


# #############################################################################
# Tabs
# #############################################################################


def _select_tab(backend: str, url: str, tab_name: str, use_tab_id: bool) -> str:
    """
    Decide what to download.

    :param backend: backend to use, see `_BACKENDS`
    :param url: URL of the document
    :param tab_name: value of `--tabname`
    :param use_tab_id: whether to download the tab in the URL
    :return: `_ALL_TABS`, `_WHOLE_DOC`, a tab name, or an empty string for the
        tab in the URL
    """
    # Only the service account can access a single tab.
    if backend != "service_account":
        hdbg.dassert(
            tab_name == _WHOLE_DOC and not use_tab_id,
            "Backend '%s' can only download the whole document",
            backend,
        )
    if use_tab_id:
        hdbg.dassert_eq(
            tab_name, _WHOLE_DOC, "Can't use both --use_tab_id and --tabname"
        )
        hdbg.dassert_ne(
            hgodoapi.extract_tab_id(url),
            "",
            "--use_tab_id requires a --url with a tab",
        )
        tab_name = ""
    elif tab_name == _WHOLE_DOC and hgodoapi.extract_tab_id(url):
        _LOG.warning(
            "Downloading the whole document: use --use_tab_id to download "
            "only the tab in the URL"
        )
    return tab_name


def _check_output_files(output_files: List[str], overwrite: bool) -> None:
    """
    Fail if an output file exists and must not be overwritten.

    :param output_files: files that are going to be written
    :param overwrite: whether the existing files can be overwritten
    """
    if not overwrite:
        existing_files = [f for f in output_files if os.path.exists(f)]
        hdbg.dassert_eq(
            existing_files,
            [],
            "Output files already exist: use --overwrite to replace them",
        )


def _save_tab(
    credentials: Any, doc_id: str, tab_id: str, output_file: str
) -> None:
    """
    Download one tab and save it in a file.

    :param credentials: Google credentials object
    :param doc_id: Google Docs document ID
    :param tab_id: ID of the tab
    :param output_file: path to save the tab, whose extension is the format
    """
    file_format = os.path.splitext(output_file)[1].lstrip(".").lower()
    content = hgodoapi.export_tab(credentials, doc_id, tab_id, file_format)
    with open(output_file, "wb") as f:
        f.write(content)
    _LOG.info("Saved tab '%s' to '%s'", tab_id, output_file)


def _download_one_tab(url: str, tab_name: str, output_file: str) -> None:
    """
    Download a tab of a Google Doc.

    :param url: URL of the document
    :param tab_name: name of the tab, or an empty string for the tab in the URL
    :param output_file: path to save the tab
    """
    _LOG.debug(hprint.to_str("url tab_name output_file"))
    doc_id = hgodoapi.extract_doc_id(url)
    credentials = hgodrapi.get_credentials()
    if tab_name:
        tabs = hgodoapi.get_tabs(credentials, doc_id)
        matches = hgodoapi.find_tabs(tabs, tab_name)
        hdbg.dassert_eq(
            len(matches),
            1,
            "Need exactly one tab named '%s'; the tabs are: %s",
            tab_name,
            [tab.title for tab in tabs],
        )
        tab_id = matches[0].tab_id
    else:
        # The tab in the URL does not require to read the document.
        tab_id = hgodoapi.extract_tab_id(url)
    _save_tab(credentials, doc_id, tab_id, output_file)


def _get_heading_title(line: str) -> str:
    r"""
    Get the title of a level 1 heading of a Markdown export.

    E.g., `# **A\_B**` -> `A_B`

    :param line: line of the export
    :return: title without bold and escapes, or an empty string if the line is
        not a level 1 heading
    """
    title = ""
    match = re.match(r"^# +(.*)$", line.rstrip("\r\n"))
    if match:
        title = match.group(1).replace("**", "")
        # Remove the backslash of the escaped characters.
        title = re.sub(r"\\(.)", r"\1", title).strip()
    return title


def _split_whole_doc(markdown: str, titles: List[str]) -> List[str]:
    """
    Split the Markdown export of a whole doc into the content of its tabs.

    Each tab of the export starts with a level 1 heading with its title.

    :param markdown: Markdown export of the whole doc
    :param titles: titles of the tabs, in the order of the doc
    :return: Markdown of each tab, or an empty list if the export can't be split
        safely
    """
    _LOG.debug(hprint.to_str("titles"))
    lines = markdown.splitlines(keepends=True)
    headings = [_get_heading_title(line) for line in lines]
    # Each tab needs exactly one heading with its title.
    starts = []
    for title in titles:
        title = title.replace("**", "").strip()
        matches = [
            idx for idx, heading in enumerate(headings) if heading == title
        ]
        if not title or len(matches) != 1:
            _LOG.warning(
                "Found %s headings for the tab '%s' instead of one",
                len(matches),
                title,
            )
            break
        starts.append(matches[0])
    # The headings must be in the order of the tabs, with no text before them.
    texts: List[str] = []
    if (
        len(starts) == len(titles)
        and starts == sorted(set(starts))
        and not "".join(lines[: starts[0]]).strip()
    ):
        ends = starts[1:] + [len(lines)]
        texts = [
            "".join(lines[start:end]).rstrip("\n")
            for start, end in zip(starts, ends)
        ]
    return texts


def _is_complete_tab(markdown: str) -> bool:
    """
    Check that the part of the export of the whole doc has all the content of a
    tab.

    :param markdown: Markdown of a tab, from the export of the whole doc
    :return: False if the tab has elements that the export of the whole doc loses
        or moves to its end
    """
    # Match the content that differs from the export of a single tab.
    incomplete_re = re.compile(
        r"""
        \]\(\)                  # Link to another tab, emptied: `[a]()`.
        | !\[[^\]]*\]\[          # Reference to an image: `![][image1]`.
        | \[\^                    # Footnote.
        | ^\[[^\]]+\]:            # Definition of a reference.
        """,
        re.VERBOSE | re.MULTILINE,
    )
    return incomplete_re.search(markdown) is None


def _get_tabs_from_whole_doc(
    credentials: Any, doc_id: str, titles: List[str]
) -> Dict[int, str]:
    """
    Get the content of as many tabs as possible with one export of the doc.

    :param credentials: Google credentials object
    :param doc_id: Google Docs document ID
    :param titles: titles of the tabs, in the order of the doc
    :return: map from the position of a tab to its Markdown, only for the tabs
        that don't need to be downloaded alone
    """
    _LOG.info("Exporting the whole document '%s'", doc_id)
    content = hgodrapi.export_google_file(credentials, doc_id, _FORMAT_MAP["md"])
    texts = _split_whole_doc(content.decode("utf-8"), titles)
    if not texts:
        _LOG.warning(
            "Can't split the whole document: downloading one tab at a time"
        )
    tab_texts = {
        idx: text for idx, text in enumerate(texts) if _is_complete_tab(text)
    }
    return tab_texts


def _download_all_tabs(
    url: str,
    output_file: str,
    *,
    overwrite: bool = False,
    download_mode: str = "all_at_once",
) -> List[str]:
    """
    Download all the tabs of a Google Doc, one file per tab.

    :param url: URL of the document
    :param output_file: prefix of the output files, with the extension
    :param overwrite: whether to overwrite the files that already exist
    :param download_mode: value of `--download_mode`
    :return: files written
    """
    _LOG.debug(hprint.to_str("url output_file overwrite download_mode"))
    doc_id = hgodoapi.extract_doc_id(url)
    credentials = hgodrapi.get_credentials()
    tabs = hgodoapi.get_tabs(credentials, doc_id)
    ext = os.path.splitext(output_file)[1]
    tab_files = [
        hgodrapi.get_tab_file_name(output_file, idx, tab.title, ext)
        for idx, tab in enumerate(tabs)
    ]
    # Fail early, before downloading any data.
    _check_output_files(tab_files, overwrite)
    if any(tab.nesting_level for tab in tabs):
        _LOG.warning("`to_gdoc.py` uploads the child tabs as top-level tabs")
    # The export of a doc with one tab doesn't need to be split.
    tab_texts: Dict[int, str] = {}
    if download_mode == "all_at_once" and ext.lower() == ".md" and len(tabs) > 1:
        titles = [tab.title for tab in tabs]
        tab_texts = _get_tabs_from_whole_doc(credentials, doc_id, titles)
    for idx, (tab, tab_file) in enumerate(zip(tabs, tab_files)):
        if idx in tab_texts:
            hio.to_file(tab_file, tab_texts[idx])
            _LOG.info("Saved tab '%s' to '%s'", tab.tab_id, tab_file)
        else:
            _save_tab(credentials, doc_id, tab.tab_id, tab_file)
    return tab_files


# #############################################################################
# Script
# #############################################################################


def _main(parser: argparse.ArgumentParser) -> None:
    """
    Execute the script workflow.
    """
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    hgodrapi.parse_google_auth_arg(args)
    doc_id = hgodoapi.extract_doc_id(args.url)
    tab_name = _select_tab(args.backend, args.url, args.tabname, args.use_tab_id)
    if args.backend == "gws":
        _check_gws_authentication()
    # Determine the output file path.
    if args.output_file:
        output_file = args.output_file
    else:
        doc_name = _get_document_name(args.backend, doc_id)
        extension = args.extension.lstrip(".")
        filename = f"{_sanitize_filename(doc_name)}.{extension}"
        output_file = os.path.join(args.to_dir, filename)
    # Validate the format.
    mime_type = _get_format_from_suffix(output_file)
    if args.extract_images:
        hdbg.dassert_eq(
            mime_type,
            _FORMAT_MAP["md"],
            "--extract_images requires a Markdown output file",
        )
    # Create parent directories if needed.
    parent_dir = os.path.dirname(output_file)
    if parent_dir:
        hio.create_dir(parent_dir, incremental=True)
    # Download.
    if tab_name == _ALL_TABS:
        output_files = _download_all_tabs(
            args.url,
            output_file,
            overwrite=args.overwrite,
            download_mode=args.download_mode,
        )
    else:
        _check_output_files([output_file], args.overwrite)
        if tab_name == _WHOLE_DOC:
            _download_doc(args.backend, doc_id, mime_type, output_file)
        else:
            _download_one_tab(args.url, tab_name, output_file)
        output_files = [output_file]
    if args.extract_images:
        for file_name in output_files:
            _extract_images(file_name)
    _LOG.info("Download complete")


def _parse() -> argparse.ArgumentParser:
    """
    Parse command-line arguments.
    """
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    parser.add_argument(
        "--url",
        action="store",
        required=True,
        help="URL of the Google Docs document",
    )
    tab_group = parser.add_mutually_exclusive_group()
    tab_group.add_argument(
        "--tabname",
        action="store",
        default=_WHOLE_DOC,
        help="Name of the tab to read, `%s` for one file per tab, or `%s` for "
        "the whole document in one file" % (_ALL_TABS, _WHOLE_DOC),
    )
    tab_group.add_argument(
        "--use_tab_id",
        action="store_true",
        help="Read only the tab in the URL",
    )
    output_group = parser.add_mutually_exclusive_group(required=True)
    output_group.add_argument(
        "--output_file",
        action="store",
        default="",
        help="Path to the output file (with `--tabname %s`, the prefix of the "
        "output files)" % _ALL_TABS,
    )
    output_group.add_argument(
        "--to_dir",
        action="store",
        default="",
        help="Output directory (file name derived from the document name)",
    )
    parser.add_argument(
        "--extension",
        action="store",
        default="md",
        help="File extension when using --to_dir",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the output files if they already exist",
    )
    parser.add_argument(
        "--backend",
        action="store",
        choices=_BACKENDS,
        default="service_account",
        help="How to access Google Drive",
    )
    parser.add_argument(
        "--download_mode",
        action="store",
        choices=["all_at_once", "one_tab"],
        default="all_at_once",
        help="With `--tabname %s`, export the whole doc once and split it, or "
        "download one tab at a time" % _ALL_TABS,
    )
    parser.add_argument(
        "--extract_images",
        action="store_true",
        help="Save the images of a Markdown export in a '<name>.figs' dir",
    )
    hgodrapi.add_google_auth_arg(parser)
    hparser.add_verbosity_arg(parser)
    return parser


if __name__ == "__main__":
    _main(_parse())
