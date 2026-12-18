import os
import unittest.mock as umock
from typing import List, Optional
from unittest.mock import Mock

import pytest

import helpers.hprint as hprint
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

# Skip this test suite if the packages of the `uv` script are not installed.
pytest.importorskip("iterm2")
pytest.importorskip("tabulate")

import dev_scripts_helpers.thin_client.tmux_status as dsthctmst  # noqa: E402

# #############################################################################
# Test_get_program_name
# #############################################################################


class Test_get_program_name(hunitest.TestCase):
    def helper(self, args: str, expected: str) -> None:
        """
        Check the program name extracted from a command line.

        :param args: command line of a process
        :param expected: expected program name
        """
        # Run test.
        actual = dsthctmst._get_program_name(args)
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test a login shell.
        """
        self.helper("-bash", "bash")

    def test2(self) -> None:
        """
        Test a shell running a script.
        """
        self.helper("/bin/bash -e /a/b/cc --continue", "cc")

    def test3(self) -> None:
        """
        Test an interpreter running a module.
        """
        self.helper("/usr/bin/python3.11 -m pytest test.py", "pytest")


# #############################################################################
# Test_classify_pane
# #############################################################################


class Test_classify_pane(hunitest.TestCase):
    def helper(
        self,
        fg_args: str,
        screen: str,
        expected: str,
        expected_rc: str = "",
    ) -> None:
        """
        Check the status of a pane with a shell and an optional program.

        :param fg_args: command line of the foreground program, or empty string
            for an idle shell
        :param screen: text visible in the pane
        :param expected: expected `program|state|detail`
        :param expected_rc: expected last return code, empty if unknown
        """
        # Prepare inputs.
        pane = dsthctmst._Pane(
            "%1", "s", "0", "0", "", 10, "/dev/ttys001", False, "✳ My task"
        )
        shell_stat = "Ss" if fg_args else "Ss+"
        processes = [dsthctmst._Process(10, 10, shell_stat, "-bash")]
        if fg_args:
            processes.append(dsthctmst._Process(11, 11, "S+", fg_args))
        lines: List[str] = hprint.dedent(screen).split("\n")
        # Run test.
        status = dsthctmst._classify_pane(pane, processes, lines)
        # Check outputs.
        actual = "|".join(status)
        self.assert_equal(actual, f"{expected}|{expected_rc}")

    def test1(self) -> None:
        """
        Test an idle shell showing a failed command.
        """
        screen = """
        user ==> RC: 1 <== ~/src
        >
        """
        self.helper("", screen, "|-|", expected_rc="1")

    def test2(self) -> None:
        """
        Test Claude Code while working.
        """
        screen = """
        · Bootstrapping… (11s · ↓ 1.6k tokens)
        ❯
        """
        expected = "claude code|running|My task"
        self.helper("claude", screen, expected)

    def test3(self) -> None:
        """
        Test Claude Code after finishing a turn.
        """
        screen = """
        ✻ Brewed for 54s · done 8:55 AM
        ❯
        """
        expected = "claude code|done|My task"
        self.helper("claude", screen, expected)

    def test4(self) -> None:
        """
        Test Claude Code asking a question.
        """
        screen = """
        Do you want to proceed?
        ❯ 1. Yes
        Enter to select · Esc to cancel
        """
        expected = "claude code|blocked|Do you want to proceed?"
        self.helper("claude", screen, expected)

    def test5(self) -> None:
        """
        Test `pytest` stopped in the debugger.
        """
        screen = """
        (Pdb)
        """
        expected = "pytest|blocked|python -m pytest test.py"
        self.helper("python -m pytest test.py", screen, expected)

    def test6(self) -> None:
        """
        Test an editor.
        """
        expected = "vim|-|todo.md"
        self.helper("vim -d /a/todo.md", "text", expected)

    def test7(self) -> None:
        """
        Test `pytest` running inside a container.
        """
        screen = """
        test/test_a.py::Test1::test1 PASSED
        """
        expected = (
            "pytest (via docker)|running|test/test_a.py::Test1::test1 PASSED"
        )
        self.helper("docker compose run app", screen, expected)

    def test8(self) -> None:
        """
        Test Claude Code ending a turn with a question.
        """
        screen = """
        - Changed the file.

        Where should the text go? I recommend a new file.
        Reply with your choice.

        ✻ Brewed for 54s · done 8:55 AM
        ❯
        """
        expected = "claude code|blocked|My task"
        self.helper("claude", screen, expected)

    def test9(self) -> None:
        """
        Test that a question before the last paragraph does not block.
        """
        screen = """
        Why did it fail? The path was wrong.

        I fixed it.

        ✻ Brewed for 54s · done 8:55 AM
        ❯
        """
        expected = "claude code|done|My task"
        self.helper("claude", screen, expected)

    def test10(self) -> None:
        """
        Test Claude Code interrupted by the user.
        """
        screen = """
        ⏺ Bash(sleep 10)
          ⎿  Interrupted · What should Claude do instead?
        ❯
        """
        expected = "claude code|blocked|My task"
        self.helper("claude", screen, expected)

    def test11(self) -> None:
        """
        Test a Claude Code menu whose footer is out of sight.
        """
        screen = """
        ───────────────────
         ☐ Task 1/7

        │ [1/7] Create the task "Fill the tracker"
        │ with 2 sub-tasks?

        ❯ 1. Apply
             Write the changes of the preview
          2. Skip
             Write nothing, and move to the next task
          3. Type something.
        ───────────────────
          4. Chat about this
        """
        expected = (
            'claude code|blocked|[1/7] Create the task "Fill the tracker" '
            "with 2 sub-tasks?"
        )
        self.helper("claude", screen, expected)

    def test12(self) -> None:
        """
        Test that a numbered list typed in the input box is not a menu.
        """
        screen = """
        ✻ Brewed for 54s · done 8:55 AM
        ───────────────────
        ❯ 1. fix the bug
          2. add a test
        ───────────────────
          -- INSERT -- ⏵⏵ bypass permissions on (shift+tab to cycle)
        """
        expected = "claude code|done|My task"
        self.helper("claude", screen, expected)

    def test13(self) -> None:
        """
        Test a shell started from the shell of the pane.
        """
        self.helper("bash", "text", "|-|")

    def test14(self) -> None:
        """
        Test an idle shell whose prompt shows a successful command.
        """
        screen = """
        user ==> RC: 0 <== ~/src
        >
        """
        self.helper("", screen, "|-|", expected_rc="0")

    def test15(self) -> None:
        """
        Test that the return code is unknown when the prompt does not show it.
        """
        screen = """
        user ~/src
        >
        """
        self.helper("", screen, "|-|")

    def test16(self) -> None:
        """
        Test that a running program hides the return code of the shell.
        """
        screen = """
        user ==> RC: 1 <== ~/src
        > sleep 10
        """
        self.helper("sleep 10", screen, "sleep|running|> sleep 10")

    def test17(self) -> None:
        """
        Test a dead pane reporting the exit status stored by `tmux`.
        """
        # Prepare inputs.
        pane = dsthctmst._Pane(
            "%1",
            "s",
            "0",
            "0",
            "",
            10,
            "/dev/ttys001",
            True,
            "",
            dead_status="2",
        )
        # Run test.
        status = dsthctmst._classify_pane(pane, [], [])
        # Check outputs.
        actual = "|".join(status)
        self.assert_equal(actual, "|dead||2")


# #############################################################################
# Test_get_window_name
# #############################################################################


class Test_get_window_name(hunitest.TestCase):
    def helper(
        self,
        window_name: str,
        programs: List[str],
        expected: str,
        *,
        state: str = "-",
    ) -> None:
        """
        Check the new name of a window.

        :param window_name: current name of the window
        :param programs: program of each pane of the window
        :param expected: expected new name
        :param state: state of the panes
        """
        # Prepare inputs.
        statuses = [
            dsthctmst._PaneStatus(program, state, "") for program in programs
        ]
        # Run test.
        actual = dsthctmst._get_window_name(window_name, statuses)
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test Claude Code while working.
        """
        self.helper("*CC*", ["claude code"], "cc.run", state="running")

    def test2(self) -> None:
        """
        Test a long `pytest` name.
        """
        self.helper("", ["pytest_multi_build.py"], "pytest")

    def test3(self) -> None:
        """
        Test that an idle window keeps the name chosen by the user.
        """
        self.helper("dbash1", [""], "dbash1")

    def test4(self) -> None:
        """
        Test that an idle window drops a stale program name.
        """
        self.helper("*CC*", [""], "")

    def test5(self) -> None:
        """
        Test a window with an idle pane and a busy one.
        """
        self.helper("", ["", "vi"], "vi")

    def test6(self) -> None:
        """
        Test that an idle window drops the name of a shell.
        """
        self.helper("bash", [""], "")

    def test7(self) -> None:
        """
        Test Claude Code waiting for the user.
        """
        self.helper("cc.run", ["claude code"], "cc.blocked", state="blocked")

    def test8(self) -> None:
        """
        Test Claude Code after finishing a turn.
        """
        self.helper("cc", ["claude code"], "cc.done", state="done")

    def test9(self) -> None:
        """
        Test that an idle window drops the name of a Claude Code state.
        """
        self.helper("cc.done", [""], "")


# #############################################################################
# Test_compute_window_names
# #############################################################################


class Test_compute_window_names(hunitest.TestCase):
    def test1(self) -> None:
        """
        Test that a reset renames only the idle windows.
        """
        # Prepare inputs.
        specs = [
            ("0", "dbash1", "/src/helpers_root", ""),
            ("1", "", "/src/helpers_root", "vim"),
            ("2", "dbash2", "/src/helpers_root", ""),
        ]
        windows = {}
        for index, name, path, program in specs:
            pane = dsthctmst._Pane(
                "%1", "s", index, "0", name, 10, "", False, "", path
            )
            status = dsthctmst._PaneStatus(program, "-", "")
            windows[("s", index)] = [(pane, status)]
        # Prepare outputs.
        expected = {("s", "0"): "helpers", ("s", "1"): "vim", ("s", "2"): ""}
        # Run test.
        actual = dsthctmst._compute_window_names(windows, reset=True)
        # Check outputs.
        self.assertEqual(actual, expected)


# #############################################################################
# Test_update_window_names
# #############################################################################


class Test_update_window_names(hunitest.TestCase):
    def test1(self) -> None:
        """
        Test that the titles follow the window names, besides for Claude Code.
        """
        # Prepare inputs.
        specs = [
            ("%1", "0", "", "-", "host"),
            ("%2", "1", "claude code", "done", "Task"),
        ]
        pane_statuses = []
        for pane_id, index, program, state, title in specs:
            pane = dsthctmst._Pane(
                pane_id, "s", index, "0", "", 10, "", False, title
            )
            status = dsthctmst._PaneStatus(program, state, "")
            pane_statuses.append((pane, status))
        # Prepare outputs.
        expected = [
            "tmux select-pane -t '%1' -T ''",
            "tmux rename-window -t '%2' -- cc.done",
        ]
        # Run test.
        with umock.patch.object(dsthctmst.hsystem, "system") as mock_system:
            dsthctmst._update_window_names(pane_statuses)
        # Check outputs.
        actual = [call.args[0] for call in mock_system.call_args_list]
        self.assertEqual(actual, expected)


# #############################################################################
# Test_get_terminal_title
# #############################################################################


class Test_get_terminal_title(hunitest.TestCase):
    def test1(self) -> None:
        """
        Test that a long branch name is truncated.
        """
        # Prepare inputs.
        repo_dir = os.path.join(self.get_scratch_space(), "my_repo")
        hsystem.system(f"git init -q {repo_dir}")
        git = (
            f"git -C {repo_dir} -c user.name=test -c user.email=test@test "
            "-c core.hooksPath=/dev/null -c commit.gpgsign=false"
        )
        hsystem.system(f"{git} checkout -q -b feature_with_long_name")
        hsystem.system(f"{git} commit -q --allow-empty -m init")
        # Run test.
        actual = dsthctmst._get_terminal_title(repo_dir)
        # Check outputs.
        self.assert_equal(actual, "my_repo (feature_wi)")

    def test2(self) -> None:
        """
        Test a directory that doesn't exist.
        """
        # Run test.
        actual = dsthctmst._get_terminal_title("/non_existing_dir")
        # Check outputs.
        self.assert_equal(actual, "")


# #############################################################################
# Test_set_terminal_titles
# #############################################################################


class Test_set_terminal_titles(hunitest.TestCase):
    def test1(self) -> None:
        """
        Test that only the pane in focus sets the title, escaping `#` and `%`.
        """
        # Prepare inputs.
        specs = [
            ("%1", True, False),
            ("%2", False, True),
            ("%3", True, True),
        ]
        panes = [
            dsthctmst._Pane(
                pane_id,
                "s",
                "0",
                "0",
                "",
                10,
                "",
                False,
                "",
                is_active=is_active,
                is_window_active=is_window_active,
            )
            for pane_id, is_active, is_window_active in specs
        ]
        # Prepare outputs.
        expected = [
            "tmux set-option -t '%3' set-titles-string 'repo (a##b%%c)'",
            "tmux set-option -t '%3' set-titles on",
        ]
        # Run test.
        with (
            umock.patch.object(
                dsthctmst, "_get_terminal_title", return_value="repo (a#b%c)"
            ),
            umock.patch.object(dsthctmst.hsystem, "system") as mock_system,
            umock.patch.object(dsthctmst, "_rename_iterm_tabs") as mock_rename,
        ):
            dsthctmst._set_terminal_titles(panes)
        # Check outputs.
        actual = [call.args[0] for call in mock_system.call_args_list]
        self.assertEqual(actual, expected)
        mock_rename.assert_called_once_with("%3", "repo (a#b%c)")


# #############################################################################
# Test_rename_iterm_tabs
# #############################################################################


class Test_rename_iterm_tabs(hunitest.TestCase):
    def helper(
        self, clients: str, *, side_effect: Optional[Exception] = None
    ) -> Mock:
        """
        Rename the tabs of the clients of a pane.

        :param clients: output of `tmux list-clients`
        :param side_effect: exception raised by the iTerm2 API, if any
        :return: mock of the function renaming the iTerm2 sessions
        """
        with (
            umock.patch.object(dsthctmst.sys, "platform", "darwin"),
            umock.patch.object(
                dsthctmst.hsystem,
                "system_to_string",
                return_value=(0, clients),
            ),
            umock.patch.object(
                dsthctmst,
                "_rename_iterm_sessions_async",
                side_effect=side_effect,
            ) as mock_rename,
        ):
            dsthctmst._rename_iterm_tabs("%1", "repo (master)")
        return mock_rename

    def test1(self) -> None:
        """
        Test that only the iTerm2 clients are renamed.
        """
        # Prepare inputs.
        clients = "/dev/ttys001<|>iTerm2 3.5\n/dev/ttys002<|>xterm 390"
        # Run test.
        mock_rename = self.helper(clients)
        # Check outputs.
        mock_rename.assert_called_once_with({"/dev/ttys001"}, "repo (master)")

    def test2(self) -> None:
        """
        Test that nothing is renamed when no client is iTerm2.
        """
        # Prepare inputs.
        clients = "/dev/ttys002<|>xterm 390"
        # Run test.
        mock_rename = self.helper(clients)
        # Check outputs.
        mock_rename.assert_not_called()

    def test3(self) -> None:
        """
        Test that a failure of the iTerm2 API does not stop the script.
        """
        # Prepare inputs.
        clients = "/dev/ttys001<|>iTerm2 3.5"
        # Run test.
        mock_rename = self.helper(
            clients, side_effect=OSError("Python API disabled")
        )
        # Check outputs.
        mock_rename.assert_called_once()


# #############################################################################
# Test_can_clear
# #############################################################################


class Test_can_clear(hunitest.TestCase):
    def helper(self, fg_args: List[str], expected: bool) -> None:
        """
        Check whether a pane can be cleared.

        :param fg_args: command lines of the foreground processes
        :param expected: expected result
        """
        # Prepare inputs.
        pane = dsthctmst._Pane("%1", "s", "0", "0", "", 10, "", False, "")
        processes = [
            dsthctmst._Process(10 + idx, 10, "S+", args)
            for idx, args in enumerate(fg_args)
        ]
        # Run test.
        actual = dsthctmst._can_clear(pane, processes)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test an idle login shell.
        """
        self.helper(["-bash"], True)

    def test2(self) -> None:
        """
        Test an editor.
        """
        self.helper(["vim todo.md"], False)

    def test3(self) -> None:
        """
        Test Claude Code run through a shell script.
        """
        self.helper(["/bin/bash -e /a/b/cc", "claude"], False)

    def test4(self) -> None:
        """
        Test the pane running the script, which has no other foreground process.
        """
        self.helper([], False)


# #############################################################################
# Test_is_screen_clear
# #############################################################################


class Test_is_screen_clear(hunitest.TestCase):
    def helper(self, screen: List[str], expected: bool) -> None:
        """
        Check whether a screen is already clear.

        :param screen: lines visible in the pane
        :param expected: expected result
        """
        # Run test.
        actual = dsthctmst._is_screen_clear(screen)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test a screen showing only a two-line prompt.
        """
        self.helper(["", "user@host ~/src", ">", ""], True)

    def test2(self) -> None:
        """
        Test a screen showing the output of a command.
        """
        self.helper(["user@host ~/src", "> ls", "a.txt", ">"], False)


# #############################################################################
# Test_format_table
# #############################################################################


class Test_format_table(hunitest.TestCase):
    def test1(self) -> None:
        """
        Test that the states are colored without breaking the alignment.
        """
        # Prepare inputs.
        rows = [("STATE", "DETAIL"), ("done", "a"), ("-", "b")]
        # Run test.
        actual = dsthctmst._format_table(
            rows, use_color=True, use_tabulate=False
        )
        # Check outputs.
        done = hprint.color_highlight("done ", "green")
        expected = f"STATE  DETAIL\n{done}  a\n-      b"
        self.assertEqual(actual, expected)

    def test2(self) -> None:
        """
        Test the table drawn by `tabulate`.
        """
        # Prepare inputs.
        rows = [("STATE", "DETAIL"), ("done", "1.50")]
        # Prepare outputs.
        expected = """
        ╭─────────┬──────────╮
        │ STATE   │ DETAIL   │
        ├─────────┼──────────┤
        │ done    │ 1.50     │
        ╰─────────┴──────────╯
        """
        # Run test.
        actual = dsthctmst._format_table(rows, use_color=False)
        # Check outputs.
        self.assert_equal(actual, expected, dedent=True)

    def test3(self) -> None:
        """
        Test that only a known non-zero return code is highlighted.
        """
        # Prepare inputs.
        rows = [
            ("STATE", "RC"),
            ("-", "1"),
            ("-", "0"),
            ("-", "-"),
        ]
        # Run test.
        actual = dsthctmst._format_table(
            rows, use_color=True, use_tabulate=False
        )
        # Check outputs.
        failure = hprint.color_highlight("1 ", "red")
        expected = f"STATE  RC\n-      {failure}\n-      0\n-      -"
        self.assertEqual(actual, expected)
