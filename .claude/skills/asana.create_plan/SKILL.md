---
description: Turn a query into a plan of Asana changes for asana.apply_tasks
model: sonnet
argument-hint: "<QUERY>|<FILE> [--project <PROJECT>]..."
---

# Goal

- Turn a request in free text into a plan of Asana changes, e.g.,
  - Create the tasks to launch a feature
  - Move the open tasks of a person to a new due date
  - Break a task into sub-tasks
- Write only the plan: this skill never writes to Asana
  - The user reviews the plan, then runs `/asana.apply_tasks <PLAN_FILE>`

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Arguments

- `<QUERY>`: what the user wants to create or change in Asana
  - If it is missing, ask the user
- `<FILE>`: file that holds the query or its source material, e.g., meeting
  notes
- `--project <PROJECT>`: URL or name of a project, repeated for two or more
  - Default: the projects that the query names, else the default projects in
    `my_info.md` `## Project to Asana Board Mapping`

# Rules

- Read `.claude/skills/asana.rules.md` before the first step, at every run
  - If the file does not exist, stop and tell the user
- Each step names the sections of that file to follow
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`
- The query overrides the defaults of the rules only for what it names, e.g., it
  can ask to rename or reassign a task, or to move a late due date forward
  - State the query as the reason of such a change
- Do not add work that the query and its sources do not ask for
  - A step that seems missing goes under `Needs Decision`

# Workflow

## Parse the Query

- List the requests of the query, one per action
- For each request, record:
  - The action: create, change, or comment
  - The tasks that it selects, e.g., by name, assignee, status, or due date
  - The values that it gives, e.g., a date, an assignee, a section
- Read each document or file that the query links, in read-only mode
- Get today with `date +%F`, to resolve relative dates, e.g., "next Friday"

## Resolve the Projects

- Read `my_info.md`, as in `.claude/skills/asana.rules.md`
  `# Repository Settings`
- Read the mapping file, as in `## Project to Asana Board Mapping`
- Load the Asana tools with `ToolSearch` if their schemas are not available
- Call `get_project` with the sections and the custom fields, before any other
  call on a project
  - Record the sections, the members, and the option names of the `LeadStatus`
    and `Status` fields
  - If the call fails, report the error and skip the project
- If the project of a new task is not clear, ask the user

## Read the Board

- List the tasks and the sub-tasks of each project with `get_tasks`
  - Request the fields of `.claude/skills/asana.rules.md` `## Task Fields`
  - Follow the pagination until all the tasks are read
- Read the comments with `get_task_stories` of the tasks that the query selects

## Prepare the Changes

- Change a task that exists, instead of creating a similar one
  - Before each new task, run `search_tasks` on its topic
- For a new task, follow `.claude/skills/asana.rules.md`:
  - `## Create a New Task`, `## Sub-tasks`, `## Task Name of a Person`, and
    `## Lead Task`
  - `# Task Types`, `# Work Status`, and `# Lead Status`
  - `## Time to Execute` and `## TODO Comment`
- For a change to a task that exists:
  - For the name of a lead task, follow `## Lead Task Name`
  - Take `<OLD>` from the value read on the board, never from the query
  - Update the parent task and the sub-tasks, as in `## Sub-tasks`
  - Keep a late due date, as in `## Late Tasks`
  - Before a completion, follow `# Completed Tasks`
- Put a request under `Needs Decision` if:
  - It matches two or more tasks, users, sections, or options
  - A value that it needs is in no source: do not guess it
- Put a request under `Skipped` if `asana.apply_tasks` cannot execute it, with
  the next step, e.g.,
  - Delete or merge a task
  - Send an email
  - Sync the tasks with the emails: use `/asana.update_from_email`

## Write the Plan

- Create `tmp.asana.create_plan.<INPUT_REF>.md` in the current dir
  - `<INPUT_REF>` comes from `<QUERY>` or `<FILE>`, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`
  - If the file has `Status: pending approval`, ask the user before you replace
    it
- Follow the template `.claude/templates/asana_plan.template.md`, with these
  changes:
  - `<SKILL_FILE>` is `.claude/skills/asana.create_plan/SKILL.md`
  - Replace the lines `Mailboxes`, `Window`, and `Emails read` with
    `**Query**: <QUERY>`
  - Omit the `**Email**` and `**Source**` lines, unless a source is known
  - In `Skipped` and `Needs Decision`, start each bullet with the task name or
    the request, and give the options to choose from
- Follow `## Plan Content`, `## Plan Format`, and `## Privacy`
  - A comment that is not a `TODO:` goes under `## Comments on Existing Tasks`,
    with its full text in `**Action**`
- Add `**Depends on**: #<N>` to an item that needs other items first
  - Then number all the items `**#<N>**`, and write an item after the ones that
    it depends on
- Print the path of the plan, and the number of items of each section
- Print one line per item to apply: `CREATE|UPDATE <TASK_NAME>: <CHANGE>`
- Print the open points of `Needs Decision`

## Next Step

- Tell the user to review the plan, then to run
  `/asana.apply_tasks tmp.asana.create_plan.<INPUT_REF>.md`
- If the user replies with choices or edits, update the plan, and move each
  decided item to the section where `asana.apply_tasks` applies it
- Do not apply the plan

# Constraints

- Make no Asana write call: `asana.apply_tasks` applies the plan
- Do not send messages or edit documents
- Never plan the deletion of a task or a comment
- Never guess an assignee, a reviewer, a company, or a deadline
- Do not `git add` or commit the plan, as in `.claude/skills/asana.rules.md`
  `## Privacy`

# Examples

- **Bad** (the plan has a vague action that `asana.apply_tasks` cannot execute)
  ```markdown
  - [ ] Reschedule the tasks of Jane Doe
  ```
- **Good** (one item per task, with the link and the old and new values)
  ```markdown
  - [ ] Draft the report
    - <TASK_URL>
    - due 2026-12-15 -> 2026-12-22, since the query moves the tasks of Jane Doe by
      one week
  ```

# Verification

- [ ] The plan is in `tmp.asana.create_plan.<INPUT_REF>.md` in the current dir, and
      has the line `Generated by .claude/skills/asana.create_plan/SKILL.md`
- [ ] No Asana write call happened
- [ ] Each request of the query has an item to apply, under `Skipped`, or under
      `Needs Decision`
- [ ] Every item that changes a task has its Asana link and the old value
- [ ] No new task duplicates a task of the board
- [ ] The checks of `.claude/skills/asana.rules.md` `# Checks` pass
