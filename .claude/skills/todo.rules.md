- This file contains the rules for an embedded todo: a comment `TODO(<USER>): <text>`
  in a target file
- The terms are defined in `docs/documentation_meta/all.glossary.reference.md`
- A header `### [ ] <descr>` in a task file is a task, not an embedded todo: see
  `.claude/skills/task.rules.md`

# Syntax

## Write an Embedded Todo

- Write an embedded todo as `TODO(<USER>): [<MARKER>] <text>`
  - `<USER>`: who the todo is for, e.g., `ai_gp`
  - `<MARKER>`: optional, right after the colon
  - `<text>`: what to do
- Use the comment syntax of the file type
  - `// TODO(ai_gp): [-] Skip this for now` for slides and Typst
  - `# TODO(ai_gp): [?] Do we need this function?` for Python, shell, and YAML
  - `<!-- TODO(ai_gp): [-] Skip this -->` for markdown

## Use a Marker

- Put the marker right after the colon, and not in the parentheses
  - The user part `TODO(ai_gp)` then keeps matching `grep` and the tag of
    `asana.execute_todo`
- The meaning of each marker is defined once, in
  `.claude/skills/skill_runtime.rules.md` section "Mark the Status": do not redefine
  it here
  - No marker, or `[ ]`: the todo is to do
  - `[-]`: skip, the user does not want it
  - `[?]`: not sure, skip for now
- A skill never changes, removes, or asks about a todo marked `[-]` or `[?]`
  - The user sets these tags, and resets a `[?]` to `[ ]` after the decision
- A done todo is removed, not marked `[x]`

# Skills That Read Embedded Todos

- Each skill selects the todos by their marker
  - `todo.ai_gp`: implements only a todo with no marker, or `[ ]`
  - `todo.annotate_with_ai`: adds todos with no marker
  - `code_task.create_specs_from_todos`: skips `[-]` and `[?]`
  - `asana.execute_todo`: skips `[-]`, and puts `[?]` under `Needs Decision`

# Examples

- A Python file with four todos
  ```python
  # TODO(ai_gp): Rename `foo` -> `bar`
  # TODO(ai_gp): [ ] Add a docstring
  # TODO(ai_gp): [-] Skip this for now
  # TODO(ai_gp): [?] Do we need this function?
  ```
  - The first two are to do
  - The `[-]` todo is left as is
  - The `[?]` todo waits for the answer of the user
