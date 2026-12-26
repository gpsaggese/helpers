import helpers.hgit as hgit
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

# #############################################################################
# Test_from_gdoc_py
# #############################################################################


class Test_from_gdoc_py(hunitest.TestCase):
    """
    Run `from_gdoc.py` with `uv`, which installs its dependencies.
    """

    def test1(self) -> None:
        """
        Test that the script starts.
        """
        # Prepare inputs.
        exec_path = hgit.find_file_in_git_tree("from_gdoc.py")
        # Run test.
        rc, _ = hsystem.system_to_string(f"uv run {exec_path} --help")
        # Check outputs.
        self.assertEqual(rc, 0)
