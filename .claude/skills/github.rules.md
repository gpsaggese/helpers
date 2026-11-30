This document contains the rules to follow when working with GitHub issues,
projects, branches, and Pull Requests

# Issues and Projects

- Follow the rules `.claude/skills/github_project.rules.md`

# Branches and Pull Requests

## Name Branches After the Issue

- Name a branch `<Repo>Task<NUM>_<Description>`, where `<NUM>` is the issue number
  - **Good**: `UmdTask640_Noesis_PR_S4_spec`
  - **Good**: `HelpersTask1273_Get_Mac_tests_to_pass`
- Add a `_<N>` suffix for the next branch of the same issue
  (`HelpersTask1273_Get_Mac_tests_to_pass_4`)
- Skills find the issue of a branch from the `Task<NUM>` token, so keep it intact

## Write a Linux-Friendly PR Title

- Write a one-line title
- Use only letters, digits, spaces, `_`, `-`, and `:`
  - **Bad**: `Fix tests & lint (macOS)`
  - **Good**: `Fix tests and lint on macOS`

## Describe the PR With the Template

- Write the PR description following the template
  `.claude/templates/github_PR_description.template.md`
- Write the plan to split a branch into PRs following the template
  `.claude/templates/github_PR_plan.template.md`
- Do not invent test counts or results: run the tests or ask the user

## Stage Files Explicitly

- Never run `git add -A` or `git add .`: it stages untracked junk (logs, `tmp.*`
  files, `.pkl` caches)
- Stage by path and review `git status --short` before each commit
  - **Bad**
    ```bash
    > git add -A
    ```
  - **Good**
    ```bash
    > git add <FILE1> <FILE2>
    > git status --short
    ```

## Report Status on the PR

- Post the result of a local or CI run as a PR comment
  ```bash
  > gh pr comment <PR_NUM> --body "GitHub CI checks passing"
  ```

# Skill Arguments

## Resolve the PR Argument

- A skill that takes a PR accepts the argument `<PR_ARG>` in any of these forms,
  checked in this order
  - **URL**: e.g., `https://github.com/gpsaggese/gpsaggese.github.io/pull/1022`
  - **Number**: `<PR_NUM>` or `#<PR_NUM>`, a PR of the repo of the current dir
  - **Dir**: an existing dir, e.g., `.`, a sub-dir, a worktree, or a submodule dir
    like `helpers_root`; it stands for the branch checked out there
  - **PR name**: the head branch of the PR, e.g.,
    `UmdTask870_Add_Substack_tips_to_blog_to_substack_guide`
  - **No argument**: same as the dir `.`
- Resolve `<PR_ARG>` into these values
  - `<OWNER>/<REPO>`: repo of the PR
  - `<BRANCH_NAME>`: head branch of the PR
  - `<BASE_BRANCH>`: branch that the PR merges into
  - `<PR_NUM>` and `<PR_URL>`: the PR itself
- **URL or number**: read the PR
  ```bash
  > gh pr view <PR_ARG> --json number,url,headRefName,baseRefName
  ```
  - Pass a number without the `#`
- **Dir or no argument**: read the branch and its PR from inside the dir
  ```bash
  > git -C <DIR> branch --show-current
  > (cd <DIR> && gh pr view --json number,url,headRefName,baseRefName)
  ```
  - A submodule dir gives the repo and the PR of the submodule, not of the parent
  - Stop and report if the branch is `master`, `main`, or empty (detached HEAD)
- **PR name**: search the repo of the current dir, then the repos of its
  superproject and submodules
  ```bash
  > gh pr list --repo <OWNER>/<REPO> --head <PR_ARG> --state all \
      --json number,url,state,headRefName,baseRefName
  ```
  - Find the other repos with
    ```bash
    > git rev-parse --show-superproject-working-tree
    > git submodule status
    ```
  - With several matches, take the open PR; if still several, ask the user
- Get `<OWNER>/<REPO>` from `<PR_URL>`, or from inside the dir
  ```bash
  > gh repo view --json nameWithOwner -q .nameWithOwner
  ```
- If there is no PR, stop and report it, unless the skill says that it does not
  need one
  - In that case a PR name is a branch name, and `<BASE_BRANCH>` is `master`

## Get the Local Code of the PR

- Apply this to a skill that reads, runs, or changes the code of the PR
- Set `<REPO_DIR>` to the root of the Git client that has the code
  - **Dir or no argument**: the Git client containing the dir
  - **Other forms**: the clone or worktree of `<OWNER>/<REPO>` that has
    `<BRANCH_NAME>` checked out
    ```bash
    > git worktree list
    ```
- Look for the clones in the current Git client, its superproject, and its
  submodules
- If no dir has `<BRANCH_NAME>` checked out, ask the user before switching branch
  ```bash
  > (cd <REPO_DIR> && gh pr checkout <PR_NUM>)
  ```
  - For a branch without a PR, use `git checkout <BRANCH_NAME>`
- If there is no local clone of `<OWNER>/<REPO>`, ask the user for the dir
- Run every command of the skill from `<REPO_DIR>`, and write there the files
  that the skill generates
  - `git`, `gh`, the linters, and the test scripts act on the current dir
- When the skill invokes another skill that takes a PR, pass it `<REPO_DIR>`

# Safe Use of the GitHub CLI

## Propose Before Applying

- Treat every change to GitHub (rename, edit, comment, close) as visible to others
  and hard to undo
- Show the exact before / after, wait for a clear "go", then apply
  - An answer to a design question is not a "go"
  - A "do not change" given earlier stays in force until the "go"
- Apply the change with one command per item, from a reviewed script, and stop at
  the first failure

## Change Only What Was Asked

- Rename only titles when asked to rename: do not touch labels, status, body, or
  project fields
- Do not rename PRs unless the user asks for it

## Use the URLs Returned by GitHub

- Take links from the output of `gh`, do not build them by hand
  ```bash
  > gh issue view <ISSUE_NUM> --repo <OWNER>/<REPO> --json url,state
  ```

## Keep Scratch Files Out of the Repo

- Save downloaded JSON and generated scripts in the scratchpad directory, not in
  the Git client
- Keep a downloaded file in a different directory than the script that reads it
- Parse downloaded JSON with `python3 -I`, so a stray module in the current
  directory is not imported

## Name the Files Generated by a Skill

- Name a generated file `<TYPE>-<TOPIC>.<ACTION>.<EXT>` as in
  `.claude/skills/skill.rules.md` `## Generated File Naming`
  - **Good**: `plan-github.update_project.md`
