# PR_R2: Rename the Env Vars to HELPERS

## Scope

- Details for `PR_R2` of [`04-plan.md`](/specs/HelpersTask1465/04-plan.md)
- Decision:
  [`D21`](/specs/HelpersTask1465/03-decisions.md#d21-rename-every-csfy-am-and-ck-name-in-one-pr)
- Rename in one step: no code reads an old name as a fallback, and no reference to an
  old name stays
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

## Code That Builds or Matches Names by Prefix

- A search and replace of the full names does not fix these places
  - `helpers/henv.py`: `get_csfy_env_vars()` selects `AM_`, `CK_`, `CSFY_`
  - `helpers/hs3.py`: maps the AWS profiles `am` and `ck` to the prefix `CSFY`, in
    several functions
  - `helpers/lib_tasks/lib_tasks_pytest.py`: the same mapping
  - `helpers/hunit_test_utils.py`: filters `CSFY_HOST_`, `AM_AWS_`, `CSFY_AWS_`
  - `dev_scripts_helpers/thin_client/thin_client_utils.sh`:
    `egrep "AM_|CK_|AWS_|CSFY_"`

## GitHub Secrets and Variables

- The workflows read these names, so create the new ones before the merge
  - Only for the values that the repo uses: `helpers` needs no AWS value, per `I5` of
    the [design invariants](/docs/tools/helpers/all.design_invariants.explanation.md)
  - Secrets: `CSFY_AWS_ACCESS_KEY_ID`, `CSFY_AWS_SECRET_ACCESS_KEY`
  - Variables: `CSFY_AWS_DEFAULT_REGION`, `CSFY_AWS_S3_BUCKET` (`PR_A2` removes
    `CSFY_ECR_BASE_PATH`)
- Check the list again after `PR_B1`, which makes the AWS step optional

## Risks

- An old dev image sets `AM_CONTAINER_VERSION`, but the new code reads
  `HELPERS_CONTAINER_VERSION`: rebuild the containers
- A downstream repo or a user that sets an old name is ignored without an error: the
  migration note of the PR lists every name

## Open Points

- Split of the work by area
