---
description: Move completed tasks under the DONE stage of their todos.md, keeping their topic
model: haiku
argument-hint: "(no arguments)"
---

# Goal

- Find every completed task (`### [x] <Title>`) outside `# DONE` in each
  `<dir>/todos.md` found in the repo (`find . -name todos.md`)
- Move each under `## <Topic> (DONE)` in the `# DONE` section of the same file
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

- Use the nearest enclosing H2 header, without its `(<Stage>)` suffix
- If there is no H2, infer the topic from the task's content against the topics of
  the file
- If no topic is a plausible match, do not guess: list the task and ask the user
  which topic to use

## Move the Tasks

- For each completed task, in file order:
  - Cut the block, closing the blank line gap so spacing stays normal
  - Append the block, unchanged, under `## <Topic> (DONE)` in the `# DONE` section
    - If `# DONE` is missing, add it at the end of the file
    - If the H2 is missing, add it at the end of the `# DONE` section
  - Remove the H2 headers left with no task

## Report

- List each moved task as `<Title> (<file>) -> # DONE / <Topic>`
- List separately any task that could not be confidently mapped to a topic, and why

# Verification

- [ ] No `### [x] ...` task remains outside the `# DONE` section
- [ ] Each moved task sits under `## <Topic> (DONE)`, in the `# DONE` section of the
      file that it started in
- [ ] No `[ ]`, `[.]`, or nested `- [x]` item was moved or altered
- [ ] Task content (title, body) is unchanged
- [ ] No `DONE.md` file was created or changed
- [ ] Each file keeps valid markdown structure (no orphaned headers, no broken
      spacing)
