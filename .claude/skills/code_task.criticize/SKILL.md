---
description: Review a plan or GitHub issue for a `code_task` before execution
model: haiku
argument-hint: "<FILE>|<GITHUB_ISSUE_NUM>"
---

# Goal

- The user passes a file `<FILE>` (e.g., `05-tasks.v0.1.md`) or a GitHub issue
  number `<GITHUB_ISSUE_NUM>`
- Read the content carefully. Make sure the problem and the solution are clear
  and complete

# Workflow

## Read Context

- Read the plan (file or GitHub issue)
- Analyze the problem and the solution

## Check the Versions

- If `<FILE>` is `04-plan.md` or a task file `05-tasks.v<X.Y>.md`, check that each
  version:
  - Has one sentence that says what it achieves
  - Has at most 10 PRs
- Follow `.claude/skills/sw_project.rules.md` section "Define Each Version"
- Report each version that fails a check, and propose how to split it

## Create a Plan, If Needed

- Identify the repos the change affects. This decides whether a PR spans
  multiple repos
  - Update the `### Repo` checklist of the plan,
    following `.claude/skills/code_task.rules.md` section "Multi-Repo Issues,
    Branches, and PRs"
  - If more than one repo is checked, each `PR<NUM>` line in `### Solution` must name
    its target repo. An unlabeled `PR<NUM>` in a multi-repo task is an unclear
    plan (see "Ask for Clarification Before Executing an Unclear Plan" in
    `.claude/skills/code_task.rules.md`)
  - Do not add or edit a `## Companion PRs` section. Once PRs exist,
    `git_create_issue_and_branch.py` generates it, per
    `.claude/skills/code_task.rules.md` "Multi-Repo Issues, Branches, and PRs"

- If the task is not perfectly clear, follow `.claude/skills/code_task.rules.md`
  section "Ask for Clarification Before Executing an Unclear Plan"

## Output Results

- Follow `.claude/skills/code_task.rules.md`
- Write the output to `code_task.criticize.<INPUT_REF>.md` in the current dir, in
  the format `.claude/templates/code_task.template.md`
  - `<INPUT_REF>` comes from `<FILE>`, or is `Issue<GITHUB_ISSUE_NUM>`, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`

# Conventions

- Follow `.claude/skills/coding.rules.md` when writing code
- Follow `.claude/skills/testing.rules.md` when writing testing code

# Verification

- [ ] The output file is `code_task.criticize.<INPUT_REF>.md` in the current dir
- [ ] The problem statement is clear and unambiguous
- [ ] The proposed solution is clear and unambiguous
- [ ] For a project plan or task file, each version has one sentence and at most
      10 PRs, or the output reports it
- [ ] Any needed clarification was requested before the task moves to execution
