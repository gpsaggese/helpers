# TODO Queue

## Summary

- This document describes how we track TODOs in a markdown queue file (e.g.,
  `todo_queue.md`) and the skills that maintain it
- The queue is for personal and agent-executable tasks
  - Team work is tracked in GitHub and Asana
  - See [`all.asana_process.how_to_guide.md`](/docs/work_organization/all.asana_process.how_to_guide.md)
    for what goes in Asana
- The skills do the bookkeeping (execute, triage, reorganize, archive), so that the
  file stays readable
- The file format is defined in
  [`todo.rules.md`](/.claude/skills/todo.rules.md): this document does not repeat it

## File Layout

- The queue is one markdown file with three levels
  - H1: the stage of execution
  - H2: the topic, written `## <Topic> (<Stage>)`
  - H3: the task, written `### [<marker>] <Title>`
- The stages, from the most to the least urgent
  - `# IN PROGRESS`: tasks being worked on
  - `# HIGH PRIORITY`: tasks to execute soon
  - `# BACKLOG`: tasks ready to execute
  - `# ICEBOX`: low-priority or not completely specified tasks
  - `# ALL TOPICS`: the canonical list of H2 topics (bare names, no stage suffix)
  - `# TO REORG`: inbox for tasks not filed yet
- `DONE.md` is the archive of completed tasks
  - It reuses the H2 topics of `# ALL TOPICS`
- The task markers
  - `[ ]`: not started
  - `[.]`: in progress
  - `[x]`: done and verified
  - `[F]`: failed, or done only in part

## Task Lifecycle

```text
# TO REORG --todo.move_to_reorg--> # BACKLOG / HIGH PRIORITY / ICEBOX
    --todo.execute_next--> [.] in progress --> [x] done --todo.move_done--> DONE.md
                                           \-> [F] failed --fix, reset to [ ]--> back
```

- A task has one owner at a time
  - The `[.]` marker tells other runs not to pick it up

## Capture a Task

- [ ] Add the task as an H3 under `# TO REORG`
  ```markdown
  ### Write the README of the notes_to_pdf.py tool

  - Priority: High Priority
  - Cover the options and one example
  ```
- [ ] Add a `- Priority: <Stage>` line to place it in a stage other than
      `# BACKLOG`
  - Accepted values: `In Progress`, `High Priority`, `Backlog`, `Icebox`
- [ ] Skip the marker and the topic: the triage adds them
- Do not file the task by hand under a stage and topic when you are in a hurry
  - Capturing under `# TO REORG` is faster and the skill files it consistently

## Triage the Inbox

- Run `/todo.move_to_reorg` to file the tasks of `# TO REORG`
  - The skill finds the stage from the `Priority:` line, with `# BACKLOG` as the
    default
  - The skill finds the topic by matching the task with `# ALL TOPICS`
- The skill prints the proposed moves and waits for you
  ```
  ### Write the README of the notes_to_pdf.py tool -> ## notes_to_pdf.py (HIGH PRIORITY)
  ```
  - Tasks placed by the default stage are flagged as guesses
- Review the list, correct it, then confirm
  - Nothing changes in the file before the confirmation
- After the move
  - The `Priority:` line is removed
  - A task without a marker gets `[ ]`
  - `# TO REORG` is removed if it is empty
- Use `--only_plan` to write the proposed moves to `todo.move_to_reorg.md` and
  stop

## Execute a Task

- Run `/todo.execute_next <FILE>` to execute the first `[ ]` task of the file
  - Options
    - `--only_plan`: write the plan to `todo.execute_next.<INPUT_REF>.md` and stop,
      leaving the file unchanged
    - `--no_confirm`: skip the questions; if a point is unclear, reset the task to
      `[ ]`, add the questions as notes, and stop
- The steps of a run
  - [ ] Select the first `[ ]` task and mark it `[.]` right away
  - [ ] Print the task and read what it names
  - [ ] Ask one question for each unclear point
  - [ ] Print the summary of the changes and wait for your confirmation
  - [ ] Execute the task, using the skill that covers it when there is one
    - E.g., `coding.rename`, `git.move`
  - [ ] Verify: unit tests, `pre-commit.py`, and a grep for leftover references
  - [ ] Mark the task `[x]` or `[F]`, with notes under a `- **Notes**:` bullet
- Each run executes one task and never commits, pushes, or opens a PR
  - Commit when you are happy with the result
- If you reject the task at the confirmation, it goes back to `[ ]`
- If the task needs more than one PR, split it first
  - `task.create_plan_for_feature` breaks a feature into a sequence of PRs
  - `task.create_specs_from_todos` writes the plan for a list of TODOs
- A `[F]` task keeps its notes
  - Fix the cause, reset the marker to `[ ]`, and run the skill again

## Archive Completed Tasks

- Run `/todo.move_done` to move each `### [x]` task from the queue to `DONE.md`
  - The task goes under the H2 topic of the queue, if it is in `# ALL TOPICS`
  - Otherwise the skill infers the topic, or asks you when no topic fits
- The skill does not move
  - Tasks with other markers
  - Nested checklist items (`- [x]`) of a task that is not done
- Task titles and bodies are copied unchanged

## Keep the Queue Tidy

- Run the skills below when the file drifts, e.g., after many manual edits
- Suggested order
  - [ ] `/todo.move_to_reorg`: empty the inbox
  - [ ] `/todo.reorg_headers`: align topics and markers
  - [ ] `/todo.reorg_in_progress`: align the stage with the marker
  - [ ] `/todo.move_done`: archive what is finished
- Run `/todo.reorg_headers` before `/todo.reorg_in_progress`
  - The first adds the missing `[ ]` markers, which the second needs to decide the
    stage
- What each skill fixes
  - `todo.reorg_headers`
    - Makes every H2 topic match `# ALL TOPICS`
    - Merges a duplicate topic or adds a new one to `# ALL TOPICS`
    - Moves each task under the right topic, never out of its stage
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

- The queue holds tasks; `TODO(ai_gp)` comments hold fixes inside a file
- The flow
  - [ ] `/todo.annotate_with_ai <FILE>`: add a `# TODO(ai_gp): Apply <RULE>` before
        each point that violates the rules for the file type
  - [ ] Review the TODOs and commit
  - [ ] `/todo.ai_gp <FILE>`: implement the TODOs
- `todo.ai_gp` also works on TODOs that you write by hand
  - `-> XYZ` in a TODO means "rename to XYZ"
  - A TODO is removed only when it is implemented
  - Options: `--only_plan` writes the plan to `todo.ai_gp.<INPUT_REF>.md` and stops
- Use `/todo.annotate_with_ai` after a large change to find the points to clean up

## Skills at a Glance

| Skill                    | Input                                 | What it does                                   |
| :----------------------- | :------------------------------------ | :--------------------------------------------- |
| `todo.move_to_reorg`     | `[--only_plan]`                       | Files the tasks of `# TO REORG`, after confirm |
| `todo.execute_next`      | `<FILE> [--only_plan] [--no_confirm]` | Executes the first `[ ]` task                  |
| `todo.move_done`         | none                                  | Moves `[x]` tasks to `DONE.md`                 |
| `todo.reorg_headers`     | none                                  | Aligns topics and markers                      |
| `todo.reorg_in_progress` | none                                  | Aligns the stage with the marker               |
| `todo.annotate_with_ai`  | `<FILE>`                              | Adds `TODO(ai_gp)` for rule violations         |
| `todo.ai_gp`             | `<FILE> [--only_plan]`                | Implements `TODO(ai_gp)` items                 |

## Sources

- [`todo.rules.md`](/.claude/skills/todo.rules.md): format of the queue file and of
  `DONE.md`
- [`plan.rules.md`](/.claude/skills/plan.rules.md): meaning of the markers and how
  to write notes under a task
- [`todo.move_to_reorg`](/.claude/skills/todo.move_to_reorg/SKILL.md): file the inbox
- [`todo.execute_next`](/.claude/skills/todo.execute_next/SKILL.md): execute the
  next task
- [`todo.move_done`](/.claude/skills/todo.move_done/SKILL.md): archive completed
  tasks
- [`todo.reorg_headers`](/.claude/skills/todo.reorg_headers/SKILL.md): align topics
  and markers
- [`todo.reorg_in_progress`](/.claude/skills/todo.reorg_in_progress/SKILL.md): align
  stages with markers
- [`todo.annotate_with_ai`](/.claude/skills/todo.annotate_with_ai/SKILL.md): add
  `TODO(ai_gp)` items
- [`todo.ai_gp`](/.claude/skills/todo.ai_gp/SKILL.md): implement `TODO(ai_gp)` items
- [`all.ai_workflows.how_to_guide.md`](/docs/tools/ai/all.ai_workflows.how_to_guide.md):
  how to run a skill
