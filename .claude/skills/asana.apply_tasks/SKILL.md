---
description: Apply an Asana plan one task at a time, confirming each task
model: sonnet
argument-hint: "<PLAN_FILE> [--only_plan] [--no_confirm]"
---

# Goal

- Apply a plan of Asana changes, one task at a time
  - E.g., `asana.update_from_email.<INPUT_REF>.md` or `asana.lint.<INPUT_REF>.md`
- For each task:
  - Print the changes
  - Ask the user to confirm
    - With `--no_confirm`, do not ask
  - Apply the changes
  - Print the link of the task
  - Move to the next task

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill.rules.md` section "Create Only a
  Plan with `--only_plan`"
- Write the plan to `asana.apply_tasks.<INPUT_REF>.md`, then stop without executing
  the skill
  - Include the preview of every task, as in `## Preview the Task`

# No Confirm (`--no_confirm`)

- With `--no_confirm`:
  - Apply all the tasks
  - Follow `.claude/skills/plan.rules.md` section
    "Skip Confirmations with `--no_confirm`"
  - The flag is the approval of the plan as written, for
    `.claude/skills/asana.rules.md`
    `## Approval Gate`
- Skip `## Ask for Confirmation`
- These cases need a decision of the user, so skip the write:
  - A task that exists tracks the same activity as a new task: do not create or
    update it
  - A current value differs from the `<OLD>` value: do not change the field
  - A value is marked ``(see `Needs Decision`)``
  - A name matches none, or two or more, of the:
    - Users
    - Sections
    - Options
  - A new email changes the write
  - An action is unclear, or outside Asana
  - A comment needs the link of a task that does not exist
- Apply the other writes of the same task
- If a due date is in the past:
  - Write it as in the plan, and do not use today: see
    `.claude/skills/asana.rules.md` `## Late Tasks`
  - Note that the task is late
- If the task is completed:
  - Apply the writes
  - Note that it is completed

# Execution Notes

- In every run, follow `.claude/skills/plan.rules.md` section "Keep the Plan
  Updated"
- Right after each task, add these notes under each of its items in `<PLAN_FILE>`:
  ```markdown
  - [x] <TASK_NAME>
    - <TASK_URL>
    - **Executed**: <YYYY-MM-DD>, <WRITES>, <SUBTASK_LINKS>
    - **Decision**: <NON_OBVIOUS_CHOICE>, since <REASON>
    - **Not executed**: <WRITE>, since <REASON>
  ```
- Omit a note with no content
- Tick an item `[x]` only if it has no `Not executed` note
  - Mark `[.]` an item written in part, and leave `[ ]` an item with no write
- A new run reads the notes, and applies only what is not executed
  - The notes are records and not actions

# Conventions

- Read `.claude/skills/asana.rules.md` before the first step, at every run
  - If the file does not exist, stop and tell the user
- The plan format is in `.claude/skills/asana.rules.md` `## Plan Format`
- Follow `.claude/skills/asana.rules.md` `## Approval Gate`, with one difference:
  the user approves each task separately, unless `--no_confirm` is set or the user
  replies `apply all remaining`
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`

# Arguments

- `<PLAN_FILE>`: plan to apply
  - If it is missing or does not exist, ask the user
- `--only_plan`: write what the skill would do, and stop
- `--no_confirm`: apply all the changes without asking, as in
  `# No Confirm (`--no_confirm`)`

# Workflow

## Read the Plan

- Read `<PLAN_FILE>`
- Stop and tell the user if one of these is true:
  - The `Status` line says not to apply the plan, e.g., `do not apply`
  - No open item `- [ ]` or `- [.]` remains
- Apply only the open items of these sections:
  - `Comments on Existing Tasks`
  - `New Tasks`
  - `Suggested Field Changes`
- Never apply the `Skipped` and `Needs Decision` sections
  - Print the open points of `Needs Decision`
  - If a task depends on an open point, ask the user to resolve it before the
    confirmation of that task
- An item with `**Depends on**: #<N>` needs the items that it lists
  - Apply it only after they are applied
  - If one is deleted, skipped, or failed, do not apply the item, and add the note
    `Not executed`

## Verify the Access

- Load the Asana tools with `ToolSearch` if their schemas are not available
- For each project of the plan, take `<PROJECT_GID>` from its `Asana board` link
- Call `get_project` with the sections, before any other call on the project
  - Read the section GIDs and the option GIDs of the `LeadStatus` and `Status`
    fields
  - If the call fails, report the error and skip the project

## List the Tasks

- Group the items by Asana task:
  - A new task includes its sub-tasks and comments
  - An existing task includes all the items whose URL is the one of the task, from
    every section
- Order the tasks:
  - New tasks first, in plan order, since later comments can link to them
  - Then existing tasks, in order of first appearance
  - A task comes after the tasks that its items depend on
- Print one numbered line per task: `<N>. CREATE|UPDATE <TASK_NAME>`

## Process Each Task

- Run the next five steps for one task, and finish them before the next task
  - With `--no_confirm`, replace each question as in `# No Confirm (`--no_confirm`)`

### Check the Current State

- Read `<PLAN_FILE>` again, since the user can edit it between two tasks
- For a new task, run `search_tasks` on its name and topic
  - If a similar task exists, show it, and ask to:
    1) Create the new task
    2) Update the similar task
    3) Skip
- For an existing task, call `get_task` with its comments and sub-tasks
  - If a current value differs from the `<OLD>` value of the plan, show it and ask
  - Drop a comment or a sub-task that exists already, and say so
  - Say if the task is completed
- For a task that tracks an email contact, search for new emails, as in
  `.claude/skills/asana.rules.md` `## Search for a Contact`
  - Show a new email that changes the plan
- If a due date is in the past, show it, and keep it: the task is late
- Find the GIDs of:
  - The section
  - The `LeadStatus` or `Status` option
  - The assignee
- If a name matches no user, or two or more users, ask the user

### Preview the Task

- Print everything that the skill will write, with the exact text of each note and
  comment
- Omit the empty fields
- For a new task:
  ```text
  [<N>/<TOTAL>] CREATE: <TASK_NAME>
    Project: <PROJECT_NAME>
    Section: <SECTION>
    <LeadStatus or Status>: <OPTION>
    Due: <YYYY-MM-DD>
    Assignee: <NAME>
    Notes:
      - <FACT>
    Sub-tasks:
      - <SUBTASK_NAME> (due <YYYY-MM-DD>, <ASSIGNEE>)
        Notes: <SUBTASK_NOTES>
        Comment: <COMMENT_TEXT>
    Comment: <COMMENT_TEXT>
  ```
- For an existing task:
  ```text
  [<N>/<TOTAL>] UPDATE: <TASK_NAME>
    Link: <TASK_URL>
    <FIELD>: <OLD> -> <NEW> (<REASON>)
    New sub-tasks:
      - <SUBTASK_NAME> (due <YYYY-MM-DD>, <ASSIGNEE>)
    Comment: <COMMENT_TEXT>
    Not done by this skill: <MANUAL_ACTION>
  ```
- Turn an `Action` bullet into its Asana write
  - A comment described in words: write the full text of the comment
  - A copy of an email: follow `.claude/skills/asana.rules.md` `# Emails in Asana`
  - An action outside Asana, e.g., fill a Google Doc or send an email: show it as
    `Not done by this skill`
  - An unclear action: ask the user, e.g., whether to post it as a comment
- If a comment needs the link of a new task that does not exist, ask the user

### Ask for Confirmation

- Do not use `AskUserQuestion`, for this or any other question of the skill
- In every question with options, print one numbered option per line
  - Accept the number or the name of an option as the reply
- Print the preview of the current task as a normal message, in a `text` block
  - Put in the block only what needs to be done from the plan
  - Do not repeat or summarize the block outside it
- Below the block, print each open point of the task in one line
- Print these options, and end the turn to wait for the reply
  ```text
  What do you want to do?
  1) Apply
  2) Skip
  3) Stop
  4) Apply all remaining
  ```
- Handle the reply as follows:
  - **Apply**: write the changes of the preview
  - **Skip**: write nothing, and move to the next task
  - **Stop**: write nothing, and end the run
  - **Apply all remaining**: write the changes of the preview, then apply all the
    remaining tasks as in `# No Confirm (`--no_confirm`)`, without asking again
- If the user asks for an edit:
  - Update `<PLAN_FILE>`
  - Print the new preview
  - Ask again
- A decision that the user gives with the approval goes in the task notes

### Apply the Changes

- Mark the items of the task `[.]` in `<PLAN_FILE>`
- Write only what the preview shows, in the order of
  `.claude/skills/asana.rules.md` `## Apply Order`
  - Create a task and its sub-tasks with `create_tasks` and `parent`
  - Set the fields with `update_tasks`
  - `update_tasks` replaces the notes: for a `notes add` line, read the current
    notes with `get_task`, and write them with the new lines at the end
- Add the comments one at a time, to keep the order
- Copy an email from the `message` ID and the mailbox of its `**Email**` line, with
  `get_message` and `acting_email=<MAILBOX>`
- A sub-task takes the assignee of its parent, unless the plan names another person
- Asana plain text does not render markdown links: write `[<TEXT>](<URL>)` as
  `<TEXT>: <URL>`
- Do not write the `Source` field of the plan in Asana

### Print the Link and Record the Result

- Read the task again with `get_task`, and compare it with the preview
- Print the link, using the `permalink_url` field
  ```text
  Created|Updated: <TASK_NAME> <TASK_URL>
    Sub-task: <SUBTASK_NAME> <SUBTASK_URL>
  ```
- In `<PLAN_FILE>`:
  - Mark each item and add its notes, as in `# Execution Notes`
  - Add the URL of a new task as the first nested bullet of its item
- Move to the next task

## Handle Errors

- On a failed write, stop and report the error
  - Do not retry in a loop
- Write under the item what was written and what failed, so that a new run adds only
  the missing parts

## Report

- Set the `Status` line of `<PLAN_FILE>`:
  - `applied on <YYYY-MM-DD>`, if every item is ticked
  - `partially applied on <YYYY-MM-DD>`, otherwise
- Print:
  - The links of the created and updated tasks
  - The tasks that were skipped or not applied, with the reason
  - The actions to do by hand
  - The open points of `Needs Decision`
- If the user asks for the ack email of a created task, follow
  `.claude/skills/asana.rules.md` `## Ack Email to the Team`

# Constraints

- Without `--no_confirm`:
  - Make no Asana write call for a task before the user confirms that task
  - An approval covers one task, not the next ones, except `apply all remaining`
- Never delete a task
- Use the mailboxes and the calendars in read-only mode
- Do not send messages or edit documents outside Asana
- Do not commit `<PLAN_FILE>`, as in `.claude/skills/asana.rules.md` `## Privacy`

# Examples

- **Bad** (the skill asks one approval for several tasks, with no previews)
  ```text
  Apply all 6 tasks? yes
  ```
- **Good** (one preview, one approval, one link)
  ```text
  [1/6] CREATE: Write the onboarding doc
    Section: Docs
    Due: 2026-12-05
    Assignee: Jane Doe
  What do you want to do?
  1) Apply
  2) Skip
  3) Stop
  4) Apply all remaining
  > 1
  Created: Write the onboarding doc <TASK_URL>
  ```

# Verification

- [ ] `--only_plan` (check only this item): the plan is in
      `asana.apply_tasks.<INPUT_REF>.md` in the current dir, has the line
      `Generated by .claude/skills/asana.apply_tasks/SKILL.md`, and nothing was
      executed
- [ ] Each task had its own preview before its first Asana write, and its own
      approval unless `--no_confirm` is set or the user replied `apply all remaining`
- [ ] After `apply all remaining`: no question was asked, and every remaining item
      has an `Executed` or a `Not executed` note
- [ ] Each preview and question was plain text, with no `AskUserQuestion` call
- [ ] Each question with options listed them as numbered lines
- [ ] Each written field and comment matches the preview
- [ ] `--no_confirm`: no question was asked, and every processed item has an
      `Executed` or a `Not executed` note
- [ ] The link of each task was printed before the next task started
- [ ] Every applied item is ticked, and no skipped item is ticked
- [ ] A second run adds no duplicate task, sub-task, or comment
