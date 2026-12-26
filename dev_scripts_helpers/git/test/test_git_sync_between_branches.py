"""
Tests for `git_sync_between_branches.sh`.

Import as:

import dev_scripts_helpers.git.test.test_git_sync_between_branches as dsggtgsbb
"""

import os
import shlex

import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest


def _git(dir_name: str, args: str) -> str:
    """
    Run a `git` command in a directory.

    :param dir_name: dir where to run the command
    :param args: arguments of the `git` command
    :return: output of the command
    """
    _, output = hsystem.system_to_string(f"git -C {dir_name} {args}")
    return output


def _create_repo(self_: hunitest.TestCase) -> str:
    """
    Create a repo with two files on `master` and check out `src`.

    :param self_: test case providing the scratch space
    :return: dir of the repo
    """
    repo_dir = os.path.abspath(os.path.join(self_.get_scratch_space(), "repo"))
    hsystem.system(f"git init {repo_dir}")
    # Make the commits independent of the global `git` config.
    _git(repo_dir, "config user.name test")
    _git(repo_dir, "config user.email test@example.com")
    _git(repo_dir, "config commit.gpgsign false")
    _git(repo_dir, "config core.hooksPath /dev/null")
    # Create the base commit.
    _git(repo_dir, "checkout -b master")
    hio.to_file(os.path.join(repo_dir, "file1.txt"), "file1\n")
    hio.to_file(os.path.join(repo_dir, "file2.txt"), "file2\n")
    _git(repo_dir, "add -A")
    _git(repo_dir, "commit -m 'Base'")
    _git(repo_dir, "checkout -b src")
    return repo_dir


# #############################################################################
# Test_git_sync_between_branches_sh
# #############################################################################


class Test_git_sync_between_branches_sh(hunitest.TestCase):
    """
    End-to-end tests for `git_sync_between_branches.sh`.
    """

    def helper(self, repo_dir: str, files: str, expected: str) -> None:
        """
        Sync the changes of `src` into a new branch `dst` and check them.

        :param repo_dir: dir of the repo, with uncommitted changes on `src`
        :param files: space-separated files to sync
        :param expected: expected staged changes on `dst`
        """
        # Commit the changes on `src` and create `dst` from `master`.
        _git(repo_dir, "add -A")
        _git(repo_dir, "commit -m 'Change'")
        _git(repo_dir, "checkout -b dst master")
        # Run the script from inside the repo.
        script_path = hgit.find_file_in_git_tree("git_sync_between_branches.sh")
        cmd = [
            f"cd {repo_dir} &&",
            script_path,
            "--src_branch src",
            "--dst_branch dst",
            f"--files {shlex.quote(files)}",
        ]
        cmd = " ".join(cmd)
        hsystem.system(cmd)
        # Check the staged changes.
        actual = _git(repo_dir, "diff --cached --no-renames --name-status")
        self.assert_equal(actual, expected, dedent=True, fuzzy_match=True)
        # Check that `dst` has the same content as `src`.
        actual_diff = _git(repo_dir, "diff --no-renames --name-status src")
        self.assert_equal(actual_diff, "")

    def test1(self) -> None:
        """
        Test that a modified file is updated.
        """
        # Prepare inputs.
        repo_dir = _create_repo(self)
        hio.to_file(os.path.join(repo_dir, "file1.txt"), "new content\n")
        files = "file1.txt"
        # Prepare outputs.
        expected = """
        M file1.txt
        """
        # Run test and check outputs.
        self.helper(repo_dir, files, expected)

    def test2(self) -> None:
        """
        Test that an added file is created.
        """
        # Prepare inputs.
        repo_dir = _create_repo(self)
        hio.to_file(os.path.join(repo_dir, "file3.txt"), "file3\n")
        files = "file3.txt"
        # Prepare outputs.
        expected = """
        A file3.txt
        """
        # Run test and check outputs.
        self.helper(repo_dir, files, expected)

    def test3(self) -> None:
        """
        Test that a deleted file is removed.
        """
        # Prepare inputs.
        repo_dir = _create_repo(self)
        _git(repo_dir, "rm file1.txt")
        files = "file1.txt"
        # Prepare outputs.
        expected = """
        D file1.txt
        """
        # Run test and check outputs.
        self.helper(repo_dir, files, expected)

    def test4(self) -> None:
        """
        Test that a renamed file is moved when both paths are passed.
        """
        # Prepare inputs.
        repo_dir = _create_repo(self)
        _git(repo_dir, "mv file1.txt file3.txt")
        files = "file1.txt file3.txt"
        # Prepare outputs.
        expected = """
        D file1.txt
        A file3.txt
        """
        # Run test and check outputs.
        self.helper(repo_dir, files, expected)

    def test5(self) -> None:
        """
        Test that a file that becomes a symlink is updated.
        """
        # Prepare inputs.
        repo_dir = _create_repo(self)
        file_path = os.path.join(repo_dir, "file1.txt")
        os.remove(file_path)
        os.symlink("file2.txt", file_path)
        files = "file1.txt"
        # Prepare outputs.
        expected = """
        T file1.txt
        """
        # Run test and check outputs.
        self.helper(repo_dir, files, expected)
