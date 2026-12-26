"""
Unit tests for pytest_multi_build.py module.

Tests orchestration of pytest across multiple build configurations.
"""

import os
import unittest.mock as umock
from typing import List

import helpers.hdbg as hdbg
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest
import helpers.hunit_test_utils as hunteuti

import dev_scripts_helpers.testing.pytest_multi_build as dshtpmubu

# #############################################################################
# Test_build_pytest_cmd
# #############################################################################


# TODO(ai_gp): Factor out common code.
class Test_build_pytest_cmd(hunitest.TestCase):
    """
    Test _build_pytest_cmd function for building pytest commands.
    """

    def test1(self) -> None:
        """
        Test building command with single target.
        """
        # Prepare inputs.
        targets = ["helpers/test/test_module.py"]
        # Run test.
        actual = dshtpmubu._build_pytest_cmd(targets)
        # Check outputs.
        self.assert_equal(
            actual, "pytest_log --no_clear_screen helpers/test/test_module.py"
        )

    def test2(self) -> None:
        """
        Test building command with multiple targets.
        """
        # Prepare inputs.
        targets = [
            "helpers/test/test_module1.py",
            "helpers/test/test_module2.py",
        ]
        # Run test.
        actual = dshtpmubu._build_pytest_cmd(targets)
        # Check outputs.
        self.assert_equal(
            actual,
            "pytest_log --no_clear_screen helpers/test/test_module1.py helpers/test/test_module2.py",
        )

    def test3(self) -> None:
        """
        Test building command with dots (run all tests in directory).
        """
        # Prepare inputs.
        targets = ["."]
        # Run test.
        actual = dshtpmubu._build_pytest_cmd(targets)
        # Check outputs.
        self.assert_equal(actual, "pytest_log --no_clear_screen .")


# #############################################################################
# Test_run_build
# #############################################################################


# TODO(ai_gp): Try to factor out some common part of these tests.
class Test_run_build(hunitest.TestCase):
    """
    Test _run_build function for running builds with different configurations.

    The tests mock `hsystem.system` and check the command, since running it
    would run pytest or pull and run the dev image.
    """

    def helper(self, build_names: List[str], expected: str) -> None:
        """
        Check the commands that `_run_build()` runs for `build_names`.
        """
        # Prepare inputs.
        cmd = "pytest_log helpers/test/"
        total_builds = len(build_names)
        scratch_dir = self.get_scratch_space()
        original_dir = os.getcwd()
        # Run test.
        try:
            os.chdir(scratch_dir)
            with umock.patch.object(
                hsystem, "system", return_value=0
            ) as mock_system:
                for build_num, build_name in enumerate(build_names, start=1):
                    dshtpmubu._run_build(
                        build_name, cmd, build_num, total_builds
                    )
        finally:
            os.chdir(original_dir)
        # Check outputs.
        actual = "\n".join(
            f"{call.args[0]} -> {call.kwargs['output_file']}"
            for call in mock_system.call_args_list
        )
        self.assert_equal(actual, expected, fuzzy_match=True)

    def test1(self) -> None:
        """
        Test the command of a build that runs outside the container.
        """
        expected = """
        export HELPERS_DOCKER_ENGINE='docker'; pytest_log helpers/test/ -> tmp.pytest_multi_build/docker.txt
        """
        self.helper(["docker"], expected)

    def test2(self) -> None:
        """
        Test the command of a build that runs with the `docker_cmd` wrapper.
        """
        expected = """
        export HELPERS_DOCKER_ENGINE="docker"; invoke docker_cmd --stage=local -v 1.6.0 --cmd "pytest_log helpers/test/" -> tmp.pytest_multi_build/dev_container.txt
        """
        self.helper(["dev_container"], expected)

    def test3(self) -> None:
        """
        Test the commands of all the build configurations.
        """
        expected = """
        export HELPERS_DOCKER_ENGINE='docker'; pytest_log helpers/test/ -> tmp.pytest_multi_build/docker.txt
        export HELPERS_DOCKER_ENGINE='apple'; pytest_log helpers/test/ -> tmp.pytest_multi_build/apple.txt
        export HELPERS_DOCKER_ENGINE="docker"; invoke docker_cmd --stage=local -v 1.6.0 --cmd "pytest_log helpers/test/" -> tmp.pytest_multi_build/dev_container.txt
        """
        self.helper(["docker", "apple", "dev_container"], expected)

    def test4(self) -> None:
        """
        Test that the log file is written under a custom `output_dir`.
        """
        # Prepare inputs.
        build_name = "docker"
        cmd = "pytest_log helpers/test/"
        build_num = 1
        total_builds = 1
        output_dir = "custom_output_dir"
        # Prepare outputs.
        scratch_dir = self.get_scratch_space()
        original_dir = os.getcwd()
        try:
            os.chdir(scratch_dir)
            # Run test.
            dshtpmubu._run_build(
                build_name,
                cmd,
                build_num,
                total_builds,
                output_dir=output_dir,
            )
            # Check outputs.
            expected_log_file = os.path.join(output_dir, f"{build_name}.txt")
            hdbg.dassert_file_exists(expected_log_file)
        finally:
            os.chdir(original_dir)


# #############################################################################
# Test_clear_cache
# #############################################################################


class Test_clear_cache(hunitest.TestCase):
    """
    Test _clear_cache function for cache clearing.
    """

    def test1(self) -> None:
        """
        Test that _clear_cache calls manage_cache.py.
        """
        # Run test and capture system calls.
        with hunteuti.capture_sys_calls() as sys_calls:
            dshtpmubu._clear_cache()
        # Check outputs.
        self.assertEqual(len(sys_calls), 1)
        call_dict = sys_calls[0]
        cmd = call_dict["args"][0]
        expected_cmd = "manage_cache.py --action clear_all"
        self.assert_equal(cmd, expected_cmd)
