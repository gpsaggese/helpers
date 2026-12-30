---
description: Review slide structure and content, then propose and apply improvements
model: opus
argument-hint: "<FILE> [--only_plan]"
---

# Goal
- Given a markdown file with technical slides, review content for correctness,
  clarity, and structure
- This skill composes `/slides.reorganize` (structure) and `/slides.criticize`
  (content)

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Stop before "Ask User and Implement"

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Workflow

- Read the conventions in `.claude/skills/slides.rules.md`

## Name the Output Files
- Name the files of both flows after this skill, not after the two flows
  - `tmp.slides.review.<INPUT_REF>.md`: structural proposal and content findings
  - `tmp.slides.review.<INPUT_REF>.before.txt` and
    `tmp.slides.review.<INPUT_REF>.after.txt`: table of content before and after the
    reorganization
  - `<INPUT_REF>` comes from `<FILE>`, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`

## Propose Structural Improvements
- Run the flow from `.claude/skills/slides.reorganize/SKILL.md` through its
  `## Wait for User` section, and save the proposal

## Propose Content Improvements
- Run the flow from `.claude/skills/slides.criticize/SKILL.md` on the deck, with the
  same axes and High/Medium/Low ranking
- Also propose better slide titles

### Ignore TODOs and Comments
- Leave TODOs and comments in the format
  ```text
  // TODO...
  ```
  untouched

## Ask User and Implement
- Present the structural proposal and the ranked content findings together, numbered
  so each is easy to refer to
- Ask which structural moves and content fixes to apply
- After the user approves a subset, apply the reorganization and content changes
  together, in place

# Verification
- [ ] The output file is `tmp.slides.review.<INPUT_REF>.md` in the current dir
- [ ] The updated slides render correctly, as in
      `.claude/skills/slides.rules.md` `## Verify Rendering`
