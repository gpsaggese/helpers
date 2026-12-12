---
description: Read the emails since the last update and write a plan to update the Asana tasks
model: sonnet
argument-hint: "[<PROJECTS>...] [--since <DATE>] [--email <EMAIL>] [--intro] [--emails_only]"
---

# Goal

- Read the emails of the mailboxes, and write a plan that brings the Asana tasks up
  to date:
  - Copy each new email into the comments of the matching task
  - Create a task for each activity that no task tracks
  - Update the status, the due date, and the `TODO:` comment of the open tasks
  - Check that each completed task has all its sub-tasks completed
- Write only the plan: this skill never writes to Asana
  - The user reviews the plan, then runs `/asana.apply_tasks <PLAN_FILE>`

# Arguments

- `<PROJECTS>`: names or Asana URLs of the projects to process
  - Default: the default projects in `prompts/config.md`
    `## Project to Asana Board Mapping`
  - A project URL needs no entry in the mapping file
- `--since <DATE>`: first day of the project sweep, in the format `YYYY-MM-DD`
  - Follow `.claude/skills/asana.rules.md` `## Email Window`
  - Default: 7 days before today, or no limit with `--intro`
- `--email <EMAIL>`: track one email, as in `# Mode: One Email`
  - One of: Gmail link, message ID, thread ID, subject, sender, name of the lead
  - If it is missing, or it matches two or more topics, ask the user
- `--intro`: track the leads of the intro emails, as in `# Mode: Intro Emails`
- `--emails_only`: do not refresh the tasks that have no new email, as in
  `## Refresh the Open Tasks`
- Use at most one of `--email` and `--intro`

# Rules

- Read `.claude/skills/asana.rules.md` before the first step, at every run
  - If the file does not exist, stop and tell the user
- Each step names the sections of that file to follow
- If this file and the rules disagree, follow the rules
- Follow the template `.claude/templates/asana_plan.template.md`
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`

# Mode: One Email

- Use `--email` to create or update the task of one lead or topic
- `## Select the Emails` becomes:
  - Find `<EMAIL>` and read its whole thread
  - Search for the other threads with the same lead and topic, as in
    `## Search for a Contact`
- The project is the one in `<PROJECTS>`, else the one found with
  `## Project Signals`
  - If two or more projects fit, list the email under `Needs Decision`
- `## Refresh the Open Tasks` runs only on the tasks of the plan
- `<INPUT_REF>` comes from `<EMAIL>`

# Mode: Intro Emails

- Use `--intro` to create or update the tasks of the leads, as in
  `.claude/skills/asana.rules.md` `## Lead Task`
- `## Select the Emails` becomes:
  - Search each mailbox, including the sent mail, with each of these words:
    `intro`, `introduction`, `introduce`, `meet`, `connecting you`
  - Follow the pagination until all the results are read
  - Read each candidate thread, and keep it only if it is an intro email
  - For each lead, record the name, the email address, the affiliation, and the
    introducer
  - Search each mailbox for the other threads with the address of the lead, to
    find the follow-ups that started a new thread
- `## Match Emails to Tasks` gives one task per lead, as in `## Lead Task`
- `## Refresh the Open Tasks` runs only on the tasks of the plan
- `<INPUT_REF>` comes from the project

# Workflow

## Resolve the Projects

- Read the mapping file, as in `.claude/skills/asana.rules.md`
  `## Project to Asana Board Mapping`
- For each project:
  - Take `<PROJECT_GID>` from its Asana board link, or from its URL
  - Collect the signals and the people, as in `## Project Signals`
  - If it has no Asana board link, report it and skip the project
- Call `get_project` for each project, before any read or write of its tasks
  - Record the name, the permalink, the members, and whether it has the
    `LeadStatus` and `Status` fields
  - If the call fails, report the error and skip the project
  - Do not use the `workspaces` list of `get_me` as a check

## Verify the Access

- Load the Superhuman Mail tools with `ToolSearch` if their schemas are not
  available
- Follow `## Mailboxes` and `## Read-Only Access`
- If a check fails, stop and tell the user

## Select the Emails

- Search each mailbox for each project, as in `## Email Window`
  - By the emails of the people, the project name, and the project signals
  - Follow `## Search for a Contact` and `## Large Results`
- Read the candidate threads with `get_thread`
- For each message, record:
  - Message ID, thread ID, mailbox, date
  - From, To, Cc
  - Subject, body, attachment names
- Drop the messages that are not relevant, as in `## Relevance`
- If one message matches several projects, mark it `Decide`

## Read the Asana State

- For each project, list the tasks and the sub-tasks with `get_tasks` and
  `project=<PROJECT_GID>`
  - Request
    `name,notes,assignee.name,due_on,completed,custom_fields,num_subtasks,permalink_url`
  - Include the recently completed tasks with `completed_since`
  - Follow the pagination token until all the tasks are read
- For the tasks that match an email, or that track a contact, read the comments with
  `get_task_stories`, `task_ids`, and `resource_subtype=comment_added`
  - Mark the messages that are already copied as `Skip`, as in `## Already Copied`

## Match Emails to Tasks

- Give each remaining message one outcome, as in `# Matching Emails to Tasks`
- Before a `New task` outcome, call `search_tasks` with `projects_any=<PROJECT_GID>`
  and `text`
  - If a similar task exists, change the outcome to `Comment` on that task
- For a new task:
  - Follow `## Create a New Task`, `## Sub-tasks`, and `## Task Name of a Person`
  - Set the status, the due date, and the `TODO:` comment as in `# Lead Status`
- A change to an existing task that an email states is a suggestion
  - Put it under `Suggested Field Changes`, as in `## Changes to Existing Tasks`

## Refresh the Open Tasks

- With `--emails_only`, skip this step
- With `--email` or `--intro`, run it only on the tasks of the plan
- Process the open tasks and sub-tasks in this order of `LeadStatus`, then by
  earliest due date:
  - `03.In_conversation`
  - `05.Meeting_being_arranged`
  - `01.Not_contacted`
  - `02.Outreach_started`
  - `04.Awaiting_reply`
  - `06.Meeting_confirmed`
  - `07.Keeping_in_touch`
  - Any other status, or no status
- Check a `08.Not_pursuing` task only for new messages, as in
  `.claude/skills/asana.rules.md` `## Not Pursuing`
- For each task:
  - Read the notes and the comments, including the `TODO:` comments
  - Find the contacts, the topic, and the Gmail threads
  - If the task tracks no email contact, put it under `Skipped`
  - If the contact is unclear, put it under `Needs Decision`: do not guess
  - Search the sent and the received mail for the contact and the topic, with no
    start date, as in `## Email Window`
  - A draft in `list_drafts`, or a scheduled email, is not sent
  - Give each new message the outcome of `## Match Emails to Tasks`, but create no
    task for a message that `## Select the Emails` did not select: list it under
    `Needs Decision`
- Prepare the changes:
  - Status, due date, and `TODO:` comment, as in `# Lead Status` with all its
    sections
    - Apply them also to a task with no new email, since dates and meetings change
    - Include the parent tasks
  - Due date of an open sub-task without a date, as in `## Sub-tasks`
    - Apply it also to the tasks under `Skipped`
  - If the notes say that a draft is not sent, and it was sent, propose to fix that
    line
  - Do not complete a task: if it looks done, put it under `Needs Decision`
- Check the completed tasks, as in `# Completed Tasks`
  - Check every completed task and sub-task of each project, also the old ones

## Write the Plan

- Create `asana.update_from_email.<INPUT_REF>.md` in the current directory
  - `<INPUT_REF>` comes from `<PROJECTS>`, `<EMAIL>`, or the project, as in
    `.claude/skills/skill.rules.md` `### Name the Output File`
  - Without an input, the name is `asana.update_from_email.md`
  - Create it before any other output, and follow `## Plan Content`
- Follow the template
  - `<SKILL_FILE>` is `.claude/skills/asana.update_from_email/SKILL.md`
  - Add one H1 section per project
  - In each `**Email**` line, write the mailbox, and the message ID
    `message <MESSAGE_ID>`, so that `asana.apply_tasks` can copy the email
  - Keep the order of the tasks of `## Refresh the Open Tasks`
  - For each task with a change, show:
    - The emails to copy: mailbox, date, sender, subject
    - Status and due date: old value -> new value, with the reason
    - The text of the `TODO:` comment
  - Put each `Decide` message under `Needs Decision`
- Follow `## Plan Format` and `## Privacy`
- Print the path of the plan and, for each project:
  - Comments to add
  - Tasks to create
  - Suggested field changes
  - Skipped messages
  - Messages that need a decision
  - Open tasks checked, changed, and not changed
  - Completed tasks checked, and with open sub-tasks

## Next Step

- Tell the user to review and edit the plan, then to run
  `/asana.apply_tasks <PLAN_FILE>`
- Do not apply the plan

# Constraints

- Make no Asana write call: `asana.apply_tasks` is the only skill that writes
- Use the mailboxes and the calendars in read-only mode
- Send no email and create no draft
- Never hard-code Asana project IDs: read them from the mapping file or the URL
- Change an existing task only as in `.claude/skills/asana.rules.md`
  `## Changes to Existing Tasks` and `# Lead Status`
- Do not copy an email that has no link to a project
- Do not commit the plan, as in `.claude/skills/asana.rules.md` `## Privacy`

# Examples

- **Bad** (the plan summarizes the email, and has no message ID)
  ```markdown
  - [ ] Task unit draft
    - <TASK_URL>
    - **Email**: Jane says the draft is late
  ```
- **Good** (the plan names the message, and `asana.apply_tasks` copies it verbatim)
  ```markdown
  - [ ] Task unit draft
    - <TASK_URL>
    - **Email**: <MAILBOX>, 2026-11-10, Jane Doe, "Task unit draft" (thread
      `<THREAD_ID>`, message `<MESSAGE_ID>`)
    - **Action**: copy the email as a comment
  ```
- **Bad** (a new task duplicates an existing one)
  - Plan: create "Write task unit definition" while the task "Task unit draft" exists
- **Good** (a comment on the existing task)
  - Plan: add the email as a comment on "Task unit draft"

# Verification

- [ ] The plan is in `asana.update_from_email.<INPUT_REF>.md` in the current dir, and
      has the line `Generated by .claude/skills/asana.update_from_email/SKILL.md`
- [ ] No Asana write call happened
- [ ] Every task to update in the plan has an Asana link
- [ ] Every `**Email**` line has the mailbox and the message ID
- [ ] Every open task is in the plan, or counted as not changed (not with
      `--emails_only`)
- [ ] Every open sub-task of a completed task is under `Needs Decision`
- [ ] Every open sub-task without a date has a due date change in the plan
- [ ] No existing task changes name, assignee, due date, or status except as the
      rules say
- [ ] The checks of `.claude/skills/asana.rules.md` `# Checks` pass
