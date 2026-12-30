---
description: Make the local unit tests pass for a PR
model: sonnet
argument-hint: "[<DIR>|<PR_NAME>|<URL>|<PR_NUM>] [--only_plan]"
---

# Goal
- Run, monitor, and fix the local unit tests for a PR

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Stop after "Create and Update a Plan"

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Workflow

## Resolve the Input

- Resolve the argument following `.claude/skills/github_pr.rules.md`
  `## Resolve the PR Argument`
- Get the code following `.claude/skills/github_pr.rules.md`
  `## Get the Local Code of the PR`

## Create and Update a Plan
- `<INPUT_REF>` is `PR<PR_NUM>`, as in `.claude/skills/skill_runtime.rules.md`
  `### Name the Output File`
- Create `tmp.github_pr.pass_local_tests.<INPUT_REF>.md`: a bullet list of actions
- Keep it updated per `.claude/skills/skill_runtime.rules.md` section
  "Keep the Plan Updated"

## Run Local Regressions
- Run full test suite locally:
  ```bash
  > pytest_multi_build.py --target . 2>&1 --timeout -1 | tee tmp.task.pytest_multi_build.log
  ```
- Wait for the script to terminate

## Check Regressions to Complete

- Check the output of the local regressions with:
  ```bash
  > pytest_failed_multi_build.py 2>&1 | tee tmp.task.pytest_failed_multi_build.log
  ```

## Report Status on the PR
- If local regressions are passing:
  ```bash
  > gh pr comment <PR_NUM> --body "Local tests passing"
  ```
- If any failures, document error and post:
  ```bash
  > gh pr comment <PR_NUM> --body "Local test failures found: [error summary]. Investigating..."
  ```

## Fix the Failures
- If failures were found, run `tmp.pytest_failed_multi_build.repro.sh` to understand
  what failed and use `/pytest.fix_local_tests` to analyze and fix them
  - If the fix is simple, just fix it and commit
  - If the fix is not clear, stop and ask for the user to help

## Never Commit Junk Files

- Follow `.claude/skills/github_pr.rules.md` `## Stage Files Explicitly`
- If junk was already committed and pushed, amend the commit to hold only the
  intended files and force-push (`git push --force-with-lease`)

## Loop
- Keep repeating until the PR is passing all the local tests

# Constraints
- This skill runs both when executed locally on a dev computer and remotely on cloud
  (e.g., on GitHub or Anthropic infrastructure)

# Verification

- [ ] The output file is
      `tmp.github_pr.pass_local_tests.<INPUT_REF>.md` in the current dir
- [ ] Each processed item of the plan has its status and its notes
- [ ] `pytest_failed_multi_build.py` reports no failing tests
- [ ] A PR comment reports the final local test status
- [ ] `git status --short` shows only the intended files staged before commit
