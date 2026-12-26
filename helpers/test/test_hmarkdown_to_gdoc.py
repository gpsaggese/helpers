from typing import Any, Dict, List, Tuple

import helpers.hmarkdown_to_gdoc as hmatogdo
import helpers.hprint as hprint
import helpers.hunit_test as hunitest


def _get_requests(markdown: str, kind: str) -> List[Dict[str, Any]]:
    """
    Convert Markdown and return the requests of one kind.

    :param markdown: indented Markdown text
    :param kind: kind of request, e.g., `insertText`
    :return: bodies of the requests of that kind
    """
    requests = hmatogdo.markdown_to_gdoc_requests(hprint.dedent(markdown), "t.0")
    return [request[kind] for request in requests if kind in request]


def _get_inserts(markdown: str) -> List[Tuple[int, str]]:
    """
    Return the index and the text of each inserted text.
    """
    return [
        (request["location"]["index"], request["text"])
        for request in _get_requests(markdown, "insertText")
    ]


# #############################################################################
# Test_markdown_to_gdoc_requests
# #############################################################################


class Test_markdown_to_gdoc_requests(hunitest.TestCase):
    """
    Test `markdown_to_gdoc_requests()`.
    """

    def test1(self) -> None:
        """
        Test that the indices count UTF-16 code units.
        """
        # Prepare inputs. The emoji takes 2 code units.
        markdown = """
        # A 😀

        text
        """
        # Prepare outputs.
        expected = [(1, "A 😀\n"), (6, "text\n")]
        # Run test.
        actual = _get_inserts(markdown)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test2(self) -> None:
        """
        Test that a bold word gets its text style on the right range.
        """
        # Prepare inputs.
        markdown = "a **bc** d"
        # Prepare outputs.
        expected = [
            {
                "range": {"startIndex": 3, "endIndex": 5, "tabId": "t.0"},
                "textStyle": {"bold": True},
                "fields": "bold",
            }
        ]
        # Run test.
        actual = _get_requests(markdown, "updateTextStyle")
        # Check outputs.
        self.assertEqual(actual, expected)

    def test3(self) -> None:
        """
        Test that nested lists use tabs and bullets are created from the end.
        """
        # Prepare inputs.
        markdown = """
        - a
          - b

        text

        1. c
        """
        # Prepare outputs.
        expected_inserts = [(1, "a\n"), (3, "\tb\n"), (6, "text\n"), (11, "c\n")]
        expected_bullets = [
            (11, 13, "NUMBERED_DECIMAL_ALPHA_ROMAN"),
            (1, 6, "BULLET_DISC_CIRCLE_SQUARE"),
        ]
        # Run test.
        actual_inserts = _get_inserts(markdown)
        actual_bullets = [
            (
                request["range"]["startIndex"],
                request["range"]["endIndex"],
                request["bulletPreset"],
            )
            for request in _get_requests(markdown, "createParagraphBullets")
        ]
        # Check outputs.
        self.assertEqual(actual_inserts, expected_inserts)
        self.assertEqual(actual_bullets, expected_bullets)

    def test4(self) -> None:
        """
        Test the indices of the cells of a table and of the following text.
        """
        # Prepare inputs.
        markdown = """
        | a | b |
        |---|---|
        | c | d |

        end
        """
        # Prepare outputs.
        expected = [(5, "a"), (8, "b"), (12, "c"), (15, "d"), (18, "end\n")]
        # Run test.
        actual = _get_inserts(markdown)
        # Check outputs.
        self.assertEqual(actual, expected)
