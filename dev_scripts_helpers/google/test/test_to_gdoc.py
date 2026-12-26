import os
import sys
import unittest.mock as umock
from typing import List

import helpers.hgoogle_docs_api as hgodoapi
import helpers.hio as hio
import helpers.hunit_test as hunitest

import dev_scripts_helpers.google.to_gdoc as dshgotogd

# #############################################################################
# Test__read_input_files
# #############################################################################


class Test__read_input_files(hunitest.TestCase):
    """
    Test `to_gdoc._read_input_files()`.
    """

    def test1(self) -> None:
        """
        Test that all the tab files are read in the order of their position.
        """
        # Prepare inputs.
        scratch_dir = self.get_scratch_space()
        hio.to_file(os.path.join(scratch_dir, "doc.1.Second.md"), "b")
        hio.to_file(os.path.join(scratch_dir, "doc.0.a%2Fb.md"), "a")
        hio.to_file(os.path.join(scratch_dir, "other.md"), "c")
        input_file = os.path.join(scratch_dir, "doc.md")
        # Prepare outputs.
        expected = [("a/b", "a"), ("Second", "b")]
        # Run test.
        actual = list(dshgotogd._read_input_files(input_file, "_ALL_").items())
        # Check outputs.
        self.assertEqual(actual, expected)


# #############################################################################
# Test__check_target_tabs
# #############################################################################


class Test__check_target_tabs(hunitest.TestCase):
    """
    Test `to_gdoc._check_target_tabs()`.
    """

    def test1(self) -> None:
        """
        Test that an existing tab is not replaced without overwrite.
        """
        # Prepare inputs.
        tabs = [hgodoapi.GdocTab("t.0", "Notes", 0, 2)]
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dshgotogd._check_target_tabs(tabs, ["Notes"], False)
        self.assertIn("use --overwrite", str(cm.exception))


# #############################################################################
# Test__main
# #############################################################################


class Test__main(hunitest.TestCase):
    """
    Test renaming and deleting tabs with `to_gdoc.py`.
    """

    def helper(self, options: List[str]) -> List[str]:
        """
        Run the script on a fake doc with the tabs `a` and `b`.

        :param options: options to add to `--url`
        :return: changes of the doc, in order
        """
        tabs = [
            hgodoapi.GdocTab("t.a", "a", 0, 2),
            hgodoapi.GdocTab("t.b", "b", 0, 2),
        ]
        actions: List[str] = []

        def _record(name: str) -> umock.Mock:
            return umock.patch.object(
                dshgotogd.hgodoapi,
                name,
                side_effect=lambda _, __, arg: actions.append(f"{name} {arg}"),
            )

        def _write_tab(_: None, __: str, tab_name: str, ___: str) -> str:
            actions.append(f"write {tab_name}")
            return "t.x"

        argv = ["to_gdoc.py", "--url", "https://docs.google.com/document/d/x"]
        argv += options
        with (
            umock.patch.object(sys, "argv", argv),
            umock.patch.object(dshgotogd.hdbg, "init_logger"),
            umock.patch.object(dshgotogd.hgodrapi, "get_credentials"),
            umock.patch.object(
                dshgotogd.hgodoapi, "get_tabs", return_value=tabs
            ),
            umock.patch.object(dshgotogd, "_write_tab", side_effect=_write_tab),
            _record("rename_tabs"),
            _record("delete_tabs"),
            _record("reorder_tabs"),
        ):
            dshgotogd._main(dshgotogd._parse())
        return actions

    def create_rename_file(self) -> str:
        """
        Create the file renaming the tab `a` to `new a`.
        """
        file_name = os.path.join(self.get_scratch_space(), "renames.csv")
        hio.to_file(file_name, '"a","new a"\n')
        return file_name

    def test1(self) -> None:
        """
        Test only renaming the tabs.
        """
        # Run test.
        actual = self.helper(["--rename_tabs_file", self.create_rename_file()])
        # Check outputs.
        self.assertEqual(actual, ["rename_tabs [('a', 'new a')]"])

    def test2(self) -> None:
        """
        Test renaming a tab, writing it, and deleting the other ones.
        """
        # Prepare inputs.
        input_file = os.path.join(self.get_scratch_space(), "doc.md")
        prefix = input_file[: -len(".md")]
        hio.to_file(f"{prefix}.0.new a.md", "text")
        options = ["--input_file", input_file, "--tabname", "_ALL_"]
        options += ["--rename_tabs_file", self.create_rename_file()]
        options += ["--delete_other_tabs"]
        # Prepare outputs.
        expected = [
            "rename_tabs [('a', 'new a')]",
            "write new a",
            "reorder_tabs ['new a']",
            "delete_tabs ['b']",
        ]
        # Run test.
        actual = self.helper(options)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test3(self) -> None:
        """
        Test that the other tabs are deleted only when writing all the tabs.
        """
        with self.assertRaises(AssertionError) as cm:
            self.helper(["--input_file", "a.md", "--delete_other_tabs"])
        self.assertIn("requires --tabname _ALL_", str(cm.exception))
