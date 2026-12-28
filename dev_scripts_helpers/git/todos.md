# BACKLOG

### [ ] Fail pre-commit and CI on misplaced LFS files

- **Type**: improvement
- **Importance**: medium
- **Fix complexity**: medium
- **Ready**: no
- **Description**:
  - A clone without `git lfs install` can commit a `*.pdf`/`*.png`/`*.html` as a
    plain blob instead of an LFS pointer, and no gate catches it
- **Solution**:
  - Run `git lfs install` in `install_hooks.py`; run `git lfs fsck --pointers` in
    `pre-commit.py` or CI (TBD: which); test with a misplaced `*.png`

### [ ] Add a script for i git_branch_copy --branch-mode branch

- **Type**: feature
- **Importance**: low
- **Fix complexity**: medium
- **Ready**: no
- **Description**:
  - `i git_branch_copy --branch-mode branch` exists only as an `invoke` task in
    `lib_tasks_git.py`; there is no standalone script, as for `git_merge_master.py`
- **Solution**:
  - Add a script in `dev_scripts_helpers/git/` with the same options (TBD: name, and
    whether `i git_branch_copy` calls it); add a unit test next to the others

### [ ] Rename to git_create_work_bundle.py, or a better name?

### [ ] Create a script / invoke to extract a PR as a script and apply it

Create a tarball + a set of files to remove and apply them
dev_scripts_helpers/git/git_backup_branch.sh

### [ ] Improve invoke git_file_version

-> git_file_history

Use 5 by default

Rename so that the timestamp is Linux-friendly

Improve the script so that it compares one-by-one

  ```
  > invoke git_file_version --file-path .claude/instr.md --count 10
  13:35:48 - INFO  hdbg.py init_logger:1088                               > cmd='/Users/saggese/src/venv/client_venv.helpers/bin/invoke git_file_version --file-path .claude/instr.md --count 10'
  # git_file_version: file_path='.claude/instr.md', count=10, dir_name=''
  13:35:48 - INFO  lib_tasks_git.py git_file_version:1773                 Found 10 commits for file .claude/instr.md, extracting 10 versions
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-07-16T20:14:20.aee5a32.md
  Created: .claude/instr.2026-07-16T20:14:20.aee5a32.md
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-06-25T10:04:40.f80fc6f.md
  Created: .claude/instr.2026-06-25T10:04:40.f80fc6f.md
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-06-13T19:30:05.70ccb9b.md
  Created: .claude/instr.2026-06-13T19:30:05.70ccb9b.md
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-06-05T11:01:26.6bd75cf.md
  Created: .claude/instr.2026-06-05T11:01:26.6bd75cf.md
  13:35:49 - WARN  lib_tasks_git.py git_file_version:1822                 Failed to extract version from 3cb62c55b1296eefc68ad83d1a1c25143fcf6b0b, skipping
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-05-27T18:53:50.aa4f942.md
  Created: .claude/instr.2026-05-27T18:53:50.aa4f942.md
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-05-27T18:53:36.3dfc840.md
  Created: .claude/instr.2026-05-27T18:53:36.3dfc840.md
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-05-25T22:27:06.f612b66.md
  Created: .claude/instr.2026-05-25T22:27:06.f612b66.md
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-05-25T11:26:14.8b4926f.md
  Created: .claude/instr.2026-05-25T11:26:14.8b4926f.md
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1829                 Created: .claude/instr.2026-05-07T20:36:51.9c640b4.md
  Created: .claude/instr.2026-05-07T20:36:51.9c640b4.md
  13:35:49 - INFO  lib_tasks_git.py git_file_version:1846                 Created script to open versions: tmp.git_file_version.sh
  ```

To open all versions in vim, run:
  ./tmp.git_file_version.sh

### [ ] Speed up git_merge_master.py and sync a branch first

- **Type**: improvement
- **Importance**: medium
- **Fix complexity**: medium
- **Ready**: no
- **Description**:
  - Copy `gp_tmp` into `gp`, PR it to master, merge master back: the squash commit
    conflicts on lines `gp_tmp` changed; the slow step is TBD (fetch? submodules?)
- **Solution**:
  - Add `--sync_branch <B>` to `git_merge_master.py`: merge `origin/<B>` before
    master; test in `test_git_merge_master.py`; profile the run for the speed-up

### [ ] Auto-resolve helpers_root conflicts in git_merge_master.py

- **Type**: improvement
- **Importance**: medium
- **Fix complexity**: low
- **Ready**: yes
- **Description**:
  - `i git_merge_master` conflicts on `helpers_root` when the gitlinks have no
    ancestry (e.g., squash-merged helpers PR), so every merge stops for a manual fix
- **Solution**:
  - Add `--keep_submodules` to `git_merge_master.py` and `lib_tasks_git.py`: on a
    gitlink conflict, `git add` our pointer, commit; test on diverged `helpers_root`

# DONE

### [x] Skip code-changing commit gates during merges

- **Type**: bug
- **Importance**: medium
- **Fix complexity**: low
- **Ready**: yes
- **Description**:
  - `check_ruff_format` runs `ruff check --fix` and `ruff format` also when merging,
    rewriting files and creating conflicts; run such gates only on new code
- **Solution**:
  - In `git_hooks/utils.py`, skip `check_ruff_format` if `MERGE_HEAD` exists; keep
    the other gates; test merge and normal commit in `git_hooks/test/`
- **Notes**:
  - The skip applies to the default files; an explicit `file_list` is still processed
  - Added `Test_check_ruff_format1` and a line in `all.git_hooks.reference.md`
