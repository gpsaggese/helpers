import json
import logging
import os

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
