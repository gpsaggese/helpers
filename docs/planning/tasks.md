# BACKLOG

### [ ] Create a skill for an architecture review

/text.criticize <project>/docs/02-design.architecture.md

Should be specific of architecture
- Use the book chapter

### [ ] When committing
Add a check asking to enable committing and ask to enable / disable it

> touch /Users/saggese/src/umd_classes_worktree_1018/.claude/git_authorized
> rm /Users/saggese/src/umd_classes_worktree_1018/.claude/git_authorized

# DONE

### [x] Improve all.plan_work.how_to_guide.md

- Make docs/planning/all.plan_work.how_to_guide.md for humans
  and move implementation details to the corresponding skills
  - E.g., "Follow the Architecture Rules" should be moved somewhere else
- What is redundant between docs/planning/all.plan_work.how_to_guide.md and
  the corresponding skills?

#### Plan
  - **Wrong, not only redundant**: "Follow the Architecture Rules" cites tags that
    do not exist in `.claude/skills/architecture.rules.md`
    - The guide says `hselect_action` is `ARCH2.3`: the rules say `ARCH3.2`
    - The guide cites `ARCH5.x`, `ARCH6.x`, `ARCH7.x`, `ARCH8.x`: the rules stop at
      `ARCH4.1`
  - **Duplicated with `sw_project.rules.md`**
    - "Software Project Documents" > "Name the Docs with a Slot Number": the slot
      table and the numbering rules
    - "Organize the Docs of a Project": index, clickable refs, `R<N>` / `D<N>`
      links
    - "Rules for the Plan" and "Create an End-to-End Plan" steps: plan structure
    - "Keep a Progress Log", "Record Decisions", "Write a Project Meta-Doc", "Keep
      Docs in Sync", "PR Description Template": each re-states a rule section
    - "Where to Record Each Thing": `sw_project.rules.md` points back to it, so
      the owner is unclear
  - **Duplicated with `auto_task` docs**: "Build" rules (commit between skills,
    `/auto_task.criticize` first, human merges)
  - **Not duplicated, keep**: "Planning Hierarchy", "Capture an Idea", "From Idea to
    Merged PR" diagram, phase commands and gates, "How to Document Research",
    notebook / docs review recipes

- Plan (one PR per step, so each diff is easy to review)
  1. [x] Fix the stale tags
     - Replace the `ARCH` tags in the guide with the ones in
       `architecture.rules.md`, or delete the section (step 2)
  2. [x] Move "Follow the Architecture Rules" out of the guide
     - Add to `architecture.write_design` and `auto_task.create_plan_for_feature`
       a step "apply the rules at this phase"
     - Leave one sentence in the guide: "Design and plan follow
       `.claude/skills/architecture.rules.md`"
  3. [x] Make `sw_project.rules.md` the single owner of the doc formats
     - Delete from the guide: slot table, "Organize the Docs", "Rules for the
       Plan", "Record Decisions", "Software Project Documents"
     - Move the `/sw_project.*` commands next to the phase that uses them
     - Keep one pointer per topic
  4. [x] Move the review recipes (`publish_notebook.py`, `open_notebook_from_branch.py`,
     `open_md.py`) to a new `all.review_pr.how_to_guide.md`
     - Fill the empty "Review and Merge" workflow with `/code-review` and
       `/github_pr.describe`
  5. [x] Cut the guide to the human flow
     - Order: Summary, Planning Hierarchy, Where to Record Each Thing, Capture an
       Idea, From Idea to Merged PR, the phases, Resources
     - Target: about 250 lines, down from 728
  6. [x] Fix the links
     - Keep or redirect these anchors, which other docs use:
       `#create-an-end-to-end-plan`, `#planning-hierarchy`, `#keep-docs-in-sync`,
       `#pr-description-template`, `#rules-for-the-plan`, `#keep-a-progress-log`,
       `#write-a-project-meta-doc`, `#name-the-docs-with-a-slot-number`
     - Update `sw_project.rules.md:404` and
       `docs/planning/template/08-how_we_work.md:56`, which cite "Where to Record Each
       Thing"
     - Run `/skill.check_refs`

### [x] Expand the flow to have milestones for features

- Expand docs/planning/all.plan_work.how_to_guide.md and associated skills
  to 
  - Create one milestone per file
  - Then one can generate a set of PRs for milestone with /sw_project.create_plan 
    and /auto_task.create_plan_for_feature
  - In terms of complexity a milestone should correspond to no more than 10 ~PRs

- **Notes**:
  - Decision (user): no new "milestone" concept: a milestone is a version `v<X.Y>`
    of `04-plan.md`, defined by one sentence on what it achieves, with at most 10
    PRs
  - Added `sw_project.rules.md` section "Define Each Version"
  - One task file per version: `05-tasks.md` became `05-tasks.v<X.Y>.md`, and the
    template moved to `docs/planning/template/05-tasks.v0.1.md`
  - `/sw_project.create_plan` enforces the sentence and the 10-PR limit
  - `/auto_task.create_plan_for_feature <project>/docs/04-plan.md v0.1` writes
    `05-tasks.v0.1.md`
  - `/auto_task.criticize` checks the sentence and the 10-PR limit of each version
  - Updated the guide (hierarchy, record table, flow, Plan and Build commands), the
    `04-plan.md` and `README.md` templates, `.claude/rules.md`, and the
    `auto_task.execute_*` examples
  - Not updated: the project instances that still use `05-tasks.md`
    (`dev_scripts_helpers/repo_checks/`), and the lecture
    `book_AI_Software_Engineering/lectures_source/Lesson11.01_Planning_Software.smd`
    in `umd_classes`, which also still cites `06-spec.*.md`

### [x] Rename project to sw_project

All the skills with topic `project` (e.g., .claude/skills/project.rules.md)
should be renamed to use `sw_project` instead of `project`

- **Notes**:
  - Renamed `project.rules.md`, the skills `project.{create_plan,update_progress,
    write_prd}`, and the templates `project_*.template.md` to `sw_project`
    - The templates then moved to `docs/planning/template/<NN>-<doc>.md`
  - Updated the references in `.claude/`, `docs/`, `specs/`, and
    `dev_scripts_helpers/`
  - Updated the references in the other tasks of this file
  - Updated the references in the including `umd_classes` repo, e.g.,
    `book_AI_Software_Engineering/` and `research/`
  - Kept the old name only where it is the subject of the rename: the body of this
    task and the example task in `task.execute_next/SKILL.md`

### [x] Rename /coding.todoai_gp to /todo.ai_gp

This skills should execute any TODO(ai_gp) in a file following the correct rules set
based on rules.md

- **Notes**:
  - Renamed `coding.todoai_gp` to `todo.ai_gp`
  - Decision (user): also renamed the companion skill `coding.annotate_with_todoai`
    to `todo.annotate_with_ai`
  - Added to `todo.ai_gp` the step "Determine the Rules to Apply": read
    `.claude/rules.md`, select the rules files for the type of `<FILE>`, follow the
    skill that covers each TODO (e.g., `coding.rename`, `git.move`), and apply the
    rule named in `TODO(ai_gp): Apply <RULE>`
  - Updated the references in `docs/tools/ai/all.ai_workflows.how_to_guide.md`,
    `dev_scripts_helpers/ai/README.md`, and `github_pr.get_ready_to_merge`
  - Updated the references in the including `umd_classes` repo:
    `website/blog_publishing.how_to_guide.md`, `book_map.md` (rows moved to keep
    the table sorted), and `Lesson08.01_Documenting_Code.smd`
  - Kept the old names in the recorded Claude session logs used as test inputs
    (`dev_scripts_helpers/ai/test/**/sample_cc_log.txt`) and in the title of this
    task

### [x] docs -> specs
- Update docs/planning/all.plan_work.how_to_guide.md and corresponding skills to save
  the planning docs in a dir based on the Issue name under specs like
  specs/HelpersTask1451_Implement_tools_to_automate_PR_review

- It is also ok to save them close to their code if it's like a class project or a
  separated software module

- **Notes**:
  - `sw_project.rules.md` section "Keep All the Docs in One Dir": the default specs
    dir is `specs/<ISSUE_NAME>/` in the repo root, with `<ISSUE_NAME>` the branch
    name without the trailing `_<N>`; a self-contained project (class project,
    separate module) uses `<project>/specs/`; older projects keep `<project>/docs/`
  - Decision (user): the near-code dir is `<project>/specs/`, not `<project>/docs/`
  - Decision (user): renamed `<DOCS_DIR>` to `<SPECS_DIR>` in `sw_project.write_prd`,
    `sw_project.create_plan`, `sw_project.update_progress`,
    `architecture.write_design`, `auto_task.create_plan_for_feature`, and
    `auto_task.rules.md`; renamed the header "Write an Index in docs/README.md" to
    "Write an Index in the README of the Specs Dir"
  - Updated `all.plan_work.how_to_guide.md` (commands, examples now use
    `specs/HelpersTask1465/`), `project_list.md`, and the links in
    `docs/planning/template/*.md` (`/<project>/docs/` -> `/<SPECS_DIR>/`)
  - Decision (user): left `specs/HelpersTask1465/` unrenamed
  - Not changed: `docs.add_content` (its `<DOCS_DIR>` is the repo `docs/`), the
    Noesis docs, and the historical log
    `research/Estimate_academic_paper_quality/log.md`

### [x] Rename

/architecture.write_design -> /sw_project.write_design

- **Notes**:
  - Moved `.claude/skills/architecture.write_design/` to
    `.claude/skills/sw_project.write_design/` with `git mv`
  - Updated the references in `sw_project.write_prd`,
    `docs/planning/all.plan_work.how_to_guide.md` (table realigned),
    `docs/tools/ai/all.ai_workflows.how_to_guide.md`, the `Generated by` lines of 3
    templates in `docs/planning/template/`, and
    `dev_scripts_helpers/repo_checks/tasks.md`
  - Updated the references in the including `umd_classes` repo: `book_map.md` (row
    moved to keep the table sorted), `Lesson11.01_Planning_Software.smd`,
    `Lesson12.01_Software_Architecture_Guidelines.smd`, and
    `research/agentic_sw_eng/resources.md`
  - Decision (user): kept the old name in `specs/HelpersTask1465/` (`Generated by`
    lines), `research/Estimate_academic_paper_quality/log.md`, the notes of the done
    tasks in this file, and the body of this task

### [x] Limit description in PR description

- When there is a long description, checklists, etc, there should be first
  an executive summary with at most 5 nested bullet points
  in github_pr_description.template.md

- Where should we make this change

- **Notes**:
  - Where: the template owns the structure, `github_pr.rules.md` owns the rule,
    and `github_pr.write_title_and_description` writes the description; the other
    files (`sw_project.rules.md`, `.claude/rules.md`, the docs) only point to the
    template and did not change
  - Decision (user): `## Summary` is required only for a long description (more
    than ~30 lines, or a checklist, a table, or a task list), with at most 5
    top-level bullets, each with nested bullets if needed
  - Added `## Summary` at the top of
    `.claude/templates/github_pr_description.template.md`
  - Added `github_pr.rules.md` section "Start a Long Description With a Summary"
    with Bad / Good examples
  - In `github_pr.write_title_and_description`: added the workflow step, replaced
    the stale flat-list example with a long description that starts with
    `## Summary`, and added a Verification item

### [x] Rename autotask skills

-> Rename to task.

- **Notes**:
  - Decision (user): rename the whole topic, not only the skills
    - 7 skills `auto_task.*` to `task.*`, with `git mv`
    - `auto_task.rules.md` to `task.rules.md`, `auto_task.template.md` to
      `task.template.md`, and `all.auto_task.how_to_guide.md` to
      `all.task.how_to_guide.md`
  - Decision (user): `auto_task` also became `task` in prose, e.g., "a `task` plan",
    the `## Task` header of `.claude/rules.md`, and "What Is a Task" in the guide
  - Updated the references in helpers (skills, rules, docs, templates, `specs/`,
    `dev_scripts_helpers/repo_checks/`) and in the including `umd_classes` repo
    (`book_AI_Software_Engineering/`, `website/`, `research/`, `research_policies/`)
    - The output file `auto_task.restack.md` is now `task.restack.md`
    - The tmp logs of `github_pr.pass_local_tests` are now `tmp.task.*.log`
    - `book_map.md`: the `task.*` rows moved to keep the skill table sorted
    - Realigned the markdown tables that changed width
  - Kept the old name in the recorded Claude session logs used as test inputs
    (`dev_scripts_helpers/ai/test/**/sample_cc_log.txt`) and in the notes of the
    tasks already done in this file
