from typing import List

import helpers.hprint as hprint
import helpers.hunit_test as hunitest

import dev_scripts_helpers.thin_client.tmux_status as dsthctmst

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
    def helper(self, fg_args: str, screen: str, expected: str) -> None:
        """
        Check the status of a pane with a shell and an optional program.

        :param fg_args: command line of the foreground program, or empty string
            for an idle shell
        :param screen: text visible in the pane
        :param expected: expected `program|state|detail`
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
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test an idle shell showing a failed command.
        """
        screen = """
        user ==> RC: 1 <== ~/src
        >
        """
        expected = "-|-|last command RC=1"
        self.helper("", screen, expected)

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


# #############################################################################
# Test_get_window_name
# #############################################################################


class Test_get_window_name(hunitest.TestCase):
    def helper(
        self, window_name: str, programs: List[str], expected: str
    ) -> None:
        """
        Check the new name of a window.

        :param window_name: current name of the window
        :param programs: program of each pane of the window
        :param expected: expected new name
        """
        # Run test.
        actual = dsthctmst._get_window_name(window_name, programs)
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test Claude Code.
        """
        self.helper("*CC*", ["claude code"], "cc")

    def test2(self) -> None:
        """
        Test a long `pytest` name.
        """
        self.helper("", ["pytest_multi_build.py"], "pytest")

    def test3(self) -> None:
        """
        Test that an idle window keeps the name chosen by the user.
        """
        self.helper("dbash1", ["-"], "dbash1")

    def test4(self) -> None:
        """
        Test that an idle window drops a stale program name.
        """
        self.helper("*CC*", ["-"], "")

    def test5(self) -> None:
        """
        Test a window with an idle pane and a busy one.
        """
        self.helper("", ["-", "vi"], "vi")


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
        actual = dsthctmst._format_table(rows, use_color=True)
        # Check outputs.
        done = hprint.color_highlight("done ", "green")
        expected = f"STATE  DETAIL\n{done}  a\n-      b"
        self.assertEqual(actual, expected)
