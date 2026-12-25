"""
Read and write the tabs of Google Docs.

The Google Docs API must be enabled in the project of the credentials.

Import as:

import helpers.hgoogle_docs_api as hgodoapi
"""

import dataclasses
import logging
import re
import time
from typing import Any, Dict, List, Tuple

# Keep try-except to avoid `ModuleNotFoundError` in CI/CD (HelpersTask #1183).
try:
    import google.auth.transport.requests as goatrreq  # type: ignore[possibly-unbound]
    import googleapiclient.discovery as godisc  # type: ignore[possibly-unbound]
except ImportError:
    pass

import helpers.hdbg as hdbg
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hmarkdown_to_gdoc as hmatogdo
import helpers.hprint as hprint

_LOG = logging.getLogger(__name__)

# ID of the tab of a new Google Doc.
_FIRST_TAB_ID = "t.0"


@dataclasses.dataclass
class GdocTab:
    """
    Store the properties of a tab of a Google Doc.
    """

    tab_id: str
    title: str
    # 0 for a top-level tab, 1 for its child, etc.
    nesting_level: int
    # Index after the last character of the tab.
    end_index: int


def extract_doc_id(url: str) -> str:
    """
    Extract the document ID from a Google Docs URL.

    :param url: Google Docs URL
    :return: document ID
    """
    match = re.search(r"/document/d/([a-zA-Z0-9-_]+)", url)
    hdbg.dassert_is_not(
        match,
        None,
        "Invalid Google Docs URL format; expected /document/d/{ID}:",
        url,
    )
    doc_id = match.group(1)  # type: ignore
    return doc_id


def extract_tab_id(url: str) -> str:
    """
    Extract the tab ID from a Google Docs URL.

    E.g., `.../edit?tab=t.abc123` -> `t.abc123`

    :param url: Google Docs URL
    :return: tab ID, or an empty string if the URL has no tab
    """
    match = re.search(r"[?&#]tab=(t\.[a-zA-Z0-9_]+)", url)
    tab_id = match.group(1) if match else ""
    return tab_id


def get_tab_url(doc_id: str, tab_id: str) -> str:
    """
    Build the URL of a tab of a Google Doc.
    """
    return f"https://docs.google.com/document/d/{doc_id}/edit?tab={tab_id}"


# #############################################################################
# Docs API
# #############################################################################


def _get_docs_service(credentials: Any) -> Any:
    """
    Get the Google Docs service for the credentials.
    """
    service = godisc.build(  # type: ignore[possibly-unbound]
        "docs", "v1", credentials=credentials, cache_discovery=False
    )
    return service


def _batch_update(
    credentials: Any, doc_id: str, requests: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Apply all the requests to a Google Doc atomically.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param requests: requests of the `batchUpdate` method
    :return: response of the API
    """
    service = _get_docs_service(credentials)
    response = (
        service.documents()
        .batchUpdate(documentId=doc_id, body={"requests": requests})
        .execute()
    )
    return response


def _flatten_tabs(tabs: List[Dict[str, Any]]) -> List[GdocTab]:
    """
    Flatten the tree of tabs returned by the Docs API.

    :param tabs: `tabs` field of a document
    :return: tabs in the order in which they are shown, parents first
    """
    result = []
    for tab in tabs:
        properties = tab["tabProperties"]
        content = tab["documentTab"]["body"]["content"]
        result.append(
            GdocTab(
                properties["tabId"],
                properties["title"],
                properties.get("nestingLevel", 0),
                content[-1]["endIndex"],
            )
        )
        result.extend(_flatten_tabs(tab.get("childTabs", [])))
    return result


def get_tabs(credentials: Any, doc_id: str) -> List[GdocTab]:
    """
    Get all the tabs of a Google Doc.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :return: tabs in the order in which they are shown, parents first
    """
    service = _get_docs_service(credentials)
    document = (
        service.documents()
        .get(documentId=doc_id, includeTabsContent=True)
        .execute()
    )
    tabs = _flatten_tabs(document["tabs"])
    return tabs


def find_tabs(tabs: List[GdocTab], title: str) -> List[GdocTab]:
    """
    Find the tabs with a given title, since titles are not unique.
    """
    return [tab for tab in tabs if tab.title == title]


def add_tab(credentials: Any, doc_id: str, title: str) -> str:
    """
    Add a top-level tab at the end of a Google Doc.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param title: title of the new tab
    :return: ID of the new tab
    """
    request = {"addDocumentTab": {"tabProperties": {"title": title}}}
    response = _batch_update(credentials, doc_id, [request])
    tab_id = response["replies"][0]["addDocumentTab"]["tabProperties"]["tabId"]
    return tab_id


def _get_tab_property_request(
    tab_id: str, field: str, value: Any
) -> Dict[str, Any]:
    """
    Build the request that changes one property of a tab.

    :param tab_id: ID of the tab
    :param field: name of the property, e.g., `title`
    :param value: new value of the property
    :return: request for the `batchUpdate` method
    """
    request = {
        "updateDocumentTabProperties": {
            "tabProperties": {"tabId": tab_id, field: value},
            "fields": field,
        }
    }
    return request


def _has_first_tab(tabs: List[GdocTab]) -> bool:
    """
    Check whether a Google Doc still has its first default tab `t.0`.

    Without it, the Docs API fails with HTTP 500 to change the properties of any
    tab, e.g., to rename or move it. Adding, writing and deleting tabs work.

    :param tabs: tabs of the document
    """
    return any(tab.tab_id == _FIRST_TAB_ID for tab in tabs)


def rename_tab(credentials: Any, doc_id: str, tab_id: str, title: str) -> None:
    """
    Change the title of a tab.
    """
    request = _get_tab_property_request(tab_id, "title", title)
    _batch_update(credentials, doc_id, [request])


def rename_tabs(
    credentials: Any,
    doc_id: str,
    renames: List[Tuple[str, str]],
    *,
    dry_run: bool = False,
) -> None:
    """
    Rename tabs of a Google Doc, keeping their IDs.

    All the tabs are renamed with a single atomic request.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param renames: `(old_name, new_name)` for each tab to rename, as in
        `hgodrapi.get_tab_renames()`
    :param dry_run: only report the renames
    """
    _LOG.debug(hprint.to_str("doc_id renames dry_run"))
    tabs = get_tabs(credentials, doc_id)
    title_to_tab_id = {tab.title: tab.tab_id for tab in tabs}
    pending_renames = hgodrapi.get_tab_renames(
        [tab.title for tab in tabs], renames
    )
    if pending_renames:
        # Fail with a clear message, instead of the HTTP 500 of the API.
        hdbg.dassert(
            _has_first_tab(tabs),
            "The Docs API can't rename the tabs of a Doc without its first tab "
            "'%s': rename them in the web UI",
            _FIRST_TAB_ID,
        )
    hgodrapi.log_tab_renames(pending_renames, dry_run=dry_run)
    requests = [
        _get_tab_property_request(title_to_tab_id[old_name], "title", new_name)
        for old_name, new_name in pending_renames
    ]
    if requests and not dry_run:
        _batch_update(credentials, doc_id, requests)


def get_delete_tab_ids(tabs: List[GdocTab], titles: List[str]) -> List[str]:
    """
    Get the IDs of the tabs to delete to remove the tabs with some titles.

    Deleting a tab deletes also its child tabs, so the function fails if a child
    of a tab to delete is not in `titles`.

    :param tabs: tabs of the document, as returned by `get_tabs()`
    :param titles: titles of the tabs to delete
    :return: IDs of the tabs to delete, without the children of these tabs
    """
    tab_ids = []
    # Nesting level of the tab being deleted, while visiting its children.
    deleted_level = -1
    for tab in tabs:
        if deleted_level >= 0 and tab.nesting_level > deleted_level:
            hdbg.dassert_in(
                tab.title,
                titles,
                "Can't keep the tab '%s', since its parent is deleted",
                tab.title,
            )
            continue
        deleted_level = -1
        if tab.title in titles:
            tab_ids.append(tab.tab_id)
            deleted_level = tab.nesting_level
    return tab_ids


def delete_tabs(credentials: Any, doc_id: str, titles: List[str]) -> None:
    """
    Delete the tabs of a Google Doc with some titles.

    All the tabs are deleted with a single atomic request.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param titles: titles of the tabs to delete
    """
    _LOG.debug(hprint.to_str("doc_id titles"))
    tabs = get_tabs(credentials, doc_id)
    hdbg.dassert(
        any(tab.title not in titles for tab in tabs),
        "Can't delete all the tabs of a Google Doc",
    )
    tab_ids = get_delete_tab_ids(tabs, titles)
    if tab_ids:
        _LOG.warning("Deleting tabs: %s", titles)
        if _FIRST_TAB_ID in tab_ids:
            _LOG.warning(
                "Deleting the first tab '%s': the API can't rename or move the "
                "tabs of this Doc anymore",
                _FIRST_TAB_ID,
            )
        requests = [{"deleteTab": {"tabId": tab_id}} for tab_id in tab_ids]
        _batch_update(credentials, doc_id, requests)


def reorder_tabs(credentials: Any, doc_id: str, titles: List[str]) -> None:
    """
    Set the order of the top-level tabs of a Google Doc.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param titles: titles of the tabs, in the desired order
        - The titles without a top-level tab are ignored
        - The top-level tabs that are not in `titles` are placed after the others
    """
    _LOG.debug(hprint.to_str("doc_id titles"))
    tabs = get_tabs(credentials, doc_id)
    top_tabs = [tab for tab in tabs if tab.nesting_level == 0]
    title_to_tab = {tab.title: tab for tab in top_tabs}
    ordered_tabs = [
        title_to_tab[title] for title in titles if title in title_to_tab
    ]
    # Don't change the document if the tabs are already in order.
    if top_tabs[: len(ordered_tabs)] == ordered_tabs:
        _LOG.debug("The tabs are already in order")
    elif not _has_first_tab(tabs):
        _LOG.warning(
            "Not reordering the tabs, since the Docs API can't move the tabs of "
            "a Doc without its first tab '%s': drag them in the web UI",
            _FIRST_TAB_ID,
        )
    else:
        _LOG.info("Reordering the tabs")
        # The requests run in order, so each tab moves after the ones already
        # in place.
        requests = [
            _get_tab_property_request(tab.tab_id, "index", idx)
            for idx, tab in enumerate(ordered_tabs)
        ]
        _batch_update(credentials, doc_id, requests)


def _get_clear_requests(tab_id: str, end_index: int) -> List[Dict[str, Any]]:
    """
    Build the requests that remove the content and the formatting of a tab.

    :param tab_id: ID of the tab
    :param end_index: index after the last character of the tab
    :return: requests for the `batchUpdate` method
    """
    requests: List[Dict[str, Any]] = []
    # The final newline of a tab can't be deleted.
    if end_index > 2:
        range_ = {"startIndex": 1, "endIndex": end_index - 1, "tabId": tab_id}
        requests.append({"deleteContentRange": {"range": range_}})
    # Reset the formatting of the remaining empty paragraph.
    range_ = {"startIndex": 1, "endIndex": 2, "tabId": tab_id}
    requests.append({"deleteParagraphBullets": {"range": range_}})
    requests.append(
        {
            "updateParagraphStyle": {
                "range": range_,
                "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                "fields": "namedStyleType,alignment,indentStart,indentFirstLine",
            }
        }
    )
    requests.append(
        {
            "updateTextStyle": {
                "range": range_,
                "textStyle": {},
                "fields": "bold,italic,underline,strikethrough,link,"
                "weightedFontFamily,fontSize,foregroundColor,backgroundColor",
            }
        }
    )
    return requests


def write_markdown_to_tab(
    credentials: Any, doc_id: str, tab: GdocTab, markdown: str
) -> None:
    """
    Replace the content of a tab with the formatted Markdown.

    The old content is removed and the new one is written in a single atomic
    request, so a failure leaves the tab unchanged.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param tab: tab to write
    :param markdown: Markdown text
    """
    requests = _get_clear_requests(tab.tab_id, tab.end_index)
    requests += hmatogdo.markdown_to_gdoc_requests(markdown, tab.tab_id)
    _batch_update(credentials, doc_id, requests)


# #############################################################################
# Export
# #############################################################################


def export_tab(
    credentials: Any, doc_id: str, tab_id: str, file_format: str
) -> bytes:
    """
    Export one tab of a Google Doc.

    The Drive and Docs APIs can't export a single tab, so this uses the export
    URL of the Google Docs web application, which is not documented.

    :param credentials: Google credentials object
    :param doc_id: ID of the document
    :param tab_id: ID of the tab, e.g., `t.0`
    :param file_format: extension of the format, e.g., `md` or `pdf`
    :return: content of the exported file
    """
    _LOG.debug(hprint.to_str("doc_id tab_id file_format"))
    session = goatrreq.AuthorizedSession(credentials)  # type: ignore[possibly-unbound]
    url = f"https://docs.google.com/document/d/{doc_id}/export"
    params = {"format": file_format, "tab": tab_id}
    response = session.get(url, params=params, timeout=60)
    # The server limits the rate of the requests, so wait and retry. The
    # delays add up to about 6 minutes, since a doc with many tabs needs one
    # request for each tab.
    delays_in_secs = (2, 4, 8, 16, 32, 60, 60, 60, 60, 60)
    for num_retry, delay_in_secs in enumerate(delays_in_secs, 1):
        if response.status_code != 429:
            break
        _LOG.warning(
            "Too many requests: retry %s/%s in %s secs",
            num_retry,
            len(delays_in_secs),
            delay_in_secs,
        )
        time.sleep(delay_in_secs)
        response = session.get(url, params=params, timeout=60)
    hdbg.dassert_eq(
        response.status_code,
        200,
        "Failed to export tab '%s' of document '%s'",
        tab_id,
        doc_id,
    )
    return response.content
