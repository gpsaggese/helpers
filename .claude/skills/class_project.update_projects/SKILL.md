---
description: Update the class project tables from the form responses of the students
model: sonnet
argument-hint: "<SEMESTER> [<COURSE>...] [--only_plan]"
---

# Goal

- Update `class_project.csv` and `chosen_projects.csv` of each course from the
  source spreadsheets, with each project assigned to one student or team

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Write the plan to `class_project.update_projects.<SEMESTER>.md`, then stop
  without executing the skill

# Inputs

- `<SEMESTER>`: e.g., `Fall2026`
- `<COURSE>`: `msml610` or `data605`, both if not passed

# Workflow

## Read the Data

- Follow `.claude/skills/class_project.rules.md`
- Read the form responses and the manual assignment spreadsheets listed in the
  config file
  - If you cannot access a spreadsheet, ask the user for a CSV export
  - Save the downloads in the scratchpad directory
- Read the current tables of each course

## Merge the Data

- Apply the sections `# Project Tables` of the rules file
- Keep the manual edits of the current tables that the sources do not contradict
- Report each contradiction between the sources and the tables

## Solve the Conflicts

- List the projects assigned to more than one student or team
- Propose a new assignment and wait for the approval of the user before writing it

## Write the Tables

- Write the tables with a script, as in the section `## Preserve the File Format`
- Report the rows added, changed, and removed

# Verification

- [ ] No project is assigned to more than one student or team
- [ ] The students with the same `Team` have the same project values
- [ ] `GroupId` is incremental and the empty rows are at the end
- [ ] `git diff` shows only the intended changes
