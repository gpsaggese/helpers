---
description: Propose a plan for unit testing a file and then implement it
model: haiku
argument-hint: "<FILE> [--only_plan]"
---

# Goal
- Propose a unit test plan for a file, then implement it after the user approves

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Stop before "Implement the Unit Test Plan"

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Workflow

## Propose a Unit Test Plan
- For a file `<FILE>`, write a comprehensive unit test plan per
  `.claude/skills/testing.rules.md`
- Save a summary of what will be tested to
  `tmp.testing.write_unit_tests.<INPUT_REF>.md` in the current dir
  - `<INPUT_REF>` comes from `<FILE>`, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`

## Implement the Unit Test Plan
- Wait for the user to approve or modify the plan
- Then implement it

# Important
- All unit test invariants and conventions are in `.claude/skills/testing.rules.md`
- For all code, follow `.claude/skills/coding.rules.md`

# Verification
- [ ] The output file is
      `tmp.testing.write_unit_tests.<INPUT_REF>.md` in the current dir
- [ ] Make sure everything in `# Verification` in `.claude/skills/testing.rules.md`
  is verified
