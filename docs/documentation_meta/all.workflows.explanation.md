# Workflows of Skills

- This document explains what a workflow is and why its documentation is organized
  this way

## Motivation

- Skills, rules, and templates each cover one piece of the work on a topic
  - A skill says how to do one task
  - A rules file says why and when
  - A template says what to copy
- None of them answers the questions about several skills together:
  - Which skills reach a goal, and in which order
  - Which files pass from one step to the next
  - Where a person must check or decide
- A workflow answers these questions

## Core Concepts

- **Workflow**: an ordered set of skills, scripts, and human steps that reaches one
  goal
- **Intermediate file**: a file that one step writes and a later step reads
- **Human gate**: a point where a person checks or decides before the work goes on
- **Contract of a step**: what the step reads, writes, and assumes

## How the Pieces Fit

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#EEEDFE', 'primaryBorderColor': '#7F77DD', 'primaryTextColor': '#26215C', 'lineColor': '#888888', 'fontFamily': 'Helvetica'}}}%%
flowchart LR
  sk(["SKILL.md of each step"]):::source --> w["/workflow.create"]:::skill
  ru(["workflow.rules.md"]):::source --> w
  tp(["workflow.template.md"]):::source --> w
  w --> h[/"How-to guide"/]:::file
  w --> r[/"Reference"/]:::file
  w --> e[/"Explanation"/]:::file

  classDef skill fill:#A0D6D1,stroke:#2F7F78,color:#0B2E2B
  classDef file fill:#B2E2B2,stroke:#3E8E3E,color:#102E10
  classDef source fill:#FFD1A6,stroke:#C0742A,color:#3D2200
```

- The skills stay the source of the facts
- The documents describe how the skills connect, and link to them

## Design Rationale

### Why Diataxis

- A reader of a workflow comes with one of different questions, and each mode of
  `docs/documentation_meta/all.diataxis.explanation.md` answers one

  | Question                 | Mode         |
  | :----------------------- | :----------- |
  | "How do I do X?"         | How-to guide |
  | "What does a step take?" | Reference    |
  | "Why is it done so?"     | Explanation  |

- One document that mixes the three is long, and hard to keep correct
  - E.g., a reader who wants the next command must skip definitions and tables
- There is no tutorial, until onboarding needs one
  - A tutorial teaches a beginner, while these documents serve a goal
- Skills and rules are outside Diataxis, since they instruct an agent
  - See `docs/documentation_meta/all.where_to_add_material.explanation.md`

### Why a Workflow Is a Document and Not a New Kind of Skill

- The how-to guide already owns the order of steps, the choice of skill, and the
  human gates
- A skill does not hold the order of steps, so that each fact has one home
- To run a workflow, a person follows the guide, or asks an agent to follow it

### Why Intermediate Files

- A person can read and edit the file before the next step uses it
- A later run can start from the file, without repeating the earlier steps
- The names of output files follow one pattern, so a guide can name them before
  they exist
  - See `.claude/skills/skill_runtime.rules.md` section _"Generated File
    Naming"_

### Why Human Gates

- A wrong step costs much to undo when it writes to a remote service, moves files,
  or deletes files
- The gate sits before such a step, where a correction is still cheap

### Why the Reference Is Generated

- A catalog of skills written by hand goes stale when a skill changes
- The arguments come from the frontmatter of each skill, so the skill stays the
  only place to edit

### Why Mermaid

- GitHub renders it with no build step
- A change to a diagram shows as a text diff

## Trade-Offs and Alternatives

- **One skill per chain, so that an agent runs it**: it takes fewer commands, but
  the order of steps then lives in a skill and in a guide
- **One document per workflow**: there is one file to read, but the three kinds of
  content mix
- **Graphviz for the diagrams**: it gives more control of the layout, but it needs
  a rendering step

## Limits

- A generated reference is stale until `/workflow.create` runs again
- No automatic check compares the documents with the skills after they are written
- Skills do not declare their inputs and outputs, so `/workflow.create` reads them
  from the text of each skill, which can be incomplete

## Related Docs

- `.claude/skills/workflow.rules.md`: the conventions for workflow documents
- `.claude/skills/workflow.create/SKILL.md`: the skill that writes them
- `docs/tools/ai/all.ai_workflows.how_to_guide.md`: topics, skills, and rules
