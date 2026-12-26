---
description: Add end-to-end unit tests for CLI commands
model: haiku
argument-hint: "<FILE>... [--only_plan]"
---

# Goal
- The user passes one or more files `<FILE>` with the command-line tools
- Add end-to-end tests for command-line tools using the rules in
  `.claude/skills/testing.rules.md`
  `# End-to-end Unit Tests for Executables`

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"

# Important
- All invariants and conventions for unit tests are documented in
  `.claude/skills/testing.rules.md`
- For all code you must follow the instructions in
  `.claude/skills/coding.rules.md`

# Verification
- [ ] Run the new end-to-end tests and confirm they pass
- [ ] Confirm the tests follow `# End-to-end Unit Tests for Executables` in
  `.claude/skills/testing.rules.md`
