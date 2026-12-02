# PR_R3: Replace the Causify Host Detection and the CK Pytest Markers

## PR_R3: Scope

- Details for `PR_R3` of [`04-plan.md`](/specs/HelpersTask1465/04-plan.md)
- Decisions:
  [`D34`](/specs/HelpersTask1465/03-decisions.md#d34-replace-the-ck-test-markers-with-requires_aws)
  and
  [`D35`](/specs/HelpersTask1465/03-decisions.md#d35-remove-the-causify-host-setups-and-keep-the-gp-mac-checks)
- Remove the Causify servers from `hserver.py`, keep the GP Mac checks, and replace
  the CK markers with `requires_aws` and one check of AWS access
- Depends on `PR_R2` (it reads `HELPERS_*` names); `PR_R5` depends on it
- This is a specification only: no code has changed

## PR_R3: Design Decisions

- Remove, with their callers (facts: call sites read on 2026-12-02):
  - `get_dev_csfy_host_names()`, `is_host_csfy_server()`, `is_dev_csfy()` (22 uses),
    `is_dev4()` (14), `is_ig_prod()` (7)
  - `is_inside_docker_container_on_csfy_server()`,
    `is_outside_docker_container_on_csfy_server()`
  - `get_docker_user()` and `get_docker_shared_group()`: non-empty only on `dev4`
  - `hunit_test_utils.execute_only_on_dev4()` and `execute_only_on_dev_csfy()`: no
    callers
  - `is_dev_csfy()` of `thin_client_utils.sh`: no callers
- Keep `is_host_gp_mac()` and its 6 uses (`test_hserver.py`, `test_lint.py`,
  `test_txt_syntax.py`): GP owns the repo
- Rename `is_prod_csfy()` -> `is_inside_prod_container()`; it reads
  `HELPERS_IN_PROD_CONTAINER` (renamed in `PR_R2`)
- The setups become Mac, Linux, CI, and prod container:
  - `is_external_linux()`: Linux, not CI
  - `_get_setup_settings()`, `_get_setup_signature()`, and `config_func_to_str()`
    lose the removed functions
- Replace `is_CK_S3_available()` (18 uses) and `is_AM_S3_available()` (4) with:
  ```python
  def has_aws_access() -> bool:
      """
      Return whether AWS credentials and a test bucket are configured.
      """
  ```
  - True when `HELPERS_AWS_S3_BUCKET` is not empty and credentials exist
    (`HELPERS_AWS_ACCESS_KEY_ID`, `AWS_PROFILE`, `~/.aws/credentials`, or an ECS
    task role)
  - It covers `is_inside_ci_without_aws()`: CI with no AWS has an empty bucket var
  - No repo name in it, which removes the `//amp`, `//dev_tools`, `//lemonade`
    lines of `is_CK_S3_available()`
- Markers:
  - Register `requires_aws` in `pytest.ini` (fact: 19 tests use it, unregistered)
  - Delete `requires_ck_aws` (no users) and `requires_ck_infra` (49 uses, 16 files)
  - Each `requires_ck_infra` test: keep `requires_aws` if it needs AWS; drop the
    marker if it does not (e.g., `S3Mock_TestCase` uses `moto`); leave the tests
    that run only inside `amp` to `PR_R5`
  - `_get_custom_marker()` of `lib_tasks_pytest.py` skips `requires_aws` when
    `not hserver.has_aws_access()`
- Timeouts: `lib_tasks_pytest.py:155` multiplies the timeout by 10 outside CI,
  instead of "outside the CK server and CI"

## PR_R3: Trade-off and Alternative Design

- Removing the server setups drops the support of shared servers; an including
  repo that has one adds it back with its own code (D35 alternative: a
  `repo_config.yaml` list of host names, not chosen)
- `has_aws_access()` checks the configuration, not a live call to AWS: fast and
  offline, but wrong credentials fail the test instead of skipping it

## PR_R3: Out of Scope

- Branches on repo names, the `amp`-only tests, and `docker_login`: `PR_R5`
- `get_shared_data_dirs()`, `run_docker_as_root()`, `has_docker_sudo()`: only lose
  their server branches; any further cleanup is `PR_D8`
- AWS profile `ck` and bucket names: `PR_A3`

## PR_R3: Current State

- `hserver.py:99-104,223-230,355-383,434-455`: the server and prod checks
- `hserver.py:1165-1193`: `is_AM_S3_available()`, `is_CK_S3_available()`
- `hserver.py:603-640`: the setup matrix; `_dassert_setup_consistency()` is
  disabled (`TODO(gp): Re-enable`)
- Callers outside `hserver.py`: `lib_tasks_pytest.py:155,423`,
  `lib_tasks_perms.py:347,372`, `lib_tasks_docker.py:224`, `thin_client/build.py:136`,
  `thin_client_utils.py:314`, `hs3.py:141`, `hsql_test.py:256`, `hdocker.py:731`
- Docs of the markers: `CLAUDE.md:49,124,159-160`, `pytest.ini:37-38`,
  `pytest_skip_conditions.md`, `helpers/test/docs/all.unit_test_framework.explanation.md`,
  `helpers/test/docs/all.write_unit_tests.how_to_guide.md`

## PR_R3: Implementation

- Changes to existing files only
- `helpers/hserver.py`: remove the functions above, add `has_aws_access()`, rename
  `is_inside_prod_container()`, drop the server branches of
  `enable_privileged_mode()`, `has_docker_sudo()`, `get_shared_data_dirs()`,
  `run_docker_as_root()`, `use_docker_network_mode_host()`
- `helpers/lib_tasks/lib_tasks_perms.py`: drop the `dev4` and server branches; the
  task does nothing on an external host, as today
- `dev_scripts_helpers/thin_client/thin_client_utils.py:311-320`: only the external
  setup is left
- `dev_scripts_helpers/thin_client/build.py:136`: pin `pyyaml` on any Linux
- `helpers/hs3.py:141`, `helpers/hsql_test.py:256`: drop the `ig_prod` and `dev4`
  branches
- Markers: `pytest.ini`, `lib_tasks_pytest.py`, the 16 test files, the docs above,
  and the examples of `linters2/add_class_frames.py`

- Docs: the marker docs of "Current State", and the setups (Mac, Linux, CI, prod)
  in `helpers/README.md` and
  `docs/onboarding/intern.set_up_development_on_laptop.how_to_guide.md`

## PR_R3: Interaction with Existing Code

- `is_inside_prod_container()` keeps the callers of `is_prod_csfy()`
- A downstream test that uses `requires_ck_infra` fails to collect once `PR_T1`
  adds `--strict-markers`: the migration note lists the marker rename (`I8`)
- A downstream caller of a removed function fails at import: the migration note
  lists them

## PR_R3: Configuration and Secrets

- No new env var; `has_aws_access()` reads `HELPERS_AWS_S3_BUCKET` and the AWS
  credentials

## PR_R3: Unit Test Plan

- `helpers/test/test_hserver.py`:
  - `has_aws_access()`: no bucket var, bucket and key, bucket and profile, CI with
    an empty bucket var
  - `is_inside_prod_container()` with and without `HELPERS_IN_PROD_CONTAINER`
  - The golden setup tables lose the removed rows
- `helpers/lib_tasks/test/test_lib_tasks_pytest.py`: `_get_custom_marker()` adds
  `not requires_aws` when `has_aws_access()` is false, and not when true; the
  timeout is multiplied outside CI only
- Regression: the fast and slow suites pass in CI with no AWS; the number of skipped
  tests does not grow beyond the `requires_aws` tests

## PR_R3: Risks and Limitations to Call Out

- A laptop with `~/.aws/credentials` and a bucket var now runs the AWS tests; today
  they are skipped outside the servers and CI
- `test_repo_config_amp.py` and the `amp`-only tests use `is_dev_csfy()`: `PR_R3`
  removes those uses, and `PR_R5` deletes the `amp`-only tests
- Reviewers: check each `requires_ck_infra` test that loses its marker: it must
  pass in CI with no AWS

## PR_R3: Result

- Implemented on branch `HelpersTask1490_Cleanup_v0_2_No_Causify_Names_3`
- `hserver.py`: removed the server, `dev4`, and `ig_prod` checks, the Docker user
  and group, the two S3 checks, and `is_inside_ci_without_aws()`; added
  `has_aws_access()`; renamed `is_prod_csfy()` -> `is_inside_prod_container()`;
  the setups are Mac, Linux, CI, and prod container
- `lib_tasks_perms.py`: `fix_perms` keeps only the external-host branch; the
  private helpers of the `dev4` fixes were dead code and are deleted
- `hunit_test_utils.py`: deleted `execute_only_on_dev4()` and
  `execute_only_on_dev_csfy()`; `thin_client_utils.sh`: deleted `is_dev_csfy()`
- Markers: `requires_aws` registered; `requires_ck_infra` and `requires_ck_aws`
  removed everywhere
  - Kept or set `requires_aws`: the S3, secrets, parquet, pandas S3 tests,
    `Test_s3_get_credentials1`, `Test_s3_1`, `Test_purify_from_env_vars`
  - Dropped the marker: `S3Mock_TestCase` (keeps its `requires_aws`), the `loky`
    tests, `Test_from_env_var1`, `Test_git_submodule1.test_is_amp`,
    `Test_find_docker_file1`, `Test_generate_compose_file1.test4`, and the
    `amp`-only tests (still skipped outside `amp`; `PR_R5` deletes them)
- `test_repo_config_amp.py`: removed the 3 tests that call removed functions;
  the golden text of the other `amp`-only tests is left to `PR_R5`
- Tested in the container on a Mac: `test_hserver.py`,
  `Test_build_run_command_line1`, and the tests that lost the marker pass;
  `Test_s3_get_credentials1` and `Test_s3_1.test_exists2` fail when run by
  `pytest` directly with no `ck` profile, as before, and `invoke run_*_tests`
  skips them through `requires_aws`
