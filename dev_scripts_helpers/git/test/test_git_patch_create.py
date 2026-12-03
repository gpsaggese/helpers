"""
End-to-end tests for `git_patch_create.py`.

Import as:

import dev_scripts_helpers.git.test.test_git_patch_create as dsggtgipac
"""

import helpers.hgit as hgit
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest


# #############################################################################
# Test_git_patch_create_py
# #############################################################################


class Test_git_patch_create_py(hunitest.TestCase):
    """
    End-to-end smoke test for the `git_patch_create.py` executable.
    """

    def test1(self) -> None:
        """
        Test that `--help` runs successfully.
        """
        # Prepare inputs.
        exec_path = hgit.find_file_in_git_tree("git_patch_create.py")
        cmd = f"{exec_path} --help"
        # Run test.
        rc, _ = hsystem.system_to_string(cmd)
        # Check outputs.
        self.assertEqual(rc, 0)
