import logging
import os

import pytest

import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

import dev_scripts_helpers.git.fix_lfs_pointers as dsggfilp

_LOG = logging.getLogger(__name__)


# #############################################################################
# Test_parse_fsck_output
# #############################################################################


class Test_parse_fsck_output(hunitest.TestCase):
    def test1(self) -> None:
        """
        Test that only the unexpected objects are extracted, sorted and unique.
        """
        # Prepare inputs.
        output = hprint.dedent(
            """
            pointer: unexpectedGitObject: "b/img 2.png" (treeish 63ae76) should have been a pointer but was not
            pointer: unexpectedGitObject: "a.png" (treeish 63ae76) should have been a pointer but was not
            pointer: unexpectedGitObject: "a.png" (treeish c07a58) should have been a pointer but was not
            pointer: nonCanonicalPointer: "c.png" (treeish 63ae76) is not canonical
            Git LFS fsck OK
            """
        )
        # Prepare outputs.
        expected = ["a.png", "b/img 2.png"]
        # Run test.
        actual = dsggfilp._parse_fsck_output(output)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))

    def test2(self) -> None:
        """
        Test that a clean output has no problematic files.
        """
        # Prepare inputs.
        output = "Git LFS fsck OK"
        # Prepare outputs.
        expected = []
        # Run test.
        actual = dsggfilp._parse_fsck_output(output)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))


# #############################################################################
# Test_fix_lfs_pointers
# #############################################################################


class Test_fix_lfs_pointers(hunitest.TestCase):
    def create_repo(self) -> str:
        """
        Create a git repo with two PNG files committed as raw blobs.

        :return: root of the repo
        """
        rc, _ = hsystem.system_to_string("git lfs version", abort_on_error=False)
        if rc != 0:
            pytest.skip("git-lfs is not installed")
        git_root = os.path.join(self.get_scratch_space(), "repo")
        hio.create_dir(git_root, incremental=False)
        hio.to_file(
            os.path.join(git_root, ".gitattributes"),
            "*.png filter=lfs diff=lfs merge=lfs -text\n",
        )
        hio.to_file(os.path.join(git_root, "a.png"), "raw1")
        hio.to_file(os.path.join(git_root, "dir with space", "b.png"), "raw2")
        hio.to_file(os.path.join(git_root, "c.txt"), "not tracked by LFS")
        cmds = [
            "init -q",
            "config user.email test@example.com",
            "config user.name test",
            "lfs install --local",
            # Bypass the LFS filter to store the PNG files as raw blobs.
            (
                "-c filter.lfs.clean=cat -c filter.lfs.process= "
                "-c filter.lfs.required=false add ."
            ),
            "commit -q -m raw",
        ]
        for cmd in cmds:
            hsystem.system(f"git -C {git_root} {cmd}", suppress_output=True)
        return git_root

    def test1(self) -> None:
        """
        Test that a dry run finds the files and stages nothing.
        """
        # Prepare inputs.
        git_root = self.create_repo()
        # Prepare outputs.
        expected = ["a.png", "dir with space/b.png"]
        # Run test.
        actual = dsggfilp._fix_lfs_pointers(git_root, dry_run=True)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))
        _, staged = hsystem.system_to_string(
            f"git -C {git_root} diff --cached --name-only"
        )
        self.assert_equal(staged, "")

    def test2(self) -> None:
        """
        Test that the files are pointers once the fix is committed.
        """
        # Prepare inputs.
        git_root = self.create_repo()
        # Prepare outputs.
        expected = ["a.png", "dir with space/b.png"]
        # Run test.
        actual = dsggfilp._fix_lfs_pointers(git_root, dry_run=False)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))
        # The tip has the raw blobs until the fix is committed.
        problematic = dsggfilp._find_problematic_files(git_root, "HEAD")
        self.assert_equal(str(problematic), str(expected))
        hsystem.system(
            f"git -C {git_root} commit -q -m fix", suppress_output=True
        )
        problematic = dsggfilp._find_problematic_files(git_root, "HEAD")
        self.assert_equal(str(problematic), str([]))
        # The working tree is not changed by the fix.
        content = hio.from_file(os.path.join(git_root, "a.png"))
        self.assert_equal(content, "raw1")

    def test3(self) -> None:
        """
        Test that a repo without problematic files is left unchanged.
        """
        # Prepare inputs.
        git_root = self.create_repo()
        dsggfilp._fix_lfs_pointers(git_root, dry_run=False)
        hsystem.system(
            f"git -C {git_root} commit -q -m fix", suppress_output=True
        )
        # Prepare outputs.
        expected = []
        # Run test.
        actual = dsggfilp._fix_lfs_pointers(git_root, dry_run=False)
        # Check outputs.
        self.assert_equal(str(actual), str(expected))
