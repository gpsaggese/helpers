---
description: Lint GitHub projects and issues against the rules, and write fixes
model: sonnet
argument-hint: "<TAG>|--all [--closed] [<REPO_ARG>...]"
---

# Goal

- Compare the issues and the projects with these rules files:
  - `.claude/skills/github_project.rules.md`
  - `.claude/skills/github_issue.rules.md`
- Write every violation in a report, and the fixes in a script
- Never write to GitHub: the user reviews the script, then runs it

# Arguments

- `<TAG>`: check one tag and its project, e.g., `RS`
- `--all`: check every tag of the table
- `<REPO_ARG>`: the repos where to read the issues, as in
  `.claude/skills/github.rules.md` `## Resolve the Repo Arguments`
- `--closed`: check also the closed issues and PRs
  - By default only the open issues and PRs are read and checked
- If both `<TAG>` and `--all` are missing, ask the user

# Rules

- Read the two rules files above and `.claude/skills/github.rules.md` at every run
- Each check names the section of the rules that it enforces
- If this file and the rules disagree, follow the rules

# Classes of Violations

- **Fix**: one correct change, with no choice for the user
  - It goes to the script
- **Decide**: a choice between options
  - It goes to the script only after the user chooses an option
- **Manual**: no `gh` command fixes it
  - List it in the report with the next step

# Workflow

## Read the Table of Tags

- Read the table `## Project Tags` of `research/contributors.md` in the
  `umd_classes` repo
  - In another repo, read the file from GitHub
    ```bash
    > gh api repos/gpsaggese/gpsaggese.github.io/contents/research/contributors.md \
        -H 'Accept: application/vnd.github.raw'
    ```
- If the table is missing, stop and tell the user
- For a row with the tag `(none yet)`, skip the checks of its project, and report
  it once as `Manual`
- If `<TAG>` is not in the table, stop and tell the user

## Read From GitHub

- Follow `.claude/skills/github_project.rules.md` `# Reading From GitHub`
- Read the items and the fields of each project of the run
  ```bash
  > gh project item-list <NUM> --owner <OWNER> --limit 500 --format json
  > gh project field-list <NUM> --owner <OWNER> --format json
  ```
- Read the color and the description of each `Status` option with GraphQL, as in
  `.claude/skills/github_project.rules.md` `## Follow the Project Template`
- Read the issues of each repo, with `body` too
  - Use `--state open`, or `--state all` with `--closed`
- Read the PRs of every repo of the mnemonic table of
  `.claude/skills/github.rules.md`
  - Use `--state open`, or `--state all` with `--closed`
  - A closed or merged PR is never an "open PR" for the status `ToReview`
- Without `--closed`, drop from the checks the project items whose issue or PR is
  not in the open list
- Save the downloaded files in the scratchpad directory

## Check Membership

- **Not in the project** (`## Match the Project and the Tag`): an open issue, or
  a closed one with `--closed`, with a tag of the table, that is not in the
  project of the tag
  - Class `Fix`: add it
- **Different tag** (`## Match the Project and the Tag`): an issue in a project of
  the table, with the tag of another project, or with a tag that the table does
  not have. Class `Decide`
  - Option 1: replace the prefix with the tag of the project
  - Option 2: move the issue to the project of its tag, if the table has it
- **Unknown tag** (`## Match the Project and the Tag`): an issue in no project,
  whose prefix is not in the table. Class `Manual`
  - A prefix can be plain text, e.g., `ModuleNotFoundError:`: do not guess
- **No tag** (`## Prefix Issue Titles With a Project Tag`): a title with no prefix.
  Class `Decide`
  - If the issue is in one project of the table, the option is to add its tag
  - Otherwise ask the user for the project
  - With `<TAG>`, check only the issues of its project
- **Child outside the project** (`## Link Child Issues to Their Parent`): an issue
  with `Parent: #<NUM>` that is not in the project of its parent. Class `Fix`
- **Draft issue** (`## Handle Each Project Item Type Differently`): class `Manual`

## Check Titles and Fields

- **Roadmap ID format** (`## Prefix Issue Titles With a Project Tag`): a prefix
  `<TAG>_` instead of `<TAG>: `. Class `Fix`
- **Redundant words** (`## Drop Redundant Words From Titles`): class `Decide`,
  with the shorter title as the option
- **No assignee** (`## Assign Every Issue`): an open issue with no assignee. Class
  `Decide`: do not guess the owner

## Check the Pipeline

- **Different pipeline** (`## Follow the Project Template`): the options of
  `Status` differ from the ones of the template project in name, color, or
  description. Class `Manual`
  - The next step is `## Change the Options Without Losing the Status`
- **Wrong status** (`## Set the Status From the State of the Issue`): the `Status`
  differs from the one of the table of that section. Class `Fix`
  - The row `Closed` applies only with `--closed`
  - Check also the issues that the script adds to a project
  - If the project does not have the option, class `Manual`

## Write the Output

- Create these files in the current dir
  - `github_project.lint.<INPUT_REF>.md`: the report
  - `github_project.lint.<INPUT_REF>.sh`: the fixes
  - `<INPUT_REF>` is `<TAG>`, or `all` with `--all`
- Write the report as in `.claude/skills/github.rules.md`
  `## Report Before Changing`
  - One table with the columns `#`, `Class`, `Rule`, `Item`, `Fix`
  - Number the violations from 1
  - Below the table, the options of each `Decide` item
- Write one command per `Fix` item in the script
  - Order: titles, then additions to projects, then statuses
  ```bash
  # NOT RUN. Review first.
  # Generated by `.claude/skills/github_project.lint/SKILL.md`
  set -e
  gh issue edit <ISSUE_NUM> --repo <OWNER>/<REPO> --title '<NEW_TITLE>'
  gh project item-add <NUM> --owner <OWNER> --url <ISSUE_URL>
  gh project item-edit <NUM> --owner <OWNER> --url <ISSUE_URL> \
    --field Status --value '<STATUS>'
  ```
  - Escape a single quote in a value as `'\''`
- Add the `Generated by` bullet to the report per
  `.claude/skills/skill_runtime.rules.md` `## Generated File Provenance`
- Print the paths of both files and the counts by class

## Choose the Options

- Run this step only if the user replies with choices, e.g., `12:2`
- Add the command of each chosen option to the script

## Next Step

- Tell the user to review the script, then to run it
  ```
  ! bash github_project.lint.<INPUT_REF>.sh
  ```
- The script needs the `project` scope, since `read:project` cannot write
  ```
  ! gh auth refresh -h github.com -s project
  ```

# Constraints

- Make no change on GitHub
- Do not check the closed projects and the template project
- Do not change the title of a PR
- Never plan to close or delete an issue
- Never guess a tag, a project, or an assignee
- Do not `git add` or commit the output files

# Examples

- **Bad** (the project is guessed from the titles of the other issues)
  ```text
  `XY` looks like project 7: adding the issues there
  ```
- **Good** (numbered violations from the table of tags)
  ```text
  #1 Fix    #1061 RS: add to Optimal_strategy_for_racket_sports
  #2 Decide #<NUM> `Racket sports:` -> `RS:`
  #3 Manual #<NUM> `ModuleNotFoundError:` is not in the table
  Fix 1, Decide 1, Manual 1
  ```

# Verification

- [ ] The output files are `github_project.lint.<INPUT_REF>.md` and
      `github_project.lint.<INPUT_REF>.sh` in the current dir
- [ ] Every violation has a number, a class, a rule, and a URL returned by `gh`
- [ ] The number of items read is equal to `items.totalCount` of each project,
      before dropping the closed ones
- [ ] Without `--closed`, no violation is about a closed issue or PR
- [ ] The script has only the `Fix` items and the options that the user chose
- [ ] No command that writes to GitHub was run
