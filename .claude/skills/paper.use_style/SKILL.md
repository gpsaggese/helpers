---
description: Write or edit an academic CS paper in a formal, evidence-driven style
model: opus
argument-hint: "<FILE>|<TOPIC> [--only_plan]"
---

# Inputs
- The user passes either:
  - A paper file `<FILE>` to read and edit in this style
  - A topic `<TOPIC>` to write a new paper about

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"

# Goal

- Write or edit an academic CS paper in a formal, evidence-driven style

# Workflow

- Follow these sections of `.claude/skills/paper.rules.md`
  - `# General Rules`
  - `# Working on a Paper`
  - `# Writing Style`
  - `## Labels, Captions, and References`

# Verification

- [ ] Every claim is supported by data, an experiment, or a citation
- [ ] Every acronym or symbol is defined on first use
- [ ] Every figure and table has a label, a caption, and a reference in the text
- [ ] The text avoids absolute, unhedged claims
