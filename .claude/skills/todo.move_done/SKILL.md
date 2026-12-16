---
description: Move completed tasks under the DONE stage of their todos.md, keeping their topic
model: haiku
argument-hint: "(no arguments)"
---

# Goal

- Find every completed task (`### [x] <Title>`) outside `# DONE` in each
  `<dir>/todos.md` found in the repo (`find . -name todos.md`)
- Move each to the `# DONE` section of the same file, under `## <Topic> (DONE)` if
  it has a topic
- Leave in-progress (`[ ]`, `[.]`) tasks and nested checklist items untouched
- No task leaves its `todos.md`: there is no archive file

# References

- `.claude/skills/todo.rules.md`: defines the H1 stage / H2 topic / H3 task
  organization and section "DONE Section"

# Workflow

## Load the Conventions

- Read `.claude/skills/todo.rules.md`
- Find every `<dir>/todos.md` in the repo

## Find Completed Tasks

- Find every H3 header matching exactly `### [x] <Title>` outside the `# DONE`
  section of each file
  - Do NOT move `### [ ]`, `### [.]`, or other markers
  - Do NOT move nested items like `- [x] ...`: they are subtask progress in a task
    that is not done
- Capture each full task block: the header line through the line before the next
  H1/H2/H3 header

## Determine the Target Topic

- Use the enclosing H2 header of the same stage, without its `(<Stage>)` suffix
- A task with no H2 has no topic: do not infer one

## Move the Tasks

- For each completed task, in file order:
  - Cut the block, closing the blank line gap so spacing stays normal
  - With a topic, append the block, unchanged, under `## <Topic> (DONE)` in the
    `# DONE` section
  - With no topic, insert the block directly under `# DONE`, before its first H2
  - If `# DONE` is missing, add it at the end of the file
  - If the H2 of the topic is missing, add it at the end of the `# DONE` section
  - Remove the H2 headers left with no task

## Report

- List each moved task as `<Title> (<file>) -> # DONE / <Topic>`
  - Leave out `/ <Topic>` for a task with no topic

# Verification

- [ ] No `### [x] ...` task remains outside the `# DONE` section
- [ ] Each moved task is in the `# DONE` section of the file that it started in:
      under `## <Topic> (DONE)` if it had a topic, before the first H2 if not
- [ ] No `[ ]`, `[.]`, or nested `- [x]` item was moved or altered
- [ ] Task content (title, body) is unchanged
- [ ] No `DONE.md` file was created or changed
- [ ] Each file keeps valid markdown structure (no orphaned headers, no broken
      spacing)
