---
description: "Set up a new project: GitHub project, Google Doc, Slack, access, and docs"
model: sonnet
argument-hint: "<NAME> <TAG> [<NUM>...] [--search <WORDS>] [--repo <REPO_ARG>] [--only_plan] [--no_confirm]"
---

# Goal

- Set up everything that a new project needs, e.g.,
  - `/sw_project.create Foo_Benchmark FB 12 34 --search "thoroughness"`
- Create the GitHub project and the Google Doc, move the related issues and PRs to
  the project, and add the project to `research/contributors.md`
- Create the Slack channel, and give the members access to the Google Doc, the
  GitHub project, and the repo
- Propose first, and change nothing until the user approves

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Run the skill through "Write the Plan", and stop before "Ask for Confirmation"

# No Confirm (`--no_confirm`)

- With `--no_confirm`, follow `.claude/skills/skill_runtime.rules.md` section
  "Skip Confirmations with `--no_confirm`"

# Ask the User

- For every question of the skill, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Arguments

- `<NAME>`: the title of the GitHub project, the Drive folder, and the Google Doc
- `<TAG>`: the prefix of the issue titles, without colon
- `<NUM>...`: numbers or URLs of issues and PRs that belong to the project
  - The skill searches for more, as in `## Find the Related Issues and PRs`
- `--search <WORDS>`: extra words to search, for related work that does not use
  `<NAME>` or `<TAG>`
- `--repo <REPO_ARG>`: the repos where to search, as in
  `.claude/skills/github.rules.md` `## Resolve the Repo Arguments`
  - Default: `umd_classes`
- If `<NAME>` or `<TAG>` is missing, ask the user

# Rules

- Read these files before the first step, at every run
  - `.claude/skills/github.rules.md`
  - `.claude/skills/github_issue.rules.md`
  - `.claude/skills/github_project.rules.md`
- `research/contributors.md` is in the `umd_classes` repo
  - Work on a clone of that repo, and ask the user for its path if the current repo
    is not one

# Workflow

## Check Access

- Run `gh auth status`, and check that the token has the scopes `repo` and
  `project`
- If the scope `project` is missing, ask the user to run this command in the
  prompt, and wait
  ```
  ! gh auth refresh -h github.com -s project
  ```
- Check that the Google Drive, Google Docs, and Slack connectors are available
  - If one is not, plan its steps as manual steps
- Check that you can add collaborators to each repo
  ```bash
  > gh repo view <OWNER>/<REPO> --json viewerPermission
  ```
  - If it is not `ADMIN`, plan the repo access as a manual step

## Check What Already Exists

- Reuse what exists instead of creating a duplicate
  - A GitHub project titled `<NAME>`
    ```bash
    > gh project list --owner gpsaggese --limit 100 --format json
    ```
  - The row of `<TAG>` in the table `## Project Tags`, and the section of the
    project in `research/contributors.md`
  - The folder `<NAME>` in the Drive folder
    [`Research projects`](https://drive.google.com/drive/folders/1NQB-LgY6Kn8Pw5Hbnp_1yCzN9HgoDIXe),
    and the docs in it
- If `<TAG>` belongs to another project, stop and ask the user for another tag
- If a project holds only items of the new one, add a question: rename it to
  `<NAME>`, or create a new project

## Find the Related Issues and PRs

- Collect the candidates from all these sources
  - The `<NUM>` arguments
  - A search of the open and closed issues and PRs for `<NAME>`, `<TAG>`, and the
    words of `--search`
    ```bash
    > gh issue list --repo <OWNER>/<REPO> --state all --limit 100 \
        --search "<WORDS>" --json number,title,state,url,assignees,projectItems
    > gh pr list --repo <OWNER>/<REPO> --state all --limit 100 \
        --search "<WORDS>" --json number,title,state,url,headRefName
    ```
  - The issues linked by a candidate, e.g., `Parent: #<NUM>` or a link in the body
    or in a comment
  - The PRs of a candidate issue, i.e., with `<Prefix><NUM>` in the title or the
    branch, as in `.claude/skills/github_project.rules.md`
    `## Set the Status From the State of the Issue`
- Read each candidate, and give it one action
  - **Move**: its work is part of the project
  - **Keep**: related, but it belongs to another project
  - **Ask**: not clear, or its title follows another convention that something
    depends on, e.g., a class project issue `<COURSE>_<TERM>_<TOPIC>`
- Do not move an item on a word match alone

## Find the Members

- The members are the assignees of the `Move` items, and the owners that the user
  chooses
  - If there is none, ask the user
- For each member, collect
  - The GitHub handle
  - The Slack user ID, with `mcp__claude_ai_Slack__slack_search_users`
  - The email, for the Google Doc, from the Slack profile,
    `gh api users/<HANDLE>`, or `research/contributors.md`
- Check that the sources name the same person, e.g., by full name or email
- If a handle or an email is missing, or the sources disagree, ask the user

## Write the Plan

- Write `tmp.sw_project.create.<TAG>.md` in the current dir, with the bullet
  `Generated by` per `.claude/skills/skill_runtime.rules.md`
  `## Generated File Provenance`
- List one checkbox per action
  - Create or rename the GitHub project
  - Create the Drive folder and the Google Doc
  - For each `Move` item: the new title, the status, and the projects that it
    leaves
  - The changes to `research/contributors.md`
  - The Slack channel and its members
  - The access of each member, with the handle and the email
  - The text of the comment that tags the members
- List the `Keep` and `Ask` items with the reason
- Take the assignees from the issues and the arguments, do not guess them

## Ask for Confirmation

- `## Draft`: the plan
- `## Note`: the visibility of the repo, the project, and the Slack channel, and
  the steps of `## Report the Manual Steps`
- `## Questions`: one question per `Ask` item and open point, then `Apply`,
  `Change`, or `Stop`
- Write nothing to GitHub, Drive, or Slack before the reply is `Apply`

## Create the GitHub Project

- Copy the template project, so that the new one has its statuses and views
  ```bash
  > gh project copy 6 --source-owner gpsaggese --target-owner gpsaggese \
      --title '<NAME>' --format json
  > gh project edit <NUM> --owner gpsaggese --visibility PUBLIC \
      --description '<ONE_LINE_GOAL>'
  > gh project link <NUM> --owner gpsaggese --repo <OWNER>/<REPO>
  ```
- Check the pipeline and the views as in `.claude/skills/github_project.rules.md`
  `## Follow the Project Template` and `## Show Only Issues in Each View`

## Create the Google Doc

- Create the folder `<NAME>` in `Research projects`, then the doc `<NAME> - Project`
  inside it, with `mcp__claude_ai_Google_Drive__create_file`
  - Folder: `contentMimeType` `application/vnd.google-apps.folder`
  - Doc: `contentMimeType` `application/vnd.google-apps.document`
- Add the tabs of `docs/planning/all.document_research.how_to_guide.md`
  `## Keep a Google Doc Per Project` with `addDocumentTab` requests of
  `mcp__claude_ai_Google_Docs__update_doc`
  - If a request fails, report the tabs as a manual step
- Write in the `Project` tab only the goal and the links to the GitHub project and
  the issues
- Drop the query of the doc URL before you write it anywhere, since `ouid`
  identifies an account
- Do not change the sharing of the folder

## Move the Issues and PRs

- For each `Move` issue
  - Retitle it to `<TAG>: <SUMMARY>`, as in
    `.claude/skills/github_issue.rules.md` `# Issue Titles`
  - Add it to the new project, and set its status as in
    `.claude/skills/github_project.rules.md`
    `## Set the Status From the State of the Issue`
  - Record in the plan the field values that it has in the old projects, then copy
    them to the new project
  - Remove it from the old projects that the plan lists
- For each `Move` PR, add it to the new project, and do not change its title
  ```bash
  > gh issue edit <ISSUE_NUM> --repo <OWNER>/<REPO> --title '<NEW_TITLE>'
  > gh project item-add <NUM> --owner gpsaggese --url <URL>
  > gh project item-edit <NUM> --owner gpsaggese --url <URL> \
      --field Status --value '<STATUS>'
  > gh project item-delete <OLD_NUM> --owner gpsaggese --id <ITEM_ID>
  ```
- Run one command per step, stop at the first failure, and update the plan as in
  `.claude/skills/skill_runtime.rules.md` `## Keep the Plan Updated`
- Do not close an issue, a PR, or a project

## Give the Members Access

- Skip a member who already has the access
- **Google Doc**: share it with `mcp__claude_ai_Google_Drive__share_file` and
  `role` `writer`
  - Check with `mcp__claude_ai_Google_Drive__get_file_permissions`
- **GitHub project**: give the role `WRITER`, and check that the reply lists the
  member
  ```bash
  > gh api graphql -f query='query { user(login: "<HANDLE>") { id } }'
  > gh api graphql -f query='
      mutation($p: ID!, $u: ID!) {
        updateProjectV2Collaborators(input: {projectId: $p,
            collaborators: [{userId: $u, role: WRITER}]}) {
          collaborators(first: 20) { nodes { ... on User { login } } }
        }
      }' -f p='<PROJECT_ID>' -f u='<USER_ID>'
  ```
- **Repo**: give write access, which sends an invitation to a new collaborator
  ```bash
  > gh api repos/<OWNER>/<REPO>/collaborators/<HANDLE>/permission --jq .permission
  > gh api "repos/<OWNER>/<REPO>/invitations?per_page=100" --jq '.[].invitee.login'
  > gh api -X PUT repos/<OWNER>/<REPO>/collaborators/<HANDLE> -f permission=push
  ```
  - Run the `PUT` only if the permission is not `write` or `admin`, and no
    invitation is pending

## Create the Slack Channel

- Name it `proj-<NAME>`, in lowercase, with `-` for spaces and `_`, as in
  `docs/work_organization/all.github_projects_process.reference.md`
  `### How to set up a new project`
- Search it first with `mcp__claude_ai_Slack__slack_search_channels`, also among
  the private and archived channels
  - If it exists, reuse it, and report the members to add by hand, since the
    connector cannot invite to an existing channel
- Create it with the members, with
  `mcp__claude_ai_Slack__slack_create_conversation`
  - Public, unless the user asks for a private one
- Check with `mcp__claude_ai_Slack__slack_list_channel_members`
- Report a member who is not in the Slack workspace
- Do not post messages in the channel

## Tag the Members

- Assign the owner that the user chose to the issue
  ```bash
  > gh issue edit <ISSUE_NUM> --repo <OWNER>/<REPO> --add-assignee <HANDLE>
  ```
- Post one comment on the main issue that `@mentions` the members, with the links
  to the project and the doc
  - Do not post it again if the issue already has it

## Update `research/contributors.md`

- Add the row of `<TAG>` to the table `## Project Tags`, sorted by tag
- Add the section `### <NAME> (<TAG>)` under `## Projects`, sorted by name, with
  the fields of `### Template`
  - Fill only the fields with a real link, and leave the others empty
  - Check each link to code or paper on the default branch, and report the ones
    that work only after a PR is merged
- Add the entry to the table of contents
- Add `<NAME>` to the `Project` column of the `# Contributors` rows of the assignees
  who have a row
- Do not commit: the user reviews the diff

## Report the Manual Steps

- Do not run these steps: list them for the user, from
  `docs/work_organization/all.github_projects_process.reference.md`
  `### How to set up a new project`
  - Accept the invitation to the repo, for each invited member
  - Create the Asana project
  - Add the `Channel Overview` canvas to the Slack channel
  - Create the milestones
  - Save the views of the project in the UI, if a filter or a column is missing

# Constraints

- Make no change on GitHub, Drive, or Slack before the user approves, unless
  `--no_confirm`
- Change only the items of the plan
- Never delete or close an issue, a PR, a project, or a Drive file
- Never guess a tag, an assignee, an email, or a link
- Give access only to the members that the plan lists, never to anyone with the
  link, and never lower or remove an access
- In a public repo, leave out private data, as in
  `.claude/skills/github_issue.rules.md`
  `## Keep Private Data Out of a Public Repo`

# Verification

- [ ] The plan is in `tmp.sw_project.create.<TAG>.md` in the current dir
- [ ] `gh project view` shows `<NAME>`, public, with the statuses of the template
- [ ] Every `Move` item is in the new project, and every `Move` issue has a title
      that starts with `<TAG>: `
- [ ] No `Keep` item changed
- [ ] The Google Doc is in the folder `<NAME>` of `Research projects`
- [ ] `research/contributors.md` has the row, the section, and the entry of the
      table of contents
- [ ] Every new link in `research/contributors.md` comes from a command or a
      connector result
- [ ] Each member can edit the Google Doc and the GitHub project, and has write
      access to the repo or a pending invitation
- [ ] The Slack channel `proj-<NAME>` has the members
- [ ] The main issue has one comment that tags the members
- [ ] The manual steps were reported
- [ ] A second run creates no duplicate project, folder, doc, row, channel,
      invitation, or comment
- [ ] `--no_confirm`: no question was asked, and each skipped action has a reason
