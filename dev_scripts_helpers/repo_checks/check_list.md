# Check Format

- Format of a group and of a check:
  ```markdown
  ## CHK1: <group descr>

  ### `CHK1.1`: <check descr>

  - **Description**: <full check descr>
  - **Needs**: PR|branch
  - **PR type**: class_only|all
  - **How**: code|llm|agent
  - **Current how**: <how it's current implemented>
  - **Implementation**: <where the implentation lives>
  - **Fix**: <how to fix a failure of the check>
  ```
- `CHK<group>.<item>`: checks of the same group share `<group>`
- **Description**: the full statement of the check
  - The heading of the check is a short version, under 70 characters
- **Needs**: PR or branch
  - `PR`: the check can run on a PR directly, e.g., through the GitHub interface
  - `branch`: the check needs a branch checked out
- **PR type**: which PRs the check applies to
  - `class_only`: only class PRs, i.e., for DATA605 and MSML610
  - `all`: all PRs
  - A PR is a "class PR" if any of these holds:
    - The title or the head branch contains `DATA605` or `MSML610`, in any case
    - A touched path starts with `class_project/data605/` or
      `class_project/msml610/`
  - A `class_only` check on another PR gives `N/A`
- **How**: how the check must run, with three values
  - `code`: a deterministic script, no LLM
  - `llm`: one prompt, with the input prepared by a script and no tool access
  - `agent`: a Claude Code skill that reads files and runs read-only commands
- **Current how**: what runs today
  - A script, a linter, a Git hook, or a skill step
  - `None` if nothing runs yet
  - A caveat if it differs from the target, e.g., it rewrites files
- **Implementation**: where the code of the target lives
  - A path, plus the line `(--action <ACTION>)` for a script with actions
  - `n/a` if no home is chosen
  - See `## Scripts and Actions` in `docs/02.1-design.checks.md`
- **Fix**: how the author fixes a failure of the check
  - The commands to run, or the edit to make
  - The skill that applies the fix, if one exists
  - A fix never rewrites the history of a shared branch

##  Placeholders
  - `<N>`: issue number
  - `<PROJECT_PATH>`: `class_project/<course>/<Term><Year>/projects/<PROJECT_DIR>/`

# PR Checks

## CHK1: PR Title and Branch

### `CHK1.1`: The PR title is equal to the head branch name

- **Description**: The PR title is equal to the head branch name
- **Needs**: PR
- **PR type**: all
- **How**: code
- **Current how**: Manual step CHK3 of the skill
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, run by an agent
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action title_is_branch`)
- **Fix**:
  - If the branch name is correct, rename the PR with
    `gh pr edit <PR_NUM> --title "<NEW_TITLE>"`
  - If the branch name is wrong, push the branch under the new name and open a new PR

### `CHK1.2`: The title matches `UmdTask<N>_<SHORT_TITLE>`

- **Description**: The title matches `UmdTask<N>_<SHORT_TITLE>`, and `<SHORT_TITLE>`
  has only letters, digits, and `_`
- **Needs**: PR
- **PR type**: all
- **How**: code
- **Current how**: Manual step CHK3 of the skill
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, run by an agent
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action title_pattern`)
- **Fix**: Remove the spaces, `&`, `-`, and the final period from the title, and keep
  only letters, digits, and `_`
  - Rename the PR with `gh pr edit <PR_NUM> --title "<NEW_TITLE>"`
  - If the branch name is wrong, push the branch under the new name and open a new PR
- No spaces, `&`, `-`, or final period in `<SHORT_TITLE>`

### `CHK1.3`: The title matches the class pattern

- **Description**: The title matches
  `UmdTask<N>_<CLASS>_<TERM><YEAR>_<PROJECT_TITLE>`
- **Needs**: PR
- **PR type**: class_only
- **How**: code
- **Current how**: Manual step CHK3 of the skill
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, run by an agent
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action title_class_pattern`)
- **Fix**: Write the title as `UmdTask<N>_<CLASS>_<TERM><YEAR>_<PROJECT_TITLE>`,
  e.g., `UmdTask645_DATA605_Spring2026_Redis_cache`
  - Rename the PR with `gh pr edit <PR_NUM> --title "<NEW_TITLE>"`
  - If the branch name is wrong, push the branch under the new name and open a new PR
- An optional `_<N>` suffix is allowed
- `<CLASS>` is `DATA605` or `MSML610`
- `<TERM>` is `Spring` or `Fall`
- `<YEAR>` has 4 digits

## CHK2: PR Issue and Body

### `CHK2.1`: The issue `<N>` of the title exists

- **Description**: The issue `<N>` of the title exists
- **Needs**: PR
- **PR type**: all
- **How**: code
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action issue_exists`)
- **Fix**: Fix the issue number in the title, or create the issue and rename the PR
  with its number

### `CHK2.2`: Issue title is equal to the project tag

- **Description**: The issue title is equal to the project tag
- **Needs**: PR
- **PR type**: class_only
- **How**: code
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action issue_title`)
- **Fix**: Rename the issue to the project tag with
  `gh issue edit <N> --title "<PROJECT_TAG>"`
- The project tag is the PR title without the `UmdTask<N>_` prefix and without the
  `_<N>` suffix

### `CHK2.3`: First body line is `Closes #<N>` or `Related to #<N>`

- **Description**: The first body line is `Closes #<N>` or `Related to #<N>`, with
  the same `<N>` as the title
- **Needs**: PR
- **PR type**: all
- **How**: code
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action body_first_line`)
- **Fix**: Edit the PR body: write `Closes #<N>` or `Related to #<N>` as the first
  line, with the `<N>` of the title

### `CHK2.4`: The body has the required sections

- **Description**: The body has the sections:
  - Summary
  - Testing
  - Design choices
  - Limitations
  - Pre-existing issues found
- **Needs**: PR
- **PR type**: all
- **How**: code, a match on the section names, as headers or as bold labels
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action body_sections`)
- **Fix**: Add the missing sections to the body, following the template
  `.claude/templates/github_pr_description.template.md`
- **Rule**: `research_policies/pr_process.how_to_guide.md`, `## 9. Open the PR`

### `CHK2.5`: Last body line is the Claude Code statement

- **Description**: The last body line is the statement that the author used Claude
  Code and reviewed every change
- **Needs**: PR
- **PR type**: all
- **How**: code, a match on the fixed sentence
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action body_last_line`)
- **Fix**: Review every change, then add the statement as the last line of the body,
  as written in the rule below
- **Rule**: `research_policies/pr_process.how_to_guide.md`, `## 9. Open the PR`

## CHK3: PR Assignment and Commits

### `CHK3.1`: The PR is assigned to its author

- **Description**: The PR is assigned to its author
- **Needs**: PR
- **PR type**: class_only
- **How**: code, from `gh pr view --json assignees,author`
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action assignee`)
- **Fix**: Assign the PR to its author with
  `gh pr edit <PR_NUM> --add-assignee <AUTHOR>`
- **Rule**: `class_project/README.md`, `### Create a Pull Request (PR)`

### `CHK3.2`: Reviewers include TAs and `gpsaggese`

- **Description**: The reviewers include the TAs and `gpsaggese`
- **Needs**: PR
- **PR type**: class_only
- **How**: code, from `gh pr view --json reviewRequests,reviews`
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action reviewers`)
- **Fix**: Request the missing reviewers with
  `gh pr edit <PR_NUM> --add-reviewer <LOGIN>`
- **Rule**: `class_project/README.md`, `### Create a Pull Request (PR)`

### `CHK3.3`: Every commit of the branch has a valid author email

- **Description**: Every commit of the branch has a valid author email
- **Needs**: branch
- **PR type**: all
- **How**: code, on `git log --format=%ae <BASE>..HEAD`
- **Current how**: Git hook `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
  (`check_author()`): the same rule, but on `git config user.email` of the
  committer and not on the commits of the branch
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action commit_emails`)
- **Fix**: Set a valid email with `git config user.email <EMAIL>`, then rewrite the
  author of the bad commits
  - Run `git rebase <BASE> --exec 'git commit --amend --reset-author --no-edit'`
  - Push with `git push --force-with-lease`: it rewrites the history, so do it only
    on a branch that the author owns

## CHK4: PR Scope

### `CHK4.1`: All paths are under `<PROJECT_PATH>`

- **Description**: Every path touched by the PR, deleted ones
  included, is under `<PROJECT_PATH>`
- **Needs**: PR
- **PR type**: class_only
- **How**: code
- **Current how**: Manual step CHK2 of the skill
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, run by an agent
- **Implementation**: `class_project/check_project_dir.py`
- **Fix**: Move each misplaced file under `<PROJECT_PATH>` with
  `git mv <OLD_PATH> <NEW_PATH>`
  - If the file is unrelated to the project, remove it from the PR or move it to its
    own PR
- Examples of a failure
  - A MSML610 PR with files in `class_project/data605/`
  - A wrong term or year
  - `README.md` at the repo root

### `CHK4.2`: `<PROJECT_DIR>` is the branch name

- **Description**: `<PROJECT_DIR>` is equal to the head branch name, or to the head
  branch name without the `_<N>` suffix
- **Needs**: PR
- **PR type**: class_only
- **How**: code
- **Current how**: None
- **Implementation**: `class_project/check_project_dir.py`
- **Fix**: Rename the project dir to the head branch name, or to the name without the
  `_<N>` suffix, with `git mv`

### `CHK4.3`: The project dir exists in the PR

- **Description**: The project dir `<PROJECT_PATH>` exists and has at least one file
- **Needs**: PR
- **PR type**: class_only
- **How**: code
- **Current how**: None
- **Implementation**: `class_project/check_project_dir.py`
- **Fix**: Add the project files under `<PROJECT_PATH>`, or fix the dir name if the
  files are in another dir
- CHK4.1 passes on a PR with no project file, so this check reports it
- CHK12.x is `N/A` when the dir does not exist

## CHK5: PR Status

### `CHK5.1`: The PR is not a draft

- **Description**: The PR is not a draft (`isDraft` is false)
- **Needs**: PR
- **PR type**: all
- **How**: code, from `gh pr view --json isDraft`
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action not_draft`)
- **Fix**: Mark the PR as ready for review with `gh pr ready <PR_NUM>`

### `CHK5.2`: The PR has no conflict with its base branch

- **Description**: The PR has no conflict with its base branch (`mergeable`)
- **Needs**: PR
- **PR type**: all
- **How**: code, from `gh pr view --json mergeable`
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action mergeable`)
- **Fix**: Merge the base branch into the PR branch, resolve the conflicts, and push
  - The skill `.claude/skills/git.merge_conflicts/SKILL.md` resolves them

### `CHK5.3`: The GitHub CI checks of the PR pass

- **Description**: The GitHub CI checks of the PR pass (`statusCheckRollup`)
- **Needs**: PR
- **PR type**: all
- **How**: code, from `gh pr view --json statusCheckRollup`
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/github/check_code.py`
  (`--action ci_passes`)
- **Fix**: Open the failing CI check, fix the cause, and push
  - The skill `.claude/skills/github_pr.pass_ci_tests/SKILL.md` monitors the checks
    and fixes the failures
- **Related**: `helpers_root/.claude/skills/github_pr.pass_ci_tests/SKILL.md` fixes
  the failures, an `agent` job that is not part of the check

## CHK6: PR Content

- Input: the PR body, the issue, and the diff, fetched by a script
- Needs a judgment on meaning, so no rule can be written

### `CHK6.1`: The PR body describes only what the diff does

- **Description**: The PR body describes what the diff does, with no claim that the
  diff does not support
- **Needs**: PR
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK6
- **Fix**: Edit the body to remove each claim that the diff does not support, or add
  the missing change to the PR

### `CHK6.2`: The diff does what the linked issue asks

- **Description**: The diff does what the linked issue asks, and nothing is missing
- **Needs**: PR
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK6
- **Fix**: Implement the missing part of the issue, or explain in the body why the
  issue is not fully solved

### `CHK6.3`: The PR is one logical change

- **Description**: The PR is one logical change, with no unrelated files or edits
- **Needs**: PR
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK6
- **Fix**: Move the unrelated files and edits to their own PR
  - The skill `.claude/skills/github_pr.split_branch/SKILL.md` splits a branch into
    small PRs
- **Related**: `helpers_root/.claude/skills/github_pr.describe/SKILL.md` scores the
  complexity and the quality of a PR, with no pass or fail

### `CHK6.4`: Inputs and outputs are read from and written to Google Drive

- **Description**: The code reads its inputs from Google Drive and writes its outputs
  to Google Drive, so no data file is checked in
- **Needs**: PR
- **PR type**: class_only
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK6
- **Fix**: Upload the data to Google Drive, and read and write it from there in the
  code
  - Remove a data file that is already in the PR, as in `CHK7.2`
- **Related**: `CHK7.2` finds a binary data file, but not a text data file, e.g., a
  CSV, or a local path that the code reads or writes

# Code Checks

## CHK7: File Size and Binary Files

### `CHK7.1`: No file is larger than 512KB, notebooks included

- **Description**: No file is larger than 512KB (524288 bytes), notebooks included
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Two existing tools, neither equal to the target
  - Git hook `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_file_size()`): same limit, but it skips `.ipynb` files
  - Linter `helpers_root/linters/amp_check_file_size.py`: default limit is 500KB
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action file_size`)
- **Fix**: Remove the file in a new commit and ignore it
  - Run `git rm --cached <PATH>` and add a pattern to `.gitignore`
  - Data or model file: replace it with a download step or a link, and keep only a
    sample under 512KB if the code needs one
  - Notebook: clear the outputs with
    `jupyter nbconvert --clear-output --inplace <PATH>`
  - Never force push: the removal goes in a new commit

### `CHK7.2`: No binary file is checked in

- **Description**: No binary file is checked in
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Manual step CHK1 of the skill
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, run by an agent
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action binary_files`)
- **Fix**: Remove the file in a new commit and ignore it
  - Run `git rm --cached <PATH>` and add a pattern to `.gitignore`
  - Image or PDF for the docs: link it, or regenerate it from code
  - Data or model file: replace it with a download step or a link
  - Never force push: the removal goes in a new commit
- A file is binary if it has any of
  - A `-` for both line counts in the `git diff --numstat` output
  - A NUL byte in the first 8KB
  - The name `.DS_Store`
  - A binary extension, from this list:
    `png`, `jpg`, `jpeg`, `gif`, `bmp`, `ico`, `webp`, `pdf`, `zip`, `tar`, `gz`,
    `tgz`, `bz2`, `7z`, `rar`, `pkl`, `pickle`, `npy`, `npz`, `parquet`, `feather`,
    `h5`, `hdf5`, `db`, `sqlite`, `sqlite3`, `pt`, `pth`, `onnx`, `ckpt`,
    `safetensors`, `so`, `dylib`, `dll`, `exe`, `pyc`, `mp3`, `mp4`, `mov`, `wav`,
    `xlsx`, `docx`, `pptx`, `ttf`, `woff`
- Report only the failing files, since a PR can have hundreds of files

## CHK8: Junk and Secrets

### `CHK8.1`: No junk file

- **Description**: No junk file, i.e.:
  - `tmp.*`
  - `*.log`
  - `__pycache__/`
  - `.ipynb_checkpoints/`
  - `.env`
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Git hook `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
  (`check_tmp_log_files()`): only `tmp.*` and `*.log`
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action junk_files`)
- **Fix**: Remove the file with `git rm --cached <PATH>` and add a pattern to
  `.gitignore`

### `CHK8.2`: No change of a submodule pointer

- **Description**: No change of a submodule pointer (mode `160000`, e.g.,
  `helpers_root`)
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: None
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action submodule_pointer`)
- **Fix**: Restore the pointer with `git checkout <BASE> -- <SUBMODULE>` and commit
  - Keep the change only if it is intended, and say so in the PR body

### `CHK8.3`: No key or token in the code or in the commits

- **Description**: No key or token in the code or in the commits, scanned with
  `gitleaks`
- **Needs**: branch
- **PR type**: all
- **How**: code, with the rules
  `helpers_root/dev_scripts_helpers/git/gitleaks/gitleaks-rules.toml`
- **Current how**: Git hook `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
  (`check_gitleaks()`): scans the staged changes in Docker
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action gitleaks`)
- **Fix**: Revoke and rotate the key or token, since it stays in the history of the
  commits
  - Remove it from the code and read it from an environment variable
- **Fallback**: `gitleaks` is missing, so the result is `unknown`, and an `agent`
  may read the diff for secrets
- The scan range is `<MERGE_BASE>..<HEAD_SHA>`
- The scan uses the rules of the current Git client, never the rules of the PR
- The report names the rule and the file, never the secret

## CHK9: Code Validity

### `CHK9.1`: No merge conflict marker in a text file

- **Description**: No merge conflict marker in a text file
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Two existing tools
  - Git hook `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_merge_conflict_markers()`)
  - Linter `helpers_root/linters/amp_check_merge_conflict.py`
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action merge_conflict_markers`)
- **Fix**: Resolve the conflict: keep the right side, remove the markers, and commit
  - The skill `.claude/skills/git.merge_conflicts/SKILL.md` resolves them
- The markers are `<<<<<<< `, `||||||| `, `>>>>>>> `, or a line equal to `=======`

### `CHK9.2`: Every `.py` file compiles

- **Description**: Every `.py` file compiles, with no `__pycache__/` written
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Git hook `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
  (`check_python_compile()`): writes `__pycache__/` in the tree
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action python_compile`)
- **Fix**: Fix the syntax error at the reported line

### `CHK9.3`: `ruff check` reports nothing on `.py` files

- **Description**: `ruff check` reports nothing on the `.py` files, read-only
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Git hook `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
  (`check_ruff_format()`): runs `ruff check --fix`, which rewrites the files
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action ruff_check`)
- **Fix**: Run `ruff check --fix <FILES>`, review the changes, and fix by hand what
  is left

### `CHK9.4`: `ruff format --check` reports nothing on `.py` files

- **Description**: `ruff format --check` reports nothing on the `.py` files,
  read-only
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Git hook `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
  (`check_ruff_format()`): runs `ruff format`, which rewrites the files
- **Implementation**: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  (`--action ruff_format`)
- **Fix**: Run `ruff format <FILES>`

### `CHK9.5`: Type checker `pyright` reports nothing on `.py` files

- **Description**: The type checker `pyright` reports nothing on the `.py` files
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: `linters2/lint.py` (`--action pyright`)
- **Implementation**: `linters2/lint.py` (`--action pyright`)
- **Fix**: Fix each reported type error
  - The skill `.claude/skills/coding.fix_pyright/SKILL.md` runs `pyright` and fixes
    them

## CHK10: Style and Consistency

- Each check has a fixed rule that a linter applies, so none needs an LLM

### `CHK10.1`: File names follow the repo standard

- **Description**: File names follow the repo standard
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Linter `helpers_root/linters/amp_check_filename.py`
- **Implementation**: `helpers_root/linters/amp_check_filename.py`
- **Fix**: Rename the file with `git mv`, and update its references
  - The skill `.claude/skills/coding.rename/SKILL.md` renames a file and its
    references

### `CHK10.2`: A Python executable has a shebang

- **Description**: A Python executable has a shebang, and a Python file with a
  shebang is executable
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Linter `helpers_root/linters/amp_check_shebang.py`
- **Implementation**: `helpers_root/linters/amp_check_shebang.py`
- **Fix**: Add the shebang to the executable Python file
  - If the file is not a script, remove the shebang or `chmod -x` the file

### `CHK10.3`: Imports follow the repo standard

- **Description**: Imports follow the repo standard, i.e., `import X as <ABBREV>`
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Linter `helpers_root/linters/amp_check_import.py`
- **Implementation**: `helpers_root/linters/amp_check_import.py`
- **Fix**: Replace `from X import Y` with `import X as <ABBREV>`
  - The skill `.claude/skills/coding.fix_from_imports/SKILL.md` updates the usages
    too

### `CHK10.4`: Every notebook is in sync with its paired `.py` file

- **Description**: Every notebook is in sync with its paired `.py` file
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Two existing tools, not checked to be read-only
  - Linter `helpers_root/linters/amp_processjupytext.py`: a wrapper of
    `process_jupytext.py`
  - `linters2/lint.py` (`--action sync_jupytext`)
- **Implementation**: `helpers_root/linters/amp_processjupytext.py`
- **Fix**: Sync the notebook and its paired `.py` file with
  `jupytext --sync <NOTEBOOK>`, and commit both

### `CHK10.5`: Every `TODO` has the standard format

- **Description**: Every `TODO` has the standard format `TODO(<ASSIGNEE>): <TASK>`
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Linter
  `helpers_root/linters/amp_warn_incorrectly_formatted_todo.py`
- **Implementation**: `helpers_root/linters/amp_warn_incorrectly_formatted_todo.py`
- **Fix**: Rewrite each `TODO` as `TODO(<ASSIGNEE>): <TASK>`

### `CHK10.6`: Markdown has a valid TOC and valid headers

- **Description**: Markdown files have a valid TOC and headers that start at level 1
  and do not skip a level
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Two existing tools
  - Linter `helpers_root/linters/amp_check_md_toc_headers.py`
  - Linter `helpers_root/linters/amp_lint_md.py`: a wrapper of `lint_text.py`, not
    checked to be read-only
- **Implementation**: `helpers_root/linters/amp_check_md_toc_headers.py`
- **Fix**: Fix the headers so that they start at level 1 and do not skip a level,
  then run `lint_text.py` on the file to update the TOC

### `CHK10.7`: Every URL in a text file is reachable

- **Description**: Every URL in a text file is reachable
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Script
  `helpers_root/dev_scripts_helpers/documentation/check_links.py`
- **Implementation**: `helpers_root/dev_scripts_helpers/documentation/check_links.py`
- **Fix**: Replace the dead URL with a working or archived one, or remove it

### `CHK10.8`: Every `.md` file is formatted by `lint_text.py`

- **Description**: Running `lint_text.py` on an `.md` file does not change the file
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: Linter `helpers_root/linters/amp_lint_md.py`, which runs
  `lint_text.py -i <FILE> -o <FILE>`, so it rewrites the file and is not read-only
- **Implementation**: `helpers_root/linters/amp_lint_md.py`, in a read-only mode
  - Write the output to a temp file with `-o <TMP_FILE>`
  - Compare the temp file with the file, and report each file that differs
- **Fix**: Run `lint_text.py -i <FILE> -o <FILE>` and commit the change
- `lint_text.py --check` is not this check: it only finds content that the
  formatting lost

### `CHK10.9`: Markdown text is written as bullet points

- **Description**: An `.md` file has no paragraph of prose: every line of text is
  part of a bullet point
- **Needs**: branch
- **PR type**: all
- **How**: code
- **Current how**: None
  - `lint_text.py` normalizes the bullet markers, but it does not turn prose into
    bullet points
- **Implementation**: n/a
- **Fix**: Rewrite each paragraph of prose as bullet points
  - The skill `.claude/skills/markdown.fix_bullet_points/SKILL.md` converts a file
    to bullet points
- A line is not prose if it is any of
  - Blank, or a heading
  - A bullet, a numbered item, or a continuation line indented under one
  - A table row, or a line in a fenced code block
  - A line of front matter, or an HTML comment
- **Related**: `CHK11.4` finds the other violations of the markdown rules, with an
  `agent`

## CHK11: Conventions by File Type

- The rules are prose in the rule files, so an `agent` reads the file and the rule
- The `agent` skips what `CHK9` and `CHK10` already check
- Implementation for all of them: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK11
- **Related**: `linters2/cc_lint.py` runs Claude Code with the rules of the file
  type, but it adds `TODO`s to the files, so it does not fit a read-only worktree

### `CHK11.1`: `.py` files follow the coding rules

- **Description**: `.py` files follow `.claude/skills/coding.rules.md`
- **Needs**: branch
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK11
- **Fix**: Fix each finding at the cited line, following the rule file
  - The `coding.*` skills fix one rule each, e.g., `coding.fix_docstring`

### `CHK11.2`: `test_*.py` files follow the testing rules

- **Description**: `test_*.py` files follow `.claude/skills/testing.rules.md`
- **Needs**: branch
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK11
- **Fix**: Fix each finding at the cited line, following the rule file
  - The skill `.claude/skills/testing.fix_unit_tests/SKILL.md` applies the rules

### `CHK11.3`: Notebooks follow the notebook rules

- **Description**: Notebooks follow `.claude/skills/notebook.rules.md`
- **Needs**: branch
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK11
- **Fix**: Fix each finding at the cited line, following the rule file
  - The `notebook.*` skills fix one rule each, e.g., `notebook.format_md_cells`

### `CHK11.4`: `.md` files follow the markdown and text rules

- **Description**: `.md` files follow `.claude/skills/markdown.rules.md` and
  `.claude/skills/text.rules.md`
- **Needs**: branch
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK11
- **Fix**: Fix each finding at the cited line, following the rule files
  - The skill `.claude/skills/markdown.fix_bullet_points/SKILL.md` converts text to
    bullet points

### `CHK11.5`: `.sh` files follow the bash rules

- **Description**: `.sh` files follow `.claude/skills/bash.rules.md`
- **Needs**: branch
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK11
- **Fix**: Fix each finding at the cited line, following the rule file

### `CHK11.6`: Python CLI scripts follow the script rules

- **Description**: Python CLI scripts follow `.claude/skills/script.rules.md`
- **Needs**: branch
- **PR type**: all
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK11
- **Fix**: Fix each finding at the cited line, following the rule file

### `CHK11.7`: The tutorial follows its rules

- **Description**: The tutorial follows
  `.claude/skills/tutorial_in_60_mins.rules.md`
- **Needs**: branch
- **PR type**: class_only
- **How**: agent
- **Current how**: None
- **Implementation**: prompt in
  `helpers_root/.claude/skills/github_pr.cosmetic_check/SKILL.md`, step CHK11
- **Fix**: Fix each finding at the cited line, following the rule file
  - The skill `.claude/skills/tutorial_in_60_mins.format/SKILL.md` formats a tutorial
    dir

## CHK12: Class Project Layout

- Run on the project dir, i.e., `--dir <WORKTREE>/<PROJECT_PATH>` for a PR

### `CHK12.1`: Docker files and requirements equal the template

- **Description**: `Dockerfile` and `requirements.txt` are equal to the ones of
  `class_project/project_template`, and the `docker_*.sh` scripts are present
- **Needs**: branch
- **PR type**: class_only
- **How**: code
- **Current how**: `class_project/create_project.py` (`_compare_docker_files()`):
  private, so it needs a public wrapper `compare_docker_files()`
- **Implementation**: `class_project/check_project_layout.py`
- **Fix**: Copy the files that differ or are missing from
  `class_project/project_template` to `<PROJECT_PATH>`
- `docker_name.sh` differs by design (it sets `IMAGE_NAME`), so it is not a finding
- Any other differing file is not a finding

### `CHK12.2`: The file `<NAME>_utils.py` exists

- **Description**: The file `<NAME>_utils.py` exists
- **Needs**: branch
- **PR type**: class_only
- **How**: code
- **Current how**: None
- **Implementation**: `class_project/check_project_layout.py`
- **Fix**: Move the code of the project to `<NAME>_utils.py`

### `CHK12.3`: The API and example notebooks exist

- **Description**: The notebooks `<NAME>.API.ipynb` and `<NAME>.example.ipynb` exist,
  each with its paired `.py` file
- **Needs**: branch
- **PR type**: class_only
- **How**: code
- **Current how**: None
- **Implementation**: `class_project/check_project_layout.py`
- **Fix**: Create the notebooks from the templates
  `.claude/templates/API_notebook.template.ipynb` and
  `.claude/templates/notebook.template.ipynb`
  - Pair each notebook with a `.py` file with `jupytext`

### `CHK12.4`: The file `README.md` exists

- **Description**: The file `README.md` exists
- **Needs**: branch
- **PR type**: class_only
- **How**: code
- **Current how**: None
- **Implementation**: `class_project/check_project_layout.py`
- **Fix**: Add a `README.md` to the project dir
  - The skill `.claude/skills/readme_dir.create/SKILL.md` writes it

### `CHK12.5`: The file `test/test_<NAME>_utils.py` exists

- **Description**: The file `test/test_<NAME>_utils.py` exists
- **Needs**: branch
- **PR type**: class_only
- **How**: code
- **Current how**: None
- **Implementation**: `class_project/check_project_layout.py`
- **Fix**: Add the unit tests in `test/test_<NAME>_utils.py`
  - The skill `.claude/skills/testing.write_unit_tests/SKILL.md` writes them

### `CHK12.6`: The project tracks its work in `docs/07-progress.md`

- **Description**: The file `docs/07-progress.md` exists in `<PROJECT_PATH>`, as the
  standard progress log of `.claude/skills/sw_project.rules.md`
- **Needs**: branch
- **PR type**: class_only
- **How**: code
- **Current how**: None
- **Implementation**: `class_project/check_project_layout.py`
- **Fix**: Add the file `docs/07-progress.md` to the project dir, and log the work
  of the PR in its history
  - Follow the template `docs/planning/template/07-progress.md`
- Only the file name is checked, not its content

## CHK13: Tests

- These checks run code of the PR, so the cosmetic review does not run them

### `CHK13.1`: The local unit tests of the changed code pass

- **Description**: The local unit tests of the changed code pass
- **Needs**: branch
- **PR type**: all
- **How**: code, runs `pytest` in Docker and reads the exit code
- **Current how**: None
- **Implementation**: n/a
- **Fix**: Fix the failing tests
  - The skill `.claude/skills/github_pr.pass_local_tests/SKILL.md` runs the tests and
    fixes the failures
- **Related**: `helpers_root/.claude/skills/github_pr.pass_local_tests/SKILL.md`
  fixes the failures, an `agent` job that is not part of the check

# Groups

| Group | Scope | Topic                       | How   |
| :---- | :---- | :-------------------------- | :---- |
| CHK1  | PR    | Title and branch            | code  |
| CHK2  | PR    | Issue and body              | code  |
| CHK3  | PR    | Assignment and commits      | code  |
| CHK4  | PR    | Scope                       | code  |
| CHK5  | PR    | Status                      | code  |
| CHK6  | PR    | Content                     | agent |
| CHK7  | Code  | File size and binary files  | code  |
| CHK8  | Code  | Junk and secrets            | code  |
| CHK9  | Code  | Code validity               | code  |
| CHK10 | Code  | Style and consistency       | code  |
| CHK11 | Code  | Conventions by file type    | agent |
| CHK12 | Code  | Class project layout        | code  |
| CHK13 | Code  | Tests                       | code  |

# Actions

- One action is one check, run with `--action <ACTION>`
  - See `## Scripts and Actions` in `docs/02.1-design.checks.md`
- The scripts that run the checks with `How: code` of this list
  - `check_code.py`: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
  - `lint.py`: `linters2/lint.py`

- Status:
  - `elsewhere` if another script, Git hook, linter, or CI already runs the check
  - `not implemented` otherwise
  - No action is in `check_code.py` yet.
  - `none` in `Action` or `Script` if no action or script runs the check

| Check     | Action                   | Script                                   | What it checks                                               | Status          |
| :-------- | :----------------------- | :--------------------------------------- | :----------------------------------------------------------- | :-------------- |
| `CHK1.1`  | `title_is_branch`        | `check_code.py`                          | title equal to the head branch                               | not implemented |
| `CHK1.2`  | `title_pattern`          | `check_code.py`                          | title matches `UmdTask<N>_<SHORT_TITLE>`                     | not implemented |
| `CHK1.3`  | `title_class_pattern`    | `check_code.py`                          | class PR: title matches the class pattern                    | not implemented |
| `CHK2.1`  | `issue_exists`           | `check_code.py`                          | the issue `<N>` exists                                       | not implemented |
| `CHK2.2`  | `issue_title`            | `check_code.py`                          | class PR: issue title is the project tag                     | not implemented |
| `CHK2.3`  | `body_first_line`        | `check_code.py`                          | first line is `Closes #<N>` or `Related to`                  | not implemented |
| `CHK2.4`  | `body_sections`          | `check_code.py`                          | the five sections are in the body                            | not implemented |
| `CHK2.5`  | `body_last_line`         | `check_code.py`                          | last line is the Claude Code statement                       | not implemented |
| `CHK3.1`  | `assignee`               | `check_code.py`                          | class PR: assigned to the author                             | not implemented |
| `CHK3.2`  | `reviewers`              | `check_code.py`                          | class PR: TAs and `gpsaggese` are reviewers                  | not implemented |
| `CHK3.3`  | `commit_emails`          | `check_code.py`                          | every commit has a valid author email                        | elsewhere       |
| `CHK4.1`  | none                     | none                                     | All paths are under `<PROJECT_PATH>`                         | not implemented |
| `CHK4.2`  | none                     | none                                     | `<PROJECT_DIR>` is the branch name                           | not implemented |
| `CHK4.3`  | none                     | none                                     | The project dir exists in the PR                             | not implemented |
| `CHK5.1`  | `not_draft`              | `check_code.py`                          | the PR is not a draft                                        | not implemented |
| `CHK5.2`  | `mergeable`              | `check_code.py`                          | no conflict with the base branch                             | not implemented |
| `CHK5.3`  | `ci_passes`              | `check_code.py`                          | the GitHub CI checks pass                                    | not implemented |
| `CHK6.1`  | none                     | none                                     | The PR body describes only what the diff does                | not implemented |
| `CHK6.2`  | none                     | none                                     | The diff does what the linked issue asks                     | not implemented |
| `CHK6.3`  | none                     | none                                     | The PR is one logical change                                 | not implemented |
| `CHK6.4`  | none                     | none                                     | Inputs and outputs are read from and written to Google Drive | not implemented |
| `CHK7.1`  | `file_size`              | `check_code.py`                          | no file over `--max_size_kb` (512)                           | elsewhere       |
| `CHK7.2`  | `binary_files`           | `check_code.py`                          | no binary file                                               | not implemented |
| `CHK8.1`  | `junk_files`             | `check_code.py`                          | no `tmp.*`, `*.log`, `.env`, and so on                       | elsewhere       |
| `CHK8.2`  | `submodule_pointer`      | `check_code.py`                          | no change of a submodule pointer                             | not implemented |
| `CHK8.3`  | `gitleaks`               | `check_code.py`                          | no secret in the files or the commits                        | elsewhere       |
| `CHK9.1`  | `merge_conflict_markers` | `check_code.py`                          | no conflict marker in a text file                            | elsewhere       |
| `CHK9.2`  | `python_compile`         | `check_code.py`                          | every `.py` file compiles                                    | elsewhere       |
| `CHK9.3`  | `ruff_check`             | `check_code.py`                          | `ruff check` is clean, read-only                             | elsewhere       |
| `CHK9.4`  | `ruff_format`            | `check_code.py`                          | `ruff format --check` is clean                               | elsewhere       |
| `CHK9.5`  | `pyright`                | `lint.py`                                | `pyright` is clean                                           | elsewhere       |
| `CHK10.1` | none                     | `amp_check_filename.py`                  | File names follow the repo standard                          | elsewhere       |
| `CHK10.2` | none                     | `amp_check_shebang.py`                   | A Python executable has a shebang                            | elsewhere       |
| `CHK10.3` | none                     | `amp_check_import.py`                    | Imports follow the repo standard                             | elsewhere       |
| `CHK10.4` | `sync_jupytext`          | `lint.py`                                | notebook is in sync with its `.py` file                      | elsewhere       |
| `CHK10.5` | none                     | `amp_warn_incorrectly_formatted_todo.py` | Every `TODO` has the standard format                         | elsewhere       |
| `CHK10.6` | none                     | `amp_check_md_toc_headers.py`            | Markdown has a valid TOC and valid headers                   | elsewhere       |
| `CHK10.7` | none                     | `check_links.py`                         | Every URL in a text file is reachable                        | elsewhere       |
| `CHK10.8` | none                     | `amp_lint_md.py`                         | Every `.md` file is formatted by `lint_text.py`              | elsewhere       |
| `CHK10.9` | none                     | none                                     | Markdown text is written as bullet points                    | not implemented |
| `CHK11.1` | none                     | none                                     | `.py` files follow the coding rules                          | not implemented |
| `CHK11.2` | none                     | none                                     | `test_*.py` files follow the testing rules                   | not implemented |
| `CHK11.3` | none                     | none                                     | Notebooks follow the notebook rules                          | not implemented |
| `CHK11.4` | none                     | none                                     | `.md` files follow the markdown and text rules               | not implemented |
| `CHK11.5` | none                     | none                                     | `.sh` files follow the bash rules                            | not implemented |
| `CHK11.6` | none                     | none                                     | Python CLI scripts follow the script rules                   | not implemented |
| `CHK11.7` | none                     | none                                     | The tutorial follows its rules                               | not implemented |
| `CHK12.1` | none                     | none                                     | Docker files and requirements equal the template             | not implemented |
| `CHK12.2` | none                     | none                                     | The file `<NAME>_utils.py` exists                            | not implemented |
| `CHK12.3` | none                     | none                                     | The API and example notebooks exist                          | not implemented |
| `CHK12.4` | none                     | none                                     | The file `README.md` exists                                  | not implemented |
| `CHK12.5` | none                     | none                                     | The file `test/test_<NAME>_utils.py` exists                  | not implemented |
| `CHK12.6` | none                     | none                                     | The project tracks its work in `docs/07-progress.md`         | not implemented |
| `CHK13.1` | none                     | none                                     | The local unit tests of the changed code pass                | not implemented |
