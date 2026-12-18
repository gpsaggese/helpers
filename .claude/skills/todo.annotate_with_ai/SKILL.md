---
description: Annotate file with TODOs based on the convention and rule violations
model: haiku
argument-hint: "<FILE>"
---

# Goal
- Annotate the file `<FILE>`, of any type, with a TODO for each violated rule and
  convention

# Workflow

## Determine the Rules to Apply
- Read `.claude/rules.md` and select the rules and template files `<RULES>` that
  it maps to the type of `<FILE>`
  - E.g., `.claude/skills/coding.rules.md` for a Python file (`.py`)
  - E.g., `.claude/skills/markdown.rules.md` for a markdown file (`.md`)
  - E.g., `.claude/skills/slides.rules.md` for slides
  - E.g., `.claude/skills/blog.rules.md` for a blog post
- If no entry of `.claude/rules.md` matches `<FILE>`, tell the user and stop
- Print `<RULES>`, then read each file in `<RULES>` carefully

## Annotate with TODOs
- Annotate every point in `<FILE>` that violates `<RULES>`, adding before it a
  comment `TODO(ai_gp): Apply <RULE>`
- Write each new TODO with no marker, i.e., to do, per
  `.claude/skills/todo.rules.md`
- Do not annotate a point that already has a `TODO(ai_gp)`, whatever its marker, so
  that a `[-]` or a `[?]` set by the user stays
- Write the comment in the syntax of the file type
  - `#` for Python, shell, and YAML
  - `<!-- ... -->` for markdown
  - `//` for slides and Typst
  - `%` for LaTeX and TikZ
- If the file cannot hold a comment (e.g., JSON, CSV), do not edit it: report the
  violations instead
- E.g., in a markdown file
  ```markdown
  <!-- TODO(ai_gp): Apply "Avoid level 4 headers (####)" -->
  #### Options
  ```
- E.g., in a Python test file
  ```python
  # TODO(ai_gp): Apply "Replace Checking Invariants with `assert_equal` - Do not use multiple `assertIn()` calls to check individual pieces of a string output; instead compare the entire output with `assert_equal()`"
  self.assertIn("Failed Tests Summary", actual)
  self.assertIn("test_method1", actual)
  self.assertIn("test_method2", actual)
  self.assertIn("Total failing tests: 2", actual)
  ```

- E.g., a point with a TODO marked `[-]` is not annotated again
  ```markdown
  <!-- TODO(ai_gp): [-] Apply "Avoid level 4 headers (####)" -->
  #### Options
  ```

## Ask User to Continue
- Ask the user to commit and then ask to continue
- If the user says to continue, run the skill `/todo.ai_gp` on `<FILE>`

# Verification
- [ ] `<RULES>` were printed and come from `.claude/rules.md`
- [ ] Confirm every violation of `<RULES>` in `<FILE>` is caught and annotated
      with a TODO
- [ ] Each TODO uses the comment syntax of the file type
- [ ] Each new TODO has no marker, and no point with a TODO got a second one
- [ ] Only TODO comments were added: check with `git diff <FILE>`
