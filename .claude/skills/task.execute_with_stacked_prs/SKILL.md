---
description: Execute a sequence of tasks as one stack of branches and PRs
model: haiku
argument-hint: "<FILE> [--only_plan]"
---

# Goal

- Execute one GitHub issue as a stack of sequential branches and PRs
  - Name each branch `<BASE>_<ID>` (`ID` = 1, 2, 3, ...)
  - Branch each one from the previous branch, so the PRs stack in review order
- Create the whole stack without stopping for review
  - The user reviews, edits, and merges each PR bottom-up later
- Follow `.claude/skills/task.rules.md` for how tasks are queued, specified,
  and named

## Input

- The user passes a task in the format
  - `<FILE>`: file with the ordered task list (e.g., `05-tasks.v0.1.md`)
  - `--only_plan`: write the execution plan to a file, without executing it

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# When to Use This Skill

- Use only when tasks favor stacked execution: complete specs, a real dependency
  chain, and a user who prefers one batch review over interruptions
- If a spec is unclear, follow `.claude/skills/task.rules.md` section "Ask for
  Clarification Before Executing an Unclear Plan". Do not build on a guess
- Resolve all doubts with the user before you start, so the stack runs uninterrupted

# Workflow

## Create Only the Plan (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/task.rules.md` section
  "Create Only a Plan with `--only_plan`"

## Confirm the Task List

- Follow `.claude/skills/task.rules.md` section "Confirm the Task List Before
  Executing". Each ordered task is one branch
- Keep the stack linear: branch `<ID+1>` from `<ID>`, in plan order
- A task can depend on an earlier task and not on the one just before it (e.g.,
  `PR3` and `PR4` both depend only on `PR2`)
  - Stack it on the task just before it (`PR4` on `PR3`). Do not ask
  - Do not fork a sibling branch: sibling tasks often edit the same files and
    conflict at merge time
- If the order or a dependency is unclear, ask before starting. A wrong dependency
  means rebasing the whole stack above it

## Pick the Repo That Stacks

- If the outer repo has changes, the outer repo stacks
  - See "Conventions" when a submodule also has changes
- If all the changes are in a submodule (e.g., `helpers_root`), the submodule
  stacks. Do not ask
  - File the issue in the outer repo tracker
  - The outer repo gets only the issue and a `<BASE>_1` branch, with no PR:

    ```bash
    > git_create_issue_and_branch.py \
        --gh_issue_title "<TITLE>" --gh_issue_body "<Description of entire stack>" \
        --suffix 1 --no_create_pr
    ```

  - Create `<BASE>_1` to `<BASE>_<N>` and their PRs in the submodule repo
  - Create those branches by hand with `git`, since the tool does not stack
    submodule branches:

    ```bash
    > cd helpers_root
    # Create the first branch from `master`.
    > git fetch origin
    > git checkout -b <BASE>_1 origin/master
    # Create each following branch while on `<BASE>_<ID-1>`.
    > git checkout -b <BASE>_<ID>
    # After the commits of task `<ID>`, push and open the PR.
    # The base of the `<BASE>_1` PR is `master`.
    > git push -u origin <BASE>_<ID>
    > gh pr create --base <BASE>_<ID-1> --head <BASE>_<ID> --title "<TITLE>"
    ```

## Create the Issue and the First Branch (`_1`)

- Follow `.claude/skills/task.rules.md` section "One GitHub Issue Is the Unit
  of Work": one issue covers the whole stack
- For a stack in a submodule, use the commands in "Pick the Repo That Stacks"
  instead of the commands in this section and the next one
- Create the issue and the first branch / PR `<BASE>_1`

  ```bash
  > git_create_issue_and_branch.py \
      --gh_issue_title "<TITLE>" --gh_issue_body "<Description of entire stack>" \
      --suffix 1
  ```

- The description of the entire task is
- Commit the file passed by the user (e.g., `05-tasks.v0.1.md`)
- Implement task 1, run its tests, commit, push

## Stack Each Following Branch (`_<ID>`)

- For `ID` from 2 to `N`, while still checked out on `<BASE>_<ID-1>`:
  - Derive `<BASE>_<ID>` from the issue, not from the current branch name. Branch
    it from `<BASE>_<ID-1>`, not from `master`:

    ```bash
    > invoke git_branch_create --issue-id <NUM> --suffix <ID> \
        --no-only-branch-from-master --no-create-pr
    ```

    - Do not use `invoke git_branch_next_name`. It appends `_1`, `_2`, ... to the
      current branch, so from `<BASE>_<ID-1>` it gives `<BASE>_<ID-1>_1`
    - Pass `--no-only-branch-from-master`. The default `only_branch_from_master`
      (`True`) branches from `origin/master`, not from the current branch
  - Implement task `<ID>`, run its tests, commit, and push
  - Open the PR against `<BASE>_<ID-1>`, not `master`:

    ```bash
    > gh pr create --base <BASE>_<ID-1> --head <BASE>_<ID> --title "<TITLE>"
    ```

  - Do not stop for review. Move to `<BASE>_<ID+1>` once `<BASE>_<ID>`'s tests pass

## Link the PRs into a GitHub Stack

- Once all the PRs are open, turn the chain into a GitHub stacked PR
  - This is what GitHub shows as "Can Stack" on the PR checks page
  - Run it from the repo that holds the PRs (`helpers_root` for a submodule stack)
  - List the branches bottom to top, from `<BASE>_1` to `<BASE>_<N>`:

    ```bash
    > gh stack link <BASE>_1 <BASE>_2 ... <BASE>_<N>
    ```

  - The command uses the existing PRs and does not need `gh stack init` or any
    local state, so it works with the branches made by `git_branch_create`
  - Do not pass `--open`: it marks the PRs ready for review
  - Re-running it is safe: it adds missing PRs and never removes one. To append a
    PR to an existing stack, pass its stack number first:
    `gh stack link <STACK> <BASE>_<N+1>`
- Do not replace `gh pr create` with `gh stack submit`: it needs `gh stack init`
  and `gh stack add` instead of `git_branch_create`, which breaks the naming rules
- If `gh stack` is missing, run `gh extension install github/gh-stack`. If linking
  fails, report it and keep the plain PR chain: it still works

## Keep the Plan Updated

- Keep `<FILE>` updated, with status and notes, per
  `.claude/skills/task.rules.md` section "Track Task Status"
- Mark a task `[x]` once its tests pass and its PR is open
- Commit the update of `<FILE>` on the branch of the task

## Report the Stack

- Confirm each PR's base with `gh pr view <BASE>_<ID> --json baseRefName`
- Confirm the stack with `gh stack view` or the stack panel on the first PR
- Report one ordered list to the user: branch, PR link, and base branch, for every
  `ID`

# How the Stack Gets Merged

- This is the user's process. It is documented so a later run can resume a stack
- The user reviews, edits, and merges PRs bottom-up, one at a time
- After `<BASE>_<ID-1>`'s PR merges into `master`:
  - Retarget `<BASE>_<ID>`'s PR to `master`, if GitHub did not do it when the merged
    branch was deleted: `gh pr edit <BASE>_<ID> --base master`
  - Sync `<BASE>_<ID>` with the updated `master`, resolve any conflicts, then commit
    and push:

    ```bash
    > invoke git_merge_master
    ```

    - This is a merge, not a rebase. After a squash merge, expect a conflict even on
      identical content: Git cannot tell the squashed commit from the originals
  - Repeat for `<BASE>_<ID+1>` once `<BASE>_<ID>`'s PR merges
- Never force-push a branch whose PR has unresolved review comments without telling
  the user first

# Conventions

- Follow `.claude/skills/task.rules.md` for queue, spec, naming, and coding and
  testing conventions
- If a task needs splitting mid-run, use `.claude/templates/task.template.md`
- If the issue changes both the outer repo and a submodule (see
  `.claude/skills/task.rules.md` "Multi-Repo Issues, Branches, and PRs"), only
  the outer repo stacks
  - The submodule gets one companion branch and PR, since
    `invoke git_branch_create --suffix` does not fan out to submodules
  - Pass `--submodules` with `--suffix 1` on the first
    `git_create_issue_and_branch.py` call, then refresh the companion PR links after
    the stack is built:

    ```bash
    > git_create_issue_and_branch.py --gh_issue_id <NUM> --submodules \
        --update_pr_links
    ```

# Constraints

- Follow `.claude/skills/task.rules.md` sections "The User Owns Commit and
  Merge Decisions" and "One GitHub Issue Is the Unit of Work"
- Do not start the next task before the current task's tests pass. An untested task
  compounds into everything stacked on it
- Do not squash or reorder commits across tasks unless asked
- Keep one task per branch and one PR per task. Do not fold queued tasks together
- One GH issue covers the whole stack. Do not open an issue per branch
- Do not add a `Generated with [Claude Code]` line to a PR description

# Verification

- [ ] Every branch is named `<BASE>_<ID>`, with `ID` rising by 1 from `<BASE>_1`
- [ ] The stack is in the repo that has the changes: for submodule-only changes, the
  outer repo has no PR
- [ ] Each branch's merge base is the previous branch, and `<BASE>_1`'s is `master`
- [ ] Each PR's base is its parent branch, and `<BASE>_1`'s PR base is `master`
- [ ] The PRs are linked as one GitHub stack (`gh stack link`), not only as a
  base-branch chain
- [ ] Every branch and PR sits under the one GH issue created with `<BASE>_1`
- [ ] Each task's tests passed before its branch was pushed
- [ ] Each processed item of the plan has its status and its notes
- [ ] The final report lists every branch and PR in dependency order, with links
