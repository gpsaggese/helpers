Add an option to i git_branch_copy.py to branch a copy from the current dir (without
making copies of the file) so that merging to master and then merge back master into
the original branch is easy and fast

## Plan

- Status: done
- Flow
  1. Merge `master` into the current branch (e.g., `gp`)
  2. Create `gp_XYZ` from `gp`, with the same commits and no squash copy
  3. Squash merge the PR of `gp_XYZ` into `master`
  4. Merge `master` back into `gp`
- Findings, from tests in throwaway repos
  - Step 4 is clean if nothing changes after step 2
  - Fixes committed on `gp_XYZ` make step 4 conflict, unless `gp_XYZ` is merged
    into `gp` first
  - Changes on `gp` to the same lines after step 2 still make step 4 conflict

- [x] Add `--from-current` to `git_branch_copy` in `lib_tasks_git.py`
  - Merge `master` as today, then create the new branch from the current one
  - No checkout of `master`, no squash, no `git clean -fd`
  - Stop if the new branch already exists
  - Renamed to `branch_mode` (`copy` by default, or `branch`), as requested
  - The command line flag is `--branch-mode`
  - `branch` mode merges `master` with a real merge commit, since the fast-forward
    only merge of `copy` mode fails once `gp` and `master` have diverged
- [x] Add unit tests in `test_lib_tasks_git.py`
- [x] Update `docs/tools/invoke/all.invoke_git_branch_copy.how_to_guide.md`
- [x] Run `pre-commit.py`

## Result

### Done

- Added `i git_branch_copy --branch-mode branch`
  - All 83 tests of `test_lib_tasks_git.py` and the commit gates pass
  - Ran the branch, squash merge, and merge back flow in a throwaway clone with a
    local `origin`: the merge back was clean

### Not done

- Draft PR creation was not exercised, since `gh` was stubbed in the throwaway
  clone
- No `--sync_branch` option in `git_merge_master.py` for fixes committed on the new
  branch: run `git merge <new branch>` by hand
