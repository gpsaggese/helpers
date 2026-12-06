# TODOs

- [x] Merge and remove skills from .claude/skills/github_pr.cosmetic_check/SKILL.md
- [x] Add **Fix** to dev_scripts_helpers/repo_checks/check_list.md with an
  explanation of how the check can be fixed
- [x] Add to dev_scripts_helpers/repo_checks/check_list.md a table like 

| Action                   | Check    | What it checks                           |
| :----------------------- | :------- | :--------------------------------------- |
| `file_size`              | `CHK7.1` | no file over `--max_size_kb` (512)       |

# Flow

- These docs describe the tools that automate the review of a PR and of a chunk of
  code (GitHub issue `HelpersTask1451`)

- We want the flow to run locally (to fix code on the fly) and as reviewer
  (on the PR or on the checked out code)
  - The same check works on a PR (`--branch`) or a `-dir`
  - Files are selected with (`--all_files`, `--files`, `--from_file`)
  - `linters2/lint.py` is purely cosmetic and checks code independently of a PR
  - This flow is semantic

- Check out PR in worktree from the PR
  - `git_create_worktree_from_pr.py`
    - takes a PR URL or head branch (<owner>:<branch> works for forks)
    - creates a sibling worktree named after the PR number, e.g. `umd_classes888`
    - creates submodule worktrees and a `git_worktree_remove.sh` cleanup script
    - It supports --dry_run and --no_submodules.

- List of checks
  - `dev_scripts_helpers/repo_checks/check_list.md`
  - Some checks are deterministic (i.e., code), some LLM

- `check_code.py`
  - `--pr_only`: check only the checks that can be done with PR
  - `--dir` the dir to operate on
  - `--files` the files to process (same interface as `lint.py`)

- One can give the checks to a single agent or use the script `check_code.py`
  - `check_code.py` accepts a dir and a set of files

- Each check returns
  - `PASS`, `FAIL` or `N/A`
  - Why
  - Fix

- `--config` passes a config setting all potential parameters, disabling checks
  - E.g., `--max_size_kb`

- /Users/saggese/src/umd_classes3/helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md
  is a first attempt

### Usage Examples

- All the code checks on a PR, in its worktree:
  ```bash
  > check_code.py --dir ~/wt_pr865 --branch
  ```
- Only the size and binary checks:
  ```bash
  > check_code.py \
      --dir ~/wt_pr865 \
      --branch \
      --only_action file_size \
      --only_action binary_files
  ```
- All the checks on a dir, but not `gitleaks`:
  ```bash
  > check_code.py --dir tutorials --skip_action gitleaks
  ```
- A bigger size limit:
  ```bash
  > check_code.py --dir tutorials --only_action file_size --max_size_kb 1024
  ```
- All the PR checks:
  ```bash
  > check_code.py --dir ~/wt_pr865
  ```
- Only the issue and the body checks:
  ```bash
  > check_code.py \
      --dir ~/wt_pr865 \
      --clear_actions \
      --action issue_exists \
      --action body_first_line
  ```

# Summarize PR
`/github.describe_pr_for_review`

# PR review

// TODO(ai_gp): Add a check for each of this in dev_scripts_helpers/repo_checks/check_list.md

- Each file should have lint_text.py run
- Markdown should have bullet points
- Use the standard way of tracking work
- No binary file
- The inputs / outputs should be read / written to the Google Drive

# Gdocs review
