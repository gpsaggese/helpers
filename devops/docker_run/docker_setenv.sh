#
# Configure the Docker container environment for development.
# It corresponds to the script `dev_scripts/setXYZ.sh` outside of the
# container.
#

set -e

echo "HELPERS_USE_HELPERS_AS_NESTED_MODULE=$HELPERS_USE_HELPERS_AS_NESTED_MODULE"

SCRIPT_PATH="devops/docker_run/docker_setenv.sh"
echo "##> $SCRIPT_PATH"

# - Source `utils.sh`.
# NOTE: we can't use $0 to find the path since we are sourcing this file.

SOURCE_PATH="${HELPERS_ROOT_PATH}/dev_scripts_helpers/thin_client/thin_client_utils.sh"
echo "> source $SOURCE_PATH ..."
if [[ ! -f $SOURCE_PATH ]]; then
    echo -e "ERROR: Can't find $SOURCE_PATH"
    # `abort` is defined in `thin_client_utils.sh`, and this file is sourced.
    return 1
fi
source $SOURCE_PATH

# - Activate venv.
activate_docker_venv

# - Configure environment variables.

# Check that the required environment vars are defined and non-empty.
dassert_var_defined "HELPERS_USE_HELPERS_AS_NESTED_MODULE"
dassert_var_defined "HELPERS_HOST_GIT_ROOT_PATH"
dassert_var_defined "HELPERS_GIT_ROOT_PATH"
dassert_var_defined "HELPERS_ROOT_PATH"

# TODO(gp): The variable `GIT_ROOT` is used by many scripts inside Docker but it
# should be defined in the environment.
export GIT_ROOT=$HELPERS_GIT_ROOT_PATH
dassert_dir_exists $GIT_ROOT

# Check that helpers_root path exists.
dassert_dir_exists $HELPERS_ROOT_PATH

# - PATH
set_path .

# - Git.
set_up_docker_git

# - PYTHONPATH
set_pythonpath $HELPERS_ROOT_PATH

# - Configure environment.
echo "# Configure env"
export PYTHONDONTWRITEBYTECODE=x
