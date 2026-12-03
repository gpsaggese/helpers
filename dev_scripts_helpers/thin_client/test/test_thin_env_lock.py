import logging
import os
import shutil
import tomllib
from typing import Any, Dict

import pytest

import helpers.hgit as hgit
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

_LOG = logging.getLogger(__name__)


def _get_thin_environ_dir() -> str:
    """
    Get the dir with `pyproject.toml` and `uv.lock` of the thin env.
    """
    helpers_root = hgit.find_helpers_root()
    thin_environ_dir = os.path.join(
        helpers_root, "dev_scripts_helpers", "thin_client"
    )
    return thin_environ_dir


def _load_toml(file_path: str) -> Dict[str, Any]:
    with open(file_path, "rb") as f:
        data = tomllib.load(f)
    return data


def _get_pinned_uv_version() -> str:
    """
    Get the `uv` version of `required-version` in the thin env `pyproject.toml`.
    """
    pyproject_path = os.path.join(_get_thin_environ_dir(), "pyproject.toml")
    pyproject = _load_toml(pyproject_path)
    required_version = pyproject["tool"]["uv"]["required-version"]
    version = required_version.removeprefix("==")
    return version


# #############################################################################
# Test_thin_env_lock
# #############################################################################


class Test_thin_env_lock(hunitest.TestCase):
    """
    Test `dev_scripts_helpers/thin_client/pyproject.toml` and its `uv.lock`.
    """

    def test1(self) -> None:
        """
        Check that `required-version`, the group `thin`, and the lock pin the
        same `uv`.
        """
        # Prepare inputs.
        thin_environ_dir = _get_thin_environ_dir()
        pyproject = _load_toml(os.path.join(thin_environ_dir, "pyproject.toml"))
        lock = _load_toml(os.path.join(thin_environ_dir, "uv.lock"))
        # Run test.
        version = _get_pinned_uv_version()
        thin_group = pyproject["dependency-groups"]["thin"]
        locked_versions = [
            package["version"]
            for package in lock["package"]
            if package["name"] == "uv"
        ]
        # Check outputs.
        self.assertIn(f"uv=={version}", thin_group)
        self.assert_equal(str(locked_versions), str([version]))

    def test2(self) -> None:
        """
        Check that `uv.lock` matches `pyproject.toml`.
        """
        # Prepare inputs.
        if shutil.which("uv") is None:
            pytest.skip("uv is not installed")
        _, uv_version = hsystem.system_to_string("uv --version")
        version = _get_pinned_uv_version()
        if uv_version.split()[1] != version:
            pytest.skip(
                f"uv='{uv_version}' is not the pinned version '{version}'"
            )
        thin_environ_dir = _get_thin_environ_dir()
        # Run test.
        cmd = f"uv lock --check --project {thin_environ_dir}"
        rc = hsystem.system(cmd, abort_on_error=False, suppress_output=False)
        # Check outputs.
        self.assertEqual(rc, 0)
