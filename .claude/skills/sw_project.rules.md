- This file contains the conventions for the docs that plan and track a project:
  - The doc set
  - The PRD
  - The design docs
  - The plan
  - The progress log
  - The decisions log
- The conventions are the same for any project in any repo
  - Rules specific to one repo (e.g., fork flow, naming) live in the docs of that
    repo

# Project Docs

## Keep All the Docs in One Dir

- Put all the docs of a project in one specs dir, called `<SPECS_DIR>` in the skills
- By default, use `specs/<ISSUE_NAME>/` in the root of the repo
  - `<ISSUE_NAME>` is the name of the GitHub issue of the project, as in the branch
    name, without the trailing `_<N>`
  - E.g., the branch `HelpersTask1451_Implement_tools_to_automate_PR_review_1` gives
    `specs/HelpersTask1451_Implement_tools_to_automate_PR_review/`
  - Use it when the project changes code spread across the repo
- Use `<project>/specs/` next to the code when the project is self-contained, e.g.,
  a class project or a separate software module
  - E.g., `class_project/msml610/Fall2026/projects/<project>/specs/`
- Older projects keep their docs in `<project>/docs/`, e.g., `research/Noesis/docs/`
- Name a file after its role, not after its project: the dir already names the
  project
  - **Bad**: `plan.noesis.md`
  - **Good**: `04-plan.md`
- Keep all the files at the top level of `<SPECS_DIR>`: no `plans/` subdirs
- Put only raw data in a subdir, e.g., `findings/`

## Use One Doc per Question

- A project uses a few documents, each one answering one question:

  | Slot   | Document                       | Question it answers                                 | Cluster    |
  | :----- | :----------------------------- | :-------------------------------------------------- | :--------- |
  | `01`   | `01-prd.md`                    | What the product must do and must not do            | Specs      |
  | `02`   | `02-design.architecture.md`    | How the whole code is built                         | Design     |
  | `02.N` | `02.<N>-design.<component>.md` | How one component is built                          | Design     |
  | `03`   | `03-decisions.md`              | Why it is built this way                            | Specs      |
  | `04`   | `04-plan.md`                   | What to build, in which order, who does it, by when | Plans      |
  | `05`   | `05-tasks.v<X.Y>.md`           | Which PRs the `auto_task` flow runs for a version   | Plans      |
  | `07`   | `07-progress.md`               | What is done, learned, next                         | Plans      |
  | `08`   | `08-how_we_work.md`            | How the team works on it                            | Onboarding |
  | `09`   | `09-onboarding.md`             | How to set up, run, and test it                     | Onboarding |
  | `10`   | `10-glossary.md`               | What the terms used in the code and docs mean       | Onboarding |

- Copy each doc from the template with the same name in `docs/planning/template/`
  - E.g., `docs/planning/template/04-plan.md` for `04-plan.md`
  - A component design doc starts from
    `docs/planning/template/02.1-design.component.md`
  - The task file of a version starts from
    `docs/planning/template/05-tasks.v0.1.md`
  - `docs/planning/template/README.md` is the template of `<SPECS_DIR>/README.md`
- Start with `04-plan.md`, `07-progress.md`, and `08-how_we_work.md`
  - Add the others only when needed
- Point to another doc instead of repeating it
- Keep these docs outside the table, with no slot number:
  - `idea.md`, in the root of the project: the problem, the opportunity, why the
    project exists, and the findings from users
  - `README.md`, in the root of the project: what the project is, and how to install,
    run, and contribute
  - A doc that the project needs, e.g.:
    - A changelog or release notes: the user-facing changes in each version
    - A deployment guide: environments, configuration, CI/CD, and secrets handling
    - A runbook: how to operate, monitor, and fix common production problems
    - A postmortem: the incident summary, root cause, impact, and follow-up actions

## Name the Docs with a Slot Number

- **Goal**: `ls <SPECS_DIR>` lists the docs in the order a person reads them
- Name a doc `<slot>-<role>.md`
  - Use `-` between the slot and the role
  - Use `.` inside the role, e.g., `design.architecture`
  - Use `.` inside the slot to number a child of the slot, e.g.,
    `02.1-design.gateway.md`
- Use the slots of the table in "Use One Doc per Question": a slot is fixed per kind
  of doc
  - Every project uses the same number for the same kind of doc
  - The slots follow the flow: PRD, design, decisions, plan, tasks, progress,
    onboarding
  - Slot `06` is not used: the specs live in the `05-tasks.v<X.Y>.md` files
- Write one task file per version, with the version in the role, e.g.,
  `05-tasks.v0.1.md`, `05-tasks.v0.2.md`
  - `ls <SPECS_DIR>` lists the task files in version order
- Skip the slot of a missing doc: do not shift the other docs
  - E.g., a project with no plan has `03-decisions.md` and `07-progress.md`, and no
    `04-plan.md`
- Number the design docs of the components `02.1`, `02.2`, ... in the order of the
  pipeline (the order in which the data flows through the system)
  - Put an orchestrator or entry point first
  - Put a shared component right after the first component that uses it
  - Use two digits after the dot (`02.01`) when a project has more than nine
    components
  - When you add a component in the middle, renumber the later ones and fix the links
    in the same PR, e.g., with `/git.move`
- Do not number:
  - `README.md`, the index of `<SPECS_DIR>`
  - `idea.md`, which sits in the root of the project, not in `<SPECS_DIR>`
  - Any doc that is not in the table, e.g., a marketing plan, a demo guide, a notes
    file, or the files in `findings/`
- Never change the slot of a kind of doc: every link to the doc breaks when its
  number changes

## Group the Docs in Clusters

- Use these clusters to describe the docs in `<SPECS_DIR>/README.md`:
  - **Onboarding**: what a newcomer reads first
    - E.g., `08-how_we_work.md`, `09-onboarding.md`, `10-glossary.md`
  - **Design**: how the code is built
    - E.g., `02-design.architecture.md`, `02.<N>-design.<component>.md`
  - **Plans**: what to build and what is done
    - E.g., `04-plan.md`, `07-progress.md`, other plans, e.g., a marketing plan
  - **Specs**: what each piece must do and why
    - E.g., `01-prd.md`, `03-decisions.md`
  - **Notes**: working notes and open TODOs
- The slot gives the order of the docs, not the cluster: list the docs in
  `<SPECS_DIR>/README.md` in slot order, then the unnumbered docs

## Write an Index in the README of the Specs Dir

- Write `<SPECS_DIR>/README.md` as the index of the docs
  - E.g., `specs/HelpersTask1465/README.md`
- Structure of `<SPECS_DIR>/README.md`:
  - `# Docs`
    - What the docs cover
    - Where to start, e.g., `09-onboarding.md`, then `02-design.architecture.md`
    - Where the component READMEs live
  - `## Structure of the Dir`
    - A table of the subdirs, e.g., `findings/`
    - State that all the other docs sit at the top level, and that their names start
      with the slot number that gives the reading order
  - `## Description of Files`
    - One row per file, with a one-line description and its cluster
    - List the numbered docs in slot order, then the unnumbered docs
- Follow the template `docs/planning/template/README.md`
- Add a row when a doc is added and remove it when the doc is deleted, in the same PR
- Write each doc with a title and a short goal

## Write the Onboarding Doc

- Goal of `09-onboarding.md`: from zero to running the code and its tests, then a
  first task
- Use numbered sections:
  - What the project is (5 minutes)
  - Access you need
  - Setup
  - Run the tests
  - Run the code
  - Read the code in this order
  - Pick a first task
  - Common problems
- Follow the template `docs/planning/template/09-onboarding.md`

## Write the Glossary

- Use one table in `10-glossary.md` with the columns `Term` and `Meaning`
- Define the terms used in the code and docs in plain language
- Follow the template `docs/planning/template/10-glossary.md`

## Say How a Doc Was Generated

- Start each doc that a skill creates with the bullet `Generated by ...` right after
  the title, per `.claude/skills/skill.rules.md` section
  `## Generated File Provenance`
  - E.g., `` - Generated by `.claude/skills/sw_project.write_prd/SKILL.md` ``
  - Each template of a project doc already has the bullet

## Write a PRD (Product Requirements Document)

- Follow the template `docs/planning/template/01-prd.md`
- Write each requirement as its own H3 ``### `R<N>` (<short description>)``, so that
  other docs can link it
  - E.g., ``### `R3` (Bibliographic source)``
  - Number the requirements `R1`, `R2`,
  - Keep the short description to a few words
  - Put the text of the requirement in one bullet under the header
  - Group the requirements with one H2 per group, e.g., `## Requirements: Input`
- The id is stable: never reuse it and never renumber it
- State each requirement so that a test can check it
- List the non-goals: what the product does not do
- Describe what the product does, not how it is built: the design doc says how
- Number the open questions and tag with `-> Project` those that need their own
  project

## Write a Design Doc

- Name the doc `02.<N>-design.<component>.md`, where `<N>` is the position of the
  component in the pipeline, see "Name the Docs with a Slot Number"
  - E.g., `02.1-design.gateway.md`, `02.2-design.checker.md`
- Name the overview of the whole code `02-design.architecture.md`
- Follow the template `docs/planning/template/02.1-design.component.md` for a
  component and `docs/planning/template/02-design.architecture.md` for the overview
- Follow the layering and interface rules in `.claude/skills/architecture.rules.md`
- Put the README of a component next to its code and point it to the design doc
- Use `.claude/templates/architecture_doc.template.md` instead to document a Python
  file that already exists
- Link the requirements that the component satisfies and the decisions that it
  follows, see "Link Requirements and Decisions"

## Link Requirements and Decisions

- Refer to a requirement or a decision with a link to its H3 header, never with a
  bare id
  - **Bad**: `R3`, `D7`
  - **Good**:
    ``[`R3`](/research/Estimate_academic_paper_quality/docs/01-prd.md#r3-bibliographic-source)``
  - **Good**:
    ``[`D7`](/research/Estimate_academic_paper_quality/docs/03-decisions.md#d7-the-pipeline-computes-the-base-name-with-a-public-helper)``
- Build the anchor from the header text like GitHub does:
  - Lowercase the header
  - Drop every char that is not a letter, a digit, a space, `-`, or `_`
  - Replace each space with `-`
  - E.g., ``### `R3` (Bibliographic source)`` gives `#r3-bibliographic-source`
  - E.g., ``### `D7` (The pipeline computes the base name with a public helper)``
    gives `#d7-the-pipeline-computes-the-base-name-with-a-public-helper`
- Write the link like any file link, see "Make File References Clickable"
  - Inside the doc that holds the header, use the bare anchor, e.g.,
    `#r3-bibliographic-source`
- Link a list of ids one id at a time
  - E.g., ``PRD [`R3`](<link>), [`R16`](<link>)``
- Do not link an id inside a header, a fenced code block, or a diagram
- Keep the text of the header stable: the anchor contains it
  - When you rename a header, search the repo for its old anchor and fix every link

## Make File References Clickable

- Write every reference to a file in a project doc as a link, not as plain code
  - E.g., a path like `specs/HelpersTask1465/02-design.architecture.md`
  - E.g., a requirement reference like
    ``[`R3`](/specs/HelpersTask1465/01-prd.md#r3-images-in-the-repo-owner-registry)``:
    link it to its header in the PRD, see "Link Requirements and Decisions"
- Pick the link type with the switch `--link_type`, with the values:
  - `local`: a repo-root link to the file in the working tree (default)
    - E.g.,
      ``[`specs/HelpersTask1465/01-prd.md`](/specs/HelpersTask1465/01-prd.md)``
  - `branch`: a GitHub URL to the file on the current branch
    - Get the URL with `to_github.py --input <path>`
  - `master`: a GitHub URL to the file on `master`
    - Get the URL with `to_github.py --input <path> --use_master`
- Take the value of the switch from the request, and use `local` if the request does
  not say
- Keep the text of the link as the name used in the doc, so the doc still reads well
  as plain text, and put the full repo-root path in the target
  - E.g.,
    ``[`estimate_paper_quality.py`](/research/Estimate_academic_paper_quality/estimate_paper_quality.py)``
  - E.g., a module like `helpers.hllm`:
    ``[`helpers.hllm`](/helpers_root/helpers/hllm.py)``
- Link a file that does not exist yet (e.g., a planned module in a design doc): the
  link works once the file is created
- Preview a doc with `open_md.py --input <doc> --link_type {local,branch,master}`
  - It encodes the repo-root links in the rendered copy only, so the doc keeps the
    portable `local` links
  - Without it, a repo-root link opened from disk points to the root of the file
    system and is dead
- Do not turn paths inside fenced code blocks (e.g., shell commands) into links

## Write a Spec for a Complex PR

- Write the spec of a complex PR as sections of its `## <PR_ID>` block in the task
  file of its version, `05-tasks.v<X.Y>.md`, instead of growing its entry in
  `04-plan.md`
- Do not create a separate file per spec
- Follow the template `docs/planning/template/05-tasks.v0.1.md` for the file and
  `.claude/templates/specs.template.md` for the content of each spec section

## Write the Meta-Doc

- Name the doc `08-how_we_work.md`: a new student or RA reads one file and knows how
  the team works on the project
  - Test: after reading it, the newcomer can deliver work of the same quality as the
    current contributors
- Keep it short: point to the existing docs instead of repeating them
  - Add only what is specific to the project
  - Point to an example PR or issue that follows the process well
- Follow the template `docs/planning/template/08-how_we_work.md`
- Update the meta-doc when the process changes

# Plan File

## Keep One Plan

- Use `04-plan.md` as both the roadmap and the execution plan
  - The roadmap says what to build and in which order
  - The execution part splits the PRs of the next version into smaller tasks with
    owners, dates, and acceptance criteria
- Add the execution part only when several people work in parallel
- Do not keep a separate execution-plan file: two plans drift apart

## Structure the Plan File

- Follow the template `docs/planning/template/04-plan.md`
- Sections, in order:
  - `# <Project> Implementation Plan`
  - `## Goal`: what we build, with pointers to the background, not a copy of it
  - `## Plan Hierarchy`: how the file relates to the progress log and to the
    decisions log, and what a checked and an unchecked PR mean
  - `## Roadmap`: one bullet per version with the sentence that defines it, and
    under it a checkbox list of the PR ids it needs, see "Define Each Version"
  - `# Component Specs`: one `## <Component>` section per component, with `### Goal`
    and `### Open Questions`
  - `# PRs`: one `## <version>: <Title>` section per version in roadmap order, then
    one `## Unscheduled: <Component>` section per component
  - `## Conventions`: pointers to the coding and testing rules, not a copy
  - `# <Version> Execution Plan`: optional, see "Keep One Plan"
- State in the roadmap that releases are cumulative: a version also needs the PRs of
  the versions before it
- Number the open questions and tag with `-> Project` those that need their own
  project
- Write the PR entries of the next version in detail
  - Identify the dependencies between the entries
  - Estimate the complexity of each entry
  - Later versions can stay as a few bullets until they are close
  - File GitHub issues only for the next version: issues for later versions go stale
- In the execution plan, give:
  - Milestones with dates, owners, and exit tests
  - One task table per milestone: task id, owner, acceptance criteria, and the plan
    PR it closes
  - The critical path

## Define Each Version

- **Goal**: each version is a step that a person can review, run, and demo
- Name each version `v<X.Y>`, e.g., `v0.1`
- Define each version with one sentence that says what it achieves
  - The sentence names the deliverable that a person can run or demo
  - Use the same sentence in the roadmap, in the `## v<X.Y>` section of the PRs,
    and in the task file of the version
  - **Bad**: `` `v0.2`: Postgres work ``
  - **Good**: `` `v0.2`: The market runs the `v0.1` scenario on Postgres and keeps
    its state across a restart ``
- Give each version at most 10 PRs
  - Split a version that needs more PRs into two versions, each with its own
    sentence
- Write the PRs and the specs of a version in its task file `05-tasks.v<X.Y>.md`,
  see "Name the Docs with a Slot Number"
  - Create the task file when the work on the version starts, not before

## Name the PRs

- Name each PR `PR_<component letter><number>`
  - E.g., `PR_M10`
- The id is stable: never reuse it and never renumber it
- List the PRs in roadmap order, not in id order
- Use the plan id in the files derived from the plan
  - **Spec**: headers `### PR_M10: <Section>` in `05-tasks.v<X.Y>.md`
  - **Task list**: label the PR block `PR_M10`, not `PR1`, when the task list comes
    from `04-plan.md`

## Format a PR Entry

- Use one H3 per PR, with the PR id and a checkbox, following the template
  `docs/planning/template/04-plan.md`
- Fill the entry like this:
  - **Background**: the current state and the problem, with file and function names
  - **Changes**: concrete and testable, one bullet per change
  - **Unit tests**: the behavior to check, not only "add tests"
  - **Result**: the capability that exists after the PR
  - **Owner and due date**, **Acceptance**: write them only when several people work
    in parallel, and only for the PRs of the next version

## Keep the Plan Correct

- Check `[x]` a PR only when it is merged
  - For a partly done PR, mark it `[.]` and state the status in its entry
- Make each version a deliverable that a person can run or demo, see "Define Each
  Version"
- Do not copy content that lives elsewhere (papers, PRD, architecture): point to it
- Change the plan in a PR, like code
  - Log why it changed in the progress log

# Progress Log

## Structure the Log File

- Name the file `07-progress.md` and keep it next to the plan
- Follow the template `docs/planning/template/07-progress.md`
- Sections, in order:
  - `## Status`: one row per milestone with target date and status, linking the PR
    that closed it
  - `## Built`: one bullet per component that exists, pointing to its design doc
    instead of describing it
  - `## Findings`: numbered facts learned, each with the measured number, linking the
    raw data (e.g., a `findings/` dir)
  - `## Next`: the next tasks in order, taken from the plan
  - `## History`: one row per date, with what was done and the PRs merged

## Write the Log

- Append to the history: do not rewrite the past rows
  - The newest row is the last one
- Log all the work:
  - Merged PRs
  - Findings, including negative results
  - Decisions
  - Work that was cancelled, and why
- Log facts, not plans: plans live in `04-plan.md`
- Give each finding its evidence: what was measured, where, and the number with its
  unit
- Record each experiment so that others can reproduce it:
  - The configuration and the commands
  - The model or provider identity, when relevant
  - The observed results and the limitations
  - The links to the evidence
- Write dates in UTC, as GitHub reports them
- Link the record from its issue and PR
- Do not commit secrets, private data, or large raw artifacts without an agreed
  storage approach

## Write One Entry Per PR

- When a History row is too short for a PR, replace the table with one section per
  merged PR, following the template
  `docs/planning/template/07-progress.md`
- Add each new section after the older ones, so the newest is the last
- Keep an `## Open Work` section above the entries
  - List the open issues and PRs, with one line on each

# Decisions Log

## Record Every Non-Obvious Choice

- Record the choice in `03-decisions.md`, following the template
  `docs/planning/template/03-decisions.md`
- Write one
  ```
  ### `D<N>` (<Decision title>)
  ```
  per decision, so that other docs can link it
  - Use the same style as a requirement in the PRD, see "Write a PRD (Product
    Requirements Document)"
  - E.g., ``### `D7` (The pipeline computes the base name with a public helper)``
- The id is stable: never reuse it and never renumber it
- Link a decision from the docs that follow it, see "Link Requirements and Decisions"
- Keep the newest decision at the bottom of its section
- Give each decision a status: `proposed`, `accepted`, or `superseded`
- Add a one-line pointer to the decision in the history row of the log

# Keep Docs in Sync

## Map Each Event to the Doc to Update

- Change a module: update its design doc, or the README of its component
- Make a decision: add it to `03-decisions.md`
- End a meeting or a Slack thread: within one day, copy what matters to its place
  - Add a dated entry to the Google Doc of the project
  - Open a PR to update `03-decisions.md` and `04-plan.md`, if they changed
  - File a GitHub issue for each new task
- Finish a task: tick it in `04-plan.md` and add a row to the history of
  `07-progress.md`
- Change the scope or the order of the work: edit the plan and log why
- Change the way the team works: edit `08-how_we_work.md`
- Add, rename, or remove a doc: update the table in `<SPECS_DIR>/README.md` and the
  docs that point to it
- Add a term used in the code or docs: add it to `10-glossary.md`
- Change the setup or the way to run the code: edit `09-onboarding.md`

# PR Description

## Use the Standard Description

- Write the description of every PR following the template
  `.claude/templates/github_pr_description.template.md`
- Link each non-obvious choice to its entry in `03-decisions.md`
- Link the plan or spec section that the PR closes
- Cite the tag `ARCH<N>.<M>` of each architectural choice, per
  `.claude/skills/architecture.rules.md`
