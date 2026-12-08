#!/usr/bin/env python3
"""
Build a thin virtual environment to run workflows on the dev container.

The environment is created with `python3 -m venv`, gets the `uv` version pinned
in `pyproject.toml` with its own `pip`, and installs the group `thin` of
`pyproject.toml` from `uv.lock` with `uv sync --frozen`.

# Usage Example

- Build the thin environment:
> build.py
"""

import argparse
import logging
import os
import shutil
import tomllib

import thin_client_utils as tcu

import helpers.hdbg as hdbg
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hserver as hserver
import helpers.hsystem as hsystem
import helpers.repo_config_utils as hrecouti

_LOG = logging.getLogger(__name__)

SCRIPT_PATH = os.path.abspath(__file__)


def _system(cmd: str) -> None:
    print(hprint.frame(cmd))
    hsystem.system(cmd, suppress_output=False)


def _get_uv_version(pyproject_path: str) -> str:
    """
    Get the `uv` version pinned in `[tool.uv] required-version`.

    :param pyproject_path: path to the `pyproject.toml` of the thin env
    :return: version of `uv` (e.g., `0.11.24`)
    """
    with open(pyproject_path, "rb") as f:
        pyproject = tomllib.load(f)
    required_version = pyproject["tool"]["uv"]["required-version"]
    hdbg.dassert(
        required_version.startswith("=="),
        "Invalid required-version='%s' in '%s': it must pin one version",
        required_version,
        pyproject_path,
    )
    uv_version = required_version[2:]
    return uv_version


def _install_packages(venv_dir: str, thin_environ_dir: str) -> None:
    """
    Create the virtual environment and install the group `thin` from the lock.

    :param venv_dir: dir of the virtual environment
    :param thin_environ_dir: dir with `pyproject.toml` and `uv.lock`
    """
    pyproject_path = os.path.join(thin_environ_dir, "pyproject.toml")
    uv_version = _get_uv_version(pyproject_path)
    _system(f"python3 -m venv {venv_dir}")
    # Install the pinned `uv` with the `pip` of the venv, so that the host needs
    # no global `uv`.
    _system(f"{venv_dir}/bin/python3 -m pip install --upgrade pip")
    _system(f"{venv_dir}/bin/python3 -m pip install uv=={uv_version}")
    # Install the group `thin` from the lock. The group lists `uv`, so `uv sync`
    # keeps it in the venv.
    _system(
        f"UV_PROJECT_ENVIRONMENT={venv_dir} {venv_dir}/bin/uv sync --frozen"
        f" --only-group thin --project {thin_environ_dir}"
    )
    # Show the package list.
    _system(f"{venv_dir}/bin/uv pip list --python {venv_dir}/bin/python3")


def _main(parser: argparse.ArgumentParser) -> None:
    print(f"##> {SCRIPT_PATH}")
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    _, python_version = hsystem.system_to_string("python3 --version")
    _LOG.info("# python=%s", python_version)
    # The AWS CLI is optional: only the steps that copy to or from S3 need it.
    if hsystem.check_exec("aws"):
        _, aws_version = hsystem.system_to_string("aws --version")
        _LOG.info("# aws=%s", aws_version)
    else:
        _LOG.warning("# aws is not installed: the S3 steps will fail")
    dir_suffix = hrecouti.get_repo_config().get_dir_suffix()
    # Create the virtual environment.
    venv_dir = tcu.get_venv_dir(dir_suffix)
    # Double check that the dir is in home.
    hdbg.dassert(
        venv_dir.startswith(os.environ["HOME"] + "/src/venv"),
        "Invalid venv_dir='%s'",
        venv_dir,
    )
    if os.path.isdir(venv_dir):
        if not args.do_not_confirm:
            # Confirm.
            msg = f"Delete old virtual environment in '{venv_dir}'?"
            hsystem.query_yes_no(msg)
        msg = f"Deleting dir '{venv_dir}' ..."
        _LOG.warning(msg)
        shutil.rmtree(venv_dir)
        msg = f"Deleting dir '{venv_dir}' ... done"
    _LOG.info("Creating virtual environment in %s", venv_dir)
    thin_environ_dir = tcu.get_thin_environment_dir(dir_suffix)
    _install_packages(venv_dir, thin_environ_dir)
    if hserver.is_host_mac():
        # Darwin specific updates.
        _system("brew update")
        _, brew_ver = hsystem.system_to_string("brew --version")
        _LOG.info("# brew version=%s", brew_ver)
        _system("brew install gh")
        _, gh_ver = hsystem.system_to_string("gh --version")
        _LOG.info("# gh version=%s", gh_ver)
        # Uncomment if you want to install dive
        # run_command("brew install dive")
        # dive_ver = run_command("dive --version")
        # _LOG.info("dive version=%s", dive_ver)
    elif hserver.is_external_linux():
        # Linux specific updates.
        # Install GitHub CLI on linux ubuntu system using apt.
        # Installation instructions based on the official GitHub CLI documentation:
        # https://github.com/cli/cli/blob/trunk/docs/install_linux.md
        commands = [
            "type -p wget >/dev/null || (sudo apt update && sudo apt-get install wget -y)",
            "sudo mkdir -p -m 755 /etc/apt/keyrings",
            (
                "out=$(mktemp) && wget -nv -O$out https://cli.github.com/packages/githubcli-archive-keyring.gpg "
                "&& cat $out | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null"
            ),
            "sudo chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg",
            (
                'echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] '
                'https://cli.github.com/packages stable main" | '
                "sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null"
            ),
            "sudo apt update",
            "sudo apt install gh -y",
        ]
        for command in commands:
            _system(command)
        _, gh_ver = hsystem.system_to_string("gh --version")
        _LOG.info("# gh version=%s", gh_ver)
    _LOG.info("%s successful", SCRIPT_PATH)


def _parse() -> argparse.ArgumentParser:
    # Create the parser.
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    hparser.add_verbosity_arg(parser)
    parser.add_argument(
        "--do_not_confirm",
        action="store_true",
        help="Do not ask for user confirmation",
        required=False,
    )
    return parser


if __name__ == "__main__":
    # Parse the arguments.
    _main(_parse())
