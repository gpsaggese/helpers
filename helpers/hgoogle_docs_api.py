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
from typing import Any, Dict, List

# Keep try-except to avoid `ModuleNotFoundError` in CI/CD (HelpersTask #1183).
try:
    import google.auth.transport.requests as goatrreq  # type: ignore[possibly-unbound]
    import googleapiclient.discovery as godisc  # type: ignore[possibly-unbound]
except ImportError:
    pass

import helpers.hdbg as hdbg
import helpers.hmarkdown_to_gdoc as hmatogdo
import helpers.hprint as hprint

_LOG = logging.getLogger(__name__)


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


def rename_tab(credentials: Any, doc_id: str, tab_id: str, title: str) -> None:
    """
    Change the title of a tab.
    """
    request = {
        "updateDocumentTabProperties": {
            "tabProperties": {"tabId": tab_id, "title": title},
            "fields": "title",
        }
    }
    _batch_update(credentials, doc_id, [request])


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
