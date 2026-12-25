"""
Tests for `git_merge_master.py`.

Import as:

import dev_scripts_helpers.git.test.test_git_merge_master as dsggtgimm
"""

import os
from typing import Tuple

import helpers.hio as hio
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

import dev_scripts_helpers.git.git_merge_master as dsggimema

# pylint: disable=protected-access


def _git(dir_name: str, args: str) -> str:
    """
    Run a `git` command in a directory.

    :param dir_name: dir where to run the command
    :param args: arguments of the `git` command
    :return: output of the command
    """
    _, output = hsystem.system_to_string(f"git -C {dir_name} {args}")
    return output


def _configure_repo(dir_name: str) -> None:
    """
    Set up a repo so that commits don't depend on the global `git` config.

    :param dir_name: dir of the repo
    """
    _git(dir_name, "config user.name test")
    _git(dir_name, "config user.email test@example.com")
    _git(dir_name, "config commit.gpgsign false")
    _git(dir_name, "config core.hooksPath /dev/null")
    _git(dir_name, "config merge.ff true")


def _commit_file(dir_name: str, file_name: str) -> None:
    """
    Create a file and commit it.

    :param dir_name: dir of the repo
    :param file_name: name of the file to create
    """
    hio.to_file(os.path.join(dir_name, file_name), file_name)
    _git(dir_name, f"add {file_name}")
    _git(dir_name, f"commit -m 'Add {file_name}'")


def _create_repos(
    self_: hunitest.TestCase, *, master_in_other_worktree: bool
) -> Tuple[str, str]:
    """
    Create a clone whose remote `master` is one commit ahead.

    :param self_: test case providing the scratch space
    :param master_in_other_worktree:
        - If True, the clone keeps `master` checked out and the branch
          `feature` lives in a separate worktree
        - If False, the clone has `feature` checked out and `master` is not
          checked out anywhere
    :return: dirs of the clone and of the checkout of `feature`
    """
    scratch_dir = os.path.abspath(self_.get_scratch_space())
    author_dir = os.path.join(scratch_dir, "author")
    remote_dir = os.path.join(scratch_dir, "remote.git")
    clone_dir = os.path.join(scratch_dir, "clone")
    # Create the remote repo with one commit on `master`.
    hsystem.system(f"git init {author_dir}")
    _configure_repo(author_dir)
    _git(author_dir, "checkout -b master")
    _commit_file(author_dir, "file1.txt")
    hsystem.system(f"git clone --bare {author_dir} {remote_dir}")
    _git(author_dir, f"remote add origin {remote_dir}")
    # Clone it and create the branch `feature`.
    hsystem.system(f"git clone {remote_dir} {clone_dir}")
    _configure_repo(clone_dir)
    if master_in_other_worktree:
        feature_dir = os.path.join(scratch_dir, "worktree")
        _git(clone_dir, f"worktree add -b feature {feature_dir}")
    else:
        feature_dir = clone_dir
        _git(clone_dir, "checkout -b feature")
    # Move the remote `master` ahead.
    _commit_file(author_dir, "file2.txt")
    _git(author_dir, "push origin master")
    return clone_dir, feature_dir


# #############################################################################
# Test__fetch_master
# #############################################################################


class Test__fetch_master(hunitest.TestCase):
    """
    Test `_fetch_master()`.
    """

    def helper(
        self, master_in_other_worktree: bool, expected: str
    ) -> Tuple[str, str]:
        """
        Run `_fetch_master()` from the checkout of `feature`.

        :param master_in_other_worktree: see `_create_repos()`
        :param expected: expected ref to merge
        :return: hashes of local `master` before and after the fetch
        """
        # Prepare inputs.
        clone_dir, feature_dir = _create_repos(
            self, master_in_other_worktree=master_in_other_worktree
        )
        old_master = _git(clone_dir, "rev-parse master")
        submodules = False
        # Run test.
        with hsystem.cd(feature_dir):
            actual = dsggimema._fetch_master(submodules, dry_run=False)
        # Check outputs.
        self.assert_equal(actual, expected)
        new_master = _git(clone_dir, "rev-parse master")
        return old_master, new_master

    def test1(self) -> None:
        """
        Test that local `master` is updated when it is not checked out.
        """
        # Prepare inputs.
        master_in_other_worktree = False
        # Prepare outputs.
        expected = "master"
        # Run test.
        old_master, new_master = self.helper(master_in_other_worktree, expected)
        # Check outputs.
        self.assertNotEqual(old_master, new_master)

    def test2(self) -> None:
        """
        Test that local `master` is left alone when checked out elsewhere.
        """
        # Prepare inputs.
        master_in_other_worktree = True
        # Prepare outputs.
        expected = "origin/master"
        # Run test.
        old_master, new_master = self.helper(master_in_other_worktree, expected)
        # Check outputs.
        self.assert_equal(new_master, old_master)

    def test3(self) -> None:
        """
        Test that an empty local-only commit on `master` is dropped.
        """
        # Prepare inputs.
        master_in_other_worktree = False
        clone_dir, feature_dir = _create_repos(
            self, master_in_other_worktree=master_in_other_worktree
        )
        _git(clone_dir, "checkout master")
        _git(clone_dir, "commit --allow-empty -m 'Empty'")
        _git(clone_dir, "checkout feature")
        submodules = False
        # Run test.
        with hsystem.cd(feature_dir):
            dsggimema._fetch_master(submodules, dry_run=False)
        # Check outputs.
        actual = _git(clone_dir, "rev-parse master")
        expected = _git(clone_dir, "rev-parse origin/master")
        self.assert_equal(actual, expected)

    def test4(self) -> None:
        """
        Test that a fetch failure other than non-fast-forward is reported.
        """
        # Prepare inputs: the remote can't be reached.
        master_in_other_worktree = False
        clone_dir, feature_dir = _create_repos(
            self, master_in_other_worktree=master_in_other_worktree
        )
        _git(clone_dir, "remote set-url origin /does/not/exist")
        submodules = False
        # Run test.
        with hsystem.cd(feature_dir), self.assertRaises(AssertionError) as cm:
            dsggimema._fetch_master(submodules, dry_run=False)
        # Check outputs.
        self.assertIn(
            "does not appear to be a git repository", str(cm.exception)
        )

    def test5(self) -> None:
        """
        Test that `origin/master` is merged when `master` is checked out here.
        """
        # Prepare inputs: in this setup the clone has `master` checked out.
        master_in_other_worktree = True
        clone_dir, _ = _create_repos(
            self, master_in_other_worktree=master_in_other_worktree
        )
        submodules = False
        # Run test.
        with hsystem.cd(clone_dir):
            actual = dsggimema._fetch_master(submodules, dry_run=False)
        # Check outputs.
        expected = "origin/master"
        self.assert_equal(actual, expected)

    def test6(self) -> None:
        """
        Test that an empty commit on a checked out `master` is dropped.
        """
        # Prepare inputs.
        master_in_other_worktree = True
        clone_dir, _ = _create_repos(
            self, master_in_other_worktree=master_in_other_worktree
        )
        _git(clone_dir, "commit --allow-empty -m 'Empty'")
        submodules = False
        # Run test.
        with hsystem.cd(clone_dir):
            dsggimema._fetch_master(submodules, dry_run=False)
        # Check outputs.
        actual = _git(clone_dir, "rev-parse master")
        expected = _git(clone_dir, "rev-parse origin/master")
        self.assert_equal(actual, expected)


# #############################################################################
# Test__git_merge_master
# #############################################################################


class Test__git_merge_master(hunitest.TestCase):
    """
    Test `_git_merge_master()` with `master` checked out.
    """

    def helper(self, dry_run: bool, expected_ref: str) -> None:
        """
        Run `_git_merge_master()` and check where `feature` ends up.

        :param dry_run: passed to `_git_merge_master()`
        :param expected_ref: ref that `feature` must point to afterwards
        """
        # Prepare inputs.
        master_in_other_worktree = True
        clone_dir, feature_dir = _create_repos(
            self, master_in_other_worktree=master_in_other_worktree
        )
        old_feature = _git(feature_dir, "rev-parse HEAD")
        auto_merge = False
        # Run test.
        with hsystem.cd(feature_dir):
            dsggimema._git_merge_master(auto_merge=auto_merge, dry_run=dry_run)
        # Check outputs.
        actual = _git(feature_dir, "rev-parse HEAD")
        if expected_ref == "old_feature":
            expected = old_feature
        else:
            expected = _git(clone_dir, f"rev-parse {expected_ref}")
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that the new commits of the remote `master` are merged.
        """
        # Prepare inputs.
        dry_run = False
        # Prepare outputs.
        expected_ref = "origin/master"
        # Run test.
        self.helper(dry_run, expected_ref)

    def test2(self) -> None:
        """
        Test that a dry run does not move the branch.
        """
        # Prepare inputs.
        dry_run = True
        # Prepare outputs.
        expected_ref = "old_feature"
        # Run test.
        self.helper(dry_run, expected_ref)

    def test3(self) -> None:
        """
        Test that nothing is committed or pushed when on `master`.
        """
        # Prepare inputs: the untracked file must not be committed.
        master_in_other_worktree = True
        clone_dir, _ = _create_repos(
            self, master_in_other_worktree=master_in_other_worktree
        )
        hio.to_file(os.path.join(clone_dir, "untracked.txt"), "untracked")
        auto_merge = True
        # Run test.
        with hsystem.cd(clone_dir):
            dsggimema._git_merge_master(auto_merge=auto_merge)
        # Check outputs.
        actual = _git(clone_dir, "rev-parse HEAD")
        expected = _git(clone_dir, "rev-parse origin/master")
        self.assert_equal(actual, expected)
