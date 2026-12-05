import datetime
import os
import shlex
import unittest.mock as umock
from typing import List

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

    def helper(
        self,
        remote_text: str,
        *,
        answer: bool = False,
        dry_run: bool = False,
        doc_changes: bool = False,
    ) -> List[str]:
        """
        Sync a local file containing `local` with a fake tab.

        :param remote_text: content of the fake tab
        :param answer: answer to the confirmation question
        :param dry_run: value of `--dry_run`
        :param doc_changes: whether the doc changes during the confirmation
        :return: external actions that were run, in order
        """
        input_file = os.path.join(self.get_scratch_space(), "doc.md")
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


# #############################################################################
# Test__sync_all_tabs
# #############################################################################


class Test__sync_all_tabs(hunitest.TestCase):
    """
    Test `sync_gdoc._sync_all_tabs()`, replacing Google Drive, the scripts and
    the terminal.
    """

    def helper(
        self,
        *,
        answer: bool = False,
        dry_run: bool = False,
        doc_changes: bool = False,
    ) -> List[str]:
        """
        Sync the local tabs `Same`, `Changed` and `New` with a fake doc with the
        tabs `Same`, `Changed` and `Remote`.

        :param answer: answer to the confirmation questions
        :param dry_run: value of `--dry_run`
        :param doc_changes: whether the doc changes during the confirmations
        :return: external actions that were run, in order
        """
        scratch_dir = self.get_scratch_space()
        input_file = os.path.join(scratch_dir, "doc.md")
        local_tabs = [("Same", "a"), ("Changed", "local"), ("New", "n")]
        for idx, (tab_name, text) in enumerate(local_tabs):
            file_name = os.path.join(scratch_dir, f"doc.{idx}.{tab_name}.md")
            hio.to_file(file_name, text)
        actions: List[str] = []

        def _system(cmd: str, **kwargs: bool) -> int:
            args = shlex.split(cmd)
            script_name = os.path.basename(args[0])
            if script_name == "from_gdoc.py":
                actions.append(script_name)
                prefix = os.path.splitext(args[args.index("--output_file") + 1])
                remote_tabs = [
                    ("Same", "a"),
                    ("Changed", "remote"),
                    ("Remote", "r"),
                ]
                for idx, (tab_name, text) in enumerate(remote_tabs):
                    file_name = f"{prefix[0]}.{idx}.{tab_name}.md"
                    hio.to_file(file_name, text)
            else:
                tab_name = args[args.index("--tabname") + 1]
                actions.append(f"{script_name} {tab_name}")
            return 0

        def _vimdiff(cmd: str) -> int:
            actions.append(shlex.split(cmd)[0])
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
                dry_run=dry_run,
                log_level="INFO",
            )
        return actions

    def test1(self) -> None:
        """
        Test that only the different and the new tabs are uploaded.
        """
        # Run test.
        actual = self.helper(answer=True)
        # Check outputs.
        expected = [
            "from_gdoc.py",
            "vimdiff",
            "to_gdoc.py Changed",
            "to_gdoc.py New",
        ]
        self.assertEqual(actual, expected)

    def test2(self) -> None:
        """
        Test that nothing is uploaded without a confirmation.
        """
        # Run test.
        actual = self.helper(answer=False)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py", "vimdiff"])

    def test3(self) -> None:
        """
        Test that a dry run does not run vimdiff nor upload.
        """
        # Run test.
        actual = self.helper(answer=True, dry_run=True)
        # Check outputs.
        self.assertEqual(actual, ["from_gdoc.py"])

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
