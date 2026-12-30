---
description: Lint the slides incrementally to follow the conventions
model: haiku
argument-hint: "<FILE> [<NUM_SLIDES>]"
---

# Goal
- The user passes:
  - `<FILE>`: a pointer to a file storing slides
  - `<NUM_SLIDES>`: number of slides to fix at a time (default: 5). The user can
    ask to fix all slides in one shot
- Fix the slides in `<FILE>`, `<NUM_SLIDES>` at a time, so the user can review
  each chunk

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Workflow
- Read `.claude/skills/slides.rules.md`

## Process Slides
- Process `<NUM_SLIDES>` slides at a time from `<FILE>`
  - Each slide is a chunk of text starting with `* <TITLE>`
- Find the rules in `.claude/skills/slides.rules.md` that the current slides break
- Apply changes so the slides follow the rules

## Wait for Confirmation
- Wait for the user to confirm before moving on to the next chunk of
  `<NUM_SLIDES>` slides

# Verification
- [ ] Once all chunks of `<FILE>` are processed, the slides render correctly, as
      in `.claude/skills/slides.rules.md` `## Verify Rendering`
