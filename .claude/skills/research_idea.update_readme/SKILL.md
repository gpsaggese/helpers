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
  using the columns and cell values of `.claude/skills/research_idea.rules.md`
  `# README Tracking Table`:
  `| Project name | Link | Priority | Status | Authors | GitHub Issue | Session | Result |`
- Fill each column from the file content, as well as you can
  - Keep the `Status` of an existing row; set `01.draft` for a new idea
  - Keep the `Priority` of an existing row; leave it empty for a new idea
  - For a row in `04.done`, fill `GitHub Issue`, `Session`, and `Result`, or write
    `TODO` in the cells whose value you cannot find
  - Fill `Session` from the `Result` dir
  - Move a row in `01.draft` or `02.ready` that has `Authors`, `GitHub Issue`,
    `Session`, or `Result` set to `03.in_progress`
- Sort all rows per `.claude/skills/research_idea.rules.md` `## Row Order`

# Conventions
- Follow `.claude/skills/research_idea.rules.md`

# Constraints
- Only touch rows of files in `<FILES>`. Re-sorting the table is the only change
  allowed to other rows
- Do not remove a row for a file that still exists in `research/ideas/*.md`

# Verification
- [ ] Every file in `<FILES>` has a row in the table
- [ ] Rows are sorted by `Priority`, then `Status`, then project name
- [ ] No `Priority` value of an existing row was changed, and no row moved from
      `01.draft` to `02.ready`
- [ ] Every row in `04.done` has `GitHub Issue`, `Session`, and `Result` set, or
      `TODO`
- [ ] No row in `01.draft` or `02.ready` has `Authors`, `GitHub Issue`, `Session`,
      or `Result` set
- [ ] Every row with `Result` set has the `Session` of its result dir
