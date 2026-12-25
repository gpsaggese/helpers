This document contains the rules to follow to write and organize GitHub issues

- Follow also `.claude/skills/github.rules.md`, e.g., for
  `## Safe Use of the GitHub CLI`

# Issue Titles

## Prefix Issue Titles With a Project Tag

- The tag of an issue is the `<TAG>: ` prefix of its title, where `<TAG>` is the
  project name (e.g., `Noesis`)
  - **Bad**: `Get the team gelled together`
  - **Good**: `Noesis: Get the team gelled together`

- Give a tag to every issue, also to a closed one

- Use the same tag for all the issues of one project, so the issues sort and
  filter together

- Put a roadmap ID right after the tag, separated by a space
  - **Bad**: `Noesis_PR_M12 Add auction result tables`
  - **Good**: `Noesis: PR_M12 Add auction result tables`

## Drop Redundant Words From Titles

- Write the tag once, at the front
  - **Bad**: `Organize Noesis codebase into components`
  - **Good**: `Noesis: Organize codebase into components`
  - **Bad**: `Noesis MVP: checker foundation`
  - **Good**: `Noesis: MVP checker foundation`

- Do not repeat in the title what the issue number already carries, e.g., a
  branch ID like `UmdTask639_`
  - **Bad**: `Noesis: Follow up to UmdTask639_Noesis_PR_S11`
  - **Good**: `Noesis: Follow up to PR_S11`

- Keep a second mention of the tag when it is the subject of the sentence
  - **Good**: `Noesis: Prove that Noesis improves over a single-sided market`

- When you add a tag, do not change the rest of the title: keep the roadmap IDs,
  the wording, and the case

# Issue Fields

## Assign Every Issue

- Give at least one assignee to every issue
- Use one accountable owner and name the collaborators in the issue
- Ask the user who the owner is, do not guess it

## Link Child Issues to Their Parent

- Start the body of a child issue with the links that place it in the plan
  ```
  Parent: #640

  Architecture: #742

  Depends on: #744
  ```
- Add every child issue of a tagged parent to the same project as the parent

## Point to the Plan, Do Not Copy It

- Point to the section of the plan or of the spec that the issue implements, do not
  copy it (DRY)
- Put a non-trivial design in the issue, so that a teammate approves it before the
  code is written
  - State what changes, which files, which interfaces, which tests, and which choices
    are still open

## Track Each Checklist Item

- Treat a bulleted task list in an issue or in a review comment as work to do
  - Track each item in GitHub and mark it as done there
  - Tick each box with a short link to the result, e.g.,
    `- [x] Update the master plan: PR #123`
  - Create a separate issue for each large item
