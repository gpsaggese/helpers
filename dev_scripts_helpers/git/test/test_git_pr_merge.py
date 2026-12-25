"""
Tests for `git_pr_merge.py`.

Import as:

import dev_scripts_helpers.git.test.test_git_pr_merge as dsggttgiprm
"""

import json
import unittest.mock as umock
from typing import Any, Dict, List, Tuple

import helpers.hgit as hgit
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

import dev_scripts_helpers.git.git_pr_merge as dsggiprm

# pylint: disable=protected-access


def _get_system_calls(mock_system: umock.Mock) -> str:
    """
    Format `hsystem.system()` invocations recorded on a mock.

    :param mock_system: mock installed on `hsystem.system`
    :return: newline-separated `str(call(...))` for each call
    """
    return "\n".join(map(str, mock_system.mock_calls))


def _get_pr(number: int, **kwargs: Any) -> Dict[str, Any]:
    """
    Build the PR info returned by `gh pr view`.

    :param number: PR number
    :param kwargs: fields to override
    :return: PR info
    """
    pr = {
        "number": number,
        "url": f"https://github.com/org/repo/pull/{number}",
        "title": "HelpersTask123_Fix_bug",
        "state": "OPEN",
        "isDraft": False,
        "isCrossRepository": False,
        "headRefName": "HelpersTask123_Fix_bug",
        "baseRefName": "master",
    }
    pr.update(kwargs)
    return pr


# #############################################################################
# Test__dassert_mergeable_pr
# #############################################################################


class Test__dassert_mergeable_pr(hunitest.TestCase):
    """
    Test `_dassert_mergeable_pr()`.
    """

    def test1(self) -> None:
        """
        Test that an open PR from a regular branch does not raise.
        """
        # Prepare inputs.
        pr = _get_pr(7)
        # Run test and check outputs.
        dsggiprm._dassert_mergeable_pr(pr)

    def test2(self) -> None:
        """
        Test that a merged PR is refused.
        """
        # Prepare inputs.
        pr = _get_pr(7, state="MERGED")
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dsggiprm._dassert_mergeable_pr(pr)
        self.assertIn("must be open", str(cm.exception))

    def test3(self) -> None:
        """
        Test that a draft PR is refused.
        """
        # Prepare inputs.
        pr = _get_pr(7, isDraft=True)
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dsggiprm._dassert_mergeable_pr(pr)
        self.assertIn("gh pr ready 7", str(cm.exception))

    def test4(self) -> None:
        """
        Test that a PR from a fork is refused.
        """
        # Prepare inputs.
        pr = _get_pr(7, isCrossRepository=True)
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dsggiprm._dassert_mergeable_pr(pr)
        self.assertIn("comes from a fork", str(cm.exception))

    def test5(self) -> None:
        """
        Test that a PR whose head is `master` is refused.
        """
        # Prepare inputs.
        pr = _get_pr(7, headRefName="master")
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dsggiprm._dassert_mergeable_pr(pr)
        self.assertIn("protected branch 'master'", str(cm.exception))


# #############################################################################
# Test__is_checked_out_in_worktree
# #############################################################################


class Test__is_checked_out_in_worktree(hunitest.TestCase):
    """
    Test `_is_checked_out_in_worktree()`.
    """

    def helper(
        self,
        current_branch: str,
        is_git_worktree: bool,
        branch_worktree: str,
        expected: bool,
    ) -> None:
        """
        Run `_is_checked_out_in_worktree()` with the git state mocked.

        :param current_branch: branch checked out in the current dir
        :param is_git_worktree: whether the current dir is a linked worktree
        :param branch_worktree: dir where the branch is checked out, or ""
        :param expected: expected result
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        # Run test.
        with (
            umock.patch.object(
                hgit, "is_git_worktree", return_value=is_git_worktree
            ),
            umock.patch.object(
                dsggiprm, "_get_branch_worktree", return_value=branch_worktree
            ),
        ):
            actual = dsggiprm._is_checked_out_in_worktree(
                branch_name, current_branch
            )
        # Check outputs.
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test that the current branch in the main repo can be deleted.
        """
        self.helper("HelpersTask123_Fix_bug", False, "", False)

    def test2(self) -> None:
        """
        Test that the current branch in a linked worktree can't be deleted.
        """
        self.helper("HelpersTask123_Fix_bug", True, "", True)

    def test3(self) -> None:
        """
        Test that a branch not checked out anywhere can be deleted.
        """
        self.helper("master", False, "", False)

    def test4(self) -> None:
        """
        Test that a branch checked out in another worktree can't be deleted.
        """
        self.helper("master", False, "/src/helpers", True)


# #############################################################################
# Test__get_pr
# #############################################################################


class Test__get_pr(hunitest.TestCase):
    """
    Test `_get_pr()`.
    """

    def test1(self) -> None:
        """
        Test that the PR info is parsed from the `gh` output.
        """
        # Prepare inputs.
        selector = "HelpersTask123_Fix_bug"
        output = json.dumps(_get_pr(7))
        # Prepare outputs.
        expected = _get_pr(7)
        expected_cmd = (
            "gh pr view HelpersTask123_Fix_bug --json "
            "number,url,title,state,isDraft,isCrossRepository,headRefName,"
            "baseRefName"
        )
        # Run test.
        with umock.patch.object(
            hsystem, "system_to_string", return_value=(0, output)
        ) as mock_system_to_string:
            actual = dsggiprm._get_pr(selector)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))
        actual_cmd = mock_system_to_string.call_args.args[0]
        self.assert_equal(actual_cmd, expected_cmd)

    def test2(self) -> None:
        """
        Test that a hint printed by `gh` before the JSON is skipped.
        """
        # Prepare inputs.
        selector = "HelpersTask123_Fix_bug"
        hint = "hint: use `gh event listen` instead of polling\n  - It prints\n"
        output = hint + json.dumps(_get_pr(7)) + "\n"
        # Prepare outputs.
        expected = _get_pr(7)
        # Run test.
        with umock.patch.object(
            hsystem, "system_to_string", return_value=(0, output)
        ):
            actual = dsggiprm._get_pr(selector)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))


# #############################################################################
# Test__get_num_unpushed
# #############################################################################


class Test__get_num_unpushed(hunitest.TestCase):
    """
    Test `_get_num_unpushed()`.
    """

    def test1(self) -> None:
        """
        Test that the count is parsed from `git rev-list`.
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        # Prepare outputs.
        expected = 2
        expected_cmd = (
            "git rev-list --count "
            "origin/HelpersTask123_Fix_bug..HelpersTask123_Fix_bug"
        )
        # Run test.
        with umock.patch.object(
            hsystem, "system_to_string", return_value=(0, "2\n")
        ) as mock_system_to_string:
            actual = dsggiprm._get_num_unpushed(branch_name)
        # Check outputs.
        self.assertEqual(actual, expected)
        actual_cmd = mock_system_to_string.call_args.args[0]
        self.assert_equal(actual_cmd, expected_cmd)


# #############################################################################
# Test__get_local_branch_action
# #############################################################################


class Test__get_local_branch_action(hunitest.TestCase):
    """
    Test `_get_local_branch_action()`.
    """

    def helper(
        self,
        local_exists: bool,
        in_worktree: bool,
        num_unpushed: int,
        expected: Tuple[bool, str],
        *,
        delete_branch: bool = True,
    ) -> None:
        """
        Run `_get_local_branch_action()` with the git state mocked.

        :param local_exists: whether the local branch exists
        :param in_worktree: whether the branch is checked out in a worktree
        :param num_unpushed: number of commits not pushed
        :param expected: expected result
        :param delete_branch: whether the user asked to delete the branch
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        current_branch = "master"
        # Run test.
        with (
            umock.patch.object(
                dsggiprm, "_is_checked_out_in_worktree", return_value=in_worktree
            ),
            umock.patch.object(
                dsggiprm, "_get_num_unpushed", return_value=num_unpushed
            ),
        ):
            actual = dsggiprm._get_local_branch_action(
                branch_name,
                current_branch,
                local_exists,
                delete_branch=delete_branch,
            )
        # Check outputs.
        self.assert_equal(str(actual), str(expected))

    def test1(self) -> None:
        """
        Test that a pushed branch that is free gets deleted.
        """
        self.helper(True, False, 0, (True, ""))

    def test2(self) -> None:
        """
        Test that `--no_delete_branch` keeps the branch.
        """
        self.helper(
            True, False, 0, (False, "--no_delete_branch"), delete_branch=False
        )

    def test3(self) -> None:
        """
        Test that a missing local branch is not deleted.
        """
        self.helper(False, False, 0, (False, "not found"))

    def test4(self) -> None:
        """
        Test that a branch in a worktree is kept with the command to finish.
        """
        reason = (
            "checked out in a worktree: delete it with "
            "`git_worktree_tmux.py --branch_name HelpersTask123_Fix_bug "
            "--action delete`"
        )
        expected = (False, reason)
        self.helper(True, True, 0, expected)

    def test5(self) -> None:
        """
        Test that a branch with unpushed commits is kept.
        """
        self.helper(True, False, 2, (False, "2 commits not pushed"))


# #############################################################################
# Test__get_summary
# #############################################################################


class Test__get_summary(hunitest.TestCase):
    """
    Test `_get_summary()`.
    """

    def test1(self) -> None:
        """
        Test a merge as admin that deletes both branches.
        """
        # Prepare outputs.
        expected = """
        PR #7 'HelpersTask123_Fix_bug' https://github.com/org/repo/pull/7:
        - merge: squash 'HelpersTask123_Fix_bug' into 'master' as admin
        - remote branch: delete
        - local branch: delete
        """
        # Run test.
        actual = dsggiprm._get_summary(_get_pr(7), True, True, "")
        # Check outputs.
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)

    def test2(self) -> None:
        """
        Test a merge without admin that keeps the local branch.
        """
        # Prepare outputs.
        expected = """
        PR #7 'HelpersTask123_Fix_bug' https://github.com/org/repo/pull/7:
        - merge: squash 'HelpersTask123_Fix_bug' into 'master' without admin
        - remote branch: keep
        - local branch: keep (--no_delete_branch)
        """
        # Run test.
        actual = dsggiprm._get_summary(
            _get_pr(7), False, False, "--no_delete_branch", admin=False
        )
        # Check outputs.
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)


# #############################################################################
# Test__get_merge_cmd
# #############################################################################


class Test__get_merge_cmd(hunitest.TestCase):
    """
    Test `_get_merge_cmd()`.
    """

    def test1(self) -> None:
        """
        Test that the merge squashes as admin.
        """
        # Run test.
        actual = dsggiprm._get_merge_cmd(7)
        # Check outputs.
        self.assert_equal(actual, "gh pr merge 7 --squash --admin")

    def test2(self) -> None:
        """
        Test that `admin=False` drops `--admin`.
        """
        # Run test.
        actual = dsggiprm._get_merge_cmd(7, admin=False)
        # Check outputs.
        self.assert_equal(actual, "gh pr merge 7 --squash")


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
            actual = dsggiprm._get_switch_cmd()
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
            actual = dsggiprm._get_switch_cmd()
        # Check outputs.
        self.assert_equal(actual, "git checkout --detach origin/master")


# #############################################################################
# Test__get_cleanup_plan
# #############################################################################


class Test__get_cleanup_plan(hunitest.TestCase):
    """
    Test `_get_cleanup_plan()`.
    """

    def helper(
        self,
        current_branch: str,
        remote_exists: bool,
        delete_local: bool,
        expected: str,
    ) -> None:
        """
        Run `_get_cleanup_plan()` and check the commands.

        :param current_branch: branch checked out in the current dir
        :param remote_exists: whether the remote branch still exists
        :param delete_local: whether to delete the local branch
        :param expected: expected commands, one per line
        """
        # Prepare inputs.
        branch_name = "HelpersTask123_Fix_bug"
        switch_cmd = "git checkout master"
        # Run test.
        cmds = dsggiprm._get_cleanup_plan(
            branch_name, current_branch, remote_exists, delete_local, switch_cmd
        )
        # Check outputs.
        actual = "\n".join(cmds)
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)

    def test1(self) -> None:
        """
        Test the full plan for the checked-out branch.
        """
        # Prepare outputs.
        expected = """
        git push origin --delete HelpersTask123_Fix_bug
        git checkout master
        git branch -D HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("HelpersTask123_Fix_bug", True, True, expected)

    def test2(self) -> None:
        """
        Test that no switch is planned when the branch is not checked out.
        """
        # Prepare outputs.
        expected = """
        git push origin --delete HelpersTask123_Fix_bug
        git branch -D HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("master", True, True, expected)

    def test3(self) -> None:
        """
        Test that a remote branch deleted by GitHub is not deleted again.
        """
        # Prepare outputs.
        expected = """
        git branch -D HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("master", False, True, expected)

    def test4(self) -> None:
        """
        Test that a kept local branch plans only the remote deletion, and no
        switch.
        """
        # Prepare outputs.
        expected = """
        git push origin --delete HelpersTask123_Fix_bug
        """
        # Run test and check outputs.
        self.helper("HelpersTask123_Fix_bug", True, False, expected)

    def test5(self) -> None:
        """
        Test that nothing is planned when both branches are already gone.
        """
        # Prepare outputs.
        expected = ""
        # Run test and check outputs.
        self.helper("master", False, False, expected)


# #############################################################################
# Test__merge_pr
# #############################################################################


class Test__merge_pr(hunitest.TestCase):
    """
    Test `_merge_pr()`.
    """

    def helper(
        self,
        pr_number: int,
        branch_name: str,
        current_branch: str,
        expected: str,
        *,
        pr: Any = None,
        remote_exists_after: bool = True,
        local_exists: bool = True,
        in_worktree: bool = False,
        num_unpushed: int = 0,
        is_clean: bool = True,
        admin: bool = True,
        delete_branch: bool = True,
        confirm: bool = False,
        dry_run: bool = False,
    ) -> Tuple[umock.Mock, umock.Mock, umock.Mock]:
        """
        Run `_merge_pr()` with the git and GitHub state mocked.

        :param pr_number: PR number passed by the user, or 0
        :param branch_name: branch passed by the user, or ""
        :param current_branch: branch checked out in the current dir
        :param expected: expected `hsystem.system()` calls
        :param pr: PR info (default: an open PR #7)
        :param remote_exists_after: whether the remote branch is still there
            after the merge
        :param local_exists: whether the local branch exists
        :param in_worktree: whether the branch is checked out in a worktree
        :param num_unpushed: number of commits not pushed
        :param is_clean: whether the client is clean
        :param admin: bypass the branch protection rules
        :param delete_branch: delete the branches
        :param confirm: ask for confirmation
        :param dry_run: do not run the commands
        :return: mocks of `hsystem.query_yes_no()`, `hgit.is_client_clean()`,
            and `_get_pr()`, to check the prompt, the cleanliness check, and
            the PR lookup
        """
        if pr is None:
            pr = _get_pr(7)
        # The remote branch is checked twice: before and after the merge.
        remote_states = [True, remote_exists_after]

        def _does_branch_exist(branch_name: str, mode: str) -> bool:
            if mode == "git_local":
                return local_exists
            return remote_states.pop(0)

        # Run test.
        with (
            umock.patch.object(
                hgit, "get_branch_name", return_value=current_branch
            ),
            umock.patch.object(
                hgit, "is_client_clean", return_value=is_clean
            ) as mock_is_clean,
            umock.patch.object(
                hgit, "does_branch_exist", side_effect=_does_branch_exist
            ),
            umock.patch.object(
                hgit, "is_master_checked_out_elsewhere", return_value=False
            ),
            umock.patch.object(
                dsggiprm, "_is_checked_out_in_worktree", return_value=in_worktree
            ),
            umock.patch.object(
                dsggiprm, "_get_num_unpushed", return_value=num_unpushed
            ),
            umock.patch.object(dsggiprm, "_get_pr", return_value=pr) as mock_pr,
            umock.patch.object(hsystem, "system", return_value=0) as mock_system,
            umock.patch.object(hsystem, "query_yes_no") as mock_query,
        ):
            dsggiprm._merge_pr(
                pr_number,
                branch_name,
                admin=admin,
                delete_branch=delete_branch,
                confirm=confirm,
                dry_run=dry_run,
            )
        # Check outputs.
        actual = _get_system_calls(mock_system)
        self.assert_equal(actual, expected, fuzzy_match=True, dedent=True)
        return mock_query, mock_is_clean, mock_pr

    def test1(self) -> None:
        """
        Test merging the current branch: merge, delete remote, switch, delete
        local.
        """
        # Prepare outputs.
        expected = """
        call('gh pr merge 7 --squash --admin', suppress_output=False)
        call('git push origin --delete HelpersTask123_Fix_bug', suppress_output=False)
        call('git checkout master', suppress_output=False)
        call('git branch -D HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test and check outputs.
        _, mock_is_clean, mock_pr = self.helper(
            0, "", "HelpersTask123_Fix_bug", expected
        )
        # The switch needs a clean client.
        mock_is_clean.assert_called_once()
        # The PR is looked up by the current branch.
        mock_pr.assert_called_once_with("HelpersTask123_Fix_bug")

    def test2(self) -> None:
        """
        Test merging a PR by number from `master`: no switch, no clean check.
        """
        # Prepare outputs.
        expected = """
        call('gh pr merge 7 --squash --admin', suppress_output=False)
        call('git push origin --delete HelpersTask123_Fix_bug', suppress_output=False)
        call('git branch -D HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test and check outputs.
        _, mock_is_clean, mock_pr = self.helper(7, "", "master", expected)
        mock_is_clean.assert_not_called()
        mock_pr.assert_called_once_with("7")

    def test3(self) -> None:
        """
        Test that the branch passed by the user is used to find the PR.
        """
        # Prepare outputs.
        expected = """
        call('gh pr merge 7 --squash --admin', suppress_output=False)
        call('git push origin --delete HelpersTask123_Fix_bug', suppress_output=False)
        call('git branch -D HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test and check outputs.
        _, _, mock_pr = self.helper(
            0, "HelpersTask123_Fix_bug", "master", expected
        )
        mock_pr.assert_called_once_with("HelpersTask123_Fix_bug")

    def test4(self) -> None:
        """
        Test that a dry run runs no command and does not prompt.
        """
        # Prepare outputs.
        expected = ""
        # Run test and check outputs.
        mock_query, _, _ = self.helper(
            7, "", "master", expected, confirm=True, dry_run=True
        )
        mock_query.assert_not_called()

    def test5(self) -> None:
        """
        Test that the confirmation prompt shows the summary.
        """
        # Prepare outputs.
        expected = """
        call('gh pr merge 7 --squash --admin', suppress_output=False)
        call('git push origin --delete HelpersTask123_Fix_bug', suppress_output=False)
        call('git branch -D HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test.
        mock_query, _, _ = self.helper(7, "", "master", expected, confirm=True)
        # Check outputs.
        mock_query.assert_called_once()
        question = mock_query.call_args.args[0]
        self.assertIn("squash 'HelpersTask123_Fix_bug' into 'master'", question)
        self.assertEqual(mock_query.call_args.kwargs, {"abort_on_no": True})

    def test6(self) -> None:
        """
        Test that a remote branch deleted by GitHub on merge is not deleted
        again.
        """
        # Prepare outputs.
        expected = """
        call('gh pr merge 7 --squash --admin', suppress_output=False)
        call('git branch -D HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test and check outputs.
        self.helper(7, "", "master", expected, remote_exists_after=False)

    def test7(self) -> None:
        """
        Test that a branch checked out in a worktree keeps the local branch.
        """
        # Prepare outputs.
        expected = """
        call('gh pr merge 7 --squash --admin', suppress_output=False)
        call('git push origin --delete HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test and check outputs.
        _, mock_is_clean, _ = self.helper(
            7, "", "HelpersTask123_Fix_bug", expected, in_worktree=True
        )
        # No switch is needed, so no clean check.
        mock_is_clean.assert_not_called()

    def test8(self) -> None:
        """
        Test that unpushed commits keep the local branch.
        """
        # Prepare outputs.
        expected = """
        call('gh pr merge 7 --squash --admin', suppress_output=False)
        call('git push origin --delete HelpersTask123_Fix_bug', suppress_output=False)
        """
        # Run test and check outputs.
        self.helper(7, "", "master", expected, num_unpushed=1)

    def test9(self) -> None:
        """
        Test that `delete_branch=False` and `admin=False` only merge.
        """
        # Prepare outputs.
        expected = """
        call('gh pr merge 7 --squash', suppress_output=False)
        """
        # Run test and check outputs.
        self.helper(7, "", "master", expected, admin=False, delete_branch=False)

    def test10(self) -> None:
        """
        Test that a closed PR is refused before anything runs.
        """
        # Prepare inputs.
        pr = _get_pr(7, state="CLOSED")
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            self.helper(7, "", "master", "", pr=pr)
        self.assertIn("must be open", str(cm.exception))

    def test11(self) -> None:
        """
        Test that a dry run on a dirty client reports it and does not abort.
        """
        # Prepare outputs.
        expected = ""
        # Run test and check outputs.
        _, mock_is_clean, _ = self.helper(
            0,
            "",
            "HelpersTask123_Fix_bug",
            expected,
            is_clean=False,
            dry_run=True,
        )
        mock_is_clean.assert_called_once_with(
            dir_name=".", abort_if_not_clean=False
        )


# #############################################################################
# Test__parse
# #############################################################################


class Test__parse(hunitest.TestCase):
    """
    Test the parser built by `dsggiprm._parse()`.
    """

    def helper(self, argv: List[str], expected: str) -> None:
        """
        Parse `argv` and check the values of the flags.

        :param argv: command line arguments
        :param expected: expected values of the flags
        """
        # Prepare inputs.
        parser = dsggiprm._parse()
        # Run test.
        args = parser.parse_args(argv)
        # Check outputs.
        actual = (
            f"pr_number={args.pr_number} branch_name='{args.branch_name}' "
            f"no_admin={args.no_admin} "
            f"no_delete_branch={args.no_delete_branch} "
            f"no_confirm={args.no_confirm} "
            f"no_abort_if_not_clean={args.no_abort_if_not_clean} "
            f"dry_run={args.dry_run}"
        )
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that the defaults merge as admin and delete the branches after a
        confirmation.
        """
        # Prepare outputs.
        expected = (
            "pr_number=0 branch_name='' no_admin=False no_delete_branch=False "
            "no_confirm=False no_abort_if_not_clean=False dry_run=False"
        )
        # Run test and check outputs.
        self.helper([], expected)

    def test2(self) -> None:
        """
        Test that every flag is parsed.
        """
        # Prepare inputs.
        argv = [
            "--pr_number",
            "7",
            "--no_admin",
            "--no_delete_branch",
            "--no_confirm",
            "--no_abort_if_not_clean",
            "--dry_run",
        ]
        # Prepare outputs.
        expected = (
            "pr_number=7 branch_name='' no_admin=True no_delete_branch=True "
            "no_confirm=True no_abort_if_not_clean=True dry_run=True"
        )
        # Run test and check outputs.
        self.helper(argv, expected)

    def test3(self) -> None:
        """
        Test that `--pr_number` and `--branch_name` are exclusive.
        """
        # Prepare inputs.
        parser = dsggiprm._parse()
        argv = ["--pr_number", "7", "--branch_name", "HelpersTask123_Fix_bug"]
        # Run test and check outputs.
        with self.assertRaises(SystemExit):
            parser.parse_args(argv)


# #############################################################################
# Test_git_pr_merge_py
# #############################################################################


class Test_git_pr_merge_py(hunitest.TestCase):
    """
    End-to-end smoke test for the `git_pr_merge.py` executable.
    """

    def test1(self) -> None:
        """
        Test that `--help` runs successfully.
        """
        # Prepare inputs.
        exec_path = hgit.find_file_in_git_tree("git_pr_merge.py")
        cmd = f"{exec_path} --help"
        # Run test.
        rc, _ = hsystem.system_to_string(cmd)
        # Check outputs.
        self.assertEqual(rc, 0)
