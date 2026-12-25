import unittest.mock as umock
from typing import Any, Callable, List

import pytest

import helpers.hgoogle_docs_api as hgodoapi
import helpers.hunit_test as hunitest

# #############################################################################
# Test_extract_tab_id
# #############################################################################


class Test_extract_tab_id(hunitest.TestCase):
    """
    Test `extract_tab_id()`.
    """

    def helper(self, url: str, expected: str) -> None:
        """
        Check the tab ID extracted from a URL.

        :param url: URL of a Google Doc
        :param expected: expected tab ID
        """
        # Run test.
        actual = hgodoapi.extract_tab_id(url)
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test a URL with a tab.
        """
        url = "https://docs.google.com/document/d/ABC/edit?tab=t.4gq#heading=h.1"
        self.helper(url, "t.4gq")

    def test2(self) -> None:
        """
        Test a URL without a tab.
        """
        url = "https://docs.google.com/document/d/ABC/edit"
        self.helper(url, "")


# #############################################################################
# Test__flatten_tabs
# #############################################################################


class Test__flatten_tabs(hunitest.TestCase):
    """
    Test `_flatten_tabs()`.
    """

    def test1(self) -> None:
        """
        Test that the child tabs come after their parent.
        """

        # Prepare inputs.
        def _tab(tab_id: str, level: int) -> dict:
            return {
                "tabProperties": {
                    "tabId": tab_id,
                    "title": tab_id.upper(),
                    "nestingLevel": level,
                },
                "documentTab": {"body": {"content": [{"endIndex": 2}]}},
            }

        parent = _tab("a", 0)
        parent["childTabs"] = [_tab("b", 1)]
        tabs = [parent, _tab("c", 0)]
        # Prepare outputs.
        expected = [
            hgodoapi.GdocTab("a", "A", 0, 2),
            hgodoapi.GdocTab("b", "B", 1, 2),
            hgodoapi.GdocTab("c", "C", 0, 2),
        ]
        # Run test.
        actual = hgodoapi._flatten_tabs(tabs)
        # Check outputs.
        self.assertEqual(actual, expected)


# #############################################################################
# Test__get_clear_requests
# #############################################################################


class Test__get_clear_requests(hunitest.TestCase):
    """
    Test `_get_clear_requests()`.
    """

    def helper(self, end_index: int, expected: int) -> None:
        """
        Check the number of deletions needed to clear a tab.

        :param end_index: index after the last character of the tab
        :param expected: expected number of deletions
        """
        # Run test.
        requests = hgodoapi._get_clear_requests("t.0", end_index)
        actual = sum("deleteContentRange" in request for request in requests)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test that an empty tab has nothing to delete.
        """
        self.helper(2, 0)

    def test2(self) -> None:
        """
        Test that a tab with text is cleared.
        """
        self.helper(10, 1)


# #############################################################################
# Test_export_tab
# #############################################################################


class Test_export_tab(hunitest.TestCase):
    """
    Test `hgodoapi.export_tab()`.
    """

    def helper(self, status_codes: List[int], expected: List[int]) -> None:
        """
        Export a tab from a fake server and check the waits between requests.

        :param status_codes: status codes of the responses, in order
        :param expected: expected delays in secs
        """
        pytest.importorskip("google.auth.transport.requests")
        # Prepare inputs.
        responses = [
            umock.Mock(status_code=status_code, content=b"text")
            for status_code in status_codes
        ]
        # Run test.
        with (
            umock.patch.object(
                hgodoapi.goatrreq, "AuthorizedSession"
            ) as session_class,
            umock.patch.object(hgodoapi.time, "sleep") as sleep,
        ):
            session_class.return_value.get.side_effect = responses
            content = hgodoapi.export_tab(None, "doc_id", "t.0", "md")
        # Check outputs.
        self.assertEqual(content, b"text")
        actual = [call.args[0] for call in sleep.call_args_list]
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test that the delays grow up to a cap while the server limits the rate.
        """
        # Prepare inputs.
        status_codes = [429] * 7 + [200]
        # Prepare outputs.
        expected = [2, 4, 8, 16, 32, 60, 60]
        # Run test and check outputs.
        self.helper(status_codes, expected)

    def test2(self) -> None:
        """
        Test that there is no wait without a limit.
        """
        # Prepare inputs.
        status_codes = [200]
        # Prepare outputs.
        expected: List[int] = []
        # Run test and check outputs.
        self.helper(status_codes, expected)


# #############################################################################
# Test_get_delete_tab_ids
# #############################################################################


def _get_nested_tabs() -> List[hgodoapi.GdocTab]:
    """
    Get the tabs `a`, `b` with the child `c`, and `d`.
    """
    tabs = [
        hgodoapi.GdocTab("t.0", "a", 0, 2),
        hgodoapi.GdocTab("t.b", "b", 0, 2),
        hgodoapi.GdocTab("t.c", "c", 1, 2),
        hgodoapi.GdocTab("t.d", "d", 0, 2),
    ]
    return tabs


class Test_get_delete_tab_ids(hunitest.TestCase):
    """
    Test `get_delete_tab_ids()`.
    """

    def test1(self) -> None:
        """
        Test that the children of a deleted tab are not deleted again.
        """
        # Run test.
        actual = hgodoapi.get_delete_tab_ids(
            _get_nested_tabs(), ["b", "c", "d"]
        )
        # Check outputs.
        self.assertEqual(actual, ["t.b", "t.d"])

    def test2(self) -> None:
        """
        Test that the parent of a tab to keep can't be deleted.
        """
        with self.assertRaises(AssertionError) as cm:
            hgodoapi.get_delete_tab_ids(_get_nested_tabs(), ["b"])
        self.assertIn("since its parent is deleted", str(cm.exception))


# #############################################################################
# Test_tab_requests
# #############################################################################


class Test_tab_requests(hunitest.TestCase):
    """
    Test the requests sent to rename, delete and reorder the tabs.
    """

    def helper(
        self, func: Callable[..., None], *args: Any, **kwargs: Any
    ) -> List[Any]:
        """
        Run a function on a fake doc with the tabs `a`, `b`, `c`, `d`.

        :param func: function changing the tabs
        :return: requests of each update of the doc
        """
        updates: List[Any] = []
        with (
            umock.patch.object(
                hgodoapi, "get_tabs", return_value=_get_nested_tabs()
            ),
            umock.patch.object(
                hgodoapi,
                "_batch_update",
                side_effect=lambda _, __, requests: updates.append(requests),
            ),
        ):
            func(None, "doc", *args, **kwargs)
        return updates

    def test1(self) -> None:
        """
        Test that a tab is renamed by its ID.
        """
        # Prepare outputs.
        properties = {"tabId": "t.0", "title": "new a"}
        expected = [
            [
                {
                    "updateDocumentTabProperties": {
                        "tabProperties": properties,
                        "fields": "title",
                    }
                }
            ]
        ]
        # Run test.
        actual = self.helper(hgodoapi.rename_tabs, [("a", "new a")])
        # Check outputs.
        self.assertEqual(actual, expected)

    def test2(self) -> None:
        """
        Test that a dry run does not change the doc.
        """
        actual = self.helper(
            hgodoapi.rename_tabs, [("a", "new a")], dry_run=True
        )
        self.assertEqual(actual, [])

    def test3(self) -> None:
        """
        Test deleting a tab.
        """
        actual = self.helper(hgodoapi.delete_tabs, ["d"])
        self.assertEqual(actual, [[{"deleteTab": {"tabId": "t.d"}}]])

    def test4(self) -> None:
        """
        Test that the top-level tabs are moved in order.
        """
        # Run test.
        updates = self.helper(hgodoapi.reorder_tabs, ["d", "missing", "a"])
        actual = [
            request["updateDocumentTabProperties"]["tabProperties"]
            for request in updates[0]
        ]
        # Check outputs.
        expected = [{"tabId": "t.d", "index": 0}, {"tabId": "t.0", "index": 1}]
        self.assertEqual(actual, expected)

    def test5(self) -> None:
        """
        Test that tabs already in order are not changed.
        """
        actual = self.helper(hgodoapi.reorder_tabs, ["a", "b", "d"])
        self.assertEqual(actual, [])

    def test6(self) -> None:
        """
        Test a Doc without its first tab, whose tabs the API can't change.
        """
        # Prepare inputs.
        tabs = _get_nested_tabs()[1:]
        # Run test and check outputs.
        with (
            umock.patch.object(hgodoapi, "get_tabs", return_value=tabs),
            umock.patch.object(hgodoapi, "_batch_update") as mock_update,
        ):
            with self.assertRaises(AssertionError) as cm:
                hgodoapi.rename_tabs(None, "doc", [("b", "new b")])
            hgodoapi.reorder_tabs(None, "doc", ["d", "b"])
        self.assertIn("rename them in the web UI", str(cm.exception))
        mock_update.assert_not_called()

