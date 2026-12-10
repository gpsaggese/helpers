## Execution Stages

- TODOs are organized in different stage of execution, using H1 markdown headers,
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

  # ALL TOPICS
  <Contains a list of all the possible H2 topics, separated by // in mega-topics>
  ```

## Topic

- Each "topic" groups several tasks and uses H2 markdown headers
  - Some topics are general engineering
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
  - Some topics are related to specific tools
    ```
    ## notes_to_pdf.py
    ...
    ## invoke gh_watch
    ...
    ```
- Make sure that the same topics are present in all H1 levels
  - If there is a task `### ...` in one stage, it should be under the correct H2
    header
- Since the same topic name repeats under multiple H1 stages, each H2 header (except
  in `# ALL TOPICS`) must be suffixed with its stage in parenthesis,
  `## <Topic> (<Stage>)`, e.g.,
  ```
  ## umd_msml610 (IN PROGRESS)
  ...
  ## umd_msml610 (BACKLOG)
  ...
  ## umd_msml610 (ICEBOX)
  ```
  - The `# ALL TOPICS` list keeps the bare topic name (no stage suffix), since it is
    the canonical list of topics matched by `todo.reorg` and `todo.move_done`

## Task

- Each task is represented by a H3 markdown header, under the corresponding H2 header
  ```
  ### [ ] Finish dev_scripts_helpers/ai/README.md
  - ...
  - ...
  ```
- Write the body of a task following the template
  `.claude/templates/todo_issue.template.md`, with the header demoted to `###`
- To turn a problem description into a task, placed in the right file, use
  `.claude/skills/todo.add/SKILL.md`
- The marker of a task follows `.claude/skills/plan.rules.md` section "Mark the
  Status": `[ ]` not started, `[.]` in progress, `[x]` done, `[F]` failed
- To execute the first task marked `[ ]` of a TODO file, use
  `.claude/skills/todo.execute_next/SKILL.md`

## Component TODOs

- The tasks of a software component can live in `<dir>/todos.md`, next to the
  code, instead of in `todo_queue.md`
  - It uses the same organization as `todo_queue.md`: H1 stages, `## <Topic> (<Stage>)`
    H2 headers, H3 tasks with a marker
  - It has no `# ALL TOPICS`: the bare topic names are the ones in `todo_queue.md`
  - Completed tasks are moved to `DONE.md` by `todo.move_done`, as for
    `todo_queue.md`
- `todo_queue.md` has no list of the component files: to get the full list of
  tasks, find every `todos.md` in the repo and its submodules
  ```
  > find . -name todos.md
  ```
- A topic that has tasks in a component file has no `## <Topic> (<Stage>)` header in
  `todo_queue.md`: its new tasks go in the component file
  - To find the file of a topic, search the `todos.md` files for `## <Topic> (`
- To move the tasks of a topic into a component file, use
  `.claude/skills/todo.split_to_dirs/SKILL.md`

## DONE.md

- The `DONE.md` contains all the tasks that were completed
- It uses the same organization of H2 markdowns as in `# ALL TOPICS` in
  `todo_queue.md`
- Only tasks marked as completed can be there `### [x] <Title>`