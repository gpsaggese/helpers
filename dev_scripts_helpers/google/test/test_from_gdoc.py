import json
import logging
import os
import unittest.mock as umock
from typing import List

import helpers.hgoogle_docs_api as hgodoapi
import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hunit_test as hunitest

import dev_scripts_helpers.google.from_gdoc as dshgofrgd

_LOG = logging.getLogger(__name__)


# #############################################################################
# Test__run_gws
# #############################################################################


class Test__run_gws(hunitest.TestCase):
    """
    Test `from_gdoc._run_gws()`.
    """

    def test1(self) -> None:
        """
        Test that the output of a successful command is returned.
        """
        # Prepare inputs.
        cmd = "echo hello"
        # Prepare outputs.
        expected = "hello"
        # Run test.
        actual = dshgofrgd._run_gws(cmd)
        # Check outputs.
        self.assert_equal(actual.strip(), expected)

    def test2(self) -> None:
        """
        Test that an authorization error asks to run `gws auth login`.
        """
        # Prepare inputs.
        cmd = """echo '{"reason": "authError"}'; exit 1"""
        # Prepare outputs.
        expected = "please run: gws auth login"
        # Run test.
        with self.assertRaises(PermissionError) as cm:
            dshgofrgd._run_gws(cmd)
        # Check outputs.
        self.assertIn(expected, str(cm.exception))


# #############################################################################
# Test__extract_images
# #############################################################################


class Test__extract_images(hunitest.TestCase):
    """
    Test `from_gdoc._extract_images()`.
    """

    def helper(self, file_name: str, txt: str, expected: str) -> str:
        """
        Run `_extract_images()` on a Markdown file and check its content.

        :param file_name: name of the Markdown file to create
        :param txt: content of the Markdown file
        :param expected: expected content after the extraction
        :return: dir storing the Markdown file
        """
        # Prepare inputs.
        scratch_dir = self.get_scratch_space()
        md_file = os.path.join(scratch_dir, file_name)
        hio.to_file(md_file, hprint.dedent(txt))
        # Run test.
        dshgofrgd._extract_images(md_file)
        # Check outputs.
        actual = hio.from_file(md_file)
        self.assert_equal(actual, hprint.dedent(expected))
        return scratch_dir

    def test1(self) -> None:
        """
        Test that images of different types are saved and links updated.
        """
        # Prepare inputs.
        file_name = "doc.md"
        # "aGVsbG8=" and "d29ybGQ=" are "hello" and "world" in base64.
        txt = """
        ![][image1]
        ![][image2]

        [image1]: <data:image/png;base64,aGVsbG8=>
        [image2]: <data:image/jpeg;base64,d29ybGQ=>
        """
        # Prepare outputs.
        expected = """
        ![][image1]
        ![][image2]

        [image1]: <doc.figs/image1.png>
        [image2]: <doc.figs/image2.jpg>
        """
        # Run test.
        scratch_dir = self.helper(file_name, txt, expected)
        # Check outputs.
        figs_dir = os.path.join(scratch_dir, "doc.figs")
        with open(os.path.join(figs_dir, "image1.png"), "rb") as f:
            self.assertEqual(f.read(), b"hello")
        with open(os.path.join(figs_dir, "image2.jpg"), "rb") as f:
            self.assertEqual(f.read(), b"world")

    def test2(self) -> None:
        """
        Test that a file without images is unchanged and no dir is created.
        """
        # Prepare inputs.
        file_name = "doc.md"
        txt = """
        # Title

        [link]: <https://example.com>
        """
        # Prepare outputs.
        expected = txt
        # Run test.
        scratch_dir = self.helper(file_name, txt, expected)
        # Check outputs.
        figs_dir = os.path.join(scratch_dir, "doc.figs")
        self.assertFalse(os.path.exists(figs_dir))


# #############################################################################
# Test__parse_claude_output
# #############################################################################


class Test__parse_claude_output(hunitest.TestCase):
    """
    Test `from_gdoc._parse_claude_output()`.
    """

    def helper(self, is_error: bool) -> str:
        """
        Build the output of `claude` with a call to the tool `my_tool`.

        :param is_error: whether the tool call fails
        :return: output with one JSON event per line, plus a warning
        """
        tool_use = {"type": "tool_use", "id": "id1", "name": "my_tool"}
        tool_result = {
            "type": "tool_result",
            "tool_use_id": "id1",
            "is_error": is_error,
            "content": [{"type": "text", "text": "saved to /tmp/doc.md"}],
        }
        events = [
            {"type": "system"},
            {"type": "assistant", "message": {"content": [tool_use]}},
            {"type": "user", "message": {"content": [tool_result]}},
        ]
        lines = ["Warning: not an event"]
        lines.extend(json.dumps(event) for event in events)
        output = "\n".join(lines)
        return output

    def test1(self) -> None:
        """
        Test that the result of a successful call is returned.
        """
        # Prepare inputs.
        output = self.helper(False)
        # Prepare outputs.
        expected = ["saved to /tmp/doc.md"]
        # Run test.
        actual = dshgofrgd._parse_claude_output(output, "my_tool")
        # Check outputs.
        self.assertEqual(actual, expected)

    def test2(self) -> None:
        """
        Test that a failed call raises an error.
        """
        # Prepare inputs.
        output = self.helper(True)
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dshgofrgd._parse_claude_output(output, "my_tool")
        self.assertIn("No successful result", str(cm.exception))


# #############################################################################
# Test__select_tab
# #############################################################################


class Test__select_tab(hunitest.TestCase):
    """
    Test `from_gdoc._select_tab()`.
    """

    def helper(
        self, backend: str, tab_name: str, use_tab_id: bool, expected: str
    ) -> None:
        """
        Check what is downloaded from a URL with a tab.

        :param backend: backend to use
        :param tab_name: value of `--tabname`
        :param use_tab_id: value of `--use_tab_id`
        :param expected: expected selection
        """
        # Prepare inputs.
        url = "https://docs.google.com/document/d/ABC/edit?tab=t.1"
        # Run test.
        actual = dshgofrgd._select_tab(backend, url, tab_name, use_tab_id)
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that `service_account` keeps the requested tab.
        """
        self.helper("service_account", "Notes", False, "Notes")

    def test2(self) -> None:
        """
        Test that the tab in the URL is ignored by default.
        """
        self.helper("service_account", "_WHOLE_", False, "_WHOLE_")

    def test3(self) -> None:
        """
        Test that `--use_tab_id` selects the tab in the URL.
        """
        self.helper("service_account", "_WHOLE_", True, "")

    def test4(self) -> None:
        """
        Test that the other backends can't select a tab.
        """
        with self.assertRaises(AssertionError):
            self.helper("gws", "Notes", False, "")


# #############################################################################
# Test__split_whole_doc
# #############################################################################


class Test__split_whole_doc(hunitest.TestCase):
    """
    Test `from_gdoc._split_whole_doc()`.
    """

    def helper(
        self, markdown: str, titles: List[str], expected: List[str]
    ) -> None:
        """
        Split an export and check the content of the tabs.

        :param markdown: export of the whole doc
        :param titles: titles of the tabs
        :param expected: expected content of the tabs
        """
        markdown = hprint.dedent(markdown)
        # Run test.
        actual = dshgofrgd._split_whole_doc(markdown, titles)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))

    def test1(self) -> None:
        """
        Test headings with bold and escaped characters.
        """
        # Prepare inputs.
        markdown = r"""
        # **First tab**

        a

        # A\_B

        ## First tab
        """
        titles = ["First tab", "A_B"]
        # Prepare outputs.
        expected = ["# **First tab**\n\na", "# A\\_B\n\n## First tab"]
        # Run test and check outputs.
        self.helper(markdown, titles, expected)

    def test2(self) -> None:
        """
        Test that an export with a missing heading is not split.
        """
        # Prepare inputs.
        markdown = """
        # **A**
        """
        titles = ["A", "B"]
        # Prepare outputs.
        expected: List[str] = []
        # Run test and check outputs.
        self.helper(markdown, titles, expected)

    def test3(self) -> None:
        """
        Test that an export with two headings with the title of a tab is not
        split.
        """
        # Prepare inputs.
        markdown = """
        # **A**
        # **B**
        # **B**
        """
        titles = ["A", "B"]
        # Prepare outputs.
        expected: List[str] = []
        # Run test and check outputs.
        self.helper(markdown, titles, expected)

    def test4(self) -> None:
        """
        Test that an export with headings in the wrong order is not split.
        """
        # Prepare inputs.
        markdown = """
        # **B**
        # **A**
        """
        titles = ["A", "B"]
        # Prepare outputs.
        expected: List[str] = []
        # Run test and check outputs.
        self.helper(markdown, titles, expected)

    def test5(self) -> None:
        """
        Test that an export with text before the first tab is not split.
        """
        # Prepare inputs.
        markdown = """
        intro
        # **A**
        # **B**
        """
        titles = ["A", "B"]
        # Prepare outputs.
        expected: List[str] = []
        # Run test and check outputs.
        self.helper(markdown, titles, expected)


# #############################################################################
# Test__is_complete_tab
# #############################################################################


class Test__is_complete_tab(hunitest.TestCase):
    """
    Test `from_gdoc._is_complete_tab()`.
    """

    def helper(self, markdown: str, expected: bool) -> None:
        """
        Check whether a part of the export has all the content of a tab.

        :param markdown: content of the tab
        :param expected: expected result
        """
        # Run test.
        actual = dshgofrgd._is_complete_tab(markdown)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test a tab with a web link and brackets.
        """
        # Prepare inputs.
        markdown = "- [ ] See [a](https://a.com) and f()"
        # Prepare outputs.
        expected = True
        # Run test and check outputs.
        self.helper(markdown, expected)

    def test2(self) -> None:
        """
        Test a tab with an emptied link to another tab.
        """
        # Prepare inputs.
        markdown = "See [a]()."
        # Prepare outputs.
        expected = False
        # Run test and check outputs.
        self.helper(markdown, expected)

    def test3(self) -> None:
        """
        Test a tab with a reference to an image.
        """
        # Prepare inputs.
        markdown = "![][image1]"
        # Prepare outputs.
        expected = False
        # Run test and check outputs.
        self.helper(markdown, expected)

    def test4(self) -> None:
        """
        Test a tab followed by the definitions of the images of the doc.
        """
        # Prepare inputs.
        markdown = "text\n\n[image1]: <data:image/png;base64,abc>"
        # Prepare outputs.
        expected = False
        # Run test and check outputs.
        self.helper(markdown, expected)


# #############################################################################
# Test__download_all_tabs
# #############################################################################


class Test__download_all_tabs(hunitest.TestCase):
    """
    Test `from_gdoc._download_all_tabs()`, replacing Google.
    """

    def helper(
        self, whole_doc: str, download_mode: str, expected: str
    ) -> None:
        """
        Download a fake doc with the tabs `A` and `B`.

        :param whole_doc: Markdown export of the whole doc
        :param download_mode: value of `--download_mode`
        :param expected: expected requests and content of the files
        """
        # Prepare inputs.
        whole_doc = hprint.dedent(whole_doc)
        output_file = os.path.join(self.get_scratch_space(), "doc.md")
        url = "https://docs.google.com/document/d/abc/edit"
        tabs = [
            hgodoapi.GdocTab("t.a", "A", 0, 2),
            hgodoapi.GdocTab("t.b", "B", 0, 2),
        ]
        requests: List[str] = []

        def _export_doc(*args: str) -> bytes:
            requests.append("whole doc")
            return whole_doc.encode()

        def _export_tab(*args: str) -> bytes:
            requests.append(f"tab {args[2]}")
            return f"alone {args[2]}".encode()

        # Run test.
        with (
            umock.patch.object(dshgofrgd.hgodrapi, "get_credentials"),
            umock.patch.object(
                dshgofrgd.hgodoapi, "get_tabs", return_value=tabs
            ),
            umock.patch.object(
                dshgofrgd.hgodrapi,
                "export_google_file",
                side_effect=_export_doc,
            ),
            umock.patch.object(
                dshgofrgd.hgodoapi, "export_tab", side_effect=_export_tab
            ),
        ):
            files = dshgofrgd._download_all_tabs(
                url, output_file, download_mode=download_mode
            )
        # Check outputs.
        actual = requests + [repr(hio.from_file(f)) for f in files]
        self.assert_equal("\n".join(actual), expected, dedent=True)

    def test1(self) -> None:
        """
        Test that only the tab with an emptied link is downloaded alone.
        """
        # Prepare inputs.
        whole_doc = """
        # **A**
        a
        # **B**
        [x]()
        """
        download_mode = "all_at_once"
        # Prepare outputs.
        expected = r"""
        whole doc
        tab t.b
        '# **A**\na'
        'alone t.b'
        """
        # Run test and check outputs.
        self.helper(whole_doc, download_mode, expected)

    def test2(self) -> None:
        """
        Test that all the tabs are downloaded alone if the doc can't be split.
        """
        # Prepare inputs.
        whole_doc = """
        # **A**
        """
        download_mode = "all_at_once"
        # Prepare outputs.
        expected = r"""
        whole doc
        tab t.a
        tab t.b
        'alone t.a'
        'alone t.b'
        """
        # Run test and check outputs.
        self.helper(whole_doc, download_mode, expected)

    def test3(self) -> None:
        """
        Test that with `one_tab` the whole doc is not exported.
        """
        # Prepare inputs.
        whole_doc = ""
        download_mode = "one_tab"
        # Prepare outputs.
        expected = r"""
        tab t.a
        tab t.b
        'alone t.a'
        'alone t.b'
        """
        # Run test and check outputs.
        self.helper(whole_doc, download_mode, expected)

