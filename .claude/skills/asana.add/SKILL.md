---
description: Add a to-do to Asana, updating a task that exists or creating a new one
model: sonnet
argument-hint: "<QUERY> [--workspace <WORKSPACE>] [--only_plan]"
---

# Goal

- Record in Asana one thing to do, given in free text, e.g.,
  - `/asana.add Review the draft of the onboarding doc by Friday`
- Propose the project, find the task that tracks the activity or propose a new
  one, and write after the user confirms
- For a request that changes many tasks, use `/asana.create_plan`

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Write the plan to `tmp.asana.add.<INPUT_REF>.md`, print it, then stop without
  executing the skill
  - The open points go under `Needs Decision`

# Rules

- Read `.claude/skills/asana.rules.md` before the first step, at every run
  - If the file does not exist, stop and tell the user
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`
- Add only what the query asks for, and never guess an assignee, a company, or a
  deadline
- To ask the user a question, follow
  `.claude/skills/asana.rules.md` `# Questions to the User`

# Arguments

- `<QUERY>`: what there is to do
  - If it is missing, ask the user
- `--workspace <WORKSPACE>`: name or URL of the project (board) of the to-do
  - Default: inferred from the query, as in `## Propose the Project`
- `--only_plan`: write and print the plan, and stop

# Workflow

## Parse the Query

- Record:
  - The activity, as a verb and an object
  - The values that the query gives, e.g., project, date, assignee, status, links
- Get today with `date +%F`, to resolve relative dates, e.g., "next Friday"
- If the query has two or more activities, run the next steps for each one

## Propose the Project

- Read `my_info.md`, as in `.claude/skills/asana.rules.md`
  `# Repository Settings`
- Read the mapping file, as in `## Project to Asana Board Mapping`
- The candidates are the projects of the mapping file and the other projects of
  `my_info.md` `## Project to Asana Board Mapping`
  - The "workspace" of a to-do is its project (board)
  - The Asana workspace is the `/1/<WORKSPACE_GID>/` segment of the project URL
- With `--workspace`, use that project, and do not infer one
  - If it is not a candidate, find it with `search_objects` by name
  - If it matches none, or two or more projects, ask the user
- Otherwise choose the project with the first rule that matches:
  - The query names it
  - The query has one of its signals, as in `## Project Signals`, e.g., a person,
    a repo, or a document
  - One of its tasks has the same topic, as in `## Find the Task`
  - Its name or its sections fit the topic
- If no project matches, or two or more tie, ask the user to choose among the
  candidates
  - Do not propose a project that is not a candidate
- Load the Asana tools with `ToolSearch` if their schemas are not available
- Call `get_project` with the sections, the members, and the custom fields, before
  any other call on the project

## Find the Task

- Run `search_tasks` with 2 or 3 wordings of the activity, in the project, then in
  the whole workspace
  - Include the completed tasks
- If the matching task is in another candidate project, propose that project, and
  say why
  - With `--workspace`, keep its project, and put the matching task under
    `Needs Decision`
- Read each close task with `get_task`, including its comments and sub-tasks
- Choose the action:

  | The query and the board                        | Action                  |
  | ---------------------------------------------- | ----------------------- |
  | Same activity, with a new fact, date, or state | Update the task         |
  | One step of the activity of a task             | Add a sub-task to it    |
  | Same activity, with nothing new                | Print the link, and stop |
  | No task matches                                | Create a task           |
  | Two or more tasks fit                          | `Needs Decision`        |
  | Only a completed task matches                  | `Needs Decision`        |

## Write the Plan

- Create `tmp.asana.add.<INPUT_REF>.md` in the current dir
  - `<INPUT_REF>` comes from `<QUERY>`, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`
- Follow the template `.claude/templates/asana_plan.template.md`, with these
  changes:
  - `<SKILL_FILE>` is `.claude/skills/asana.add/SKILL.md`
  - Replace the lines `Mailboxes`, `Window`, and `Emails read` with
    `**Query**: <QUERY>`
  - Omit the `**Email**` and `**Source**` lines
- Follow `.claude/skills/asana.rules.md` `## Plan Content`, `## Plan Format`, and
  `## Privacy`
- For a new task, set the fields as in `## Create a New Task`, `## Sub-tasks`,
  `# Task Types`, `# Work Status`, `# Lead Status`, `## Time to Execute`, and
  `## TODO Comment`
  - The query takes the place of the email in these rules
  - "Me" or "I" in the query is the user of `get_me`
- For a task that exists, take each old value from the board, and follow
  `## Changes to Existing Tasks`, `## Sub-tasks`, and `## Late Tasks`
  - The query overrides these rules only for what it names, e.g., a rename

## Ask for Confirmation

- Ask as in `.claude/skills/skill_runtime.rules.md` section "Ask the User"
- `## Draft`: the plan
  - Give the project and the reason of the choice
  - Give each task in the format of `.claude/skills/asana.apply_tasks/SKILL.md`
    `### Preview the Task`, in a `text` block
  - List the similar tasks that were not chosen, with their links
- `## Questions`: one question per open point of `Needs Decision`, then what to do
  with the plan, with these options
  ```text
  1. Apply
  2. Change the project, the task, or a value
  3. Stop
  ```
- On a change, repeat the steps that it affects, update the plan file, print the
  reply, and ask again
- Do not apply an item with an open point

## Apply the Plan

- One approval covers all the items of the plan
- For each task, follow `.claude/skills/asana.apply_tasks/SKILL.md`:
  - `### Check the Current State`
  - `### Apply the Changes`
  - `### Print the Link and Record the Result`
  - `## Handle Errors`
- If the current state differs from the plan, e.g., a similar task is new or an old
  value changed, show it and ask again
- Record the result in the plan, as in `.claude/skills/skill_runtime.rules.md`
  section "Keep the Plan Updated"
- Set the `Status` line of the plan

## Report

- Print each created or updated task as `<TITLE>: <LINK>`, one per line
  - `<TITLE>`: the name of the task
  - `<LINK>`: its `permalink_url`, as a plain URL and not a markdown link
  - Indent each sub-task under its parent task
  - Use this format also for any other task that the skill names with its link,
    e.g., a similar task, or a task with nothing new
  - It replaces the format of `.claude/skills/asana.apply_tasks/SKILL.md`
    `### Print the Link and Record the Result`
  ```text
  Write the onboarding doc: <TASK_URL>
    Review the draft of the onboarding doc: <SUBTASK_URL>
  ```
- Print what was not written, with the reason
- Print the path of the plan

# Constraints

- Make no Asana write call before the user replies `Apply`, as in
  `.claude/skills/asana.rules.md` `## Approval Gate`
- Never delete or complete a task, unless the query asks to complete it, as in
  `.claude/skills/asana.rules.md` `# Completed Tasks`
  - A deletion is never allowed
- Do not send messages or edit documents outside Asana
- Do not `git add` or commit the plan

# Examples

- **Bad** (the task is created at once, with no search and a guessed due date)
  ```text
  Created: Review the onboarding doc (due tomorrow)
  ```
- **Good** (the project has a reason, the existing task is reused, and the user
  decides)
  ```text
  ## Draft
  Project: <PROJECT> (the query names the onboarding doc of this project)
  [1/1] UPDATE: Write the onboarding doc
    Link: <TASK_URL>
    New sub-tasks:
      - Review the draft of the onboarding doc (due <YYYY-MM-DD>, <ASSIGNEE>)

  ## Questions
  The plan is not applied yet. What should I do?
  Select:
  1. Apply
  2. Change the project, the task, or a value
  3. Stop
  ```

# Verification

- [ ] The plan is in `tmp.asana.add.<INPUT_REF>.md` in the current dir, and has the
      line `Generated by .claude/skills/asana.add/SKILL.md`
- [ ] The project is the one of `--workspace`, or a candidate of
      `my_info.md` with a stated reason
- [ ] `search_tasks` ran before each new task
- [ ] Every item that changes a task has its Asana link and the old value
- [ ] `--only_plan` (check only this item and the first one): no Asana write call
      happened
- [ ] The plan was printed and approved before the first write
- [ ] Each processed item of the plan has its status and its notes
- [ ] Each task that the report names has the format `<TITLE>: <LINK>`
- [ ] A second run of the same query adds no duplicate task, sub-task, or comment
