---
description: Implement the TODO(ai_gp) items of a file of any type, per its rules
model: sonnet
argument-hint: "<FILE> [--only_plan]"
---

# Goal
- Implement all the `TODO(ai_gp)` items in the passed file `<FILE>`
- Follow the rules that `.claude/rules.md` maps to the type of `<FILE>`

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"

# Workflow

## Determine the Rules to Apply
- Read `.claude/rules.md` and select the rules and template files `<RULES>` that
  it maps to the type of `<FILE>`
  - E.g., `.claude/skills/coding.rules.md` for a Python file (`.py`)
  - E.g., `.claude/skills/coding.rules.md` and `.claude/skills/testing.rules.md`
    for a Python test file (`test/test_*.py`)
  - E.g., `.claude/skills/markdown.rules.md` for a markdown file (`.md`)
  - E.g., `.claude/skills/book_map.rules.md` for a `book_map.md`
- If no entry of `.claude/rules.md` matches `<FILE>`, tell the user and follow only
  the text of each TODO
- If a TODO changes a file of another type, follow the rules of that type too
- Print `<RULES>`, then read each file in `<RULES>`
- If a skill covers the change that a TODO asks for, follow that skill
  - E.g., `.claude/skills/coding.rename/SKILL.md` to rename an object
  - E.g., `.claude/skills/git.move/SKILL.md` to move a file
- If a TODO names a rule, as in `TODO(ai_gp): Apply <RULE>` from
  `/todo.annotate_with_ai`, apply that rule from `<RULES>`

## Renaming and Moving Objects
- When renaming an object, update all its references in the code base
  - When renaming or moving files, update imports
  - For functions, find the callers in notebooks (`ipynb`), Python files, and other
    files, and update them (use `grep` to confirm all references are updated)
  - Update the docs in txt and md files

- In a `TODO(...):` the sign `-> XYZ` means "rename to XYZ"

- When moving a function among files, also move its tests to the corresponding
  `.../test/test_...` file

## Fix TODOs Around the Code
- When fixing a TODO, check the same file for more instances of it and fix those too

## Remove TODOs
- Remove a `TODO` only if it was implemented
- If a TODO cannot be implemented, leave it and add a short comment on why

## Verify the Result
- Run the checks that `<RULES>` ask for, for the type of each changed file
  - E.g., the unit tests for code, the rendering check for a figure or slides
- Run `pre-commit.py` on the changed files, of any type, and fix every error

# Conventions
- Follow the rules files `<RULES>` selected in "Determine the Rules to Apply"

# Verification
- [ ] `<RULES>` were printed and each change follows them
- [ ] The checks that `<RULES>` ask for pass on each changed file
- [ ] `pre-commit.py` passes on the changed files
- [ ] Each implemented TODO is removed, and each other one says why it remains
- [ ] Grep in the repo for the renamed or removed objects to confirm there are no
      hanging references
