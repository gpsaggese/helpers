---
description: Copy project emails into Asana tasks and create tasks for activities
model: sonnet
argument-hint: "[<PROJECTS>...] [<SINCE>] [--only_plan]"
---

# Goal

- Read the emails of the mailboxes about the projects `<PROJECTS>`
- Update the Asana board of each project:
  - Copy each email into the comments of the matching task
  - Create new tasks to track the activities that the emails describe
- Write a short plan with links to the Asana tasks and get the user approval before
  any change to Asana

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill.rules.md` section "Create Only a
  Plan with `--only_plan`"
- Write the plan to `asana.update_from_gmail.<INPUT_REF>.md`, then stop without
  executing the skill
  - Run the skill through "Write the Plan", and stop before "Get Approval"

# Conventions

- Read `.claude/skills/asana.rules.md` before the first step, at every run
- Follow the template `.claude/templates/asana_plan.template.md`
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`

# Arguments

- `<PROJECTS>`: names of the projects to process
  - Default: the default projects in `prompts/config.md`
    `## Project to Asana Board Mapping`
- `<SINCE>`: first day of the email window, in the format `YYYY-MM-DD`
  - Default: 7 days before today

# Workflow

## Resolve the Projects

- Read the mapping file, as in `.claude/skills/asana.rules.md`
  `## Project to Asana Board Mapping`
- For each project in `<PROJECTS>`, find its entry in the mapping file
  - Extract `<PROJECT_GID>` from its Asana board link
  - Collect the signals and the people, as in `.claude/skills/asana.rules.md`
    `## Project Signals`
- If a project has no Asana board link, report it and skip the project
- Call `get_project` with `<PROJECT_GID>` for each project, before any read or write
  of its tasks
  - Record:
    - The name
    - The permalink
    - The members
  - If the call fails, report the error and skip the project
  - Do not use the `workspaces` list of `get_me` as a check, since the workspace can
    be missing from it

## Verify the Access

- Load the Superhuman Mail tools with `ToolSearch` if their schemas are not
  available
- Follow `.claude/skills/asana.rules.md` `## Mailboxes` and `## Read-Only Access`

## Collect the Emails

- Search each mailbox for each project, from `<SINCE>`
  - By:
    - The emails of the people
    - The project name
    - The project signals
  - Follow `.claude/skills/asana.rules.md` `## Search for a Contact` and
    `## Large Results`
- Read the candidate threads with `get_thread`
- For each message, record:
  - Message ID, thread ID, date
  - From, To, Cc
  - Subject, body, attachment names
- Drop the messages that are not relevant, following
  `.claude/skills/asana.rules.md` `## Relevance`
- If one message matches several projects, mark it `Decide`

## Read the Asana State

- For each project, list the tasks with `get_tasks` using `project=<PROJECT_GID>`
  - Request the fields `name,notes,assignee.name,due_on,completed,permalink_url`
  - Include recently completed tasks with `completed_since`
  - Follow the pagination token until all tasks are read
- For the tasks that match some email, read the comments with `get_task_stories`
  using `task_ids` and `resource_subtype=comment_added`
  - Find the markers `[gmail:<MESSAGE_ID>]`
  - Mark the messages that already have a marker as `Skip`

## Match Emails to Tasks

- Give each remaining message one outcome (`Comment`, `New task`, `Skip`, `Decide`)
  following `.claude/skills/asana.rules.md` `# Matching Emails to Tasks`
- Before a `New task` outcome, search the project for duplicates
  - Call `search_tasks` with `projects_any=<PROJECT_GID>` and `text`
  - If a similar task exists, change the outcome to `Comment` on that task
- Note any change to an existing task that an email states explicitly
  - Do not apply it: it goes to `Suggested Field Changes` in the plan

## Write the Plan

- Create `asana.update_from_gmail.<INPUT_REF>.md` in the current directory
  - `<INPUT_REF>` comes from `<PROJECTS>`, as in
    `.claude/skills/skill.rules.md` `### Name the Output File`
  - Without `<PROJECTS>`, the name is `asana.update_from_gmail.md`
  - Create it before any change to Asana
- Follow the template `.claude/templates/asana_plan.template.md`
  - `<SKILL_FILE>` is
    `.claude/skills/asana.update_from_gmail/SKILL.md`
  - Add one H1 section per project
  - Add the status and due date changes, as in `.claude/skills/asana.rules.md`
    `# Task Status`
  - Link each task to update with its Asana URL
  - Put each `Decide` message under `Needs Decision`
  - Put each suggested change under `Suggested Field Changes`
- Print the path of the plan and these counts for each project:
  - Comments to add
  - Tasks to create
  - Suggested field changes
  - Skipped messages
  - Messages that need a decision

## Get Approval

- Make no Asana write call before this step is done
- Ask the user to choose one of:
  - Approve the plan as written
  - Approve after the user edits the plan file
  - Cancel
- For each message under `Needs Decision`, ask the user to pick a task or to skip it
- If the user cancels, stop and leave the plan file in place

## Apply the Plan

- Re-read the plan file after approval and execute only the items that it still
  contains
  - Skip an item that the user deleted or left out
- Create the new tasks first with `create_tasks`
  - Set from the plan:
    - `project_id`
    - Name
    - Notes
    - Section
    - Due date
  - Set the assignee only if the plan lists one
- Add the email comments with `add_comment`, oldest message first
  - Use the comment format in `.claude/skills/asana.rules.md` `## Comment Format`
  - Use the plain `text` field and keep the body verbatim
  - If Asana rejects a comment for size, split it into consecutive comments
    - Label the parts as described in `.claude/skills/asana.rules.md`
      `## Comment Format`
- Apply a suggested field change only if the user approved it explicitly
- Before and after each write, update the plan file per
  `.claude/skills/plan.rules.md` section "Keep the Plan Updated"
  - Replace a new task name with a link to the created task
  - Set `Status` to `applied`, or to `partially applied` on any failure
- On an error:
  - Stop
  - Record it in the plan
  - Report it
  - Do not retry in a loop

## Report

- For each project, print:
  - The links to the tasks that received comments
  - The links to the new tasks
  - The messages that were skipped or not applied, with the reason
- State plainly what was not done

# Constraints

- Make no change to Asana before the user approves the plan
- Use the mailboxes and the calendars in read-only mode
- Never hard-code Asana project IDs: read them from the mapping file
- Change an existing task only as in `.claude/skills/asana.rules.md`
  `## Changes to Existing Tasks` and `# Task Status`
- Do not commit `asana.update_from_gmail.<INPUT_REF>.md`
- Do not copy an email that has no link to a project

# Examples

- **Bad** (comment is a summary and has no marker)
  ```text
  Jane says the draft is late
  ```
- **Good** (verbatim body with marker and headers)
  ```text
  [gmail:18f3a1c2d4e5b678] Email copied from Gmail
  From: <NAME> <<EMAIL>>
  To: <MAILBOX>
  Date: Tue, 10 Nov 2026 09:14:00 -0500
  Subject: Task unit draft

  Hi, I will send the draft of the task unit definition by Friday.
  ```
- **Bad** (new task duplicates an existing one)
  - Plan: create "Write task unit definition" while the task "Task unit draft" exists
- **Good** (comment on the existing task)
  - Plan: add the email as a comment on "Task unit draft"

# Verification

- [ ] `--only_plan` (check only this item): the plan is in
      `asana.update_from_gmail.<INPUT_REF>.md` in the current dir, has the `Generated
      by` line, and nothing was executed
- [ ] The output file is
      `asana.update_from_gmail.<INPUT_REF>.md` in the current dir
- [ ] The plan file exists and has the line
  `Generated by .claude/skills/asana.update_from_gmail/SKILL.md`
- [ ] Each processed item of the plan has its status and its notes
- [ ] Every task to update in the plan has an Asana link
- [ ] No Asana write call happened before the user approved the plan
- [ ] Every copied email starts with the marker `[gmail:<MESSAGE_ID>]`
- [ ] A second run adds no duplicate comments
- [ ] No existing task changed name, assignee, due date, or status without approval
- [ ] The final report lists every skipped or failed item
