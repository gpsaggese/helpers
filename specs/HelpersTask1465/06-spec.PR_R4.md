# PR_R4: Remove the Remaining Causify and CK Names

## PR_R4: Scope

- Details for `PR_R4` of [`04-plan.md`](/specs/HelpersTask1465/04-plan.md)
- After `PR_R1`-`PR_R3` and `PR_R5`, the Causify grep of `04-plan.md` still matches
  links, names, test data, and build files; `PR_R4` removes them, and a decision
  lists the matches that stay
- Depends on `PR_R5`; `PR_A1` depends on it
- This is a specification only: no code has changed

## PR_R4: Design Decisions

- Size (counted on 2026-12-02, without the `CSFY_`/`AM_`/`CK_` env var names of
  `PR_R2`): 823 matching lines in 149 files; the host functions of `PR_R3`
  (`is_dev_csfy`, ...) account for about 100 of them
- One action per category:

  | Category                                    | E.g.                                   | Action                      |
  | :------------------------------------------ | :------------------------------------- | :-------------------------- |
  | Links to the `helpers` repo                 | `github.com/causify-ai/helpers`        | `gpsaggese/helpers`         |
  | Links to the other Causify repos            | `causify-ai/cmamp`, `cryptokaizen/cmamp` | Remove the link or sentence |
  | Registries and images                       | `dockerhub.causify`, `ghcr.io/causify-ai/test-image` | Neutral test values, e.g., `ghcr.io/myorg` |
  | ECR account and Docker Hub secret           | `623860924167`, `causify_dockerhub`    | Remove: dead cache code; secret id from `repo_config.yaml` or remove |
  | Issue ids of private repos                  | `CsfyTask8868` in `skipif` reasons      | Say the reason in words     |
  | Names in code                               | `csfy_` vars, `kaizenflow`, `get_amp_abs_path()` | General names      |
  | Build files                                 | `ck.infra` in `dockerignore.prod`, `lib_tasks_docker_release.py` | Delete the lines |
  | Old Causify notebooks and scripts           | `update_devops_packages/notebooks/Cmamp*`, `gh_migration/` | Delete if nothing imports them |

- Rename `hgit.get_amp_abs_path()` -> `get_code_root_abs_path()` and its about 10
  callers, per
  [`D36`](/specs/HelpersTask1465/03-decisions.md#d36-remove-the-branches-on-repo-names-with-no-new-key)
- Add the decision `D37` (Keep the listed Causify matches) with the matches that
  stay, so that the grep is a check:
  - `specs/` (the history of this project)
  - `docs_mkdocs/` until `PR_W3`
  - `papers/` and the blog files, per
    [`D26`](/specs/HelpersTask1465/03-decisions.md#d26-keep-the-remaining-papers-and-the-blogs-as-they-are)
  - The S3 bucket names of `hs3.py`, `haws.py`, `test_hs3.py` until `PR_A3`, and
    `s3_bucket_info` of `repo_config.yaml` until `PR_A1`
  - The commit history and `changelog.txt`, if it names them

## PR_R4: Trade-off and Alternative Design

- Delete the old Causify notebooks and scripts instead of porting them: nobody runs
  them in `helpers`; the git history keeps them
- Issue ids: a reason in words instead of a new `helpers` issue per id; file an
  issue only when the skip hides a bug

## PR_R4: Out of Scope

- The S3 buckets and AWS profiles: `PR_A1`, `PR_A3`
- `docs_mkdocs/`: `PR_W3`

## PR_R4: Current State

- Counts by pattern (2026-12-02, whole repo minus `specs/`): `causify` 63 files,
  `cryptokaizen` 41, `kaizen` 65, `csfy` 102 (most are `PR_R2`/`PR_R3` names),
  `623860924167` 4, `ck.infra` 12
- `lib_tasks_docker.py:120,145`: `_check_docker_login("623860924167.dkr.ecr")`
  behind `use_cache = False`; `lib_tasks_docker.py:125`:
  `secret_id = "causify_dockerhub"`
- `hdocker.py` and `test_repo_config_utils.py` still hold the ECR account

## PR_R4: Implementation

- Changes to existing files, plus deleted files; one commit per category
- `git grep -i -E "causify|csfy|cryptokaizen|kaizen"` drives the work; at the end
  every match is in a path of `D37`

- Docs: the PR fixes the links and names in the docs; `D37` lists what stays

## PR_R4: Interaction with Existing Code

- The rename of `get_amp_abs_path()` is in the migration note (`I8`)
- Golden outcomes that embed a link or an image name are regenerated

## PR_R4: Configuration and Secrets

- Not applicable

## PR_R4: Unit Test Plan

- New test in `helpers/test/`: the Causify grep, minus the paths of `D37`, returns
  nothing (next to the env var test of `PR_R2`)
- The fast and slow suites pass with the regenerated outcomes

## PR_R4: Risks and Limitations to Call Out

- A deleted script can still be used by a downstream repo: list the deleted paths
  in the migration note
- Reviewers: check the deletions, not the link edits

## PR_R4: Result (to Fill in Once Implemented)

- Implemented on branch `HelpersTask1490_Cleanup_v0_2_No_Causify_Names_5`
  (2026-12-02), one commit per category, except as noted below
- `hgit.get_amp_abs_path()` is removed (user decision 2026-12-02: no rename to
  `get_code_root_abs_path()`); each caller uses the `hgit` function that matches
  what it needs: `find_helpers_root()` for the files of `helpers`,
  `get_client_root(super_module=True)` for the files of the repo running the
  code, `find_git_root()` for the `//repo/...` doc links; the callers that
  pointed at missing paths now point at the real ones
- Links: `causify-ai/helpers` -> `gpsaggese/helpers` (the issue numbers match,
  checked with `gh api`); the links to the other Causify repos are removed, with
  their sentence when the sentence was only the link
  - `amp_fix_md_links.py` now recognizes the links of the GitHub account of
    `repo_config.yaml`, instead of the two company accounts
  - The KaizenFlow and Causify names of the docs are replaced (e.g., the intern
    docs now name `helpers`; "Causify markdown" -> "extended markdown")
- Registries and ECR account: neutral test values (`ghcr.io/myorg`,
  `myorg/test-image`, `123456789012`); `dockerized_ty.py` builds on
  `ghcr.io/gpsaggese/helpers:dev`
  - The dead login cache code and `_check_docker_login()` are removed
  - Deviation: the Docker Hub secret id `causify_dockerhub` is kept and listed in
    `D37`, since both options of the spec change `docker_login --target-registry
    dockerhub`
- Issue ids: the `skipif` reasons say the reason in words; the `CmTask` /
  `CmampTask` ids in comments (no grep match) stay
- Names in code: `csfy_*` local vars, `csfy1` / `csfy2` test data, the `//cmamp`
  constant of `test_repo_config_amp.py`, `docs/kaizenflow/` paths
  - Renamed public names: the prompt `code_transform_apply_csfy_style` ->
    `code_transform_apply_style`, the image style `causify` -> `style3` of
    `generate_images.py`, the default destination dir `kaizenflow1` -> `amp1` of
    `lib_tasks_integrate.py`, the default `--dst_file` of
    `generate_script_catalog.py`
  - The `["ck", "csfy"]` AWS profile lists stay (`PR_A3`, out of scope)
- Build files: the `ck.infra` lines of `dockerignore.prod` and
  `lib_tasks_docker_release.py` are deleted; `infra` is the example runnable dir
  in the docs, the tests, and the golden outcome of
  `Test_generate_compose_file2.test3`
- Deleted (listed in the migration note): `dev_scripts_helpers/github/gh_migration/`,
  `dev_scripts_helpers/update_devops_packages/notebooks/CmampTask7097_test_data.*`,
  `CmampTask7292_ns_vs_us.*`, and
  `dev_scripts_helpers/release_sorrentum/git_release_sorrentum_repo.sh`
  - Kept: `Master_buildmeister_dashboard.*` (the buildmeister doc links it; it
    reads the S3 buckets of `PR_A1`), the rest of `release_sorrentum/`, and
    `cleanup_scripts/` (no grep match)
- [`D37`](/specs/HelpersTask1465/03-decisions.md#d37-keep-the-listed-causify-matches)
  lists the matches that stay; it is `proposed` since it adds groups to the
  spec
- New test `helpers/test/test_no_company_names.py`: the Causify grep minus the
  paths and lines of `D37` is empty
- Follow-ups (user decision 2026-12-02): removed the Docker Hub registry support
  (`_docker_login_dockerhub()`, its secret id, the how-to guide), the whole
  `dev_scripts_helpers/release_sorrentum/`, and `lib_tasks_integrate.py` with its
  docs and scripts; `D37` no longer lists the Docker Hub secret id
- Follow-ups (user decision 2026-12-02): deleted `pyright.txt`,
  `pyright.plan.md`, and `config_root/config/scripts/config.log`; replaced the
  Causify names of the e-mail and branch copy docs, the video example, the
  `preprocess_notes` test data with neutral ones; removed the `causify` account
  of `to_local_dir.py` (fallback `gmail`), the Causify folders of
  `create_google_drive_map.py`, the hardcoded Drive dirs of `run_latex.py` (new
  `--gdrive_dir` option) and `run_latex.sh` (copy step dropped), the `csfy` repo
  of `git.update_references`, the notebook output quoting the name, and the
  dead `kaizen-ai/kaizenflow` image links; `D37` no longer lists these groups
