- The terms used here (task, todo, marker, stage, area) are defined in
  `docs/documentation_meta/all.glossary.reference.md`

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
  <Tasks not filed yet under a stage>

  # DONE
  <Completed tasks, which stay in the same file>
  ```
- Every file has at least `# BACKLOG` and `# DONE`, even with no task under them
  - Add another stage when it holds a task, in the order of the list above

## Header Levels

- Every TODO file uses the same header levels
  - H1 `#`: the stage, e.g., `# IN PROGRESS`, `# DONE`
  - H2 `##`: the topic, `## <Topic> (<Stage>)`, which is optional
  - H3 `###`: the task, `### [<marker>] <Title>`
- A task is always an H3, under an H1 stage
- A topic is optional: do not require one, and do not add one only to fill the level
- Put the tasks with no topic right after the H1, before its first H2, so that they
  do not fall under a topic

## Topic

- A "topic" groups several related tasks and uses H2 markdown headers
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
- Use the same topic name in all the stages
  - A task that has a topic goes under the H2 of that topic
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

- Each task is represented by a H3 markdown header, under its stage, and under its
  topic if it has one
  ```
  ### [ ] Finish dev_scripts_helpers/ai/README.md
  - ...
  - ...
  ```
- Write the body of a task following the template
  `.claude/templates/todo_issue.template.md`, with the header demoted to `###`
- To turn a problem description into a task, placed in the right file, use
  `.claude/skills/todo.add/SKILL.md`
- The marker of a task follows `.claude/skills/skill_runtime.rules.md` section
  "Mark the Status": `[ ]` not started, `[.]` in progress, `[x]` done, `[F]`
  failed
  - `[-]`: skip, the user does not want it
  - `[?]`: not sure, skip for now, e.g., `### [?] Use a makefile`
  - `todo.execute_next` skips `[-]` and `[?]` without asking: they are tags that
    the user sets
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
  - Put a task with no topic directly under `# DONE`, before its first H2
  - `todo.execute_next` does this move; for a task marked by hand, use
    `.claude/skills/todo.move_done/SKILL.md`
- Leave a task marked `[F]` in its place, since it is not done

## TODO Files

- A task lives in `<dir>/todos.md`, in the dir of the code that it is about
  - E.g., the tasks of `notes_to_pdf.py` are in
    `dev_scripts_helpers/documentation/todos.md`
  - One file can hold several topics
  - There is no single file with all the TODOs
- To get the full list of tasks, find every `todos.md` in the repo and its submodules
  ```
  > find . -name todos.md
  ```
- A new task with a topic goes in the file that already holds the topic
  - To find it, search the `todos.md` files for `## <Topic> (`
- Otherwise use the `todos.md` in the dir of its code, creating it if needed
- To move the tasks of a topic into another `todos.md`, e.g., from an old
  `todo_queue.md`, use `.claude/skills/todo.split_to_dirs/SKILL.md`
