# Asana AI Workflows

## Summary

- This document explains how to use the Claude skills that add to-dos to Asana
  and keep it in sync with email, and report what is urgent
- The rules that the skills follow are in `.claude/skills/asana.rules.md`
- The manual process is in
  [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md)
- People update tasks by hand, in real time
  - The skills catch up with the emails every few days, and check that the tasks
    follow the conventions
  - A run adds no duplicate of what a person already did
- The conventions (names, status, due dates, sub-tasks, email comments) are in the
  rules, and are mirrored in "Task Conventions" of the manual process
  - If the guides and the rules disagree, the rules win

## The Workflow

- Every skill that writes follows the same cycle: read, plan, review, apply
  - `asana.add` runs the whole cycle at once, for one to-do
  - `asana.update_from_email` also runs the whole cycle, unless `--only_plan`
- `asana.urgent_tasks` only reads, and writes a report
- `asana.execute_todo` runs the tagged TODOs of the tasks, and creates drafts

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#EEEDFE', 'primaryBorderColor': '#7F77DD', 'primaryTextColor': '#26215C', 'lineColor': '#888888', 'fontFamily': 'Helvetica'}}}%%
flowchart TD
    board[("Asana board")]
    mail[/"Emails and calendars"/]
    todo[/"One to-do"/]
    add["asana.add"]
    update["asana.update_from_email"]
    lint["asana.lint"]
    urgent["asana.urgent_tasks"]
    execute["asana.execute_todo"]
    drafts[/"Email drafts"/]
    report["Report file"]
    plan["Plan file"]
    review{{"You review and edit"}}
    apply["asana.apply_tasks"]

    board -->|read| update
    board -->|read| lint
    mail --> update
    update -->|write| plan
    lint -->|write| plan
    plan --> review
    review --> apply
    apply -->|"write, after you confirm"| board
    todo --> add
    board -->|read| add
    add -->|"write, after you confirm"| board
    board -->|read| urgent
    mail --> urgent
    urgent -->|write| report
    board -->|read| execute
    mail --> execute
    execute -->|write| drafts
    execute -->|write| plan

    classDef input fill:#FFD1A6,stroke:#C9803F,color:#222222
    classDef skill fill:#A0D6D1,stroke:#4C918B,color:#222222
    classDef output fill:#A6C8F4,stroke:#4C79B5,color:#222222
    classDef actor fill:#F4A6A6,stroke:#B55A5A,color:#222222
    class mail,board,todo input
    class update,lint,apply,add,urgent,execute skill
    class plan,report,drafts output
    class review actor
```

- `asana.lint` never writes to Asana: it only writes a plan file
- Only `asana.apply_tasks`, `asana.add`, and `asana.update_from_email` write to Asana
  - `asana.update_from_email` applies its plan as `asana.apply_tasks` does, after
    you confirm
  - `asana.apply_tasks` shows each task, and asks you to confirm it
  - `asana.add` shows its whole plan, and asks you to confirm it once
- No skill sends an email
  - Drafts are created only when you ask for them, e.g., with a tagged TODO

## The Skills

| Skill | Use it to |
| --- | --- |
| `asana.add` | Add one to-do: update the task that tracks it, or create one |
| `asana.update_from_email` | Read the emails, plan the changes, and apply them |
| `asana.apply_tasks` | Apply a plan to Asana, one task at a time |
| `asana.lint` | Find the tasks that break the rules, and plan the fixes |
| `asana.urgent_tasks` | See the important due tasks and untracked emails |
| `asana.execute_todo` | Run the tagged TODOs of the tasks, up to the drafts |

## See What Is Urgent

- Run it at the start of the day
  ```text
  /asana.urgent_tasks [--asana_workspace <WORKSPACE>] [--email_account <ACCOUNT>]
    [--since <DATE>]
  ```
- The skill:
  - Lists your important open tasks due today or tomorrow
  - Lists the important emails that no task tracks, with an `/asana.add` command
    for each one
  - Lists the other due tasks by name, and counts the late ones
- A task is important if `Priority` is `High`, or, unless `Priority` is `Low`,
  if it has a fixed date, a person who waits or meets you, or a cost of delay
- It writes `asana.urgent_tasks.md` in the current directory
  - Do not commit it: it holds private data
- It changes nothing in Asana or in the mailboxes
- Options:
  - `--asana_workspace <WORKSPACE>`: tasks of one project (default: all)
  - `--email_account <ACCOUNT>`: emails of one mailbox (default: `all`)
  - `--since <DATE>`: first day of the emails (default: 7 days ago)

## Add a To-Do

- Run it when you have one thing to do
  ```text
  /asana.add <QUERY> [--workspace <WORKSPACE>] [--only_plan]
  ```
  - E.g., `/asana.add Review the draft of the onboarding doc by Friday`
- The skill:
  - Proposes the project (board) from `my_info.md`
  - Searches for a task that tracks the activity
  - Proposes to update that task, to add a sub-task to it, or to create a task
  - Prints only the link, if the task has nothing to add
- It prints the plan, and asks:
  ```text
  1) Apply
  2) Change the project, the task, or a value
  3) Stop
  ```
- It writes to Asana only after you reply `Apply`, and prints the link of the task
- It writes `asana.add.<INPUT_REF>.md` in the current directory
  - Do not commit it
- Options:
  - `--workspace <WORKSPACE>`: name or URL of the project, instead of the proposed
    one
  - `--only_plan`: write and print the plan, and stop
    - To apply it later, run `/asana.apply_tasks asana.add.<INPUT_REF>.md`
- For a request that changes many tasks, use `/asana.create_plan`

## Update the Tasks from Email

- Run it every few days, or after a burst of emails
  ```text
  /asana.update_from_email [--email_account <ACCOUNT>] [--asana_workspace <WORKSPACE>]
    [--since <DATE>] [--emails_only] [--only_plan] [--no_confirm]
  ```
- The skill:
  - Reads the mailboxes of `my_info.md`, in read-only mode
  - Copies each new email, verbatim, into a comment of the matching task
  - Proposes a new task for each activity that no task tracks
  - Proposes the status, due date, and `TODO:` comment of each open task
  - Reports the completed tasks that still have open sub-tasks
  - Does not propose a task for a GitHub notification about a technical activity,
    e.g., a PR review, since GitHub tracks it
- It writes `asana.update_from_email.<INPUT_REF>.md` in the current directory
  - Do not commit it: it holds private emails
- Then it prints all the tasks, and asks:
  ```text
  1) Confirm each task
  2) Apply all
  3) Stop
  ```
- Options:
  - `--email_account <ACCOUNT>`: take the emails from one mailbox, e.g., `gmail`
    (default: `all`)
  - `--asana_workspace <WORKSPACE>`: process one project (default: `all`)
  - `--since <DATE>`: first day to read, for all the actions (default: 7 days ago)
  - `--emails_only`: skip the refresh of the tasks with no new email
  - `--only_plan`: write the plan and stop, to review it and run
    `/asana.apply_tasks` later
  - `--no_confirm`: apply all the tasks without asking

### Track One Lead or Topic

- Use `--single_email <EMAIL>` to handle one email, lead, or topic
  ```text
  /asana.update_from_email --single_email "<SUBJECT OR SENDER>"
  ```
- Use `--intro_emails` to track the leads of the intro emails
  ```text
  /asana.update_from_email --asana_workspace <WORKSPACE> --intro_emails
  ```
  - Set an earlier `--since` to read older intro emails
- Do not combine `--single_email` and `--intro_emails`
- One lead has one task, whatever the number of threads
  - A lead with two or more topics gets one sub-task per topic

## Review the Plan

- Open the plan file, and edit it
  - Delete an item to skip it
  - Fix a name, a date, or an assignee
- The sections of the plan are:
  - `Comments on Existing Tasks`: emails to copy
  - `New Tasks`: tasks to create, with sub-tasks
  - `Suggested Field Changes`: status, due date, and other changes
  - `Skipped`: messages that need no action
  - `Needs Decision`: items that need your choice
- Resolve each item of `Needs Decision` before you apply the plan
- The `Status` line says `pending approval` until the plan is applied

## Apply the Plan

- Run
  ```text
  /asana.apply_tasks <PLAN_FILE>
  ```
- For each task, the skill prints the exact changes, and asks:
  ```text
  1) Apply
  2) Skip
  3) Stop
  4) Apply all remaining
  ```
- After each task, it prints the link of the task, and ticks the items in the plan
- Run it again after an error: it applies only the items that are not done
- Options:
  - `--only_plan`: write what it would do, and stop
  - `--no_confirm`: apply everything without asking
    - Use it only after you reviewed the plan
- When the plan is fully applied, the `Status` line says `applied on <DATE>`
- To acknowledge a request with the link of its new task, ask for the ack email
  - The skill creates a draft that says `Filed: <TASK_LINK>`, as a reply to our
    forward to the team, and never sends it
  - See "Acknowledge a request with a link" in the manual process

## Lint a Board

- Run
  ```text
  /asana.lint <ASANA_PROJECT>
  /asana.lint --all
  ```
- The skill:
  - Checks the tasks against the rules, e.g., missing due dates, wrong parent status
  - Writes `asana.lint.<INPUT_REF>.md`, with a number for each violation
  - Does not write to Asana
- Each violation has a class:
  - `Fix`: an action that is ready to apply, under `Suggested Field Changes`
  - `Decide`: your choice between options, under `Needs Decision`
  - `Manual`: no action, under `Skipped`, with the next step
- Review the plan:
  - Delete a `Fix` item to skip it
  - Reply with the number and the option of a `Decide` item, e.g., `4:2`, and the
    skill moves it to `Suggested Field Changes`
- Then apply it
  ```text
  /asana.apply_tasks asana.lint.<INPUT_REF>.md
  ```
- The violations that need an email or a calendar are left for
  `asana.update_from_email`

## Execute the TODOs of the Tasks

- Write a TODO in the name, the notes, or a comment of a task, e.g.,
  `TODO(ai_gp): Ping Jane about the proposal`
- Then run
  ```text
  /asana.execute_todo [--workspace <WORKSPACE>] [--tag <TAG>] [--only_plan]
  ```
- The skill:
  - Finds your TODOs in the open tasks
  - Creates an email draft for each TODO that needs one
  - Writes the other results in the plan
  - Leaves to you each step that cannot be undone, e.g., send, pay, or book
- It writes `asana.execute_todo.md` in the current directory
  - Do not commit it: it holds private data
  - Mark an item `[-]` to never execute it
    - The markers are defined in section _"Mark the Status"_ of
      [`skill_runtime.rules.md`](/.claude/skills/skill_runtime.rules.md#mark-the-status)
- It changes nothing in Asana, so the TODOs stay until you remove them
- Options:
  - `--workspace <WORKSPACE>`: name or URL of one project (default: all)
  - `--tag <TAG>`: text that marks a TODO (default: `TODO(ai_gp)`)
  - `--only_plan`: write the plan with the text of the drafts, and create none

## Task Status

- The skills set the `LeadStatus` field, the due date, and the `TODO:`
  comment of each lead task, and the `Status` field of each other task
  - The values and the due dates are in "Task Conventions" of the manual process
  - The exact rules are in `# Task Types`, `# Work Status`,
    and `# Lead Status` of `.claude/skills/asana.rules.md`

## Set Up a Repo

- Create `my_info.md` with these sections:
  - `## Project to Asana Board Mapping`: projects, boards, and people
  - `## Mailboxes`: mailboxes to read
  - `## Calendars`: calendars to read, to find the meetings
- The skills read it at every run, and stop if it is missing
- Connect these tools to Claude:
  - Asana
  - Superhuman Mail
  - Google Calendar

## Resources

- Rules of the skills: `.claude/skills/asana.rules.md`
- Skills: `.claude/skills/asana.add/SKILL.md`,
  `.claude/skills/asana.update_from_email/SKILL.md`,
  `.claude/skills/asana.apply_tasks/SKILL.md`, `.claude/skills/asana.lint/SKILL.md`,
  `.claude/skills/asana.urgent_tasks/SKILL.md`,
  `.claude/skills/asana.execute_todo/SKILL.md`
- Plan template: `.claude/templates/asana_plan.template.md`
- How we use Asana:
  [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md)
