This document contains the rules to follow to organize and check GitHub projects

- Follow also:
  - `.claude/skills/github.rules.md`, e.g., for the repo arguments and
    `## Safe Use of the GitHub CLI`
  - `.claude/skills/github_issue.rules.md`, for issue titles and fields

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
  - `PullRequest`: leave the title unchanged, it follows
    `.claude/skills/github_pr.rules.md` `## Name PRs After the Issue`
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
  - **Good**: PR `UmdTask1018_Fix_git_merge_master` in `gpsaggese/helpers`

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
