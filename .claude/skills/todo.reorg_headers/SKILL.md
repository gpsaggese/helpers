---
description: Reorganize every todos.md so tasks are under stages and topics are uniform
model: haiku
argument-hint: "(no arguments)"
---

# Goal

- Give each `<dir>/todos.md` its levels: H1 stage, optional H2 topic, H3 task
- Align the H2 topic headers of each file
- Merge duplicate or overlapping topics, and keep each topic in a single file
- Move each H3 task that is under the wrong H2 topic to the correct one, without
  moving it out of its H1 stage
- Normalize every H3 task header to carry a checkbox marker, without changing
  markers that already exist

# References

- `.claude/skills/todo.rules.md`: defines the H1 stage / optional H2 topic / H3 task
  organization and section "TODO Files"

# Workflow

## Load the Conventions

- Read `.claude/skills/todo.rules.md`
- Find every `<dir>/todos.md` in the repo (`find . -name todos.md`)
- Record the bare topics of the H2 headers of each file, in order of first
  appearance

## Fix the Header Levels

- Apply `.claude/skills/todo.rules.md` section "Header Levels"
  - A marked header at H1 or H2 (e.g., `# [x] Task9`) is a task: demote it to H3,
    and demote the headers in its body by the same number of levels
  - An H1 that is not a stage and has no marker (e.g., `# Book springer`) is a
    topic: turn it into `## <Topic> (<Stage>)`
  - Put a task with no stage under `# DONE` if it is marked `[x]`, under `# BACKLOG`
    otherwise
  - Leave a task with no topic as it is: do not add one
- Add `# BACKLOG` and `# DONE` to a file that lacks them
- Show the user the proposed changes and wait for confirmation before you
  restructure a file

## Reconcile the Topics

- In each file, compare the H2 headers of all the stages
  - For the same topic with a different case or spelling, use one spelling
  - If a topic clearly restates or overlaps another one of the file (e.g. "Build &
    Infrastructure" vs "Build is green"), merge: rename its header and fold its tasks
    under that topic
  - Placeholder headers with no descriptive name (e.g. `## ?`) are never kept:
    move each of their tasks under a topic that fits, or leave it with no topic
  - Otherwise keep it as its own H2
- A topic found in two `todos.md` files belongs to the file in the dir of its code:
  ask the user before moving its tasks there
- Do not guess on an ambiguous case: list it and ask the user before proceeding

## File Tasks Under the Correct Topic

- Within each H1 stage/section, for every H3 task under an H2 topic:
  - Determine its topic from the enclosing H2 header
  - If the task's content clearly belongs to a different topic of the file than its
    current header, move the task block there instead
  - Move only within the same H1 stage: never move a task from `BACKLOG` into
    `HIGH PRIORITY` as part of this reorg
  - Order the H2 headers within each H1 stage/section by the topic order of the file;
    drop any header left with zero tasks after moves
- Keep every moved task block (title, checkbox marker, body) byte-for-byte unchanged
  except for its position and header level

## Normalize Task Checkboxes

- For every H3 header `### <Title>` with no `[ ]`, `[x]`, or `[.]` marker,
  rewrite it to `### [ ] <Title>`
- Leave `### [x] ...`, `### [.] ...`, or any other existing marker exactly as it is

## Ask User
- Ask as in `.claude/skills/skill_runtime.rules.md` section "Ask the User"
- List each ambiguous case and ask the user how to resolve it
- Do not make decisions unless you are certain

## Report

- List every topic merge and every topic moved between files
- List every task moved, as `<Title> (<file>, <H1 stage>): <old H2> -> <new H2>`
- List every checkbox added, as `<Title> (<file>)`

# Verification

- [ ] Every H1 is a stage, every H2 a topic, and every task an H3
- [ ] No topic was added to a task that had none
- [ ] Every file has `# BACKLOG` and `# DONE`
- [ ] Each topic has one spelling and appears in only one `todos.md`
- [ ] No H2 header is left with zero H3 tasks under it
- [ ] Every task that started under a stage still sits under it
- [ ] Every H3 task header carries a `[ ]`, `[x]`, or `[.]` marker; markers that
      existed before the reorg are unchanged
- [ ] Task content (title, body) is unchanged aside from position and header level
