---
description: Create a GitHub issue from free text and add it to the right project
model: sonnet
argument-hint: "<TEXT> [--project <TAG>|<PROJECT_URL>] [--repo <REPO_ARG>] [--only_plan]"
---

# Goal

- Create one GitHub issue from a free-text description, and add it to the GitHub
  project of its tag, e.g.,
  - `/github_issue.create Noesis: the checker fails on empty auction tables`
- Draft the repo, the title, the body, the assignee, and the project, and create the
  issue only after the user approves the draft
- To rename the issues of a project, use `/github_project.tag_issues`
- To write a task in a `todos.md`, use `/todo.add`

# Plan Only (`--only_plan`)

- With `--only_plan`, follow `.claude/skills/skill_runtime.rules.md` section
  "Create Only a Plan with `--only_plan`"
- Write the plan to `tmp.github_issue.create.<INPUT_REF>.md`, print it, then stop
  - Run the skill through "Write the Plan", and stop before "Ask for Confirmation"

# Rules

- Read these files before the first step, at every run
  - `.claude/skills/github_issue.rules.md`
  - `.claude/skills/github_project.rules.md`
  - `.claude/skills/github.rules.md`, e.g., `## Safe Use of the GitHub CLI`
- Follow the markdown conventions in `.claude/skills/markdown.rules.md`
- Write only what the text says, and never guess an assignee, a label, a parent
  issue, or a project
- To ask the user a question, follow
  `.claude/skills/skill_runtime.rules.md` section "Ask the User"

# Arguments

- `<TEXT>`: the problem or the work, as free text
  - Take it as text, even if it looks like a path: do not read a file
  - If it is missing, ask the user
- `--project <TAG>|<PROJECT_URL>`: the tag or the URL of the GitHub project
  - Default: inferred from the text, as in `## Find the Project and the Tag`
- `--repo <REPO_ARG>`: the repo of the issue, as a URL or a mnemonic from
  `.claude/skills/github.rules.md` `## Resolve the Repo Arguments`
  - Default: inferred, as in `## Find the Repo`
- `--only_plan`: write and print the plan, and stop

# Workflow

## Parse the Text

- Record
  - The subject: the tools, scripts, modules, dirs, or documents that it names
  - The problem or the work, and the wish if stated
  - The tag, if the text starts with `<TAG>: ` or names a project
  - The assignee, if the text names one
    - "Me" or "I" is the user of `gh api user --jq .login`
  - The parent and the dependencies, if the text gives issue numbers
  - The labels, if the text names them
- Keep commands, error messages, paths, and log lines verbatim
- If the text has no subject and no problem, ask the user. Do not invent one
- If the text has two or more independent works, run the next steps for each one,
  write one plan, and ask for one approval

## Check Access

- Run `gh auth status`, and check that the token has the scopes `repo` and `project`
- If the scope `project` is missing, ask the user to run this command in the
  prompt, since it needs a browser and a device code, and wait for the reply
  ```
  ! gh auth refresh -h github.com -s project
  ```
  - Do not run it with a tool: it times out
  - `-h github.com` is required in a non-interactive shell

## Find the Project and the Tag

- Build the candidates, from two sources
  - **Mapping file**: if `my_info.md` exists at the root of the repo of the
    session, read the mapping file, as in `my_info.md`
    `## Project to Asana Board Mapping`
    - Each H3 section has the bullets `**GitHub project**`, `**GitHub code**`, and
      `**Assignee**`
    - Skip a section whose `**GitHub project**` is empty
  - **GitHub**: the projects of the owner of the repo
    ```bash
    > gh project list --owner <OWNER> --limit 100 --format json
    ```
- With `--project <PROJECT_URL>`, use that project and do not infer one
  - Take `<OWNER>` and `<NUM>` from the URL, as in
    `.claude/skills/github_project.tag_issues/SKILL.md` `## Parse the Project URL`
- With `--project <TAG>`, use the project whose issues have that tag, as below
- Otherwise choose the project with the first rule that matches
  - The text starts with `<TAG>: `, or names the project
  - The text names a path or a repo that is in the `**GitHub code**` of a section
  - A project holds an issue on the same topic, as in `## Find Similar Issues`
  - The title or the section of a project fits the topic
- If no project matches, or two or more tie, ask the user to choose among the
  candidates
  - Do not propose a project that is not a candidate
- Learn the tag of the project, since it is not always the project title
  ```bash
  > gh project item-list <NUM> --owner <OWNER> --limit 500 --format json
  ```
  - Use the most common `<TAG>: ` prefix of the titles of the `Issue` items
  - If no issue has a tag, ask the user for the tag
  - If the tag of the text differs from the tag of the project, put it under
    `## Questions`
- Read the project id and the pipeline, which is the options of the `Status` field,
  as in `.claude/skills/github_project.rules.md` `## Follow the Project Template`
  ```bash
  > gh project view <NUM> --owner <OWNER> --format json
  > gh project field-list <NUM> --owner <OWNER> --format json
  ```

## Find the Repo

- Use the first rule that matches
  - `--repo`
  - The repo of the `**GitHub code**` links of the section of the project
  - The most common `content.repository` of the `Issue` items of the project
  - The repo of the current dir
- If two or more repos tie, ask the user
- Read its visibility, and say it in the plan
  ```bash
  > gh repo view <OWNER>/<REPO> --json visibility --jq .visibility
  ```

## Find Similar Issues

- Run 2 or 3 searches with different wordings of the work, in the repo
  - Include the closed issues
  ```bash
  > gh issue list --repo <OWNER>/<REPO> --state all --limit 30 --search "<WORDS>" \
      --json number,title,state,url,assignees,projectItems
  ```
- Read each close issue, with its comments
  ```bash
  > gh issue view <ISSUE_NUM> --repo <OWNER>/<REPO> --comments
  ```
- Choose the action

  | The text and the issues       | Action                              |
  | ----------------------------- | ----------------------------------- |
  | Same work as an open issue    | `## Questions`: create or stop |
  | Same work as a closed issue   | `## Questions`: create or stop |
  | Related work, not the same    | List it under `Similar issues`      |
  | No close issue                | Create the issue                    |

- Do not edit, comment on, close, or reopen an existing issue

## Draft the Issue

- **Title**: `<TAG>: <SUMMARY>`, as in `.claude/skills/github_issue.rules.md`
  `# Issue Titles`
  - Write the summary on one line, as an action or a problem
  - Add a roadmap ID after the tag only if the text gives it
- **Body**: follow the template `.claude/templates/github_issue_plan.template.md`
  - Put the problem and the wish in `# Description`
  - Put the testable result in `# Done When`
    - If the text does not give one, propose it and mark it under
      `## Questions`
  - Start the body with the `Parent:` and `Depends on:` links only if the text gives
    the issue numbers
  - Point to a plan or a spec, do not copy it, as in
    `.claude/skills/github_issue.rules.md` `## Point to the Plan, Do Not Copy It`
- **Assignee**: follow `.claude/skills/github_issue.rules.md`
  `## Assign Every Issue`
  - Use the assignee of the text
  - Otherwise put the question under `## Questions`, with these choices
    - `me`
    - The `**Assignee**` of the section of the project
    - Another GitHub login that the user types
- **Labels**: only the labels that the text names, and that exist in the repo
  ```bash
  > gh label list --repo <OWNER>/<REPO> --limit 200
  ```
- **Status**: the option `Todo` of the pipeline, since a new issue is not started
  - If the project has no `Todo` option, put the choice under `## Questions`

## Write the Plan

- Create `tmp.github_issue.create.<INPUT_REF>.md` in the current dir
  - `<INPUT_REF>` comes from `<TEXT>`, as in
    `.claude/skills/skill_runtime.rules.md` `### Name the Output File`
- Follow the template `.claude/templates/github_issue_plan.template.md`
- Add the `Generated by` bullet to the plan file per
  `.claude/skills/skill_runtime.rules.md` `## Generated File Provenance`
- For a public repo, add the line `The issue is visible to everyone`

## Ask for Confirmation

- Ask as in `.claude/skills/skill_runtime.rules.md` section "Ask the User"
- `## Draft`: the plan
  - Give the repo and its visibility
  - Give the project, and the reason of the choice
  - Give the title, the assignee, the labels, the status, and the body
  - List the similar issues, with their links
- `## Note`: the assumptions of the plan
- `## Questions`: one question per open point, then what to do with the plan, with
  these options
  ```text
  1. Create
  2. Change the project, the repo, or a field
  3. Stop
  ```
- On a change, repeat the steps that it affects, update the plan file, print the
  reply, and ask again
- Do not create an issue with an open point

## Create the Issue

- One approval covers the creation, the addition to the project, and the status
- Read the plan file again: the plan at the time of approval is the only source of
  actions
- Run the search of `## Find Similar Issues` again
  - If an issue with the same title or the same work is new, show it and ask again
- Save the body of the plan in the scratchpad directory, not in the repo
  ```text
  <SCRATCHPAD>/github_issue.create.<INPUT_REF>.body.md
  ```
- Run one command per step, and stop at the first failure
  ```bash
  > gh issue create --repo <OWNER>/<REPO> --title '<TITLE>' \
      --body-file <SCRATCHPAD>/github_issue.create.<INPUT_REF>.body.md \
      --assignee <LOGIN> --label '<LABEL>'
  > gh project item-add <NUM> --owner <OWNER> --url <ISSUE_URL> --format json
  > gh project item-edit --id <ITEM_ID> --project-id <PROJECT_ID> \
      --field-id <STATUS_FIELD_ID> --single-select-option-id <OPTION_ID>
  ```
  - Omit `--label` when there is no label
  - Escape a single quote in a title as `'\''`
  - Take `<ISSUE_URL>` from the output of `gh issue create`, and `<ITEM_ID>` from
    the output of `gh project item-add`, as in `.claude/skills/github.rules.md`
    `## Use the URLs Returned by GitHub`
- If a command fails after the issue exists, do not create the issue again
  - Report the issue URL and the failing command
  - A new run does only the steps that are not done, as in
    `.claude/skills/skill_runtime.rules.md` `## Keep the Plan Updated`

## Verify and Report

- Read the issue back
  ```bash
  > gh issue view <ISSUE_NUM> --repo <OWNER>/<REPO> \
      --json url,title,assignees,state,projectItems
  ```
- Check that the title, the assignee, and the project are the ones of the plan
- Mark the items of the plan and add the notes, as in
  `.claude/skills/skill_runtime.rules.md` `## Keep the Plan Updated`, and set the
  `Status` line of the plan
- Delete the body file from the scratchpad directory
- Print the URL of each issue and of its project, what was not done with the reason,
  and the path of the plan

# Constraints

- Run no `gh issue create` and no `gh project item-*` write before the user replies
  `Create`, as in `.claude/skills/github.rules.md` `## Propose Before Applying`
- Create only the issues of the plan, and change nothing else in GitHub
  - Never edit, comment on, close, reopen, or delete another issue
  - Never edit the project, its fields, or its other items
- Write in the title and the body only what the text says
  - In a public repo, put private data under `## Questions` and leave it out,
    e.g., emails, phone numbers, grades, and names of students
- Keep scratch files in the scratchpad directory, and do not `git add` or commit the
  plan

# Examples

- **Bad** (the issue is created at once, with no search, no project, and a guessed
  owner)
  ```text
  Created: Fix the checker (assigned to <LOGIN>)
  ```
- **Good** (the tag and the project have a reason, the owner is asked, and the user
  decides)
  ```text
  ## Draft
  Repo: <OWNER>/<REPO> (public)
  Project: <PROJECT_TITLE> (the text starts with its tag, <TAG>)
  Title: <TAG>: Fix the checker on empty auction tables
  Assignee: see Q1
  Similar issues: none

  ## Questions
  The issue is not created yet.

  ### Q1: Who is the owner?
  Select:
  1. me
  2. <LOGIN_OF_SECTION>
  3. Another login

  ### Q2: What should I do?
  Select:
  1. Create
  2. Change the project, the repo, or a field
  3. Stop
  ```

# Verification

- [ ] The plan is in `tmp.github_issue.create.<INPUT_REF>.md` in the current dir
- [ ] The title starts with the `<TAG>: ` of the project
- [ ] The repo, its visibility, and the reason of the project are in the plan
- [ ] Every issue has an assignee that the text or the user gave
- [ ] The search for similar issues ran before the issue was created
- [ ] `--only_plan` (check only this item and the first one): no `gh issue create`
      and no `gh project item-*` write happened
- [ ] The plan was printed and approved before the first write
- [ ] `gh issue view` shows the title, the assignee, and the project of the plan
- [ ] Each processed item of the plan has its status and its notes
- [ ] A second run of the same text creates no duplicate issue
