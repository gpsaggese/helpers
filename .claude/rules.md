This file contains a mapping between "file type" and files containing rule /
conventions and templates
Based on the files that you need to operate, read and follow the corresponding rules
- A rules file (`.claude/skills/<TOPIC>.rules.md`) holds why/when: principles and
  decision criteria
- A template file (`.claude/templates/<TOPIC>.template.<EXT>`) holds what to copy: a
  skeleton or worked example
- See `.claude/skills/skill.rules.md` `## Rules vs Templates` for the full convention

# Text

## Structured Text

- For writing structured bullet-point text you MUST follow instructions in
  `.claude/skills/text.rules.md`

## Markdown

- For writing markdown text you MUST follow instructions in
  `.claude/skills/markdown.rules.md`

## Visuals

- For diagrams, images, and other illustrations you MUST follow instructions in
  `.claude/skills/figure.rules.md`, specifically:
  - For Graphviz: you MUST follow the rules `.claude/skills/graphviz.rules.md` and
    the template `.claude/templates/graphviz.template.md`
  - For a C4 diagram (Context, Container, Component, Code): you MUST follow
    `.claude/skills/C4.rules.md`, which requires PlantUML and never Mermaid
  - For a publication-quality SVG figure: you MUST follow
    `.claude/skills/svg.rules.md`
  - For a publication-quality TikZ figure: you MUST follow
    `.claude/skills/tikz.rules.md` and the template
    `.claude/templates/tikz.template.md`
  - For an image description, you MUST follow the template
    `.claude/templates/image.template.md`

# Development Tools

## Agent Skills

- For skills you MUST follow instructions in `.claude/skills/skill.rules.md`
- For a running skill (output files, plans, `--only_plan`, `--no_confirm`),
  follow the sections of `.claude/skills/skill_runtime.rules.md` that the skill
  points to

## AI Instructions

- For writing an AI task instruction file you MUST follow the patterns in the
  template `.claude/templates/ai.instruction_template.md`

## Workflows

- For a doc that says how to chain skills to reach a goal, the reference of its
  skills and files, or the explanation of its design, you MUST follow:
  - The rules `.claude/skills/workflow.rules.md`
  - The template `.claude/templates/workflow.template.md`

## Task

- For writing or reviewing a `task` plan (GitHub issue problem / solution) you
  MUST follow:
  - The rules `.claude/skills/task.rules.md`
  - The template `.claude/templates/task.template.md`
- For writing the spec sections of one complex PR inside a `task` plan you
  MUST follow the template `.claude/templates/specs.template.md`
- For executing a sequence of ready tasks as a stack of branches and PRs you MUST
  follow `.claude/skills/task.execute_with_stacked_prs/SKILL.md`

## Asana

- For Asana tasks you MUST follow:
  - The rules `.claude/skills/asana.rules.md`
  - For the plan: the template `.claude/templates/asana_plan.template.md`

## Email

- For an email file, a draft, or a reply you MUST follow:
  - The rules `.claude/skills/email.rules.md`
  - For an email file: the template `.claude/templates/email.template.md`

## TODO Files

- For a TODO file organized by execution stage (`<dir>/todos.md`) you MUST follow
  `.claude/skills/todo.rules.md`

## Git

- For summarizing changes as a commit message you MUST follow
  `.claude/skills/git.rules.md`

## GitHub

- For GitHub issues, projects, branches, and PRs you MUST follow the rules
  `.claude/skills/github.rules.md`
- For branches and PRs you MUST also follow the rules
  `.claude/skills/github_pr.rules.md`
- For GitHub issue titles and fields you MUST also follow the rules
  `.claude/skills/github_issue.rules.md`
- For GitHub projects and pipelines you MUST also follow the rules
  `.claude/skills/github_project.rules.md`

## GitHub PR Plan

- For splitting a branch into a sequence of PRs you MUST follow the template
  `.claude/templates/github_pr_split_plan.template.md`

## Project Docs

- For the docs of a project
  - `docs/01-prd.md`
  - `docs/02*-design.*.md`
  - `docs/03-decisions.md`
  - `docs/04-plan.md`
  - `docs/05-tasks.v<X.Y>.md`
  - `docs/07-progress.md`
  - `docs/08-how_we_work.md`
  - `docs/09-onboarding.md`
  - `docs/10-glossary.md`
  - `docs/README.md`
  you MUST follow:
  - The rules `.claude/skills/sw_project.rules.md`
  - The template with the same name in `docs/planning/template/`
    - E.g., `docs/planning/template/04-plan.md` for `docs/04-plan.md`
    - For a component design doc: `docs/planning/template/02.1-design.component.md`
    - For the task file of a version: `docs/planning/template/05-tasks.v0.1.md`

## GitHub PR Description

- For writing the description of a PR you MUST follow the template
  `.claude/templates/github_pr_description.template.md`

## Cfile

- For generating a vim quickfix `cfile` you MUST follow
  `.claude/skills/cfile.rules.md`

# Developing Software

## Architecture

- For designing software architecture and organizing code you MUST follow:
  - The rules `.claude/skills/architecture.rules.md`
  - For a standalone architecture doc: the template
    `.claude/templates/architecture_doc.template.md`

## Coding

- For writing Python file (files with a `.py` extension) you MUST follow:
  - The rules `.claude/skills/coding.rules.md`
  - The template `.claude/templates/coding.template.py`
  - For a package `__init__.py`: the template `.claude/templates/__init__.py`

## Bash

- For writing shell script (files with a `.sh` extension) you MUST follow:
  - The rules `.claude/skills/bash.rules.md`

## Scripts

- For writing a Python CLI script (`_parse()` / `_main(parser)` structure) you
  MUST follow:
  - The rules `.claude/skills/script.rules.md`
  - The rules `.claude/skills/coding.rules.md`

## Testing

- For a file storing unit tests (files under a `test/` dir named `test_<file>.py`)
  you MUST follow:
  - The rules `.claude/skills/coding.rules.md`
  - The rules `.claude/skills/testing.rules.md`
  - The template `.claude/templates/testing.template.py`

## Pytest

- For diagnosing and triaging failing pytest runs you MUST follow:
  - The rules `.claude/skills/pytest.rules.md`

## Readme_dir

- For a README of a directory with executables you MUST follow instructions in
  `.claude/skills/readme_dir.rules.md` and the template
  `.claude/templates/readme_dir.template.md`

## Readme_file
- For a README of a single executable / script (`<FILE>.README.md`) you MUST
  follow instructions in `.claude/skills/readme_file.rules.md` and the template
  `.claude/templates/readme_file.template.md`

# Tutorials

## Notebooks

- For Jupyter notebook (files with a `.ipynb` extension) you MUST follow:
  - The rules `.claude/skills/notebook.rules.md`
  - The template `.claude/templates/notebook.template.ipynb`
  - The paired script template `.claude/templates/notebook.template.py`
  - The utility-module template `.claude/templates/notebook_utils_template.py`
  - For a notebook presenting a package API: the templates
    `.claude/templates/API_notebook.template.ipynb` and
    `.claude/templates/API_notebook.py.template`

## Tool Tutorials

- For a "X in 60 Minutes" tutorial (a directory with notebooks and Docker files) you
  MUST follow `.claude/skills/tutorial_in_60_mins.rules.md`
- For an "X in 30 Minutes" tool guide (a single markdown file) you MUST follow
  `.claude/skills/tool_guide_in_30_mins.rules.md`

## Tutorial Specs

- For a tutorial proposal document (`class_project/project_descriptions/*/*.md`)
  you MUST follow:
  - The rules `.claude/skills/tutorial_specs.rules.md`
  - The template `.claude/templates/tutorial_specs.template.md`

## Package Landscape

- For the list of Python packages related to the content of a directory
  (`<DIR>/related_python_packages.md`) you MUST follow:
  - The rules `.claude/skills/related_python_packages.rules.md`
  - The template `.claude/templates/related_python_packages.template.md`

- For a state-of-the-art survey (software, papers, books, discussions) you MUST
  follow:
  - The rules `.claude/skills/sota.rules.md`
  - The template `.claude/templates/sota.template.md`

- For the list of books related to the content of a directory
  (`<DIR>/related_books.md`) you MUST follow:
  - The rules `.claude/skills/related_books.rules.md`
  - The template `.claude/templates/related_books.template.md`

# Research

## Research Ideas

- For a research idea document (`research/ideas/*.md`) you MUST follow:
  - The rules `.claude/skills/research_idea.rules.md`
  - The template `.claude/templates/research_idea.template.md`

## Paper Rating

- For rating an academic paper from 1 to 5 you MUST follow:
  - The rules `.claude/skills/paper_rating.rules.md`
  - The template `.claude/templates/paper_rating.template.md`

# Books and Lectures

## Lectures

- For a Typst-based lecture notes doc you MUST follow the template
  `.claude/templates/lectures.template.md`

## Book

- For a book table of contents / map (`book_map.md`) you MUST follow:
  - The rules `.claude/skills/book_map.rules.md`
  - The template `.claude/templates/book_map.template.md`
- For a paper reading list (`paper_list.md`) you MUST follow the rules
  `.claude/skills/paper_list.rules.md`

## Slides

- For creating slides (i.e., files with a `txt` extension) you MUST follow
  instructions in `.claude/skills/slides.rules.md` and the template
  `.claude/templates/slides.template.md`

## VC Pitch

- For writing a VC pitch deck you MUST follow:
  - The rules `.claude/skills/vc_pitch.rules.md`
  - The template `.claude/templates/vc_pitch_slides.template.md`

## Latex

- For writing LaTeX formulas and mathematical notation you MUST follow instructions
  in `.claude/skills/latex.rules.md`

## Typst

- For writing Typst chapters (files with a `.typ` extension) you MUST follow
  instructions in `.claude/skills/typst.rules.md` and the template
  `.claude/templates/typst.template.typ`

## Blog

- For writing blog posts you MUST follow instructions in
  `.claude/skills/blog.rules.md`

## References

- For formatting references to books or papers you MUST follow instructions in
  `.claude/skills/references.rules.md`
