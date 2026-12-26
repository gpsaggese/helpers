import logging
import os
import unittest.mock as umock
from typing import Any, Dict, List

import pytest

# Skip this test suite if the Asana SDK is not installed.
asana = pytest.importorskip("asana")

import helpers.hio as hio
import helpers.hunit_test as hunitest

import dev_scripts_helpers.asana.compute_asana_project_stats as dsaccaps

_LOG = logging.getLogger(__name__)

_PROJECT_GID = "1219347388864440"


# #############################################################################
# Test_compute_asana_project_stats_py
# #############################################################################


class Test_compute_asana_project_stats_py(hunitest.TestCase):
    """
    Run `compute_asana_project_stats.py` end-to-end, mocking the Asana API.

    The workspace has the projects `Noesis` and `Other`. `Noesis` has:
    - Task `101`: filed by Alice and assigned to Bob while filing, updated by
      Bob, closed by Bob
    - Task `102`: filed by Bob, updated by Alice, still open and unassigned
    - Subtask `201` of task `101`: filed, assigned without an `assigned`
      story, and closed by Bob
    """

    def _get_tasks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Build the tasks of the project and the subtasks of each task.

        :return: project or parent task GID to its tasks
        """
        alice = {"gid": "1", "name": "Alice"}
        bob = {"gid": "2", "name": "Bob"}
        tasks = {
            _PROJECT_GID: [
                {
                    "gid": "101",
                    "created_at": "2026-11-03T10:00:00.000Z",
                    "created_by": alice,
                    "assignee": bob,
                    "completed_at": "2026-12-02T10:00:00.000Z",
                    "completed_by": bob,
                    "num_subtasks": 1,
                },
                {
                    "gid": "102",
                    "created_at": "2026-12-01T10:00:00.000Z",
                    "created_by": bob,
                    "assignee": None,
                    "completed_at": None,
                    "completed_by": None,
                    "num_subtasks": 0,
                },
            ],
            "101": [
                {
                    "gid": "201",
                    "created_at": "2026-11-05T10:00:00.000Z",
                    "created_by": bob,
                    "assignee": bob,
                    "completed_at": "2026-11-06T10:00:00.000Z",
                    "completed_by": bob,
                    "num_subtasks": 0,
                },
            ],
        }
        return tasks

    def _get_stories(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Build the stories of each task.

        :return: task GID to its stories
        """
        alice = {"gid": "1", "name": "Alice"}
        bob = {"gid": "2", "name": "Bob"}
        stories = {
            "101": [
                {
                    "created_at": "2026-11-03T10:01:00.000Z",
                    "created_by": alice,
                    "resource_subtype": "assigned",
                    "assignee": bob,
                },
                {
                    "created_at": "2026-11-20T10:00:00.000Z",
                    "created_by": bob,
                    "resource_subtype": "comment_added",
                },
            ],
            "102": [
                {
                    "created_at": "2026-12-05T10:00:00.000Z",
                    "created_by": alice,
                    "resource_subtype": "comment_added",
                },
            ],
            "201": [],
        }
        return stories

    def _run_main(self, argv: List[str]) -> None:
        """
        Run `_main()` with a mocked `sys.argv` and a mocked Asana API.

        :param argv: command-line arguments
        """
        workspaces = [{"gid": "1208279338421005", "name": "GP"}]
        projects = [
            {"gid": _PROJECT_GID, "name": "Noesis"},
            {"gid": "999", "name": "Other"},
        ]
        tasks = self._get_tasks()
        stories = self._get_stories()
        parser = dsaccaps._parse()
        with (
            umock.patch("sys.argv", argv),
            umock.patch.dict(os.environ, {"ASANA_ACCESS_TOKEN": "fake_token"}),
            umock.patch.object(
                asana.WorkspacesApi, "get_workspaces", return_value=workspaces
            ),
            umock.patch.object(
                asana.ProjectsApi,
                "get_projects_for_workspace",
                return_value=projects,
            ),
            umock.patch.object(
                asana.TasksApi,
                "get_tasks_for_project",
                side_effect=lambda project_gid, opts: tasks[project_gid],
            ),
            umock.patch.object(
                asana.TasksApi,
                "get_subtasks_for_task",
                side_effect=lambda task_gid, opts: tasks[task_gid],
            ),
            umock.patch.object(
                asana.StoriesApi,
                "get_stories_for_task",
                side_effect=lambda task_gid, opts: stories[task_gid],
            ),
        ):
            dsaccaps._main(parser)

    def helper(self, project_argv: List[str], expected: str) -> None:
        """
        Run the script and check the report and the saved files.

        :param project_argv: command-line arguments selecting the project
            and the subtasks
        :param expected: expected report
        """
        # Prepare inputs.
        dst_dir = os.path.join(self.get_scratch_space(), "stats")
        argv = ["compute_asana_project_stats.py", "--dst_dir", dst_dir]
        argv += project_argv
        # Prepare outputs.
        expected_files = [
            "assigned.csv",
            "closed.csv",
            "events.csv",
            "filed.csv",
            "report.txt",
            "summary.csv",
            "updated.csv",
        ]
        # Run test.
        self._run_main(argv)
        # Check outputs.
        actual = hio.from_file(os.path.join(dst_dir, "report.txt"))
        self.assert_equal(actual, expected, dedent=True, fuzzy_match=True)
        self.assertEqual(sorted(os.listdir(dst_dir)), expected_files)

    def test1(self) -> None:
        """
        Test the stats of the top-level tasks of a project, from its GID.
        """
        # Prepare inputs.
        project_argv = ["--project_gid", _PROJECT_GID]
        # Prepare outputs.
        expected = """
        # filed
        month   2026-11  2026-12  total
        person
        Alice         1        0      1
        Bob           0        1      1

        # assigned
        month   2026-11  total
        person
        Bob           1      1

        # updated
        month   2026-11  2026-12  total
        person
        Alice         0        1      1
        Bob           1        0      1

        # closed
        month   2026-12  total
        person
        Bob           1      1

        # summary
        metric  filed  assigned  updated  closed
        person
        Alice       1         0        1       0
        Bob         1         1        1       1
        """
        # Run test.
        self.helper(project_argv, expected)

    def test2(self) -> None:
        """
        Test that `--include_subtasks` also counts the subtasks.
        """
        # Prepare inputs.
        project_argv = ["--project_gid", _PROJECT_GID, "--include_subtasks"]
        # Prepare outputs.
        expected = """
        # filed
        month   2026-11  2026-12  total
        person
        Alice         1        0      1
        Bob           1        1      2

        # assigned
        month   2026-11  total
        person
        Bob           2      2

        # updated
        month   2026-11  2026-12  total
        person
        Alice         0        1      1
        Bob           1        0      1

        # closed
        month   2026-11  2026-12  total
        person
        Bob           1        1      2

        # summary
        metric  filed  assigned  updated  closed
        person
        Alice       1         0        1       0
        Bob         2         2        1       2
        """
        # Run test.
        self.helper(project_argv, expected)

    def test3(self) -> None:
        """
        Test selecting the project from its name, ignoring the case.
        """
        # Prepare inputs.
        project_argv = ["--project_name", "noesis"]
        # Prepare outputs.
        expected = """
        # filed
        month   2026-11  2026-12  total
        person
        Alice         1        0      1
        Bob           0        1      1

        # assigned
        month   2026-11  total
        person
        Bob           1      1

        # updated
        month   2026-11  2026-12  total
        person
        Alice         0        1      1
        Bob           1        0      1

        # closed
        month   2026-12  total
        person
        Bob           1      1

        # summary
        metric  filed  assigned  updated  closed
        person
        Alice       1         0        1       0
        Bob         1         1        1       1
        """
        # Run test.
        self.helper(project_argv, expected)
