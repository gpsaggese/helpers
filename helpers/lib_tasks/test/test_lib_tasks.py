# This should only test helper functions from `lib_tasks.py`.
# `test_tasks.py` associated to `tasks.py` should test specific task targets.

import logging
import os
import re

import invoke
import pytest

import helpers.hgit as hgit
import helpers.hprint as hprint
import helpers.hserver as hserver
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

_LOG = logging.getLogger(__name__)


# #############################################################################


# TODO(gp): Make it public.
def _build_mock_context_returning_ok() -> invoke.MockContext:
    """
    Build a MockContext catching any command and returning rc=0.
    """
    ctx = invoke.MockContext(
        repeat=True, run={re.compile(".*"): invoke.Result(exited=0)}
    )
    return ctx


# #############################################################################
# TestDryRunTasks1
# #############################################################################


class TestDryRunTasks1(hunitest.TestCase):
    """
    - Run invoke in dry-run mode from command line
    - Compare the output to the golden outcomes
    """

    # TODO(gp): -> TestGitCommands1

    def dry_run(
        self, target: str, dry_run: bool = True, check_string: bool = True
    ) -> None:
        """
        Invoke the given target with dry run.

        This is used to test the commands that we can't actually
        execute.
        """
        opts = "--dry" if dry_run else ""
        #
        # TODO(vitalii): While deploying the container versioning
        # we disable the check in the unit tests. Remove `SKIP_VERSION_CHECK=1`
        # after CmampTask570 is fixed.
        cmd = f"SKIP_VERSION_CHECK=1 invoke {opts} {target} | grep -v INFO | grep -v '>>ENV<<:'"
        _, actual = hsystem.system_to_string(cmd)
        actual = hprint.remove_non_printable_chars(actual)
        # docker_ps: sudo=False
        regex = r"# \S+:"
        actual = hprint.filter_text(regex, actual)
        regex = r"(WARN|INFO)\s+hcache_simple.py"
        actual = hprint.filter_text(regex, actual)
        # Filter out `no module` warnings.
        # TODO(Grisha): add the "no module warning" filtering
        # to `purify_text()` in `check_string()`.
        regex = "WARN.*No module"
        actual = hprint.filter_text(regex, actual)
        if check_string:
            self.check_string(actual)

    # #########################################################################

    # TODO(gp): We can't test this since amp and cmamp have now different base image.
    # def test_print_setup(self) -> None:
    #     target = "print_setup"
    #     self.dry_run(target)

    # The problem is that we use system and not ctx to execute the command, so that
    # --dry-run doesn't work.
    @pytest.mark.skip(reason="This is actually run")
    def test_git_pull(self) -> None:
        target = "git_pull"
        self.dry_run(target)

    @pytest.mark.skip(reason="This is actually run")
    def test_git_fetch_master(self) -> None:
        target = "git_fetch_master"
        self.dry_run(target)

    @pytest.mark.skip(reason="This is actually run deleting files")
    def test_git_clean(self) -> None:
        target = "git_clean"
        self.dry_run(target)

    # #########################################################################
    # TODO(gp): -> TestDockerCommands1

    @pytest.mark.slow("~6 sec.")
    @pytest.mark.skipif(
        hserver.is_inside_ci(), reason="In CI the output is different"
    )
    def test_docker_images_ls_repo(self) -> None:
        target = "docker_images_ls_repo"
        # TODO(gp): amp and cmamp have different version of aws cli and so the
        # output is different.
        check_string = False
        self.dry_run(target, check_string=check_string)

    @pytest.mark.slow("~6 sec.")
    @pytest.mark.skipif(
        not hgit.is_in_helpers_as_supermodule(),
        reason="Run only in helpers as super module. Different golden outcomes in helpers and other repos.",
    )
    def test_docker_ps(self) -> None:
        target = "docker_ps"
        self.dry_run(target)

    @pytest.mark.skip(
        reason="AmpTask1347: Add support for mocking `system*()` "
        "functions to unit test"
    )
    def test_docker_stats(self) -> None:
        target = "docker_stats"
        self.dry_run(target)

    @pytest.mark.skip(
        reason="AmpTask1347: Add support for mocking `system*()` "
        "functions to unit test"
    )
    def test_docker_kill_last(self) -> None:
        target = "docker_kill"
        self.dry_run(target)

    @pytest.mark.skip(
        reason="AmpTask1347: Add support for mocking `system*()` "
        "functions to unit test"
    )
    def test_docker_kill_all(self) -> None:
        target = "docker_kill --all"
        self.dry_run(target)


# #############################################################################

# TODO(gp): Run test coverage with
# > i run_fast_slow_tests \
#       --pytest-opts="helpers/test/test_lib_tasks.py test/test_tasks.py" \
#       --coverage

# TODO(gp): Add tests for:
# - print_tasks
# - git_files
# - check_python_files
# - docker_stats
# - traceback (with checked in file)
# - lint


# #############################################################################
# Test_invoke_list1
# #############################################################################


class Test_invoke_list1(hunitest.TestCase):
    """
    Test that `tasks.py` loads with an empty environment.
    """

    def test1(self) -> None:
        """
        Test that `invoke --list` succeeds with no env var set.
        """
        # Prepare inputs.
        cmd = 'env -i PATH="$PATH" HOME="$HOME" invoke --list'
        # Run test.
        rc, actual = hsystem.system_to_string(cmd, abort_on_error=False)
        # Check outputs.
        self.assertEqual(rc, 0, actual)
        self.assertIn("docker_pull", actual)


# #############################################################################
# TestFailing
# #############################################################################


class TestFailing(hunitest.TestCase):
    """
    Run a test that fails based on HELPERS_FORCE_TEST_FAIL environment variable.
    """

    def test_failing(self) -> None:
        if os.environ.get("HELPERS_FORCE_TEST_FAIL", "") == "1":
            self.fail("test failed succesfully")
