<!-- toc -->

- [Git hooks](#git-hooks)
  * [Overview](#overview)
  * [Pre-commit hook](#pre-commit-hook)
  * [Commit-msg hook](#commit-msg-hook)

<!-- tocstop -->

# Git hooks

## Overview

- A Git hook is a script that Git automatically executes before or after certain
  events such as committing code, merging branches, or pushing changes

- `dev_scripts_helpers/git/git_hooks`: contains our custom Git hooks
  - `./install_hooks.py`: can be used to install or remove the hooks
  - `./pre-commit.py`: runs before a commit is created
  - `./commit-msg.py`: checks and/or edits the commit message
- `install_hooks.py --action install` links `pre-commit` and `commit-msg` in the
  hooks dir (`git rev-parse --git-path hooks`) to the scripts with relative
  symlinks
  - E.g., `.git/hooks/pre-commit -> ../../dev_scripts_helpers/git/git_hooks/pre-commit.py`
  - In a repo that includes `helpers_root` as a submodule, the hooks of the
    submodule are in `.git/modules/helpers_root/hooks`, e.g.,
    `pre-commit -> ../../../../helpers_root/dev_scripts_helpers/git/git_hooks/pre-commit.py`
  - A relative link resolves the same on the host and in the container (where the
    repo is in `/app`), and still works after the repo is moved
  - `install_hooks.py --action status` prints each link and whether its target
    exists
- `git commit` runs `pre-commit.py`, not the hooks of `.pre-commit-config.yaml`

## Pre-commit hook

- The `pre-commit.py` script enforces a set of invariants before allowing a
  `git commit` to succeed
- It ensures that essential checks are passed, such as:
  - Verifying the branch
  - Leftover merge/rebase conflict markers
  - Author information
  - File size limits
  - Forbidden words
  - Blocking `*.log`/`tmp.*` scratch files
  - Running `ruff` on touched Python files
    - The check is skipped during a merge (`MERGE_HEAD` exists), since rewriting
      the merged files creates conflicts
    - The hook runs the `ruff` next to the Python of the thin venv, else the one
      on `PATH`; the thin venv pins `ruff==0.17.6`, the same version as
      `.pre-commit-config.yaml`
    - If no `ruff` is found, the check fails: run
      `source dev_scripts_helpers/thin_client/setenv.sh` to use the thin venv
  - Python file compilations
  - Secret leaks
    - A native `gitleaks` if installed, else the `zricethezav/gitleaks:v8.30.1`
      image, the same version as CI (`.github/workflows/gitleaks.yml`)
    - `HELPERS_DOCKER_ENGINE` (`docker` or `apple`) picks the container engine;
      when unset, macOS uses `apple` only if the Apple `container` CLI is
      installed, else `docker`
- Since every `git commit` invocation triggers this hook (including the
  commits created by `git rebase --continue`, `git merge`, and
  `git cherry-pick --continue`), the leftover-conflict-marker check runs
  regardless of which Git operation produced the conflict

## Commit-msg hook

- The `commit-msg.py` script enforces rules related to git commit messages
  before allowing a commit to succeed
- It checks that commit messages follow required conventions
- It also adds the pre-commit checks that were run and passed to the commit
  messages
