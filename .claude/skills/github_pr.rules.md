This document contains the rules to follow when working with branches and Pull
Requests

- Follow also `.claude/skills/github.rules.md`, e.g., for
  `## Safe Use of the GitHub CLI`

# Branches and Pull Requests

## Name Branches After the Issue

- Name a branch `<Repo>Task<NUM>_<Description>`, where `<NUM>` is the issue number
  - **Good**: `UmdTask640_Noesis_PR_S4_spec`
  - **Good**: `HelpersTask1273_Get_Mac_tests_to_pass`
- Add a `_<N>` suffix for the next branch of the same issue
  (`HelpersTask1273_Get_Mac_tests_to_pass_4`)
- Skills find the issue of a branch from the `Task<NUM>` token, so keep it intact
  - See `## Find the Issue of a PR`
- Write the issue number in the branch name, the commits, and the PR

## Name PRs After the Issue

- Derive the PR title from the corresponding issue:
  `<Prefix><NUM>_<Issue_title>`
  - `<Prefix>` is the issue prefix of the repo, see
    `.claude/skills/github.rules.md` `## Resolve the Repo Arguments`
- Get the name from inside the repo of the issue
  ```bash
  > invoke gh_issue_title -i <NUM>
  ```
- Add a `_<N>` suffix for the next PR of the same issue
- Name the branch in the same way, see `## Name Branches After the Issue`
  - **Bad**: `fix/issue-673`
  - **Good**: `UmdTask1018_Improve_LaTeX_flow_1`

## Write a Linux-Friendly PR Title

- Write a one-line title in the format of `## Name PRs After the Issue`
- Use only letters, digits, and `_`
  - **Bad**: `Fix tests & lint (macOS)`
  - **Good**: `HelpersTask123_Fix_tests_and_lint_on_macOS`

## Keep PRs Reviewable

- Put one component or one milestone task in each PR
- Respect the size cap in `docs/coding/all.submit_code_for_review.how_to_guide.md`
  section _"Stick to Smaller Prs"_
- Split a big PR with `/github_pr.split_branch`, following the template
  `.claude/templates/github_pr_split_plan.template.md`

## Describe the PR With the Template

- Write the PR description following the template
  `.claude/templates/github_pr_description.template.md`
- Write the plan to split a branch into PRs following the template
  `.claude/templates/github_pr_split_plan.template.md`
- Do not invent test counts or results: run the tests or ask the user

## Start a Long Description With a Summary

- Start the description with a `## Summary` section when the description is long,
  i.e., it has
  - More than ~30 lines
  - A checklist, a table, or a task list
- Use at most 5 top-level bullets, with nested bullets for the details
  - The reviewer reads the summary first, then decides where to look
- Omit `## Summary` in a short description: `## What` already summarizes it
  - **Bad** (a long description starts with the details)
    ```markdown
    ## What

    - [x] Renamed `coding.todoai_gp` to `todo.ai_gp`
    - [x] Updated `docs/tools/ai/all.ai_workflows.how_to_guide.md`
    - [x] Updated `dev_scripts_helpers/ai/README.md`
    - ...
    ```
  - **Good**
    ```markdown
    ## Summary

    - Move the `TODO(ai_gp)` skills to the `todo` topic
      - `coding.todoai_gp` -> `todo.ai_gp`
      - `coding.annotate_with_todoai` -> `todo.annotate_with_ai`
    - Update the references in the docs, the skills, and the book map

    ## What
    ...
    ```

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

# PR Metadata

## Find the Issue of a PR

- Apply this to a skill that reports the issue of a PR
- Read `closingIssuesReferences`, `body`, and `headRefName` from the PR metadata
- Find `<ISSUE_NUM>` from the first match, in this order:
  - `closingIssuesReferences`: the first entry, which gives `number`, `url`, and
    `repository`
  - The issue next to a keyword in the PR body: `Closes`, `Fixes`, `Resolves`,
    `Related to`, `Part of`, followed by `#<NUM>`, `<OWNER>/<REPO>#<NUM>`, or a
    full issue URL
    - Ignore other `#<NUM>` refs in the body, often sibling PRs in a stack
  - The `<PREFIX><NUM>` token in the head branch name, where `<PREFIX>` ends in
    `Task`
    - E.g., `UmdTask640_Noesis_PR_S4_spec` gives `UmdTask` and `640`
  - If nothing matches, the PR has no issue
- Find the repo of the issue `<ISSUE_OWNER>/<ISSUE_REPO>`:
  - From `closingIssuesReferences` or the URL, when given
  - From `<PREFIX>`, using the table in `.claude/skills/github.rules.md`
    `## Resolve the Repo Arguments`
    - The issue can sit in another repo than the PR
    - E.g., a PR of `gpsaggese/gpsaggese.github.io` on branch
      `HelpersTask1451_...` points to issue 1451 of `gpsaggese/helpers`
    - If `<PREFIX>` is not in the table (e.g., `CmampTask`), the repo is unknown
  - From the repo of the PR, for a bare `#<NUM>` in the body
- Get the issue link from GitHub, do not build it by hand:
  ```bash
  > gh issue view <ISSUE_NUM> --repo <ISSUE_OWNER>/<ISSUE_REPO> --json url,state
  ```
  - Skip the call when `closingIssuesReferences` already gives the `url`
  - Call it once per issue, even if several PRs share the issue
  - If the repo is unknown or the call fails, the issue has no link
  - **Bad** (looks up a `HelpersTask` issue in the repo of the PR)
    ```bash
    > gh issue view 1451 --repo gpsaggese/gpsaggese.github.io --json url,state
    ```
  - **Good**
    ```bash
    > gh issue view 1451 --repo gpsaggese/helpers --json url,state
    ```
