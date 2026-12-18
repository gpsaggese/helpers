- The terms used here (task, todo, marker, stage, area) are defined in
  `docs/documentation_meta/all.glossary.reference.md`

## Execution Stages

- Tasks are organized in different stages of execution, using H1 markdown headers,
  e.g.,
  ```
  # IN PROGRESS
  <Tasks that are in progress>

  # HIGH PRIORITY
  <Tasks that need to be executed soon>

  # BACKLOG
  <Tasks that are ready to be executed>

  # ICEBOX
  <Tasks that are low priority or not completely specified>

  # TO REORG
  <Tasks not filed yet under a stage>

  # DONE
  <Completed tasks, which stay in the same file>
  ```
- Every file has at least `# BACKLOG` and `# DONE`, even with no task under them
  - Add another stage when it holds a task, in the order of the list above

## Header Levels

- Every task file uses the same header levels
  - H1 `#`: the stage, e.g., `# IN PROGRESS`, `# DONE`
  - H2 `##`: the area, `## <Area> (<Stage>)`, which is optional
  - H3 `###`: the task, `### [<marker>] <Title>`
- A task is always an H3, under an H1 stage
- An area is optional: do not require one, and do not add one only to fill the level
- Put the tasks with no area right after the H1, before its first H2, so that they
  do not fall under an area

## Area

- An "area" groups several related tasks and uses H2 markdown headers
  - Some areas are general engineering
    ```
    ## Unit tests
    ...
    ## Build breaks
    ...
    ## Reorg the docs
    ...
    ## Springer Book
    ...
    ## Worktree
    ...
    ```
  - Some areas are related to specific tools
    ```
    ## notes_to_pdf.py
    ...
    ## invoke gh_watch
    ...
    ```
- Use the same area name in all the stages
  - A task that has an area goes under the H2 of that area
- Since the same area name repeats under multiple H1 stages, each H2 header must be
  suffixed with its stage in parenthesis, `## <Area> (<Stage>)`, e.g.,
  ```
  ## umd_msml610 (IN PROGRESS)
  ...
  ## umd_msml610 (BACKLOG)
  ...
  ## umd_msml610 (ICEBOX)
  ```
  - Skills match areas by the bare name, without the stage suffix
- There is no master list of areas: the areas are the H2 headers of the `tasks.md`
  files
  ```
  > grep -r '^## ' --include=tasks.md .
  ```
- An area has its tasks in only one `tasks.md`

## Task

- Each task is represented by a H3 markdown header, under its stage, and under its
  area if it has one
  ```
  ### [ ] Finish dev_scripts_helpers/ai/README.md
  - ...
  - ...
  ```
- Write the body of a task following the template
  `.claude/templates/task.template.md`, with the header demoted to `###`
- To turn a problem description into a task, placed in the right file, use
  `.claude/skills/task.add/SKILL.md`
- The marker of a task is defined in `.claude/skills/skill_runtime.rules.md`
  section "Mark the Status"
  - E.g., `### [?] Use a makefile` is not sure: skip for now
  - `task.execute_next` selects only a `[ ]` task, and skips a `[-]` or `[?]` task
    without asking, since the user sets these tags
- To execute a task of a task file (the first `[ ]` one, or one named by part of
  its title), use
  `.claude/skills/task.execute_next/SKILL.md`

## DONE Section

- A completed task stays in its `tasks.md`: there is no `DONE.md` or other archive
  file
- When a task is done, mark it `[x]` and move it to the `# DONE` section of the same
  file
  - `# DONE` is the last section of the file: add it at the end if it is missing
  - Move the whole block, unchanged: header, body, and notes
  - Put a task from `## <Area> (<Stage>)` under `## <Area> (DONE)`
  - Put a task with no area directly under `# DONE`, before its first H2
  - `task.execute_next` does this move; for a task marked by hand, use
    `.claude/skills/task.move_done/SKILL.md`
- Leave a task marked `[F]` in its place, since it is not done

## Task Files

- A task lives in `<dir>/tasks.md`, in the dir of the code that it is about
  - E.g., the tasks of `notes_to_pdf.py` are in
    `dev_scripts_helpers/documentation/tasks.md`
  - One file can hold several areas
  - There is no single file with all the tasks
- To get the full list of tasks, find every `tasks.md` in the repo and its submodules
  ```
  > find . -name tasks.md
  ```
- A new task with an area goes in the file that already holds the area
  - To find it, search the `tasks.md` files for `## <Area> (`
- Otherwise use the `tasks.md` in the dir of its code, creating it if needed
- To move the tasks of an area into another `tasks.md`, e.g., from an old
  `todo_queue.md`, use `.claude/skills/task.split_to_dirs/SKILL.md`
