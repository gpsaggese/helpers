import datetime
import os
import shlex
import sys
import unittest.mock as umock
from typing import Dict, List, Optional, Tuple

import helpers.hio as hio
import helpers.hunit_test as hunitest

import dev_scripts_helpers.google.sync_gdoc as dshgosygd

# #############################################################################
# Test__get_tmp_file_name
# #############################################################################


class Test__get_tmp_file_name(hunitest.TestCase):
    """
    Test `sync_gdoc._get_tmp_file_name()`.
    """

    def test1(self) -> None:
        """
        Test that the downloaded file is in the dir of the local file.
        """
        # Prepare inputs.
        input_file = "docs/a.md"
        # Prepare outputs.
        expected = "docs/tmp.sync_gdoc.a.md"
        # Run test.
        actual = dshgosygd._get_tmp_file_name(input_file)
        # Check outputs.
        self.assert_equal(actual, expected)


# #############################################################################
# Test__get_tmp_prefix
# #############################################################################


class Test__get_tmp_prefix(hunitest.TestCase):
    """
    Test `sync_gdoc._get_tmp_prefix()`.
    """

    def test1(self) -> None:
        """
        Test that the downloaded tabs are in a dir next to the local files.
        """
        # Prepare inputs.
        input_file = "docs/a.how_to_guide.md"
        # Prepare outputs.
        expected = "docs/tmp.sync_gdoc.a.how_to_guide/a.how_to_guide.md"
        # Run test.
        actual = dshgosygd._get_tmp_prefix(input_file)
        # Check outputs.
        self.assert_equal(actual, expected)


# #############################################################################
# Test__build_cmd
# #############################################################################


class Test__build_cmd(hunitest.TestCase):
    """
    Test `sync_gdoc._build_cmd()`.
    """

    def helper(self, tab_name: str, expected: List[str]) -> None:
        """
        Build a command and compare its arguments, without the script dir.

        :param tab_name: name of the tab, or empty to use the tab in the URL
        :param expected: expected arguments
        """
        # Prepare inputs.
        url = "https://docs.google.com/document/d/abc/edit?tab=t.1&x=2"
        # Run test.
        cmd = dshgosygd._build_cmd(
            "to_gdoc.py", url, tab_name, "--input_file", "my doc.md", "INFO"
        )
        actual = shlex.split(cmd)
        actual[0] = os.path.basename(actual[0])
        # Check outputs.
        expected = ["to_gdoc.py", "--url", url] + expected
        expected += ["--input_file", "my doc.md", "--overwrite", "-v", "INFO"]
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test a tab selected by a name with spaces and quotes.
        """
        self.helper("Bob's tab", ["--tabname", "Bob's tab"])

    def test2(self) -> None:
        """
        Test the tab in the URL.
        """
        self.helper("", ["--use_tab_id"])


# #############################################################################
# Test__sync_tab
# #############################################################################


class Test__sync_tab(hunitest.TestCase):
    """
    Test `sync_gdoc._sync_tab()`, replacing Google Drive, the scripts and the
    terminal.
    """

    def get_input_file(self) -> str:
        """
        Get the path of the local file, in a dir that doesn't exist yet.
        """
        return os.path.join(self.get_scratch_space(), "new_dir", "doc.md")

    def helper(
        self,
        remote_text: str,
        *,
        has_local: bool = True,
        saved_text: Optional[str] = None,
        answer: bool = False,
        accept: str = "",
        no_confirm: bool = False,
        dry_run: bool = False,
        doc_changes: bool = False,
    ) -> List[str]:
        """
        Sync a local file containing `local` with a fake tab.

        :param remote_text: content of the fake tab
        :param has_local: whether the local file exists
        :param saved_text: text saved in the local file by the fake `vimdiff`, or
            `None` to leave the file as it is
        :param answer: answer to the confirmation question
        :param accept: value of `--accept`
        :param no_confirm: value of `--no_confirm`
        :param dry_run: value of `--dry_run`
        :param doc_changes: whether the doc changes during the confirmation
        :return: external actions that were run, in order
        """
        input_file = self.get_input_file()
        if has_local:
            hio.to_file(input_file, "local\n")
        actions: List[str] = []

        def _system(cmd: str, **kwargs: bool) -> int:
            args = shlex.split(cmd)
            script_name = os.path.basename(args[0])
            actions.append(script_name)
            if script_name == "from_gdoc.py":
                tmp_file = args[args.index("--output_file") + 1]
                hio.to_file(tmp_file, remote_text)
            return 0

        def _vimdiff(cmd: str) -> int:
            actions.append(shlex.split(cmd)[0])
            if saved_text is not None:
                hio.to_file(input_file, saved_text)
            return 0

        time1 = datetime.datetime(2026, 1, 1, tzinfo=datetime.UTC)
        time2 = time1 + datetime.timedelta(minutes=1)
        times = [time1, time2 if doc_changes else time1]
        with (
            umock.patch.object(
                dshgosygd.hgodrapi,
                "get_google_file_modified_time",
                side_effect=times,
            ),
            umock.patch.object(dshgosygd.hsystem, "system", side_effect=_system),
            umock.patch.object(
                dshgosygd.hsystem, "query_yes_no", return_value=answer
            ),
            umock.patch.object(dshgosygd.os, "system", side_effect=_vimdiff),
            umock.patch.object(
                dshgosygd.hgit,
                "find_file_in_git_tree",
                side_effect=lambda name: name,
            ),
        ):
            dshgosygd._sync_tab(
                None,
                input_file,
                "https://docs.google.com/document/d/abc/edit",
                "Tab",
                accept=accept,
                no_confirm=no_confirm,
                dry_run=dry_run,
                log_level="INFO",
            )
        return actions

    def test1(self) -> None:
        """
        Test that identical files are not compared nor uploaded.
        """
        # Run test.
        actual = self.helper("local\n\n")
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py"])

    def test2(self) -> None:
        """
        Test that different files are uploaded after a confirmation.
        """
        # Run test.
        actual = self.helper("remote\n", answer=True)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py", "vimdiff", "to_gdoc.py"])

    def test3(self) -> None:
        """
        Test that nothing is uploaded without a confirmation.
        """
        # Run test.
        actual = self.helper("remote\n", answer=False)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py", "vimdiff"])

    def test4(self) -> None:
        """
        Test that a dry run does not run vimdiff nor upload.
        """
        # Run test.
        actual = self.helper("remote\n", answer=True, dry_run=True)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py"])

    def test5(self) -> None:
        """
        Test that nothing is uploaded if the doc changed after the download.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper("remote\n", answer=True, doc_changes=True)
        self.assertIn("changed after the download", str(cm.exception))

    def test6(self) -> None:
        """
        Test that a missing local file is compared and not uploaded.
        """
        # Prepare inputs.
        remote_text = "remote\n"
        # Prepare outputs.
        expected = ["from_gdoc.py", "vimdiff"]
        # Run test.
        actual = self.helper(remote_text, has_local=False, answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assertFalse(os.path.exists(self.get_input_file()))

    def test7(self) -> None:
        """
        Test that a missing local file saved in `vimdiff` is uploaded.
        """
        # Prepare inputs.
        remote_text = "remote\n"
        saved_text = "merged\n"
        # Prepare outputs.
        expected = ["from_gdoc.py", "vimdiff", "to_gdoc.py"]
        # Run test.
        actual = self.helper(
            remote_text, has_local=False, saved_text=saved_text, answer=True
        )
        # Check outputs.
        self.assertEqual(actual, expected)

    def test8(self) -> None:
        """
        Test that an emptied local file is not uploaded.
        """
        # Prepare inputs.
        remote_text = "remote\n"
        saved_text = "\n"
        # Prepare outputs.
        expected = ["from_gdoc.py", "vimdiff"]
        # Run test.
        actual = self.helper(remote_text, saved_text=saved_text, answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test9(self) -> None:
        """
        Test that `theirs` overwrites the local file and uploads it, without
        `vimdiff`.
        """
        # Prepare inputs.
        remote_text = "remote\n"
        # Prepare outputs.
        expected = ["from_gdoc.py", "to_gdoc.py"]
        # Run test.
        actual = self.helper(remote_text, accept="theirs", answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assert_equal(hio.from_file(self.get_input_file()), remote_text)

    def test10(self) -> None:
        """
        Test that the local file is uploaded also when all the changes of the tab
        are copied in `vimdiff`.
        """
        # Prepare inputs.
        remote_text = "remote\n"
        # Prepare outputs.
        expected = ["from_gdoc.py", "vimdiff", "to_gdoc.py"]
        # Run test.
        actual = self.helper(remote_text, saved_text=remote_text, answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test11(self) -> None:
        """
        Test that `ours` keeps the local file and uploads it, without `vimdiff`.
        """
        # Prepare inputs.
        remote_text = "remote\n"
        # Prepare outputs.
        expected = ["from_gdoc.py", "to_gdoc.py"]
        # Run test.
        actual = self.helper(remote_text, accept="ours", answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assert_equal(hio.from_file(self.get_input_file()), "local\n")

    def test12(self) -> None:
        """
        Test that a dry run with `theirs` does not copy the tab.
        """
        # Run test.
        self.helper("remote\n", accept="theirs", dry_run=True)
        # Check outputs.
        self.assert_equal(hio.from_file(self.get_input_file()), "local\n")

    def test13(self) -> None:
        """
        Test that without a confirmation `theirs` copies the tab and uploads
        nothing.
        """
        # Prepare inputs.
        remote_text = "remote\n"
        # Prepare outputs.
        expected = ["from_gdoc.py"]
        # Run test.
        actual = self.helper(remote_text, accept="theirs", answer=False)
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assert_equal(hio.from_file(self.get_input_file()), remote_text)

    def test14(self) -> None:
        """
        Test that `ours` does not create nor upload a missing local file.
        """
        # Prepare inputs.
        remote_text = "remote\n"
        # Prepare outputs.
        expected = ["from_gdoc.py"]
        # Run test.
        actual = self.helper(
            remote_text, has_local=False, accept="ours", answer=True
        )
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assertFalse(os.path.exists(self.get_input_file()))

    def test15(self) -> None:
        """
        Test that with `--no_confirm` the local file is uploaded without asking.
        """
        # Prepare outputs.
        expected = ["from_gdoc.py", "to_gdoc.py"]
        # Run test: the fake user answers no, if asked.
        actual = self.helper(
            "remote\n", accept="ours", no_confirm=True, answer=False
        )
        # Check outputs.
        self.assertEqual(actual, expected)

    def test16(self) -> None:
        """
        Test that with `--no_confirm` a missing local file is not uploaded.
        """
        # Run test.
        actual = self.helper(
            "remote\n", has_local=False, accept="ours", no_confirm=True
        )
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py"])


# #############################################################################
# Test__split_by_tabs
# #############################################################################


class Test__split_by_tabs(hunitest.TestCase):
    """
    Test `sync_gdoc._split_by_tabs()`.
    """

    def test1(self) -> None:
        """
        Test that each level 1 heading outside code blocks starts a tab.
        """
        # Prepare inputs.
        markdown = "# **A\\_B**\n\n## Sub\n\n```\n# comment\n```\n\n# C\n"
        # Prepare outputs.
        expected = [
            ("A_B", "# **A\\_B**\n\n## Sub\n\n```\n# comment\n```"),
            ("C", "# C"),
        ]
        # Run test.
        actual = dshgosygd._split_by_tabs(markdown)
        # Check outputs.
        self.assertEqual(actual, expected)


# #############################################################################
# Test__sync_all_tabs
# #############################################################################


class Test__sync_all_tabs(hunitest.TestCase):
    """
    Test `sync_gdoc._sync_all_tabs()`, replacing Google Drive, the scripts and
    the terminal.
    """

    # Local file with a tab identical to the doc, a different one and a new one.
    _LOCAL_TEXT = "# Same\n\na\n\n# CHANGED\n\nlocal\n\n# New\n\nn\n"
    # Content of the fake doc, joined in a single file.
    _REMOTE_TEXT = "# Same\n\na\n\n# Changed\n\nremote\n\n# Remote\n\nr\n"

    def get_input_file(self) -> str:
        """
        Get the path of the local file.
        """
        return os.path.join(self.get_scratch_space(), "doc.md")

    def helper(
        self,
        *,
        local_text: str = _LOCAL_TEXT,
        saved_text: Optional[str] = None,
        answer: bool = False,
        accept: str = "",
        no_confirm: bool = False,
        dry_run: bool = False,
        doc_changes: bool = False,
        download_mode: str = "all_at_once",
        remote_heading: str = "Remote",
    ) -> Tuple[List[str], Dict[str, str]]:
        """
        Sync the local file with a fake doc with the tabs `Same`, `Changed` and
        `Remote`.

        :param local_text: content of the local file, or empty if it doesn't
            exist
        :param saved_text: text saved in the local file by the fake `vimdiff`, or
            `None` to leave the file as it is
        :param answer: answer to the confirmation questions
        :param accept: value of `--accept`
        :param no_confirm: value of `--no_confirm`
        :param dry_run: value of `--dry_run`
        :param doc_changes: whether the doc changes during the confirmations
        :param download_mode: value of `--download_mode`
        :param remote_heading: heading of the tab `Remote`
        :return: external actions that were run, in order, and the content
            uploaded to each tab
        """
        input_file = self.get_input_file()
        if local_text:
            hio.to_file(input_file, local_text)
        actions: List[str] = []
        uploads: Dict[str, str] = {}

        def _system(cmd: str, **kwargs: bool) -> int:
            args = shlex.split(cmd)
            script_name = os.path.basename(args[0])
            if script_name == "from_gdoc.py":
                actions.append(script_name)
                self.assertEqual(
                    args[args.index("--download_mode") + 1], download_mode
                )
                prefix = os.path.splitext(args[args.index("--output_file") + 1])
                remote_tabs = [
                    ("Same", "# Same\n\na\n"),
                    ("Changed", "# Changed\n\nremote\n"),
                    ("Remote", f"# {remote_heading}\n\nr\n"),
                ]
                for idx, (tab_name, text) in enumerate(remote_tabs):
                    file_name = f"{prefix[0]}.{idx}.{tab_name}.md"
                    hio.to_file(file_name, text)
            else:
                tab_name = args[args.index("--tabname") + 1]
                actions.append(f"{script_name} {tab_name}")
                tab_file = args[args.index("--input_file") + 1]
                uploads[tab_name] = hio.from_file(tab_file)
            return 0

        def _vimdiff(cmd: str) -> int:
            args = shlex.split(cmd)
            actions.append(f"{args[0]} {os.path.basename(args[1])}")
            if saved_text is not None:
                hio.to_file(input_file, saved_text)
            return 0

        time1 = datetime.datetime(2026, 1, 1, tzinfo=datetime.UTC)
        time2 = time1 + datetime.timedelta(minutes=1)
        times = [time1, time2 if doc_changes else time1]
        with (
            umock.patch.object(
                dshgosygd.hgodrapi,
                "get_google_file_modified_time",
                side_effect=times,
            ),
            umock.patch.object(dshgosygd.hsystem, "system", side_effect=_system),
            umock.patch.object(
                dshgosygd.hsystem, "query_yes_no", return_value=answer
            ),
            umock.patch.object(dshgosygd.os, "system", side_effect=_vimdiff),
            umock.patch.object(
                dshgosygd.hgit,
                "find_file_in_git_tree",
                side_effect=lambda name: name,
            ),
        ):
            dshgosygd._sync_all_tabs(
                None,
                input_file,
                "https://docs.google.com/document/d/abc/edit",
                accept=accept,
                no_confirm=no_confirm,
                dry_run=dry_run,
                log_level="INFO",
                download_mode=download_mode,
            )
        return actions, uploads

    def test1(self) -> None:
        """
        Test that the single local file is compared, and its different and new
        tabs are uploaded.
        """
        # Prepare outputs.
        expected = [
            "from_gdoc.py",
            "vimdiff doc.md",
            "to_gdoc.py Changed",
            "to_gdoc.py New",
        ]
        # Run test.
        actual, uploads = self.helper(answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assert_equal(uploads["Changed"], "# CHANGED\n\nlocal\n")

    def test2(self) -> None:
        """
        Test that nothing is uploaded without a confirmation.
        """
        # Run test.
        actual, _ = self.helper(answer=False)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py", "vimdiff doc.md"])

    def test3(self) -> None:
        """
        Test that a dry run does not change the local file nor upload.
        """
        # Run test.
        actual, _ = self.helper(answer=True, accept="theirs", dry_run=True)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py"])
        self.assert_equal(hio.from_file(self.get_input_file()), self._LOCAL_TEXT)

    def test4(self) -> None:
        """
        Test that nothing is uploaded if the doc changed after the download.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper(answer=True, doc_changes=True)
        self.assertIn("changed after the download", str(cm.exception))

    def test5(self) -> None:
        """
        Test that the files of a previous download are removed.
        """
        # Prepare inputs.
        stale_file = os.path.join(
            self.get_scratch_space(), "tmp.sync_gdoc.doc", "doc.0.Old.md"
        )
        hio.to_file(stale_file, "old")
        # Run test.
        self.helper()
        # Check outputs.
        self.assertFalse(os.path.exists(stale_file))

    def test6(self) -> None:
        """
        Test that a missing local file not saved in `vimdiff` is not created.
        """
        # Run test.
        actual, _ = self.helper(local_text="", answer=True)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py", "vimdiff doc.md"])
        self.assertFalse(os.path.exists(self.get_input_file()))

    def test7(self) -> None:
        """
        Test that the download mode is passed to `from_gdoc.py`.
        """
        # Prepare inputs.
        download_mode = "one_tab"
        # Run test.
        actual, _ = self.helper(dry_run=True, download_mode=download_mode)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py"])

    def test8(self) -> None:
        """
        Test that `theirs` saves all the tabs only in the local file.
        """
        # Prepare outputs.
        expected = ["from_gdoc.py", "to_gdoc.py Changed", "to_gdoc.py Remote"]
        expected_files = ["doc.md", "tmp.sync_gdoc.doc", "tmp.sync_gdoc.doc.md"]
        # Run test.
        actual, _ = self.helper(accept="theirs", answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assert_equal(
            hio.from_file(self.get_input_file()), self._REMOTE_TEXT
        )
        self.assertEqual(
            sorted(os.listdir(self.get_scratch_space())), expected_files
        )

    def test9(self) -> None:
        """
        Test that `ours` uploads the local file without changing it.
        """
        # Prepare outputs.
        expected = ["from_gdoc.py", "to_gdoc.py Changed", "to_gdoc.py New"]
        # Run test.
        actual, _ = self.helper(accept="ours", answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)
        self.assert_equal(hio.from_file(self.get_input_file()), self._LOCAL_TEXT)

    def test10(self) -> None:
        """
        Test that the tabs made identical to the doc in `vimdiff` are uploaded.
        """
        # Prepare outputs.
        expected = [
            "from_gdoc.py",
            "vimdiff doc.md",
            "to_gdoc.py Changed",
            "to_gdoc.py Remote",
        ]
        # Run test.
        actual, _ = self.helper(saved_text=self._REMOTE_TEXT, answer=True)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test11(self) -> None:
        """
        Test that nothing is uploaded if there is text before the first tab.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper(local_text="intro\n\n# Same\n", accept="ours")
        self.assertIn("must start with a level 1 heading", str(cm.exception))

    def test12(self) -> None:
        """
        Test that the local file is not changed if a tab can't be stored in it.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper(accept="theirs", remote_heading="Other")
        self.assertIn("heading equal to its name", str(cm.exception))
        self.assert_equal(hio.from_file(self.get_input_file()), self._LOCAL_TEXT)

    def test13(self) -> None:
        """
        Test that with `--no_confirm` the tabs are uploaded without asking.
        """
        # Prepare outputs.
        expected = ["from_gdoc.py", "to_gdoc.py Changed", "to_gdoc.py Remote"]
        # Run test: the fake user answers no, if asked.
        actual, _ = self.helper(accept="theirs", no_confirm=True, answer=False)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test14(self) -> None:
        """
        Test that with `--no_confirm` nothing is uploaded if the doc changed.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper(accept="ours", no_confirm=True, doc_changes=True)
        self.assertIn("changed after the download", str(cm.exception))


# #############################################################################
# Test__main
# #############################################################################


class Test__main(hunitest.TestCase):
    """
    Test `sync_gdoc._main()`.
    """

    def test1(self) -> None:
        """
        Test that `--no_confirm` without `--accept` fails.
        """
        # Prepare inputs.
        argv = [
            "sync_gdoc.py",
            "--input_file",
            "doc.md",
            "--url",
            "https://docs.google.com/document/d/abc/edit",
            "--tabname",
            "_ALL_",
            "--no_confirm",
        ]
        # Run test and check outputs.
        with (
            umock.patch.object(sys, "argv", argv),
            umock.patch.object(dshgosygd.hdbg, "init_logger"),
            self.assertRaises(AssertionError) as cm,
        ):
            dshgosygd._main(dshgosygd._parse())
        self.assertIn("requires --accept", str(cm.exception))
