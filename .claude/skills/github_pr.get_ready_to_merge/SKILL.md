---
description: Get a PR to a state where it can be reviewed and merged
model: sonnet
argument-hint: "[<DIR>|<PR_NAME>|<URL>|<PR_NUM>] [--only_plan]"
---

# Goal

- Run the AI lint, the standard linter, the local tests, and GitHub CI for a PR,
  and fix anything that comes up, so the PR is ready to review and merge

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Stop after "Create and Update a Plan"

# Workflow

## Resolve the Input

- Resolve the argument following `.claude/skills/github_pr.rules.md`
  `## Resolve the PR Argument`
- Get the code following `.claude/skills/github_pr.rules.md`
  `## Get the Local Code of the PR`

## Create and Update a Plan

- `<INPUT_REF>` is `PR<PR_NUM>`, as in `.claude/skills/skill_runtime.rules.md`
  `### Name the Output File`
- Create `tmp.github_pr.get_ready_to_merge.<INPUT_REF>.md`, a bullet list of actions
- Keep it updated per `.claude/skills/skill_runtime.rules.md` section
  "Keep the Plan Updated"
- E.g.,
  ```
  # Plan: get PR #... ready to merge

  - [ ] Resolve the input and get the code
  - [ ] Make sure PR is ready (not draft)
  - [ ] Run AI lint with --add_todos, commit TODOs
  - [ ] Resolve added TODO(ai_gp) items
  - [ ] Run standard linter, fix issues
  - [ ] Make Sure The Affected Local Tests Pass
  - [ ] Make local tests pass
  - [ ] Run and monitor GitHub CI
  - [ ] Report status on PR
  - [ ] Fix any CI failures
  ```

## Run the AI Lint and Add TODOs

- Run the AI linter on the branch. Make it leave `TODO`s, not silently rewrite code:

  ```bash
  > linters2/cc_lint.py --branch --add_todos
  ```

- Commit the added `TODO`s with pending changes (see "Never Commit Junk Files")

## Resolve the Added TODOs

- For each file that `cc_lint.py` annotated, use `/todo.ai_gp` to implement
  its `TODO(ai_gp)` items
- Commit the fixes (see "Never Commit Junk Files")

## Run the Standard Linter

- Run the standard linter on the branch:

  ```bash
  > linters2/lint.py --branch
  ```

- Commit any resulting changes (see "Never Commit Junk Files")

## Fix Pyright Issues
- Fix the pyright warnings and errors in the branch
  ```bash
  > linters2/lint.py --clear_actions --action "pyright" --branch
  ```
- Commit any resulting changes (see "Never Commit Junk Files")

## Make Sure The Affected Local Tests Pass
- Run the tests affected by the change, using
  ```
  > pytest <TEST_NAMES>
  ```
  to iterate, then check all builds with `pytest_multi_build.py`
  ```
  > pytest_multi_build.py --target <TEST_NAMES>
  ```

## Make Sure Local Tests Pass
- Use `/github_pr.pass_local_tests` to run and fix the local unit tests, even
  if it is a long task

## Make Sure GitHub CI Passes
- Use `/github_pr.pass_ci_tests` to run, monitor, and fix GitHub CI failures

## Never Commit Junk Files

- Follow `.claude/skills/github_pr.rules.md` `## Stage Files Explicitly`
- If junk was already committed and pushed, amend the commit to hold only the
  intended files and force-push (`git push --force-with-lease`)

## Loop

- Repeat until no `cc_lint.py` `TODO`s remain, the standard linter is clean, and the
  local tests and GitHub CI checks all pass

# Constraints

- Runs both locally on a dev computer and remotely on cloud (e.g., on GitHub or
  Anthropic infrastructure)

# Verification

- [ ] The output file is
      `tmp.github_pr.get_ready_to_merge.<INPUT_REF>.md` in the current dir
- [ ] Each processed item of the plan has its status and its notes
- [ ] `linters2/cc_lint.py --branch --add_todos` adds no new `TODO`s
- [ ] No unresolved `TODO(ai_gp)` items remain in the branch's modified files
- [ ] `linters2/lint.py --branch` reports no issues
- [ ] Local unit tests pass (per `/github_pr.pass_local_tests`)
- [ ] `gh pr checks --watch <PR_NUM>` reports all checks successful (per
      `/github_pr.pass_ci_tests`)
- [ ] A PR comment reports the final CI status
- [ ] `git status --short` shows only the intended files staged before commit
