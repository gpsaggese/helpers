import logging
import os
import sys
import unittest.mock as umock
from typing import Any, Dict, List, Optional, Tuple

import invoke
import pytest

import helpers.hgit as hgit
import helpers.hprint as hprint
import helpers.hserver as hserver
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest
import helpers.lib_tasks.lib_tasks_docker as hlitadoc
import helpers.repo_config_utils as hrecouti

_LOG = logging.getLogger(__name__)


# pylint: disable=protected-access


# #############################################################################
# Test_generate_compose_file1
# #############################################################################


class Test_generate_compose_file1(hunitest.TestCase):
    def helper(
        self,
        stage: str,
        *,
        use_privileged_mode: bool = False,
        use_sibling_container: bool = False,
        shared_data_dirs: Optional[Dict[str, str]] = None,
        use_network_mode_host: bool = True,
        use_main_network: bool = False,
    ) -> None:
        txt = []
        params = [
            "stage",
            "use_privileged_mode",
            "use_sibling_container",
            "shared_data_dirs",
            "use_network_mode_host",
        ]
        txt_tmp = hprint.to_str(" ".join(params))
        txt.append(txt_tmp)
        file_name = None
        txt_tmp = hlitadoc._generate_docker_compose_file(
            stage,
            use_privileged_mode,
            use_sibling_container,
            shared_data_dirs,
            use_network_mode_host,
            use_main_network,
            file_name,
        )
        # Remove all the env variables that are function of the host.
        txt_tmp = hprint.filter_text("HELPERS_HOST_", txt_tmp)
        txt_tmp = hprint.filter_text("HELPERS_GIT_ROOT_PATH", txt_tmp)
        txt_tmp = hprint.filter_text("HELPERS_ROOT_PATH", txt_tmp)
        txt_tmp = hprint.filter_text(
            "HELPERS_USE_HELPERS_AS_NESTED_MODULE", txt_tmp
        )
        txt_tmp = hprint.filter_text("_API_KEY", txt_tmp)
        txt.append(txt_tmp)
        txt = "\n".join(txt)
        txt = hprint.filter_text(r"working_dir", txt)
        self.check_string(txt)

    @pytest.mark.skipif(sys.platform == "darwin", reason="")
    def test1(self) -> None:
        self.helper(stage="prod", use_privileged_mode=True)

    @pytest.mark.skipif(sys.platform == "darwin", reason="")
    def test2(self) -> None:
        self.helper(
            stage="prod", shared_data_dirs={"/data/shared": "/shared_data"}
        )

    @pytest.mark.skipif(sys.platform == "darwin", reason="")
    def test3(self) -> None:
        self.helper(stage="prod", use_main_network=True)

    @pytest.mark.skipif(hserver.is_host_mac(), reason="Docker compose mismatch")
    def test4(self) -> None:
        self.helper(stage="dev")


# #############################################################################
# Test_generate_compose_file2
# #############################################################################


class Test_generate_compose_file2(hunitest.TestCase):
    def helper(
        self,
        mock_getcwd: str,
        mock_find_git_root: str,
        mock_find_helpers_root: str,
        mock_is_in_helpers_as_supermodule: bool,
        *,
        stage: str = "prod",
        use_privileged_mode: bool = True,
        use_sibling_container: bool = False,
        shared_data_dirs: Optional[Dict[str, str]] = None,
        use_network_mode_host: bool = True,
        use_main_network: bool = False,
    ) -> None:
        txt = []
        params = [
            "stage",
            "use_privileged_mode",
            "use_sibling_container",
            "shared_data_dirs",
            "use_network_mode_host",
        ]
        txt_tmp = hprint.to_str(" ".join(params))
        txt.append(txt_tmp)
        file_name = None
        with (
            umock.patch.object(os, "getcwd", return_value=mock_getcwd),
            umock.patch.object(
                hgit, "find_git_root", return_value=mock_find_git_root
            ),
            umock.patch.object(
                hgit, "find_helpers_root", return_value=mock_find_helpers_root
            ),
            umock.patch.object(
                hgit,
                "is_in_helpers_as_supermodule",
                return_value=mock_is_in_helpers_as_supermodule,
            ),
        ):
            txt_tmp = hlitadoc._generate_docker_compose_file(
                stage,
                use_privileged_mode,
                use_sibling_container,
                shared_data_dirs,
                use_network_mode_host,
                use_main_network,
                file_name,
            )
        # Remove all the env variables that are function of the host.
        txt_tmp = hprint.filter_text("HELPERS_HOST_", txt_tmp)
        txt_tmp = hprint.filter_text("_API_KEY", txt_tmp)
        txt.append(txt_tmp)
        txt = "\n".join(txt)
        self.check_string(txt)

    @pytest.mark.skipif(hserver.is_host_mac(), reason="Docker compose mismatch")
    def test1(self) -> None:
        """
        Check that file is generated correctly when the repo is `//cmamp`.
        """
        self.helper(
            mock_getcwd="/data/dummy/src/cmamp1",
            mock_find_git_root="/data/dummy/src/cmamp1",
            mock_find_helpers_root="/data/dummy/src/cmamp1/helpers_root",
            mock_is_in_helpers_as_supermodule=False,
        )

    @pytest.mark.skipif(hserver.is_host_mac(), reason="Docker compose mismatch")
    def test2(self) -> None:
        """
        Check that file is generated correctly when the repo is `//helpers`.
        """
        self.helper(
            mock_getcwd="/data/dummy/src/helpers1",
            mock_find_git_root="/data/dummy/src/helpers1",
            mock_find_helpers_root="/data/dummy/src/helpers1",
            mock_is_in_helpers_as_supermodule=True,
        )

    @pytest.mark.skipif(hserver.is_host_mac(), reason="Docker compose mismatch")
    def test3(self) -> None:
        """
        Check that file is generated correctly when the repo is `//cmamp` and
        `//cmamp/ck.infra` is a runnable dir.
        """
        self.helper(
            mock_getcwd="/data/dummy/src/cmamp1/ck.infra",
            mock_find_git_root="/data/dummy/src/cmamp1",
            mock_find_helpers_root="/data/dummy/src/cmamp1/helpers_root",
            mock_is_in_helpers_as_supermodule=False,
        )

    @pytest.mark.skipif(hserver.is_host_mac(), reason="Docker compose mismatch")
    def test4(self) -> None:
        """
        Check that file is generated correctly when the repo is `//orange`.
        """
        self.helper(
            mock_getcwd="/data/dummy/src/orange1",
            mock_find_git_root="/data/dummy/src/orange1",
            mock_find_helpers_root="/data/dummy/src/orange1/amp/helpers_root",
            mock_is_in_helpers_as_supermodule=False,
        )


# #############################################################################
# Test_get_registry_base_path
# #############################################################################


class Test_get_registry_base_path(hunitest.TestCase):
    """
    Test `get_registry_base_path()`.
    """

    def helper(self, registry: str, expected: str) -> None:
        """
        Check the base path of `registry` with a test `repo_config.yaml`.
        """
        # Prepare inputs.
        data = {
            "container_registry_info": {
                "ghcr": "ghcr.io/test_owner",
                "ecr": "123.dkr.ecr.eu-north-1.amazonaws.com",
            }
        }
        repo_config = hrecouti.RepoConfig(data)
        # Run test.
        with umock.patch(
            "helpers.repo_config_utils.get_repo_config", return_value=repo_config
        ):
            actual = hlitadoc.get_registry_base_path(registry=registry)
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that no registry name returns the first registry.
        """
        self.helper("", "ghcr.io/test_owner")

    def test2(self) -> None:
        """
        Test that a registry name returns that registry.
        """
        self.helper("ecr", "123.dkr.ecr.eu-north-1.amazonaws.com")


# #############################################################################
# Test_docker_login
# #############################################################################


class Test_docker_login(hunitest.TestCase):
    """
    Test `docker_login()`.
    """

    def test1(self) -> None:
        """
        Test that an unknown registry fails with the known registries.
        """
        # Prepare inputs.
        data = {
            "repo_info": {"repo_name": "test_repo"},
            "container_registry_info": {"ghcr": "ghcr.io/test_owner"},
        }
        repo_config = hrecouti.RepoConfig(data)
        ctx = invoke.MockContext()
        # Prepare outputs.
        expected = "['ecr', 'ghcr', 'dockerhub']"
        # Run test.
        with (
            umock.patch(
                "helpers.repo_config_utils.get_repo_config",
                return_value=repo_config,
            ),
            self.assertRaises(AssertionError) as cm,
        ):
            hlitadoc.docker_login(ctx, target_registry="quay")
        # Check outputs.
        self.assertIn(expected, str(cm.exception))

    def test2(self) -> None:
        """
        Test that the repo `helpers` logs in its registry, with no skip.
        """
        # Prepare inputs.
        data = {
            "repo_info": {"repo_name": "helpers"},
            "container_registry_info": {"ghcr": "ghcr.io/test_owner"},
        }
        repo_config = hrecouti.RepoConfig(data)
        ctx = invoke.MockContext()
        env_vars = {"GITHUB_TOKEN": "test_token", "GITHUB_ACTOR": "test_user"}
        # Prepare outputs.
        expected = [
            umock.call(
                'echo "$GITHUB_TOKEN" | docker login ghcr.io -u test_user '
                "--password-stdin",
                suppress_output=False,
            )
        ]
        # Run test.
        with (
            umock.patch(
                "helpers.repo_config_utils.get_repo_config",
                return_value=repo_config,
            ),
            umock.patch.dict(os.environ, env_vars),
            umock.patch.object(hsystem, "system", return_value=0) as mock_system,
        ):
            hlitadoc.docker_login(ctx)
        # Check outputs.
        self.assertEqual(mock_system.call_args_list, expected)


# #############################################################################
# Test__docker_pull
# #############################################################################


class Test__docker_pull(hunitest.TestCase):
    """
    Test `_docker_pull()`.
    """

    def helper(
        self, pull_rcs: List[int]
    ) -> Tuple[invoke.MockContext, Any, Optional[AssertionError]]:
        """
        Run `_docker_pull()` with pulls returning `pull_rcs`.

        The registry login runs through `hsystem.system()`, which is patched.

        :param pull_rcs: return code of each `docker pull`
        :return: the context, the mock of `hsystem.system()`, and the error
            raised by `_docker_pull()`, if any
        """
        data = {
            "repo_info": {"repo_name": "myrepo"},
            "container_registry_info": {"ghcr": "ghcr.io/myorg"},
        }
        repo_config = hrecouti.RepoConfig(data)
        ctx = invoke.MockContext(
            run=[invoke.Result(exited=rc) for rc in pull_rcs]
        )
        env_vars = {"GITHUB_TOKEN": "test_token", "GITHUB_ACTOR": "test_user"}
        with (
            umock.patch(
                "helpers.repo_config_utils.get_repo_config",
                return_value=repo_config,
            ),
            umock.patch.dict(os.environ, env_vars),
            umock.patch.object(hsystem, "system", return_value=0) as mock_system,
        ):
            error = None
            try:
                hlitadoc._docker_pull(
                    ctx,
                    base_image="ghcr.io/myorg/myrepo",
                    stage="dev",
                    version=None,
                )
            except AssertionError as e:
                error = e
        return ctx, mock_system, error

    def test1(self) -> None:
        """
        Test that a successful pull does not log in.
        """
        # Run test.
        ctx, mock_system, error = self.helper([0])
        # Check outputs.
        self.assertIsNone(error)
        self.assertEqual(ctx.run.call_count, 1)
        self.assertEqual(mock_system.call_count, 0)

    def test2(self) -> None:
        """
        Test that a failed pull logs in once and pulls again.
        """
        # Prepare outputs.
        expected = [
            umock.call(
                "docker pull ghcr.io/myorg/myrepo:dev",
                echo=False,
                pty=True,
                warn=True,
            )
        ] * 2
        # Run test.
        ctx, mock_system, error = self.helper([1, 0])
        # Check outputs.
        self.assertIsNone(error)
        self.assertEqual(ctx.run.call_args_list, expected)
        self.assertEqual(mock_system.call_count, 1)
        self.assertIn("docker login ghcr.io", mock_system.call_args[0][0])

    def test3(self) -> None:
        """
        Test that a pull failing twice logs in once and raises.
        """
        # Run test.
        ctx, mock_system, error = self.helper([1, 1])
        # Check outputs.
        self.assertEqual(ctx.run.call_count, 2)
        self.assertEqual(mock_system.call_count, 1)
        self.assertIn("failed after logging in", str(error))


# #############################################################################
# Test_dassert_is_image_name_valid1
# #############################################################################


class Test_dassert_is_image_name_valid1(hunitest.TestCase):
    def test1(self) -> None:
        """
        Check that valid images pass the assertion.
        """
        valid_images = [
            "12345.dkr.ecr.us-east-1.amazonaws.com/amp:dev",
            "abcde.dkr.ecr.us-east-1.amazonaws.com/amp:local-saggese-1.0.0",
            "12345.dkr.ecr.us-east-1.amazonaws.com/amp:dev-1.0.0",
            "sorrentum/cmamp",
        ]
        for image in valid_images:
            hlitadoc.dassert_is_image_name_valid(image)

    def test2(self) -> None:
        """
        Check that invalid images do not pass the assertion.
        """
        invalid_images = [
            # Missing required parts.
            "invalid-image-name",
            # Missing stage/version.
            "12345.dkr.ecr.us-east-1.amazonaws.com/amp:",
            # Invalid version.
            "12345.dkr.ecr.us-east-1.amazonaws.com/amp:prod-1.0.0-invalid",
        ]
        # TODO(gp): Add a check for the output.
        for image in invalid_images:
            with self.assertRaises(AssertionError):
                hlitadoc.dassert_is_image_name_valid(image)


# #############################################################################
# Test_dassert_is_base_image_name_valid1
# #############################################################################


class Test_dassert_is_base_image_name_valid1(hunitest.TestCase):
    def test1(self) -> None:
        """
        Check that valid base images pass the assertion.
        """
        valid_base_images = [
            "12345.dkr.ecr.us-east-1.amazonaws.com/amp",
            "sorrentum/cmamp",
            "ghcr.io/cryptokaizen/cmamp",
        ]
        for base_image in valid_base_images:
            hlitadoc._dassert_is_base_image_name_valid(base_image)

    def test2(self) -> None:
        """
        Check that invalid base images do not pass the assertion.
        """
        invalid_base_images = [
            # Missing required parts.
            "invalid-base-image",
            # Extra character at the end.
            "abcde.dkr.ecr.us-east-1.amazonaws.com/amp:",
            # Extra part in the name.
            "ghcr.io/cryptokaizen/cmamp/invalid",
        ]
        for base_image in invalid_base_images:
            with self.assertRaises(AssertionError):
                hlitadoc._dassert_is_base_image_name_valid(base_image)
