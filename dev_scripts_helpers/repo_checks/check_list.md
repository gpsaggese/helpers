# PR Checks

## Check format

```
## CHK1: <group descr>

### `CHK1.1`: <check descr>

- **How**: code|llm|agent
- **Current how**: <how it's current implemented>
- **Impl**: 
```

- Format of an item:
  ```markdown
  - `CHK<group>.<item>`: what it does
    - How: code, llm, or agent
    - Impl: the code that implements it
  ```
- `CHK<group>.<item>`: checks of the same group share `<group>`
  - Groups 1 to 6 are PR checks
  - Groups 7 to 13 are code checks
- **PR checks**: need a PR or a branch, and are `N/A` for a bare dir
- **Code checks**: apply to any set of files, from a PR (`--branch`) or from a dir
  (`--all_files`, `--files`, `--from_file`)
- `How` has three values
  - `code`: a deterministic script, no LLM
  - `llm`: one prompt, with the input prepared by a script and no tool access
  - `agent`: a Claude Code skill that reads files and runs read-only commands
- `Impl` has three forms
  - `exists: <PATH>`: code already in the repo
  - `planned: <PATH>`: script or prompt in the design, not written yet
    - A script with actions adds a line `(--action <ACTION>)`
    - See `## Scripts and Actions`
  - `n/a`: nothing exists and no home is chosen

- Placeholders
  - `<N>`: issue number
  - `<PROJECT_PATH>`: `class_project/<course>/<Term><Year>/projects/<PROJECT_DIR>/`

## CHK1: PR Title and Branch

- `CHK1.1`: the PR title is equal to the head branch name
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action title_is_branch`)
- `CHK1.2`: the title matches `UmdTask<N>_<SHORT_TITLE>`, and `<SHORT_TITLE>` has
  only letters, digits, and `_` (no spaces, `&`, `-`, final period)
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action title_pattern`)
- `CHK1.3`: class PR only: the title matches
  `UmdTask<N>_<CLASS>_<TERM><YEAR>_<PROJECT_TITLE>`, with an optional `_<N>` suffix
  - `<CLASS>` is `DATA605` or `MSML610`
  - `<TERM>` is `Spring` or `Fall`
  - `<YEAR>` has 4 digits
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action title_class_pattern`)

## CHK2: PR Issue and Body

- `CHK2.1`: the issue `<N>` of the title exists
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action issue_exists`)
- `CHK2.2`: class PR only: the issue title is equal to the project tag, i.e., the PR
  title without the `UmdTask<N>_` prefix and without the `_<N>` suffix
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action issue_title`)
- `CHK2.3`: the first body line is `Closes #<N>` or `Related to #<N>`, with the same
  `<N>` as the title
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action body_first_line`)
- `CHK2.4`: the body has the sections Summary, Testing, Design choices, Limitations,
  and Pre-existing issues found
  - Rule: `policies/pr_process.how_to_guide.md`, `## 9. Open the PR`
  - How: code, a match on the section names, as headers or as bold labels
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action body_sections`)
- `CHK2.5`: the last body line is the statement that the author used Claude Code and
  reviewed every change
  - Rule: `policies/pr_process.how_to_guide.md`, `## 9. Open the PR`
  - How: code, a match on the fixed sentence
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action body_last_line`)

## CHK3: PR Assignment and Commits

- `CHK3.1`: class PR only: the PR is assigned to its author
  - Rule: `class_project/README.md`, `### Create a Pull Request (PR)`
  - How: code, from `gh pr view --json assignees,author`
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action assignee`)
- `CHK3.2`: class PR only: the reviewers include the TAs and `gpsaggese`
  - Rule: `class_project/README.md`, `### Create a Pull Request (PR)`
  - How: code, from `gh pr view --json reviewRequests,reviews`
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action reviewers`)
- `CHK3.3`: every commit of the branch has a valid author email
  - How: code, on `git log --format=%ae <BASE>..HEAD`
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action commit_emails`)
  - Impl: exists: `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_author()`): the same rule, but on `git config user.email` of the
    committer and not on the commits of the branch

## CHK4: PR Scope

- `CHK4.1`: class PR only: every path touched by the PR, deleted ones included, is
  under `<PROJECT_PATH>`
  - E.g., a MSML610 PR with files in `class_project/data605/` fails
  - E.g., a wrong term or year fails
  - E.g., `README.md` at the repo root fails
  - How: code
  - Impl: planned: `class_project/check_project_dir.py`
- `CHK4.2`: class PR only: `<PROJECT_DIR>` is equal to the head branch name, or to
  the head branch name without the `_<N>` suffix
  - How: code
  - Impl: planned: `class_project/check_project_dir.py`

## CHK5: PR Status

- `CHK5.1`: the PR is not a draft (`isDraft` is false)
  - How: code, from `gh pr view --json isDraft`
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action not_draft`)
- `CHK5.2`: the PR has no conflict with its base branch (`mergeable`)
  - How: code, from `gh pr view --json mergeable`
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action mergeable`)
- `CHK5.3`: the GitHub CI checks of the PR pass (`statusCheckRollup`)
  - How: code, from `gh pr view --json statusCheckRollup`
  - Impl: planned: `helpers_root/dev_scripts_helpers/github/gh_check_pr.py`
    (`--action ci_passes`)
  - Related: `helpers_root/.claude/skills/github.get_pr_to_pass_ci_tests/SKILL.md`
    fixes the failures, an `agent` job that is not part of the check

## CHK6: PR Content

- Input: the PR body, the issue, and the diff, fetched by a script
- Needs a judgment on meaning, so no rule can be written
- `CHK6.1`: the PR body describes what the diff does, with no claim that the diff
  does not support
  - How: agent
  - Impl: planned: prompt in
    `helpers_root/.claude/skills/github.cosmetic_check_PR/SKILL.md`, step CHK6
- `CHK6.2`: the diff does what the linked issue asks, and nothing is missing
  - How: agent
  - Impl: planned: prompt in
    `helpers_root/.claude/skills/github.cosmetic_check_PR/SKILL.md`, step CHK6
- `CHK6.3`: the PR is one logical change, with no unrelated files or edits
  - How: agent
  - Impl: planned: prompt in
    `helpers_root/.claude/skills/github.cosmetic_check_PR/SKILL.md`, step CHK6
  - Related: `helpers_root/.claude/skills/github.describe_pr_for_review/SKILL.md`
    scores the complexity and the quality of a PR, with no pass or fail

# Code Checks

## CHK7: File Size and Binary Files

- `CHK7.1`: no file is larger than 512KB (524288 bytes), notebooks included
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action file_size`)
  - Impl: exists: `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_file_size()`): same limit, but it skips `.ipynb` files
  - Impl: exists: `helpers_root/linters/amp_check_file_size.py`: default limit is
    500KB
- `CHK7.2`: no binary file is checked in
  - A NUL byte in the first 8KB
  - A binary extension, e.g., `png`, `pdf`, `pkl`, `parquet`, `zip`
  - The name `.DS_Store`
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action binary_files`)

## CHK8: Junk and Secrets

- `CHK8.1`: no junk file: `tmp.*`, `*.log`, `__pycache__/`, `.ipynb_checkpoints/`,
  `.env`
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action junk_files`)
  - Impl: exists: `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_tmp_log_files()`): only `tmp.*` and `*.log`
- `CHK8.2`: no change of a submodule pointer (mode `160000`, e.g., `helpers_root`)
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action submodule_pointer`)
- `CHK8.3`: no key or token in the code or in the commits, scanned with `gitleaks`
  and the rules `helpers_root/dev_scripts_helpers/git/gitleaks/gitleaks-rules.toml`
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action gitleaks`)
  - Impl: exists: `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_gitleaks()`): scans the staged changes in Docker
  - Fallback: `gitleaks` is missing, so the result is `unknown`, and an `agent` may
    read the diff for secrets

## CHK9: Code Validity

- `CHK9.1`: no merge conflict marker (`<<<<<<< `, `||||||| `, `>>>>>>> `, or a line
  equal to `=======`) in a text file
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action merge_conflict_markers`)
  - Impl: exists: `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_merge_conflict_markers()`)
  - Impl: exists: `helpers_root/linters/amp_check_merge_conflict.py`
- `CHK9.2`: every `.py` file compiles, with no `__pycache__/` written
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action python_compile`)
  - Impl: exists: `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_python_compile()`): writes `__pycache__/` in the tree
- `CHK9.3`: `ruff check` reports nothing on the `.py` files, read-only
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action ruff_check`)
  - Impl: exists: `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_ruff_format()`): runs `ruff check --fix`, which rewrites the files
- `CHK9.4`: `ruff format --check` reports nothing on the `.py` files, read-only
  - How: code
  - Impl: planned: `helpers_root/dev_scripts_helpers/repo_checks/check_code.py`
    (`--action ruff_format`)
  - Impl: exists: `helpers_root/dev_scripts_helpers/git/git_hooks/utils.py`
    (`check_ruff_format()`): runs `ruff format`, which rewrites the files
- `CHK9.5`: the type checker `pyright` reports nothing on the `.py` files
  - How: code
  - Impl: exists: `linters2/lint.py` (`--action pyright`)

## CHK10: Style and Consistency

- Each check has a fixed rule that a linter applies, so none needs an LLM
- `CHK10.1`: file names follow the repo standard
  - How: code
  - Impl: exists: `helpers_root/linters/amp_check_filename.py`
- `CHK10.2`: a Python executable has a shebang, and a Python file with a shebang is
  executable
  - How: code
  - Impl: exists: `helpers_root/linters/amp_check_shebang.py`
- `CHK10.3`: imports follow the repo standard, i.e., `import X as <ABBREV>`
  - How: code
  - Impl: exists: `helpers_root/linters/amp_check_import.py`
- `CHK10.4`: every notebook is in sync with its paired `.py` file
  - How: code
  - Impl: exists: `helpers_root/linters/amp_processjupytext.py`: a wrapper of
    `process_jupytext.py`, not checked to be read-only
  - Impl: exists: `linters2/lint.py` (`--action sync_jupytext`): same caveat
- `CHK10.5`: every `TODO` has the standard format `TODO(<ASSIGNEE>): <TASK>`
  - How: code
  - Impl: exists: `helpers_root/linters/amp_warn_incorrectly_formatted_todo.py`
- `CHK10.6`: markdown files have a valid TOC and headers that start at level 1 and do
  not skip a level
  - How: code
  - Impl: exists: `helpers_root/linters/amp_check_md_toc_headers.py`
  - Impl: exists: `helpers_root/linters/amp_lint_md.py`: a wrapper of
    `lint_text.py`, not checked to be read-only
- `CHK10.7`: every URL in a text file is reachable
  - How: code
  - Impl: exists: `helpers_root/dev_scripts_helpers/documentation/check_links.py`

## CHK11: Conventions by File Type

- The rules are prose in the rule files, so an `agent` reads the file and the rule
- The `agent` skips what `CHK9` and `CHK10` already check
- Impl for all of them: planned: prompt in
  `helpers_root/.claude/skills/github.cosmetic_check_PR/SKILL.md`, step CHK11
  - Related: `linters2/cc_lint.py` runs Claude Code with the rules of the file type,
    but it adds `TODO`s to the files, so it does not fit a read-only worktree
- `CHK11.1`: `.py` files follow `.claude/skills/coding.rules.md`
  - How: agent
- `CHK11.2`: `test_*.py` files follow `.claude/skills/testing.rules.md`
  - How: agent
- `CHK11.3`: notebooks follow `.claude/skills/notebook.rules.md`
  - How: agent
- `CHK11.4`: `.md` files follow `.claude/skills/markdown.rules.md` and
  `.claude/skills/text.rules.md`
  - How: agent
- `CHK11.5`: `.sh` files follow `.claude/skills/bash.rules.md`
  - How: agent
- `CHK11.6`: Python CLI scripts follow `.claude/skills/script.rules.md`
  - How: agent
- `CHK11.7`: class project only: the tutorial follows
  `.claude/skills/tutorial_in_60_mins.rules.md`
  - How: agent

## CHK12: Class Project Layout

- Run on the project dir, i.e., `--dir <WORKTREE>/<PROJECT_PATH>` for a PR
- `CHK12.1`: `Dockerfile` and `requirements.txt` are equal to the ones of
  `class_project/project_template`, and the `docker_*.sh` scripts are present
  - How: code
  - Impl: planned: `class_project/check_project_layout.py`
  - Impl: exists: `class_project/create_project.py` (`_compare_docker_files()`):
    private, so it needs a public wrapper `compare_docker_files()`
- `CHK12.2`: the file `<NAME>_utils.py` exists
  - How: code
  - Impl: planned: `class_project/check_project_layout.py`
- `CHK12.3`: the notebooks `<NAME>.API.ipynb` and `<NAME>.example.ipynb` exist, each
  with its paired `.py` file
  - How: code
  - Impl: planned: `class_project/check_project_layout.py`
- `CHK12.4`: the file `README.md` exists
  - How: code
  - Impl: planned: `class_project/check_project_layout.py`
- `CHK12.5`: the file `test/test_<NAME>_utils.py` exists
  - How: code
  - Impl: planned: `class_project/check_project_layout.py`

## CHK13: Tests

- These checks run code of the PR, so the cosmetic review does not run them
- `CHK13.1`: the local unit tests of the changed code pass
  - How: code, runs `pytest` in Docker and reads the exit code
  - Impl: n/a
  - Related: `helpers_root/.claude/skills/github.get_pr_to_pass_local_tests/SKILL.md`
    fixes the failures, an `agent` job that is not part of the check

## Groups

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
