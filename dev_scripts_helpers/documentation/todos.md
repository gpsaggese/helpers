# IN PROGRESS

## compress_figures.py (IN PROGRESS)

### [.] compress_figures.py

- [x] Build dev_scripts_helpers/documentation/compress_figures.py
- [ ] Run it on msml610/lectures_slides/figures

## lint_text.py (IN PROGRESS)

### [.] lint_text.py compare different backend
- prettier doesn't handle well
  - //
  - The * slides

- Add an option to compare the output before / after the run and make sure the
  code is not distorted
  - pandoc -t markdown?, pandoc html?

## Books & Blogs (IN PROGRESS)

### [.] Improve flow for Academic Articles

- [x] Add a script to download an HTML file to markdown

- [ ] Merge the flows if possible
  ```
  ./dev_scripts_helpers/documentation/summarize_chapters.py
  ./dev_scripts_helpers/documentation/summarize_md.py
  .claude/skills/markdown.summarize/SKILL.md
  ```
  - html_to_md.py + /markdown.summarize seems to work well
  - summarize_chapters.py seems a worse version than /markdown.summarize
  - Maybe summarize_md.py allows to summarize in one shot or chapter by chapter

2023.Zanga.et.al.A_Survey_on_Causal_Discovery_Theory_and_Practice

Zanga et al, "A Survey on Causal Discovery Theory and Practice" (2023)

Also use arxiv link whenever possible

```
> download_academic_paper.py -i https://arxiv.org/pdf/2305.10032
> convert_pdf_to_md.py -i 2023.Zanga.et.al.A_Survey_on_Causal_Discovery_Theory_and_Practice.pdf
> summarize_md.py
```

/markdown.summarize
/text.explain
/text.extract_ideas

```
> download_academic_paper.py -i https://arxiv.org/pdf/1602.04938.pdf
claude> /text.extract_ideas 2016.Ribeiro_et_al.Why_Should_I_Trust_You_Explaining_the_Predictions_of_Any_Classifier.pdf
> mv 2016.Ribeiro_et_al.Why_Should_I_Trust_You_Explaining_the_Predictions_of_Any_Classifier.* "$PAPERS_ROOT_DIR"/2026
claude> /book.incorporate_content ~/Library/CloudStorage/GoogleDrive-saggese@gmail.com/My Drive/papers/2026/2016.Ribeiro_et_al.Why_Should_I_Trust_You_Explaining_the_Predictions_of_Any_Classifier.ideas.md
```

# BACKLOG

## render_images.py (BACKLOG)

### [ ] Add an option to only render without commenting out the code

### [ ] Render many different files at once using parallel code

### [ ] Clarify what is the boilerplate for Latex and Tikz

### [ ] Improve documentation

  - `helpers_root/dev_scripts_helpers/documentation/render_images.py`
  - `helpers_root/dev_scripts_helpers/documentation/test/test_render_images.py`
  - `helpers_root/docs/tools/documentation_toolchain/all.render_images.explanation.md`

### [ ] Publish blog

  - `website/docs/blog/posts/draft.in_5_mins.helpers_render_images.md`

### [ ] Add support for inlined images
- Extend render_images.py to also support inlined images
  ```
  // include:msml610/lectures_source/figures/L02.5.Testing_Data_For_Training.tex "Testing Data For Training"
  ```

## run_latex.py (BACKLOG)

### [ ] Replace run_latex.sh with run_latex.py
- ./helpers_root/dev_scripts_helpers/documentation/run_latex.py
- Make sure there is a step to render_images.py

### [ ] Improve ./book_springer/book/run_latex.sh
- [ ] Copy ./book_springer/book/latex_abbrevs.tex here

## lint_text.py (BACKLOG)

### [ ] Add a typst preprocessing stage for citations

- Add a preprocessing stage for typst that handles the citation
  ```
  George Box's observation that #emph[all models are wrong, but some are useful] #cite(
    "box1976science",
  ) reframes the goal: we are not seeking truth in a model's assumptions, only
  ```

- I don't understand why the , is added and it is done this way

### [ ] Test lint_txt.py with new backends

lint_txt.py -i dev_scripts_helpers/ai/README.md --backend mdformat --mode uvx

Better / faster markdown formatting
test_hmarkdown_formatting.py
```
> pytest helpers/test/test_hmarkdown_formatting.py
> pytest helpers/test/test_hmarkdown_formatting.py::Test_format_md_comparison_and_performance
```

mdformat .claude/skills/slides.write/SKILL.md --number

Need to disable the protection and keep it only for prettier

Merge --backend and --mode

### [ ] Make Header Extraction Fence-Aware

- Problem:
  - `helpers/hmarkdown_headers.is_header()` matches `#+\s+` with no tracking of
    fenced code blocks
  - A shell comment at column zero inside a fenced block is parsed as a header
    and splits a rule mid-block
  - `.claude/skills/slides.rules.md` already contains fenced lines that match the
    header pattern at level 2
- Change:
  - Track ``` ``` fences in `extract_headers_from_markdown()` and skip lines inside
    them
- Done when: a rule file with a fenced `# comment` line yields the same section
  count as before the fence was added

### [ ] Document and improve flow to convert Gdoc to md

convert_docx_to_markdown.py --docx_file 'draft.docx'  --md_file real_world.md

lint_txt.py -i blog/docs/work_in_progress/Do_We_Have_This_Feature.md --use_dockerized_prettier --use_dockerized_markdown_toc -v DEBUG

Improve the control over the actions
No need to specify -o
Merge code from ./helpers_root/docs/mkdocs/fix_markdown2.sh
Convert ’
This should be shared between convert_docx_... and lint_txt.py

### [ ] Script / skill to rename image names in markdowns

Check images
Images should have the same name as the file
If not, rename them

## notes_to_pdf.py (BACKLOG)
HelperTask1276: Port slides flow to typst
https://github.com/causify-ai/helpers/issues/1276

### [ ] Convert md tables to typst natively

### [ ] Create unit test on the template

```
> notes_to_pdf.py -i .claude/templates/lectures.template.md -o lectures.pdf --type slides --slides_engine typst
```

- both typst and latex, freeze the tex, typst output

- Have a manual way to render it as a reference

### [ ] Clean up of slides

- Probably this is best with an LLM
  - Use \defeq when defining something
  - Make sure the sum of the vertical spaces is 100%

### [ ] Use AST transform by default

- Typst flow should use this `--use_pandoc_ast_transform` by default

### [ ] Finish Test_notes_to_pdf_color_abbrevs_in_math

### [ ] Extend notes_to_pdf.py

\begingroup \tiny \centering

-> ::: {.center size=tiny}

### [ ] Improve coverage of unit testing

```
> pytest dev_scripts_helpers/documentation/test/
```

- [ ] Do test runs and which is disabled?
- [ ] What is the coverage?
- [ ] What is not tested?

- [ ] Check CsfyIssue8889

dev_scripts_helpers/documentation/test/test_notes_to_pdf.py   85     12      8      2    83%
dev_scripts_helpers/documentation/preprocess_notes.py        349     78    140     19    77%
dev_scripts_helpers/documentation/render_images.py           381    174    142      9    53%

dev_scripts_helpers/dockerize/lib_pandoc.py                  110     40     20      3    59%
dev_scripts_helpers/dockerize/lib_prettier.py                124     15     34      6    84%

helpers/hmarkdown.py                                          13      0      0      0   100%
helpers/hmarkdown_bullets.py                                  93     81     44      0     9%
helpers/hmarkdown_coloring.py                                108     59     38      5    41%
helpers/hmarkdown_comments.py                                 28      9     10      3    63%
helpers/hmarkdown_div_blocks.py                               54     23     24      4    55%
helpers/hmarkdown_fenced_blocks.py                            55      0     14      1    99%
helpers/hmarkdown_filtering.py                                68     56      8      0    16%
helpers/hmarkdown_formatting.py                              335    259     84      1    19%
helpers/hmarkdown_headers.py                                 330    156    144     18    50%
helpers/hmarkdown_rules.py                                   104     86     42      0    12%
helpers/hmarkdown_select.py                                  251    112     92     14    54%
helpers/hmarkdown_slides.py                                   90     24     30      5    69%
helpers/hmarkdown_tables.py                                   48     31     14      1    32%
helpers/hmarkdown_toc.py                                      92     24     26      8    68%

### [ ] Improve _LOG output

```
18:05:06 common_utils.py find_lecture_file:62                Searching for files matching pattern='msml610/lectures_source/Lesson00*'
18:05:06 - INFO  common_utils.py find_lecture_file:74                   Found lecture file: msml610/lectures_source/Lesson00-Class.txt
18:05:06 common_utils.py get_source_name:92                  Source name='Lesson00-Class.txt'
```

- Remove `-` which wastes space
- Align everything
- Maybe add DEBUG?
  - Use `I`, `D`, `W`

### [ ] This is not rendered correctly

  $$
  \left\{
  \begin{aligned}
  & T \leftarrow f_t(u_t) \\
  & Y \leftarrow f_y(T, u_y) \\
  \end{aligned}
  \right.
  $$

### [ ] Update documentation

Add https://typst.app/play/ to the
https://quicklatex.com/
https://pandoc.org/try/

### [ ] Improve pandoc/typst tables

- Not needed since we are inlining directly the slides in Latex format
  - It might be nice to have markdown only

- [ ] Use table from let styled-table using AST transform
- [ ] Add processing of AST
- [ ] Add unit tests

### [ ] Autoscale the font to fit the slide

### [ ] Document current system
- `helpers_root/dev_scripts_helpers/documentation/README.md`
- `helpers_root/dev_scripts_helpers/documentation/notes_to_pdf.README.md`

### [ ] Document typst and slides

website/README.blog.md

website/docs/blog/posts/draft.how_to.Use_typst_for_slides.md
- Create blog

website/docs/blog/posts/draft.in_30_mins.helpers_typesetting_system.md
-> create blog

website/docs/blog/posts/draft.how_to.Use_typst_for_slides.md.mats/polylux.all_examples.typ
website/docs/blog/posts/draft.how_to.Use_typst_for_slides.md.mats/polylux.hello_world.typ
website/docs/blog/posts/draft.how_to.Use_typst_for_slides.md.mats/touying.all_examples.typ
website/docs/blog/posts/draft.how_to.Use_typst_for_slides.md.mats/touying.hello_world.typ
website/docs/blog/posts/draft.how_to.latex_vs_typst_for_typsetting.md

### [ ] Extend the flow and document it
dev_scripts_helpers/documentation/notes_to_pdf.py

> notes_to_pdf.py --input=data605/lectures_source/Lesson01.1-Intro.txt --output=data605/lectures/Lesson01.1-Intro.pdf --type=slides --toc_type=navigation --debug_on_error --skip_action=cleanup_before --skip_action=cleanup_after --slides_engine typst

### [ ] Reorg dev_scripts_helpers/documentation
- Too many files

## open_md.py (BACKLOG)

### [ ] Use a better name than tmp.open_md.pandoc.html

### [ ] Improve open_md.py
  - [ ] Fix the options
  - [ ] -d research/Estimate_academic_paper_quality/docs or
    research/Estimate_academic_paper_quality/
    create a dir with all the html connected to each other and links to file outside
  - [ ] 

## preprocessing_notes.py (BACKLOG)

### [ ] Fix divved text
- Make the following blue and verbatim like `xxx`
    ```verbatim
    IF smell = burning THEN food_is_burning
    ```

# ICEBOX

## run_latex.py (ICEBOX)

### [ ] Consolidate latex_abbrevs.sty

> ffind.py latex_abbrevs.sty
 ./helpers_root/dev_scripts_helpers/documentation/latex_abbrevs.sty

./latex_abbrevs.sty	<-- this is the one used by notes_to_pdf

./notes/MSML610/latex_abbrevs.sty

## lint_text.py (ICEBOX)

### [ ] Support cross-repos links in md

Support //helpers and //csfy

[//helpers/docs/code_guidelines/all.coding_style_guidelines.reference.md]

This is rendered automatically as a link

### [ ] Improve handling of links in md

- Check that markdown exists
- Use the proper way of [xyz](xyz)

## notes_to_pdf.py (ICEBOX)

### [ ] Support \pause in smd files

Add a switch that adds a
\pause

after each first level bullet to control how the slide is generated

### [ ] Add more styling to slides

- E.g., Convert E.g., into 👉

## preprocessing_notes.py (ICEBOX)

### [ ] Fix in preprocessing_notes

- Use the citation in markdown format independently of typst, if possible
  `#cite("bughin2018aifrontier")`{=typst}

- Support \scriptsize or a general markdown format independently of typst, if
  possible
  \scriptsize -> RawInline("tex", ...) in the AST
  instead of
  \scriptsize `#text(size: 0.8em)[`{=typst}_Judea Pearl (2013)_`]`{=typst}

# DONE
