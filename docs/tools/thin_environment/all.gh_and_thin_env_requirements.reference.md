# Required Packages for the thin environment and GH Actions

<!-- toc -->

- [Thin environment](#thin-environment)
  * [Packages](#packages)
  * [Candidate Packages to remove](#candidate-packages-to-remove)
- [GH Actions](#gh-actions)
  * [Packages](#packages-1)
  * [Candidate Packages to remove](#candidate-packages-to-remove-1)

<!-- tocstop -->

## Thin environment

File location:

- The group `thin` of
  [`/dev_scripts_helpers/thin_client/pyproject.toml`](/dev_scripts_helpers/thin_client/pyproject.toml),
  pinned by its `uv.lock`

### How to Add a Package

- Add the package to the group `thin` (or `gh`, for the GH Actions) of
  [`/dev_scripts_helpers/thin_client/pyproject.toml`](/dev_scripts_helpers/thin_client/pyproject.toml),
  with a comment that says what needs it
- Update the lock, which adds the package and keeps the versions of the other
  packages:
  ```bash
  > uv lock --directory dev_scripts_helpers/thin_client
  ```
- Rebuild the thin environment, which runs `uv sync --frozen`:
  ```bash
  > dev_scripts_helpers/thin_client/build.py
  ```
- Send a PR with the updated `pyproject.toml` and `uv.lock`

### Packages

- `boto3`
  - Interacts with the AWS services:
  - `boto3` import in the `haws`
  - `haws` usage in the `lib_tasks_docker_release.py`

- `invoke`
  - Need for running the invoke targets:
  - \_run_tests

- `uv`
  - The pinned version of `required-version` in `pyproject.toml`
  - Runs `uv sync` in `build.py`, and `uv lock` to update `uv.lock`

- `tabulate`
  - Prints the tables of `tmux_status.py`

- `tqdm`
  - Widely used for showing the progress of the process for example:
  - \_fix_invalid_owner

- `s3fs`
  - Needed for some invoke targets, for example:
  - docker_update_prod_task_definition

- `requests`
  - Dependency for the `docker`, for now pinned to `<=2.31.0`, see
    https://github.com/psf/requests/issues/6707

### Candidate Packages to remove

- `docker` should be moved to OS installation

## GH Actions

File location:

- The group `gh` of
  [`/dev_scripts_helpers/thin_client/pyproject.toml`](/dev_scripts_helpers/thin_client/pyproject.toml),
  pinned by the same `uv.lock`

### Packages

- `invoke`
- `pytest`
- `tqdm`
- `s3fs`
- `requests`

For above packages, see descriptions in the
[Thin environment/Packages](#packages) section.

### Candidate Packages to remove

- `docker` see in the [Thin environment](#candidate-packages-to-remove) section
