---
description: Move the tasks of some topics from a TODO file into the <dir>/todos.md next to the code
model: haiku
argument-hint: "<FILE> <dir> <topic>[,<topic>...]"
---

# Goal

- Move every task of the given topics, in all stages, from `<FILE>` into
  `<dir>/todos.md`
  - `<FILE>` is a `todos.md` holding the topics of another dir, or an old single
    `todo_queue.md`
- Keep the stages, topics, markers, and task bodies unchanged

# References

- `.claude/skills/todo.rules.md` section "TODO Files": defines where the tasks of a
  topic live

# Workflow

## Load the Conventions

- Read `.claude/skills/todo.rules.md`
- Record the bare topics of the H2 headers of `<FILE>`
- Every passed topic must be in `<FILE>`. If not, list it and ask

## Find the Sections to Move

- For each stage (`# IN PROGRESS`, `# HIGH PRIORITY`, `# BACKLOG`, `# ICEBOX`,
  `# DONE`), find every `## <Topic> (<Stage>)` H2 of a passed topic
- Capture each section from its H2 header up to the next H1 or H2 header
  - Do not treat `#` lines inside fenced code blocks as headers
- Do not move `# TO REORG` content: run `todo.move_to_reorg` first

## Write the Target File

- If `<dir>/todos.md` already exists, merge the sections into it, by stage and by
  topic, without duplicating headers
- Otherwise create it with `# BACKLOG`, `# DONE`, and one H1 per other stage that
  has tasks, in the order IN PROGRESS, HIGH PRIORITY, BACKLOG, ICEBOX, DONE
- Under each stage, keep the H2 sections in their order in `<FILE>`, each header
  keeping its `(<Stage>)` suffix
- Run `git add <dir>/todos.md` right away

## Update the Source File

- Cut the moved sections from `<FILE>`, closing the blank line gaps
- Do not add a pointer: the TODO files are found with `find . -name todos.md`
- Do not delete `<FILE>`, even when it has no task left

# Ask User

- Ask as in `.claude/skills/skill_runtime.rules.md` section "Ask the User"
- A topic not in `<FILE>`
- A `<dir>` that does not exist or is outside the repos the user works in
- A topic that already has tasks in a third `todos.md`

# Report

- List each moved section as `<Topic> (<Stage>): <N> tasks -> <dir>/todos.md`

# Verification

- [ ] No `## <Topic> (<Stage>)` header of a moved topic remains in `<FILE>`
- [ ] Every line of the moved sections is in `<dir>/todos.md`, and no other line of
      `<FILE>` changed
- [ ] The task count in `<dir>/todos.md` grew by the count removed from `<FILE>`
- [ ] Every moved H2 is `## <Topic> (<Stage>)` under the H1 of that stage
- [ ] `<dir>/todos.md` is added to git
