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
