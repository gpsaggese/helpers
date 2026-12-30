---
description: Move the TO REORG tasks into a stage and topic, after user confirmation
model: haiku
argument-hint: "[--only_plan]"
---

# Goal

- Find every H3 task under `# TO REORG` in each `<dir>/todos.md`
- For each task, find its target H1 stage (from an optional `- Priority: <Stage>`
  line in the body, default `# BACKLOG`) and its target H2 topic if one fits (from
  the topics of all the `todos.md` files)
- Get explicit user confirmation of all proposed moves before changing the file
- Move each confirmed task under `## <Topic> (<Stage>)` in its H1 section of the file
  that holds the topic, stripping the used `Priority:` line
  - A task with no topic goes directly under the H1 of the same file
- Remove the `# TO REORG` header once it has no tasks left

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Write the plan to `tmp.todo.move_to_reorg.md`, then stop without executing the skill
  - Stop after "Propose the Moves"

# References

- `.claude/skills/todo.rules.md`: defines the H1 stage / H2 topic / H3 task
  organization, the `## <Topic> (<Stage>)` header convention, and section "TODO
  Files"

# Workflow

## Load the Conventions

- Read `.claude/skills/todo.rules.md`
- Find every `<dir>/todos.md` in the repo (`find . -name todos.md`)
- Record the bare topics of the H2 headers of each file: these are the known topics
- The only valid target stages are `# IN PROGRESS`, `# HIGH PRIORITY`, `# BACKLOG`,
  and `# ICEBOX`

## Find the Tasks to Reorg

- Find every H3 header under `# TO REORG` of each file
- Capture each full task block: the header line through everything before the
  next H1/H2/H3 header

## Determine the Target H1 Stage

- Find a `- Priority: <Stage>` line anywhere in the task body
  - Match `<Stage>` case-insensitively to a valid stage (e.g. `Icebox` ->
    `# ICEBOX`, `High Priority` -> `# HIGH PRIORITY`, `Backlog` ->
    `# BACKLOG`, `In Progress` -> `# IN PROGRESS`)
  - If `<Stage>` does not clearly match a stage, do not guess. List the task and ask
    the user which stage to use
- If there is no `- Priority:` line, propose `# BACKLOG` as the default. This is
  only a proposal and can be overridden at confirmation

## Determine the Target H2 Topic

- Match the task content against the known topics
  - When two topics fit equally, prefer the one in the same file
- If no topic is a plausible match, give the task no topic and keep it in the same
  file
  - Do not add a new topic unless the user asks

## Propose the Moves

- Before changing anything, print one line per task in the form:

  ```
  ### <Title> -> <dir>/todos.md ## <Topic> (<Stage>)
  ### <Title> -> <dir>/todos.md # <Stage>
  ```
  - The second form is for a task with no topic

- Group the list by target `<Stage>` so the user can scan it stage by stage
- Flag any task whose stage came from the default (no `Priority:` tag). It is a
  guess, not a tag-driven placement
- Stop and wait for explicit confirmation of the whole list, or corrections, before
  any edit to a `todos.md`

## Execute the Moves

- Only after confirmation, for each approved task in source order:
  - Remove the `- Priority: <Stage>` line and the blank line it leaves. The tag only
    routes the task out of `# TO REORG` and is not part of the normal task format
  - If the H3 header has no `[ ]`, `[x]`, or `[.]` marker, rewrite it to
    `### [ ] <Title>`. Leave an existing marker unchanged
  - Cut the task block from `# TO REORG`, closing the resulting blank line gap
  - Append the task block under `## <Topic> (<Stage>)` in the confirmed H1 section of
    the file that holds `<Topic>`
    - If that H1 is missing, create it in the order of
      `.claude/skills/todo.rules.md`
    - If that H2 does not exist under the target H1, create it at the end of the
      section
    - With no topic, insert the block in the confirmed H1 section of the same
      file, before its first H2
    - Keep tasks for the same topic together under one header
    - If the target file is new, `git add` it

## Clean Up

- After all confirmed tasks move, if a `# TO REORG` has no task content left, remove
  its header
- If some tasks stay unresolved (ambiguous stage), keep `# TO REORG` with
  only those tasks

# Ask User

- Ask as in `.claude/skills/skill_runtime.rules.md` section "Ask the User"
- Any task whose `Priority:` value does not match a stage. Do not guess
- The full proposed move list, before any file edit

# Report

- List each executed move as
  `<Title>: <source file> TO REORG -> <target file> ## <Topic> (<Stage>)`
  - Write `# <Stage>` as the target for a task with no topic
- List each task left in `# TO REORG` unresolved, and why
- State whether the `# TO REORG` header was removed or kept

# Verification

- [ ] No file edit happened before the user confirmed the proposed move list
- [ ] Every moved task with a topic sits under `## <Topic> (<Stage>)` in the file
      that holds the topic, and no topic is in two files
- [ ] Every moved task with no topic is before the first H2 of its stage
- [ ] Every moved task's H1 section matches its confirmed target stage
- [ ] No `- Priority:` line remains in any moved task
- [ ] Every H3 task header carries a `[ ]`, `[x]`, or `[.]` marker after the move
- [ ] Task content (title, body) is unchanged, aside from the removed `Priority:`
      line and its position
- [ ] `# TO REORG` is removed if empty, or kept with only unresolved tasks
- [ ] A new `todos.md` is added to git
