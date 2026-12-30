---
description: Check the format of a blog file
model: haiku
argument-hint: "(no arguments)"
---

# Goal
- Check that all the actual and the draft blogs have the correct format

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Workflow

## Find Files
- Find all markdown files, both `SKILL.md` and `<TOPIC>.rules.md`
  ```bash
  > find website/docs/blog/posts -name "*.md"
  ```

## Read Context

- Read the rules in
  - `.claude/skills/blog.rules.md`
  - `.claude/skills/markdown.rules.md`
  - `.claude/skills/text.rules.md`

## Check Rules
- Apply all the rules below to each file and report violations

### Check Front Matter
- Follow `# Blog Document Structure` in `.claude/skills/blog.rules.md`

### Check that Has a TL;DR
- Follow `# Blog Document Structure` in `.claude/skills/blog.rules.md`

### Check for Other Violations
- Use `.claude/skills/blog.rules.md` to find clear violations
- Report a violation only when confident about it

## Report Violations

- Report all violations in a file `tmp.blog.check_format.cfile` in the current dir
  using the format in `.claude/skills/cfile.rules.md`

## Ask Users Whether to Fix the Problems
- Print a list of problems with indices and ask the user which to fix

# Verification
- [ ] The output file is `tmp.blog.check_format.cfile` in the current dir
- [ ] Confirm `tmp.blog.check_format.cfile` lists concrete file and line references
      for each violation
- [ ] Confirm each reported violation maps to a rule in
      `.claude/skills/blog.rules.md`
