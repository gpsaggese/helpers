---
description: Check the references in all the skill files
model: haiku
argument-hint: "[<FILE>...]"
---

# Goal
- Check that all the skill and rule files have references
- The user can pass files `<FILE>` to limit all the steps and checks to them

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Workflow

## Find Files
- Find all markdown files: `SKILL.md` and `<TOPIC>.rules.md`
  ```bash
  > find .claude/skills -name "*.md"
  ```

## Read Context
- Read `.claude/skills/skill.rules.md` for context on rules

## Check Rules
- For each file, apply all the rules below and report violations as described

### Check Files Existence
- Make sure the file follows `.claude/skills/skill.rules.md`
  `# SKILL.md File Format`

### Check Header References
- Make sure the file follows `.claude/skills/skill.rules.md`
  `# References and Dependencies`

### Check for Other Violations
- Use the rules in `.claude/skills/skill.rules.md` to find clear violations
- Report a violation only when certain it is one

## Report Violations
- Report all violations in a file `tmp.skill.check_refs.<INPUT_REF>.cfile` in the
  current dir, using the format in `.claude/skills/cfile.rules.md`
  - `<INPUT_REF>` comes from `<FILE>`, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`
  - Without `<FILE>`, the name is `tmp.skill.check_refs.cfile`

## Ask the User Which Problems to Fix
- Ask which problems to fix by printing a numbered list of problems

# Verification
- [ ] The output file is `tmp.skill.check_refs.<INPUT_REF>.cfile` in the current dir
- [ ] Every file under `.claude/skills` matching `SKILL.md` or `<TOPIC>.rules.md`
      was checked
- [ ] The cfile follows the format in `.claude/skills/cfile.rules.md`
- [ ] Every reported violation is one the reviewer is confident about
