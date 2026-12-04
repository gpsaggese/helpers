#!/usr/bin/env bash

set -e

FILE_NAME="devops/docker_run/entrypoint.sh"
echo "##> $FILE_NAME"

echo "UID="$(id -u)
echo "GID="$(id -g)

echo "HELPERS_USE_HELPERS_AS_NESTED_MODULE=$HELPERS_USE_HELPERS_AS_NESTED_MODULE"
echo "HELPERS_HOST_GIT_ROOT_PATH=$HELPERS_HOST_GIT_ROOT_PATH"
echo "HELPERS_GIT_ROOT_PATH=$HELPERS_GIT_ROOT_PATH"

echo "HELPERS_ROOT_PATH=$HELPERS_ROOT_PATH"

# Container info.
echo "HELPERS_CONTAINER_VERSION='$HELPERS_CONTAINER_VERSION'"

# Configure the environment.
# `docker_setenv.sh` sources `thin_client_utils.sh` (e.g.,
# `set_up_docker_in_docker()`) and calls `set_up_docker_git`, so this script
# does neither.
source devops/docker_run/docker_setenv.sh

# Allow working with files outside a container.
#umask 000

# Configure Docker.
# Enable dind unless the user specifies otherwise (needed for prod image).
if [[ -z "$HELPERS_ENABLE_DIND" ]]; then
    HELPERS_ENABLE_DIND=1
    echo "HELPERS_ENABLE_DIND=$HELPERS_ENABLE_DIND"
fi;

if [[ $HELPERS_ENABLE_DIND == 1 ]]; then
    set_up_docker_in_docker
fi;

DOCKER_DIR="/var/run/docker.sock"
if [[ -e $DOCKER_DIR  ]]; then
    # Give permissions to run docker without sudo.
    echo "Setting sudo docker permissions"
    ls -l $DOCKER_DIR
    sudo chmod a+rw /var/run/docker.sock
    ls -l $DOCKER_DIR
else
    echo "WARNING: $DOCKER_DIR doesn't exist"
fi;

# Mount other file systems.
# mount -a || true
# sudo change perms to /mnt/tmpfs

echo "# invoke print_env"
invoke print_env

echo "PATH=$PATH"
echo "PYTHONPATH=$PYTHONPATH"

echo "# entrypoint.sh: '$@'"
eval "$@"