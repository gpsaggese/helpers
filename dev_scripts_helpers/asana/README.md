# Asana Tools

- **Goal**: compute activity stats of the people working on an Asana project
- **Input**: the tasks of an Asana project and the stories of each task, read
  through the Asana API
- **Output**: CSV files and a text report in a destination dir
- **Users**: project leads tracking who files, gets, updates, and closes tasks

## Structure of the Dir

- `test/`
  - Unit tests for the scripts; the tests that import the scripts run only when
    the `asana` package is installed

## Description of Files

| File                             | Description                                                              |
| -------------------------------- | ------------------------------------------------------------------------ |
| `compute_asana_project_stats.py` | Count the tasks each person filed, was assigned, updated, and closed, per month and in total |

# Description of Executables

## `compute_asana_project_stats.py`

### What It Does

- Counts, for each person, the tasks they:
  - **Filed**: created the task (`created_by`)
  - **Assigned**: got the task assigned, by anyone, including at creation
    - A task reassigned to someone else still counts for the person in the month
      they got it
  - **Updated**: commented on the task or changed it (e.g., assignee, section,
    due date, custom field)
    - Marking the task complete is not an update, since it counts as closed
    - The changes of the creator in the 5 minutes after filing the task (e.g.,
      adding it to the project, assigning it) are part of filing it
  - **Closed**: marked the task complete (`completed_by`, not the assignee)
- Computes the counts per month (UTC) and over the entire period
  - The total counts distinct tasks, so a task updated in two months counts once
- Writes in `--dst_dir`:
  - `events.csv`: one row per person, month, metric, and task
  - `filed.csv`, `assigned.csv`, `updated.csv`, `closed.csv`: a person x month
    table each
  - `summary.csv`: a person x metric table for the entire period
  - `report.txt`: all the tables, also printed in the log
- Reads the Asana personal access token from `ASANA_ACCESS_TOKEN`
  - See `## Extract Asana Access Token` in
    `docs/work_organization/all.asana_utils.how_to_guide.md`
- Calls the Asana API once per task to read its stories
- Uses the functions in `helpers/asana_utils.py`, see
  `docs/work_organization/all.asana_utils.how_to_guide.md`

### Examples

- Compute the stats of the Noesis project, from its name (ignoring the case):
  ```bash
  > compute_asana_project_stats.py --project_name Noesis
  ```

- Compute the stats of a project from its GID, the number after `/project/` in
  the URL of the project in Asana:
  ```bash
  > compute_asana_project_stats.py --project_gid 1219347388864440
  ```

- Also count the subtasks, and overwrite the results of a previous run:
  ```bash
  > compute_asana_project_stats.py --project_name Noesis \
      --include_subtasks --dst_dir noesis_stats --overwrite
  ```

- `--project_name` searches the projects of all your workspaces, and fails if no
  project or more than one project has the name
