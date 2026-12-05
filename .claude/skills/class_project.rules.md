This document contains the rules to follow to manage the class projects of the
students: the project tables, the project assignments, and their GitHub issues

# Class Project Data

## Get the Semester Values From the Config File

- Read `class_project/class_project.config.md` in the repo of the classes
  - It has the GitHub repo, the GitHub project, and the source spreadsheets of
    each semester
- Ask the user for a missing value, do not reuse the value of another semester
- Do not copy these values or student data into a skill or rules file

## Use One Dir per Course and Semester

- The tables are in `class_project/<course>/<SEMESTER>/`
  - `<course>` is `msml610` or `data605`
  - `<SEMESTER>` is, e.g., `Fall2026`
- `class_project.csv` has one row per student
- `chosen_projects.csv` has one row per assigned project

# Project Tables

## Follow the Schema of `class_project.csv`

- The columns are
  ```text
  Name,GroupId,Chosen Project (name),Login ID,SIS ID,Course,Chosen Project,Project Type,Team,Choice 1,Choice 1,Choice 2,Choice 2,Choice 3,Choice 3,Preferred Name,GitHub Username,Personal Email,Timestamp,Note,GitHub Issue,GitHub Issue (name)
  ```
- `Team` is the single column that merges `Team1`, `Team2`, and `Team3` of the
  form responses
- Each `Choice <N>` appears twice: first the file name, then the full URL
- `Chosen Project` is the number of the chosen choice
- `GitHub Issue` and `GitHub Issue (name)` are the last two columns

## Follow the Schema of `chosen_projects.csv`

- The columns are `path,is_group,group_id`
- `group_id` is the `GroupId` of `class_project.csv`

// TODO(gp): Check how `chosen_projects.csv` treats `path` for a project with a
// `#project-<N>-...` anchor, since the current files drop the anchor.

## Keep the Rows Consistent

- The students with the same `Team` have the same values in the project columns
- Keep `GroupId` incremental
- Keep all the empty rows at the end

## Assign Each Project Once

- Do not assign a project to more than one student or team
- Solve a conflict with an assignment that satisfies everyone, moving as few
  people as possible

## Preserve the File Format

- Use the `csv` module of Python and not `csv.DictReader`, since the header has
  repeated column names (e.g., `Choice 1`)
- Preserve the line terminator and the quoting of the original file
- Check that reading and writing the file without changes gives identical bytes

# GitHub Issues of the Projects

## Name the Issues

- Each project has one issue with the name `<COURSE>_<SEMESTER>_<NAME>`
  - This naming replaces the tag of `.claude/skills/github_issue.rules.md`
    `## Prefix Issue Titles With a Project Tag`
  - `<COURSE>` is `MSML610` or `DATA605`
- Build `<NAME>` from the project
  - **Research idea**: the idea file name without the prefix (`draft.`,
    `in_progress.`) and without `.md`
    - E.g., `draft.Build_an_LLM_Arena.md` gives
      `MSML610_Fall2026_Build_an_LLM_Arena`
  - **Tutorial**: the tool name
    - E.g., `Luigi_Project_Description.md` gives `DATA605_Fall2026_Luigi`
  - **Tutorial with a project number**: append `_Project<N>`
    - E.g., `DoWhy_Project_Description.md#project-3-...` gives
      `MSML610_Fall2026_DoWhy_Project3`

## Match Projects to Issues

- Match each distinct project of the column `Chosen Project (name)` to one issue
- Match by name first
  - Ignore case, prefixes, `.md`, and the suffix `_Project_Description`
- If the name is different, match by team
  - Look for the `GitHub Username` of the team members in the issue body and in
    the issue author
  - Confirm that the issue refers to the same project description or research idea
  - Check the issues whose body matches but whose name does not, since the team
    can use a different title
- If a team has many issues, choose in this order and report the others as
  duplicates
  - The open issue
  - The issue whose name is equal to the expected name
- Accept a closed issue only if it is the single match
- Do not use issues of other semesters

## Fill the Issue Columns

- `GitHub Issue`: the full URL of the issue, e.g.,
  `https://github.com/gpsaggese/gpsaggese.github.io/issues/882`
- `GitHub Issue (name)`: the title of the issue, e.g.,
  `MSML610_Fall2026_How_to_measure_LLM_compliance`
- Leave both cells empty if there is no issue
- Fill all the rows of the same team with the same values
- Take the URL and the title from the downloaded issues, do not type them
