import datetime
import os
import shlex
import sys
import unittest.mock as umock
from typing import Dict, List, Optional, Tuple

import pytest

# Skip this test suite if the dependency of `sync_gdoc.py` is not installed.
pytest.importorskip("markdown_it")

import helpers.hgoogle_docs_api as hgodoapi
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hio as hio
import helpers.hunit_test as hunitest

import dev_scripts_helpers.google.sync_gdoc as dshgosygd
import dev_scripts_helpers.google.sync_utils as dshgosyut

_URL = "https://docs.google.com/document/d/abc/edit"


# #############################################################################
# Test__get_tab_name
# #############################################################################


class Test__get_tab_name(hunitest.TestCase):
    """
    Test `sync_gdoc._get_tab_name()`.
    """

    def test1(self) -> None:
        """
        Test that the tab is selected by the ID in the URL.
        """
        # Prepare inputs.
        tabs = [
            hgodoapi.GdocTab("t.0", "First", 0, 10),
            hgodoapi.GdocTab("t.1", "Second", 0, 10),
        ]
        # Run test.
        with umock.patch.object(
            dshgosygd.hgodoapi, "get_tabs", return_value=tabs
        ):
            actual = dshgosygd._get_tab_name(None, f"{_URL}?tab=t.1")
        # Check outputs.
        self.assert_equal(actual, "Second")


# #############################################################################
# Test__sync
# #############################################################################


class Test__sync(hunitest.TestCase):
    """
    Test `sync_gdoc._sync()`, replacing Google Drive, the scripts and the
    terminal.
    """

    def get_prefix(self) -> str:
        """
        Get the prefix of the local files, in a dir that doesn't exist yet.
        """
        return os.path.join(self.get_scratch_space(), "new_dir", "doc.md")

    def get_local_files(self) -> Dict[str, str]:
        """
        Get the content of all the local files storing tabs.

        :return: map from `<ID>.<tab_name>` to the content of the file
        """
        files = hgodrapi.get_tab_files(
            self.get_prefix(), ".md", allow_empty=True
        )
        local_files = {
            f"{tab_id}.{tab_name}": hio.from_file(file_name)
            for tab_id, tab_name, file_name in files
        }
        return local_files

    def helper(
        self,
        local_tabs: List[Tuple[str, str]],
        remote_tabs: List[Tuple[str, str]],
        *,
        saved_text: Optional[str] = None,
        answer: bool = False,
        accept: str = "",
        download_mode: str = "all_at_once",
        tab_name: str = "_ALL_",
        renames: str = "",
        delete_other_tabs: bool = False,
        dry_run: bool = False,
    ) -> Tuple[List[str], Dict[str, str]]:
        """
        Sync some local files with a fake Google Doc.

        :param local_tabs: `(tab_name, content)` of the local files
        :param remote_tabs: `(tab_name, content)` of the tabs of the fake doc
        :param saved_text: text saved in the local file by the fake `vimdiff`,
            or `None` to leave the file as it is
        :param answer: answer to the confirmation questions
        :param accept: value of `--accept`
        :param download_mode: value of `--download_mode`
        :param tab_name: value of `--tabname`
        :param renames: content of the file of `--rename_tabs_file`
        :param delete_other_tabs: value of `--delete_other_tabs`
        :param dry_run: value of `--dry_run`
        :return: external actions that were run, in order, and the map from the
            tab name to the uploaded content
        """
        prefix = self.get_prefix()
        for tab_id, (name, text) in enumerate(local_tabs):
            file_name = hgodrapi.get_tab_file_name(prefix, tab_id, name, ".md")
            hio.to_file(file_name, text)
        input_file = prefix
        if tab_name != "_ALL_":
            input_file = hgodrapi.get_tab_file_name(prefix, 0, tab_name, ".md")
        actions: List[str] = []
        uploaded: Dict[str, str] = {}

        def _system(cmd: str, **kwargs: bool) -> int:
            args = shlex.split(cmd)
            script_name = os.path.basename(args[0])
            actions.append(script_name)
            if script_name == "from_gdoc.py":
                self.assertEqual(
                    args[args.index("--download_mode") + 1], download_mode
                )
                tmp_prefix = args[args.index("--output_file") + 1]
                for tab_id, (name, text) in enumerate(remote_tabs):
                    file_name = hgodrapi.get_tab_file_name(
                        tmp_prefix, tab_id, name, ".md"
                    )
                    hio.to_file(file_name, text)
            else:
                upload_prefix = args[args.index("--input_file") + 1]
                for _, name, file_name in hgodrapi.get_tab_files(
                    upload_prefix, ".md"
                ):
                    uploaded[name] = hio.from_file(file_name)
            return 0

        def _vimdiff(cmd: str) -> int:
            args = shlex.split(cmd)
            actions.append(f"{args[0]} {os.path.basename(args[1])}")
            if saved_text is not None:
                hio.to_file(args[1], saved_text)
            return 0

        def _rename(
            _: None,
            __: str,
            tab_renames: List[Tuple[str, str]],
            *,
            dry_run: bool,
        ) -> None:
            actions.append(f"rename {tab_renames}")
            if not dry_run:
                new_names = dict(tab_renames)
                remote_tabs[:] = [
                    (new_names.get(name, name), text)
                    for name, text in remote_tabs
                ]

        def _record(name: str) -> umock.Mock:
            return umock.patch.object(
                dshgosygd.hgodoapi,
                f"{name}_tabs",
                side_effect=lambda _, __, titles: actions.append(
                    f"{name} {titles}"
                ),
            )

        rename_tabs_file = ""
        if renames:
            rename_tabs_file = os.path.join(
                self.get_scratch_space(), "renames.csv"
            )
            hio.to_file(rename_tabs_file, renames)
        time1 = datetime.datetime(2026, 1, 1, tzinfo=datetime.UTC)
        with (
            umock.patch.object(
                dshgosygd.hgodrapi,
                "get_google_file_modified_time",
                return_value=time1,
            ),
            umock.patch.object(dshgosygd.hsystem, "system", side_effect=_system),
            umock.patch.object(
                dshgosygd.hsystem, "query_yes_no", return_value=answer
            ),
            umock.patch.object(dshgosyut.os, "system", side_effect=_vimdiff),
            umock.patch.object(
                dshgosyut.hgit,
                "find_file_in_git_tree",
                side_effect=lambda name: name,
            ),
            umock.patch.object(
                dshgosygd.hgodoapi, "rename_tabs", side_effect=_rename
            ),
            _record("delete"),
            _record("reorder"),
        ):
            dshgosygd._sync(
                None,
                input_file,
                _URL,
                tab_name,
                actions=dshgosyut.ACTIONS,
                accept=accept,
                no_confirm=False,
                dry_run=dry_run,
                google_auth="auto",
                log_level="INFO",
                download_mode=download_mode,
                rename_tabs_file=rename_tabs_file,
                delete_other_tabs=delete_other_tabs,
            )
        return actions, uploaded

    def test1(self) -> None:
        """
        Test that each different tab is compared and uploaded from its file.
        """
        # Prepare inputs.
        local_tabs = [("Same", "a\n"), ("Changed", "local\n")]
        remote_tabs = [("Same", "a\n\n"), ("Changed", "remote\n")]
        # Prepare outputs.
        expected = ["from_gdoc.py", "vimdiff doc.1.Changed.md", "to_gdoc.py"]
        # Run test.
        actions, uploaded = self.helper(local_tabs, remote_tabs, answer=True)
        # Check outputs.
        self.assertEqual(actions, expected)
        self.assertEqual(uploaded, {"Changed": "local\n"})

    def test2(self) -> None:
        """
        Test that `--accept theirs` creates one file for each tab and does not
        write the doc.
        """
        # Prepare inputs.
        remote_tabs = [("A", "# Title\n"), ("B", "b\n")]
        # Prepare outputs.
        expected = {"0.A": "# Title\n", "1.B": "b\n"}
        # Run test.
        actions, _ = self.helper([], remote_tabs, accept="theirs", answer=True)
        # Check outputs.
        self.assertEqual(actions, ["from_gdoc.py"])
        self.assertEqual(self.get_local_files(), expected)

    def test3(self) -> None:
        """
        Test syncing one tab, without touching the other ones.
        """
        # Prepare inputs.
        local_tabs = [("A", "local\n")]
        remote_tabs = [("A", "remote\n"), ("B", "b\n")]
        # Run test.
        _, uploaded = self.helper(
            local_tabs, remote_tabs, answer=True, tab_name="A"
        )
        # Check outputs.
        self.assertEqual(uploaded, {"A": "local\n"})
        self.assertEqual(self.get_local_files(), {"0.A": "local\n"})

    def test4(self) -> None:
        """
        Test that the download mode is passed to `from_gdoc.py`.
        """
        # Run test.
        actions, _ = self.helper([], [("A", "")], download_mode="one_tab")
        # Check outputs.
        self.assertEqual(actions, ["from_gdoc.py"])

    def test5(self) -> None:
        """
        Test that two tabs with the same name can't be synced.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper([], [("A", "a\n"), ("a", "b\n")])
        self.assertIn("same name", str(cm.exception))

    def test6(self) -> None:
        """
        Test that the tabs and the local files are renamed before the sync.
        """
        # Prepare inputs.
        local_tabs = [("Old", "a\n")]
        remote_tabs = [("Old", "a\n")]
        # Run test.
        actions, _ = self.helper(local_tabs, remote_tabs, renames='"Old","New"')
        # Check outputs.
        self.assertEqual(actions, ["rename [('Old', 'New')]", "from_gdoc.py"])
        self.assertEqual(self.get_local_files(), {"0.New": "a\n"})

    def test7(self) -> None:
        """
        Test that a dry run renames nothing and matches the renamed tabs.
        """
        # Prepare inputs.
        local_tabs = [("Old", "a\n")]
        remote_tabs = [("Old", "a\n")]
        # Run test.
        actions, _ = self.helper(
            local_tabs,
            remote_tabs,
            renames='"Old","New"',
            delete_other_tabs=True,
            dry_run=True,
        )
        # Check outputs.
        self.assertEqual(actions, ["rename [('Old', 'New')]", "from_gdoc.py"])
        self.assertEqual(self.get_local_files(), {"0.Old": "a\n"})

    def test8(self) -> None:
        """
        Test that the tabs without a local file are deleted, after writing the
        other ones, and the tabs are ordered as the local files.
        """
        # Prepare inputs.
        local_tabs = [("B", "new\n"), ("A", "a\n")]
        remote_tabs = [("A", "a\n"), ("Extra", "")]
        # Prepare outputs.
        expected = [
            "from_gdoc.py",
            "to_gdoc.py",
            "reorder ['B', 'A']",
            "delete ['Extra']",
        ]
        # Run test.
        actions, uploaded = self.helper(
            local_tabs, remote_tabs, answer=True, delete_other_tabs=True
        )
        # Check outputs.
        self.assertEqual(actions, expected)
        self.assertEqual(uploaded, {"B": "new\n"})

    def test9(self) -> None:
        """
        Test that a tab is not deleted without confirmation.
        """
        # Prepare inputs.
        local_tabs = [("A", "a\n")]
        remote_tabs = [("A", "a\n"), ("Extra", "x\n")]
        # Run test.
        actions, _ = self.helper(
            local_tabs, remote_tabs, delete_other_tabs=True
        )
        # Check outputs.
        self.assertEqual(actions, ["from_gdoc.py", "reorder ['A']"])

    def test10(self) -> None:
        """
        Test that no tab is deleted without local files.
        """
        with self.assertRaises(AssertionError) as cm:
            self.helper([], [("A", "a\n")], delete_other_tabs=True)
        self.assertIn("No tab files found", str(cm.exception))


# #############################################################################
# Test__main
# #############################################################################


class Test__main(hunitest.TestCase):
    """
    Test the checks of the options of `sync_gdoc.py`.
    """

    def helper(self, options: List[str], expected: str) -> None:
        """
        Run the script and check the error.

        :param options: options to add to `--input_file` and `--url`
        :param expected: text of the expected error
        """
        # Prepare inputs.
        argv = ["sync_gdoc.py", "--input_file", "a.md", "--url", _URL]
        argv += options
        # Run test.
        with (
            umock.patch.object(sys, "argv", argv),
            umock.patch.object(dshgosygd.hdbg, "init_logger"),
            self.assertRaises(AssertionError) as cm,
        ):
            dshgosygd._main(dshgosygd._parse())
        # Check outputs.
        self.assertIn(expected, str(cm.exception))

    def test1(self) -> None:
        """
        Test that `--no_confirm` requires `--accept`.
        """
        self.helper(["--tabname", "_ALL_", "--no_confirm"], "requires --accept")

    def test2(self) -> None:
        """
        Test that `--use_tab_id` requires a URL with a tab.
        """
        self.helper(["--use_tab_id"], "requires a --url with a tab")

    def test3(self) -> None:
        """
        Test that the whole doc can't be synced.
        """
        self.helper(["--tabname", "_WHOLE_"], "whole doc")

    def test4(self) -> None:
        """
        Test that the renames need all the tabs.
        """
        self.helper(
            ["--tabname", "A", "--rename_tabs_file", "a.csv"],
            "require --tabname _ALL_",
        )

    def test5(self) -> None:
        """
        Test that the renames can't be followed by an old download.
        """
        options = ["--tabname", "_ALL_", "--rename_tabs_file", "a.csv"]
        self.helper(options + ["--action", "upload"], "--action download")
