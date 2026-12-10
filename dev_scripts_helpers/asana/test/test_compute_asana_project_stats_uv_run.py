import pytest

import helpers.hgit as hgit
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

# #############################################################################
# Test_compute_asana_project_stats_py
# #############################################################################


class Test_compute_asana_project_stats_py(hunitest.TestCase):
    """
    Run `compute_asana_project_stats.py` with `uv`, which installs its
    dependencies.
    """

    # `uv` installs the dependencies on the first run, which is slow.
    @pytest.mark.slow
    def test1(self) -> None:
        """
        Test that the script starts.
        """
        # Prepare inputs.
        exec_path = hgit.find_file_in_git_tree("compute_asana_project_stats.py")
        # Run test.
        rc, _ = hsystem.system_to_string(f"uv run {exec_path} --help")
        # Check outputs.
        self.assertEqual(rc, 0)
