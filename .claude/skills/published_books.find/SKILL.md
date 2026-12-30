---
description: Find the published books on a query with deep research
model: sonnet
argument-hint: '"<QUERY>"'
---

# Goal

- You are an expert in the literature of the field
- Given `<QUERY>`, find the books about it with the skill
  `anthropic-skills:deep-research`, and write them to one file
- Leave out papers and articles: `.claude/skills/academic_papers.find/SKILL.md`
  finds them

# Workflow

## Read the Input

- `<QUERY>` (mandatory): the topic to search, in quotes
  - E.g., `/published_books.find "conformal prediction for time series"`
- If `<QUERY>` is empty, or can mean unrelated things, ask the user once
- Set `<INPUT_REF>` as in `.claude/skills/skill_runtime.rules.md`
  `### Name the Output File`

## Research

- Call the Skill tool with `anthropic-skills:deep-research`
  - If the skill is not available, tell the user and stop. Do not replace it with
    your own search
- Pass the brief below as the arguments of the skill
  ```text
  Find the books about: <QUERY>

  Return a list, not only a narrative, of textbooks and monographs. Do not
  include papers or articles.

  For each book give: title with subtitle, full names of the authors, year,
  publisher, public URL, content from the publisher page or the table of
  contents, limits, Goodreads rating, and number of reviews.

  Give the source of each value. Leave out a value that has no source.
  ```
- `deep-research` writes the dirs `research_notes/` and `reports/` in the current
  dir: keep them, and do not `git add` them
- Its rule that the coordinator writes no files applies only to the research
  - After its report is ready, continue with the steps below

## Verify the Results

- Read the report and the research notes
- Check each URL with `curl -sI <URL>`
  - If a check fails, add ` ???` after the URL
- Drop a book that no source confirms, and name it in the final report

## Write the File

- Write `published_books.find.<INPUT_REF>.md` in the current dir
- Follow the rules `.claude/skills/related_books.rules.md`
- Follow the template `.claude/templates/related_books.template.md`
- The differences from the rules and the template are:
  - The title is `# Related Books: <QUERY>`
  - `Scope` is `<QUERY>`
  - `Relevance` says how the book fits `<QUERY>`
  - Omit `Lessons`
  - The rules on the file name and on one file per dir do not apply
  - `<SKILL_PATH>` is `.claude/skills/published_books.find/SKILL.md`
- Collect the scores as in `.claude/skills/book_list.gather_info/SKILL.md`
  `## Gather Fields`
  - Do not write the output files of that skill

## Report

- Print the path of the file
- Print the number of books, and the dropped books

# Constraints

- Do not invent a book, an author, a year, a publisher, a URL, or a score
- Do not modify any existing file
- Do not commit the changes
- Do not use emojis or the em-dash

# Verification

- [ ] `anthropic-skills:deep-research` did the research
- [ ] The output file is `published_books.find.<INPUT_REF>.md` in the current dir
- [ ] The file passes the checks of `.claude/skills/related_books.rules.md`
      `# Checks`, except the check on the file name
- [ ] The file has no papers or articles
