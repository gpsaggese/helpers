- Conventions for a book map (`book_map.md`): a book's title, audience, roadmap,
  and chapter table of contents mapped to the source material
- Follow the template `.claude/templates/book_map.template.md`

# Concepts

- `book_map.md`: the map of a book or course
  - E.g., `book_Agentic_AI/book_map.md`, `book_springer/book_map.md`
- `chap_toc`: the description of a chapter, i.e., its `### Topics`
- `skeleton_slides`: the high-level flow of slides
  - Contain only H1, H2, `*`, and optionally
    `// From <file>:<line number> 'reference'`
  - Use H2 only for a group of at least 5 slides (see
    `.claude/skills/slides.rules.md`, "Section Structure")
- `lesson_slides`: complete slides on a topic (e.g., data605, msml610), or merged
  from existing lesson slides (e.g., book_springer)
  - Merged slides cite their sources with `// From: ...` comments under the slide
    title, per `.claude/skills/slides.rules.md` "Source Attribution"
- `slide_tutorials`: the notebooks of `lesson_slides`
- `book_chap`: the tex or typst file with the book text of `lesson_slides`
- Keep `book_map.md`, `chap_toc`, `lesson_slides`, `slide_tutorials`, and
  `book_chap` in sync: they describe the same content at different levels

# Writing

## Text

- Follow `.claude/skills/markdown.rules.md` and `.claude/skills/text.rules.md`
- Follow `.claude/skills/typst.rules.md` for book chapters in typst
- Write a chapter as `<NN>: <Chapter Title>`, with a colon, in the Short TOC, the
  Roadmap, and the chapter heading
- `<NN>` is zero-padded, two digits, and consecutive
  - Start at `01`, or at `00` when the first chapter is a prologue

## Bold and Italic in Chapter Text

- Use bold only for the first, defining occurrence of a term in a chapter's body
- Use italic to emphasize a concept without defining it
- In Roadmap and Summary chapters, use only italic, never bold
- Keep tag density low

# Summary and Roadmap

## Summary

- In `## Title`, write 1-2 alternative titles or framings
- In `## Target Audience`, write 2-3 bullets on the reader and the assumed
  background
- In `## Approach of the Book`, say what the book focuses on (e.g., minimal math,
  intuition, toy examples, theory made operational via packages and notebooks),
  and where to go one level deeper (classes, books, papers)
- In `## All Lesson Materials`, list the source dirs and globs that
  `### Lesson Materials` can draw from

## Short TOC

- List every part and chapter in book order, in sync with the `# Part` and
  `## <NN>:` headings of `# Detailed TOC`
- Write the part title without the `Part <ROMAN>:` prefix
- Do not list chapter topics: they belong in `### Topics`
- Do not add an introductory bullet or a heading per part

## Roadmap

- Fill the columns of the tracking table with
  - `Chap`: `<NN>: <Chapter Title>`
  - `Slides`: the deck file name, or `N/A` when the chapter has no deck
  - `Slides %`: a completion percentage
  - `Criticize`, `Book`: a completion percentage or `yes`
  - `Tutorial`: the notebook file name
- Leave a cell blank when the work has not started
- Use the part title of the Short TOC in each bold part row
- In `## Tutorials`, with no notebooks, replace the fenced block with one bullet
  that says so

# Detailed TOC

## Parts and Appendix

- A `# Part` can open with 1-3 bullets on what the part covers
- `# Appendix` is optional

## Chapter Template

- Use only the `###` subsections of the template, in its order
- `### TODO` (open items) and `### Notes` (open questions, caveats) are optional

## Goals

- Write 3 bullets, each under 100 characters, on what the chapter achieves

## Topics

- Write level-1 bullets as subchapter titles, level-2 bullets as their topics
- Keep the section at most 25 lines and 200 words, not counting `Why AI` blocks
- A `Why AI` block is optional, and each book chooses whether to use it
  - It is the last level-2 bullet of a topic
  - It pairs each problem with how AI, ML, or coding automation helps

## Slides

- List the chapter's deck files in `<BOOK>/lectures_source/*.smd`
- With no deck, write `- N/A: no dedicated deck yet`
- Keep each deck about 30-35 slides

## Lesson Materials

- List the source files used to create the chapter's deck
  - A source can be a lecture, tutorial, doc, blog post, skill, note, or paper
  - Do not list the chapter's own deck; a deck of another chapter is allowed
- Read the chapter's `### Topics` and the candidates in `## All Lesson Materials`,
  then list which sources cover which topics
- Set the coverage percentage of a source to the share of the chapter's
  `### Topics` that it covers
  - Compute it from the content of the source file, not from its title or a guess
  - The percentages do not need to sum to 100%
- Omit a source that covers less than 10%
- Order the sources by descending coverage
- End with `_Not covered_`: the share and the list of the topics no source covers
- For a chapter that is not assessed yet, write only
  `// TODO(gp): Fill the lesson materials`, with no percentage
