# Goal

- Keep the logins of the team members aligned across the services that each
  project of `research/contributors.md` (repo `gpsaggese/gpsaggese.github.io`)
  uses:
  - Google Drive folders
  - GitHub project (Projects v2 board)
  - Asana board
- A script `set_perms.py` reads who should have access and applies it to the
  three services

# Scope

- In scope
  - Direct access to the Drive folders, the GitHub project, and the Asana board
    of one project per run
- Out of scope
  - GitHub repo collaborators (see `invite_gh_contributors.py`)
  - Single Google Docs and Sheets listed in a project
  - GitHub and Asana teams, Slack, mailing lists

# Source of Truth

- **Resources**: the H3 section of the project in `contributors.md`
  - `Google drive`: apply to all the folders listed
  - `GitHub project`: e.g., `https://github.com/users/gpsaggese/projects/2`
    (ignore a `/views/<N>` suffix)
  - `Asana board`: the project ID is the number after `/project/`
  - Skip and report an empty entry
- **People**: the Contributors table
  - A person is assigned to a project if its `Project` column names it
  - The `Assignee` line of a project is not used to grant access; warn when it
    disagrees with the table
  - A new `Role` column gives one role per person, valid for all their projects;
    empty means `editor`
  - A cell can hold many values separated by commas (e.g., two GitHub logins)
- **Project names**: match case-insensitively the full H3 title, the part before
  `(`, or the part inside `()`
  - E.g., `CAASL` matches `CAASL (Causal Analysis of Agent Skill and Luck)`
  - Abort if zero or many sections match

## Roles

| Role     | Drive    | GitHub project | Asana    |
| -------- | -------- | -------------- | -------- |
| `viewer` | `reader` | `READER`       | `viewer` |
| `editor` | `writer` | `WRITER`       | `editor` |
| `admin`  | `writer` | `ADMIN`        | `admin`  |
| `owner`  | -        | -              | -        |

- `owner` is me: the script never adds, changes, or removes this row
  - The row lists all my emails and GitHub logins

## Identity

- **GitHub**: grant all the logins of the person
- **Drive and Asana**:
  - Any email of the person counts as that person, so do not add a second
    account if one already has access
  - Otherwise grant the personal email, or the school email if there is no
    personal one

# Interface

```bash
> set_perms.py --project <NAME> --action {list,update,set} \
    [--contributors_file <FILE>] [--input_file <BACKUP>] [--dry_run]
```

- `--contributors_file`: default `research/contributors.md`
- `--input_file`: required by `set`
- `--dry_run`: print the changes of `update` or `set` without applying them

## `list`

- Print the current emails and roles of each Drive folder and of the Asana board
- Print that the GitHub project cannot be listed

## `update`

- Make the access equal to the table
  - Save a backup
  - Compute the changes: add, change role, remove
  - Print them and, if there are removals, ask for confirmation
  - Apply them
- **Removal rule**: remove every direct member who is not assigned to the
  project, including accounts not in the table
  - Never remove the `owner`, or a person with role `admin`
- Running it twice in a row makes no changes the second time

## `set`

- Overwrite the Drive and Asana access with the content of a backup file
  - Never remove the `owner`
- GitHub is not restored, since the backup cannot contain it

# GitHub Limitation

- The API can change the collaborators of a Projects v2 board
  (`updateProjectV2Collaborators`) but `ProjectV2` has no field to list them
- So the GitHub sync is write-only
  - Grant the role to every assigned person
  - Set role `NONE` for every other login in the table, except `admin` and
    `owner`
  - Accounts not in the table cannot be found, so they keep their access
  - Each run sends all the roles again, and `--dry_run` shows the roles to send,
    not the differences

# Backup

- One JSON file per run, with the project, the timestamp, and, for each resource,
  the direct members (email and role)
- It holds personal emails: store it outside of any Git repo, by default in
  `~/.set_perms/backups/`

# Safety and Errors

- Abort before any change if:
  - No person is assigned to the project (e.g., `Class projects`), since this
    would remove everyone
  - The table has no `owner` row
  - A Drive folder of the project is a parent of the folders of other projects
- Report, but do not change:
  - Drive permissions of type `anyone`, `domain`, or `group`
  - Drive permissions inherited from a parent folder
  - Asana access that comes from a team or the workspace
- If one change fails (e.g., no Google account for an email), continue with the
  others, list the failures at the end, and exit with an error

# Implementation Notes

- Location: `dev_scripts_helpers/project_perms/set_perms.py`
- Reuse:
  - `helpers/hgoogle_drive_api.py` for Google login (`--google_auth oauth` as the
    owner of the folders)
  - `helpers/asana_utils.py` conventions (`ASANA_ACCESS_TOKEN`)
  - `invite_gh_contributors.py` for the GitHub token (it needs the `project`
    scope)
- Tests use fake service clients and a `contributors.md` with made-up people

# Acceptance Criteria

- `update --dry_run` makes no write calls
- The `owner` is never changed, by any action
- `update` followed by `set` with its backup restores Drive and Asana
- The abort conditions above are covered by tests

# TODOs Before the First Real Run

- [ ] Move the Contributors table out of `contributors.md` into its own file
  - `helpers` and `gpsaggese.github.io` are both public, so put the emails in a
    private place
  - Update `--contributors_file` and the format here accordingly
- [ ] Add the `Role` column and the `owner` row
- [ ] Add to the table the assignees missing from it (`riyaapuri`, `stupatel17`
      in CAASL), otherwise `update` removes them
- [ ] Remove the `Research projects` parent folder from the `Google drive` entry
      of `Racket sports`

# To Verify During Implementation

- Whether the output of `updateProjectV2Collaborators` returns all the current
  collaborators (test on a throwaway board); if so, GitHub can be listed
- Which Asana access levels the API accepts, and whether it can invite a guest
  by email
- How the Drive API marks inherited permissions for folders in My Drive
