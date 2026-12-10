# BACKLOG

## Documentation (BACKLOG)

### [ ] Reorganize / review docs/.
docs/reorg.txt
Use /text.merge_into

### [ ] Add docs about Build container
- Add documentation to unit tests

export CSFY_DOCKER_ENGINE='docker'; invoke docker_build_local_image --version 1.6.0  -d

### [ ] Add docs about Unit tests

- Add documentation to unit tests

docker desktop restart

```
> export CSFY_DOCKER_ENGINE="docker"; i docker_bash --stage=local -v 1.6.0
> export CSFY_DOCKER_ENGINE="docker"; i docker_cmd --stage=local -v 1.6.0 --cmd "pytest_log dev_scripts_helpers"

> export CSFY_DOCKER_ENGINE="docker"; pytest_log dev_scripts_helpers

> export CSFY_DOCKER_ENGINE="apple"; pytest_log dev_scripts_helpers
```

### [ ] Document testing shortcuts

- Add this to the right file
```
> pytest_multi_build.py --target .

> pytest_multi_build.py --target . --build_names apple dev_container

> pytest_multi_build.py --target $(i git_files --mode test_files --on-one-line --only-print-files | remove_escape_chars.py -i -) --build_names apple dev_container

> pytest_log --ignore=helpers_root
```

### [ ] Update readme skills

/Users/saggese/src/umd_classes2/helpers_root/.claude/skills/readme.create/SKILL.md
/Users/saggese/src/umd_classes2/helpers_root/.claude/skills/readme.fix_what_it_does/SKILL.md
/Users/saggese/src/umd_classes2/helpers_root/.claude/skills/readme.update/SKILL.md
/Users/saggese/src/umd_classes2/helpers_root/.claude/skills/readme.write_architecture/SKILL.md

Need a better one for the architecture and files

architecture.rules.md -> sw_architecture.rules.md

-> readme_dir

-> readme_file, architecture

### [ ] Convert update README into a script

- We want to have a command to find all the files modified after a date

E.g., research/ideas/prompt.update_README.md

- `find_newer_files.py` --file ... --dir ... --type ...
- `find_newer_files.py` --update_file ...

- Already done?

### [ ] Move rules to .claude/rules/...

.claude/skills/markdown.rules.md -> .claude/rules/markdown.md ?

### [ ] Remove story from mdm

### [ ] Point to README.file.md instead of duplicating its description
- In README.md, when there is a README.file.md point to that and make sure there
  is only a short description

### [ ] Merge markdown.rules.md and text.rules.md?
Is there any difference?

  ```
  > ls -1 -d .claude/skills/markdown* .claude/skills/text* | sort
  .claude/skills/markdown.add_summary
  .claude/skills/markdown.fix_bullet_points
  .claude/skills/markdown.reduce
  .claude/skills/markdown.rules.md
  .claude/skills/markdown.summarize
  .claude/skills/text.convert_to_latex
  .claude/skills/text.criticize
  .claude/skills/text.explain
  .claude/skills/text.extract_ideas
  .claude/skills/text.humanize
  .claude/skills/text.read_start_end
  .claude/skills/text.rules.md
  .claude/skills/text.summarize_hn_in_bullet_points
  .claude/skills/text.summarize_in_bullet_points
  .claude/skills/text.use_bullet_lists
  ```

### [ ] Merge TODOs from gdocs

Download the gdocs as md and then have CC add the TODOs to this file

- [.] Tutorial - Project
https://docs.google.com/document/d/1VvGxmBugHiIiZ5K_EX7KjZlJ-3lDyCdNAJrzUp39bSs

- [.] Documentation toolchain - Project
  https://docs.google.com/document/d/1PfSQgCMV2mT7bVyb7HMgiokU5nZgn_4BEJAfFvISSPM

- [.] AI task force - Project
  https://docs.google.com/document/d/1UO7jOPI0M0SCE_ySQNc6YMqQJxBYiqFhH1IIMUTZgzk/edit?tab=t.3u4j5elep2lb

- Bounties - Specs
  https://docs.google.com/document/d/1xPgQ2tWXQuVWKkGVONjOGd5j14mXSmGeY_4d1_sGzAE/edit?tab=t.0#heading=h.1ja24i564v3o

- DataPull - Project
  https://docs.google.com/document/d/1UiDYHppcF8r06AN4ayXmi4feDUW8P_h1SSsmYxtxsrs/edit?tab=t.nksm4lafcupk#heading=h.w2xealut4poi

- Documentation - Project
  https://docs.google.com/document/d/1E-nc9Tn1xFYQ_MAOkNyU1VelQ42O1h5CZ5AlRCX2iIE/edit?tab=t.0

- AI Outreach
  - https://docs.google.com/document/d/1JjxsKLqWvdGkJU9ZScB8Onua7uYzpK66ss6TiPnMqZc/edit?tab=t.0#heading=h.gjdgxs

- Causal AutoML - Project
  https://docs.google.com/document/d/1omIwkG1eVrtYnU2aHVeDTIt_6zcRYBarlz-Rvg3WonY/edit?tab=t.0

- Dev system
  https://docs.google.com/document/d/13xvmMNhdwcXOT-uQjQ6AnUs-XmQ4drp2DJdhgxVCa-E/edit?tab=t.0#heading=h.myc0hcbcofli

- KaizenFlow
  https://docs.google.com/document/d/1L6tkTdn07NRtlJmEyaWRJ89lp_Q07sf_wDs5c5E7EG4/edit?tab=t.umea6hc09uqm#heading=h.thtto5d7wrm1

- Agentic EDA
  https://docs.google.com/document/d/12W5HbAlpj_r0DE7mwtEkDFExL_ufapGzECJJ9MJ4axM/edit?tab=t.0#heading=h.44ty2871ug1j

### [ ] Document Claude Code skills

- How to automatically find the existing skills
  /powerups
  /autofix-pr

### [ ] Document current AI automation Flows

- llm_transform.py
- llm_cli.py
- linters2/cc_lint.py
- cc_script.py
  Apply one chunk at the time of the rules
  dev_scripts_helpers/ai/cc_script.py --prompts_file dev_scripts_helpers/ai/example_prompts.txt --permission_mode bypassPermissions

### [ ] Review docs
  - [x] helpers_root/docs/planning/all.plan_work.how_to_guide.md
  - [ ] docs/work_organization/all.asana_process.how_to_guide.md
  - [ ] docs/work_organization/all.team_collaboration.how_to_guide.md
  - [ ] blog_posts/draft.how_to.My_agentic_engineering_flow.md
  - [ ] blog_posts/draft.A_proposal_for_AI_based_software_engineering.md
  - [ ] website/docs/blog/posts/draft.survey.tools_to_generate_sw_with_agents.md
  - [ ] .claude/skills/project.rules.md

- Everything needs to be linkable in the documentation
- Each software component needs to have clear API, responsibilities, design
- The documentation is hierarchical
  - Click to know more
- Explain what is implemented so far and what is not

- Allow to navigate the code easily

- Make everything a link (in files that are not skills)
  [`docs/planning/all.plan_work.how_to_guide.md`](/docs/planning/all.plan_work.how_to_guide.md#keep-a-progress-log)
  `.claude/skills/testing.rules.md`

- When there is a section highlighted in Italic
  `.claude/skills/project.rules.md` section _"Use One Doc per Question"_

- [ ] What's specs? .claude/templates/specs.template.md

### [ ] Have a script that checks that all documentation follows the constraints

- How
  - Incremental (from date XYZ)
  - Since something in its related files has changed
  - Since something in its dir has changed
  - From scratch

- When
  - All the tests
  - All the readme_dir
  - All the readme_files

# ICEBOX

## Documentation (ICEBOX)

### [ ] Consider splitting execs in documentation

> ls -1 helpers_root/dev_scripts_helpers/documentation/*.py
helpers_root/dev_scripts_helpers/documentation/__init__.py

general

helpers_root/dev_scripts_helpers/documentation/convert_docx_to_markdown.py
helpers_root/dev_scripts_helpers/documentation/dockerized_graphviz.py
helpers_root/dev_scripts_helpers/documentation/dockerized_latex.py
helpers_root/dev_scripts_helpers/documentation/dockerized_mermaid.py
helpers_root/dev_scripts_helpers/documentation/dockerized_pandoc.py
helpers_root/dev_scripts_helpers/documentation/dockerized_prettier.py
helpers_root/dev_scripts_helpers/documentation/dockerized_tikz_to_bitmap.py
helpers_root/dev_scripts_helpers/documentation/render_images.py
helpers_root/dev_scripts_helpers/documentation/run_pandoc.py

latex
helpers_root/dev_scripts_helpers/documentation/replace_latex.py
helpers_root/dev_scripts_helpers/documentation/generate_latex_sty.py

md

helpers_root/dev_scripts_helpers/documentation/extract_headers_from_markdown.py
helpers_root/dev_scripts_helpers/documentation/generate_readme_index.py
helpers_root/dev_scripts_helpers/documentation/generate_script_catalog.py

notes

helpers_root/dev_scripts_helpers/documentation/lint_notes.py
helpers_root/dev_scripts_helpers/documentation/notes_to_pdf.py
helpers_root/dev_scripts_helpers/documentation/preprocess_notes.py
helpers_root/dev_scripts_helpers/documentation/publish_notes.py

misc

helpers_root/dev_scripts_helpers/documentation/transform_notes.py
maybe merge with llm_transform?
