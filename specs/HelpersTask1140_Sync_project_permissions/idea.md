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
- **People**: the table in `permissions.md`, a separate file that starts from the
  Contributors table of `contributors.md`
  - It holds personal emails: store it outside of any Git repo
  - A person is assigned to a project if its `Project` column names it
  - The `Assignee` line of a project is not used to grant access; warn when it
    disagrees with the table
  - A new `Role` column gives one role per person, valid for all their projects;
    empty means `editor`
  - A cell can hold many values separated by commas (e.g., two emails), except
    `GitHub`: one login per person, and more than one is an error
  - A bot (e.g., a Google service account) is a normal user with its own row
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
  - The row lists all my emails and my GitHub login
- If Asana refuses `viewer`, use `commenter`

## Identity

- **GitHub**: grant the one login of the person
- **Drive and Asana**:
  - Any email of the person counts as that person, so do not add a second
    account if one already has access. If several have access, keep them all with
    the role of the table
  - Otherwise grant the personal email, or the school email if there is no
    personal one
- **Asana**: add people from outside the workspace only as guests, never with a
  paid seat
  - If the script cannot tell that a guest is free, send nothing and report a
    failure
- **Bots**: if a bot has no account in a service (e.g., Asana), report it and go
  on. Never invite it to Asana

# Interface

```bash
> set_perms.py --project <NAME> --action {list,update,set} \
    [--contributors_file <FILE>] [--permissions_file <FILE>] \
    [--input_file <BACKUP>] [--dry_run] [--no_confirm]
```

- `--contributors_file`: the project links, default `research/contributors.md`
- `--permissions_file`: the table of people, default
  `~/.set_perms/permissions.md`
- `--input_file`: required by `set`
- `--dry_run`: print the changes of `update` or `set` without applying them
- `--no_confirm`: skip every confirmation, but never the backup or the aborts in
  [Safety and Errors](#safety-and-errors)

## `list`

- Print the current emails and roles of each Drive folder and of the Asana board
- Print that the GitHub project cannot be listed

## `update`

- Make the access equal to the table
  - Save a backup
  - Compute the changes: add, change role, remove
  - Print them and, if there are removals, ask for confirmation
    - For GitHub, ask every time a login gets `NONE`, since it can be a removal
    - A lower role needs no confirmation: print the old and the new role
  - Apply them
- **Removal rule**: remove every direct member who is not assigned to the
  project, including accounts not in the table
  - A bot with no row is removed too, and the printed changes mark it as a bot
  - Never remove the `owner`, a person with role `admin`, or the account that
    owns the Drive folder or the Asana board
- Running it twice in a row makes no changes to Drive and Asana the second time

## `set`

- Overwrite the Drive and Asana access with the content of a backup file
  - Save a backup of the current access first
  - Print the changes and, if there are removals, ask for confirmation
  - Never remove the `owner`, or the account that owns the Drive folder or the
    Asana board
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
- It holds personal emails: store it outside of any Git repo, in
  `~/.set_perms/backups/`

# Safety and Errors

- Abort before any change if:
  - No person is assigned to the project (e.g., `Class projects`), since this
    would remove everyone (only for `update`)
  - The table has no `owner` row
  - A `GitHub` cell has more than one login: name the row
  - A `Role` or `Project` value is unknown
  - A Drive folder of the project is a parent of the folders of other projects
  - Another project lists the same folder, GitHub project, or board
  - The backup does not match the project (only for `set`)
- Report, but do not change:
  - Drive permissions of type `anyone`, `domain`, or `group`
  - Drive permissions inherited from a parent folder
    - If the inherited role is higher than the role in the table, report the
      person. It is not a failure or a change
  - Asana access that comes from a team or the workspace
- If one change fails (e.g., no Google account for an email), continue with the
  others, list the failures at the end, and exit with an error

# Implementation Notes

- Location: `dev_scripts_helpers/project_perms/set_perms.py`
- Reuse:
  - `helpers/hgoogle_drive_api.py` for Google login (`--google_auth oauth` with
    my account). Another person can own a folder, and then I am only an editor
    who can share it
  - `helpers/asana_utils.py` conventions (`ASANA_ACCESS_TOKEN`)
  - `invite_gh_contributors.py` for the GitHub token (it needs the `project`
    scope)
- Tests use fake service clients, and a `contributors.md` and a `permissions.md`
  with made-up people

# Acceptance Criteria

- `update --dry_run` makes no write calls
- The `owner` is never changed, by any action
- `update` followed by `set` with its backup restores Drive and Asana
- The abort conditions above are covered by tests

# TODOs Before the First Real Run

- [ ] Move the Contributors table out of `contributors.md` into
      `~/.set_perms/permissions.md`
  - `helpers` and `gpsaggese.github.io` are both public, so the emails go in a
    private place. The project links stay in `contributors.md`
- [ ] Add the `Role` column and the `owner` row
- [ ] Keep one login in the `GitHub` cell that has two, otherwise every `update`
      and `set` aborts
- [ ] Add a row for the bot in the `Bot` section of `contributors.md`, otherwise
      `update` removes it
- [ ] Add to the table the assignees missing from it (two assignees in CAASL),
      otherwise `update` removes them
- [ ] Remove the `Research projects` parent folder from the `Google drive` entry
      of `Racket sports`

# To Verify Before the Design

- Whether the output of `updateProjectV2Collaborators` returns all the current
  collaborators (test on a throwaway board); if so, GitHub can be listed
- Whether Asana accepts `viewer`, which levels a guest can have, and whether a
  pending guest is in the member list (test on a throwaway board)
- Whether the Asana workspace is an organization, where guests are free, or a
  plain workspace, where they can use a paid seat
- How the Drive API marks inherited permissions for folders in My Drive, and what
  it does with a direct role that is not higher than the inherited one (read-only
  call)
