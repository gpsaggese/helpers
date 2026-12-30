---
description: List my important Asana tasks due today or tomorrow, and untracked emails
model: sonnet
argument-hint: "[--asana_workspace <WORKSPACE>] [--email_account <ACCOUNT>] [--since <DATE>]"
---

# Goal

- Report what needs attention now:
  - The important open tasks assigned to me, due today or tomorrow
  - The important emails that no Asana task tracks
- This skill only reads: it never writes to Asana and never changes a mailbox

# Arguments

- `--asana_workspace <WORKSPACE>`: report only the tasks of one Asana project
  (board)
  - `<WORKSPACE>`: name of a project of `my_info.md`
    `## Project to Asana Board Mapping`, ignoring the case, or an Asana project URL
  - Default: all the boards, also the ones that the section does not name
  - It does not limit the emails
- `--email_account <ACCOUNT>`: read the new emails of one mailbox
  - `<ACCOUNT>`: alias or address of a mailbox of `my_info.md`
    - `## Mail` gives the aliases
    - `## Mailboxes` gives the valid mailboxes
  - Default: `all`, i.e., all the mailboxes
  - If the account is not valid, stop and list the valid values
- `--since <DATE>`: first day of the emails, in the format `YYYY-MM-DD`
  - Default: 7 days before today

# Rules

- Read `.claude/skills/asana.rules.md` before the first step, at every run
  - If the file does not exist, stop and tell the user
- If this file and the rules disagree, follow the rules
  - Exception: an email does not need a link to a project, as `## Relevance`
    requires, since this skill looks for anything important
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`
- Do not ask questions during the run: report each unclear point in the output

# Importance

## Tasks

- Apply the first rule that matches:
  - `Priority` is `High`: important
  - `Priority` is `Low`: not important
  - **Fixed date**: important if the notes have a `Deadline:` line, or the date
    cannot move, e.g., anniversary, appointment, event, travel
  - **A person**: important if `LeadStatus` is one of:
    - `03.In_conversation`
    - `05.Meeting_being_arranged`
    - `06.Meeting_confirmed`
  - **Cost of delay**: important if a delay costs money or has a legal or health
    effect, e.g., payment, tax, visa, insurance, contract
  - Otherwise: not important
- `Priority` is often empty: never drop a task only for that

## Emails

- Skip a thread that is:
  - A newsletter or marketing mail
  - An Asana or a GitHub notification, since that tool tracks it
  - A calendar reply, e.g., `Accepted:`
  - Replaced by the sender, e.g., "PLEASE DISREGARD"
- A remaining thread is important if one of these is true:
  - A person asks us to reply or to act, and we did not answer
    - A draft is not an answer
  - It states a deadline or a meeting from today to 7 days from today
  - A delay costs money or has a legal or security effect, also from an automated
    sender, e.g., a failed payment or an account alert

# Workflow

## Read the Tasks

- Get `<TODAY>` with `date +%F`, and compute `<TOMORROW>`
- Call `search_tasks` with:
  - `assignee_any=me`, `completed=false`
  - `due_on_after` = the day before `<TODAY>`
  - `due_on_before` = the day after `<TOMORROW>`
  - `sort_by=due_date`, `sort_ascending=true`, `limit=100`
  - `opt_fields` =
    `name,notes,due_on,permalink_url,parent.name,parent.memberships.project.name,memberships.project.name,custom_fields.name,custom_fields.display_value`
- Keep only the tasks with `due_on` equal to `<TODAY>` or `<TOMORROW>`, since the
  bounds of the search can include other days
- Call `search_tasks` again with `due_on_before=<TODAY>`, to find the late tasks
  - Keep only the tasks with `due_on` before `<TODAY>`
- If a call returns 100 tasks, split it by project with `projects_any`
- With `--asana_workspace`:
  - Call `get_project`, as in `.claude/skills/asana.rules.md`
    `## Project to Asana Board Mapping`
  - Keep the tasks of the project, and the sub-tasks of its tasks
- Rate each task, as in `# Importance`
  - If the fields and the notes are not enough, read the comments with
    `get_task_stories`

## Read the Emails

- Follow `.claude/skills/asana.rules.md`:
  - `## Mailboxes`
  - `## Read-Only Access`
  - `## Large Results`
- Call `list_threads` for each mailbox of `--email_account`, with
  `start_date=<SINCE>`
  - Include the sent mail
  - Follow the pagination until all the threads are read
- Triage with the snippets, then call `get_thread` for each candidate
  - Find the last message, and who must act next
- Rate each thread, as in `# Importance`

## Check What Asana Tracks

- For each important thread, call `search_tasks` on all the boards and all the
  assignees, open and completed tasks:
  - With `text` = the marker `[gmail:<MESSAGE_ID>]`
  - Then with the name of the sender, the company, and the topic
- Match the thread as in `.claude/skills/asana.rules.md`
  `## Match to an Existing Task`
- The thread is not tracked if:
  - No task matches
  - The matching task was completed before the last message
  - The matching open task is due after the deadline of the email
- If you are not sure of a match, list the thread as not tracked, and name the
  candidate task

## Write the Report

- Write the report to `tmp.asana.urgent_tasks.md` in the current directory
  - With `--asana_workspace`, the name is `tmp.asana.urgent_tasks.<INPUT_REF>.md`, as
    in `.claude/skills/skill_runtime.rules.md` `### Name the Output File`
  - Do not `git add` it, since it holds private data
- Use this format, and write `- None` in an empty section
  ```markdown
  # Urgent Tasks on <TODAY>

  - Generated by `.claude/skills/asana.urgent_tasks/SKILL.md`

  ## Due Today

  - <TASK_NAME> (<PROJECT>)
    - <TASK_URL>
    - **Why**: <REASON>
    - **Next**: <ACTION>

  ## Due Tomorrow

  ## Not Tracked in Asana

  - <SUBJECT> (<SENDER>, <DATE>, <MAILBOX>)
    - **Why**: <REASON>
    - **Add**: `/asana.add <ACTIVITY> by <DUE_DATE>`

  ## Due but Not Important

  - <TASK_NAME> (due <DUE_DATE>)

  ## Coverage

  - **Late tasks**: <N> open, <M> important
  - **Emails**: <N> threads since <SINCE> from <MAILBOXES>
  - **Not checked**: <WHAT_FAILED>
  ```
- Order the due tasks by rule: `Priority` `High`, fixed date, person, cost of
  delay
- Take `<DUE_DATE>` from `.claude/skills/asana.rules.md` `## Time to Execute`
- Name each late important task under `Late tasks`
- Print the report and its path

# Constraints

- Call no Asana write tool
- Do not send, draft, label, archive, or trash an email
- Never hard-code a project ID, an email address, or a person name
- If a mailbox or a search fails, continue, and report it under `Not checked`
  - Never write `- None` in a section that was not checked

# Examples

- **Bad** (no reason, so the user cannot judge the rating)
  ```markdown
  - Send flowers
  ```
- **Good**
  ```markdown
  - Send anniversary flowers (GP_Household)
    - <TASK_URL>
    - **Why**: fixed date, the anniversary cannot move
    - **Next**: order the flowers today
  ```

# Verification

- [ ] The report is in `tmp.asana.urgent_tasks.md`, or
      `tmp.asana.urgent_tasks.<INPUT_REF>.md`, and has the line
      `Generated by .claude/skills/asana.urgent_tasks/SKILL.md`
- [ ] Every task under `Due Today` and `Due Tomorrow` is open, assigned to me, and
      has that due date
- [ ] Every due task is in one of the three task sections
- [ ] Every important task and every untracked email has a `Why`
- [ ] Every task has an Asana link, except under `Due but Not Important`
- [ ] No Asana write call happened, and no mailbox changed
