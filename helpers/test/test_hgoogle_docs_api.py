import unittest.mock as umock
from typing import List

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
