"""
Test that `helpers` works from a repo including it, with no branch on its name.

Import as:

import helpers.test.test_including_repo as htteinre
"""

import ast
import logging
import os
import unittest.mock as umock
from typing import List

import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest
import helpers.lib_tasks.lib_tasks_docker as hlitadoc
import helpers.lib_tasks.lib_tasks_utils as hlitauti
import helpers.repo_config_utils as hrecouti

_LOG = logging.getLogger(__name__)

# Top-level packages of the repos that include `helpers`: `helpers` must not
# import them.
_INCLUDING_REPO_PACKAGES = [
    "amp",
    "core",
    "dataflow",
    "im",
    "im_v2",
    "market_data",
    "oms",
    "optimizer",
    "reconciliation",
    "research_amp",
]


# #############################################################################
# Test_including_repo1
# #############################################################################


class Test_including_repo1(hunitest.TestCase):
    """
    Test the image and the code root of a repo including `helpers`.
    """

    @staticmethod
    def _clear_git_caches() -> None:
        """
        Clear the cache of the Git functions used by `get_code_root_abs_path()`.
        """
        hgit.get_code_root_abs_path.cache_clear()
        hgit.get_client_root.cache_clear()
        hgit.is_inside_submodule.cache_clear()
        hgit.find_file_in_git_tree.cache_clear()

    def helper(self) -> str:
        """
        Create a Git repo including `helpers` as `helpers_root`.

        :return: the path of the repo
        """
        scratch_dir = self.get_scratch_space()
        repo_dir = os.path.join(scratch_dir, "myrepo")
        repo_config_txt = """
        repo_info:
          repo_name: myrepo
          github_repo_account: myorg
          github_host_name: github.com
          invalid_words:
          issue_prefix: MyrepoTask
          enable_git_commit_hook: False
        docker_info:
          docker_image_name: myrepo
        container_registry_info:
          ghcr: ghcr.io/myorg
        """
        repo_config_txt = hprint.dedent(repo_config_txt)
        hio.to_file(os.path.join(repo_dir, "repo_config.yaml"), repo_config_txt)
        # Add a placeholder of the `helpers` code in the submodule dir.
        hio.to_file(
            os.path.join(repo_dir, "helpers_root", "helpers", "__init__.py"), ""
        )
        hio.create_dir(os.path.join(repo_dir, "subdir"), incremental=True)
        hsystem.system(f"cd {repo_dir} && git init --quiet")
        return repo_dir

    def test1(self) -> None:
        """
        Test that the image comes from the `repo_config.yaml` of the repo.
        """
        # Prepare inputs.
        repo_dir = self.helper()
        env_vars = {"HELPERS_REPO_CONFIG_PATH": ""}
        # Prepare outputs.
        expected = "ghcr.io/myorg/myrepo:dev"
        # Run test: read the config from a subdir, as the tasks do.
        with (
            hsystem.cd(os.path.join(repo_dir, "subdir")),
            umock.patch.dict(os.environ, env_vars),
        ):
            repo_config = hrecouti.RepoConfig.from_file()
        default_params = {"BASE_IMAGE": repo_config.get_docker_base_image_name()}
        with (
            umock.patch(
                "helpers.repo_config_utils.get_repo_config",
                return_value=repo_config,
            ),
            umock.patch.object(hlitauti, "_DEFAULT_PARAMS", default_params),
        ):
            registry_base_path = hlitadoc.get_registry_base_path()
            actual = hlitadoc.get_image("", "dev", None)
        # Check outputs.
        self.assert_equal(registry_base_path, "ghcr.io/myorg")
        self.assert_equal(actual, expected)

    def test2(self) -> None:
        """
        Test that the code root is the `helpers_root` dir of the repo.
        """
        # Prepare inputs.
        repo_dir = self.helper()
        # Prepare outputs.
        expected = os.path.realpath(os.path.join(repo_dir, "helpers_root"))
        # Run test: the Git functions cache their result, which depends on the
        # current dir.
        self._clear_git_caches()
        try:
            with hsystem.cd(repo_dir):
                actual = hgit.get_code_root_abs_path()
        finally:
            self._clear_git_caches()
        # Check outputs.
        self.assert_equal(os.path.realpath(actual), expected)


# #############################################################################
# Test_helpers_imports1
# #############################################################################


class Test_helpers_imports1(hunitest.TestCase):
    """
    Check that the `helpers` package imports no package of an including repo.
    """

    @staticmethod
    def _get_imported_packages(file_name: str) -> List[str]:
        """
        Return the top-level packages imported by a Python file.

        :param file_name: path of the Python file
        :return: names of the imported top-level packages
        """
        txt = hio.from_file(file_name)
        tree = ast.parse(txt, filename=file_name)
        packages = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                packages.extend(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level == 0 and node.module:
                    packages.append(node.module.split(".")[0])
        return packages

    def test1(self) -> None:
        """
        Check every Python file of `helpers`, except the test outcomes.
        """
        # Prepare inputs.
        helpers_dir = os.path.dirname(hgit.__file__)
        # Run test.
        violations = []
        for dir_name, sub_dirs, file_names in os.walk(helpers_dir):
            # Skip the test outcomes, which hold sample code.
            sub_dirs[:] = [d for d in sub_dirs if d != "outcomes"]
            for file_name in file_names:
                if not file_name.endswith(".py"):
                    continue
                path = os.path.join(dir_name, file_name)
                packages = self._get_imported_packages(path)
                for package in packages:
                    if package in _INCLUDING_REPO_PACKAGES:
                        violations.append(f"{path}: {package}")
        # Check outputs.
        self.assertEqual(violations, [])
