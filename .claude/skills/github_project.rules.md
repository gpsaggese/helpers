This document contains the rules to follow to organize and check GitHub projects

- Follow also:
  - `.claude/skills/github.rules.md`, e.g., for the repo arguments and
    `## Safe Use of the GitHub CLI`
  - `.claude/skills/github_issue.rules.md`, for issue titles and fields

# Project Membership

## Match the Project and the Tag

- A project contains all the issues with its tag
- A project contains only the issues with its tag
- The table `## Project Tags` in `research/contributors.md` of the `umd_classes`
  repo gives the project of each tag
  - Do not infer the project from its name or from the titles of its issues
- Do not apply these rules to a closed project, e.g., an old project that
  collects many tags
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

# Views and Linked PRs

## Show Only Issues in Each View

- Filter every view of a project on `is:issue`
- Show the field `Linked pull requests` in every view
- Keep the PR items in the project, since the filter hides them
- `gh` cannot edit views, so ask the user to change and save them in the UI
- Check the filter of each view
  ```bash
  > gh api graphql -f query='
      query {
        user(login: "<OWNER>") {
          projectV2(number: <NUM>) {
            views(first: 20) { nodes { name filter } }
          }
        }
      }'
  ```

## Link Every PR to Its Issue

- Write `Closes #<NUM>` in the PR description
  - For an issue in another repo, write `Closes <OWNER>/<REPO>#<NUM>`
  - `Related to #<NUM>` does not create a link
  - The token `<Prefix><NUM>` in the title does not create a link
- A keyword links only a PR that targets the default branch
  - For a stacked PR, ask the user to link it under `Development` in the sidebar
    of the issue
- Check the link
  ```bash
  > gh pr view <PR_URL> --json closingIssuesReferences
  ```
- Before linking old PRs, ask the user to disable the project workflow
  `Pull request linked to issue`, since it can change the status of the issues

## Do Not Close an Issue by Merging a PR

- An issue can take several PRs, so merging one does not complete it
- Ask the user to turn off `Auto-close issues with merged linked pull requests`
  in `Settings -> General -> Issues` of each repo
- Close the issue only after its last PR is merged

# Pipeline

## Follow the Project Template

- The pipeline of a project is the list of options of its `Status` field
  - An option is its name, its color, and its description
- Every project has the same pipeline as the template project
  `https://github.com/users/gpsaggese/projects/6`
  - Do not add other options, e.g., `High priority`, `Blocked`, or `Review`
- Read the pipeline from the template, do not copy it from memory
  ```bash
  > gh project field-list 6 --owner gpsaggese --format json
  ```
  - This command lists only the names of the options
  - Read the colors and the descriptions with GraphQL
    ```bash
    > gh api graphql -f query='
        query {
          user(login: "gpsaggese") {
            projectV2(number: 6) {
              field(name: "Status") {
                ... on ProjectV2SingleSelectField {
                  options { id name color description }
                }
              }
            }
          }
        }'
    ```
- Do not check the template project against itself
- Do not check `Blogs_Tutorials` against the template, since it has its own
  pipeline
- For an owner other than `gpsaggese`, ask the user for the template project

## Change the Options Without Losing the Status

- Change the options of a project with the GraphQL mutation
  `updateProjectV2Field`
  - It replaces all the options of the field
  - An option sent without its `id` is new, so its items lose their status
  - Send the `id` of each kept or renamed option, so that its items keep their
    status
- Rename an option in place instead of dropping it and adding the new one
  - E.g., `In Progress` -> `InProgress`
- Move the items of an option to drop to another option before dropping it
  - E.g., `High priority` -> `Todo`
- Read all the items before and after the change, and check that each status is
  the expected one

## Set the Status From the State of the Issue

- Apply the first rule that matches

| State of the issue                          | Status       |
| :------------------------------------------ | :----------- |
| Closed                                      | `Done`       |
| Open, with an open PR                       | `ToReview`   |
| Open, being worked on (e.g., with comments) | `InProgress` |
| Any other                                   | Keep         |

- In `Blogs_Tutorials`, use `In review` for `ToReview` and `In Progress` for
  `InProgress`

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
  > gh issue list --repo <OWNER>/<REPO> --state <STATE> --limit 2000 \
      --json number,title,state,assignees,comments,projectItems,url
  > gh pr list --repo <OWNER>/<REPO> --state <STATE> --limit 500 \
      --json number,title,headRefName,url
  ```
- `<STATE>` is `open`, or `all` to include the closed items
  - Read only the open items, unless the user asks for the closed ones
- Compare the number of items read with `items.totalCount` from
  `gh project view <NUM> --owner <OWNER> --format json`
- If the number of issues or PRs read is equal to the limit, increase the limit
- A project can contain issues of a repo that is not in the arguments: list them
  and do not change them
