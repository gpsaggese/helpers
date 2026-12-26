"""
Tests for `git_branch_delete.py`.

Import as:

import dev_scripts_helpers.git.test.test_git_branch_delete as dsggttgibrd
"""

import json
import unittest.mock as umock
from typing import Any, Dict, List, Tuple

import helpers.hgit as hgit
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

import dev_scripts_helpers.git.git_branch_delete as dsggibrd

# pylint: disable=protected-access


def _get_system_calls(mock_system: umock.Mock) -> str:
    """
    Format `hsystem.system()` invocations recorded on a mock.

    :param mock_system: mock installed on `hsystem.system`
    :return: newline-separated `str(call(...))` for each call
    """
    return "\n".join(map(str, mock_system.mock_calls))


def _get_pr(number: int) -> Dict[str, Any]:
    """
    Build the PR info returned by `gh pr list`.

    :param number: PR number
    :return: PR info with the keys `number`, `url`, and `title`
    """
    pr = {
        "number": number,
        "url": f"https://github.com/org/repo/pull/{number}",
        "title": "HelpersTask123_Fix_bug",
    }
    return pr


# #############################################################################
# Test__dassert_deletable_branch_name
# #############################################################################


class Test__dassert_deletable_branch_name(hunitest.TestCase):
    """
    Test `_dassert_deletable_branch_name()`.
    """

    def test1(self) -> None:
        """
        Test that a regular branch name does not raise.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        # Run test and check outputs.
        dsggibrd._dassert_deletable_branch_name(branch_name)

    def test2(self) -> None:
        """
        Test that `master` is refused.
        """
        # Prepare inputs.
        branch_name = "master"
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dsggibrd._dassert_deletable_branch_name(branch_name)
        self.assertIn("protected branch 'master'", str(cm.exception))

    def test3(self) -> None:
        """
        Test that a detached HEAD is refused.
        """
        # Prepare inputs.
        branch_name = "HEAD"
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dsggibrd._dassert_deletable_branch_name(branch_name)
        self.assertIn("protected branch 'HEAD'", str(cm.exception))

    def test4(self) -> None:
        """
        Test that an empty name is refused.
        """
        # Prepare inputs.
        branch_name = ""
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dsggibrd._dassert_deletable_branch_name(branch_name)
        self.assertIn("Branch name cannot be empty", str(cm.exception))


# #############################################################################
# Test__dassert_not_in_linked_worktree
# #############################################################################


class Test__dassert_not_in_linked_worktree(hunitest.TestCase):
    """
    Test `_dassert_not_in_linked_worktree()`.
    """

    def test1(self) -> None:
        """
        Test that the current branch in the main repo does not raise.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        current_branch = "HelpersTask123_Fix_bug"
        # Run test and check outputs.
        with umock.patch.object(hgit, "is_git_worktree", return_value=False):
            dsggibrd._dassert_not_in_linked_worktree(branch_name, current_branch)

    def test2(self) -> None:
        """
        Test that the current branch in a linked worktree raises.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        current_branch = "HelpersTask123_Fix_bug"
        # Run test and check outputs.
        with (
            umock.patch.object(hgit, "is_git_worktree", return_value=True),
            self.assertRaises(AssertionError) as cm,
        ):
            dsggibrd._dassert_not_in_linked_worktree(branch_name, current_branch)
        self.assertIn("git_worktree_tmux.py", str(cm.exception))

    def test3(self) -> None:
        """
        Test that another branch not checked out anywhere does not raise.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        current_branch = "master"
        # Run test and check outputs.
        with umock.patch.object(
            dsggibrd, "_get_branch_worktree", return_value=""
        ):
            dsggibrd._dassert_not_in_linked_worktree(branch_name, current_branch)

    def test4(self) -> None:
        """
        Test that another branch checked out in a worktree raises.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        current_branch = "master"
        # Run test and check outputs.
        with (
            umock.patch.object(
                dsggibrd,
                "_get_branch_worktree",
                return_value="/src/helpers_worktree_123",
            ),
            self.assertRaises(AssertionError) as cm,
        ):
            dsggibrd._dassert_not_in_linked_worktree(branch_name, current_branch)
        self.assertIn("is checked out in a worktree", str(cm.exception))


# #############################################################################
# Test__get_open_prs
# #############################################################################


class Test__get_open_prs(hunitest.TestCase):
    """
    Test `_get_open_prs()`.
    """

    def helper(self, output: str, expected: List[Dict[str, Any]]) -> None:
        """
        Run `_get_open_prs()` with a mocked `gh` output and check the result.

        :param output: JSON printed by `gh pr list`
        :param expected: expected PRs
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        # Run test.
        with umock.patch.object(
            hsystem, "system_to_string", return_value=(0, output)
        ) as mock_system_to_string:
            actual = dsggibrd._get_open_prs(branch_name)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))
        actual_cmd = mock_system_to_string.call_args.args[0]
        expected_cmd = (
            "gh pr list --head HelpersTask123_Fix_bug --state open "
            "--json number,url,title"
        )
        self.assert_equal(actual_cmd, expected_cmd)

    def test1(self) -> None:
        """
        Test that an open PR is returned.
        """
        # Prepare inputs.
        output = json.dumps([_get_pr(7)])
        # Prepare outputs.
        expected = [_get_pr(7)]
        # Run test and check outputs.
        self.helper(output, expected)

    def test2(self) -> None:
        """
        Test that no PR gives an empty list.
        """
        # Prepare inputs.
        output = "[]"
        # Prepare outputs.
        expected: List[Dict[str, Any]] = []
        # Run test and check outputs.
        self.helper(output, expected)


# #############################################################################
# Test__get_commit_counts
# #############################################################################


class Test__get_commit_counts(hunitest.TestCase):
    """
    Test `_get_commit_counts()`.
    """

    def test1(self) -> None:
        """
        Test the counts when the remote branch exists.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        outputs = [(0, "3\n"), (0, "1\n")]
        # Prepare outputs.
        expected = (3, 1)
        expected_cmds = """
        git rev-list --count origin/master..HelpersTask123_Fix_bug
        git rev-list --count origin/HelpersTask123_Fix_bug..HelpersTask123_Fix_bug
        """
        # Run test.
        with umock.patch.object(
            hsystem, "system_to_string", side_effect=outputs
        ) as mock_system_to_string:
            actual = dsggibrd._get_commit_counts(branch_name, True)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))
        actual_cmds = "\n".join(
            call.args[0] for call in mock_system_to_string.call_args_list
        )
        self.assert_equal(
            actual_cmds, expected_cmds, fuzzy_match=True, dedent=True
        )

    def test2(self) -> None:
        """
        Test that all the commits are unpushed when there is no remote branch.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        outputs = [(0, "2\n")]
        # Prepare outputs.
        expected = (2, 2)
        # Run test.
        with umock.patch.object(
            hsystem, "system_to_string", side_effect=outputs
        ) as mock_system_to_string:
            actual = dsggibrd._get_commit_counts(branch_name, False)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))
        mock_system_to_string.assert_called_once()


# #############################################################################
# Test__get_summary
# #############################################################################


class Test__get_summary(hunitest.TestCase):
    """
    Test `_get_summary()`.
    """

    def test1(self) -> None:
        """
        Test a branch with a local copy, a remote copy, and an open PR.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        # Prepare outputs.
        expected = """
        Branch 'HelpersTask123_Fix_bug':
        - local: delete (3 commits ahead of origin/master, 1 not pushed)
        - remote: delete
        - PR: close #7 https://github.com/org/repo/pull/7
        """
        # Run test.
        actual = dsggibrd._get_summary(
            branch_name, True, True, 3, 1, [_get_pr(7)]
        )
        # Check outputs.
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)

    def test2(self) -> None:
        """
        Test a branch that exists only on the remote and has no PR.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        # Prepare outputs.
        expected = """
        Branch 'HelpersTask123_Fix_bug':
        - local: not found
        - remote: delete
        - PR: no open PR
        """
        # Run test.
        actual = dsggibrd._get_summary(branch_name, False, True, 0, 0, [])
        # Check outputs.
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)

    def test3(self) -> None:
        """
        Test that `keep_remote` is reported.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        # Prepare outputs.
        expected = """
        Branch 'HelpersTask123_Fix_bug':
        - local: delete (1 commits ahead of origin/master, 0 not pushed)
        - remote: keep
        - PR: no open PR
        """
        # Run test.
        actual = dsggibrd._get_summary(
            branch_name, True, True, 1, 0, [], keep_remote=True
        )
        # Check outputs.
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)


# #############################################################################
# Test__get_switch_cmd
# #############################################################################


class Test__get_switch_cmd(hunitest.TestCase):
    """
    Test `_get_switch_cmd()`.
    """

    def test1(self) -> None:
        """
        Test that `master` is checked out when it is free.
        """
        # Run test.
        with umock.patch.object(
            hgit, "is_master_checked_out_elsewhere", return_value=False
        ):
            actual = dsggibrd._get_switch_cmd()
        # Check outputs.
        self.assert_equal(actual, "git checkout master")

    def test2(self) -> None:
        """
        Test that `origin/master` is detached when `master` is in a worktree.
        """
        # Run test.
        with umock.patch.object(
            hgit, "is_master_checked_out_elsewhere", return_value=True
        ):
            actual = dsggibrd._get_switch_cmd()
        # Check outputs.
        self.assert_equal(actual, "git checkout --detach origin/master")


# #############################################################################
# Test__get_delete_plan
# #############################################################################


class Test__get_delete_plan(hunitest.TestCase):
    """
    Test `_get_delete_plan()`.
    """

    def helper(
        self,
        current_branch: str,
        local_exists: bool,
        remote_exists: bool,
        open_prs: List[Dict[str, Any]],
        expected: str,
        *,
        keep_remote: bool = False,
    ) -> None:
        """
        Run `_get_delete_plan()` and check the commands.

        :param current_branch: branch checked out in the current dir
        :param local_exists: whether the local branch exists
        :param remote_exists: whether the remote branch exists
        :param open_prs: open PRs of the branch
        :param expected: expected commands, one per line
        :param keep_remote: whether to keep the remote branch
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        switch_cmd = "git checkout master"
        # Run test.
        cmds = dsggibrd._get_delete_plan(
            branch_name,
            current_branch,
            local_exists,
            remote_exists,
            open_prs,
            switch_cmd,
            keep_remote=keep_remote,
        )
        # Check outputs.
        actual = "\n".join(cmds)
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)

    def test1(self) -> None:
        """
        Test the full plan for the checked-out branch with an open PR.
        """
        # Prepare outputs.
        expected = """
        git checkout master
        gh pr close 7 --comment 'Branch deleted'
        git push origin --delete HelpersTask123_Fix_bug
        git branch -D HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("HelpersTask123_Fix_bug", True, True, [_get_pr(7)], expected)

    def test2(self) -> None:
        """
        Test that no switch is planned when the branch is not checked out.
        """
        # Prepare outputs.
        expected = """
        gh pr close 7 --comment 'Branch deleted'
        git push origin --delete HelpersTask123_Fix_bug
        git branch -D HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("master", True, True, [_get_pr(7)], expected)

    def test3(self) -> None:
        """
        Test that no PR means no `gh pr close`.
        """
        # Prepare outputs.
        expected = """
        git push origin --delete HelpersTask123_Fix_bug
        git branch -D HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("master", True, True, [], expected)

    def test4(self) -> None:
        """
        Test that a missing remote branch is not deleted.
        """
        # Prepare outputs.
        expected = """
        git branch -D HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("master", True, False, [], expected)

    def test5(self) -> None:
        """
        Test that a missing local branch is not deleted.
        """
        # Prepare outputs.
        expected = """
        git push origin --delete HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("master", False, True, [], expected)

    def test6(self) -> None:
        """
        Test that `keep_remote` keeps the remote branch but closes the PR.
        """
        # Prepare outputs.
        expected = """
        gh pr close 7 --comment 'Branch deleted'
        git branch -D HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper(
            "master", True, True, [_get_pr(7)], expected, keep_remote=True
        )

    def test7(self) -> None:
        """
        Test that every open PR of the branch is closed.
        """
        # Prepare outputs.
        expected = """
        gh pr close 7 --comment 'Branch deleted'
        gh pr close 8 --comment 'Branch deleted'
        """
        # Run test and check outputs.
        self.helper(
            "master",
            False,
            False,
            [_get_pr(7), _get_pr(8)],
            expected,
        )


# #############################################################################
# Test__delete_branch
# #############################################################################


class Test__delete_branch(hunitest.TestCase):
    """
    Test `_delete_branch()`.
    """

    def helper(
        self,
        branch_name: str,
        current_branch: str,
        expected: str,
        *,
        local_exists: bool = True,
        remote_exists: bool = True,
        open_prs: Any = None,
        confirm: bool = False,
        dry_run: bool = False,
    ) -> Tuple[umock.Mock, umock.Mock]:
        """
        Run `_delete_branch()` with the git and GitHub state mocked.

        :param branch_name: branch to delete, or "" for the current one
        :param current_branch: branch checked out in the current dir
        :param expected: expected `hsystem.system()` calls
        :param local_exists: whether the local branch exists
        :param remote_exists: whether the remote branch exists
        :param open_prs: open PRs of the branch (default: one PR)
        :param confirm: ask for confirmation
        :param dry_run: do not run the commands
        :return: mocks of `hsystem.query_yes_no()` and `hgit.is_client_clean()`,
            to check the prompt and the cleanliness check
        """
        if open_prs is None:
            open_prs = [_get_pr(7)]

        def _does_branch_exist(branch_name: str, mode: str) -> bool:
            return local_exists if mode == "git_local" else remote_exists

        # Run test.
        with (
            umock.patch.object(
                hgit, "get_branch_name", return_value=current_branch
            ),
            umock.patch.object(hgit, "is_git_worktree", return_value=False),
            umock.patch.object(hgit, "is_client_clean") as mock_is_clean,
            umock.patch.object(
                hgit, "does_branch_exist", side_effect=_does_branch_exist
            ),
            umock.patch.object(
                hgit, "is_master_checked_out_elsewhere", return_value=False
            ),
            umock.patch.object(
                dsggibrd, "_get_branch_worktree", return_value=""
            ),
            umock.patch.object(dsggibrd, "_get_open_prs", return_value=open_prs),
            umock.patch.object(
                dsggibrd, "_get_commit_counts", return_value=(3, 1)
            ),
            umock.patch.object(hsystem, "system", return_value=0) as mock_system,
            umock.patch.object(hsystem, "query_yes_no") as mock_query,
        ):
            dsggibrd._delete_branch(
                branch_name, confirm=confirm, dry_run=dry_run
            )
        # Check outputs.
        actual = _get_system_calls(mock_system)
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)
        return mock_query, mock_is_clean

    def test1(self) -> None:
        """
        Test deleting the current branch: switch, close PR, delete both.
        """
        # Prepare outputs.
        expected = """
        call('git checkout master', suppress_output=False)
        call("gh pr close 7 --comment 'Branch deleted'", suppress_output=False)
        call('git push origin --delete HelpersTask123_Fix_bug', suppress_output=False)
        call('git branch -D HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test and check outputs.
        _, mock_is_clean = self.helper("", "HelpersTask123_Fix_bug", expected)
        # The switch needs a clean client.
        mock_is_clean.assert_called_once()

    def test2(self) -> None:
        """
        Test deleting a branch by name from `master`: no switch, no clean check.
        """
        # Prepare outputs.
        expected = """
        call("gh pr close 7 --comment 'Branch deleted'", suppress_output=False)
        call('git push origin --delete HelpersTask123_Fix_bug', suppress_output=False)
        call('git branch -D HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test and check outputs.
        _, mock_is_clean = self.helper(
            "HelpersTask123_Fix_bug", "master", expected
        )
        mock_is_clean.assert_not_called()

    def test3(self) -> None:
        """
        Test that a dry run runs no command and does not prompt.
        """
        # Prepare outputs.
        expected = ""
        # Run test and check outputs.
        mock_query, _ = self.helper(
            "HelpersTask123_Fix_bug",
            "master",
            expected,
            confirm=True,
            dry_run=True,
        )
        mock_query.assert_not_called()

    def test4(self) -> None:
        """
        Test that the confirmation prompt shows the summary.
        """
        # Prepare outputs.
        expected = """
        call('git branch -D HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test.
        mock_query, _ = self.helper(
            "HelpersTask123_Fix_bug",
            "master",
            expected,
            remote_exists=False,
            open_prs=[],
            confirm=True,
        )
        # Check outputs.
        mock_query.assert_called_once()
        question = mock_query.call_args.args[0]
        self.assertIn("3 commits ahead of origin/master", question)
        self.assertEqual(mock_query.call_args.kwargs, {"abort_on_no": True})

    def test5(self) -> None:
        """
        Test that nothing runs when the branch exists nowhere.
        """
        # Prepare outputs.
        expected = ""
        # Run test and check outputs.
        self.helper(
            "HelpersTask123_Fix_bug",
            "master",
            expected,
            local_exists=False,
            remote_exists=False,
            open_prs=[],
        )

    def test6(self) -> None:
        """
        Test that `master` is refused before anything runs.
        """
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper("", "master", "")
        self.assertIn("protected branch 'master'", str(cm.exception))


# #############################################################################
# Test__parse
# #############################################################################


class Test__parse(hunitest.TestCase):
    """
    Test the parser built by `dsggibrd._parse()`.
    """

    def test1(self) -> None:
        """
        Test that the defaults delete everything after a confirmation.
        """
        # Prepare inputs.
        parser = dsggibrd._parse()
        argv: List[str] = []
        # Prepare outputs.
        expected = (
            "branch_name='' keep_remote=False no_confirm=False "
            "no_abort_if_not_clean=False dry_run=False"
        )
        # Run test.
        args = parser.parse_args(argv)
        # Check outputs.
        actual = (
            f"branch_name='{args.branch_name}' keep_remote={args.keep_remote} "
            f"no_confirm={args.no_confirm} "
            f"no_abort_if_not_clean={args.no_abort_if_not_clean} "
            f"dry_run={args.dry_run}"
        )
        self.assert_equal(actual, expected)

    def test2(self) -> None:
        """
        Test that every flag is parsed.
        """
        # Prepare inputs.
        parser = dsggibrd._parse()
        argv = [
            "--branch_name",
            "HelpersTask123_Fix_bug",
            "--keep_remote",
            "--no_confirm",
            "--no_abort_if_not_clean",
            "--dry_run",
        ]
        # Prepare outputs.
        expected = (
            "branch_name='HelpersTask123_Fix_bug' keep_remote=True "
            "no_confirm=True no_abort_if_not_clean=True dry_run=True"
        )
        # Run test.
        args = parser.parse_args(argv)
        # Check outputs.
        actual = (
            f"branch_name='{args.branch_name}' keep_remote={args.keep_remote} "
            f"no_confirm={args.no_confirm} "
            f"no_abort_if_not_clean={args.no_abort_if_not_clean} "
            f"dry_run={args.dry_run}"
        )
        self.assert_equal(actual, expected)


# #############################################################################
# Test_git_branch_delete_py
# #############################################################################


class Test_git_branch_delete_py(hunitest.TestCase):
    """
    End-to-end smoke test for the `git_branch_delete.py` executable.
    """

    def test1(self) -> None:
        """
        Test that `--help` runs successfully.
        """
        # Prepare inputs.
        exec_path = hgit.find_file_in_git_tree("git_branch_delete.py")
        cmd = f"{exec_path} --help"
        # Run test.
        rc, _ = hsystem.system_to_string(cmd)
        # Check outputs.
        self.assertEqual(rc, 0)
