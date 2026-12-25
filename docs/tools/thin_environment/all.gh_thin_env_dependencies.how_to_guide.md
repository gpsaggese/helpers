# Thin Environment Dependencies

<!-- toc -->

- [Description](#description)
- [Change in Requirements File](#change-in-requirements-file)
- [Confirm with Build Team](#confirm-with-build-team)
- [Update Requirements File](#update-requirements-file)
- [Update Documentation](#update-documentation)
- [Notify Team](#notify-team)

<!-- tocstop -->

## Description

- We have 3 sources of package requirements in the project:

  1. The thin environment to run `invoke` targets outside the container
     - The group `thin` of
       [/dev_scripts_helpers/thin_client/pyproject.toml](/dev_scripts_helpers/thin_client/pyproject.toml)
     - This is managed with `uv` and pinned by
       `dev_scripts_helpers/thin_client/uv.lock`
  2. GitHub requirements used for GitHub Actions specifically
     - The group `gh` of the same `pyproject.toml`, pinned by the same `uv.lock`
  3. Requirements necessary for the container:
     - [/devops/docker_build/pyproject.toml](/devops/docker_build/pyproject.toml)

- We want to keep the thin environment as "thin" as possible (i.e., with fewer
  dependencies)
- The groups `thin` and `gh` share one lock, so a package in both groups has
  the same version in both

- This document provides a step-by-step guide for adding or make any changes in
  the requirements file of both the thin env and GitHub

## Change in Requirements File

- Some reasons for updating/changing the groups of `pyproject.toml` are:
  - A new feature requires a new package outside the container, e.g., a new or
    updated `invoke` target
  - Upgrading the package version since the current one is outdated
  - Removing a package since it is not used anymore

## Confirm with Build Team

- Changes in any of the requirement files should be confirmed with the Build
  team before merging the PR
  - Is the new dependencies really needed?
  - If the new dependencies is really needed, can we limit the scope of the
    dependency? E.g.,
    - Move the related imports to where it is strictly needed in the code
    - Do a try-catch `ImportError`

Example:

- The [/helpers/lib_tasks_gh.py](/helpers/lib_tasks_gh.py) module has some
  `invoke` targets that are executed only in the container
- If the new package is needed for the `invoke` target only in the container, we
  should move the import to the function where it is strictly needed
- See the `gh_publish_buildmeister_dashboard_to_s3()` in the
  /helpers/lib_tasks_gh.py
  for reference.

## Update Requirements File

- Update the group `thin`, the group `gh`, or both, in
  [/dev_scripts_helpers/thin_client/pyproject.toml](/dev_scripts_helpers/thin_client/pyproject.toml)
- Update the lock and commit both files:
  ```bash
  > uv lock --project dev_scripts_helpers/thin_client
  ```
  - `uv` is the pinned one of the thin environment, on `PATH` after `setenv.sh`
  - This file should be changed in every repository that includes `helpers`
- After adding the new requirements the build team will run all the tests
  locally as well as on GitHub

## Update Documentation

- Update the
  [/docs/tools/thin_environment/all.gh_and_thin_env_requirements.reference.md](/docs/tools/thin_environment/all.gh_and_thin_env_requirements.reference.md)

## Notify Team

In the `#team-eng` Slack channel, notify the team about the new package and ask
them to rebuild the thin env.

Example:
```
Hi! In the PR: <PR URL> we removed
unused packages from the thin environment.

You need to update the thin environment by running:

> cd ~/src/helpers1
> dev_scripts_helpers/thin_client/build.py
```

Last review: GP on 2024-05-07
