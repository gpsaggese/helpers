# Asana Tools

- **Goal**: compute activity stats of the people working on an Asana project
- **Input**: the tasks of an Asana project and the stories of each task, read
  through the Asana API
- **Output**: CSV files and a text report in a destination dir
- **Users**: project leads tracking who files, updates, and closes tasks

## Structure of the Dir

- `test/`
  - Unit tests for the scripts; the tests that import the scripts run only when
    the `asana` package is installed

## Description of Files

| File                             | Description                                                              |
| -------------------------------- | ------------------------------------------------------------------------ |
| `compute_asana_project_stats.py` | Count the tasks each person filed, updated, and closed, per month and in total |

# Description of Executables

## `compute_asana_project_stats.py`

### What It Does

- Counts, for each person, the tasks they:
  - **Filed**: created the task (`created_by`)
  - **Updated**: commented on the task or changed it (e.g., assignee, section,
    due date, custom field), except marking it complete
  - **Closed**: marked the task complete (`completed_by`, not the assignee)
- Computes the counts per month (UTC) and over the entire period
  - The total counts distinct tasks, so a task updated in two months counts once
- Writes in `--dst_dir`:
  - `events.csv`: one row per person, month, metric, and task
  - `filed.csv`, `updated.csv`, `closed.csv`: a person x month table each
  - `summary.csv`: a person x metric table for the entire period
  - `report.txt`: all the tables, also printed in the log
- Reads the Asana personal access token from `ASANA_ACCESS_TOKEN`
  - Create a token in Asana under `My settings > Apps > Developer console`
- Calls the Asana API once per task to read its stories
- Uses the functions in `helpers/asana_utils.py`, see
  `docs/work_organization/all.asana_utils.how_to_guide.md`

### Examples

- Compute the stats of the Noesis project:
  ```bash
  > compute_asana_project_stats.py --project_gid 1219347388864440
  ```

- Also count the subtasks, and overwrite the results of a previous run:
  ```bash
  > compute_asana_project_stats.py --project_gid 1219347388864440 \
      --include_subtasks --dst_dir noesis_stats --overwrite
  ```

- Find the GID of a project: it is the number after `/project/` in the URL of
  the project in Asana
