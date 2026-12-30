---
description: Lint an Asana board against the rules, and write a plan to fix it
model: sonnet
argument-hint: "<ASANA_PROJECT>|--all"
---

# Goal

- Compare the tasks of one Asana board, or of all the boards, with
  `.claude/skills/asana.rules.md`
- Write every violation in a numbered plan of actions that
  `.claude/skills/asana.apply_tasks/SKILL.md` executes
- Keep the list of projects in `my_info.md` up to date with Asana
- Report the field labels of the boards that are out of sync with the skills
- Write only the plan and `my_info.md`: this skill never writes to Asana
  - The user reviews the plan, then runs `/asana.apply_tasks <PLAN_FILE>`

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Arguments

- `<ASANA_PROJECT>`: URL or name of one project
- `--all`: every project of the mapping file, and the other known projects of
  `my_info.md` `## Project to Asana Board Mapping`
- If both are missing, ask the user: print one numbered option for `--all` and one
  for naming a project

# Rules

- Read `.claude/skills/asana.rules.md` before the first step, at every run
  - If the file does not exist, stop and tell the user
- Each check names the section of that file that it enforces
- If this file and the rules disagree, follow the rules
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`

# Classes of Violations

- **Fix**: one correct change, with no choice for the user
  - It goes to the plan as an action that `asana.apply_tasks` executes
- **Decide**: a choice between options, or a change that
  `.claude/skills/asana.rules.md` `## Changes to Existing Tasks` treats as a
  suggestion, e.g., a name, an assignee, a completion, a comment text
  - Write each option as a field change, as in `### Field Change Format`, so that the
    option that the user chooses moves to the plan unchanged
  - It becomes an action only after the user chooses an option, as in
    `## Choose the Options`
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
    that have none, except the `08.Not_pursuing` ones (`## Sub-tasks`)
- Give each violation its own number, also for two violations of one task

## Due Dates

- **Missing due date** (`## Sub-tasks`, `## Due Date`): an open sub-task, or an open
  task with a `LeadStatus`, without a due date
  - Skip `08.Not_pursuing`
  - `01.Not_contacted` or `03.In_conversation`: today. Class `Fix`
  - No status, sub-task only: the due date of its parent, after the check
    `Due date of a parent`
    - If the parent has none, the one of the nearest ancestor that has one
    - If none, today
    - A date in the past is given as is (`## Late Tasks`)
    - Class `Fix`
    - Write `Depends on` for the item of the parent, if the report changes its date
  - Any other status: the date comes from an email or a meeting. Class `Manual`
- **Due date on a dropped lead** (`## Not Pursuing`): an open task with
  `08.Not_pursuing` and a due date. Class `Fix`: remove the due date
- **Past meeting** (`## Meeting Check`): an open task with
  `06.Meeting_confirmed`, and a due date before today. Class `Manual`: a past meeting
  needs a calendar check
- A due date in the past is not a violation (`## Late Tasks`): never change it to
  today, so that the late tasks stay visible
- **Later than today on our turn** (`## Due Date`): a task with `01.Not_contacted` or
  `03.In_conversation`, no open sub-task, and a due date after today. Class `Decide`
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

- **Lead as a sub-task** (`## Lead Task`): an open sub-task that has a
  `LeadStatus`, or that tracks contact with a person or an organization. Class
  `Decide`
  - Option 1: make it a top-level task in the section of its parent
  - Option 2: keep it, if it is a work task, and remove its `LeadStatus`
- **Lead task without a status** (`# Task Types`): an open lead task with no
  `LeadStatus`
  - Class `Manual`. Next step: `/asana.update_from_email`
- **Wrong field for the type** (`# Task Types`): a work task with a `LeadStatus`, a
  lead task with a `Status`, or a task with both. Class `Decide`
- **Completed work task without `Done`** (`# Work Status`): check also the completed
  tasks. Class `Fix`
- **Open task with `Done`** (`# Work Status`): class `Decide`
- If a project misses the field of a check, skip the check and say so

## Names and Assignees

- **Date or time in the name of a task or sub-task** (`## Create a New Task`,
  `## Sub-tasks`), e.g., a month name, `12/2`, `2026-12-02`, `12-1 PM`. Class `Decide`
  - Option 1: remove the date and the time from the name, set the due date if the
    task or sub-task has none, and add the time to the notes
    - If the date is a hard deadline later than the due date, add the line
      `Deadline: <YYYY-MM-DD>` to the notes, if the notes have no `Deadline:` line
- **Name too long** (`## Create a New Task`): a name of 80 characters or more. Class
  `Decide`, with a shorter imperative name as the option
- **Lead name** (`## Lead Task Name`): an open lead task with a name
  that the section says to convert. Class `Decide`
  - Option 1: rename it to `Connect with <FULL_NAME> (<COMPANY>)`, and add the
    contact info to the notes
  - If no source gives the full name, class `Manual`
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

- **Gmail link** (`## Comment Format`): a `mail.google.com` URL in the notes
  Class `Fix`
  - Replace only the URL with the Superhuman link of the thread
  - Take `<ACCOUNT>` from `authuser`, and `<THREAD_ID>` from `thread-f:<NUMBER>`,
    converted from decimal to hex
  - If the URL does not give both, class `Manual`
- **Checklist in the notes** (`## Sub-tasks`): two or more lines that are checkboxes
  or action steps. Class `Decide`
  - Option 1: create one sub-task per line, with the due dates of `## Sub-tasks`
  - Option 2: as option 1, and remove the checklist from the notes

## Comments

- Read the comments only of the open tasks that have a `LeadStatus`
- **Missing `TODO:`** (`## TODO Comment`): an open task with
  `01.Not_contacted` or `03.In_conversation`, and no `TODO:` comment.
  Class `Decide`
  - Option 1: add the comment `TODO: <ACTION>`
  - Write the action from the name, the notes, and the comments: start with a verb,
    name the person, add the deadline
  - If no source gives the action, class `Manual`
- **Email comment** (`## Copy Verbatim`, `## Comment Format`): class `Manual`,
  since the Asana tools cannot edit or delete a comment, if a comment that starts with `[gmail:` has:
  - A `mail.google.com` URL
  - Quoted history: a line that starts with `>`, or `On <DATE>, <NAME> wrote:`
  - A `<MESSAGE_ID>` that appears in another comment of the same project
- **Marker missing**: a comment that starts with `Email copied from Gmail` and has no
  `[gmail:<MESSAGE_ID>]` marker. Class `Manual`

## Labels

- A label is an option name of the `LeadStatus` or `Status` field
- Run these checks before the other checks of each project
- The labels of the skills are the ones that these files write:
  - `.claude/skills/asana.rules.md` `## Lead Statuses` and `# Work Status`
  - `.claude/skills/asana.*/SKILL.md`
  - `.claude/templates/asana_*.template.md`
- Compare exact names, with case, number, and punctuation
- **Label missing on the board**: the rules name a label that the field does not
  have. Class `Manual`: the user adds or renames the option in Asana
  - Do not plan a change that sets a missing label
- **Label unknown to the skills**: the field has an option that the rules do not
  name. Class `Manual`: the user removes the option, or adds it to the rules
- **Label differs between skills**: a skill or a template writes a label that the
  rules do not name. Class `Manual`: give the file and the line to fix
  - Report it once, not once per project
- For a probable rename, e.g., `04.Waiting_reply` and `04.Awaiting_reply`, report
  one violation with both names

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
  - Skip the `For` sub-tasks under different parents, as in
    `.claude/skills/asana.rules.md` `## Task for Several People`

# Workflow

## Read the Settings

- Read `my_info.md`, as in `.claude/skills/asana.rules.md`
  `# Repository Settings`
- Read the mapping file of the projects at every run, as in
  `.claude/skills/asana.rules.md` `## Project to Asana Board Mapping`
- Get today with `date +%F`

## Sync the Projects

- Run this step at every run, also for a single project
- Load the Asana tools with `ToolSearch` if their schemas are not available
- List the projects that are not archived with `get_projects`, reading every page
- Compare them by `<PROJECT_GID>` with the mapping file and the other known
  projects of `my_info.md` `## Project to Asana Board Mapping`
- Update only the list of the other known projects, in the format of its items:
  - Add a project that is in neither source
  - Rename an entry whose project has a new name
- If an entry has a project that `get_projects` does not return, e.g., an archived
  one, ask the user before you remove it
- Do not edit the mapping file: report its differences
- Print each change, one line each, or say that the projects are in sync
- Do not commit `my_info.md`

## Verify the Access

- Find `<PROJECT_GID>` of each project, from the URL, the mapping file, or
  `search_objects`
- Call `get_project` with the sections and the custom fields, before any other call
  on the project
  - Read the option names of the `LeadStatus` and `Status` fields
  - If the call fails, report the error and skip the project

## Read the Board

- List the tasks of each project, the completed ones too
  - Request the fields of `.claude/skills/asana.rules.md` `## Task Fields`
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

- Create `tmp.asana.lint.<INPUT_REF>.md` in the current dir
  - `<INPUT_REF>` is the name of the project, with every character other than
    letters, digits, `.`, `_`, `-` replaced by `_`
  - With `--all`, `<INPUT_REF>` is `all`
  - If the file has `Status: pending approval`, ask the user before you replace it
- Follow the template `.claude/templates/asana_lint.template.md`
  - Write one `# <PROJECT_NAME>` section for each project
  - For a label violation, use the field name and the board URL as the task name
    and the task URL
- Follow `.claude/skills/asana.rules.md` `## Plan Content`, `## Plan Format`,
  `### Field Change Format`, and `## Privacy`
  - The plan must be applicable by `.claude/skills/asana.apply_tasks/SKILL.md`
  - Write each item as the template does: the number and the task name, then the
    URL of the task and the violation as nested bullets, with no markdown link
  - `Fix` items go under `## Suggested Field Changes`, each with a checkbox `- [ ]`
  - `Manual` items go under `## Skipped`
  - `Decide` items go under `## Needs Decision`, with their options, and with no
    checkbox, since `asana.apply_tasks` never applies that section
- Write an item after the items that it `Depends on`
- Keep the numbers of the items in the order of the file
- Print the path of the report
- Print the numbered violations, one line each: `#<N> <CLASS> <TASK_NAME>: <CHANGE>`,
  and the counts by class
- If there is no violation, say so, and stop

## Choose the Options

- Run this step only if the user replies with choices or edits
- A choice is `<N>:<OPTION>`, e.g., `12:2`
  - If the user gives no option for a `Decide` item, ask for it
  - A `Manual` item has no action: say so
- Move each chosen item from `## Needs Decision` to `## Suggested Field Changes`
  - Write it as an item `- [ ]`, with the chosen option as its change
  - Keep its number, and put it after the items that it `Depends on`
- Apply the other edits of the user to the plan

## Next Step

- Tell the user to review the plan, then to run
  `/asana.apply_tasks tmp.asana.lint.<INPUT_REF>.md`
  - To fix a `Decide` item, the user first replies `<N>:<OPTION>`, or edits the plan
  - To skip a `Fix` item, the user deletes it from the plan
- Print the `Manual` items, with their next steps
- Do not apply the plan

# Constraints

- Make no Asana write call: `asana.apply_tasks` applies the plan
- In `my_info.md`, change only the list of the other known projects
- Do not edit a skill, a rules file, or a template to fix a label
- Put no completion, name change, or assignee change under
  `## Suggested Field Changes`, unless the user chose that option of a `Decide` item
- Never plan the deletion of a task or a comment
- Never guess an assignee, a reviewer, or a company
- Do not read, send, or draft an email, and do not read a calendar
- Do not `git add` or commit the report, as in `.claude/skills/asana.rules.md`
  `## Privacy`

# Examples

- **Bad** (the skill fixes the board, with no plan to review)
  ```text
  Found 14 violations. I fixed them all.
  ```
- **Good** (numbered violations in a plan, and the command that executes it)
  ```text
  #1 Fix    Sign up for the conference: due none -> 2026-12-09
  #2 Fix    Plan the launch: due 2026-12-20 -> 2026-12-09
  #3 Decide Attend Info Session (Dec 2, 12-1 PM): rename to `Attend Info Session`
  #4 Decide Write the report: completed, sub-task `Review the report` is open
  #5 Manual Connect with Jane Doe: no status
  Fix 2, Decide 2, Manual 1

  Next: reply with choices, e.g., 4:2, then run
  /asana.apply_tasks tmp.asana.lint.<INPUT_REF>.md
  ```

# Verification

- [ ] The report is `tmp.asana.lint.<INPUT_REF>.md` in the current dir, and has the line
      `Generated by .claude/skills/asana.lint/SKILL.md`
- [ ] Every violation has a unique number, a class, a link, and the rule that it
      breaks
- [ ] Each `Fix` item is a `- [ ]` item under `## Suggested Field Changes`
- [ ] No `Decide` item is under `## Suggested Field Changes`, unless the user chose
      its option
- [ ] No Asana write call happened, and no email or calendar was read
- [ ] Every project that `get_projects` returns is in the mapping file or in
      `my_info.md`
- [ ] Every label that differs between the boards and the skills is in the report
- [ ] A run after `asana.apply_tasks` reports none of the fixed violations
