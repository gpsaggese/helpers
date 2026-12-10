---
description: Update research/ideas/README.md tracking table from idea files
model: haiku
argument-hint: "(no arguments)"
---

# Goal
- Update `research/ideas/README.md` to reflect the current content of
  `research/ideas/*.md`

# Workflow

## Find the Files to Process
- Find the idea files `research/ideas/*.md`, excluding `README.md` and `todos.md`
- Build the list `<FILES>` of the idea files that
  - Have no row in the table yet, or
  - Changed since the last commit of `research/ideas/README.md`, e.g.,
    ```bash
    > git diff --name-only $(git log -1 --format=%H -- research/ideas/README.md) -- research/ideas/
    ```

## Read the Template
- Read `.claude/templates/research_idea.template.md` to learn what each idea file
  should contain

## Update the Table
- For each file in `<FILES>`, add or update its row in `research/ideas/README.md`
  using the column order:
  `| File | Links | Status | Priority | Assignee | Specs Reviewed | GitHub Issue |`
- Fill each column from the file content, as well as you can
  - Keep the `Status` of an existing row; set `draft` for a new idea
  - Keep the `Priority` and `Specs Reviewed` of an existing row; for a new idea,
    leave `Priority` empty and set `Specs Reviewed` to `no`
- Sort all rows per `.claude/skills/research_idea.rules.md` `## Table Columns`

# Conventions
- Follow `.claude/skills/research_idea.rules.md`

# Constraints
- Only touch rows of files in `<FILES>`. Re-sorting the table is the only change
  allowed to other rows
- Do not remove a row for a file that still exists in `research/ideas/*.md`

# Verification
- [ ] Every file in `<FILES>` has a row in the table
- [ ] Rows are sorted by `Priority`, then `Specs Reviewed`, then file name
- [ ] No `Priority` or `Specs Reviewed` value of an existing row was changed
