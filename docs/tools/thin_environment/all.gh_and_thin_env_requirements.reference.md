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

- requirements.txt

### Packages

- `boto3`
  - Interacts with the AWS services:
  - `boto3` import in the `haws`
  - `haws` usage in the `lib_tasks_docker_release.py`

- `invoke`
  - Need for running the invoke targets:
  - \_run_tests

- `poetry`
  - Manage dependencies in the dev image:
  - docker_build_local_image

- `pytest`
  - To run `Docker image QA tests`:
  - \_run_qa_tests

- `tqdm`
  - Widely used for showing the progress of the process for example:
  - \_fix_invalid_owner

- `s3fs`
  - Needed for some invoke targets, for example:
  - docker_update_prod_task_definition

- `requests`
  - Dependency for the `docker`, for now pinned to the version `2.31.0` since
    the versions >=`2.32.1` is causing the issue with the `docker-compose`:
    https://github.com/psf/requests/issues/6707

### Candidate Packages to remove

- `docker` and `docker-compose` should be moved to OS installation

## GH Actions

File location:

- gh_requirements.txt

### Packages

- `invoke`
- `poetry`
- `pytest`
- `tqdm`
- `s3fs`
- `requests`

For above packages, see descriptions in the
[Thin environment/Packages](#packages) section.

### Candidate Packages to remove

- `docker` and `docker-compose` see in the
  [Thin environment](#candidate-packages-to-remove) section
