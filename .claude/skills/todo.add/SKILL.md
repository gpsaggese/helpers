---
description: Turn a problem description into a task from the todo issue template and place it in a todos.md
model: sonnet
argument-hint: "<TEXT>|<FILE> [--repo <DIR>...] [--no_confirm]"
---

# Goal

- Given a free-text description of a problem from the user, write a task that follows
  the template `.claude/templates/todo_issue.template.md`, so the task can become a
  GitHub issue
- Propose the file `<dir>/todos.md`, the H1 stage, and the H2 topic if one fits,
  then add the task after the user confirms
  - The file is an existing `todos.md` or a new one next to the code

# No Confirm (`--no_confirm`)

- With `--no_confirm`, follow `.claude/skills/skill_runtime.rules.md` section
  "Skip Confirmations with `--no_confirm`"

# References

- `.claude/skills/todo.rules.md`: H1 stages, optional `## <Topic> (<Stage>)` topics,
  H3 tasks, and section "TODO Files"
- `.claude/templates/todo_issue.template.md`: the header and the fields of the task

# Workflow

## Read the Input

- `<TEXT>` is the problem, as free text or as the path of a file holding it
- Extract from the text
  - **Subject**: the tools, scripts, modules, skills, or dirs it names, e.g.,
    `notes_to_pdf.py`, `invoke gh_watch`, `hmarkdown`, `.claude/skills/blog.*`
  - **Problem**: what is wrong or missing, and how it shows (error, log, command)
  - **Wish**: what the user wants instead, if stated
  - **Urgency**: words like "blocking", "broken", "urgent", "asap", which make the
    importance `high`
- Keep commands, error messages, paths, and log lines verbatim
- If the text has no subject and no problem, ask the user. Do not invent one

## Find the Candidate Files

- Set the search roots
  - **`--repo <DIR>...`**: the Git clients passed, e.g., `~/src/umd_classes1`
  - **Default**: the top Git client of the current dir and its submodules
    ```bash
    > git rev-parse --show-superproject-working-tree
    > git rev-parse --show-toplevel
    > git submodule status
    ```
- List every `todos.md` under the roots
  ```bash
  > find <ROOT> -name todos.md -not -path "*/.git/*" -not -path "*/.venv/*" \
      -not -path "*/node_modules/*"
  ```
  - Skip a copy of a file inside a nested clone of a repo already searched, e.g.,
    `umd_classes1/helpers_root/...` when `notes1/helpers_root` is a root
- For each file, record its bare H2 topics (strip the ` (<Stage>)` suffix) and its H3
  task titles
- Find where the code of each subject lives
  ```bash
  > git -C <ROOT> ls-files | grep <SUBJECT>
  ```

## Check for Duplicates

- Compare the problem with the H3 tasks of every `todos.md`
- If a task in a `todos.md` already covers it, propose to extend that task instead of
  adding a new one, quoting its title and file
  - **Good**:
    `Extend ### [ ] Improve invoke git_file_version in helpers_root/dev_scripts_helpers/git/todos.md`

## Choose the Location

- Pick the file with the first rule that matches
  - An existing `todos.md` with an H2 topic equal to the subject (e.g.,
    `## git_file_version`)
  - The `todos.md` in the dir of the code of the subject
  - The `todos.md` in the nearest parent dir of the code, inside the same repo
    - Propose a new `todos.md` in the dir of the code as the second candidate
  - A new `todos.md` in the dir of the code, when no dir from the code up to the repo
    root has one
- If the subject has no code dir (e.g., a general problem), ask the user for the dir
- Pick the topic
  - Reuse an existing H2 topic of the file when it fits
  - Otherwise give the task no topic, since a topic is optional
  - Propose a new topic only if the user asks for one
- Pick the stage
  - `# HIGH PRIORITY` if the importance of the task is `high`
  - `# BACKLOG` otherwise
  - Never `# IN PROGRESS`, unless the user says the work started
- Rank up to 3 candidate locations and give a one-line reason for each
- If no rule matches or two candidates tie, ask the user. Do not guess

## Write the Task

- Follow the template `.claude/templates/todo_issue.template.md`
- Write the header as `### [ ] <Title>`, not `# [ ] <Title>` as in the template,
  since in a todo file `#` is a stage, `##` a topic, and `###` a task
  - `<Title>` is an imperative phrase under 10 words that can become the issue title
  - **Bad**: `### [ ] notes_to_pdf.py problem with images`
  - **Good**: `### [ ] Make notes_to_pdf.py fail on missing images`
- Pick one value for each choice field, and drop the brackets
  - **Bad**: `- **Type**: [feature|bug|improvement|cosmetic]`
  - **Good**: `- **Type**: bug`
  - Infer **Importance** from the urgency and the impact of the problem, and **Fix
    complexity** from the number of files and components to change
  - Set **Ready** to `yes` if the task has no `TBD` and can be executed without
    asking the user, `no` otherwise
- Fill **Description** from the input text: what the problem is, where it shows up,
  and why it matters
- Fill **Solution** with the proposed fix, the files to change found in "Find the
  Candidate Files", and the test or command that proves the fix
- Write **Description** and **Solution** in at most 2 lines each, and each line in at
  most 85 chars, indent included
  - Quote a short error, command, or path verbatim in backticks; do not add a fenced
    block
- Write `TBD: <what is missing>` for a part that the text does not inform. Do not
  invent behavior, file names, or results
- Follow `.claude/skills/markdown.rules.md` and `.claude/skills/text.rules.md`

## Propose

- Write the proposal to `tmp.todo.add.<INPUT_REF>.md` in the current dir
  - `<INPUT_REF>` follows `.claude/skills/skill_runtime.rules.md` section "Name
    the Output File", e.g., `tmp.todo.add.notes_to_pdf_missing_images.md`
  - Start it with the title `# Proposed TODO: <Title>` and the bullet
    ``- Generated by `.claude/skills/todo.add/SKILL.md` ``
  - Add the section `## Location` with the ranked candidates, each as
    ```text
    <FILE> [new file] -> # <Stage> -> ## <Topic> (<Stage>) [new topic]: <reason>
    ```
    - Leave out the `## ...` part for a task with no topic
  - Add the section `## Task` with the task in a fenced `markdown` block
- Print the reply with the format below, then wait for the user to confirm, pick
  another candidate, or edit the text
  - Keep the headers, their order, and the fixed sentences, and add no other text
  - `<TASK>` is the whole task of "Write the Task"
  - List in `## Note` what the user may want to change, e.g., an assumption or an
    item to exclude; omit the section if there is nothing
  - List in `## Questions` the ranked candidates, the recommended one first, with
    the reasons as sub-bullets
    - Add `## <Topic> (<Stage>)` and `[new file]` to a candidate when they apply
  - Ask in the text of the reply, not with a question tool, so the draft stays on
    screen
  - With `--no_confirm`, omit `## Questions`
  ````markdown
  ## Draft

  ```
  <TASK>
  ```

  ## Note
  - <What the user may want to change>
  - <What to answer to change it>

  ## File Output
  The draft is saved in
  `<ABSOLUTE_PATH_OF_PROPOSAL_FILE>`

  ## Questions

  I drafted the task but haven't added it yet. Where should it go?

  Select:
  1. <FILE>, under `# <Stage>` (recommended)
     - <Reason>
     - <Other change that the edit makes, e.g., a header to add>
  2. <FILE>, under `# <Stage>`
     - <Reason>
  ````

## Add the Task

- After the confirmation, insert the task in the chosen `todos.md`
  - If the file is new, create it with the format of `.claude/skills/todo.rules.md`:
    `# BACKLOG`, `# DONE`, the H1 of the stage, the H2 if any, and the task
  - With a topic, append the task at the end of `## <Topic> (<Stage>)` under
    `# <Stage>`
  - With no topic, insert the task under `# <Stage>`, before its first H2
  - If the H2 of the topic is missing, create it at the end of the H1 section
  - If the H1 is missing, create it in the order IN PROGRESS, HIGH PRIORITY, BACKLOG,
    ICEBOX
  - Leave a blank line before and after the task, and change no other line
- If the file is new, run `git add <FILE>` from its repo. Do not commit
- Do not `git add` the proposal file

# Ask User

- The text has no subject or no problem
- The subject has no code dir
- No location rule matches, or two candidates tie
- The proposed location and task, before any edit (skipped with `--no_confirm`)

# Report

- The path of the proposal file
- The file, stage, and topic (if any) where the task was added, or "not added" and
  why

# Verification

- [ ] The output file is `tmp.todo.add.<INPUT_REF>.md` in the current dir, and it has the
      line `Generated by .claude/skills/todo.add/SKILL.md`
- [ ] The task header is `### [ ] <Title>`, and the body has every field of
      `.claude/templates/todo_issue.template.md`, in order, with one value for each
      choice field
- [ ] **Description** and **Solution** have at most 2 lines each, and no line is
      longer than 85 chars
- [ ] **Ready** is `no` if the task has a `TBD`
- [ ] The printed reply has the sections of the format in "Propose", in order
- [ ] Every fact in the task comes from the input text or from the repo; the unknown
      parts say `TBD`
- [ ] The task is in a `todos.md` under `# <Stage>`: under `## <Topic> (<Stage>)`
      if it has a topic, before the first H2 if it has none
- [ ] No line of the target file other than the new task (and new headers) changed:
      check with `git diff <FILE>`
- [ ] A new `todos.md` is added to git
- [ ] No edit happened before the user confirmed, unless `--no_confirm`
- [ ] `--no_confirm`: no question was asked, and each skipped action has a reason
