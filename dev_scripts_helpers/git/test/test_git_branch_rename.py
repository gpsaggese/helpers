"""
Tests for `git_branch_rename.py`.

The tests use a real Git repo with a local `origin`, and fake only GitHub.

Import as:

import dev_scripts_helpers.git.test.test_git_branch_rename as dsggttgigrr
"""

import contextlib
import json
import os
import unittest.mock as umock
from typing import Any, Dict, List

import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest
import helpers.lib_tasks.lib_tasks_gh as hltltagh

import dev_scripts_helpers.git.git_branch_rename as dsggigrr

# pylint: disable=protected-access

_NEW_NAME = "HelpersTask12_Fix_bug"
_OTHER_NAME = "UmdTask244_gp_scratch"


def _git(dir_name: str, cmd: str) -> str:
    """
    Run a Git command in a repo.

    :param dir_name: directory of the repo
    :param cmd: command without `git`
    :return: output without the surrounding spaces
    """
    _, txt = hsystem.system_to_string(f"cd {dir_name} && git {cmd}")
    return txt.strip()


def _create_repo(scratch_dir: str) -> str:
    """
    Create a repo on the pushed branch `gp_20`, with a local `origin`.

    :param scratch_dir: directory where to create the repos
    :return: directory of the repo
    """
    origin_dir = os.path.join(scratch_dir, "origin.git")
    repo_dir = os.path.join(scratch_dir, "repo")
    hsystem.system(f"git init --bare -b master {origin_dir}")
    # A global `receive.denyDeletes` would reject deleting a branch.
    _git(origin_dir, "config receive.denyDeletes false")
    hsystem.system(f"git init -b master {repo_dir}")
    for cmd in (
        "config user.name test",
        "config user.email test@example.com",
        "config core.hooksPath /dev/null",
        "config commit.gpgsign false",
        f"remote add origin {origin_dir}",
        "commit --allow-empty -m init",
        "push -u origin master",
        "checkout -b gp_20",
        "commit --allow-empty -m work",
        "push -u origin gp_20",
    ):
        _git(repo_dir, cmd)
    return repo_dir


def _get_old_pr(*, title: str = "gp_20") -> Dict[str, Any]:
    """
    Build the open PR of the branch to rename.

    :param title: PR title, by default not customized
    :return: PR info as returned by `_get_open_pr()`
    """
    pr = {
        "number": 7,
        "url": "https://github.com/org/repo/pull/7",
        "title": title,
        "body": "Old description",
        "isDraft": True,
        "isCrossRepository": False,
        "baseRefName": "master",
        "labels": [{"name": "bug"}],
        "reviewRequests": [{"login": "reviewer1"}, {"slug": "org/team"}],
        "assignees": [{"login": "me"}],
    }
    return pr


@contextlib.contextmanager
def _fake_github(old_branch: str, gh_cmds: List[str], *, title: str = "gp_20"):
    """
    Run Git commands for real and record the `gh` commands without running them.

    :param old_branch: branch with an open PR
    :param gh_cmds: list that each `gh` command is appended to
    :param title: title of the open PR
    """
    run = dsggigrr._run

    def _run(dir_name: str, cmd: str, *, dry_run: bool = False) -> str:
        if cmd.startswith("gh "):
            gh_cmds.append(cmd)
            return "https://github.com/org/repo/pull/8"
        return run(dir_name, cmd, dry_run=dry_run)

    def _get_open_pr(dir_name: str, branch_name: str) -> Dict[str, Any]:
        _ = dir_name
        return _get_old_pr(title=title) if branch_name == old_branch else {}

    with (
        umock.patch.object(dsggigrr, "_run", side_effect=_run),
        umock.patch.object(dsggigrr, "_get_open_pr", side_effect=_get_open_pr),
    ):
        yield


# #############################################################################
# Test__get_remote_branch
# #############################################################################


class Test__get_remote_branch(hunitest.TestCase):
    """
    Test `_get_remote_branch()`.
    """

    def test1(self) -> None:
        """
        Test a pushed branch.
        """
        repo_dir = _create_repo(self.get_scratch_space())
        # Run test.
        actual = dsggigrr._get_remote_branch(repo_dir, "gp_20")
        # Check outputs.
        self.assertEqual(actual, "gp_20")

    def test2(self) -> None:
        """
        Test that an upstream `master` is not the remote branch.
        """
        repo_dir = _create_repo(self.get_scratch_space())
        _git(repo_dir, "branch --track local_only origin/master")
        # Run test.
        actual = dsggigrr._get_remote_branch(repo_dir, "local_only")
        # Check outputs.
        self.assertEqual(actual, "")


# #############################################################################
# Test__dassert_safe_to_rename
# #############################################################################


class Test__dassert_safe_to_rename(hunitest.TestCase):
    """
    Test `_dassert_safe_to_rename()`.
    """

    def test1(self) -> None:
        """
        Test that commits only on the remote branch stop the rename.
        """
        repo_dir = _create_repo(self.get_scratch_space())
        _git(repo_dir, "reset --hard HEAD~1")
        # Run test.
        with self.assertRaises(AssertionError):
            dsggigrr._dassert_safe_to_rename(
                repo_dir, "gp_20", "gp_20", _NEW_NAME
            )

    def test2(self) -> None:
        """
        Test that an existing local branch is not overwritten.
        """
        repo_dir = _create_repo(self.get_scratch_space())
        _git(repo_dir, f"branch {_NEW_NAME}")
        # Run test.
        with self.assertRaises(AssertionError):
            dsggigrr._dassert_safe_to_rename(
                repo_dir, "gp_20", "gp_20", _NEW_NAME
            )


# #############################################################################
# Test__get_open_pr
# #############################################################################


class Test__get_open_pr(hunitest.TestCase):
    """
    Test `_get_open_pr()`.
    """

    def test1(self) -> None:
        """
        Test that hints of `gh` and PRs of forks are ignored.
        """
        fork_pr = dict(_get_old_pr(), number=9, isCrossRepository=True)
        output = "hint: {x}\n" + json.dumps([fork_pr, _get_old_pr()]) + "\nhint"
        # Run test.
        with umock.patch.object(
            hsystem, "system_to_string", return_value=(0, output)
        ):
            actual = dsggigrr._get_open_pr(".", "gp_20")
        # Check outputs.
        self.assertEqual(actual["number"], 7)


# #############################################################################
# Test__add_issue_ref
# #############################################################################


class Test__add_issue_ref(hunitest.TestCase):
    """
    Test `_add_issue_ref()`.
    """

    def test1(self) -> None:
        """
        Test that a similar number is not taken as the reference.
        """
        actual = dsggigrr._add_issue_ref("See #123", "#12")
        self.assertEqual(actual, "Related to #12\n\nSee #123")

    def test2(self) -> None:
        """
        Test that an existing reference is not added again.
        """
        actual = dsggigrr._add_issue_ref("Closes #12", "#12")
        self.assertEqual(actual, "Closes #12")


# #############################################################################
# Test__get_pr_title
# #############################################################################


class Test__get_pr_title(hunitest.TestCase):
    """
    Test `_get_pr_title()`.
    """

    def helper(self, pr: Dict[str, Any], expected: str) -> None:
        """
        Check the title of the PR after renaming `gp_20`.

        :param pr: PR of the branch
        :param expected: expected title
        """
        # Run test.
        actual = dsggigrr._get_pr_title([pr], ["gp_20"], _NEW_NAME)
        # Check outputs.
        self.assertEqual(actual, expected)

    def test1(self) -> None:
        """
        Test that a title equal to the old branch name is replaced.
        """
        self.helper(_get_old_pr(), _NEW_NAME)

    def test2(self) -> None:
        """
        Test that a custom title is kept.
        """
        self.helper(_get_old_pr(title="Custom title"), "Custom title")

    def test3(self) -> None:
        """
        Test a branch without a PR.
        """
        self.helper({}, _NEW_NAME)


# #############################################################################
# Test__rename_in_repo
# #############################################################################


class Test__rename_in_repo(hunitest.TestCase):
    """
    Test `_rename_in_repo()`.
    """

    def test1(self) -> None:
        """
        Test renaming a branch with an open PR.
        """
        repo_dir = _create_repo(self.get_scratch_space())
        gh_cmds: List[str] = []
        # Run test.
        with _fake_github("gp_20", gh_cmds):
            dsggigrr._rename_in_repo(
                repo_dir, "gp_20", _NEW_NAME, issue_ref="#12"
            )
        # Check outputs.
        self.assertEqual(_git(repo_dir, "branch --show-current"), _NEW_NAME)
        self.assertEqual(
            _git(repo_dir, "rev-parse --abbrev-ref @{upstream}"),
            f"origin/{_NEW_NAME}",
        )
        remote_branches = _git(repo_dir, "ls-remote --heads origin")
        self.assertIn(_NEW_NAME, remote_branches)
        self.assertNotIn("gp_20", remote_branches)
        self.assertEqual(
            _git(repo_dir, f"config branch.{_NEW_NAME}.description"),
            "Related to #12\n\nOld description",
        )
        # The new PR is created before the old one is closed.
        self.assertEqual(len(gh_cmds), 2)
        self.assertTrue(gh_cmds[0].startswith("gh pr create"))
        self.assertIn(f"--title {_NEW_NAME}", gh_cmds[0])
        self.assertIn(
            "--draft --label bug --assignee me --reviewer reviewer1 "
            "--reviewer org/team",
            gh_cmds[0],
        )
        self.assertTrue(gh_cmds[1].startswith("gh pr close 7"))

    def test2(self) -> None:
        """
        Test that a dry run changes nothing.
        """
        repo_dir = _create_repo(self.get_scratch_space())
        expected = _git(repo_dir, "for-each-ref")
        # Run test.
        with umock.patch.object(
            dsggigrr, "_get_open_pr", return_value=_get_old_pr()
        ):
            dsggigrr._rename_in_repo(
                repo_dir, "gp_20", _NEW_NAME, issue_ref="#12", dry_run=True
            )
        # Check outputs.
        self.assertEqual(_git(repo_dir, "for-each-ref"), expected)

    def test3(self) -> None:
        """
        Test that a custom title is carried over to the new PR.
        """
        repo_dir = _create_repo(self.get_scratch_space())
        gh_cmds: List[str] = []
        # Run test.
        with _fake_github("gp_20", gh_cmds, title="Custom title"):
            dsggigrr._rename_in_repo(repo_dir, "gp_20", _NEW_NAME)
        # Check outputs.
        self.assertIn("--title 'Custom title'", gh_cmds[0])


# #############################################################################
# Test__rename_branch
# #############################################################################


class Test__rename_branch(hunitest.TestCase):
    """
    Test `_rename_branch()`.
    """

    def _helper(
        self, argv: List[str], expected_name: str, expected_description: str
    ) -> None:
        """
        Run the script on a new repo and check the branch and the PR.

        :param argv: command line arguments
        :param expected_name: expected name of the renamed branch
        :param expected_description: expected description of the branch
        """
        repo_dir = _create_repo(self.get_scratch_space())
        args = dsggigrr._parse().parse_args(argv + ["--no_confirm"])
        gh_cmds: List[str] = []
        # Run test.
        with (
            contextlib.chdir(repo_dir),
            _fake_github("gp_20", gh_cmds),
            umock.patch.object(
                hltltagh,
                "_get_repo_full_name_from_cmd",
                return_value=("github.com/org/repo", "repo"),
            ),
            umock.patch.object(
                hltltagh,
                "_get_gh_issue_title",
                return_value=(_NEW_NAME, ""),
            ),
        ):
            dsggigrr._rename_branch(args)
        # Check outputs.
        self.assertEqual(_git(repo_dir, "branch --show-current"), expected_name)
        actual = _git(repo_dir, f"config branch.{expected_name}.description")
        self.assertEqual(actual, expected_description)
        # Only the PR is changed on GitHub.
        self.assertTrue(all(cmd.startswith("gh pr ") for cmd in gh_cmds))

    def test1(self) -> None:
        """
        Test that the description of the PR is kept, with a reference to the issue.
        """
        argv = ["--gh_issue_id", "12"]
        expected_description = "Related to #12\n\nOld description"
        self._helper(argv, _NEW_NAME, expected_description)

    def test2(self) -> None:
        """
        Test setting a new description.
        """
        argv = ["--gh_issue_id", "12", "--gh_pr_body", "Closes #12"]
        expected_description = "Closes #12"
        self._helper(argv, _NEW_NAME, expected_description)

    def test3(self) -> None:
        """
        Test naming the branch after an issue of another repo, without a reference.
        """
        argv = ["--new_name", _OTHER_NAME]
        expected_description = "Old description"
        self._helper(argv, _OTHER_NAME, expected_description)
