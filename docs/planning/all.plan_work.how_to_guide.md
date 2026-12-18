# Plan Work

## Summary

- This document describes how we plan and track the work of a software project in
  four phases:
  - **Define**: what to build and how
  - **Plan**: in which order
    - Write one end-to-end plan that says what to build and in which order
  - **Build**: one reviewed PR at a time
    - Execute the plan one small, reviewable PR at a time
  - **Close**: update the docs
    - Keep a log of everything done, including decisions

- This document gives the order of the steps and the points where a human decides
  - The details of each step live in the skills and in the rules that they follow
  - This document points to them instead of repeating them, see
    [Resources](#resources)
- The process is the same for any project in any repo
  - Rules specific to one repo (e.g., fork flow, naming) live in the docs of that
    repo

## Planning Hierarchy

- Work flows from abstract to concrete:
  ```text
  Idea -> Project -> Version -> Task (GitHub issue) -> PR -> Review -> Commit
  ```
- **Idea**: the abstract and unstructured starting point of a new initiative
  - E.g., _"What if we expand our current trading universe?"_
  - E.g., _"Implement getting and using historical bid/ask data"_
- **Project**: an initiative with clear goals, defined scope, tangible outcomes,
  and time constraints
  - We track it as a GitHub Project, see
    [`docs/work_organization/all.use_github.how_to_guide.md`](/docs/work_organization/all.use_github.how_to_guide.md#projects)
- **Version**: a step of the project that a person can run or demo
  - One sentence says what it achieves
  - It needs at most 10 PRs
  - E.g., _"`v0.2`: The market runs the `v0.1` scenario on Postgres and keeps its
    state across a restart"_
- **Task**: a specific, actionable item that is part of a project
  - We track it as a GitHub Issue, see
    [`docs/work_organization/all.use_github.how_to_guide.md`](/docs/work_organization/all.use_github.how_to_guide.md#issue)

- This document covers what is below the idea level:
  - How to turn an idea into a plan
  - How to cut the plan into PRs
  - How to log the progress

- One task maps to one or more PRs
  - A PR is the unit of review

## Where to Record Each Thing

- **Goal**: keep one place for each kind of information, so that the team finds it
  - "Being organized is a competitive advantage"

- **Rules of thumb**:
  - Everything about coding and implementation goes in GitHub and in the repo
  - GitHub issues and comments are ephemeral
  - Research goes in Google Docs
  - Slack and email are ephemeral: copy what matters to the right place

- The place for each kind of information is:

| What                                        | Where                     |
| :------------------------------------------ | :------------------------ |
| Implementation decisions and their status   | `03-decisions.md`         |
| What to build and in which order            | `04-plan.md`              |
| PRs and specs of one version                | `05-tasks.v<X.Y>.md`      |
| What is done and learned                    | `07-progress.md`          |
| Tasks, with owner and ETA                   | GitHub issues             |
| Research, research decisions, meeting notes | Google Doc of the project |

- After each meeting or Slack thread, copy what matters to its place within one day,
  see `.claude/skills/sw_project.rules.md` section _"Map Each Event to the Doc to
  Update"_

## Capture an Idea

- **Goal**: keep track of the work that could be done
- Flow:
  1. You have an idea and no time to think it through or execute it now
  2. Put a note in a Google Doc (Gdoc) for your future self
     - Use suggestion mode, so that other people can track the change
     - Once in a while, accept all the changes
  3. An idea can become a research idea (e.g., `research/ideas/<name>.md`)
     - Run `/research_idea.format` to make the file follow the standard template
  4. An idea becomes a feature or a tool that can be implemented with this
     flow
- Why use a Gdoc:
  - Someone who is blocked can open the Gdoc and choose a project
  - People are notified of the change and see the text in suggestion mode
  - An idea is abstract and unstructured, so it is easier to edit in a Gdoc than in a
    GitHub issue
- Alternatives to a Gdoc: a shared planning note in the repo, or a clearly marked
  exploratory issue

## From Idea to Merged PR

- **Goal**: the sequence of skills that takes a complex software project from an idea
  to merged code
- The flow has four phases:
  - **Define**: what to build and how
  - **Plan**: in which order
  - **Build**: one reviewed PR at a time
  - **Close**: update the docs
- Each phase ends with a human gate
  - An agent never crosses a gate alone
  - Run a skill, read its output, fix it, and only then move on
- The commands and the gates of each phase are in [Workflows](#workflows)

- Diagram of the flow:
  ```mermaid
  graph LR
    A["Idea"] --> B["PRD"]
    B --> C["Design"]
    C --> D["04-plan.md"]
    D --> E["05-tasks.vX.Y.md: PRs and specs of one version"]
    E --> F{"Execution mode"}
    F -->|tight loop| G["Interactive"]
    F -->|batch| H["Stacked PRs"]
    F -->|remote| I["Single PR on GitHub"]
    G --> J["Make the PR mergeable"]
    H --> J
    I --> J
    J --> K["Human review and merge"]
    K --> L["Update the docs"]
    L -->|next version| E
  ```

## The Loop

- Every change follows the same loop:
  1. Pick a task from the plan (or propose one for approval and inclusion in the
     plan)
  2. Plan before code: write a short design and get a teammate's OK
  3. Open a GitHub issue, see _"Naming an Issue"_ in
     [`docs/work_organization/all.use_github.how_to_guide.md`](/docs/work_organization/all.use_github.how_to_guide.md#naming-an-issue)
  4. Branch, code, test, commit, open the PR, and address the review
     - Follow the [Workflows](#workflows)
  5. Merge, then update the plan and the log, see
     [Keep Docs in Sync](#keep-docs-in-sync)
- The rules for each step:
  - **Issue**: `.claude/skills/github_issue.rules.md` section
    _"Point to the Plan, Do Not Copy It"_
  - **Branch and PR**: `.claude/skills/github_pr.rules.md` sections
    _"Name Branches After the Issue"_ and _"Keep PRs Reviewable"_
- Delegate a task list to an AI agent with the `code_task` flow
  - See
    [`docs/tools/ai/all.code_task.how_to_guide.md`](/docs/tools/ai/all.code_task.how_to_guide.md)

## Follow the Architecture Rules

- **Goal**: every design, plan, and PR follows the same architectural decisions, so
  that the code of different projects is organized in the same way
- The rules live in `.claude/skills/architecture.rules.md`
  - Each rule has a tag `ARCH<N>.<M>`, e.g., `ARCH3.2`
- The skills apply the rules, so you do not need to remember them
  - `/sw_project.write_design`: see its section _"Apply the Architecture Rules"_
  - `/code_task.create_plan_for_feature`: see its section _"Decompose into PRs"_
  - Code written by an agent follows them through `.claude/rules.md`
- Cite the tag in a design doc, a spec, a PR description, and a review comment
- Record a departure from a rule as a decision in `03-decisions.md`

## Create an End-to-End Plan

- **Goal**: one canonical file that says what to build and in which order, so that
  anyone (human or agent) can pick the next PR without asking
- The file is `04-plan.md` in the specs dir of the project, see
  [Software Project Documents](#software-project-documents)
  - E.g., `specs/HelpersTask1465/04-plan.md`
  - Draft it with `/sw_project.create_plan`, see [Plan](#plan)
- The structure, the PR entries, and the way to change the plan are in
  [`sw_project.rules.md`](/.claude/skills/sw_project.rules.md) section _"Plan File"_
- The plan splits the work into versions `v<X.Y>`
  - One sentence says what each version achieves
  - Each version needs at most 10 PRs
  - See [`sw_project.rules.md`](/.claude/skills/sw_project.rules.md) section
    _"Define Each Version"_
- Review the plan before executing it
- When the work on a version starts, break it into PRs with specs for the complex
  PRs with `/code_task.create_plan_for_feature`
  - It writes one task file per version, e.g., `05-tasks.v0.1.md` for `v0.1`

## Keep a Progress Log

- **Goal**: one file that records everything done, including decisions
  - A new person sees what happened and why without asking
- The file is `07-progress.md`, next to the plan
  - E.g., `specs/HelpersTask1465/07-progress.md`
- Update the log in the PR that finishes the task, see
  [Update Docs and Close GH Issue](#update-docs-and-close-gh-issue)
- Record every non-obvious choice in `03-decisions.md`
  - E.g., `specs/HelpersTask1465/03-decisions.md`
- The formats of the two logs are in
  [`sw_project.rules.md`](/.claude/skills/sw_project.rules.md) sections
  _"Progress Log"_ and _"Decisions Log"_

## How to Document Research

- A research project keeps a Google Doc and a daily entry per day of work
  - The Google Doc also holds the research questions, their discussion, and the
    research decisions; GitHub is only for code, and links to them
  - A PR that changes a result, a model, or an assumption fills the Paper and Gdoc
    checklist in its description
- See
  [`docs/planning/all.document_research.how_to_guide.md`](/docs/planning/all.document_research.how_to_guide.md)

## Keep Docs in Sync

- Update the docs in the PR that finishes the task
  - Run `/sw_project.update_progress` to draft the updates
- The map from an event (e.g., a decision, a finished task) to the doc to update is
  in `.claude/skills/sw_project.rules.md` section _"Keep Docs in Sync"_

## Write a Project Meta-Doc

- **Goal**: a newcomer reads one file and knows how the team works on the project
- The file is `08-how_we_work.md` in the specs dir of the project
  - E.g., `specs/HelpersTask1465/08-how_we_work.md`
  - The content and when to update it are in
    [`sw_project.rules.md`](/.claude/skills/sw_project.rules.md) section
    _"Write the Meta-Doc"_

## PR Description Template

- Write the description of every PR as described in
  `.claude/skills/sw_project.rules.md` section _"PR Description"_
  - `/github_pr.write_title_and_description` writes a draft of it in
    `github_pr.write_title_and_description.<INPUT_REF>.description.md`
- Link the PR to its issue as described in _"Filing Process"_ in
  [`docs/work_organization/all.use_github.how_to_guide.md`](/docs/work_organization/all.use_github.how_to_guide.md#filing-process)
  or in the contribution guide of the repo

# Examples
- The `HelpersTask1465` project in the `helpers` repo follows this process
  - `specs/HelpersTask1465/README.md`: index of all the docs of the project
  - `specs/HelpersTask1465/04-plan.md`: end-to-end plan
  - `specs/HelpersTask1465/07-progress.md`: log of what was done
  - `specs/HelpersTask1465/03-decisions.md`: log of why it is built this way
  - `specs/HelpersTask1465/08-how_we_work.md`: what the project adds to this
    process
- The `Noesis` project in the `umd_classes` repo follows this process, with the
  older dir name `docs/` instead of `specs/`
  - `research/Noesis/docs/README.md`: index of all the docs of the project

- The list of the projects following this approach is
  `docs/planning/project_list.md`

# Workflows

## Define

- **Goal**: decide what to build and how
- **Commands**:
  ```text
  claude> /research_idea.format <project>/idea.md
  claude> /sw_project.write_prd <project>/idea.md
  claude> /text.criticize <SPECS_DIR>/01-prd.md
  claude> /sw_project.write_design <SPECS_DIR>/01-prd.md
  claude> /text.criticize <SPECS_DIR>/02-design.architecture.md
  ```
- **Gates**:
  - Pick the idea
  - Approve the scope
  - Approve the design

## Plan

- **Goal**: decide in which order to build it
- **Commands**:
  ```text
  claude> /sw_project.create_plan <SPECS_DIR>/02-design.architecture.md
  claude> /code_task.criticize <SPECS_DIR>/04-plan.md

  # Once per version, when its work starts (e.g., `v0.1`).
  claude> /code_task.create_plan_for_feature <SPECS_DIR>/04-plan.md v0.1
  claude> /code_task.criticize <SPECS_DIR>/05-tasks.v0.1.md
  ```
- **Gates**:
  - Teammate OK on `04-plan.md`
    - Each version has one sentence that says what it achieves
    - Each version has at most 10 PRs
  - Confirm the plan and the specs in `05-tasks.v<X.Y>.md`

## Build

- **Goal**: build code using PRs so that they can be reviewed one at a time
- **Commands**:
  ```text
  # Choose one execution mode.
  claude> /code_task.execute_interactively <SPECS_DIR>/05-tasks.v0.1.md
  claude> /code_task.execute_with_stacked_prs <SPECS_DIR>/05-tasks.v0.1.md
  claude> /code_task.execute_remotely_with_single_pr <SPECS_DIR>/05-tasks.v0.1.md
  ```
- Rules for the flow:
  - Review the plan with `/code_task.criticize` before any execution skill
    - See `.claude/skills/code_task.rules.md` section _"Review Specs Before
      Executing"_
  - Choose the execution mode with
    [`docs/tools/ai/all.code_task.how_to_guide.md`](/docs/tools/ai/all.code_task.how_to_guide.md#step-3-choose-an-execution-mode)
  - Authorize the agent to commit and push only for the automated modes
    - See
      [`docs/tools/ai/all.code_task.how_to_guide.md`](/docs/tools/ai/all.code_task.how_to_guide.md#prerequisite-authorize-git-commits-and-pushes)
  - Let a human merge: no skill or AI should merge a PR
    - See `.claude/skills/code_task.rules.md` section
      _"The User Owns Commit and Merge Decisions"_
  - Commit between two skills, so that each skill gives a separate diff to review
    - See
      [`docs/tools/ai/all.ai_workflows.how_to_guide.md`](/docs/tools/ai/all.ai_workflows.how_to_guide.md#coding-workflows)

- **Gates**:
  - The PR author should be able to explain every line of the code

## Test 
- **Goal**: make sure the code is properly tested
- **Commands**:
  ```text
  # Write code and tests, as needed.
  claude> /testing.write_unit_tests <file>

  # Make the PR green and describe it.
  claude> /github_pr.pass_local_tests
  claude> /github_pr.pass_ci_tests
  claude> /github_pr.get_ready_to_merge
  claude> /github_pr.write_title_and_description

  # Only if the PR is too big.
  claude> /github_pr.split_branch

  # After review comments.
  claude> /code_task.restack
  ```
- **Gates**:
  - The new code is tested at least 80%
  - The interaction of the new code are properly tested (e.g., integration tests,
    end-to-end tests)
  - All the specs are tested

## Document the Executables

- **Goal**: give a newcomer an entry point on how to run the code
  - A README per executable says what it does and how to call it
  - A README per dir says what is in the dir and points to the executables
- **Commands**:
  ```text
  # Write or update the README of one executable.
  claude> /readme_file.create <executable>

  # Write or update the README of a dir.
  claude> /readme_dir.create <dir>
  ```
- What each skill writes and how: `.claude/skills/readme_file.create/SKILL.md` and
  `.claude/skills/readme_dir.create/SKILL.md`
- When to run them: `.claude/skills/readme_dir.rules.md` section
  _"Scope and Naming"_

- **Gates**:
  - Every argument of the executable is in its README
  - The examples in the README run as written

## Update Docs and Close GH Issue

- **Goal**:
  - Keep the docs in sync with the code
  - Make merging PRs automatically close related and connected to the GH Issue
- **Commands**:
  ```text
  claude> /sw_project.update_progress PR_A1
  ```
- **Gates**: check the log in `04-plan.md`, `07-progress.md`, and `03-decisions.md`

## Review and Merge

- **Goal**: a human reviews the PR, with the facts and the AI checks already done
- **Commands**:
  ```text
  claude> /github_pr.describe <PR_NUM>
  claude> /code-review <PR_NUM>
  ```
- The full flow is in
  [`docs/coding/all.review_pr.how_to_guide.md`](/docs/coding/all.review_pr.how_to_guide.md)
  - Describe the PR and review the diff with AI
  - Check the docs and the notebooks of the PR

- **Gates**:
  - A human reviews each PR
  - Review and merge: a human merges

# Software Project Documents

- **Goal**: a newcomer finds the right doc without asking
- All the docs of a project live in one specs dir, `<SPECS_DIR>`
  - By default, `specs/<ISSUE_NAME>/` in the root of the repo, where
    `<ISSUE_NAME>` is the branch name without the trailing `_<N>`
    - E.g., the branch `HelpersTask1451_Implement_tools_to_automate_PR_review_1`
      gives `specs/HelpersTask1451_Implement_tools_to_automate_PR_review/`
  - `<project>/specs/`, next to the code, for a self-contained project, e.g., a class
    project or a separate software module
  - See [`sw_project.rules.md`](/.claude/skills/sw_project.rules.md) section
    _"Keep All the Docs in One Dir"_
- The list of the documents of a software project, with the question that each one
  answers and its slot number, is in
  [`sw_project.rules.md`](/.claude/skills/sw_project.rules.md) section
  _"Use One Doc per Question"_
  - The naming rules are in section _"Name the Docs with a Slot Number"_
  - Start with `04-plan.md`, `07-progress.md`, and `08-how_we_work.md`, and add the
    other docs only when the project needs them
- The template of each doc is in
  [`docs/planning/template/`](/docs/planning/template/), with the same name as the
  doc
  - Copy it into the specs dir of the project and replace each `<...>` placeholder
  - The skills follow the same templates

| Doc                            | Written by                                                | Template                                                                         |
| :----------------------------- | :-------------------------------------------------------- | :------------------------------------------------------------------------------- |
| `idea.md`                      | `/research_idea.format`                                   | [`research_idea.template.md`](/.claude/templates/research_idea.template.md)      |
| `README.md`                    | `/sw_project.write_design`, by hand                       | [`README.md`](/docs/planning/template/README.md)                                 |
| `01-prd.md`                    | `/sw_project.write_prd`                                   | [`01-prd.md`](/docs/planning/template/01-prd.md)                                 |
| `02-design.architecture.md`    | `/sw_project.write_design`                                | [`02-design.architecture.md`](/docs/planning/template/02-design.architecture.md) |
| `02.<N>-design.<component>.md` | `/sw_project.write_design`                                | [`02.1-design.component.md`](/docs/planning/template/02.1-design.component.md)   |
| `03-decisions.md`              | `/sw_project.write_design`, `/sw_project.update_progress` | [`03-decisions.md`](/docs/planning/template/03-decisions.md)                     |
| `04-plan.md`                   | `/sw_project.create_plan`                                 | [`04-plan.md`](/docs/planning/template/04-plan.md)                               |
| `05-tasks.v<X.Y>.md`           | `/code_task.create_plan_for_feature`                           | [`05-tasks.v0.1.md`](/docs/planning/template/05-tasks.v0.1.md)                   |
| `07-progress.md`               | `/sw_project.create_plan`, `/sw_project.update_progress`  | [`07-progress.md`](/docs/planning/template/07-progress.md)                       |
| `08-how_we_work.md`            | By hand                                                   | [`08-how_we_work.md`](/docs/planning/template/08-how_we_work.md)                 |
| `09-onboarding.md`             | By hand                                                   | [`09-onboarding.md`](/docs/planning/template/09-onboarding.md)                   |
| `10-glossary.md`               | By hand                                                   | [`10-glossary.md`](/docs/planning/template/10-glossary.md)                       |
- Write a README for each executable and for each dir, see
  [Document the Executables](#document-the-executables)
- Draw the C4 diagram of the system as in
  [`C4.rules.md`](/.claude/skills/C4.rules.md)
  - `/sw_project.write_design` does it

- Flow of the files, with the skill that writes each one on its arrow:
  ```graphviz
  digraph PlanWorkFiles {
      bgcolor="transparent";
      pad="0.15";
      splines=spline;
      nodesep=0.5;
      ranksep=0.45;
      rankdir=TB;

      node [shape=box,
            style="rounded,filled",
            penwidth=1.8,
            fontname="Helvetica",
            fontsize=12,
            margin="0.22,0.14",
            height=0.50];

      edge [color="#A3B1C0",
            penwidth=1.3,
            arrowhead=vee,
            arrowsize=0.75,
            fontname="Helvetica",
            fontsize=10,
            fontcolor="#7B8794"];

      // Green: docs. Orange: the PR merge that updates the logs.
      Raw       [label="Raw idea", fillcolor="#FFFFFF", color="#9AA9B8", fontcolor="#243B53"];
      Idea      [label="idea.md", fillcolor="#A9DDB0", color="#4F9A5C", fontcolor="#1F4E2E"];
      Prd       [label="01-prd.md", fillcolor="#A9DDB0", color="#4F9A5C", fontcolor="#1F4E2E"];
      Arch      [label="02-design.architecture.md", fillcolor="#A9DDB0", color="#4F9A5C", fontcolor="#1F4E2E"];
      Component [label="02.<N>-design.<component>.md", fillcolor="#A9DDB0", color="#4F9A5C", fontcolor="#1F4E2E"];
      Plan      [label="04-plan.md", fillcolor="#A9DDB0", color="#4F9A5C", fontcolor="#1F4E2E"];
      Tasks     [label="05-tasks.v<X.Y>.md", fillcolor="#A9DDB0", color="#4F9A5C", fontcolor="#1F4E2E"];
      Merged    [label="PR merged", fillcolor="#FFC98A", color="#D98E2B", fontcolor="#6B4517"];
      Progress  [label="07-progress.md", fillcolor="#A9DDB0", color="#4F9A5C", fontcolor="#1F4E2E"];
      Decisions [label="03-decisions.md", fillcolor="#A9DDB0", color="#4F9A5C", fontcolor="#1F4E2E"];

      Raw -> Idea [label="  /research_idea.format"];
      Idea -> Prd [label="  /sw_project.write_prd"];
      Prd -> Arch [label="  /sw_project.write_design"];
      Arch -> Component [label="  /sw_project.write_design"];
      Component -> Plan [label="  /sw_project.create_plan"];
      Plan -> Tasks [label="  /code_task.create_plan_for_feature"];
      Tasks -> Merged [label="  Execute one PR at a time"];
      Merged -> Progress [label="  /sw_project.update_progress"];
      Merged -> Decisions [label="  /sw_project.update_progress"];
      Arch -> Decisions [label="  /sw_project.write_design", style=dashed, constraint=false];
      Plan -> Progress [label="  /sw_project.create_plan", style=dashed, constraint=false];

      { rank=same; Progress; Decisions; }
  }
  ```
  label=fig:plan-work-files
  caption=The files of the plan-work process and the skill that writes each one: docs are green, and the PR merge that updates the logs is orange.

# Resources

- Projects, issues, PRs, labels, and review:
  [`docs/work_organization/all.use_github.how_to_guide.md`](/docs/work_organization/all.use_github.how_to_guide.md)
- Git branches and commit messages:
  [`docs/tools/git/all.git.how_to_guide.md`](/docs/tools/git/all.git.how_to_guide.md)
- Small PRs and first reviews:
  [`docs/coding/all.submit_code_for_review.how_to_guide.md`](/docs/coding/all.submit_code_for_review.how_to_guide.md)
- Code review:
  [`docs/coding/all.code_review.how_to_guide.md`](/docs/coding/all.code_review.how_to_guide.md)
- Review a PR, with AI, docs, and notebooks:
  [`docs/coding/all.review_pr.how_to_guide.md`](/docs/coding/all.review_pr.how_to_guide.md)
- Doing a task with Claude Code, from task to PR:
  [`docs/tools/ai/all.create_pr_with_claude_code.how_to_guide.md`](/docs/tools/ai/all.create_pr_with_claude_code.how_to_guide.md)
- Delegating tasks to AI agents:
  [`docs/tools/ai/all.code_task.how_to_guide.md`](/docs/tools/ai/all.code_task.how_to_guide.md)
- Claude skills and rules:
  [`docs/tools/ai/all.ai_workflows.how_to_guide.md`](/docs/tools/ai/all.ai_workflows.how_to_guide.md)
- Organizing your work (roles, blockers, communication):
  [`docs/work_organization/all.organize_your_work.how_to_guide.md`](/docs/work_organization/all.organize_your_work.how_to_guide.md)
- Writing docs:
  [`docs/documentation_meta/all.writing_docs.how_to_guide.md`](/docs/documentation_meta/all.writing_docs.how_to_guide.md)
- Where to add new material:
  [`docs/documentation_meta/all.where_to_add_material.explanation.md`](/docs/documentation_meta/all.where_to_add_material.explanation.md)
- Documenting research:
  [`docs/planning/all.document_research.how_to_guide.md`](/docs/planning/all.document_research.how_to_guide.md)
- Rules and templates:
  - `.claude/rules.md`: the map from a type of file to its rules and templates
  - `.claude/skills/sw_project.rules.md`
  - `.claude/skills/architecture.rules.md`, see
    [Follow the Architecture Rules](#follow-the-architecture-rules)
