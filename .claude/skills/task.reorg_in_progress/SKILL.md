---
description: Reorganize every todos.md so in-progress tasks, not-started tasks, and mislabeled area headers sit under the right H1 stage
model: haiku
argument-hint: "(no arguments)"
---

# Goal

- Move every `### [.] <Title>` task (in progress) into the `# IN PROGRESS`
  section, under its area's `(IN PROGRESS)` H2 if it has an area
- Move every `### [ ] <Title>` task (not started) under `# IN PROGRESS` into
  `# BACKLOG`, under its area's `(BACKLOG)` H2 if it has an area
- Move any H2 area whose `(<Stage>)` suffix does not match its enclosing H1 to the
  H1 that the suffix names, with all its tasks
- Leave `### [x] ...` tasks and nested checklist items (`- [ ]`, `- [x]`, `- [.]`)
  untouched

# References

- `.claude/skills/task.rules.md`: defines the H1 stage / H2 area / H3 task
  organization and the `## <Area> (<Stage>)` header convention

# Workflow

## Load the Conventions

- Read `.claude/skills/task.rules.md`
- Run the skill once per `<dir>/todos.md` found in the repo
  (`find . -name todos.md`)
- Identify the H1 stage headers of the file (e.g., `# IN PROGRESS`,
  `# HIGH PRIORITY`, `# BACKLOG`, `# ICEBOX`)
- When a move needs a stage that the file lacks, create its H1 in the order of
  `.claude/skills/task.rules.md`

## Phase 1: Refile Mislabeled H2 Areas

- Run this phase first. Fixing a misfiled area first keeps its tasks together,
  instead of letting Phases 2 and 3 split them across stages
- For every H2 header `## <Area> (<Stage>)`:
  - Compare `<Stage>` to the name of its enclosing H1
  - On mismatch, cut the entire H2 block (the header line through everything up to
    the next H2 or H1) and move it under the H1 that matches `<Stage>`
    - If an H2 with the same bare `<Area>` already exists under that H1, append the
      moved block's task content there and drop the duplicate header line, instead
      of creating a second header for the same area
    - Otherwise, insert the moved H2 block at the end of that H1's section (right
      before the next H1 header)
    - If `<Stage>` is not a stage of `.claude/skills/task.rules.md`, list the header
      and ask the user which stage to use
  - Keep the moved block's content (task titles, markers, bodies) byte-for-byte
    unchanged aside from its position
  - Example: `## Noesis (HIGH PRIORITY)` under `# IN PROGRESS` is cut and
    moved, with all its `### ...` tasks, under `# HIGH PRIORITY`

## Phase 2: Consolidate In-Progress Tasks

- For every `### [.] <Title>` task outside `# IN PROGRESS` (including one exposed
  by a Phase 1 move):
  - Find its enclosing H2's bare area name
  - Move the task block (the header line through the next H2, H3, or H1) under
    `## <Area> (IN PROGRESS)` in the `# IN PROGRESS` section
    - If that H2 does not exist yet under `# IN PROGRESS`, create it at the end of
      the section
  - With no area, move the block directly under `# IN PROGRESS`, before its first
    H2
  - If the task's original H2 is left with no task content, remove the empty H2
    header

## Phase 3: Demote Not-Started Tasks Out of In Progress

- For every `### [ ] <Title>` task under `# IN PROGRESS` after Phases 1 and 2:
  - Find its enclosing H2's bare area name
  - Move the task block under `## <Area> (BACKLOG)` in the `# BACKLOG` section
    - If that H2 does not exist yet under `# BACKLOG`, create it at the end of the
      section
  - With no area, move the block directly under `# BACKLOG`, before its first H2
  - If the task's original H2 under `# IN PROGRESS` is left with no task content,
    remove the empty H2 header

## Leave Untouched

- `### [x] ...` tasks (handled by `task.move_done`, not this skill)
- Nested checklist items (`- [ ]`, `- [x]`, `- [.]`) inside a task body: these are
  subtask progress, not task headers
- Any H3 header with no `[ ]`, `[x]`, or `[.]` marker: flag it to the user, do not
  guess its marker

## Ask User

- Any H2 whose `(<Stage>)` suffix is not a known stage
- Any H3 task header with a marker other than `[ ]`, `[x]`, or `[.]`
- Any case where a task's bare area name does not clearly match an existing H2, and
  it is unclear whether to create a new area H2 or reuse a close match
- Do not guess: list the ambiguous item and ask before moving it

## Report

- List every H2 area block moved as `<Area>: <old H1> -> <new H1>`
- List every `[.]` task moved into IN PROGRESS as
  `<Title> (<old H2>) -> IN PROGRESS / <Area>`
- List every `[ ]` task demoted out of IN PROGRESS as `<Title> -> BACKLOG / <Area>`
- Leave out `/ <Area>` for a task with no area
- List every empty H2 header removed as a result of these moves

# Verification

- [ ] No `### [.] ...` task remains outside the `# IN PROGRESS` section
- [ ] No `### [ ] ...` task remains under the `# IN PROGRESS` section
- [ ] No H2 header has a `(<Stage>)` suffix that mismatches its enclosing H1
- [ ] No H2 header is left empty (zero task content) after the moves
- [ ] Every moved task with no area is before the first H2 of its stage
- [ ] `### [x] ...` tasks and nested checklist items are unchanged and in their
      original location
- [ ] Task content (title, body) is unchanged aside from its position
