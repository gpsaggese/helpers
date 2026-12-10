---
description: Move the tasks of some topics from todo_queue.md into a <dir>/todos.md next to the code, leaving a pointer in the # COMPONENT TODOS section
model: haiku
argument-hint: "<dir> <topic>[,<topic>...]"
---

# Goal

- Move every task of the given topics, in all stages, from `todo_queue.md` into
  `<dir>/todos.md`
- Keep the stages, topics, markers, and task bodies unchanged
- Leave one pointer per file in the `# COMPONENT TODOS` section of `todo_queue.md`

# References

- `.claude/skills/todo.rules.md` section "Component TODOs": defines the format of
  `<dir>/todos.md` and of the pointer

# Workflow

## Load the Conventions

- Read `.claude/skills/todo.rules.md`
- Read `todo_queue.md`'s `# ALL TOPICS` and record the ordered topics
- Every passed topic must be in `# ALL TOPICS`. If not, list it and ask

## Find the Sections to Move

- For each stage (`# IN PROGRESS`, `# HIGH PRIORITY`, `# BACKLOG`, `# ICEBOX`), find
  every `## <Topic> (<Stage>)` H2 of a passed topic
- Capture each section from its H2 header up to the next H1 or H2 header
  - Do not treat `#` lines inside fenced code blocks as headers
- Do not move `# TO REORG` content: run `todo.move_to_reorg` first

## Write the Component File

- If `<dir>/todos.md` already exists, merge the sections into it, by stage and by
  topic, without duplicating headers
- Otherwise create it with one H1 per stage that has tasks, in the order IN PROGRESS,
  HIGH PRIORITY, BACKLOG, ICEBOX
- Under each stage, put the H2 sections in `# ALL TOPICS` order, each header keeping
  its `(<Stage>)` suffix
- Run `git add <dir>/todos.md` right away

## Update the Queue

- Cut the moved sections from `todo_queue.md`, closing the blank line gaps
- Add or extend the pointer in the `# COMPONENT TODOS` section, placed right before
  `# ALL TOPICS`, as one line per file
  ```
  - [`<dir>/todos.md`](<dir>/todos.md): <topic>, <topic>
  ```
- Never change `# ALL TOPICS`: the topics stay canonical there and in `DONE.md`

# Ask User

- A topic not in `# ALL TOPICS`
- A `<dir>` that does not exist or is outside the repos the user works in
- A topic already listed under a different file in `# COMPONENT TODOS`

# Report

- List each moved section as `<Topic> (<Stage>): <N> tasks -> <dir>/todos.md`
- State the pointer line added or updated

# Verification

- [ ] No `## <Topic> (<Stage>)` header of a moved topic remains in `todo_queue.md`
- [ ] Every line of the moved sections is in `<dir>/todos.md`, and no other line of
      `todo_queue.md` changed, besides the pointer
- [ ] The task count in `<dir>/todos.md` equals the count removed from the queue
- [ ] `<dir>/todos.md` has no `# ALL TOPICS`, and every H2 is `## <Topic> (<Stage>)`
      under the H1 of that stage
- [ ] The pointer lists exactly the topics held by the file
- [ ] `<dir>/todos.md` is added to git
