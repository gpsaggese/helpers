- This document contains conventions and rules to create agentic skills

# Overview and Topics

## Skill Topics

- All skills should refer to a specific "topic"
- You can find the topics running a command like
  ```
  > find .claude/skills -name "*.md" | sed 's|.claude/skills/||; s|\..*||' | sort | uniq
  ```
- Example of topics are `bash`, `blog`, `coding`, `testing`

# SKILL.md File Format

## Frontmatter

- Every SKILL.md file must start with YAML frontmatter:
  ```yaml
  ---
  description: Brief action-oriented description of what the skill does
  model: haiku
  argument-hint: "[<FILE>] [--dry_run]"
  ---
  ```
- **Required fields**: every skill must have `description`, `model`, and
  `argument-hint`:
  - There are no exceptions: a skill that takes no input has the hint
    `"(no arguments)"`
  - Add the hint when you create a skill, and update it when the inputs change
  - List the skills without a hint with the command below, which must print
    nothing
    ```bash
    > grep -L '^argument-hint:' .claude/skills/*/SKILL.md
    ```
  - **Bad**: missing `model` and `argument-hint`
    ```yaml
    ---
    description: Check the references in all the skill files
    ---
    ```
  - **Good**: all fields present
    ```yaml
    ---
    description: Check the references in all the skill files
    model: haiku
    argument-hint: "[<FILE>...]"
    ---
    ```
- **Guidelines for description**:
  - Use imperative verb: "Format Python code", "Write unit tests", "Create slides"
  - Keep it under 80 characters
  - Be specific about what transformation or task the skill performs
  - Example:
    `description: Format Python code according to project coding conventions and style rules`
- **Guidelines for argument-hint**:
  - Write the interface of the skill on one line, which Claude Code shows in
    autocomplete
  - Quote the value, since YAML reads a leading `[` as a list
  - Use this notation
    - `<NAME>`: a value that the user replaces
    - `[...]`: an optional argument; without brackets the argument is required
    - `A|B`: a choice between `A` and `B`
    - `<NAME>...`: one or more values
    - `--<FLAG>`: an option
  - Write `"(no arguments)"` for a skill that takes none
  - Keep the hint and the skill text consistent: the text says what each argument
    and option of the hint does, and the hint lists all of them
  - **Bad** (not quoted, so YAML reads a list)
    ```yaml
    argument-hint: [<DIR>|<PR_NAME>|<URL>|<PR_NUM>]
    ```
  - **Good**
    ```yaml
    argument-hint: "[<DIR>|<PR_NAME>|<URL>|<PR_NUM>]"
    ```

## Naming Conventions

- Directory naming: `<TOPIC>.<ACTION>`
  - E.g.,
    - `coding.fix_docstring`: Fix docstrings for the coding topic
    - `testing.reorder`: Reorder tests for the testing topic
    - `notebook.format_interactive_cells`: Format interactive cells in notebooks
    - `demo.create_script`: Create a demo script
- Topics should be singular and lowercase

## Directory Structure

- Skills are organized in directories: `.claude/skills/<TOPIC>.<ACTION>/SKILL.md`
  - **Good**
    - `.claude/skills/coding.fix_docstring/SKILL.md`
    - `.claude/skills/testing.reorder/SKILL.md`
    - `.claude/skills/notebook.format_interactive_cells/SKILL.md`
- Each skill directory may contain:
  - `SKILL.md`: Main skill instruction file
  - Supporting directories or files (e.g., templates, examples)

## Generated File Naming

### Write an Output File

- A skill that produces a result for the user writes it to an output file
  - E.g., a plan, report, review, proposal, explanation, summary, or generated
    artifact
  - Printing the result only on the screen is not enough, since it is lost when
    the session ends
- Create the output file in the current dir
  - Not next to the input file and not under `.claude/`
- Print the path of every output file when the skill ends
- Do not `git add` or commit an output file, unless the user asks

### Name the Output File

- Name an output file
  ```
  <TOPIC>.<ACTION>.<INPUT_REF>.<EXT>
  ```
  - `<TOPIC>.<ACTION>` is the skill's own name, copied unchanged from its directory
    name
  - `<INPUT_REF>` says which inputs the file comes from
  - `<EXT>` is the file extension, `md` unless the content needs another format
    (e.g., `dot`, `svg`, `cfile`)
- Build `<INPUT_REF>` from the input

  | Input                | `<INPUT_REF>`                       | Example                  |
  | -------------------- | ----------------------------------- | ------------------------ |
  | File                 | File name without extension         | `Lesson01.1-Intro`       |
  | Dir                  | Dir name (resolve `.` to its name)  | `Noesis`                 |
  | GitHub PR            | `PR<NUM>`                           | `PR123`                  |
  | GitHub issue         | `Issue<NUM>`                        | `Issue123`               |
  | Git branch           | Branch name                         | `HelpersTask123_Fix_bug` |
  | URL                  | Last non-empty component of the URL | `2412.01234`             |
  | Free text or a topic | 2-4 lowercase words joined by `_`   | `causal_inference`       |
  | Several inputs       | First one plus `_and_<N>_more`      | `hdbg_and_2_more`        |

  - Replace every character other than letters, digits, `.`, `_`, `-` with `_`
  - For a file name that many dirs share (e.g., `SKILL.md`, `README.md`,
    `book_map.md`), use the name of its dir
  - For an input that is the output file of a skill, reuse its `<INPUT_REF>`
  - If the skill takes no input, or the user passes none and the skill has no
    default, drop the field: `<TOPIC>.<ACTION>.<EXT>`
- If one run creates several files, add `<PART>` before the extension
  ```
  <TOPIC>.<ACTION>.<INPUT_REF>.<PART>.<EXT>
  ```
- A new run on the same input writes the same file
- Examples
  - **Bad** (no input reference, so a run on a second deck overwrites the first)
    ```
    plan-slides.criticize.md
    ```
  - **Bad** (no skill name, so the origin of the file is unknown)
    ```
    Lesson01.1-Intro.CRITICIZE.md
    ```
  - **Good**
    ```
    slides.criticize.Lesson01.1-Intro.md
    ```
  - **Good** (two files from one run)
    ```
    github_pr.write_title_and_description.PR123.title.txt
    github_pr.write_title_and_description.PR123.description.md
    ```

### When the Rule Does Not Apply

- A skill whose result is the change to existing files (code, notebooks, slides,
  docs) or to a remote service needs no extra output file
- A file whose name is fixed by a convention or read by another tool keeps that
  name
  - E.g., `README.md`, `<FILE>.README.md`, `docs/01-prd.md`, `related_books.md`,
    `code_tour.md`, `SKILL.md`, source files
- Temporary files of a run are not output files: keep them in a `tmp.*` file
- Every skill that writes an output file states its name in the `SKILL.md` and
  checks it in `# Verification`
  ```
  - [ ] The output file is `<TOPIC>.<ACTION>.<INPUT_REF>.<EXT>` in the current dir
  ```

## Generated File Provenance

- Every file that a skill creates must say which skill generated it, with a link back
  to the skill file
  - A reader of the file finds the instructions that made it
  - A later run finds the skill to repeat
- Apply this to a file that the skill creates, not to a file that the skill edits in
  place
  - If a skill creates the file when it does not exist and edits it otherwise, add
    the line on creation and keep it on edit
- Write the link as `Generated by`, followed by the path of the skill file in
  backticks
  ```
  Generated by `.claude/skills/<TOPIC>.<ACTION>/SKILL.md`
  ```
- Choose the form of the line from the type of the file
  - Markdown that a person reads (plan, report, README, spec): the first bullet,
    right after the title
    ```markdown
    - Generated by `.claude/skills/review.create_code_tour/SKILL.md`
    ```
  - Markdown that is published, rendered elsewhere, or parsed by a tool (blog post,
    task list, summary): an HTML comment at the top of the file, after the front
    matter if there is one
    ```markdown
    <!-- Generated by `.claude/skills/markdown.summarize/SKILL.md` -->
    ```
  - Slides in `.md`: a `//` comment right after the metadata-comment block
    - A comment that is not `// <key>=<value>` ends the block, so do not put the line
      inside the block
  - Python, shell, YAML: a `#` comment at the top of the file, after the shebang
  - Graphviz, Typst: a `//` comment at the top of the file
    ```
    // Generated by `.claude/skills/graphviz.convert_image/SKILL.md`
    ```
  - LaTeX, TikZ: a `%` comment at the top of the file
  - SVG, HTML: an XML comment `<!-- ... -->` at the top of the file
  - Plain text without markdown: a first line `Generated by <SKILL_FILE>`, without
    backticks
- Do not add the line to text published verbatim on GitHub, i.e., a PR title or
  description
- Do not add the line when another tool reads the file verbatim and the file cannot
  hold a comment
  - E.g., a commit message, a PR title, a cfile, a JSON file, a CSV or TSV file
  - E.g., a prompt file that a script splits on its `# <NAME>` headers, since the
    line would become a prompt or an error (the output of
    `demo.create_pictures`)
- Put the line in the template of the generated file, when there is one
  - A template used by one skill hard-codes the path of that skill
  - A template shared by several skills uses the variable `<SKILL_FILE>`, and each
    skill says which path to write
  - **Bad** (nothing links the file back to the skill)
    ```markdown
    # Code Tour: `research/Noesis`

    - Tick the items in order
    ```
  - **Good**
    ```markdown
    # Code Tour: `research/Noesis`

    - Generated by `.claude/skills/review.create_code_tour/SKILL.md`
    - Tick the items in order
    ```
- In the skill, point to this section with one bullet that says which file, and
  whether the line is a bullet or a comment, e.g.,
  ```
  - Add the `Generated by` bullet to the plan file per
    `.claude/skills/skill.rules.md` `## Generated File Provenance`
  ```
  - Do not repeat the line or add a `# Verification` item for it in the skill
- At the end, check that each file that the skill created has the line
  `Generated by <SKILL_FILE>`

## Skill Rule File

- For the passed skill file `<SKILL_FILE>` in the format
  ```
  .claude/skills/<TOPIC>.<ACTION>/SKILL.md
  ```
  there should be a corresponding rule file `<RULE_FILE>`
  ```
  .claude/skills/<TOPIC>.rules.md
  ```
  - E.g., for a skill file `.claude/skills/coding.fix_comments/SKILL.md` the
    corresponding rule file is `.claude/skills/coding.rules.md`

## Content Structure

- Skills should be organized with clear sections:
  1. **Frontmatter**: YAML description
  2. **Goal**: 1-2 sentences describing what the skill does
  3. **Workflow**: Including workflow steps (see "Workflow Steps" below)
  4. **Conventions**: Point to rule files
  5. **Constraints**: Constraints to satisfy
  6. **Examples**: Pointers to potential examples
  7. **Verification**: How to make sure the work was done properly (required when
     possible)
- Use headers from `## ` down (skip `#` for section titles)
- Keep sections focused and actionable

## Workflow Steps

- Write workflow steps as bullet points without numbering (no "Step 1:", "Step 2:",
  etc.)
- Numbering is difficult to maintain as content evolves; unnumbered bullets remain
  valid when reordered
- Use clear action verbs and logical sequencing through structure and description
- **Bad** (do not use numbering):
  ```
  # Workflow

  - Step 1: Read the input file to understand its structure
  - Step 2: Identify the target section where the rule belongs
  - Step 3: Add the new rule following existing conventions
  ```
- **Good** (use H2 headers, no numbering)
  ```
  # Workflow

  ## Read input
  - Read the input file to understand its structure
  ...

  ## Identify target
  - Identify the target section where the rule belongs
  ...
  ```

## Verification Steps

- Include a `# Verification` section whenever possible to help confirm the skill
  output is well-formed
- Verification sections should list concrete checks or tests to validate:
  - File references exist and are correct
  - Content follows formatting conventions
  - Output meets the skill's stated goals
  - Related files remain consistent
- Example verification checklist:
  ```
  # Verification

  - [ ] Confirm the rule is placed in the correct section
  - [ ] Verify no overlapping rules already cover this behavior
  - [ ] Check file references point to existing files
  - [ ] Ensure examples follow the Good/Bad format
  ```

## Create Only a Plan with `--only_plan`

### When to Add the Option

- Add `--only_plan` to a skill whose plan the user must review before it starts,
  since a wrong step costs much to undo, e.g., a skill that:
  - Waits for the user to approve a proposal
  - Rewrites Git history, or moves, renames, or deletes files
  - Changes a remote service (e.g., GitHub, Asana) or another repo
  - Changes the behavior or structure of code, or runs a loop of fixes
  - Creates or rewrites several files, or builds a long document in several
    phases (e.g., a pitch deck, a paper draft)
- Do not add it to a skill that only reads and reports, whose result is already a
  plan or proposal, or that makes a small edit that `git diff` shows
- Add `[--only_plan]` to `argument-hint`, and this section after `# Goal`
  ```markdown
  # Plan Only (`--only_plan`)

  - With `--only_plan`, follow `.claude/skills/skill.rules.md` section "Create Only
    a Plan with `--only_plan`"
  ```
- Add a bullet to the section only for what differs from `### How to Run the
  Option`, e.g.,
  - A plan file that is not `<TOPIC>.<ACTION>.<INPUT_REF>.md`
  - The step before or after which the run stops
- Add a `# Verification` item that starts with `--only_plan` only for a condition
  that `### How to Run the Option` does not check

### How to Run the Option

- With `--only_plan`, a skill writes what it would do to a file, and then stops
  without executing it
- Do not change anything except the plan files
  - Do not create or edit a GH issue, branch, PR, comment, or other remote item
  - Do not check out a branch, commit, push, merge, or rebase
  - Do not edit, move, or delete an input file or a repo file
  - Run only commands that do not change the work (e.g., `git diff`, `git fetch`,
    `gh pr view`)
- Write the plan to `<TOPIC>.<ACTION>.<INPUT_REF>.md` in the current dir, per
  "Generated File Naming", unless the skill names another plan file
- Add after the title the bullet
  ``Generated by `.claude/skills/<TOPIC>.<ACTION>/SKILL.md` ``
- Describe each step in execution order:
  - The goal
  - The files and remote items to change, and the changes
  - The commands to run
  - How to verify the result
- List the unclear points in an `## Open Questions` section. Do not stop to ask,
  and do not guess
- Print the path of the plan file. Do not `git add` it
- At the end, skip the other items of the `# Verification` section of the skill,
  and check only that:
  - The plan is in the plan file in the current dir, and has the `Generated by`
    line
  - Nothing was executed, and the plan files are the only changes
  - Each item of the section that starts with `--only_plan` passes

## Skip Confirmations with `--no_confirm`

- Add `--no_confirm` to a skill that waits for the user to confirm its actions, e.g.,
  each task, each step, or a plan before it is applied
- Add `[--no_confirm]` to `argument-hint`, a check in `# Verification`, and this
  section after `# Goal` (after `# Plan Only`, if present)
  ```markdown
  # No Confirm (`--no_confirm`)

  - With `--no_confirm`, follow `.claude/skills/plan.rules.md` section "Skip
    Confirmations with `--no_confirm`"
  ```
- The check is
  ```
  - [ ] `--no_confirm`: no question was asked, and each skipped action has a reason
  ```

## Execute a Plan

- A skill that accepts a plan, or that writes a plan and then executes it, follows
  `.claude/skills/plan.rules.md` section "Keep the Plan Updated"
- Reference that section in the skill, and add a check in `# Verification`
  ```
  - [ ] Each processed item of the plan has its status and its notes
  ```

# Writing Conventions

## Writing Rules

- Use imperative language ("Do X")
- Avoid vague words (properly, nicely, appropriately, etc.)
- Prefer measurable criteria
- Keep formatting consistent across skills

## Tag Bullets

- A tag is a short label at the start of a bullet, followed by `:` and a value
- When a bullet list is a set of tags, bold each tag and keep the `:` outside the
  bold
  - **Bad** (plain tags)
    ```markdown
    - Goal: know what the dir does and how to run it
    - Time: 15 mins
    ```
  - **Good** (bold tags)
    ```markdown
    - **Goal**: know what the dir does and how to run it
    - **Time**: 15 mins
    ```
- Apply this to skill files, rule files, templates, and the files that a skill
  generates
  - Write the tags in a template as bold, so that every generated file inherits them
- Do not bold:
  - A bullet that starts with a verb, since it is an instruction and not a tag
    - E.g., `- Do not commit: leave the changes in the working tree`
  - A single bullet with a colon that is not part of a set of tags
  - A tag inside a sample that shows the output of another tool
    - E.g., the `--help` text of a script

## Add Examples

- Skills should contain positive and negative examples
- Use realistic, concrete cases
- Use "Good" and "Bad" patterns to illustrate conventions
- Format examples consistently:
  ````
  - **Bad** (explain why)
    ```language
    code here
    ```
          - **Good** (explain why)
    ```language
    code here
    ```
        
  ````

## File References

- Enclose files into backticks:
  - **Bad**
    ```
    A file looks like .claude/skills/markdown.simplify/SKILL.md
    ```
  - **Good**
    ```
    A file looks like `.claude/skills/markdown.simplify/SKILL.md`
    ```

## Variable Notation

- Variables should be referred as `<VAR>` and not `$var` or `<var>`
  - **Bad**
    ```
    The variable $files ...
    ```
  - **Good**
    ```
    The variable `<FILES>` ...
    ```
- Provide reasoning for each example to help users understand the principle

## Language and Tone

- Use direct, imperative language:
  - **Bad**:
    - "Formatting Python code...", "You should create..."
  - **Good**:
    - "Format Python code according to...", "Create a test class that..."
- Assume the reader is executing the skill or following the instructions
- Be prescriptive rather than descriptive

# References and Dependencies

## Rules Files

- Each topic might have a "rules" file, in the format `<TOPIC>.rules.md` that
  contains all the convention for that specific topic

## Referencing Rules Files

- Skills should defer to topic-specific rules files for conventions
- Always reference the rules file at the top when applicable:
  ```
  - Format Python code according to the rules in `.claude/skills/coding.rules.md`
  ```
- If no rules file exists for a topic, create one before adding multiple skills in
  that topic

## Template Files

- A topic's copy-paste skeleton or worked example lives in
  `.claude/templates/<TOPIC>.template.<EXT>`
  - E.g., `.claude/templates/coding.template.py`,
    `.claude/templates/graphviz.template.md`
- A topic may have more than one template for different variants; distinguish
  variants with a suffix before `.template`
  - E.g., `.claude/templates/notebook.template.ipynb` and
    `.claude/templates/API_notebook.template.ipynb`
- Not every topic needs a template

## Referencing Template Files

- Every rule or skill that has a copyable structure must link the template with a
  single canonical phrase:
  ```
  - Follow the template `.claude/templates/<TOPIC>.template.<EXT>`
  ```
- Do not restate the template's content in prose; link to it once

## Cross-Referencing Skills

- When a skill depends on understanding from another skill, reference it:
  ```
  - Follow the coding style conventions described in `.claude/skills/coding.fix_comments/SKILL.md`
  ```

## File Validation

- All file references in skills must point to existing files
- Paths should be verifiable: `.claude/skills/<TOPIC>.<ACTION>/SKILL.md`
- If you reference a template or example, verify it exists:
  ```bash
  > find .claude -name "coding.template.py" -o -name "*_template.*"
  ```
- All references in the skills should be to existing files
- If there is a non-existing reference try to find it

### Header References

- When a skill references a specific header in another file, the header must exist
- E.g., if a skill says:
  ```
  - Write comments using the style from `.claude/skills/coding.rules.md`
    `# Comments`
  ```
  then the file `.claude/skills/coding.rules.md` must contain the header `# Comments`
  - Verify that exists with:
    ```bash
    > grep -q '^# Comments$' .claude/skills/coding.rules.md
    ```

## Update Related Documents

- When you add, modify, rename, or remove a skill, update in the same change the
  documents that describe it
  - A stale document gives the reader a skill, an option, or a behavior that is
    not true
- Check first the workflow guides, e.g., `docs/**/*.how_to_guide.md`
  - E.g., the diagrams, the tables of skills, the usage lines, the options, and the
    resources
- Check also the other files that name the skill or its topic, e.g.,
  - Skills and rule files
  - Templates
  - `README.md` files
- Search for the topic and not only for the skill, since no document names a new
  skill yet
  ```bash
  > grep -rn '<TOPIC>\.' .claude docs
  ```
- Check also the claims about the other skills, e.g., "`<SKILL>` is the only skill
  that writes"
- Report the documents that you updated, or that none needs a change
- **Bad** (the change adds only the `SKILL.md`, and the workflow guide of the topic
  does not list the skill)
  ```text
  A  .claude/skills/asana.add/SKILL.md
  ```
- **Good** (the skill and its workflow guide change together)
  ```text
  A  .claude/skills/asana.add/SKILL.md
  M  docs/work_organization/all.asana_ai_workflows.how_to_guide.md
  ```

# Guidelines and Decisions

## Rules vs Skills

- Create/update `<RULE_FILE>` `<TOPIC>.rules.md` when documenting:
  - Conventions and standards for a topic
  - Principles that apply across multiple related tasks
  - Decision criteria for formatting or style
- Create/update `<SKILL_FILE>` `<TOPIC>.<ACTION>/SKILL.md` when documenting:
  - A specific transformation or task
  - Step-by-step instructions for a particular action
  - Implementation guidance for achieving a specific output

## Skills vs Slash Commands

- This repo supports two ways to package an invocable prompt:
  - **Slash command**: `.claude/commands/<name>.md`
    - Invoked only by explicit `/<name>`
    - File content becomes the prompt verbatim, with `$ARGUMENTS` substituted
    - Frontmatter is limited to `description`, `argument-hint`, `allowed-tools`,
      `model`
    - Cannot bundle extra files, scripts, or references
  - **Skill**: `.claude/skills/<TOPIC>.<ACTION>/SKILL.md`
    - Invoked by explicit `/<TOPIC>.<ACTION>` or auto-triggered when the task matches
      its `description`
    - Can bundle extra files, scripts, or references in the same directory
    - Can run in a subagent or background and return a structured result
- Project-specific exception: `.claude/commands/instr.md`, `instr2.md`, `instr3.md`,
  and `lint.md` are flat slash-command files that this repo's Claude Code setup also
  surfaces as invocable skills
  - This is custom behavior for this repo, not standard Claude Code harness behavior
  - Flat `.rules.md` files under `.claude/skills/` (e.g. `coding.rules.md`) are not
    surfaced as invocable; they stay reference-only, per `## Referencing Rules Files`
    above
  - Flat files directly at `.claude/` root (e.g. `rules.md`, `task_instructions.md`)
    are also not surfaced as invocable
- To register a new lightweight, task-specific prompt:
  - Prefer the standard `.claude/skills/<TOPIC>.<ACTION>/SKILL.md` convention
  - Only use a flat file under `.claude/commands/` to match the `instr`/`lint` family

## Rules vs Templates

- `<RULE_FILE>` holds why/when: principles, decision criteria, do/don't guidance,
  short inline examples
- `<TEMPLATE_FILE>` holds what to copy: a skeleton or worked example with `<VAR>`
  placeholders, minimal comments
- A template file must not contain decision criteria or prose explaining why one
  choice beats another; move that content to the rules file and link to it from the
  template
  - **Bad** (template file explains a choice): a `.template.md` section titled "Color
    Strategy" with paragraphs on when to use which palette and why
  - **Good**: the rules file has "## Color Strategy" with the reasoning; the template
    file just uses the chosen colors in its skeleton
- If a rules file needs to show the resulting structure at length, add or point to a
  template instead of inlining a full skeleton in the rules file

## Keep Rules Organized in the Rule File

- In the `<RULE_FILE>` `<TOPIC>.rules.md` keep group related rules (with header of
  level 2 ##) into logical sections (with header of level 1 #)
  ```
  # <Group 1>

  ## <Rule 1.1>

  ## <Rule 1.2>

  ...

  # <Group 2>
  ```
- Rules in the same group with header of level 1 should be cohesive

## Formatting Style

- Make sure it follows the conventions in
  - `.claude/skills/markdown.rules.md`
  - `.claude/skills/text.rules.md`