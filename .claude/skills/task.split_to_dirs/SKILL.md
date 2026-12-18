---
description: Move the tasks of some areas from a task file into the <dir>/tasks.md next to the code
model: haiku
argument-hint: "<FILE> <dir> <area>[,<area>...]"
---

# Goal

- Move every task of the given areas, in all stages, from `<FILE>` into
  `<dir>/tasks.md`
  - `<FILE>` is a `tasks.md` holding the areas of another dir, or an old single
    `todo_queue.md`
- Keep the stages, areas, markers, and task bodies unchanged

# References

- `.claude/skills/task.rules.md` section "Task Files": defines where the tasks of a
  area live

# Workflow

## Load the Conventions

- Read `.claude/skills/task.rules.md`
- Record the bare areas of the H2 headers of `<FILE>`
- Every passed area must be in `<FILE>`. If not, list it and ask

## Find the Sections to Move

- For each stage (`# IN PROGRESS`, `# HIGH PRIORITY`, `# BACKLOG`, `# ICEBOX`,
  `# DONE`), find every `## <Area> (<Stage>)` H2 of a passed area
- Capture each section from its H2 header up to the next H1 or H2 header
  - Do not treat `#` lines inside fenced code blocks as headers
- Do not move `# TO REORG` content: run `task.move_to_reorg` first

## Write the Target File

- If `<dir>/tasks.md` already exists, merge the sections into it, by stage and by
  area, without duplicating headers
- Otherwise create it with `# BACKLOG`, `# DONE`, and one H1 per other stage that
  has tasks, in the order IN PROGRESS, HIGH PRIORITY, BACKLOG, ICEBOX, DONE
- Under each stage, keep the H2 sections in their order in `<FILE>`, each header
  keeping its `(<Stage>)` suffix
- Run `git add <dir>/tasks.md` right away

## Update the Source File

- Cut the moved sections from `<FILE>`, closing the blank line gaps
- Do not add a pointer: the task files are found with `find . -name tasks.md`
- Do not delete `<FILE>`, even when it has no task left

# Ask User

- An area not in `<FILE>`
- A `<dir>` that does not exist or is outside the repos the user works in
- An area that already has tasks in a third `tasks.md`

# Report

- List each moved section as `<Area> (<Stage>): <N> tasks -> <dir>/tasks.md`

# Verification

- [ ] No `## <Area> (<Stage>)` header of a moved area remains in `<FILE>`
- [ ] Every line of the moved sections is in `<dir>/tasks.md`, and no other line of
      `<FILE>` changed
- [ ] The task count in `<dir>/tasks.md` grew by the count removed from `<FILE>`
- [ ] Every moved H2 is `## <Area> (<Stage>)` under the H1 of that stage
- [ ] `<dir>/tasks.md` is added to git
