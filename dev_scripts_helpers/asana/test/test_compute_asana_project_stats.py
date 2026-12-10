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


# #############################################################################
# Test_compute_asana_project_stats_py
# #############################################################################


class Test_compute_asana_project_stats_py(hunitest.TestCase):
    """
    Run `compute_asana_project_stats.py` end-to-end, mocking the Asana API.

    The project has:
    - Task `101`: filed by Alice, updated by Bob, closed by Bob
    - Task `102`: filed by Bob, updated by Alice, still open
    - Subtask `201` of task `101`: filed and closed by Bob
    """

    def _get_tasks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Build the tasks of the project and the subtasks of each task.

        :return: parent GID (or `project` for the project) to its tasks
        """
        alice = {"gid": "1", "name": "Alice"}
        bob = {"gid": "2", "name": "Bob"}
        tasks = {
            "project": [
                {
                    "gid": "101",
                    "created_at": "2026-11-03T10:00:00.000Z",
                    "created_by": alice,
                    "completed_at": "2026-12-02T10:00:00.000Z",
                    "completed_by": bob,
                    "num_subtasks": 1,
                },
                {
                    "gid": "102",
                    "created_at": "2026-12-01T10:00:00.000Z",
                    "created_by": bob,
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
        tasks = self._get_tasks()
        stories = self._get_stories()
        parser = dsaccaps._parse()
        with (
            umock.patch("sys.argv", argv),
            umock.patch.dict(os.environ, {"ASANA_ACCESS_TOKEN": "fake_token"}),
            umock.patch.object(
                asana.TasksApi,
                "get_tasks_for_project",
                side_effect=lambda project_gid, opts: tasks["project"],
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

    def helper(self, extra_argv: List[str], expected: str) -> None:
        """
        Run the script and check the report and the saved files.

        :param extra_argv: command-line arguments after the project GID
        :param expected: expected report
        """
        # Prepare inputs.
        dst_dir = os.path.join(self.get_scratch_space(), "stats")
        argv = [
            "compute_asana_project_stats.py",
            "--project_gid",
            "1219347388864440",
            "--dst_dir",
            dst_dir,
        ] + extra_argv
        # Prepare outputs.
        expected_files = [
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
        Test the stats of the top-level tasks of a project.
        """
        # Prepare outputs.
        expected = """
        # filed
        month   2026-11  2026-12  total
        person
        Alice         1        0      1
        Bob           0        1      1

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
        metric  filed  updated  closed
        person
        Alice       1        1       0
        Bob         1        1       1
        """
        # Run test.
        self.helper([], expected)

    def test2(self) -> None:
        """
        Test that `--include_subtasks` also counts the subtasks.
        """
        # Prepare outputs.
        expected = """
        # filed
        month   2026-11  2026-12  total
        person
        Alice         1        0      1
        Bob           1        1      2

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
        metric  filed  updated  closed
        person
        Alice       1        1       0
        Bob         2        1       2
        """
        # Run test.
        self.helper(["--include_subtasks"], expected)
