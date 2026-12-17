## Summary

- Align the skills and rules to the skill runtime rules
  - Add `skill_runtime.rules.md` and `vc_pitch.rules.md`
  - Remove `plan.rules.md`
  - Align the format of the skill files, and add `asana.add`,
    `asana.execute_todo`, and `asana.urgent_tasks`
- Replace `git_rename_rename.py` with `git_branch_rename.py`
  - Rename a branch after its GitHub issue, locally and on `origin`
  - Set the PR title and description
  - A renamed branch with an open PR gets a new PR
- Add Google Sheets sync in `sync_gsheet.py`
  - Move the shared sync helpers to `sync_utils.py`
  - Refactor `sync_gdoc.py` and `to_gsheet.py`
- Add `convert_md_to_docx.py` and `slides_to_pptx.py`
  - Update the notes to PDF and Typst tools
  - Rename the TODO queue guide to `all.todo_files.how_to_guide.md`
  - Delete `all.startup_sops.how_to_guide.md`
- Make small changes in other tools
  - `tmux_status.py`: set the terminal titles from the tmux panes
  - `hdocker.py`: add an extra CA certificate step
  - `lib_tasks_git.py`: remove `_get_open_pr_info`
  - `todos.md` files: update

## What

- Update the skills, rules, docs, and dev scripts of `helpers_root` on one branch.

## Why

- No issue or plan is linked to this PR, so the reason is not recorded here.
- Skills used `plan.rules.md` for plans. `skill_runtime.rules.md` now covers
  output files, `--only_plan`, and `--no_confirm` for all running skills.

## How It Works

- `.claude/rules.md` points running skills to `skill_runtime.rules.md`.
- `git_branch_rename.py` renames the local and remote branch, then sets the PR.
  - GitHub cannot change the head branch of a PR, so it closes the old PR.
  - The script opens a new PR with the same base, draft state, labels,
    reviewers, and assignees.
  - The old PR is closed with a link to the new one.
- `sync_utils.py` holds the sync helpers that `sync_gdoc.py` no longer defines.
- `tmux_status.py` sets the title of each pane's terminal and iTerm tab.

## Decisions

- Renaming a branch with an open PR opens a new PR. GitHub cannot change the head
  branch of a PR. Comments and reviews stay on the old PR. See
  `git_branch_rename.py`.

## Evidence

- Tests not run yet: no pass or fail counts are recorded.
- Run `invoke run_fast_tests` before review. Changed test files include
  `test_git_branch_rename.py`, `test_sync_utils.py`, `test_sync_gsheet.py`,
  and `test_tmux_status.py`.

## Not in This PR

- N/A: no deferred items are recorded for this PR.

## Questions for Reviewers

- Should this PR be split into smaller PRs by area? It covers skills, Google
  sync, branch renaming, docs, and small tool fixes.
- Is it acceptable that renaming a branch with an open PR opens a new PR?
