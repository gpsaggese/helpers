This document contains the rules to follow to organize and check GitHub issues
and projects

- Follow also `.claude/skills/github.rules.md`, e.g., for branches, PRs, and
  `## Safe Use of the GitHub CLI`

# Repos to Analyze

## Resolve the Repo Arguments

- Accept zero or more `<REPO_ARG>`, each in one of these forms
  - **URL**: e.g., `https://github.com/gpsaggese/gpsaggese.github.io`
  - **Mnemonic**: a short name from the table below
  - **No argument**: the repo of the current dir
    ```bash
    > gh repo view --json nameWithOwner -q .nameWithOwner
    ```

| Mnemonic      | `<OWNER>/<REPO>`                | Issue prefix  |
| :------------ | :------------------------------ | :------------ |
| `helpers`     | `gpsaggese/helpers`             | `HelpersTask` |
| `umd_classes` | `gpsaggese/gpsaggese.github.io` | `UmdTask`     |

- Resolve each argument to one `<OWNER>/<REPO>` and remove the duplicates
- Stop and ask the user for an unknown mnemonic, do not guess the repo
- Report the list of resolved repos before the analysis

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

# Project Membership

## Match the Project and the Tag

- A project contains all the issues with its tag
- A project contains only the issues with its tag
- Report each violation with its fix
  - Tagged issue that is not in the project: add it
  - Issue with a different tag in the project: fix the tag or move the issue, as
    the user decides
  - Issue without a tag: ask the user for the project
  - Tag without a project: ask the user to create the project or change the tag

## Handle Each Project Item Type Differently

- Read `content.type` of each project item before acting on it
  - `Issue`: apply the rules of this document
  - `PullRequest`: leave the title unchanged, it follows `## Name PRs After the
    Issue`
  - `DraftIssue`: has no issue number, so `gh issue edit` cannot change it; list
    it and let the user decide

# Pipeline

## Follow the Project Template

- The pipeline of a project is the list of options of its `Status` field
- Every project has the same pipeline as the template project
  `https://github.com/users/gpsaggese/projects/6`
- Read the pipeline from the template, do not copy it from memory
  ```bash
  > gh project field-list 6 --owner gpsaggese --format json
  ```
- Do not check the template project against itself
- For an owner other than `gpsaggese`, ask the user for the template project

// TODO(gp): Check the template: its pipeline is `Todo`, `In Progress`, `Done`,
// without the `To review` status that the rules below use.

## Set the Status From the State of the Issue

- Apply the first rule that matches

| State of the issue                          | Status        |
| :------------------------------------------ | :------------ |
| Closed                                      | `Done`        |
| Open, with an open PR                       | `To review`   |
| Open, being worked on (e.g., with comments) | `In Progress` |
| Any other                                   | Keep          |

- The body of an issue is not a comment
- A PR belongs to an issue when the PR title or branch has the token
  `<Prefix><NUM>`, where `<Prefix>` is the issue prefix of the repo of the issue
- Search the PR also in the other repos of the mnemonic table, since a PR in
  `helpers` can belong to an issue of `umd_classes`
  - **Good**: PR `UmdTask1018: Fix git_merge_master` in `gpsaggese/helpers`

# Pull Requests

## Name PRs After the Issue

- Derive the PR title from the corresponding issue:
  `<Prefix><NUM>_<Issue_title>`
- Get the name from inside the repo of the issue
  ```bash
  > invoke gh_issue_title -i <NUM>
  ```
- Add a `_<N>` suffix for the next PR of the same issue
- Name the branch in the same way, see `.claude/skills/github.rules.md`
  `## Name Branches After the Issue`
  - **Bad**: `fix/issue-673`
  - **Good**: `UmdTask1018_Improve_LaTeX_flow_1`

# Reading From GitHub

## Get the Project Scope Before Reading a Project

- Reading a project needs the `read:project` scope
  - The error is `your authentication token is missing required scopes
    [read:project]`
- Ask the user to grant it with this command in the prompt
  ```
  ! gh auth refresh -h github.com -s read:project
  ```
  - Do not run it with a tool: it waits for a browser and a device code, and
    times out
  - `-h github.com` is required in a non-interactive shell, otherwise the command
    prints `--hostname required when not running interactively`

## Read All the Items

- Always pass `--limit`, since the default is 30 items
  ```bash
  > gh project list --owner <OWNER> --limit 100 --format json
  > gh project item-list <NUM> --owner <OWNER> --limit 500 --format json
  > gh issue list --repo <OWNER>/<REPO> --state all --limit 2000 \
      --json number,title,state,assignees,comments,projectItems,url
  > gh pr list --repo <OWNER>/<REPO> --state open --limit 500 \
      --json number,title,headRefName,url
  ```
- Compare the number of items read with `items.totalCount` from
  `gh project view <NUM> --owner <OWNER> --format json`
- If the number of issues or PRs read is equal to the limit, increase the limit
- A project can contain issues of a repo that is not in the arguments: list them
  and do not change them

# Applying the Fixes

## Report Before Changing

- Write one table of violations with the rule, the item URL, and the proposed fix
- Apply the fixes only as in `.claude/skills/github.rules.md`
  `## Propose Before Applying`
