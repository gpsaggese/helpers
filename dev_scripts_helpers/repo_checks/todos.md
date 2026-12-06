# Flow

- We want the flow to run locally (to fix stuff on the fly) and as reviewer

- Check out PR in worktree from the PR
  - git_create_worktree_from_pr.py
    - takes a PR URL or head branch (<owner>:<branch> works for forks)
    - creates a sibling worktree named after the PR number, e.g. umd_classes888
    - creates submodule worktrees and a git_worktree_remove.sh cleanup script
    - It supports --dry_run and --no_submodules.

- List of checks
  - `dev_scripts_helpers/repo_checks/check_list.md`
  - Some checks are deterministic, some LLM

- Design for deterministic checks: repo_checks/docs/ has the architecture and CHK1 to
  CHK13
  - Each check returns PASS, FAIL or N/A, with a Why and a Fix
  - A "provider" builds the file list, so the same check works on a PR (--branch) or
    on a dir (--all_files, --files, --from_file). The checks come from the
    github.cosmetic_check_PR skill.

- Decisions and plan: 03-decisions.md (D1 to D13), 05-tasks.md (PR1 to PR5 for the
  auto_task flow), plan-github.cosmetic_check_PR.md, and a new entry in
  docs/planning/project_list.md. The check scripts are not written yet.

# PR review
/github.describe_pr_for_review
- Each file should have lint_text.py run
- Markdown should have bullet points
- Use the standard way of tracking work
- No binary file
- The inputs / outputs should be read / written to the Google Drive

# Gdocs review

# Summarize PR
