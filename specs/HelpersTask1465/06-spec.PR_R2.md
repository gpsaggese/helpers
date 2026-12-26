# PR_R2: Rename the Env Vars to HELPERS

## PR_R2: Scope

- Details for `PR_R2` of [`04-plan.md`](/specs/HelpersTask1465/04-plan.md)
- Decisions:
  [`D21`](/specs/HelpersTask1465/03-decisions.md#d21-rename-every-csfy-am-and-ck-name-in-one-pr)
  and
  [`D33`](/specs/HelpersTask1465/03-decisions.md#d33-rename-the-env-vars-in-one-pr-with-one-commit-per-area)
- Rename in one step: no code reads an old name as a fallback, and no reference to an
  old name stays
- Size (counted on 2026-12-02, `HelpersTask1465_v0.2_specs`): 812 matches of 72
  names in 82 files; every name is in the mapping below
- Depends on `PR_R1`; `PR_R3` depends on it
- This is a specification only: no code has changed

## Env Var Mapping

- Rule: replace the `CSFY_`, `AM_`, or `CK_` prefix with `HELPERS_`
- Three names also change after the prefix: `CSFY_HELPERS_ROOT_PATH`,
  `CK_IN_PROD_CMAMP_CONTAINER`, and `AM_CRYPTOMTC_CLONE_PAT`
- Several old names merge into one new name: check that no user or CI job sets two
  of them to different values

### Names That Code Reads or Sets

| Old names                                                                            | New name                               |
| :----------------------------------------------------------------------------------- | :------------------------------------- |
| `CSFY_AWS_ACCESS_KEY_ID`, `AM_AWS_ACCESS_KEY_ID`, `CK_AWS_ACCESS_KEY_ID`             | `HELPERS_AWS_ACCESS_KEY_ID`            |
| `CSFY_AWS_DEFAULT_REGION`, `AM_AWS_DEFAULT_REGION`, `CK_AWS_DEFAULT_REGION`          | `HELPERS_AWS_DEFAULT_REGION`           |
| `CSFY_AWS_PROFILE`, `AM_AWS_PROFILE`                                                 | `HELPERS_AWS_PROFILE`                  |
| `CSFY_AWS_S3_BUCKET`, `AM_AWS_S3_BUCKET`, `CK_AWS_S3_BUCKET`                         | `HELPERS_AWS_S3_BUCKET`                |
| `CSFY_AWS_SECRET_ACCESS_KEY`, `AM_AWS_SECRET_ACCESS_KEY`, `CK_AWS_SECRET_ACCESS_KEY` | `HELPERS_AWS_SECRET_ACCESS_KEY`        |
| `CSFY_AWS_SESSION_TOKEN`                                                             | `HELPERS_AWS_SESSION_TOKEN`            |
| `CSFY_CI`                                                                            | `HELPERS_CI`                           |
| `AM_CONFIG_CODE`                                                                     | `HELPERS_CONFIG_CODE`                  |
| `AM_CONTAINER_VERSION`, `CK_CONTAINER_VERSION`                                       | `HELPERS_CONTAINER_VERSION`            |
| `CSFY_DOCKER_ENGINE`                                                                 | `HELPERS_DOCKER_ENGINE`                |
| `CSFY_DOCKER_FORCE_REBUILD`                                                          | `HELPERS_DOCKER_FORCE_REBUILD`         |
| `CSFY_ECR_BASE_PATH`, `AM_ECR_BASE_PATH`, `CK_ECR_BASE_PATH`                         | Removed by `PR_A2` (`D32`)             |
| `AM_EMAIL_ADDRESS`                                                                   | `HELPERS_EMAIL_ADDRESS`                |
| `AM_EMAIL_PASSWORD`                                                                  | `HELPERS_EMAIL_PASSWORD`               |
| `CSFY_ENABLE_DIND`, `AM_ENABLE_DIND`                                                 | `HELPERS_ENABLE_DIND`                  |
| `CSFY_FORCE_TEST_FAIL`, `AM_FORCE_TEST_FAIL`                                         | `HELPERS_FORCE_TEST_FAIL`              |
| `CSFY_GIT_ROOT_PATH`                                                                 | `HELPERS_GIT_ROOT_PATH`                |
| `CSFY_HOST_GIT_ROOT_PATH`                                                            | `HELPERS_HOST_GIT_ROOT_PATH`           |
| `CSFY_HOST_NAME`, `AM_HOST_NAME`                                                     | `HELPERS_HOST_NAME`                    |
| `CSFY_HOST_OS_NAME`, `AM_HOST_OS_NAME`                                               | `HELPERS_HOST_OS_NAME`                 |
| `CSFY_HOST_OS_VERSION`                                                               | `HELPERS_HOST_OS_VERSION`              |
| `CSFY_HOST_USER_NAME`, `AM_HOST_USER_NAME`                                           | `HELPERS_HOST_USER_NAME`               |
| `CSFY_HOST_VERSION`, `AM_HOST_VERSION`                                               | `HELPERS_HOST_VERSION`                 |
| `AM_INST_ID`                                                                         | `HELPERS_INST_ID`                      |
| `CK_IN_PROD_CMAMP_CONTAINER`                                                         | `HELPERS_IN_PROD_CONTAINER`            |
| `CSFY_REPO_CONFIG_CHECK`, `AM_REPO_CONFIG_CHECK`                                     | `HELPERS_REPO_CONFIG_CHECK`            |
| `CSFY_REPO_CONFIG_PATH`, `AM_REPO_CONFIG_PATH`                                       | `HELPERS_REPO_CONFIG_PATH`             |
| `CSFY_HELPERS_ROOT_PATH`                                                             | `HELPERS_ROOT_PATH`                    |
| `AM_SRC_DIR`                                                                         | `HELPERS_SRC_DIR`                      |
| `CSFY_TELEGRAM_TOKEN`, `AM_TELEGRAM_TOKEN`, `CK_TELEGRAM_TOKEN`                      | `HELPERS_TELEGRAM_TOKEN`               |
| `CK_TEST_SETUP`                                                                      | `HELPERS_TEST_SETUP`                   |
| `CSFY_USE_HELPERS_AS_NESTED_MODULE`                                                  | `HELPERS_USE_HELPERS_AS_NESTED_MODULE` |

### Names Found Only in Docs, Comments, Old Scripts, or GitHub

| Old names                        | New name                              |
| :------------------------------- | :------------------------------------ |
| `AM_ACTION_CLONE_PAT`            | `HELPERS_ACTION_CLONE_PAT`            |
| `AM_BRANCH`                      | `HELPERS_BRANCH`                      |
| `AM_CRYPTOMTC_CLONE_PAT`         | `HELPERS_CLONE_PAT`                   |
| `CSFY_COVERAGE_PROCESS_START`    | `HELPERS_COVERAGE_PROCESS_START`      |
| `CSFY_CR_BASE_PATH`              | `HELPERS_CR_BASE_PATH`                |
| `AM_DEFAULT_REGION`              | `HELPERS_DEFAULT_REGION`              |
| `AM_GDRIVE_PATH`                 | `HELPERS_GDRIVE_PATH`                 |
| `CSFY_IS_SUPER_REPO`             | `HELPERS_IS_SUPER_REPO`               |
| `AM_PORT`                        | `HELPERS_PORT`                        |
| `AM_PUBLISH_NOTEBOOK_LOCAL_PATH` | `HELPERS_PUBLISH_NOTEBOOK_LOCAL_PATH` |
| `AM_S3_BUCKET`                   | `HELPERS_S3_BUCKET`                   |
| `CK_SKIP_VERSION_CHECK`          | `HELPERS_SKIP_VERSION_CHECK`          |
| `AM_TG_BUILDBOT_CHATID`          | `HELPERS_TG_BUILDBOT_CHATID`          |
| `AM_TG_BUILDBOT_TOKEN`           | `HELPERS_TG_BUILDBOT_TOKEN`           |

## PR_R2: Design Decisions

- One PR, one commit per area, per `D33`:
  1. Python code, tests, and golden outcomes
  2. Shell, `devops/`, and the env files
  3. GitHub workflows
  4. Docs, skills, comments, and notebooks
  - Each commit passes the gates; only the whole PR has to pass the tests
- Rename the functions whose name says which env vars they handle:
  - `henv.get_csfy_env_vars()` -> `henv.get_helpers_env_vars()`
  - `set_csfy_env_vars()` of `thin_client_utils.sh` -> `set_helpers_env_vars()`
  - `hserver.is_csfy_dind_enabled()` -> `hserver.is_dind_enabled()`
  - The host functions (`is_dev_csfy()`, ...) belong to `PR_R3`
- Prefix code (fact: read in the code):
  - `henv.py:86`: `startswith(("AM_", "CK_", "CSFY_"))` -> `startswith("HELPERS_")`
  - `hs3.py:578,684,815,837` and `lib_tasks_pytest.py:775`: the profiles `am` and
    `ck` map to the prefix `HELPERS`; any other profile keeps `<PROFILE>_AWS_*`
    - The profile names themselves go in `PR_A3`, the AWS names in `PR_A5`
  - `hunit_test_utils.py:487,491`: filter `HELPERS_HOST_` and `HELPERS_AWS_`
  - `hunit_test_purification.py:52-56,517`: `$HELPERS_HOST_GIT_ROOT_PATH`
  - `thin_client_utils.sh:482`: `egrep "HELPERS_|AWS_"`
- The names that `PR_A2` left (fact): `AM_ECR_BASE_PATH` in
  `profile_test_durations.ipynb` and `all.github_actions.explanation.md`, the
  comment `lib_tasks_aws.py:249`, and `test_hunit_test_purification.py:249,472`:
  remove them, not rename them, per `D32`
- Keep `Test_invoke_list1` (`PR_R1`) and drop its `env -u CSFY_ECR_BASE_PATH`
- Delete the old rename scripts `CmTask1292_Rename_old_aws_env_vars.*` and
  `HelpersTask135_Rename_IS_SUPER_REPO_var.sh`

## PR_R2: Trade-off and Alternative Design

- One large PR vs. stacked PRs: one PR keeps every commit of the stack runnable,
  at the cost of a long diff; the commits by area make it reviewable
- No fallback to the old names: a downstream repo must rename at once, so the
  migration note lists every name (`R19`)
- `HELPERS_USE_HELPERS_AS_NESTED_MODULE` keeps the double word: the mapping rule is
  mechanical, and the name has few users

## PR_R2: Out of Scope

- Host checks and test markers: `PR_R3`
- Branches on repo names: `PR_R5`
- Company words that are not env vars (`causify-ai`, `cryptokaizen`, `csfy` in
  function names other than the three above): `PR_R4`
- Standard AWS names instead of `HELPERS_AWS_*`: `PR_A5`

## PR_R2: Current State

- Files by area (counted on 2026-12-02):
  - Python code: 26 files, e.g., `henv.py`, `hserver.py`, `hs3.py`, `hdocker.py`,
    `hversion.py`, `lib_tasks_docker.py`, `lib_tasks_pytest.py`
  - Python tests: 12 files, plus 14 golden outcomes (`Test_generate_compose_file*`,
    `Test_pytest_repro_end_to_end`, `Test_purify_from_env_vars`, `Test_notes_to_pdf_py`)
  - Shell and devops: `thin_client_utils.sh`, `entrypoint.sh`, `docker_setenv.sh`,
    `dev.Dockerfile`, `devops/docker_build/utils.sh`, `devops/env/default.env`, and
    four scripts in `dev_scripts_helpers/`
  - Workflows: `common_run_tests.yml`, `coverage_tests.yml`,
    `common_dev_image_build.yml`, `common_dev_image_release.yml`,
    `common_linter.yml`, `gitleaks.yml`
  - Docs: 14 files, 2 skills, 1 notebook
- `hversion.check_version()` reads `AM_CONTAINER_VERSION`, which `dev.Dockerfile`
  sets

## PR_R2: Implementation

- Mechanical rename with a throwaway script (not committed), driven by the mapping
  tables, run once per area
- Then hand edits for the prefix code and the three function renames above
- Regenerate the golden outcomes with `--update_outcomes` and read the diff: only
  names may change

- Docs: commit 4 renames the names in the docs; the old -> new table goes in
  `docs/tools/dev_system/all.devops_docker.reference.md`, section `env/`

## PR_R2: Interaction with Existing Code

- The container sets the names (`dev.Dockerfile`, `entrypoint.sh`, compose), and
  the code reads them: both change in the same PR
- An old dev image sets `AM_CONTAINER_VERSION`; the new code reads
  `HELPERS_CONTAINER_VERSION`: rebuild and push the dev image before the merge
- Downstream repos: the migration note in the PR description has the old -> new
  table

## PR_R2: Configuration and Secrets

- Facts (`gh variable list` and `gh secret list`, 2026-12-02):
  - The workflows read `vars.CSFY_AWS_DEFAULT_REGION`, `vars.CSFY_AWS_S3_BUCKET`,
    `secrets.CSFY_AWS_ACCESS_KEY_ID`, `secrets.CSFY_AWS_SECRET_ACCESS_KEY`
  - The repo sets none of them: it has `CK_AWS_*`, `CK_ECR_BASE_PATH`,
    `CK_TELEGRAM_TOKEN`, `CK_TG_BUILDBOT_*`, unused since the repo move
- So the maintainer creates no `HELPERS_*` variable or secret: `helpers` needs no
  AWS value (`I5`), and an empty `HELPERS_AWS_DEFAULT_REGION` keeps the AWS step off
- The deletion of the `CK_*` values stays in `PR_A5`

## PR_R2: Unit Test Plan

- `helpers/test/test_henv.py`: `get_helpers_env_vars()` returns only `HELPERS_*`
  names from a patched environment
- `helpers/test/test_hs3.py`: the profiles `am` and `ck` build `HELPERS_AWS_*` names,
  and another profile builds `<PROFILE>_AWS_*`
- New `helpers/test/test_no_company_env_vars.py`: `git grep -w -E
  "(CSFY|AM|CK)_[A-Z0-9_]*"` outside `specs/` returns nothing
  - Mark it `no_container` if `git` is missing in the container
- The existing fast and slow suites pass, with the regenerated golden outcomes

## PR_R2: Risks and Limitations to Call Out

- Several old names merge into one new name: if a user sets two of them to
  different values, one is lost; the migration note says so
- A downstream repo that sets an old name is ignored without an error
- `AM_` matches inside words only with `-w`: the script must use word boundaries,
  or `PARAM_` and `CK_` in other words change by mistake
- Reviewers: check the prefix code and the golden outcome diffs closely

## PR_R2: Result (to Fill in Once Implemented)

- To fill in
