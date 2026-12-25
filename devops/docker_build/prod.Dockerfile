#
# Create a PROD image with the current code inside of the DEV image.
#
ARG VERSION
ARG REGISTRY_BASE_PATH
ARG IMAGE_NAME
FROM ${REGISTRY_BASE_PATH}/${IMAGE_NAME}:dev-${VERSION}

COPY . /app
# Since the `.git/` was quite large, the build context leaves it out (see
# `_PROD_BUILD_CONTEXT_EXCLUDES` in `lib_tasks_docker_release.py`).
# Reinitialize an empty Git repository, required by some of our packages.
RUN /bin/bash -c 'git init'
