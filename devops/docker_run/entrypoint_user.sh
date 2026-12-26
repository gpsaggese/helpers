#!/usr/bin/env bash
# """
# User phase of the entrypoint of the container: `entrypoint.sh` runs this
# script as the host user (or as root, with no host user) after the setup that
# needs root, to configure the environment and run the command.
# """

set -e

FILE_NAME="devops/docker_run/entrypoint_user.sh"
echo "##> $FILE_NAME"

echo "UID="$(id -u)
echo "GID="$(id -g)

# Configure the environment: venv, `PATH`, `PYTHONPATH`, and Git in `$HOME`.
source devops/docker_run/docker_setenv.sh

# Print the environment and run the command.
echo "# invoke print_env"
invoke print_env

echo "PATH=$PATH"
echo "PYTHONPATH=$PYTHONPATH"

echo "# entrypoint_user.sh: '$@'"
eval "$@"
