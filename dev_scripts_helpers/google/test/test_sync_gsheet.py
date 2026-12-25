import datetime
import os
import shlex
import sys
import unittest.mock as umock
from typing import Dict, List, Optional, Tuple

import helpers.hgoogle_drive_api as hgodrapi
import helpers.hio as hio
import helpers.hunit_test as hunitest

import dev_scripts_helpers.google.sync_gsheet as dshgosygs
import dev_scripts_helpers.google.sync_utils as dshgosyut

_URL = "https://docs.google.com/spreadsheets/d/abc/edit"


# #############################################################################
# Test__sync
# #############################################################################


class Test__sync(hunitest.TestCase):
    """
    Test `sync_gsheet._sync()`, replacing Google Drive, the scripts and the
    terminal.
    """

    def get_prefix(self) -> str:
        """
        Get the prefix of the local files, in a dir that doesn't exist yet.
        """
        return os.path.join(self.get_scratch_space(), "new_dir", "data.csv")

    def get_local_files(self) -> Dict[str, str]:
        """
        Get the content of all the local files storing tabs.

        :return: map from `<ID>.<tab_name>` to the content of the file
        """
        files = hgodrapi.get_tab_files(
            self.get_prefix(), ".csv", allow_empty=True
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
        no_confirm: bool = False,
        dry_run: bool = False,
        sheet_changes: bool = False,
        tab_name: str = "_ALL_",
        phases: Tuple[str, ...] = ("download", "compare", "upload"),
    ) -> Tuple[List[str], Dict[str, str]]:
        """
        Sync some local files with a fake Google Sheet.

        :param local_tabs: `(tab_name, content)` of the local files
        :param remote_tabs: `(tab_name, content)` of the tabs of the fake sheet
        :param saved_text: text saved in the local file by the fake `vimdiff`,
            or `None` to leave the file as it is
        :param answer: answer to the confirmation questions
        :param accept: value of `--accept`
        :param no_confirm: value of `--no_confirm`
        :param dry_run: value of `--dry_run`
        :param sheet_changes: whether the sheet changes during the confirmation
        :param tab_name: value of `--tabname`
        :param phases: values of `--action`
        :return: external actions that were run, in order, and the map from the
            tab name to the uploaded content
        """
        prefix = self.get_prefix()
        for tab_id, (name, text) in enumerate(local_tabs):
            file_name = hgodrapi.get_tab_csv_file_name(prefix, tab_id, name)
            hio.to_file(file_name, text)
        input_file = prefix
        if tab_name != "_ALL_":
            input_file = hgodrapi.get_tab_csv_file_name(prefix, 0, tab_name)
        actions: List[str] = []
        uploaded: Dict[str, str] = {}

        def _system(cmd: str, **kwargs: bool) -> int:
            args = shlex.split(cmd)
            script_name = os.path.basename(args[0])
            actions.append(script_name)
            if script_name == "from_gsheet.py":
                tmp_prefix = args[args.index("--output_file") + 1]
                for tab_id, (name, text) in enumerate(remote_tabs):
                    file_name = hgodrapi.get_tab_csv_file_name(
                        tmp_prefix, tab_id, name
                    )
                    hio.to_file(file_name, text)
            else:
                upload_prefix = args[args.index("--input_file") + 1]
                for _, name, file_name in hgodrapi.get_tab_csv_files(
                    upload_prefix
                ):
                    uploaded[name] = hio.from_file(file_name)
            return 0

        def _vimdiff(cmd: str) -> int:
            args = shlex.split(cmd)
            actions.append(args[0])
            if saved_text is not None:
                hio.to_file(args[1], saved_text)
            return 0

        time1 = datetime.datetime(2026, 1, 1, tzinfo=datetime.UTC)
        time2 = time1 + datetime.timedelta(minutes=1)
        later_time = time2 if sheet_changes else time1
        # The first time is read only by the download.
        times = [time1] if "download" in phases else []
        times.append(later_time)
        with (
            umock.patch.object(
                dshgosygs.hgodrapi,
                "get_google_file_modified_time",
                side_effect=times,
            ),
            umock.patch.object(dshgosygs.hsystem, "system", side_effect=_system),
            umock.patch.object(
                dshgosygs.hsystem, "query_yes_no", return_value=answer
            ),
            umock.patch.object(dshgosyut.os, "system", side_effect=_vimdiff),
            umock.patch.object(
                dshgosyut.hgit,
                "find_file_in_git_tree",
                side_effect=lambda name: name,
            ),
        ):
            dshgosygs._sync(
                None,
                input_file,
                _URL,
                tab_name,
                actions=list(phases),
                accept=accept,
                no_confirm=no_confirm,
                dry_run=dry_run,
                google_auth="auto",
                log_level="INFO",
            )
        return actions, uploaded

    def test1(self) -> None:
        """
        Test that identical tabs are not compared nor uploaded.
        """
        # Run test.
        actions, uploaded = self.helper([("A", "x\n1\n\n")], [("A", "x\n1\n")])
        # Check outputs.
        self.assertEqual(actions, ["from_gsheet.py"])
        self.assertEqual(uploaded, {})

    def test2(self) -> None:
        """
        Test that only the different tab is uploaded after a confirmation.
        """
        # Prepare inputs.
        local_tabs = [("A", "x\n1\n"), ("B", "x\n2\n")]
        remote_tabs = [("A", "x\n1\n"), ("B", "x\n3\n")]
        # Run test.
        actions, uploaded = self.helper(local_tabs, remote_tabs, answer=True)
        # Check outputs.
        self.assertEqual(actions, ["from_gsheet.py", "vimdiff", "to_gsheet.py"])
        self.assertEqual(uploaded, {"B": "x\n2\n"})

    def test3(self) -> None:
        """
        Test that nothing is uploaded without a confirmation.
        """
        # Run test.
        actions, uploaded = self.helper([("A", "x\n1\n")], [("A", "x\n2\n")])
        # Check outputs.
        self.assertEqual(actions, ["from_gsheet.py", "vimdiff"])
        self.assertEqual(uploaded, {})

    def test4(self) -> None:
        """
        Test that nothing is uploaded if `vimdiff` takes the content of the tab.
        """
        # Run test.
        actions, uploaded = self.helper(
            [("A", "x\n1\n")],
            [("A", "x\n2\n")],
            saved_text="x\n2\n",
            answer=True,
        )
        # Check outputs.
        self.assertEqual(actions, ["from_gsheet.py", "vimdiff"])
        self.assertEqual(uploaded, {})

    def test5(self) -> None:
        """
        Test that `--accept theirs` changes the local files and not the sheet.
        """
        # Prepare inputs.
        local_tabs = [("A", "x\n1\n"), ("Old", "x\n9\n")]
        remote_tabs = [("A", "x\n2\n"), ("New", "x\n3\n")]
        # Prepare outputs: the ID 1 is taken by `Old`, so `New` gets the ID 2.
        expected = {"0.A": "x\n2\n", "1.Old": "x\n9\n", "2.New": "x\n3\n"}
        # Run test.
        actions, uploaded = self.helper(
            local_tabs, remote_tabs, accept="theirs", no_confirm=True
        )
        # Check outputs.
        self.assertEqual(actions, ["from_gsheet.py"])
        self.assertEqual(uploaded, {})
        self.assertEqual(self.get_local_files(), expected)

    def test6(self) -> None:
        """
        Test that `--accept ours` uploads the different and the new tabs.
        """
        # Prepare inputs.
        local_tabs = [("A", "x\n1\n"), ("Local", "x\n9\n")]
        remote_tabs = [("A", "x\n2\n"), ("Remote", "x\n3\n")]
        # Run test.
        actions, uploaded = self.helper(
            local_tabs, remote_tabs, accept="ours", no_confirm=True
        )
        # Check outputs.
        self.assertEqual(actions, ["from_gsheet.py", "to_gsheet.py"])
        self.assertEqual(uploaded, {"A": "x\n1\n", "Local": "x\n9\n"})

    def test7(self) -> None:
        """
        Test that an empty local file is not uploaded.
        """
        # Run test.
        _, uploaded = self.helper(
            [("A", "")], [("A", "x\n2\n")], accept="ours", no_confirm=True
        )
        # Check outputs.
        self.assertEqual(uploaded, {})

    def test8(self) -> None:
        """
        Test that a dry run does not run `vimdiff`, upload nor change files.
        """
        # Run test.
        actions, uploaded = self.helper(
            [("A", "x\n1\n")], [("A", "x\n2\n")], answer=True, dry_run=True
        )
        # Check outputs.
        self.assertEqual(actions, ["from_gsheet.py"])
        self.assertEqual(uploaded, {})
        self.assertEqual(self.get_local_files(), {"0.A": "x\n1\n"})

    def test9(self) -> None:
        """
        Test that nothing is uploaded if the sheet changed after the download.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper(
                [("A", "x\n1\n")],
                [("A", "x\n2\n")],
                answer=True,
                sheet_changes=True,
            )
        self.assertIn("changed after the download", str(cm.exception))

    def test10(self) -> None:
        """
        Test syncing one tab, without touching the other ones.
        """
        # Prepare inputs.
        local_tabs = [("A", "x\n1\n")]
        remote_tabs = [("A", "x\n2\n"), ("B", "x\n3\n")]
        # Run test.
        _, uploaded = self.helper(
            local_tabs, remote_tabs, answer=True, tab_name="A"
        )
        # Check outputs.
        self.assertEqual(uploaded, {"A": "x\n1\n"})
        self.assertEqual(self.get_local_files(), {"0.A": "x\n1\n"})

    def test11(self) -> None:
        """
        Test that syncing one tab that is not in the sheet fails.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper([], [("A", "x\n2\n")], tab_name="Missing")
        self.assertIn("not in the Google Sheet", str(cm.exception))

    def test12(self) -> None:
        """
        Test that the `download` phase does not change anything.
        """
        # Run test.
        actions, uploaded = self.helper(
            [("A", "x\n1\n")],
            [("A", "x\n2\n")],
            answer=True,
            phases=("download",),
        )
        # Check outputs.
        self.assertEqual(actions, ["from_gsheet.py"])
        self.assertEqual(uploaded, {})
        self.assertEqual(self.get_local_files(), {"0.A": "x\n1\n"})

    def test13(self) -> None:
        """
        Test running the phases one at a time.
        """
        # Prepare inputs.
        remote_tabs = [("A", "x\n2\n")]
        self.helper([("A", "x\n1\n")], remote_tabs, phases=("download",))
        # Run test.
        compare_actions, compare_uploaded = self.helper(
            [],
            remote_tabs,
            saved_text="x\n1\n2\n",
            answer=True,
            phases=("compare",),
        )
        copy_actions, copy_uploaded = self.helper(
            [], remote_tabs, answer=True, phases=("upload",)
        )
        # Check outputs.
        self.assertEqual(compare_actions, ["vimdiff"])
        self.assertEqual(compare_uploaded, {})
        self.assertEqual(copy_actions, ["to_gsheet.py"])
        self.assertEqual(copy_uploaded, {"A": "x\n1\n2\n"})

    def test14(self) -> None:
        """
        Test that `compare` requires a previous download.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper([("A", "x\n1\n")], [], phases=("compare",))
        self.assertIn("--action download", str(cm.exception))

    def test15(self) -> None:
        """
        Test that `upload` fails if the sheet changed after a previous download.
        """
        # Prepare inputs.
        remote_tabs = [("A", "x\n2\n")]
        self.helper([("A", "x\n1\n")], remote_tabs, phases=("download",))
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper(
                [],
                remote_tabs,
                answer=True,
                sheet_changes=True,
                phases=("upload",),
            )
        self.assertIn("changed after the download", str(cm.exception))

    def test16(self) -> None:
        """
        Test that a second `upload` does not upload the files of the first one.
        """
        # Prepare inputs.
        remote_tabs = [("A", "x\n2\n"), ("B", "x\n3\n")]
        local_tabs = [("A", "x\n1\n"), ("B", "x\n1\n")]
        self.helper(local_tabs, remote_tabs, answer=True)
        # Make `B` identical to its tab.
        local_tabs = [("A", "x\n1\n"), ("B", "x\n3\n")]
        # Run test.
        _, uploaded = self.helper(
            local_tabs, remote_tabs, answer=True, phases=("upload",)
        )
        # Check outputs.
        self.assertEqual(uploaded, {"A": "x\n1\n"})


# #############################################################################
# Test__main
# #############################################################################


class Test__main(hunitest.TestCase):
    """
    Test the checks of the options of `sync_gsheet.py`.
    """

    def helper(self, options: List[str], expected: str) -> None:
        """
        Run the script and check the error.

        :param options: options to add to `--input_file` and `--url`
        :param expected: text of the expected error
        """
        # Prepare inputs.
        argv = ["sync_gsheet.py", "--input_file", "a.csv", "--url", _URL]
        argv += options
        # Run test.
        with (
            umock.patch.object(sys, "argv", argv),
            umock.patch.object(dshgosygs.hdbg, "init_logger"),
            self.assertRaises(AssertionError) as cm,
        ):
            dshgosygs._main(dshgosygs._parse())
        # Check outputs.
        self.assertIn(expected, str(cm.exception))

    def test1(self) -> None:
        """
        Test that `--no_confirm` requires `--accept`.
        """
        self.helper(["--tabname", "A", "--no_confirm"], "requires --accept")

    def test2(self) -> None:
        """
        Test that `--use_gid` requires a URL with a gid.
        """
        self.helper(["--use_gid"], "requires a --url with a gid")

    def test3(self) -> None:
        """
        Test that `--accept theirs` requires the `compare` phase.
        """
        options = ["--tabname", "A", "--action", "download"]
        options += ["--accept", "theirs"]
        self.helper(options, "`compare` phase")


# #############################################################################
# Test__main_actions
# #############################################################################


class Test__main_actions(hunitest.TestCase):
    """
    Test the phases selected by `sync_gsheet.py`.
    """

    def helper(self, options: List[str], expected: List[str]) -> None:
        """
        Run the script, replacing the sync, and check the phases.

        :param options: options to add to `--input_file` and `--url`
        :param expected: expected phases
        """
        # Prepare inputs.
        argv = ["sync_gsheet.py", "--input_file", "a.csv", "--url", _URL]
        argv += ["--tabname", "A"] + options
        # Run test.
        with (
            umock.patch.object(sys, "argv", argv),
            umock.patch.object(dshgosygs.hdbg, "init_logger"),
            umock.patch.object(dshgosygs.hgodrapi, "parse_google_auth_arg"),
            umock.patch.object(dshgosygs.hgodrapi, "get_credentials"),
            umock.patch.object(dshgosygs, "_sync") as mock_sync,
        ):
            dshgosygs._main(dshgosygs._parse())
        # Check outputs.
        self.assertEqual(mock_sync.call_args.kwargs["actions"], expected)

    def test1(self) -> None:
        """
        Test that all the phases run by default.
        """
        self.helper([], ["download", "compare", "upload"])

    def test2(self) -> None:
        """
        Test that only the passed phases run.
        """
        options = ["--action", "compare", "--action", "upload"]
        self.helper(options, ["compare", "upload"])

    def test3(self) -> None:
        """
        Test that `--no_confirm` does not require `--accept` without `compare`.
        """
        self.helper(["--action", "upload", "--no_confirm"], ["upload"])
