import helpers.hgit as hgit
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

# #############################################################################
# Test_tmux_status_py_uv_run
# #############################################################################


class Test_tmux_status_py_uv_run(hunitest.TestCase):
    def test1(self) -> None:
        """
        Run the script through `uv`, which installs its declared dependencies.
        """
        # Prepare inputs.
        exec_path = hgit.find_file_in_git_tree("tmux_status.py")
        cmd = f"uv run {exec_path} --help"
        # Run.
        rc, _ = hsystem.system_to_string(cmd)
        # Check.
        self.assertEqual(rc, 0)
