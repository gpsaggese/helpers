---
description: Find and run the tests related to the code changed by a PR
model: sonnet
argument-hint: "[<DIR>|<PR_NAME>|<URL>|<PR_NUM>]"
---

# Goal
- Given a PR, find the set of test files to run, run them on all the builds, and
  report the failures

# Workflow

## Resolve the Input

- Resolve the argument following `.claude/skills/github_pr.rules.md`
  `## Resolve the PR Argument`
- Get the code following `.claude/skills/github_pr.rules.md`
  `## Get the Local Code of the PR`

## Find the Tests
- Get the first selection of test files
  ```bash
  > pytest_pr_related_tests.py --pr <PR_NUM> --dry_run
  ```
- The script saves the selection in `tmp.pytest_pr_related_tests.tests.txt`

## Complete the Selection
- The test files to run are:
  - All the test files modified by the PR
  - All the test files corresponding to the code modified by the PR
- When undecided about a test file, run it: running more tests is better than
  missing a failure
- Do not remove any test file selected by the script
- The script uses text matching, so read the diff and look for the tests it
  misses
  ```bash
  > gh pr diff <PR_NUM>
  ```
  - Tests of the callers of a modified function, i.e., indirect dependencies
  - Tests of code that reads a modified config, template, rules, or data file
  - Tests of a module with a name built at run time (e.g., `importlib`)
- Check each file listed under `PR files without related tests`
  - If it can change the behavior of every test (e.g., `requirements.txt`, a
    `Dockerfile`, a submodule pointer), pass `--extra_targets .`

## Run the Tests
- Run the selection, passing the test files that you added
  ```bash
  > pytest_pr_related_tests.py --pr <PR_NUM> \
      --extra_targets <TEST_FILE_1> <TEST_FILE_2> 2>&1 \
      | tee tmp.github_pr.run_related_tests.log
  ```
  - Omit `--extra_targets` if there is nothing to add
  - Run in the background and wait for the script to terminate, since it runs
    the tests once per build
- The script calls `pytest_multi_build.py`, which calls
  `pytest_failed_multi_build.py` at the end

## Check the Results
- The exit code does not report test failures: read the tables at the end of the
  log
- To print the summary again
  ```bash
  > pytest_failed_multi_build.py
  ```
- Use `tmp.pytest_failed_multi_build.repro.sh` to reproduce the failures

## Report
- Report to the user:
  - Number of test files run, and the ones added to the script selection
  - Status of each build
  - Failed tests with the builds where they fail
- Do not fix the failures: suggest `/pytest.fix_local_tests`
- Do not comment on the PR unless the user asks for it

# Conventions
- `.claude/skills/github.rules.md`
- `.claude/skills/github_pr.rules.md`
- `.claude/skills/pytest.rules.md`

# Verification

- [ ] Every test file modified by the PR is in the selection
- [ ] Every build in the `Build Statistics` table is `DONE`
- [ ] The report lists every failed test of
  `tmp.pytest_failed_multi_build.failed_tests.txt`
