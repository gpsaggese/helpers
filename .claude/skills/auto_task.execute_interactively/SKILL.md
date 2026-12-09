---
description: Execute tasks with review, as stacked PRs or as commits in one PR
model: haiku
argument-hint: "<FILE> [--commits] [--only_plan]"
---

# Goal

- Execute an ordered list of well-specified, sequential tasks `<FILE>` by
  alternating agent execution, human review, and commit
- Create the GH issue and the first branch for `<FILE>` before the loop: one GH issue
  covers the whole list (see `.claude/skills/auto_task.rules.md`)
- Follow `.claude/skills/auto_task.rules.md` for how tasks are queued, specified,
  and named

## Input

- `<FILE>`: file with the ordered task list (e.g., `05-tasks.v0.1.md`)
- `--commits`: execute the tasks as commits in one branch and one PR, instead of one
  PR per task
- `--only_plan`: write the execution plan to a file, without executing it

## Execution Modes

- **Stacked PRs** (default): each task has its own branch `<BASE>_<ID>` (`ID` = 1,
  2, 3, ...) and its own PR, stacked on the previous one
- **Commits** (`--commits`): all the tasks share one branch `<BASE>` and one PR, with
  one commit per task
  - A `## PR<NUM>: <Title>` section of `<FILE>` is then one commit, not one PR
- Use the commits mode only when the user passes `--commits` or asks for it
- Both modes stop after each task for the user to review

# When to Use This Skill

- Follow `.claude/skills/auto_task.rules.md` section "Ask for Clarification Before
  Executing an Unclear Plan" when a task's spec is unclear or incomplete

# Conventions

- Follow `.claude/skills/auto_task.rules.md` for queue, spec, naming, and
  coding/testing conventions

# Constraints

- Create the GH issue, the branches, and the (draft) PRs for `<FILE>`: this is
  this skill's job, not the user's
- Do not commit any code change for a task: committing is the user's decision
- Do not merge any PR: merging is the user's decision

# Workflow

## Create Only the Plan (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/auto_task.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Write the plan to `auto_task.execute_interactively.<INPUT_REF>.md`,
  then stop: skip all the following sections of this workflow
  - The branches and PRs in the plan follow the mode, with or without
    `--commits`

## Confirm the Task List

- Read `<FILE>` and follow `.claude/skills/auto_task.rules.md` section "Confirm the
  Task List Before Executing" for the format and the problem/solution check
- Make sure each task is clear. Add a plan of 5 markdown bullets to each task, in a
  `### PR<NUM>: Execution Plan` section
- If the order or a dependency is unclear, follow the "Ask for Clarification Before
  Executing an Unclear Plan" section of `.claude/skills/auto_task.rules.md` before
  starting

## Create the Issue and the First Branch

- Follow `.claude/skills/auto_task.rules.md` section "One GitHub Issue Is the Unit
  of Work": one GH issue covers the whole task list in `<FILE>`
- Create the issue and branch (`<RepoPrefix>Task<IssueNum>_<Description>`) in one
  shot with `git_create_issue_and_branch.py`. Unlike `invoke gh_issue_create` and
  `invoke git_branch_create`, it also branches submodules (e.g., `helpers_root`)
  - Stacked PRs mode: pass `--suffix 1` to create the branch `<BASE>_1`

    ```bash
    > git_create_issue_and_branch.py \
        --gh_issue_title "<TITLE>" --gh_issue_body "<Description of the task list>" \
        --suffix 1 --no_create_pr
    ```

  - Commits mode: create the branch `<BASE>`

    ```bash
    > git_create_issue_and_branch.py \
        --gh_issue_title "<TITLE>" --gh_issue_body "<Description of the task list>" \
        --no_create_pr
    ```

  - Pass `--gh_issue_id <NUM>` instead of `--gh_issue_title` to reuse an issue
  - `--no_create_pr`: a PR needs a commit ahead of `master`. Open it after the first
    task's commit (see "Wait for User to Confirm")
- In stacked PRs mode, if the task list changes a submodule, follow
  `.claude/skills/auto_task.execute_with_stacked_prs/SKILL.md` sections "Pick the
  Repo That Stacks" and "Conventions" to choose which repo stacks
- `git add` (do not commit) `<FILE>` on the new branch, so its plan is tracked from
  the start, per `@.claude/task_instructions.md`

## Loop Over the Tasks

### Execute Each Task

- Execute each task following `@.claude/task_instructions.md`
- Keep `<FILE>` updated, with status and notes, per
  `.claude/skills/auto_task.rules.md` section "Track Task Status"

### Verify Each Task

- If the N-th task writes code, test it locally and in CI following:
  - `.claude/skills/github_pr.pass_ci_tests/SKILL.md`
  - `.claude/skills/github_pr.pass_local_tests/SKILL.md`

### Wait for User to Confirm

- After each task, wait for the user to confirm, validate, and review, then commit
  - Make at least one commit per task. Do not fold two tasks into one commit
  - Include the status update of `<FILE>` in the commit of the task
- Push the commit, then follow the section of the current mode below
- If a task spans several repos (see `.claude/skills/auto_task.rules.md`
  "Multi-Repo Issues, Branches, and PRs"), open a draft PR in each affected repo,
  then refresh the issue's companion PR links:

  ```bash
  > git_create_issue_and_branch.py --gh_issue_id <NUM> --submodules \
      --update_pr_links
  ```

- After the user confirms the N-th task, do the N+1 task the same way

### Stacked PRs Mode

- Open the draft PR of `<BASE>_<ID>`. Its base is `<BASE>_<ID-1>`, or `master` for
  `<BASE>_1`

  ```bash
  > gh pr create --draft --base <BASE>_<ID-1> --head <BASE>_<ID> --title "<TITLE>"
  ```

- Before task `<ID+1>`, while still checked out on `<BASE>_<ID>`, create the next
  branch:

  ```bash
  > invoke git_branch_create --issue-id <NUM> --suffix <ID+1> \
      --no-only-branch-from-master --no-create-pr
  ```

  - See `.claude/skills/auto_task.execute_with_stacked_prs/SKILL.md` section "Stack
    Each Following Branch (`_<ID>`)" for the reasons of these options
- If the user changes a branch lower in the stack, propagate the change with
  `.claude/skills/auto_task.restack/SKILL.md`
- The user merges the PRs bottom-up, as in
  `.claude/skills/auto_task.execute_with_stacked_prs/SKILL.md` section "How the Stack
  Gets Merged"

### Commits Mode

- If the branch has no PR yet (first task), open the draft PR now, since there is now
  a commit to diff against `master`
- Do the next task on the same branch: do not create new branches or PRs

# Verification

- [ ] `--only_plan` (check only this item): the only new file is
      `auto_task.execute_interactively.<INPUT_REF>.md` in the current dir, with the
      `Generated by` line, and nothing was executed
- [ ] One GH issue covers `<FILE>`, and branches are named per
      `.claude/skills/auto_task.rules.md`
- [ ] Stacked PRs mode: each task has one branch `<BASE>_<ID>` and one PR, whose base
      is the previous branch (`master` for `<BASE>_1`)
- [ ] Commits mode: there is one branch and one PR, with at least one commit per task
- [ ] Each task's status in `<FILE>` reflects its progress (`[ ]`, `[.]`, or `[x]`)
- [ ] Each processed item of the plan has its status and its notes
- [ ] Tests touched by each task pass locally and in CI before the task is marked
      done
- [ ] No task started before its spec was clarified with the user
- [ ] No commit was made without the user's confirmation
