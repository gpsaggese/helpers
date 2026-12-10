# BACKLOG

## gen_book_chapters.py (BACKLOG)

### [ ] Improve Generating Book

#### The old flow
The output looks like
https://github.com/gpsaggese/gpsaggese.github.io/blob/master/data605/book/Lesson01.1-Intro.book_chapter.pdf

#### The new flow
- The style is like:
  > vi helpers_root/dev_scripts_helpers/typst/aima_style.typ
  ```
  > typst compile --root . helpers_root/dev_scripts_helpers/typst/aima_style_example.typ && open helpers_root/dev_scripts_helpers/typst/aima_style_example.pdf
  ```

- Improve the figure handling

- Generate the text from the slides
  ```
  > export FILE=Lesson08.1-Causal_AI_intro
  claude> /model sonnet
  claude> Execute /Users/saggese/src/notes1/book_proposals/prompt.book_chapter.create_typst_from_slides.md on msml610/lectures_source/${FILE}.txt
  claude> Execute /Users/saggese/src/notes1/book_proposals/prompt.book_chapter.update_from_slides.md on msml610/lectures_source/${FILE}.txt
  ```
