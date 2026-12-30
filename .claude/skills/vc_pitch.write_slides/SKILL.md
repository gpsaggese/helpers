---
description: Write a VC pitch deck of at most 12 slides as smd slides
model: opus
argument-hint: "<TOPIC> [<COMPANY>] [<FOUNDERS>] [<ROUND>] [<ASK>] [<NUM_SLIDES>] [<LOGO_PATH>] [<OUTPUT_FILE>] [--only_plan]"
---

# Goal
- Given a company description, write a venture capital (VC) pitch deck of at most
  12 slides in smd format
- The deck covers at least: the problem, the solution, the addressable market, and
  the go-to-market plan
- Write an investment pitch, not a lecture. Follow `## Pitch Style` of
  `.claude/skills/vc_pitch.rules.md`
- Follow `.claude/skills/slides.rules.md`, except where
  `.claude/skills/vc_pitch.rules.md` overrides it (sections,
  `Roadmap`, `Summary`, `References`)
- Follow the slide syntax in `.claude/templates/slides.template.md`
- Follow `.claude/templates/vc_pitch_slides.template.md` for the slide order and
  the content of each slide

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Write the plan to `tmp.vc_pitch.write_slides.<INPUT_REF>.plan.md`, then stop without
  executing the skill
  - The `.plan.md` suffix keeps the plan separate from the deck

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Workflow

## Role
- Act as a startup founder who pitched seed and Series A investors, and as a VC
  partner who has read thousands of decks
- The audience is a VC investment committee: technical, financial, short on time,
  and skeptical
  - Each slide answers one investor question in under 30 seconds of reading

## Input
- The user provides:
  - A company description, notes, or a file `<TOPIC>`. Read the file if given
    - If there is no company description, ask the user once, then stop
  - (Optional) `<COMPANY>`: company name
    - Default: `NewCo`, with a TODO to replace the working name
  - (Optional) `<FOUNDERS>`: founder names
  - (Optional) `<ROUND>`: funding round, e.g., `Seed`, `Series A`
  - (Optional) `<ASK>`: amount raised
  - (Optional) `<NUM_SLIDES>`: number of slides, from 10 to 12
    - Default: `<NUM_SLIDES> = 12`. Outside 10-12, use the closest bound
  - (Optional) `<LOGO_PATH>`: logo path relative to the repo root
    - Default: a placeholder logo (see `## Add Logo`)
- Use only facts present in the input
  - Do not invent market sizes, revenue, customers, growth rates, or biographies
  - For each missing fact, write a `\<PLACEHOLDER\>`, with no TODO (see
    `## Flag Doubts` and `## Placeholders and Special Characters`)

## Plan Deck
- Write a one-line pitch `<TAGLINE>` of at most 15 words: the customer, the pain,
  and the outcome
  - E.g., `Cut month-end close from 10 days to 2 for mid-size finance teams`
- Fit the deck in `<NUM_SLIDES>` slides, never more than 12
  - The count includes `* Elevator Pitch`
  - The count excludes `* Sources`
- Always keep these 10 slides, the minimum deck
  - `* Elevator Pitch`
  - Problem slide
  - Solution slide: includes the product and how it works, with a diagram
  - Market slide: TAM, SAM, and SOM
  - Competition slide
  - Why now and moat slide
  - Business model slide: includes unit economics and a 3-year revenue path
  - Go-to-market slide
  - Team slide
  - Ask slide: includes the reasons to invest
- Add the Traction slide when `<NUM_SLIDES>` is 11 or 12
  - When `<NUM_SLIDES>` is 10, put the traction in one `@Traction@` lead-in on
    `* Elevator Pitch`
- Add the objection slide when `<NUM_SLIDES>` is 12 (see `## Objection Slide`)
- Do not add a slide for the product, existing alternatives, or financials, since
  the slides above already carry them
- Keep the order from `## Deck Structure`

## Add Logo
- If the user gave no `<LOGO_PATH>`, download a placeholder logo showing the company
  name
  ```bash
  > curl -sSL -o <SCRATCH_DIR>/logo.png "https://placehold.co/480x160/0B2545/FFFFFF/png?text=<COMPANY>&font=montserrat"
  > file <SCRATCH_DIR>/logo.png
  ```
  - Replace each space in `<COMPANY>` with `+` in the URL
  - Download into a new, empty `<SCRATCH_DIR>` and confirm `file` reports
    `PNG image data`
  - Copy it to `assets/images/<COMPANY>_logo_placeholder.png` and set `<LOGO_PATH>`
    to that path
  - Add a TODO to replace the placeholder with the real logo
- Never keep the default logo of `type=UMD_slides`. A university logo makes the deck
  read as a lecture

## Write Slides
- Write the metadata block first, then every slide
- Follow `.claude/skills/vc_pitch.rules.md` for slide content
- Use the heading of the template slide as the title of each slide (see
  `## Slide Titles`)

## Add Visuals
- Follow `.claude/skills/figure.rules.md`
- Add at least 3 figures
  - A product or solution diagram
  - The nested TAM, SAM, SOM diagram on the market slide
  - The phase diagram on the go-to-market slide
- Put each figure or table beside its text in columns, per
  `.claude/skills/slides.rules.md` `# Visuals`
  - Use 60/40 by default
  - Use 65/35 when the text needs more room (e.g., the market slide)
  - Use 55/45 when the right column holds a table (e.g., the business model
    slide)
- Draw the product flow top to bottom, with the customer steps and the company
  steps in two side-by-side clusters, numbered in the order they happen
- Draw TAM, SAM, SOM as nested Graphviz clusters, with the beachhead as a box
  inside SOM
- Draw go-to-market phases top to bottom, with `fontsize=16` and subtitle
  `point-size="13"`, so labels stay readable in a 40% column
- Follow `.claude/skills/graphviz.rules.md` and the "Architecture Style" section of
  `.claude/templates/graphviz.template.md`
- Use a `styled-table` for numbers investors compare: competition, unit economics,
  cost sensitivity, use of funds
  - Follow `.claude/skills/slides.rules.md` `## Typst Tables`

## Flag Doubts
- A `\<PLACEHOLDER\>` is already the flag for a missing fact
  - Never add a TODO above a bullet only because it has a placeholder
  - The reader finds each gap by searching for `\<`
- Put a TODO comment right above a bullet only in these two cases
  - **Uncertain**: the bullet has a real value that is a number or claim from
    memory, a self-made estimate, or an unverified source
    ```
    // TODO(gp): Check <WHAT> : <WHY IN DOUBT>
    ```
  - **Missing, with no placeholder**: the input lacks a fact that no
    `\<PLACEHOLDER\>` can stand for, e.g., a whole table or a claim
    ```
    // TODO(gp): Provide <WHAT> : not in the input
    ```
  - Start the comment at column 0
  - Wrap a long TODO on more lines, each starting with `//` at column 0
  - Put a TODO that covers a whole slide right above the slide title
- Never indent the comment. The preprocessor strips only lines that start with `//`,
  so an indented comment renders inside the slide
- **Bad** (the placeholders already show what is missing, so the TODO repeats them)
  ```markdown
  // TODO(gp): Provide <N_REQ>, <N_BUYERS>, and <N_PAID> : not in the input
  - @Observed funnel@: \<N_REQ\> requests logged $\to$ \<N_BUYERS\> active
    buyers $\to$ \<N_PAID\> paying buyers
  ```
- **Good** (placeholders only)
  ```markdown
  - @Observed funnel@: \<N_REQ\> requests logged $\to$ \<N_BUYERS\> active
    buyers $\to$ \<N_PAID\> paying buyers
  ```

## Save Result
- Save the deck to `<OUTPUT_FILE>`
  - If the user gave an output path, use it
  - Otherwise, create `tmp.vc_pitch.write_slides.<INPUT_REF>.md` in the current dir
    - `<INPUT_REF>` is the input file name without extension, or `<COMPANY>` in
      lowercase with underscores
  - A deck in a course `lectures_source` dir uses the extension `.smd`
  - A standalone deck outside `lectures_source` uses `.md`, which
    `class_scripts/gen_slides.py` treats as standalone
- Add the `Generated by` comment right after the metadata-comment block per
  `.claude/skills/skill_runtime.rules.md` `## Generated File Provenance`
- If `<OUTPUT_FILE>` already exists, ask the user before overwriting it

## Render and Check Layout
- Render the deck to `<PDF_FILE>`, which `gen_slides.py` writes next to
  `<OUTPUT_FILE>`
  ```bash
  > gen_slides.py -i <OUTPUT_FILE> --slides_engine typst --notes_to_pdf_args="--skip_action open_pdf"
  ```
- Confirm each slide fits on one page
  - `<PDF_FILE>` must have `<NUM_SLIDES> + 2` pages: the slides, the title page, and
    `* Sources`
  ```bash
  > pdfinfo <PDF_FILE> | grep Pages
  ```
- Build a contact sheet and check every page
  ```bash
  > pdftoppm -png -r 50 <PDF_FILE> <SCRATCH_DIR>/p
  > magick montage <SCRATCH_DIR>/p-*.png -tile 4x -geometry +4+4 <SCRATCH_DIR>/sheet.png
  ```
- Fix each defect, then render again
  - A slide that spills onto an extra page: cut words, inline a formula, or widen
    the text column
  - Overlapping table cells: shorten the text or raise the weight in `col-widths`
  - A placeholder missing from the PDF: escape it (see
    `## Placeholders and Special Characters`)

## Report
- Do not print the slides on screen
- Print only the paths of `<OUTPUT_FILE>` and `<PDF_FILE>`, the list of all TODO
  comments, and the list of all distinct `<PLACEHOLDER>` names to fill

# Conventions

- Read `.claude/skills/vc_pitch.rules.md` before you plan the deck, and follow
  all of it
  - A `## <SECTION>` named in this skill that is not in this file is in the rules

# Constraints
- Total slides: at most 12, counting `* Elevator Pitch`, excluding `* Sources`
- Each slide fits on one PDF page
- At most 7 top-level bullets per slide and 3 lines per bullet
- Wrap text at 80 columns, except inside Typst and Graphviz code blocks
- No lecture tags (`@Definition@`, `@Fact@`, `@Example@`) and no `#` or `##`
  headers
- No emoji and no non-ASCII characters (use LaTeX, e.g., `$\to$`)
- No `---` page separators and no period at the end of a bullet
- Do not join two clauses with a dash inside a bullet. Use a sub-bullet or a colon
- Do not use `\text{...}` in math mode
- Do not write `// From:` lines, since a pitch has no source slides
- Do not invent facts. Every figure comes from the input, or is a
  `\<PLACEHOLDER\>`. Add a TODO comment only as `## Flag Doubts` says

# Verification
- [ ] Without an output path from the user, the output file is
      `tmp.vc_pitch.write_slides.<INPUT_REF>.md` (`.smd` in `lectures_source`) in the
      current dir
- [ ] Count the slides. The output must have at most 12
  ```bash
  > grep '^\* ' <OUTPUT_FILE> | grep -v '^\* Sources$' | wc -l
  ```
- [ ] Confirm the fixed slides and the four required topics are present
  ```bash
  > grep -c '^\* Elevator Pitch$' <OUTPUT_FILE>
  > grep -c '@With ' <OUTPUT_FILE>
  > grep -cE '@(TAM|SAM|SOM)' <OUTPUT_FILE>
  > grep -c '@Beachhead@' <OUTPUT_FILE>
  ```
- [ ] Confirm every TODO comment starts at column 0
  ```bash
  > grep -n '^ \+// TODO' <OUTPUT_FILE>
  ```
- [ ] Confirm each real number that has no source has a `// TODO(gp)` line above it
- [ ] Confirm no `// TODO(gp)` line sits above a bullet that has a `\<PLACEHOLDER\>`
      and no doubt about a real value
- [ ] Confirm the deck has at least 3 figures and at least one `styled-table`
- [ ] Confirm every top-level bullet starts with an `@Label@:` lead-in, except
      the founder bullets on the Team slide
- [ ] Confirm `// logo=` points to an existing file and `// Authors=` lists the
      founders in the order the user gave
- [ ] Confirm the slide order follows the template
      `.claude/templates/vc_pitch_slides.template.md`
- [ ] Confirm each slide title equals a template heading (see `## Slide Titles`),
      except `* Sources` and the objection slide
  ```bash
  > grep '^\* ' <OUTPUT_FILE>
  > grep '^# ' .claude/templates/vc_pitch_slides.template.md
  ```
- [ ] Confirm that the slides render and each slide fits on one page (see
      `## Render and Check Layout`)
