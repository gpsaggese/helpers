#!/bin/bash -e

echo "HELPERS_GIT_ROOT_PATH=$HELPERS_GIT_ROOT_PATH"

if [[ ! -d $HELPERS_GIT_ROOT_PATH ]]; then
    echo "ERROR: Can't find the root dir $HELPERS_GIT_ROOT_PATH"
    exit -1
fi;

sudo chown -R $(whoami):$(whoami) $HELPERS_GIT_ROOT_PATH
