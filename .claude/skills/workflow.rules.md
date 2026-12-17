- Rules for workflow docs: how to chain skills to reach a goal, and which files
  pass from one step to the next
- Follow the template `.claude/templates/workflow.template.md`
- Create or update the docs with `.claude/skills/workflow.create/SKILL.md`

# Documents

## What Is a Workflow

- A workflow is an ordered set of skills, scripts, and human steps that reaches one
  goal
  - It has two or more steps
  - One skill alone is not a workflow, since its `SKILL.md` is enough
- A workflow can cross topics, so name it after the goal and not after a topic
  - **Good**: `update_asana_from_email`
  - **Bad**: `asana`

## Three Documents per Workflow Set

- Each set follows three modes of
  `docs/documentation_meta/all.diataxis.explanation.md`

  | Document     | Question of the reader   | File                                    |
  | :----------- | :----------------------- | :-------------------------------------- |
  | How-to guide | "How do I do X?"         | `<DIR>/all.<NAME>.how_to_guide.md`      |
  | Reference    | "What does a step take?" | `<DIR>/all.<NAME>.reference.md`         |
  | Explanation  | "Why is it done so?"     | `<DIR>/all.<NAME>.explanation.md`       |

- `<NAME>` is 2-5 lowercase words joined by `_`, in verb-object form
- `<DIR>` is `docs/tools/ai` unless the user names another dir
- Write every file reference per
  `.claude/skills/markdown.rules.md` section _"Links to Files and Dirs"_
- Do not wrap table rows, code blocks, or verbatim values at 85 columns
- One set can hold several related workflows, e.g., all the workflows of a topic
- Do not write a tutorial

## One Home per Fact

- Follow `docs/documentation_meta/all.where_to_add_material.explanation.md`
- The how-to guide holds:
  - The order of steps
  - The choice of skill
  - The human gates
  - What to rerun after a failure
- The reference holds:
  - `description`, `argument-hint`, and `model` of each skill, copied verbatim
  - What each skill reads, writes, and assumes
  - The files that pass between steps
- The explanation holds:
  - The problem that the workflow solves
  - The reason for the order of the steps, the intermediate files, and the gates
  - The trade-offs and the alternatives
- The explanation has no command to run and no steps to follow
  - It can name skills, files, and options to give a reason about them
- No document says how a skill does its work: link to the `SKILL.md`
- The reference is generated
  - To change it, change the `SKILL.md` and run `/workflow.create` again
- Link conventions and common options to their home, do not restate them
  - `.claude/skills/<TOPIC>.rules.md` for the conventions of a topic
  - `.claude/skills/skill.rules.md` for `--only_plan`, `--no_confirm`, and output
    file names

# Contract of a Step

## Read It from the Skill

- Read the whole `SKILL.md` of each skill
- Collect for each step:
  - **Reads**: files and remote systems that the skill takes as input
  - **Writes**: files and remote systems that the skill creates or changes
  - **Assumes**: what must be true before the step
  - **Gate**: what the user checks or decides
- Count also what the rules files of the skill require it to read or check
- A file that a skill expects and that is missing in this repo is an assumption
- Do not infer any of these from the name of the skill
- Take the name of an output file from the text of the skill
  - If the skill does not name it, follow
    `.claude/skills/skill_runtime.rules.md` section _"Generated File Naming"_

## Name a Skill in One Form

- Write a skill as `/<SKILL>` in backticks, in a diagram label, or after `claude>`
  - A check finds the skills by these forms

## Do Not Invent

- Name only skills, scripts, options, and files that exist
- A gap is an input that no earlier step writes and the user does not have
  - Show a gap as a human step
  - Report it to the user

## Human Gates

- Add a gate when:
  - A skill waits for the user to approve
  - A skill writes a plan that the next step applies
  - The next step is hard to undo, e.g., it writes to a remote service, or moves or
    deletes files
- A gate between two steps is a node of the diagram
- A gate inside a skill, e.g., it asks before each write, is not a node
  - Say what to check in the `You check` column of the step
  - Name there also the option that skips the gate, if any
- Say what to check
  - **Good**: "Check the items under `Needs Decision`"
  - **Bad**: "Review the output"

# Reasons in an Explanation

## State Only Reasons with a Source

- A source is the text of a skill, a rules file, an existing doc, or the user
- A reason that follows from the contracts is allowed
  - E.g., "the plan is a file, so the user can edit it before it is applied"
- Do not invent a motivation, a history, or a rejected alternative
  - If no source gives a reason, leave it out and report it
- End each reason with its source in parentheses, so that a reader can check it
  - A file path, `user`, or `contracts`

# Diagrams

## Format

- Draw each workflow as a Mermaid `flowchart TB`, since GitHub renders it with no
  build step and it diffs as text
  - Use top to bottom, not left to right: a long left-to-right chain is shrunk to
    the page width, so its text becomes too small to read
  - Start it with the `init` directive of `.claude/skills/figure.rules.md` section
    _"Mermaid Graph"_
- For a software architecture diagram follow `.claude/skills/C4.rules.md` instead

## Notation

- One shape and one color mean one thing in every workflow diagram
  - Colors follow `.claude/skills/figure.rules.md` section _"Color Palette"_

  | Element                 | Mermaid syntax        | Shape         | Class    |
  | :---------------------- | :-------------------- | :------------ | :------- |
  | Skill                   | `id["/<SKILL>"]`      | Rectangle     | `skill`  |
  | Script or command       | `id[["<SCRIPT>"]]`    | Double border | `skill`  |
  | File written by a step  | `id[/"<FILE>"/]`      | Parallelogram | `file`   |
  | File the user brings    | `id(["<FILE>"])`      | Pill          | `source` |
  | Human gate or step      | `id{{"<CHECK>"}}`     | Hexagon       | `human`  |
  | Remote system           | `id[("<SYSTEM>")]`    | Cylinder      | `ext`    |

- A file that several steps edit in place is one node
- Draw only what the contracts need: the template shows one shape of chain

## Edges

- `A --> B`: data goes from `A` to `B`, or `B` runs after `A`
  - A remote system that a skill reads has an edge into the skill
- Skill to skill: run the second skill next, on the same files
- `A -. "<LABEL>" .-> B`: a loop or an optional path, always with a label

## Limits

- One goal per diagram
- At most 12 nodes: split a bigger diagram at a human gate
- Do not write `<...>` in a label of a real diagram, since Mermaid drops the text
  - Write `REF` for `<INPUT_REF>`, in all three documents
  - Copy the other parts of a file name from the skill
