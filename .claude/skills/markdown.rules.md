This document contains all the rules that must be followed when writing markdown text

# Organization and Structure

## Headers and Organization

- Use headers and paragraphs:
  ```
  # Header 1

  ## Header 2
  ```
- Make sure that the headers start from level 1
  - **Bad**
    ```markdown
    ## Level 1

    - Hello

    ### Level 2

    - Good bye
    ```
  - **Good**
    ```markdown
    # Level 1

    - Hello

    ## Level 2

    - Good bye
    ```
- Use `##` for main sections with clear, descriptive titles
- Use `###` for subsections
- Capitalize major words in headings
- If a Markdown header doesn't have a title, complete it using the content of the
  following text
- Avoid level 4 headers (####), convert them into lists or bold text instead

## Body Structure

- Write in a direct, conversational tone
- Keep paragraphs short (2-4 sentences typically)
- Separate paragraphs with a single blank line
- Use frequent examples to illustrate points
- Maintain consistent spacing between sections
- Use blank lines to separate different content blocks

# Lists and Items

## Bullet Lists

- Write text using bullet lists following the directions in
  `.claude/skills/text.rules.md`
- Use `-` (dash) consistently for unordered lists
- Indent sub-items with two spaces
- Use ordered lists (`1.`, `2.`, etc.) when sequence matters
- Lists often follow a brief introductory sentence ending with a colon
- Example:
  ```markdown
  - The main advantages are:
    - **First advantage**: Description here
    - **Second advantage**: Description here
      - Sub-point with details
      - Another sub-point
  ```
- Use as many nested bullets as possible
  - When a bullet introduces items after a `:`, end the parent bullet at the `:`
    and move each item into its own sub-bullet
  - **Bad**:
    ```markdown
    - Orthogonality depends on the measure of the inputs: use Hermite
      polynomials for Gaussian inputs and Legendre polynomials for uniform
      inputs on $[-1, 1]$
    ```
  - **Good**:
    ```markdown
    - Orthogonality depends on the measure of the inputs:
      - Use Hermite polynomials for Gaussian inputs
      - Use Legendre polynomials for uniform inputs on $[-1, 1]$
    ```

## List of Items

- In lists of items:
  - Bold the first item whenever possible, e.g.,
    ```markdown
    - The main advantages are:
      - **First advantage**: Description here
      - **Second advantage**: Description here
        - Sub-point with details
        - Another sub-point
    ```
  - Use `:` to separate file and description instead of `-`
    - **Bad**:
      ```
      - notes_to_pdf.py - Main tool for converting notes to PDF/HTML/slides
      - render_images.py - Auto-renders diagrams
      ```
    - **Good**:
      ```
      - `notes_to_pdf.py`: Main tool for converting notes to PDF/HTML/slides
      - `render_images.py`: Auto-renders diagrams
      ```

## Checkboxes

- Always put a list marker before a checkbox: write `- [ ]` and `- [x]`, never a bare
  `[ ]` or `[x]` at the start of a line
  - A bare checkbox is not a list item, so linters and renderers merge consecutive
    lines into a single paragraph
- Indent the continuation lines of a wrapped checkbox item by 6 spaces, so that they
  align with the text after `- [ ] `
- E.g.:
  - **Bad**:
    ```markdown
    [ ] Look for related research
    [ ] Finalize the implementation plan
    [ ] Hack a quick end-to-end prototype (e.g., in 1-2 days) to show that you
        understood the problem and can make progress
    ```
  - **Good**:
    ```markdown
    - [ ] Look for related research
    - [ ] Finalize the implementation plan
    - [ ] Hack a quick end-to-end prototype (e.g., in 1-2 days) to show that you
          understood the problem and can make progress
    ```

# Text Formatting

## Use Verbatim

- Use verbatim for libraries, executables, scripts
  - E.g., `notes_to_pdf.py`, `python`, `pandas`
- Backtick each element of a tuple/triple individually, not the whole tuple
  - **Bad**: `` `(subject, relation, object)` ``
  - **Good**: ``(`subject`, `relation`, `object`)``

## Do Not Combine Bold with Verbatim

- Do not wrap bold around backtick-quoted text (verbatim + bold is redundant)
  - **Bad**: `**`lib_llm_cli.py`**`
  - **Good**: `` `lib_llm_cli.py` ``
- Backtick formatting already makes text visually distinct and bold adds no signal

## Emphasis Styles

- **Bold text** (`**text**`):
  - Use for key terms and important concepts
  - Use at the start of list items for headers/labels
  - Use for strong emphasis
  - Use bold sparingly and to highlight parts of text, not entire phrases
- _Italic text_ (`_text_`):
  - Use for questions and hypothetical scenarios
  - Use for terms being defined or emphasized
  - Use for "what if" scenarios
  - Use for the title of a section of a file: keep the double quotes and add italic
    around them
    - **Bad**: `` section "Keep One Plan" of `sw_project.rules.md` ``
    - **Good**: `` section _"Keep One Plan"_ of `sw_project.rules.md` ``
    - Keep the title on one line when wrapping the text, so that the italic
      markers stay together
- Keep the split clean: reserve **bold** for labels/key terms, use _italic_ for
  emphasized or contrasted terms inside a bullet
  - **Bad**: `**Composition** vs. **Comparison**` (both bolded mid-bullet)
  - **Good**: `_Composition_ vs. _Comparison_`
- **Inline code** (`` `code` ``):
  - Use for technical terms, variable names, or code snippets

## Word Choice

- Do not abuse bold in explanations of commands
  - **Bad**
    ```
    - **Extract with higher DPI** for better image quality:
    ```
  - **Good**
    ```
    - Extract with higher DPI for better image quality:
    ```
- Do not use the section sign (U+00A7): write `Sec. 5.1` to refer to a section
- Do not use &
  - **Bad**:
    ```
    Extraction & Conversion Tools
    ```
  - **Good**:
    ```
    Extraction and Conversion Tools
    ```

## Text Wrapping and Structure

- Wrap all generated prose text to 85 characters maximum
  - Line breaks improve readability and make diffs clearer
  - Fenced code blocks are exempt from this rule
  - Applies to all markdown text (documentation, rules, guides)
- Structure examples and explanations as nested bullet points instead of dense prose
  - **Bad** (dense wall of text):
    ```markdown
    Use verbatim for libraries like `pandas`, `numpy`, and
    `scikit-learn`. For example, when referring to the library
    for data manipulation, write `pandas` not pandas. Similarly,
    for the numerical computing library, write `numpy` not numpy.
    ```
  - **Good** (nested bullets with examples):
    ```markdown
    - Use verbatim for libraries, executables, scripts
      - E.g., `pandas`, `numpy`, `scikit-learn`
      - For data manipulation library, write `pandas` not pandas
      - For numerical computing library, write `numpy` not numpy
    ```

## Avoid Unstable Details

- Do not add details that change frequently and cannot be maintained
  - **Bad**: `` `lib_llm_cli.py` (637 lines) ``
  - **Good**: `` `lib_llm_cli.py` ``
- Line counts, version numbers, dates, and similar metrics drift and mislead when
  stale
- Prefer stable identifiers (file names, API names) over volatile metadata
- Avoid version-pinned product/model names in claims that go stale; prefer a generic
  phrase with a date qualifier
  - **Bad**: `**GPT-4-Turbo** and **Gemini-1.5-Pro** fail on this task`
  - **Good**: `frontier models (as of 2024) fail on this task`

# Code Blocks and Commands

## Leave Fenced Code Blocks Alone

- If there is a fenced code block, do not remove it

## Command Formatting

- Make sure all Linux/macOS shell commands are prepended with the appropriate prefix:
  - `>` when they are bash commands
  - `docker>` when they are commands run inside Docker
  - `claude>` when they are commands run inside Claude
  - `prompt>` when they are text typed into an LLM prompt
  - `LLM>` when they are text emitted by an LLM
- Render a literal prompt or model output as a fenced code block with the prefix, not
  as an inline italic quote
  - **Bad**: `_"Let's think step by step"_`
  - **Good**:
    ```text
    prompt> Let's think step by step
    ```
- E.g., convert:
  ```bash
  pipenv install requests
  pipenv shell
  ```
  to:
  ```bash
  > pipenv install requests
  > pipenv shell
  ```
- For long commands with multiple options, format with one option per line using
  backslash continuation:
  - **Bad** (single long line is hard to read):
    ```bash
    > notes_to_pdf.py --input data605/lectures_md/final_enhanced_markdown_lecture_2.txt --output tmp.pdf --type slides --skip_action cleanup_after --debug_on_error --toc_type navigation --filter_by_slides 1:4
    ```
  - **Good** (one option per line is clearer):
    ```bash
    > notes_to_pdf.py \
      --input data605/lectures_md/final_enhanced_markdown_lecture_2.txt \
      --output tmp.pdf \
      --type slides \
      --skip_action cleanup_after \
      --debug_on_error \
      --toc_type navigation \
      --filter_by_slides 1:4
    ```

## Code Block Syntax

- Make sure all fenced blocks have a syntax description (e.g., python, markdown,
  verbatim)
  - **Bad**:
    ```
    > rig "pattern"
    ```
  - **Good**:
    ```bash
    > rig "pattern"
    ```

## Fenced Code Blocks

- Every fenced code block must have a valid programming language (e.g., `python`,
  `bash`, `latex`, `verbatim`)
  - E.g.:
    ````markdown
    ```python
    ````
  - If it doesn't have a valid tag, infer it from the content. If unsure, leave it empty
- The fenced code block should be aligned with the text and the bullet points:
  ````markdown
  - Do this and that:
    ```bash
    > do_this_and_that
    ```
  ````

# Visual Elements

## Tables

- Use standard Markdown tables for comparisons:
  ```markdown
  
  | Column 1 | Column 2 | Column 3 |
  | :------- | :------- | :------- |
  | Data 1   | Data 2   | Data 3   |

  ```
- Use left-aligned columns (`:-------`)
- Keep column headers bold where appropriate
- If the file describes commands, add a table at the beginning with a summary of all
  commands

## Diagrams

- Use diagrams instead of long text descriptions when possible
- Summarize systems or relationships using:
  - Graphviz
  - Mermaid
  - TikZ-style charts
- For software architecture diagrams, use PlantUML with C4 style, never Mermaid
  - C4 model: Context, Container, Component, Code
  - Follow `.claude/skills/C4.rules.md`
- Add annotation arrows and layered explanations

## Links

- Use standard Markdown format: `[text](URL)`
- Link to external references and sources
- Use descriptive link text

## Links to Files and Dirs

- This section is the only place that says how to write a link to a file or dir of
  a repo: skills, rules, and templates refer to it and do not restate it
- Make a reference to a file or dir clickable only in a file written primarily for
  people, e.g., a README, a how-to guide, a design doc, or a paper list
  - There, write every such reference as a link, not as plain code
- In a file written primarily for an agent, write the path in backticks, never as
  a link
  - E.g., every file under `.claude/`, `CLAUDE.md`, a `prompt.*.md` file, or a task
    instruction file
  - The only exception is the skeleton in a template, which shows the links that
    the generated file for people must contain
- Use a path from the root of the repo that contains the doc, with a leading `/`
  - Do not use a relative path (e.g., `../a.md`) or a GitHub URL
- Use the same form for a file in a submodule, with the path through the submodule
  dir
  - E.g., ``[`helpers.hllm`](/helpers_root/helpers/hllm.py)``
- Write the real path, not the path through a symlink
  - E.g., `/helpers_root/.claude/skills/slides.rules.md` and not
    `/.claude/skills/slides.rules.md`, when `.claude` points to
    `helpers_root/.claude`
- Keep the text of the link as the name used in the doc, so that the doc still
  reads well as plain text, and put the full path in the target
  - E.g.,
    ``[`estimate_paper_quality.py`](/research/Estimate_academic_paper_quality/estimate_paper_quality.py)``
- End the path of a dir with `/`
- Encode a space in a path as `%20`
- Do not turn these into links:
  - A path in a fenced code block, a diagram, or a header
  - A command with its arguments, e.g., `gen_slides.py -i <FILE>`
  - A name that does not point to one file, e.g., `tmp.*`, `<BOOK>/book_map.md`, or
    a generic `book_map.md`
  - A `Generated by` line, since skills match it verbatim
  - A value that a skill or a script reads, e.g., a `// From:` line
- Preview a doc with `open_md.py -i <doc>`, which rewrites the links in the
  rendered copy only
  - `--link_type branch` or `master` opens the files on GitHub

## Anchors

- Point to a header with `<path>#<anchor>`, or with `#<anchor>` inside the same doc
- Build the anchor from the header text like GitHub does:
  - Lowercase the header
  - Drop every char that is not a letter, a digit, a space, `-`, or `_`
  - Replace each space with `-`
  - E.g., ``### `R3` (Bibliographic source)`` gives `#r3-bibliographic-source`

## Links in Text Published Outside the Repo

- A blog post, a PR or issue description, an email, or an Asana task cannot use a
  path from the root of the repo: use the full URL
  - E.g.,
    ``[`helpers/hcache_simple.py`](https://github.com/causify-ai/helpers/blob/master/helpers/hcache_simple.py)``
  - Get the URL with `to_github.py --input <path>`, adding `--use_master` for
    `master`

## Mathematical Notation

- **Inline math**: `$E = mc^2$`
- **Block math**:
  ```markdown
  $$
  E = mc^2
  $$
  ```
- Reserve math mode for real equations; do not wrap plain multipliers or ratios
  - **Bad**: `$10$-$30\times$ cheaper`
  - **Good**: `10-30x cheaper`
