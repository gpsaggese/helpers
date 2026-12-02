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

- To fill in
