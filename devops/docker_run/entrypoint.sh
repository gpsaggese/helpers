#!/usr/bin/env bash
# """
# Root phase of the entrypoint of the container: the container starts as root,
# this script creates the host user `HELPERS_HOST_UID`:`HELPERS_HOST_GID` if
# missing, does the setup that needs root (e.g., Docker), and switches to the
# host user with `setpriv` to run `entrypoint_user.sh`. With no
# `HELPERS_HOST_UID` (e.g., in CI) or with `0`, the container stays root.
# """

set -e

FILE_NAME="devops/docker_run/entrypoint.sh"
echo "##> $FILE_NAME"

echo "UID="$(id -u)
echo "GID="$(id -g)
echo "HELPERS_HOST_UID=$HELPERS_HOST_UID"
echo "HELPERS_HOST_GID=$HELPERS_HOST_GID"

echo "HELPERS_USE_HELPERS_AS_NESTED_MODULE=$HELPERS_USE_HELPERS_AS_NESTED_MODULE"
echo "HELPERS_HOST_GIT_ROOT_PATH=$HELPERS_HOST_GIT_ROOT_PATH"
echo "HELPERS_GIT_ROOT_PATH=$HELPERS_GIT_ROOT_PATH"

echo "HELPERS_ROOT_PATH=$HELPERS_ROOT_PATH"

# Container info.
echo "HELPERS_CONTAINER_VERSION='$HELPERS_CONTAINER_VERSION'"

# - Check that the container started as root.
USER_PHASE="devops/docker_run/entrypoint_user.sh"

if [[ $(id -u) != 0 ]]; then
    # E.g., an older task passed `--user`: nothing here can run as root.
    echo "WARNING: the container did not start as root: skipping the root phase"
    exec $USER_PHASE "$@"
fi;

_create_host_user() {
    # """
    # Create the user and the group of the host, reusing an existing account.
    #
    # E.g., UID 1000 is `ubuntu` and GID 20 (the group of a Mac user) is
    # `dialout` in `ubuntu:24.04`, so they are reused.
    #
    # The name of the user is stored in `HOST_USER_NAME`.
    #
    # :param uid: user ID of the host user
    # :param gid: group ID of the host user
    # """
    local uid=$1
    local gid=$2
    local group_name
    group_name=$(getent group "$gid" | cut -d: -f1)
    if [[ -z $group_name ]]; then
        group_name="user_$gid"
        groupadd -g "$gid" "$group_name"
    fi;
    HOST_USER_NAME=$(getent passwd "$uid" | cut -d: -f1)
    if [[ -z $HOST_USER_NAME ]]; then
        HOST_USER_NAME="user_$uid"
        useradd -u "$uid" -g "$gid" -M -d /home -s /bin/bash "$HOST_USER_NAME"
    fi;
    # `etc_sudoers` gives the group `sudo` passwordless `sudo`.
    usermod -aG sudo "$HOST_USER_NAME"
    if getent group docker > /dev/null; then
        usermod -aG docker "$HOST_USER_NAME"
    fi;
    echo "Host user: $HOST_USER_NAME ($uid), group: $group_name ($gid)"
}

# - Decide whether to switch to the host user.
SWITCH_USER=0
if [[ -n $HELPERS_HOST_UID && $HELPERS_HOST_UID != 0 ]]; then
    SWITCH_USER=1
    if [[ -z $HELPERS_HOST_GID ]]; then
        echo "ERROR: HELPERS_HOST_UID is set but HELPERS_HOST_GID is not"
        exit 1
    fi;
fi;

# Configure the environment of the root phase.
# `docker_setenv.sh` sources `thin_client_utils.sh` (e.g.,
# `set_up_docker_in_docker()`) and configures Git in `$HOME`, so run it with
# the home of root: the user phase configures Git in its own `$HOME`.
# Save the environment that the user phase starts from.
USER_HOME=$HOME
USER_PATH=$PATH
USER_PYTHONPATH=$PYTHONPATH
export HOME=/root
source devops/docker_run/docker_setenv.sh

# - Create the host user.
if [[ $SWITCH_USER == 1 ]]; then
    _create_host_user "$HELPERS_HOST_UID" "$HELPERS_HOST_GID"
fi;

# - Configure Docker.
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
    echo "Setting docker permissions"
    ls -l $DOCKER_DIR
    chmod a+rw $DOCKER_DIR
    ls -l $DOCKER_DIR
else
    echo "WARNING: $DOCKER_DIR doesn't exist"
fi;

# - Run the user phase.
export HOME=$USER_HOME
export PATH=$USER_PATH
export PYTHONPATH=$USER_PYTHONPATH
export HELPERS_ENABLE_DIND
if [[ $SWITCH_USER == 1 ]]; then
    echo "# Switching to the host user $HOST_USER_NAME"
    exec setpriv --reuid="$HELPERS_HOST_UID" --regid="$HELPERS_HOST_GID" \
        --init-groups $USER_PHASE "$@"
else
    echo "# Running as root"
    exec $USER_PHASE "$@"
fi;
