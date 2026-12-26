#!/usr/bin/env bash
#
# Install Python packages.
#

echo "#############################################################################"
echo "##> $0"
echo "#############################################################################"

set -ex

source utils.sh

echo "# Disk space before $0"
report_disk_usage

echo "PYTHON VERSION="$(python3 --version)
echo "PIP VERSION="$(pip3 --version)

# Install the `uv` of `[tool.uv] required-version` in `pyproject.toml`, so the
# version is written only there.
UV_VERSION=$(python3 -c "import tomllib; print(tomllib.load(open('pyproject.toml', 'rb'))['tool']['uv']['required-version'].removeprefix('=='))")
echo "UV_VERSION=$UV_VERSION"
pip3 install uv==${UV_VERSION} --break-system-packages
echo "UV VERSION="$(uv --version)

echo "# Installing ${ENV_NAME}"

# Install the packages of `uv.lock` in a venv with the Python of the OS.
# `--frozen` fails if `uv.lock` does not match `pyproject.toml`, instead of
# resolving the versions again: run `uv lock` on the host and commit `uv.lock`.
python3 -m venv /${ENV_NAME}
# Activate the venv, so that `install_custom_packages.sh` installs in it.
source /${ENV_NAME}/bin/activate
export UV_PROJECT_ENVIRONMENT=/${ENV_NAME}
export UV_PYTHON_DOWNLOADS=never
# `--inexact` keeps the `pip` that `venv` installs.
uv sync --frozen --no-install-project --inexact
uv pip list --python /${ENV_NAME}/bin/python
# Clean up.
# The build arg is the string "True" or "False", see `dev.Dockerfile`.
if [[ $CLEAN_UP_INSTALLATION == "True" ]]; then
  uv cache clean
else
  echo "WARNING: Skipping clean up installation"
fi;

# Custom package installation.
echo "# Checking for custom package installation..."
if [[ -f "./install_custom_packages.sh" ]]; then
    echo "# Found custom installation script, executing..."
    chmod +x "./install_custom_packages.sh"
    source "./install_custom_packages.sh"
else
    echo "# No custom installation script found, skipping"
fi

# Clean up.
if [[ $CLEAN_UP_INSTALLATION == "True" ]]; then
  echo "Cleaning up installation..."
  DIRS="/usr/lib/gcc /tmp/*"
  echo "Cleaning up installation... done"
  du -hs $DIRS | sort -h
  rm -rf $DIRS
else
  echo "WARNING: Skipping clean up installation"
fi;

echo "# Disk space before $0"
report_disk_usage
