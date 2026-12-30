---
description: Execute the next, or a named, `[ ]` task of a TODO file and track its marker
model: sonnet
argument-hint: "<FILE> [<TITLE>] [--only_plan] [--no_confirm]"
---

# Goal

- Select one task in the TODO file `<FILE>`, confirm it with the user, and
  execute it
  - The task that `<TITLE>` names, or else the first task marked `[ ]`
- Track the status of the task in `<FILE>`
  - `[.]`: as soon as the work on the task starts
  - `[x]` (done) or `[F]` (failed): as soon as the execution ends
- Move a done task to the `# DONE` section at the end of `<FILE>`

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Leave `<FILE>` unchanged, including the marker of the selected task

# No Confirm (`--no_confirm`)

- With `--no_confirm`, follow `.claude/skills/skill_runtime.rules.md` section
  "Skip Confirmations with `--no_confirm`"
- If the selected task has an unclear point, reset its marker to `[ ]`, add the
  open questions as notes under the task, report them, and stop

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Input Format

- `<FILE>` is a markdown file where each task is an H3 header, with a marker before
  the title, per `.claude/skills/todo.rules.md` section "Header Levels"
  ```markdown
  ### [ ] Expand the flow to have milestones for features

  - One milestone per file
  - Then a set of PRs can be generated for milestone

  ### [ ] Rename project to sw_project

  All the skills with topic `project` should be renamed to use `sw_project`
  instead of `project`
  ```
- `<TITLE>` (optional) is any part of the title of a task
  - It is all the text after `<FILE>` that is not an option, with or without
    quotes
  - E.g., `Task 3`, `Do this and that`, or `Task 3: Do this and that`
- A task is an H3 header whose text starts with a marker `[<C>]`
  - H1 headers are stages (e.g., `# BACKLOG`) and H2 headers are topics (e.g.,
    `## Unit tests (BACKLOG)`)
  - If a marked header is H1 or H2, tell the user and suggest `todo.reorg_headers`
  - Ignore the headers inside fenced code blocks
- The body of a task is the text from the line after its header to the line before
  the next header of the same or a higher level
- The markers follow `.claude/skills/skill_runtime.rules.md` section "Mark the
  Status", with these meanings
  - `[ ]`: not started
  - `[.]`: in progress, i.e., a run is working on the task
  - `[x]`: done and verified
  - `[F]`: failed, or done only in part
  - `[-]`: skip, the user does not want it
  - `[?]`: not sure, skip for now: the task has an open question
  - `[-]` and `[?]` are tags that the user sets: a run skips them without asking

# Workflow

## Select the Task

- Read `<FILE>` and list its tasks in file order
- Without `<TITLE>`, select the first task marked `[ ]`
  - Skip the tasks marked `[.]` (another run works on them), `[x]`, `[F]`, `[-]`,
    and `[?]`
  - If no task is marked `[ ]`, report it and stop
- With `<TITLE>`, select the task whose title contains `<TITLE>`
  - Ignore the case and the marker
  - Match whole words, so that `Task 3` does not match `Task 30`
  - A title equal to `<TITLE>` wins over a partial match, and a `[ ]` task wins
    over a task with another marker
  - If several tasks still match, list them and ask the user to pick one
  - If the task is marked `[-]` or `[?]`, report that it is skipped, and stop
    without asking
  - If the task is marked otherwise and not `[ ]`, report its marker and ask
    whether to run it
  - If no task matches, list the `[ ]` tasks and stop
  - With `--no_confirm`, stop instead of asking
- Mark the selected task `[.]` in `<FILE>` right away, before you read other files
  or ask any question
  - So another run does not select the same task
  - With `--only_plan`, leave the marker `[ ]`

## Confirm the Task

- Print the header line and the full body of the selected task, verbatim
- Read the files, dirs, skills, and code that the task names, to understand it
- List the unclear points of the task, e.g.,
  - The scope: which files, dirs, or repos to change
  - A choice between two or more ways to do the task
  - A name, a path, or a value that the task does not give
  - A term with more than one meaning
- Ask the user one question for each unclear point
  - Do not guess an answer
- Print the summary of the changes that you will make, in a few bullets
- Ask the user to confirm the task before you change any file
- If the task needs more than one PR, propose to split it into smaller tasks and
  ask the user how to continue
  - E.g., `.claude/skills/task.create_plan_for_feature/SKILL.md` breaks a
    feature into a sequence of PRs
- If the user rejects the task, reset its marker to `[ ]` and stop

## Execute the Task

- Execute the task
  - For each file type that you change, follow the conventions in
    `.claude/rules.md`
  - If a skill covers the task, follow it
    - E.g., `.claude/skills/coding.rename/SKILL.md` to rename an object,
      `.claude/skills/git.move/SKILL.md` to move a file
  - Do not change the other tasks of `<FILE>`
- Add the notes under the task, per `.claude/skills/skill_runtime.rules.md`
  section "Add Notes Under the Task"
  - Append the notes at the end of the task body, as nested bullets under a
    `- **Notes**:` bullet
  - Do not rewrite the title or the body of the task

## Verify the Result

- Check that each point of the task body is done
- Run the unit tests of the code that you changed
- Run `pre-commit.py` on the changed files and fix every reported error
- Grep the repo for the renamed, moved, or deleted objects, to confirm that no
  reference is left

## Mark the Result

- Set the final marker of the task in `<FILE>`, as soon as the execution ends
  - `[x]`: every point of the task is done and verified
  - `[F]`: the task cannot be done, or is done only in part: add a note with the
    reason and what is missing
  - Do not leave the marker `[.]` at the end of the run
- Move a task marked `[x]` to the `# DONE` section, per
  `.claude/skills/todo.rules.md` section "DONE Section"
- Print a report with
  - The title and the final marker of the task
  - The changed files
  - The title of the next open task in `<FILE>`, if any

# Conventions

- Follow `.claude/skills/todo.rules.md` for the structure of a TODO file
- Follow `.claude/skills/skill_runtime.rules.md` section "Keep the Plan Updated"
  for the markers and the notes

# Constraints

- Execute only one task per run
- Update the marker in `<FILE>` at each change of status, not at the end of the run
- Do not commit, push, or create a PR, unless the user asks
- Do not delete a task from `<FILE>`: a move to `# DONE` keeps it
- Do not run, mark, or move a task marked `[-]` or `[?]`, even if `<TITLE>` names
  it

# Examples

- **Bad** (the summary is far from the task, and the marker says nothing about
  the result)
  ```markdown
  ### [ ] Rename project to sw_project

  All the skills with topic `project` should be renamed to use `sw_project`

  ### [ ] Expand the flow to have milestones for features

  Result: renamed all the skills
  ```
- **Good** (the marker is `[x]`, the notes are under the task, and the task is in
  `# DONE`)
  ```markdown
  ### [ ] Expand the flow to have milestones for features

  # DONE

  ## sw_project (DONE)

  ### [x] Rename project to sw_project

  All the skills with topic `project` should be renamed to use `sw_project`

  - **Notes**:
    - Renamed the skills, the rules file, and the templates of topic `project`
    - Updated the references in `.claude/rules.md` and `docs/`
  ```
- **Good** (`<TITLE>` selects a task that is not the first open one)
  ```text
  > /todo.execute_next todos.md Rename project
  Selected: ### [ ] Rename project to sw_project
  ```
- **Bad** (no title matches, and the run takes another task instead)
  ```text
  > /todo.execute_next todos.md Delete project
  Selected: ### [ ] Expand the flow to have milestones for features
  ```
- **Good** (the marker is `[F]` and the note gives the reason)
  ```markdown
  ### [F] Rename project to sw_project

  All the skills with topic `project` should be renamed to use `sw_project`

  - **Notes**:
    - Failed: `sw_project` is already a topic in `.claude/skills/`, so the rename
      merges two topics. Decide how to merge them, then reset the marker to `[ ]`
  ```

# Verification

- [ ] `--no_confirm`: no question was asked, and each skipped action has a reason
- [ ] The selected task matches `<TITLE>`, or without `<TITLE>` is the first task
      of `<FILE>` marked `[ ]`, skipping the tasks marked `[-]` and `[?]`
- [ ] The task was marked `[.]` right after it was selected (unless `--only_plan`)
- [ ] The user confirmed the task before any file changed (unless `--no_confirm`)
- [ ] Each processed item of the plan has its status and its notes
- [ ] The final marker of the task is `[x]` or `[F]`, and matches the result
      (or `[ ]` if the user rejected the task)
- [ ] A task marked `[x]` is under `# DONE`, the last section of `<FILE>`
- [ ] The markers, titles, and bodies of the other tasks in `<FILE>` are unchanged
- [ ] The unit tests and `pre-commit.py` pass on the changed files
- [ ] No commit was made
