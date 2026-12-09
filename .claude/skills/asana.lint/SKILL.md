---
description: Lint an Asana board against the rules, then fix the violations
model: sonnet
argument-hint: "<ASANA_PROJECT>|--all [--only_plan] [--no_confirm]"
---

# Goal

- Compare the tasks of one Asana board, or of all the boards, with
  `.claude/skills/asana.rules.md`
- Report every violation in a numbered list, written as a plan that
  `.claude/skills/asana.apply_tasks/SKILL.md` applies
- Ask the user which violations to fix, then fix them by running `asana.apply_tasks`
  on the plan

# Arguments

- `<ASANA_PROJECT>`: URL or name of one project
- `--all`: every project of the mapping file, and the other known projects of
  `prompts/config.md` `## Project to Asana Board Mapping`
- If both are missing, ask the user: print one numbered option for `--all` and one
  for naming a project
- `--only_plan`: write the report and stop, as in `# Plan Only (`--only_plan`)`
- `--no_confirm`: fix the `Fix` items without asking, as in
  `# No Confirm (`--no_confirm`)`

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill.rules.md` section "Create Only a
  Plan with `--only_plan`"
- The report of `## Write the Report` is the plan
- Write it to `asana.lint.<INPUT_REF>.md`, then stop without asking what to fix
- The user can edit the plan, then run `/asana.apply_tasks asana.lint.<INPUT_REF>.md`
  - It applies the open items of `## Suggested Field Changes`, which are the `Fix`
    items

# No Confirm (`--no_confirm`)

- With `--no_confirm`:
  - Follow `.claude/skills/plan.rules.md` section "Skip Confirmations with
    `--no_confirm`"
  - Select all the `Fix` items, and no other item
  - The flag is the approval of the `Fix` items as written, for
    `.claude/skills/asana.rules.md` `## Approval Gate`
- Skip `## Ask What to Fix`
- Run `asana.apply_tasks` with `--no_confirm`, as in `## Apply the Plan`
- Leave the `Decide` and `Manual` items open, and list them in the final report

# Rules

- Read `.claude/skills/asana.rules.md` before the first step, at every run
  - If the file does not exist, stop and tell the user
- Each check names the section of that file that it enforces
- If this file and the rules disagree, follow the rules
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`

# Classes of Violations

- **Fix**: one correct change, with no choice for the user
  - `all` selects every `Fix` item
- **Decide**: a choice between options, or a change that
  `.claude/skills/asana.rules.md` `## Changes to Existing Tasks` treats as a
  suggestion, e.g., a name, an assignee, a completion, a comment text
  - Write each option as a field change, as in `### Field Change Format`, so that the
    option that the user chooses moves to the plan unchanged
  - Apply it only if the user selects its number
- **Manual**: no Asana write fixes it, or the fix needs an email or a calendar
  - List it under `## Skipped`, with the next step
  - E.g., `/asana.update_from_email` for a date that depends on an email or a meeting

# Checks

- Check only the open tasks and sub-tasks, except where a check says otherwise
- Compute each check on the state after the `Fix` items of the earlier checks, so
  that the report never proposes two values for one field
  - From the deepest level up, compute the date of each parent from its sub-tasks
    that have a date
  - Then, from the top level down, give the date of each parent to its sub-tasks
    that have none (`## Sub-tasks`)
- Give each violation its own number, also for two violations of one task

## Due Dates

- **Missing due date** (`## Sub-tasks`, `## Due Date`): an open sub-task, or an open
  task with `6. NeedAction`, without a due date
  - `6. NeedAction`: today. Class `Fix`
  - No status, sub-task only: the due date of its parent, after the check
    `Due date of a parent`
    - If the parent has none, the one of the nearest ancestor that has one
    - If none, today
    - A date in the past is given as is (`## Late Tasks`)
    - Class `Fix`
    - Write `Depends on` for the item of the parent, if the report changes its date
  - `4. WaitOnResponse` or `5. WaitForMeeting`: the date comes from an email or a
    meeting. Class `Manual`
- **Past meeting** (`## Meeting Check`): an open task or sub-task with
  `5. WaitForMeeting`, and a due date before today. Class `Manual`: a past meeting
  needs a calendar check
- A due date in the past is not a violation (`## Late Tasks`): never change it to
  today, so that the late tasks stay visible
- **Later than today with `6. NeedAction`** (`## Due Date`): a task with no open
  sub-task, and a due date after today. Class `Decide`
  - Option 1: set the due date to today, and add the line `Deadline: <YYYY-MM-DD>` to
    the notes, if the notes have no `Deadline:` line
  - Option 2: keep the due date
- **Due date of a parent** (`## Sub-tasks`): a task with open sub-tasks, whose due
  date is not the latest due date of its open sub-tasks that have a date. Class
  `Fix`
  - Exception: keep a due date that is in the past, also if it is earlier than that
    date, since a late task is not moved forward (`## Late Tasks`)
  - The new date can be in the past, if the latest sub-task is late
  - If no open sub-task has a date, the parent takes the date that it gives to its
    sub-tasks: the one of the nearest ancestor, or today

## Status

- **Status of a parent** (`# Task Status`): a task with open sub-tasks that have a
  status, whose status is not the first one of this order among its sub-tasks:
  - `6. NeedAction`
  - `4. WaitOnResponse`
  - `5. WaitForMeeting`
  - Class `Fix`. Use the exact option names of the `Status` field
- **Task about a person without a status** (`# Task Status`): an open task or
  sub-task whose name is a verb followed by a person name, with no `Status`
  - Class `Manual`. Next step: `/asana.update_from_email`
- If a project has no `Status` field, skip the checks of this section and say so

## Names and Assignees

- **Date or time in the name of a task or sub-task** (`## Create a New Task`,
  `## Sub-tasks`), e.g., a month name, `12/2`, `2026-12-02`, `12-1 PM`. Class `Decide`
  - Option 1: remove the date and the time from the name, set the due date if the
    task or sub-task has none, and add the time to the notes
    - If the date is a hard deadline later than the due date, add the line
      `Deadline: <YYYY-MM-DD>` to the notes, if the notes have no `Deadline:` line
- **Name too long** (`## Create a New Task`): a name of 80 characters or more. Class
  `Decide`, with a shorter imperative name as the option
- **Person without company** (`## Task Name of a Person`): a name like
  `<VERB> <FULL_NAME>` with no `(<COMPANY>)`
  - If the notes or the comments name the company, class `Decide`, with the new name
    as the option
  - Otherwise class `Manual`: do not guess the company
- **Sub-task without assignee** (`## Sub-tasks`): an open sub-task with no assignee,
  whose parent has one. Class `Decide`
  - Option 1: assign it to the assignee of the parent
  - Skip a sub-task whose name starts with `Review `
- **Review sub-task** (`# Task Review`): a sub-task whose name starts with `Review `,
  with no assignee, or with the assignee of its parent, or with no link in the notes
  Class `Manual`: do not guess the reviewer

## Notes

- **Link to an email thread** (`## Comment Format`): a `mail.google.com` URL in the
  notes. Class `Fix`
  - Remove only the URL, and the line if it is then empty
  - Keep the rest of the notes unchanged
- **Checklist in the notes** (`## Sub-tasks`): two or more lines that are checkboxes
  or action steps. Class `Decide`
  - Option 1: create one sub-task per line, with the due dates of `## Sub-tasks`
  - Option 2: as option 1, and remove the checklist from the notes

## Comments

- Read the comments only of the open tasks and sub-tasks that have a `Status`
- **Missing `TODO:`** (`## TODO Comment`): an open task or sub-task with
  `6. NeedAction` and no open sub-task, without a `TODO:` comment. Class `Decide`
  - Option 1: add the comment `TODO: <ACTION>`
  - Write the action from the name, the notes, and the comments: start with a verb,
    name the person, add the deadline
  - If no source gives the action, class `Manual`
- **`TODO:` on a parent** (`## TODO Comment`): a task with open sub-tasks that has a
  `TODO:` comment. Class `Manual`, since the Asana tools cannot edit or delete a
  comment
- **Email comment** (`## Copy Verbatim`, `## Comment Format`): class `Manual`, for
  the same reason, if a comment that starts with `[gmail:` has:
  - A link to the email thread
  - Quoted history: a line that starts with `>`, or `On <DATE>, <NAME> wrote:`
  - A `<MESSAGE_ID>` that appears in another comment of the same project
- **Marker missing**: a comment that starts with `Email copied from Gmail` and has no
  `[gmail:<MESSAGE_ID>]` marker. Class `Manual`

## Completed and Duplicate Tasks

- **Completed task with an open sub-task** (`# Completed Tasks`): check every
  completed task and sub-task, also the old ones, at every level. Class `Decide`
  - Option 1: complete the sub-task
  - Option 2: reopen the completed task
  - Link both tasks: the URL of the sub-task, and the nested bullet
    `**Parent**: <PARENT_NAME>, <PARENT_URL>`
- **Duplicate task** (`## Create a New Task`): two open tasks of one project with the
  same name, after lowercasing and removing punctuation. Class `Manual`: the skill
  never deletes or merges a task

# Workflow

## Read the Settings

- Read `prompts/config.md`, as in `.claude/skills/asana.rules.md`
  `# Repository Settings`
- Read the mapping file of the projects at every run, as in
  `.claude/skills/asana.rules.md` `## Project to Asana Board Mapping`
- Get today with `date +%F`

## Verify the Access

- Load the Asana tools with `ToolSearch` if their schemas are not available
- Find `<PROJECT_GID>` of each project, from the URL, the mapping file, or
  `search_objects`
- Call `get_project` with the sections and the custom fields, before any other call
  on the project
  - Read the option names of the `Status` field
  - If the call fails, report the error and skip the project

## Read the Board

- List the tasks of each project, the completed ones too
  - Request
    `name,notes,assignee.name,due_on,completed,custom_fields,num_subtasks,permalink_url`
- For each task with `num_subtasks` above 0, read its sub-tasks with the same fields
  - Repeat for every sub-task, at every level
- Read the comments with `get_task_stories`, only as `## Comments` says
- This is a read-only step
  - Do not read the mailboxes or the calendars

## Check the Tasks

- Run every check of `# Checks`, for each project
- For each violation, record:
  - The task and its link
  - The check, with the section of `.claude/skills/asana.rules.md`
  - The field, the old value, and the new value
  - The class
- Number the violations from 1, in the order of the report, across all the projects

## Write the Report

- Create `asana.lint.<INPUT_REF>.md` in the current dir
  - `<INPUT_REF>` is the name of the project, with every character other than
    letters, digits, `.`, `_`, `-` replaced by `_`
  - With `--all`, `<INPUT_REF>` is `all`
  - If the file has `Status: pending approval`, ask the user before you replace it
- Follow the template `.claude/templates/asana_lint.template.md`
  - Write one `# <PROJECT_NAME>` section for each project
- Follow `.claude/skills/asana.rules.md` `## Plan Content`, `## Plan Format`,
  `### Field Change Format`, and `## Privacy`
  - The plan must be applicable by `.claude/skills/asana.apply_tasks/SKILL.md`
  - Write each item as the template does: the number and the task name, then the
    URL of the task and the violation as nested bullets, with no markdown link
  - `Fix` items go under `## Suggested Field Changes`, each with a checkbox `- [ ]`
  - `Manual` items go under `## Skipped`
  - `Decide` items go under `## Needs Decision`, with their options, and with no
    checkbox, since `asana.apply_tasks` never applies that section
- Keep the numbers of the items in the order of the file
- Print the path of the report
- Print the numbered violations, one line each: `#<N> <CLASS> <TASK_NAME>: <CHANGE>`,
  and the counts by class
- If there is no violation, say so, and stop

## Ask What to Fix

- Do not use `AskUserQuestion`
- Print the question with numbered options, and end the turn to wait for the reply
  ```text
  What do you want to fix?
  1) All the Fix items
  2) The numbers that I list, e.g., 1-5,8,12:2
  3) None
  ```
- Accept the number or the name of an option
- In a list, write `<N>` for an item without options, and `<N>:<OPTION>` for an item
  with options
  - If the user omits the option of a `Decide` item, ask for it
  - Ignore the number of a `Manual` item, and say so
- An item that has `Depends on` needs the items that it lists
  - If the user does not select them, skip the item and say so
- If the user asks for an edit, update the report, print the new list, and ask again
- A decision that the user gives with the approval goes in the notes of the task

## Prepare the Plan

- Follow `.claude/skills/asana.rules.md` `## Approval Gate`
  - Make no Asana write call before the user selects the items
- Rewrite `asana.lint.<INPUT_REF>.md`, so that it holds only what to apply:
  - A selected `Fix` item stays under `## Suggested Field Changes`
  - An unselected `Fix` item moves to `## Skipped`, with the reason `not selected`
  - A selected `Decide` item moves to `## Suggested Field Changes` as an item
    `- [ ]`, with the chosen option as its change
  - An unselected `Decide` item stays under `## Needs Decision`
- Keep the numbers of the items
- Set the `Status` line to `approved on <YYYY-MM-DD>`

## Apply the Plan

- Run `/asana.apply_tasks asana.lint.<INPUT_REF>.md --no_confirm`
  - The selection of the items is the approval, so do not ask again, one task at a
    time
  - `asana.apply_tasks` writes the changes, marks the items, adds the `Executed` and
    `Not executed` notes, and sets the `Status` line
- Do not write to Asana in this skill
- Read the plan again after the run

## Report the Result

- Print:
  - The links of the fixed tasks
  - The items that were not applied, with the reason
  - The `Decide` items that the user did not select
  - The `Manual` items, with their next steps

# Constraints

- Make no Asana write call before the user selects the items, except with
  `--no_confirm`, which selects the `Fix` items
- Write to Asana only through `asana.apply_tasks`
- Never delete a task or a comment
- Never complete or reopen a task, unless the user chose that option of a `Decide`
  item
- Never change a name or an assignee, unless the user selected that `Decide` item
- Never guess an assignee, a reviewer, or a company
- Do not read, send, or draft an email, and do not read a calendar
- Do not `git add` or commit the report, as in `.claude/skills/asana.rules.md`
  `## Privacy`

# Examples

- **Bad** (one approval for everything, with no numbers)
  ```text
  Found 14 violations. Fix them all? yes
  ```
- **Good** (numbered violations, and a reply that picks some of them)
  ```text
  #1 Fix    Sign up for the conference: due none -> 2026-12-09
  #2 Fix    Plan the launch: due 2026-12-20 -> 2026-12-09
  #3 Decide Attend Info Session (Dec 2, 12-1 PM): rename to `Attend Info Session`
  #4 Decide Write the report: completed, sub-task `Review the report` is open
  #5 Manual Connect with Jane Doe: no status
  Fix 2, Decide 2, Manual 1

  What do you want to fix?
  1) All the Fix items
  2) The numbers that I list, e.g., 1-5,8,12:2
  3) None
  > 1,3,4:2
  ```

# Verification

- [ ] The report is `asana.lint.<INPUT_REF>.md` in the current dir, and has the line
      `Generated by .claude/skills/asana.lint/SKILL.md`
- [ ] `--only_plan` (check only this item): nothing was written to Asana
- [ ] Every violation has a unique number, a class, a link, and the rule that it
      breaks
- [ ] No Asana write call happened before the user selected the items
- [ ] The plan has only the `- [ ]` items that the user selected, under
      `## Suggested Field Changes`, and `asana.apply_tasks` ran on it
- [ ] No question used `AskUserQuestion`, and each question listed numbered options
- [ ] `--no_confirm`: no question was asked, only the `Fix` items were written, and
      each skipped item has a reason
- [ ] No task or comment was deleted, and no email or calendar was read
- [ ] Each processed item of the plan has its status and its notes
- [ ] A second run reports none of the fixed violations
