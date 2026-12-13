- Conventions for maintaining a book map (`book_map.md`) that tracks a book's title,
  audience, roadmap, and chapter-by-chapter table of contents mapped to existing
  source material
- `.claude/templates/book_map.template.md` is the skeleton of a book map

# Concepts

- `book_map.md`: the map of a book / course
  - E.g.,
    - `book_Agentic_AI/book_map.md`
    - `book_springer/book_map.md`
- `chap_toc`: contains a description of a book chapter
  - It corresponds to the `### Topics` in a map
- `skeleton_slides`: describes the high level flow of slides
  - Contain only H1, H2, \* and optionally `// From <file>:<line number> 'reference'`
  - Use H2 only for a group of at least 5 slides (see
    `.claude/skills/slides.rules.md`, "Section Structure")
- `lesson_slides`: complete slides on a topic
  - E.g., data605, msml610, book_springer
  - The slides can be on a topic (e.g., from data605, msml610) or merged slides from
    existing lesson slides (e.g., book_springer)
  - Merged slides cite their lecture/paper sources with `// From: ...` comments right
    under the slide title; see `.claude/skills/slides.rules.md` ("Source
    Attribution") for the exact syntax
- `slide_tutorials`: notebooks associated with `lesson_slides`
- `book_chap`: a tex / typst file storing the text of the book corresponding to the
  `lesson_slides`

## Invariants

- We need to maintain in sync the following data:
  - `map`
  - `chap_toc`
  - `lesson_slides`
  - `slide_tutorials`
  - `book_chap` since they are representation at different levels of abstraction of
    the same content (i.e., a book / course)

# Overall Structure

- A book map has these level-1 headings, in this order:
  - `# Summary`, with these level-2 sections:
    - `Title`, `Target Audience`, `Approach of the Book`, `Short TOC`,
      `All Lesson Materials`
  - `# Roadmap`: the tracking table, followed by `## Tutorials` and `## TODOs`
  - `# Detailed TOC`: the chapters, grouped into parts
  - `# Appendix` (optional): material that does not belong to a chapter
- In `# Detailed TOC`:
  - Each part is a level-1 heading `# Part <ROMAN>: <Part Title>`
  - A part can open with 1-3 bullets that say what the part covers
  - Each chapter is a heading `## <NN>: <Chapter Title>` that follows the Chapter
    Template below

# Writing Conventions

- Follow `.claude/skills/markdown.rules.md` and `.claude/skills/text.rules.md` for
  text formatting
- Follow `.claude/skills/typst.rules.md` when writing book chapters in typst
- Keep coverage percentages grounded in the actual source files, not guessed
- Write a chapter as `<NN>: <Chapter Title>`, with a colon, in the Short TOC, the
  Roadmap, and the chapter heading
- `<NN>` is zero-padded, two digits, and consecutive
  - Start at `01`, or at `00` when the first chapter is a prologue

## Bold and Italic in Chapter Text

- Reserve bold for a term's first, defining occurrence in a chapter's body text
- Use italic to emphasize a concept without introducing a formal definition
- Do not bold text in Roadmap or Summary chapters: they read as flowing narrative,
  not reference material, so italic is the only emphasis allowed there
- Keep tag density low: tagging too many terms spreads the signal thin and defeats
  the purpose of emphasis

# Section Details

## Title

- 1-2 bullets giving alternative titles/framings for the same book

## Target Audience

- 2-3 bullets: who the reader is, and what background/prerequisites are assumed

## Approach of the Book

- Bullets describing what the book focuses on (minimal math, intuition, toy examples,
  making theory operational via packages, notebooks) and what resources it points
  readers to for going one level deeper (classes, books, papers)

## Short TOC

- Nested bullets: level-1 is the part title, level-2 is `<NN>: <Chapter Title>`
  - Write the part title without the `Part <ROMAN>:` prefix
- Do not list chapter topics: they belong in `### Topics`
- Do not add an introductory bullet or a heading per part
- Lists every part and chapter in book order; kept in sync with the `# Part` and
  `## <NN>:` headings in Detailed TOC

## All Lesson Materials

- Inventory of source directories/globs each chapter's `### Lesson Materials` can
  draw from
  ```markdown
  - `course/all_tocs.md`
  - `course/resources.md`
  - `course/lectures_source/*.smd`
  ```

## Roadmap

- The tracking table is a Markdown table with these columns, in this order:
  - `Chap`: `<NN>: <Chapter Title>`
  - `Slides`: the deck file name, or `N/A` when the chapter has no deck
  - `Slides %`: completion percentage
  - `Criticize`: completion percentage or `yes`
  - `Tutorial`: the notebook file name
  - `Book`: completion percentage or `yes`
- Leave a cell blank when the work has not started
- A bold `**<Part Title>**` row (all other columns empty) separates the parts
  - Use the part title of the Short TOC
- `## Tutorials` is a `>` blockquote with the `find` command used to list the
  notebooks, followed by a fenced (no language) block with the resulting file paths
  - With no notebooks, replace the block with one bullet that says so
- `## TODOs` is a flat bullet list of outstanding cross-chapter work

## Chapter Template

- Each chapter (`## <NN>: <Chapter Title>`) uses this fixed set of `###` subsections,
  in this order:
  - `Goals`
  - `Topics`
  - `TODO` (optional)
  - `Slides`
  - `Lesson Materials`
  - `Notes` (optional)

## Goals

- 3 bullets, each under 100 characters, stating what the chapter achieves

## Topics

- Nested bullets: level-1 bullets are subchapter titles, level-2 bullets are a short
  list of topics under that subchapter
- Template:
  ```markdown
  ### Topics
  - Topic 1
    - Subtopic 1.1
    - Subtopic 1.2
  - Topic 2
    ...
  ```
- Keep the section at most 25 lines and 200 words, not counting `Why AI` blocks
- A `Why AI` block is optional, and each book chooses whether to use it
  - It is the last level-2 bullet of a topic
  - It pairs each problem with how AI, ML, or coding automation helps

## TODO

- Optional; open items for the chapter as a checkbox list (`- [ ] ...`)

## Slides

- Pointer(s) to the `<BOOK>/lectures_source/*.smd` file(s) holding the chapter's
  slide deck
- With no deck, write `- N/A: no dedicated deck yet`
- Each deck should be about 30-35 slides

## Lesson Materials

- Lists the source files used to create the chapter's deck
  - A source can be a lecture, tutorial, doc, blog post, skill, note, or paper
- Do not list the chapter's own deck, i.e., a file in its `### Slides`
  - A deck of another chapter of the same book is allowed
- For each chapter, read its `### Topics` and the candidate sources listed in
  `## All Lesson Materials`, then list which sources cover which topics
- The coverage percentage of a source is the share of the chapter's `### Topics`
  that the source covers
  - The percentages do not need to sum to 100%
- Omit a source that covers less than 10%
- Order sources by descending coverage percentage
- Reference the actual source files (not just their titles) to verify coverage
- Close with a `_Not covered_` bullet naming the topics no source addresses
- For a chapter that is not assessed yet, write only
  `// TODO(gp): Fill the lesson materials`, with no percentage
- Template:
  ```markdown
  ### Lesson Materials
  - `pointer to a source file`
    - [<Amount used>]: topics
  - ...
  - _Not covered_
    - [<Amount of topics not covered by any source>]: <topics>
  ```
- Example:
  ```markdown
  ### Lesson Materials
  - `msml610/lectures_source/Lesson11.1-Decision_Making_with_Causal_Models.smd`
    - [95%]: Causal effects to expected value, EVPI/EVSI, Bayesian optimization,
      causal multi-armed bandits, exploration vs. exploitation
  - `msml610/lectures_source/Lesson09.3-Multi_Armed_Bandits.smd`
    - [90%]: Thompson sampling, UCB, epsilon-greedy, contextual bandits, regret
      bounds
  - _Not covered_
    - [50%]: Minimax/distributional robustness against model misspecification,
      formal sensitivity analysis, advanced acquisition-function design
  ```

## Notes

- Optional freeform bullets for open questions or caveats about the chapter
