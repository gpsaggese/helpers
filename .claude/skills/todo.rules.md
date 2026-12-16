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

  # TO REORG
  <Tasks not filed yet under a stage and a topic>

  # DONE
  <Completed tasks, which stay in the same file>
  ```
- A file has only the H1 stages that it needs
  - Add a missing stage in the order of the list above

## Header Levels

- Every TODO file uses the same three header levels
  - H1 `#`: the stage, e.g., `# IN PROGRESS`, `# DONE`
  - H2 `##`: the topic, `## <Topic> (<Stage>)`
  - H3 `###`: the task, `### [<marker>] <Title>`
- A task is always an H3, under an H2 topic, under an H1 stage
  - The only exception is `# TO REORG`, whose tasks have no topic yet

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
- Since the same topic name repeats under multiple H1 stages, each H2 header must be
  suffixed with its stage in parenthesis, `## <Topic> (<Stage>)`, e.g.,
  ```
  ## umd_msml610 (IN PROGRESS)
  ...
  ## umd_msml610 (BACKLOG)
  ...
  ## umd_msml610 (ICEBOX)
  ```
  - Skills match topics by the bare name, without the stage suffix
- There is no master list of topics: the topics are the H2 headers of the `todos.md`
  files
  ```
  > grep -r '^## ' --include=todos.md .
  ```
- A topic has its tasks in only one `todos.md`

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
- To execute a task of a TODO file (the first `[ ]` one, or one named by part of
  its title), use
  `.claude/skills/todo.execute_next/SKILL.md`

## DONE Section

- A completed task stays in its `todos.md`: there is no `DONE.md` or other archive
  file
- When a task is done, mark it `[x]` and move it to the `# DONE` section of the same
  file
  - `# DONE` is the last section of the file: add it at the end if it is missing
  - Move the whole block, unchanged: header, body, and notes
  - Put a task from `## <Topic> (<Stage>)` under `## <Topic> (DONE)`
  - `todo.execute_next` does this move; for a task marked by hand, use
    `.claude/skills/todo.move_done/SKILL.md`
- Leave a task marked `[F]` in its place, since it is not done

## TODO Files

- The tasks of a topic live in `<dir>/todos.md`, in the dir of the code that the
  topic is about
  - E.g., the tasks of `notes_to_pdf.py` are in
    `dev_scripts_helpers/documentation/todos.md`
  - One file can hold several topics
  - There is no single file with all the TODOs
- To get the full list of tasks, find every `todos.md` in the repo and its submodules
  ```
  > find . -name todos.md
  ```
- A new task goes in the file that already holds its topic
  - To find it, search the `todos.md` files for `## <Topic> (`
  - For a new topic, use the `todos.md` in the dir of its code, creating it if needed
- To move the tasks of a topic into another `todos.md`, e.g., from an old
  `todo_queue.md`, use `.claude/skills/todo.split_to_dirs/SKILL.md`
