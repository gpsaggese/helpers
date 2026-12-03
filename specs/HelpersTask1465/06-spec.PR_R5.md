# PR_R5: Remove the Branches on Including Repos

## PR_R5: Scope

- Details for `PR_R5` of [`04-plan.md`](/specs/HelpersTask1465/04-plan.md)
- Decisions:
  [`D31`](/specs/HelpersTask1465/03-decisions.md#d31-replace-the-branches-on-repo-names-with-settings)
  and
  [`D36`](/specs/HelpersTask1465/03-decisions.md#d36-remove-the-branches-on-repo-names-with-no-new-key)
- `helpers` stops branching on the name of the repo that includes it (`I1`); an
  including repo gets a behavior from its `repo_config.yaml` or from what it does,
  not from its name; no new key is needed
- Depends on `PR_R3`; `PR_R4` depends on it
- This is a specification only: no code has changed

## PR_R5: Design Decisions

- One row per branch (facts: read in the code on 2026-12-02):

  | Branch                                         | Action                                    |
  | :--------------------------------------------- | :---------------------------------------- |
  | `hserver.enable_privileged_mode()` `//dev_tools` | Delete the branch           |
  | `hserver.skip_submodules_test()` `//dev_tools` | Delete, with its 3 calls     |
  | `docker_login` `//helpers`, `//tutorials`      | Delete; `docker_pull` logs in only on failure |
  | `get_extra_amp_repo_sym_name()` `orange`, `lemonade` | Delete; simplify `get_amp_abs_path()` |
  | `mount_as_submodule` (`amp`, `cmamp`)          | Delete: dead code                         |
  | `hgit.is_amp()`, `is_cmamp()`, `is_lem()`, `is_lime()`, `is_in_amp_as_*()` | Delete, with the `amp`-only tests |
  | `hgit.is_amp_present()` in `git_branch_diff.py` | Diff every path of `get_submodule_paths()` |
  | `hgit.is_amp_present()` in `release_dags_to_airflow` | Leave to `PR_A3` |
  | `is_CK_S3_available()` repo names              | Done by `PR_R3` (`has_aws_access()`)      |

- The `//dev_tools` branches are deleted: the repo no longer exists
- Registry login (facts: `lib_tasks_docker.py`, 2026-12-02):
  - `_docker_pull()` (line 630) calls `docker_login()` before every pull, and
    `_docker_login_ghcr()` needs the `gh` CLI or `GITHUB_TOKEN`
  - So the `//helpers` skip exists to pull a public image with no credentials; it
    also skips the login of the push tasks, which then need a manual `docker login`
- Decision: log in only when it is needed
  - `_docker_pull()` runs `docker pull` with no login; on a non-zero exit it calls
    `docker_login()` and retries once; a second failure raises
  - The push and release tasks keep calling `docker_login()`, which now always logs
    in to the target registry
  - A public image (`helpers`) needs no credentials to pull; a private image (e.g.,
    `cmamp` on ECR) pulls as today
- `hgit.get_amp_abs_path()`: return `get_client_root(super_module=False)` when the
  repo holds the `helpers` code, else find `helpers_root` from the super-module
  - Fact: in `helpers` it works today only because
    `get_extra_amp_repo_sym_name()` returns `gpsaggese/helpers`
  - The rename to a general name is `PR_R4`
- Keep `is_helpers()` and `is_in_helpers_as_supermodule()`: they are about `helpers`
- The comment-only mentions (e.g., `htraceback.py:63`) go to `PR_R4`

## PR_R5: Trade-off and Alternative Design

- No key instead of one per branch: nothing to document for a repo to set
- Pull first, log in on failure, instead of:
  - A key `docker_info.skip_docker_login` (rejected 2026-12-02): the repo would have
    to say that its image is public, and a push would still skip the login
  - Never log in on pull: simplest, but a user of a private image must run
    `invoke docker_login` first
- Cost: a pull that fails for another reason (e.g., no network) logs in and retries
  once

## PR_R5: Out of Scope

- Airflow DAG dir of `release_dags_to_airflow`: `PR_A3`
- Rename of `get_amp_abs_path()` and the comment mentions: `PR_R4`
- The copied `tasks.py` of an including repo goes stale when `helpers` adds a task:
  a follow-up issue, not in `v0.2`

## PR_R5: Current State

- `hserver.py:951-990` (`enable_privileged_mode`), `hserver.py:1144-1157`
  (`skip_submodules_test`, called at `lib_tasks_pytest.py:181,869,934`)
- `lib_tasks_docker.py:224-230` (`docker_login` skip), `lib_tasks_docker.py:624-636`
  (`_docker_pull()`),
  `lib_tasks_docker.py:732-760,1036-1046` (`mount_as_submodule`, logged and never
  read; `TODO(gp): Remove mount_as_submodule`)
- `repo_config_utils.py:322-329` (`get_extra_amp_repo_sym_name`), called only by
  `hgit.py:1345-1378` (`get_amp_abs_path`), which has about 10 callers
- `hgit.py:814-880`: the repo checks; `is_lem()`, `is_lime()` have no callers;
  `is_cmamp()` has 1 (a test); `is_amp()` and `is_in_amp_as_*()` only tests
- Tests that run only inside `amp`: in `test_hgit.py`, `test_lib_tasks.py`,
  `test_lib_tasks_docker.py`, `test_git_patch_create.py`,
  `test_master_buildmeister_dashboard.py`, `test_repo_config_amp.py`

## PR_R5: Implementation

- Changes to existing files only
- `helpers/repo_config_utils.py`: delete `get_extra_amp_repo_sym_name()`
- `helpers/hserver.py`: drop the `//dev_tools` branch of
  `enable_privileged_mode()`; delete
  `skip_submodules_test()`
- `helpers/lib_tasks/lib_tasks_docker.py`: delete the skip of `docker_login`;
  `_docker_pull()` logs in only after a failed pull; delete `mount_as_submodule`
- `helpers/lib_tasks/lib_tasks_pytest.py`: drop the 3 calls
- `helpers/hgit.py`: delete the repo checks; simplify `get_amp_abs_path()`
- `dev_scripts_helpers/git/git_branch_diff.py:404`: loop on `get_submodule_paths()`
- Docs:
  - `docs/tools/dev_system/all.create_a_super_repo_with_helpers.how_to_guide.md`:
    add `container_registry_info` (from `v0.1`, missing) to the `repo_config.yaml`
    example, and a short section on how an including repo pulls and pushes its own
    image
  - `docs/tools/dev_system/all.devops_docker.how_to_guide.md`: `docker_pull` logs
    in only when the pull fails; the push tasks log in with `gh auth token` or
    `GITHUB_TOKEN` (GHCR)

## PR_R5: Interaction with Existing Code

- An including repo (`helpers` as the submodule `helpers_root`):
  - Its `tasks.py` imports the tasks of `helpers.lib_tasks`
  - `repo_config_utils._find_config_file()` walks up from the current dir, so the
    tasks read the `repo_config.yaml` of the including repo
  - `docker_info.docker_image_name` and `container_registry_info` give the image,
    e.g., `ghcr.io/myorg/myrepo:dev`; the build reads its own
    `devops/docker_build/dev.Dockerfile` (relative paths)
- Backward compatibility: the repos named in the branches lose their special case
  (listed in the migration note, `I8`); `invoke docker_pull` works as before for a
  private image, and needs no credentials for a public one

## PR_R5: Configuration and Secrets

- Not applicable: no new key or env var

## PR_R5: Unit Test Plan

- `helpers/lib_tasks/test/test_lib_tasks_docker.py`, with `hsystem` patched:
  - The pull succeeds: no login
  - The pull fails, then succeeds: one login, two pulls
  - The pull fails twice: one login, and an error
  - `docker_login()` calls the login function of the registry in any repo
- `helpers/test/test_hgit.py`: `get_amp_abs_path()` in `helpers` returns the root
- End-to-end, new `helpers/test/test_including_repo.py` (`I1`, `I2`):
  - Make a temp git repo with a `repo_config.yaml` (`docker_image_name: myrepo`,
    `ghcr: ghcr.io/myorg`)
  - From it, `get_registry_base_path()` and the base image give
    `ghcr.io/myorg/myrepo`
- New test: parse the imports of `helpers/` and fail on a module of an including
  repo (`oms`, `amp`, `im_v2`, ...), per the plan entry
- Regression: the fast and slow suites pass; the deleted tests never ran in `helpers`

## PR_R5: Risks and Limitations to Call Out

- `cmamp` and other downstream repos lose the deleted functions: the migration note
  lists the functions
- `get_amp_abs_path()` has about 10 callers: check `run_notebook.py`,
  `hsql_test.py`, `lib_tasks_gh.py`, `lib_tasks_print.py`, `lib_tasks_pytest.py`
- Reviewers: check that each deleted test runs only inside `amp`

## PR_R5: Result (to Fill in Once Implemented)

- Implemented on branch `HelpersTask1490_Cleanup_v0_2_No_Causify_Names_4`
  (2026-12-02), as specified, except as noted below
- Deleted: `get_extra_amp_repo_sym_name()`, `skip_submodules_test()` and its 3
  calls, the `//dev_tools` branch of `enable_privileged_mode()`, the
  `//helpers` / `//tutorials` skip of `docker_login`, `mount_as_submodule` (a
  parameter of `_generate_docker_compose_file()`), `hgit.is_amp()`,
  `is_cmamp()`, `is_lem()`, `is_lime()`, `is_in_amp_as_submodule()`,
  `is_in_amp_as_supermodule()`
- `get_amp_abs_path()`: returns the Git client root when it holds
  `helpers/hgit.py`, else the `helpers_root` dir found from the super-module
  - Change for a repo with `amp` code (e.g., `cmamp`): the function now returns
    the dir of the `helpers` code, not the `amp` dir
- `_docker_pull()`: runs `docker pull` with `warn=True` through the invoke
  context (not `hsystem`), so that the dry-run and release tests that record
  `ctx.run()` keep one `docker pull` line; on a non-zero exit it calls
  `docker_login()` and pulls again; a second failure raises an `AssertionError`
- Deleted tests (each ran only inside `amp` or `cmamp`): `TestDryRunTasks2` and
  its 28 golden dirs, `TestLibTasksGetDockerCmd1`,
  `Test_generate_compose_file1.test5`, `Test_git_path1.test_get_path_from_git_root1/2`,
  `Test_git_modified_files1`, `Test_git_submodule1.test_is_amp`,
  `TestLibTasksRunTests1.test7`, `Test_build_run_command_line1.test_run_fast_tests4`,
  `Test__create_patch`, `helpers/test/test_master_buildmeister_dashboard.py`,
  `TestRepoConfig_Amp.test_repo_name2/3`, `TestRepoConfig_Amp_signature1`; the
  dead helpers `_LibTasksTestCase`, `_CheckDryRunTestCase`, `_get_default_params`
- Added tests: `Test__docker_pull` (3 cases) and `Test_docker_login.test2` with
  `hsystem.system()` patched for the login and an `invoke.MockContext` for the
  pulls; `Test_get_amp_abs_path`; `helpers/test/test_including_repo.py` with
  `Test_including_repo1` (image from the `repo_config.yaml` of a temp repo; code
  root is its `helpers_root`) and `Test_helpers_imports1` (the import graph)
- `pytest_skip_conditions.md`: removed the rows of the deleted functions
- `hgit.is_amp_present()` stays: used by `get_head_hash()` and
  `release_dags_to_airflow` (`PR_A3`)
