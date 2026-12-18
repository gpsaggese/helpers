# TODO Files

## Summary

- This document describes how we track TODOs in markdown files, one `todos.md` per
  dir, and the skills that maintain them
- These files are for personal and agent-executable tasks
  - Team work is tracked in GitHub and Asana
  - See [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md)
    for what goes in Asana
- The skills do the bookkeeping (execute, triage, reorganize), so that the
  files stay readable
- The file format is defined in
  [`todo.rules.md`](/.claude/skills/todo.rules.md): this document does not repeat it

## File Layout

- The tasks of a topic live in `<dir>/todos.md`, next to the code that the topic is
  about
  - E.g., the tasks of `notes_to_pdf.py` are in
    `dev_scripts_helpers/documentation/todos.md`
  - There is no single file with all the TODOs, and no master list of topics
  - A topic has its tasks in only one `todos.md`
- To list the files and their topics
  ```bash
  > find . -name todos.md
  > grep -r '^## ' --include=todos.md .
  ```
- Each file uses these header levels
  - H1: the stage of execution
  - H2: the topic, written `## <Topic> (<Stage>)`, which is optional
  - H3: the task, written `### [<marker>] <Title>`
- A task is always an H3, under a stage
  - A task with no topic goes before the first H2 of its stage
- The stages, from the most to the least urgent
  - `# IN PROGRESS`: tasks being worked on
  - `# HIGH PRIORITY`: tasks to execute soon
  - `# BACKLOG`: tasks ready to execute
  - `# ICEBOX`: low-priority or not completely specified tasks
  - `# TO REORG`: inbox for tasks not filed yet
  - `# DONE`: completed tasks, always the last section of the file
- Every file has at least `# BACKLOG` and `# DONE`, even when they are empty
- Completed tasks stay in their `todos.md`: there is no archive file
- The task markers (`[ ]`, `[.]`, `[x]`, `[F]`, `[-]`, `[?]`) are defined in section
  _"Mark the Status"_ of
  [`skill_runtime.rules.md`](/.claude/skills/skill_runtime.rules.md#mark-the-status)
  - `todo.execute_next` selects only a `[ ]` task
  - It skips a `[-]` (skip) or a `[?]` (not sure, skip for now) task without asking

## Task Lifecycle

```text
# TO REORG --todo.move_to_reorg--> # BACKLOG / HIGH PRIORITY / ICEBOX
    --todo.execute_next--> [.] in progress --> [x] done, under # DONE
                                           \-> [F] failed --fix, reset to [ ]--> back
```

- A task has one owner at a time
  - The `[.]` marker tells other runs not to pick it up

## Capture a Task

- Run `/todo.add "<PROBLEM>"` to write the task from the issue template
  - The skill proposes the file, the stage, and the topic if one fits, and waits
    for you
- To capture a task by hand, follow the steps below
- [ ] Add the task as an H3 under `# TO REORG` of the `todos.md` closest to the code
  ```markdown
  ### Write the README of the notes_to_pdf.py tool

  - Priority: High Priority
  - Cover the options and one example
  ```
- [ ] Add a `- Priority: <Stage>` line to place it in a stage other than
      `# BACKLOG`
  - Accepted values: `In Progress`, `High Priority`, `Backlog`, `Icebox`
- [ ] Skip the marker and the topic: the triage adds the marker, and a topic if
      one fits
- Do not file the task by hand under a stage and topic when you are in a hurry
  - Capturing under `# TO REORG` is faster and the skill files it consistently

## Triage the Inbox

- Run `/todo.move_to_reorg` to file the tasks of every `# TO REORG`
  - The skill finds the stage from the `Priority:` line, with `# BACKLOG` as the
    default
  - The skill finds the topic by matching the task with the topics of all the
    `todos.md` files
  - A task moves to the file that holds its topic
  - A task that fits no topic stays in its file, with no topic
- The skill prints the proposed moves and waits for you
  ```
  ### Write the README of the notes_to_pdf.py tool
      -> dev_scripts_helpers/documentation/todos.md ## notes_to_pdf.py (HIGH PRIORITY)
  ```
  - Tasks placed by the default stage are flagged as guesses
- Review the list, correct it, then confirm
  - Nothing changes in the file before the confirmation
- After the move
  - The `Priority:` line is removed
  - A task without a marker gets `[ ]`
  - An empty `# TO REORG` is removed
- Use `--only_plan` to write the proposed moves to `todo.move_to_reorg.md` and
  stop

## Execute a Task

- Run `/todo.execute_next <dir>/todos.md` to execute the first `[ ]` task of the file
  - Add part of a title to execute that task instead
    ```
    /todo.execute_next <dir>/todos.md Task 3: Do this and that
    ```
  - Options
    - `--only_plan`: write the plan to `todo.execute_next.<INPUT_REF>.md` and stop,
      leaving the file unchanged
    - `--no_confirm`: skip the questions; if a point is unclear, reset the task to
      `[ ]`, add the questions as notes, and stop
- The steps of a run
  - [ ] Select the task (named, or the first `[ ]`) and mark it `[.]` right away
  - [ ] Print the task and read what it names
  - [ ] Ask one question for each unclear point
  - [ ] Print the summary of the changes and wait for your confirmation
  - [ ] Execute the task, using the skill that covers it when there is one
    - E.g., `coding.rename`, `git.move`
  - [ ] Verify: unit tests, `pre-commit.py`, and a grep for leftover references
  - [ ] Mark the task `[x]` or `[F]`, with notes under a `- **Notes**:` bullet
  - [ ] Move a `[x]` task to the `# DONE` section at the end of the file
- Each run executes one task and never commits, pushes, or opens a PR
  - Commit when you are happy with the result
- If you reject the task at the confirmation, it goes back to `[ ]`
- If the task needs more than one PR, split it first
  - `code_task.create_plan_for_feature` breaks a feature into a sequence of PRs
  - `code_task.create_specs_from_todos` writes the plan for a list of TODOs
- A `[F]` task keeps its notes
  - Fix the cause, reset the marker to `[ ]`, and run the skill again

## Close Completed Tasks

- `todo.execute_next` moves a `[x]` task under `# DONE` by itself
- For tasks that you marked by hand, run `/todo.move_done`
  - It moves each `### [x]` task under `# DONE` of the same file, under
    `## <Topic> (DONE)` if the task has a topic
- The skill does not move
  - Tasks with other markers
  - Nested checklist items (`- [x]`) of a task that is not done
- Task titles and bodies are copied unchanged

## Move Topics Between Files

- Run `/todo.split_to_dirs <FILE> <dir> <topic>[,<topic>...]` to move the tasks of
  some topics from `<FILE>` into `<dir>/todos.md`
  - Use it when code moves to another dir, or to migrate an old single
    `todo_queue.md`
- Stages, markers, and task bodies are unchanged

## Keep the Files Tidy

- Run the skills below when the files drift, e.g., after many manual edits
  - Each skill works on every `todos.md` in the repo
- Suggested order
  - [ ] `/todo.move_to_reorg`: empty the inbox
  - [ ] `/todo.reorg_headers`: align topics and markers
  - [ ] `/todo.reorg_in_progress`: align the stage with the marker
  - [ ] `/todo.move_done`: move what is finished to `# DONE`
- Run `/todo.reorg_headers` before `/todo.reorg_in_progress`
  - The first adds the missing `[ ]` markers, which the second needs to decide the
    stage
- What each skill fixes
  - `todo.reorg_headers`
    - Restores the H1 stage / H3 task levels, after you confirm
    - Gives each topic one spelling and one file
    - Merges duplicate or overlapping topics
    - Moves a task under the wrong topic to the right one, never out of its stage
    - Adds `[ ]` to a task without a marker
  - `todo.reorg_in_progress`
    - Refiles a topic whose `(<Stage>)` suffix does not match its H1
    - Moves every `[.]` task to `# IN PROGRESS`
    - Moves every `[ ]` task out of `# IN PROGRESS` to `# BACKLOG`
- All these skills ask you before guessing
  - E.g., an unknown stage, an ambiguous topic, or a marker that is not
    `[ ]`, `[.]`, or `[x]`
- None of them rewrites a title or a body, except for the position

## Handle TODOs in Code

- The `todos.md` files hold tasks; `TODO(ai_gp)` comments hold fixes inside a file
- The flow
  - [ ] `/todo.annotate_with_ai <FILE>`: add a `TODO(ai_gp): Apply <RULE>` comment
        before each point that violates the rules for the file type
  - [ ] Review the TODOs and commit
  - [ ] `/todo.ai_gp <FILE>`: implement the TODOs
- Both skills work on any file type: `.claude/rules.md` maps the type to its rules
- `todo.ai_gp` also works on TODOs that you write by hand
  - `-> XYZ` in a TODO means "rename to XYZ"
  - A TODO is removed only when it is implemented
  - Options: `--only_plan` writes the plan to `todo.ai_gp.<INPUT_REF>.md` and stops
- Use `/todo.annotate_with_ai` after a large change to find the points to clean up

## Skills at a Glance

| Skill                    | Input                                           | What it does                                   |
| :----------------------- | :---------------------------------------------- | :--------------------------------------------- |
| `todo.add`               | `<TEXT>\|<FILE> [--repo <DIR>...]`              | Writes a task and places it in a `todos.md`    |
| `todo.move_to_reorg`     | `[--only_plan]`                                 | Files the tasks of `# TO REORG`, after confirm |
| `todo.execute_next`      | `<FILE> [<TITLE>] [--only_plan] [--no_confirm]` | Executes the next or the named task            |
| `todo.move_done`         | none                                            | Moves `[x]` tasks under `# DONE`               |
| `todo.split_to_dirs`     | `<FILE> <dir> <topic>[,<topic>...]`             | Moves topics into `<dir>/todos.md`             |
| `todo.reorg_headers`     | none                                            | Aligns topics and markers                      |
| `todo.reorg_in_progress` | none                                            | Aligns the stage with the marker               |
| `todo.annotate_with_ai`  | `<FILE>`                                        | Adds `TODO(ai_gp)` for rule violations         |
| `todo.ai_gp`             | `<FILE> [--only_plan]`                          | Implements `TODO(ai_gp)` items                 |

## Sources

- [`todo.rules.md`](/.claude/skills/todo.rules.md): format and location of
  `todos.md`
- [`skill_runtime.rules.md`](/.claude/skills/skill_runtime.rules.md): meaning of
  the markers and how to write notes under a task
- [`todo.add`](/.claude/skills/todo.add/SKILL.md): write and place a new task
- [`todo.split_to_dirs`](/.claude/skills/todo.split_to_dirs/SKILL.md): move topics
  between files
- [`todo.move_to_reorg`](/.claude/skills/todo.move_to_reorg/SKILL.md): file the inbox
- [`todo.execute_next`](/.claude/skills/todo.execute_next/SKILL.md): execute the
  next task
- [`todo.move_done`](/.claude/skills/todo.move_done/SKILL.md): move completed
  tasks to `# DONE`
- [`todo.reorg_headers`](/.claude/skills/todo.reorg_headers/SKILL.md): align topics
  and markers
- [`todo.reorg_in_progress`](/.claude/skills/todo.reorg_in_progress/SKILL.md): align
  stages with markers
- [`todo.annotate_with_ai`](/.claude/skills/todo.annotate_with_ai/SKILL.md): add
  `TODO(ai_gp)` items
- [`todo.ai_gp`](/.claude/skills/todo.ai_gp/SKILL.md): implement `TODO(ai_gp)` items
- [`all.ai_workflows.how_to_guide.md`](/docs/tools/ai/all.ai_workflows.how_to_guide.md):
  how to run a skill
