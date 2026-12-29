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
- Use one accountable owner and name the collaborators in the issue, per
  `.claude/skills/github.rules.md` `## Use @mentions for People`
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

# Creating an Issue

## Search Before You Create

- Search the open and the closed issues of the repo with 2 or 3 wordings of the
  work, before you create an issue
- Report an issue on the same work to the user, and let the user decide: do not
  create a duplicate, and do not edit the existing issue

## Add Every Issue to the Project of Its Tag

- Add a new issue to the GitHub project of its tag when you create it, as in
  `.claude/skills/github_project.rules.md` `## Match the Project and the Tag`
- Set its `Status` to `Todo`, since a new issue is not started
- Ask the user for the project if the tag has none: do not guess it

## Keep Private Data Out of a Public Repo

- Check the visibility of the repo before you write the title and the body
- In a public repo, leave out data about a person, e.g., email, phone, grades, and
  names of students, unless the user asks for it
