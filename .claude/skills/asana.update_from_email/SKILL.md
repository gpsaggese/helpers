---
description: Read the recent emails, plan the changes to the Asana tasks, and apply them
model: sonnet
argument-hint: "[--email_account <ACCOUNT>] [--asana_workspace <WORKSPACE>] [--since <DATE>] [--single_email <EMAIL> | --intro_emails] [--emails_only] [--only_plan] [--no_confirm]"
---

# Goal

- Read the emails of the mailboxes, and write a plan that brings the Asana tasks up
  to date:
  - Copy each new email into the comments of the matching task
  - Create a task for each activity that no task tracks
  - Update the status, the due date, and the `TODO:` comment of the open tasks
  - Check that each completed task has all its sub-tasks completed
- Then apply the plan after the user confirms, as in `## Apply the Plan`

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Write the plan of `## Write the Plan`, then stop without applying it
  - It keeps that format, so that `/asana.apply_tasks <PLAN_FILE>` can execute it
  - Put each unclear point under `Needs Decision`, and do not stop to ask

# No Confirm (`--no_confirm`)

- With `--no_confirm`, follow `.claude/skills/skill_runtime.rules.md` section
  "Skip Confirmations with `--no_confirm`"
- Apply all the tasks without asking, as in `## Apply the Plan`
- With `--only_plan`, apply nothing

# Arguments

- `--email_account <ACCOUNT>`: the mailbox to take the emails from
  - `<ACCOUNT>`: alias or address of a mailbox of `my_info.md`, e.g.,
    `gmail`, `umd`
    - `## Mail` gives the aliases
    - `## Mailboxes` gives the valid mailboxes
  - Default: `all`, i.e., all the mailboxes
  - If the account is not valid, stop and list the valid values
  - Select and copy emails only from this account
  - The search for the contact of a task still reads all the mailboxes, since the
    status depends on the last message: copy nothing from the other accounts
- `--asana_workspace <WORKSPACE>`: the Asana project (board) to process
  - `<WORKSPACE>`: name of a project of `my_info.md`
    `## Project to Asana Board Mapping`, ignoring the case, or an Asana project URL
  - Default: `all`, i.e., every project that the section names
  - If the name matches no project, stop and list the valid values
- `--since <DATE>`: first day to read, in the format `YYYY-MM-DD`
  - Default: 7 days before today
  - It limits all the actions, as in `# Time Limit`
- `--single_email <EMAIL>`: handle a single email, lead, or topic, as in
  `# Mode: Single Email`
  - One of: Gmail link, message ID, thread ID, subject, sender, name of the lead,
    topic
  - If the value is missing, or it matches two or more topics, ask the user
- `--intro_emails`: track the leads of the intro emails, as in
  `# Mode: Intro Emails`
  - It cannot be combined with `--single_email`: if both are set, stop and tell the
    user
- `--emails_only`: do not refresh the tasks that have no new email, as in
  `## Refresh the Open Tasks`
- `--only_plan`: write the plan and stop, as in `# Plan Only (`--only_plan`)`
- `--no_confirm`: apply the plan without asking, as in
  `# No Confirm (`--no_confirm`)`

# Rules

- Read `.claude/skills/asana.rules.md` before the first step, at every run
  - If the file does not exist, stop and tell the user
- Each step names the sections of that file to follow
- If this file and the rules disagree, follow the rules
- Follow the template `.claude/templates/asana_plan.template.md`
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`

# Time Limit

- `<SINCE>` limits every action, in every mode, as in
  `.claude/skills/asana.rules.md` `## Email Window`
  - Use no message dated before `<SINCE>`, also from a thread that `get_thread`
    returns in full
  - Search for the contact of a task from `<SINCE>`
  - Read the past calendar events from `<SINCE>`
  - Check only the tasks completed since `<SINCE>`
- A window with no message does not show that no message exists
  - Do not change a `LeadStatus` because a message is missing
  - Keep a due date that depends on a message before `<SINCE>`
  - Take the older history from the status and the comments of the task, e.g., a
    contact that replied never goes back to `02.Wait_1st_contact`
  - The date rules that need no message still apply, e.g.,
    `.claude/skills/asana.rules.md` `## Sub-tasks`
- If `--single_email` finds no message since `<SINCE>`, stop and suggest an earlier
  `--since`

# Mode: Single Email

- Use `--single_email` to create or update the task of one email, lead, or topic
- `## Select the Emails` becomes:
  - Find `<EMAIL>` and read its thread
  - Search for the other threads with the same lead and topic, as in
    `## Search for a Contact`
- The project is the one of `--asana_workspace`, else the one found with
  `## Project Signals`
  - If two or more projects fit, list the email under `Needs Decision`
- `## Refresh the Open Tasks` runs only on the tasks of the plan

# Mode: Intro Emails

- Use `--intro_emails` to create or update the tasks of the leads, as in
  `.claude/skills/asana.rules.md` `## Lead Task`
- `## Select the Emails` becomes:
  - Search each selected mailbox, including the sent mail, with each of these words:
    `intro`, `introduction`, `introduce`, `meet`, `connecting you`
  - Follow the pagination until all the results are read
  - Read each candidate thread, and keep it only if it is an intro email
  - For each lead, record the name, the email address, the affiliation, and the
    introducer
  - Search for the other threads with the address of the lead, to find the
    follow-ups that started a new thread
- `## Match Emails to Tasks` gives one task per lead, as in `## Lead Task`
  - The project of a new lead is the one of `--asana_workspace`, else the one found
    with `## Project Signals`
  - If no project or two or more projects fit, list the lead under `Needs Decision`
- `## Refresh the Open Tasks` runs only on the tasks of the plan

# Workflow

## Resolve the Projects

- Read the mapping file, as in `.claude/skills/asana.rules.md`
  `## Project to Asana Board Mapping`
- The projects are the one of `--asana_workspace`, or with `all` every project of
  `my_info.md` `## Project to Asana Board Mapping`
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

- Search each mailbox of `--email_account` for each project, from `<SINCE>`, as in
  `## Email Window`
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
  - Request the fields of `.claude/skills/asana.rules.md` `## Task Fields`
  - Include the tasks completed since `<SINCE>` with `completed_since`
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
- With `--single_email` or `--intro_emails`, run it only on the tasks of the plan
- Process the open tasks and sub-tasks in this order of `LeadStatus`, then by
  earliest due date:
  - `01.Not_contacted`
  - `02.Wait_1st_contact`
  - `03.In_conversation`
  - `04.Awaiting_reply`
  - `05.Meeting_being_arranged`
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
  - Search the sent and the received mail of all the mailboxes for the contact and
    the topic, from `<SINCE>`, as in `# Time Limit`
  - A draft in `list_drafts`, or a scheduled email, is not sent
  - Give each new message of `--email_account` the outcome of
    `## Match Emails to Tasks`, but create no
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
  - Check every task and sub-task of each project completed since `<SINCE>`

## Write the Plan

- Create `tmp.asana.update_from_email.<INPUT_REF>.md` in the current directory
  - `<INPUT_REF>` comes from `--single_email`, else from `--asana_workspace` if
    it is not `all`, as in `.claude/skills/skill_runtime.rules.md`
    `### Name the Output File`
  - Without an input, the name is `tmp.asana.update_from_email.md`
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

## Apply the Plan

- With `--only_plan`, skip this step: tell the user to review the plan, then to run
  `/asana.apply_tasks <PLAN_FILE>`
- Ask as in `.claude/skills/skill_runtime.rules.md` section "Ask the User"
- `## Draft`: all the tasks of the plan, one numbered line each:
  `<N>. CREATE|UPDATE <TASK_NAME>: <CHANGE>`
- If the plan has no item to apply and no open decision, stop
- Number the decisions, as in `### Number the Decisions`, and print their table in
  `## Draft`
- With `--no_confirm`, apply all the tasks without asking, and leave the decisions
  open
- Otherwise print these options in `## Questions`
  ```text
  1. go: apply all the tasks and the recommendations (recommended)
  2. go, D2 <CHOICE>, skip 5: the same, with only these changes
  3. each: confirm each task
  4. stop: apply nothing
  ```
- A reply that gives only changes (e.g., `D3 ignore`) means `go` with them
- For `go` or `each`:
  - Turn the decisions into plan items, as in `### Apply the Decisions`
  - Read `.claude/skills/asana.apply_tasks/SKILL.md`, and follow it with
    `<PLAN_FILE>`
  - For `go`, follow it as with `--no_confirm`
  - `<SINCE>` and `--email_account` also limit its search for new emails
- For `stop`, keep the plan, and tell the user how to apply it later
- Follow `.claude/skills/skill_runtime.rules.md` section "Keep the Plan Updated"

### Number the Decisions

- Give each point of `Needs Decision` an ID: `D1`, `D2`, ..., unique across the
  projects
- Give each decision one recommended solution, that can be applied as it is
  - E.g., `complete`, `keep open, due <DATE>`, `ignore`
- Write the ID and the recommendation on the line of the point in the plan
- Print a table:
  ```markdown
  | #  | Decision                      | Recommended |
  | -- | ----------------------------- | ----------- |
  | D1 | Invoice: payment is scheduled | Complete    |
  ```
- State the risk or the assumption behind a recommendation, if any, under
  `## Note`

### Apply the Decisions

- `asana.apply_tasks` does not apply `Needs Decision` and `Skipped`, so first move
  each answered decision:
  - A write goes under `Comments on Existing Tasks`, `New Tasks`, or
    `Suggested Field Changes`
  - `ignore` goes under `Skipped`, as ignored by the user
- Keep under `Needs Decision` only the points that stay open

# Constraints

- Write to Asana only in `## Apply the Plan`, through the workflow of
  `asana.apply_tasks`, after the user confirms or with `--no_confirm`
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

- [ ] The plan is in `tmp.asana.update_from_email.<INPUT_REF>.md` in the current dir, and
      has the line `Generated by .claude/skills/asana.update_from_email/SKILL.md`
- [ ] `--only_plan`: no Asana write call happened
- [ ] Without `--only_plan`: all the tasks were printed before the first Asana
      write, and the user replied or `--no_confirm` is set
- [ ] Every point of `Needs Decision` has an ID and a recommendation
- [ ] `--no_confirm`: no question was asked, and each skipped action has a reason
- [ ] Each processed item of the plan has its status and its notes
- [ ] No message dated before `<SINCE>` was copied or used
- [ ] Every copied email comes from a mailbox of `--email_account`
- [ ] Every task to update in the plan has an Asana link
- [ ] Every `**Email**` line has the mailbox and the message ID
- [ ] Every open task is in the plan, or counted as not changed (not with
      `--emails_only`)
- [ ] Every open sub-task of a completed task is under `Needs Decision`
- [ ] Every open sub-task without a date has a due date change in the plan
- [ ] No existing task changes name, assignee, due date, or status except as the
      rules say
- [ ] The checks of `.claude/skills/asana.rules.md` `# Checks` pass
