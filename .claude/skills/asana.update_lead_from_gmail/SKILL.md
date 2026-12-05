---
description: Copy intro emails from the mailboxes into Asana lead tasks
model: sonnet
argument-hint: "<ASANA_PROJECT> [<ASSIGNEE>] [<SINCE>]"
---

# Goal

- Find every intro email in the mailboxes of `prompts/config.md`
  `## Mailboxes`
- For each lead:
  - Find the matching Asana task, or create a new one
  - Copy-paste the new exchange verbatim into the task comments
  - Add an assignee to the task
  - Update the due date
- Show a plan and get the user approval before any change to Asana

# Definitions

- **Intro email**: an email that introduces a person to another person
  - Sent or received by one of these mailboxes
  - E.g., the subject contains `Intro`
  - E.g., the body says one of:
    - "I want to introduce you to"
    - "meet <NAME>"
    - "connecting you with"
- **Lead**: the external contact of the intro
  - One lead has one Asana task, even with several threads
- **New exchange**: every message about the lead that is not yet in the task
  comments, both sent and received

# Arguments

- `<ASANA_PROJECT>`: URL of the Asana project that holds the leads
- `<ASSIGNEE>`: person to assign the lead tasks to
  - Default: propose, for each lead, the person on our side who owns the follow-up
- `<SINCE>`: first day of the email window, in the format `YYYY-MM-DD`
  - Default: no limit, read every intro email
- If `<ASANA_PROJECT>` is missing, ask the user
  - Do not guess

# Conventions

- Follow `.claude/skills/asana.rules.md` for:
  - The comment format
  - The copy rules
  - The task matching
- This file takes precedence over `.claude/skills/asana.rules.md` on:
  - The mail tools are the Superhuman Mail tools
  - The Asana project is `<ASANA_PROJECT>`, not read from the mapping file
  - The assignee follows `## Set Assignee and Due Date`

# Workflow

## Verify the Access

- Use the Superhuman Mail tools to read email
  - Call `list_accounts` and check that all the mailboxes are linked
  - Pass `acting_email=<MAILBOX>` in every call, one mailbox at a time
- Call `get_project` on the project ID in `<ASANA_PROJECT>`
- If a check fails, stop and tell the user

## Find the Intro Emails

- Search each mailbox, including the sent mail, for intro emails
  - Run several searches:
    - `intro`
    - `introduction`
    - `introduce`
    - `meet`
    - `connecting you`
  - Follow the pagination until all results are read
- Read each candidate thread with `get_thread`
  - Keep it only if it matches the definition of intro email
  - Drop:
    - Newsletters
    - Marketing mail
    - Asana notifications
- For each lead, record:
  - The name
  - The email address
  - The affiliation
  - The introducer
- Search each mailbox for other threads with the lead address, to catch follow-ups
  that started a new thread

## Find the Asana Task

- List all the tasks of the project with `get_tasks`, including completed ones
  - Request `name,notes,assignee.name,due_on,completed,permalink_url`
- Match each lead by email address, then by name, then by affiliation
- Before proposing a new task, run `search_tasks` to avoid duplicates
- If two or more tasks fit, put the lead under `Needs Decision`
- For a new task:
  - **Name**: follow `.claude/skills/asana.rules.md` `## Task Name of a Person`
    - Keep the verb of the project naming style, e.g., `Connect with`
  - **Notes**:
    - Who made the intro
    - On what date
    - Why
    - No link to the email thread
  - **Section**: the section that holds similar leads, or the default one

## Find the New Exchange

- Read the task comments with `get_task_stories`
- A message is already copied if a comment has one of:
  - Its marker `[gmail:<MESSAGE_ID>]`
  - The same sender, date, and body (manual copy)
- All the other messages are the new exchange
- A message that is in two mailboxes counts only once
- Skip a lead with no new message and report it

## Set Assignee and Due Date

- **Assignee**
  - Use `<ASSIGNEE>` if given
  - Otherwise propose the person on our side who must act next
  - If it is not clear, put the lead under `Needs Decision`
  - If the task has another assignee, keep it and propose the change separately
- **Due date**: the date when we check the lead again
  - Follow `.claude/skills/asana.rules.md` `## Due Date`

## Write the Plan

- Create `asana.update_lead_from_gmail.<INPUT_REF>.md` in the current directory
  - `<INPUT_REF>` comes from `<ASANA_PROJECT>`, as in
    `.claude/skills/skill.rules.md` `### Name the Output File`
- Follow the template `.claude/templates/asana_plan.template.md`
  - `<SKILL_FILE>` is
    `.claude/skills/asana.update_lead_from_gmail/SKILL.md`
- Add:
  - The mailboxes
  - The project link
  - `Status: pending approval`
- For each lead, add a checklist item with:
  - The task link, or `NEW: <TASK_NAME>` with notes and section
  - The messages to copy: mailbox, date, sender, subject
  - Assignee: old value -> new value
  - Due date: old value -> new value, with the reason
  - For `6. NeedAction`: the text of the `TODO:` comment
- Add the sections `Skipped` and `Needs Decision`
- Do not paste email bodies in the plan

## Get Approval

- Ask the user to choose one of:
  - Approve the plan
  - Edit the plan and approve it
  - Cancel
- Ask the user to resolve each item under `Needs Decision`
- If the user cancels, stop and leave the plan file in place

## Apply the Plan

- Re-read the plan file and execute only the items that it still contains
- For each lead, in this order:
  - Create the task with `create_tasks`, if it is new
  - Add one comment per message with `add_comment`, oldest first
  - Set the assignee and the due date with `update_tasks`
  - For `6. NeedAction`, add the `TODO:` comment as in
    `.claude/skills/asana.rules.md`
    `## TODO Comment`
- Tick each item in the plan after it succeeds
- On an error:
  - Stop
  - Record it in the plan
  - Report it
  - Do not retry in a loop

## Report

- Links to the updated and new tasks, with assignee and due date
- Items skipped or not applied, with the reason

# Constraints

- Make no change to Asana before the user approves the plan
- Use the mailboxes in read-only mode
- Never do these actions:
  - Send
  - Draft
  - Label
  - Archive
- Do not do these on the email text:
  - Summarize
  - Translate
  - Reword
- Do not change the name of an existing task, except to add a missing company as in
  `.claude/skills/asana.rules.md` `## Task Name of a Person`
- Set the task status only as described in `.claude/skills/asana.rules.md`
  `# Task Status`
- Do not commit `asana.update_lead_from_gmail.<INPUT_REF>.md`

# Verification

- [ ] The plan has the line
      `Generated by .claude/skills/asana.update_lead_from_gmail/SKILL.md`
- [ ] Every intro email found is in the plan, either as an action or as `Skipped`
- [ ] No Asana write call happened before the approval
- [ ] Every copied email starts with the marker `[gmail:<MESSAGE_ID>]`
- [ ] Every updated task has an assignee and a due date
- [ ] A second run adds no duplicate tasks or comments
