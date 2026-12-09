# Asana AI Workflows

## Summary

- This document explains how to use the Claude skills that keep Asana in sync with
  email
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

- Every skill follows the same cycle: read, plan, review, apply
  ```text
  asana.update_from_email  ->  plan file  ->  you review  ->  asana.apply_tasks
  asana.lint --only_plan   ->  plan file  ->  you review  ->  asana.apply_tasks
  ```
  - `asana.lint` without `--only_plan` asks which violations to fix, then runs
    `asana.apply_tasks` on them
- The skills that read (`asana.update_from_email`, `asana.lint`) never write to
  Asana before you approve: they only write a plan file
- `asana.apply_tasks` is the only skill that writes to Asana
  - It shows each task, and asks you to confirm it, before it writes
- No skill sends an email
  - Drafts are created only when you ask for them

## The Skills

| Skill | Use it to |
| --- | --- |
| `asana.update_from_email` | Read the emails and plan the changes to the tasks |
| `asana.apply_tasks` | Apply a plan to Asana, one task at a time |
| `asana.lint` | Find the tasks that break the rules, and plan the fixes |

## Update the Tasks from Email

- Run it every few days, or after a burst of emails
  ```text
  /asana.update_from_email [<PROJECTS>...] [--since <DATE>] [--emails_only]
  ```
- The skill:
  - Reads the mailboxes of `prompts/config.md`, in read-only mode
  - Copies each new email, verbatim, into a comment of the matching task
  - Proposes a new task for each activity that no task tracks
  - Proposes the status, due date, and `TODO:` comment of each open task
  - Reports the completed tasks that still have open sub-tasks
  - Does not propose a task for a GitHub notification about a technical activity,
    e.g., a PR review, since GitHub tracks it
- It writes `asana.update_from_email.<INPUT_REF>.md` in the current directory
  - Do not commit it: it holds private emails
- Use `--since <DATE>` to change the window of the search (default: 7 days)
- Use `--emails_only` to skip the refresh of the tasks with no new email

### Track One Lead or Topic

- Use `--email <EMAIL>` to plan the task of one email
  ```text
  /asana.update_from_email --email "<SUBJECT OR SENDER>"
  ```
- Use `--intro` to plan the lead tasks of all the intro emails
  ```text
  /asana.update_from_email <ASANA_PROJECT> --intro
  ```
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
  - Checks the open tasks against the rules, e.g., missing due dates, overdue tasks,
    wrong parent status
  - Lists each violation with a number
  - Asks which ones to fix, then runs `asana.apply_tasks` on them
- The violations that need an email or a calendar are left for
  `asana.update_from_email`

## Task Status

- The skills set the `Status` field, the due date, and the `TODO:` comment of each
  task that tracks a person
  - The values and the due dates are in "Task Conventions" of the manual process
  - The exact rules are in `# Task Status` of `.claude/skills/asana.rules.md`

## Set Up a Repo

- Create `prompts/config.md` with these sections:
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
- Skills: `.claude/skills/asana.update_from_email/SKILL.md`,
  `.claude/skills/asana.apply_tasks/SKILL.md`, `.claude/skills/asana.lint/SKILL.md`
- Plan template: `.claude/templates/asana_plan.template.md`
- How we use Asana:
  [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md)
