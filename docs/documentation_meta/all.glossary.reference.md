# Glossary

- This document defines the terms used by the task, todo, and skill docs
  - Each term names one thing
  - Use the term as defined here in docs, skills, and plans

## Work Items

### todo

- A comment embedded in a target file, with the format `TODO(<USER>): <text>`
  - E.g., `// TODO(ai_gp): Do this and that`
- It can have a marker right after the colon
  - E.g., `# TODO(ai_gp): [?] Do we need this function?`
- It is handled by `todo.ai_gp` and `todo.annotate_with_ai`

### task

- A header `### [ ] <descr>` in a task file `tasks.md`, under a stage (`#`) and an
  optional area (`##`)
  - E.g., `### [ ] Finish dev_scripts_helpers/ai/README.md`
- It is handled by the `task.*` skills, e.g., `task.add` and `task.execute_next`

### code_task

- A task that a `code_task.*` skill executes as one or more PRs, with a spec and a
  branch
  - E.g., the `PR3: <Title>` section of a plan file
- It is handled by the `code_task.*` skills, e.g., `code_task.execute_with_stacked_prs`

### marker

- The checkbox before a task or a todo: `[ ]`, `[.]`, `[x]`, `[F]`, `[-]`, `[?]`
  - E.g., `### [x] Finish dev_scripts_helpers/ai/README.md`
- The meaning of each marker is defined once, in section _"Mark the Status"_ of
  [`skill_runtime.rules.md`](/.claude/skills/skill_runtime.rules.md#mark-the-status)

## Organization of a Task File

### stage

- The H1 header of a task file that says how ready the tasks under it are
  - E.g., `# BACKLOG`, `# DONE`
  - Other stages: `# IN PROGRESS`, `# HIGH PRIORITY`, `# ICEBOX`, `# TO REORG`

### area

- The optional group of related tasks in a task file: `## <Area> (<Stage>)`
  - E.g., `## Unit tests (BACKLOG)`
- It is not the topic of a skill name

## Skills

### skill

- A directory `.claude/skills/<TOPIC>.<ACTION>/` with a `SKILL.md` file that tells
  an agent how to do one job
  - E.g., `.claude/skills/task.execute_next/SKILL.md`

### topic and action

- The two parts of a skill name `<TOPIC>.<ACTION>`
  - E.g., the skill `task.execute_next` has topic `task` and action `execute_next`
- The topic is not the area of a task file

### rules file

- A file `.claude/skills/<TOPIC>.rules.md` that holds the why and when of a topic:
  principles and decision criteria
  - E.g., `.claude/skills/markdown.rules.md`

### template

- A file `.claude/templates/<TOPIC>.template.<EXT>` that holds what to copy: a
  skeleton or a worked example
  - E.g., `.claude/templates/graphviz.template.md`

### workflow

- A doc that says how to chain skills to reach a goal
  - E.g., [`all.ai_workflows.how_to_guide.md`](/docs/tools/ai/all.ai_workflows.how_to_guide.md)

## Plans

### plan

- The file that holds the problem and the ordered PRs of one GitHub issue, following
  the `code_task` template
  - E.g., `task.create_plan_for_feature.task_vocabulary.md`

### spec

- The detailed description of one complex PR inside a plan: its changes, design
  decisions, and interaction with existing code
  - It follows
    [`specs.template.md`](/.claude/templates/specs.template.md)
