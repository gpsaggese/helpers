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
        lines: List[str] = [
            line for line in hprint.dedent(screen).split("\n") if line.strip()
        ]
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
        expected = "empty|waiting for input|last command RC=1"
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
        expected = "claude code|waiting for input|My task"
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
        expected = "claude code|waiting for answer|Do you want to proceed?"
        self.helper("claude", screen, expected)

    def test5(self) -> None:
        """
        Test `pytest` stopped in the debugger.
        """
        screen = """
        (Pdb)
        """
        expected = "pytest|waiting for input|python -m pytest test.py"
        self.helper("python -m pytest test.py", screen, expected)

    def test6(self) -> None:
        """
        Test an editor.
        """
        expected = "vim|waiting for input|todo.md"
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
