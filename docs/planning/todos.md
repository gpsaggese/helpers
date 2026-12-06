### [ ] Improve all.plan_work.how_to_guide.md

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
  - **Duplicated with `project.rules.md`**
    - "Software Project Documents" > "Name the Docs with a Slot Number": the slot
      table and the numbering rules
    - "Organize the Docs of a Project": index, clickable refs, `R<N>` / `D<N>`
      links
    - "Rules for the Plan" and "Create an End-to-End Plan" steps: plan structure
    - "Keep a Progress Log", "Record Decisions", "Write a Project Meta-Doc", "Keep
      Docs in Sync", "PR Description Template": each re-states a rule section
    - "Where to Record Each Thing": `project.rules.md` points back to it, so the
      owner is unclear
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
  3. [x] Make `project.rules.md` the single owner of the doc formats
     - Delete from the guide: slot table, "Organize the Docs", "Rules for the
       Plan", "Record Decisions", "Software Project Documents"
     - Move the `/project.*` commands next to the phase that uses them
     - Keep one pointer per topic
  4. [x] Move the review recipes (`publish_notebook.py`, `open_notebook_from_branch.py`,
     `open_md.py`) to a new `all.review_pr.how_to_guide.md`
     - Fill the empty "Review and Merge" workflow with `/code-review` and
       `/github_pr.describe`
  5. Cut the guide to the human flow
     - Order: Summary, Planning Hierarchy, Where to Record Each Thing, Capture an
       Idea, From Idea to Merged PR, the phases, Resources
     - Target: about 250 lines, down from 728
  6. Fix the links
     - Keep or redirect these anchors, which other docs use:
       `#create-an-end-to-end-plan`, `#planning-hierarchy`, `#keep-docs-in-sync`,
       `#pr-description-template`, `#rules-for-the-plan`, `#keep-a-progress-log`,
       `#write-a-project-meta-doc`, `#name-the-docs-with-a-slot-number`
     - Update `project.rules.md:404` and `project_how_we_work.template.md:56`, which
       cite "Where to Record Each Thing"
     - Run `/skill.check_refs`
  7. Resolve the `TODO(ai_gp)` markers in the guide
     - The slot table moves out in step 3, so the "move to reference" TODO goes away
     - Make the file-flow diagram in step 5, or drop it
- Open question: keep "Where to Record Each Thing" in the guide (human view) and
  make `project.rules.md` point to it, or move it to the rules?

### [ ] Rename project to sw_project

.claude/skills/project.rules.md -> sw_project

### [ ] docs -> specs
- Update docs/planning/all.plan_work.how_to_guide.md and corresponding skills to save
  the planning docs in a dir based on the Issue name under specs like
  specs/HelpersTask1451_Implement_tools_to_automate_PR_review

- It is also ok to save them close to their code if it's like a class project or a
  separated software module

### [ ] Limit description in PR description

The description in needs to be at most ...

github_pr_description.template.md

### [ ] Rename

/architecture.write_design -> /sw_project.write_design

### [ ] Rename autotask skills

-> Rename to task.

### [ ] 

claude> /text.criticize <project>/docs/01-prd.md

Should be specific of architecture

###

/text.criticize <project>/docs/02-design.architecture.md

Should be specific of architecture
- Use the book chapter

### [ ] When committing
Add a check asking to enable committing
touch /Users/saggese/src/umd_classes_worktree_1018/.claude/git_authorized

rm /Users/saggese/src/umd_classes_worktree_1018/.claude/git_authorized
