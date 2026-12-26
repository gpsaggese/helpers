import logging
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import pytest

# Skip this test suite if the Asana SDK is not installed.
pytest.importorskip("asana")

import helpers.asana_utils as hasautil
import helpers.hunit_test as hunitest

_LOG = logging.getLogger(__name__)

_ALICE = {"gid": "1", "name": "Alice"}
_BOB = {"gid": "2", "name": "Bob"}
_CAROL = {"gid": "3", "name": "Carol"}


def _get_task(
    task_gid: str,
    created_at: str,
    created_by: Dict[str, str],
    assignee: Optional[Dict[str, str]],
    *,
    completed_at: Optional[str] = None,
    completed_by: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Build a task, as returned by the Asana API.

    :param task_gid: GID of the task
    :param created_at: creation timestamp
    :param created_by: creator of the task
    :param assignee: current assignee, or `None` for no assignee
    :param completed_at: completion timestamp, or `None` if open
    :param completed_by: who completed the task, or `None` if open
    :return: task
    """
    task = {
        "gid": task_gid,
        "created_at": created_at,
        "created_by": created_by,
        "assignee": assignee,
        "completed_at": completed_at,
        "completed_by": completed_by,
    }
    return task


def _get_story(
    created_at: str,
    created_by: Optional[Dict[str, str]],
    resource_subtype: str,
    *,
    assignee: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Build a story of a task, as returned by the Asana API.

    :param created_at: timestamp of the story
    :param created_by: author of the story, or `None` for no author
    :param resource_subtype: kind of story (e.g., `comment_added`)
    :param assignee: new assignee for an `assigned` story
    :return: story
    """
    story = {
        "created_at": created_at,
        "created_by": created_by,
        "resource_subtype": resource_subtype,
    }
    if assignee is not None:
        story["assignee"] = assignee
    return story


def _get_project_data() -> Tuple[
    List[Dict[str, Any]], Dict[str, List[Dict[str, Any]]]
]:
    """
    Build the tasks and stories of a project, as returned by the Asana API.

    - Task `101`: filed by Alice and assigned to Bob while filing, updated by
      Alice and Bob, closed by Bob
    - Task `102`: filed by Bob and assigned to Alice while filing, updated by
      Alice, reassigned to Carol, still open
    - Task `103`: filed by Alice, assigned to Alice without an `assigned`
      story, updated in two months, closed by Alice

    :return: tasks and task GID to stories
    """
    tasks = [
        _get_task(
            "101",
            "2026-11-03T10:00:00.000Z",
            _ALICE,
            _BOB,
            completed_at="2026-12-02T10:00:00.000Z",
            completed_by=_BOB,
        ),
        _get_task("102", "2026-12-01T10:00:00.000Z", _BOB, _CAROL),
        _get_task(
            "103",
            "2026-11-10T10:00:00.000Z",
            _ALICE,
            _ALICE,
            completed_at="2026-11-15T10:00:00.000Z",
            completed_by=_ALICE,
        ),
    ]
    stories_by_task = {
        "101": [
            # Setting up the task while filing it is not an update.
            _get_story("2026-11-03T10:01:00.000Z", _ALICE, "added_to_project"),
            _get_story(
                "2026-11-03T10:01:00.000Z", _ALICE, "assigned", assignee=_BOB
            ),
            _get_story("2026-11-03T11:00:00.000Z", _ALICE, "comment_added"),
            _get_story("2026-11-20T10:00:00.000Z", _BOB, "comment_added"),
            # A second update by Bob in the same month is the same event.
            _get_story("2026-11-25T10:00:00.000Z", _BOB, "comment_added"),
            # Closing the task is not an update.
            _get_story("2026-12-02T10:00:00.000Z", _BOB, "marked_complete"),
            # A story without an author (e.g., from a rule) is skipped.
            _get_story("2026-12-02T10:01:00.000Z", None, "section_changed"),
        ],
        "102": [
            _get_story(
                "2026-12-01T10:02:00.000Z", _BOB, "assigned", assignee=_ALICE
            ),
            _get_story("2026-12-05T10:00:00.000Z", _ALICE, "section_changed"),
            _get_story("2026-12-06T10:00:00.000Z", _ALICE, "comment_added"),
            _get_story(
                "2026-12-07T10:00:00.000Z", _ALICE, "assigned", assignee=_CAROL
            ),
        ],
        "103": [
            _get_story("2026-11-12T10:00:00.000Z", _ALICE, "comment_added"),
            _get_story("2026-12-01T10:00:00.000Z", _ALICE, "comment_added"),
        ],
    }
    return tasks, stories_by_task


def _get_project_events() -> pd.DataFrame:
    """
    Build the events of the project in `_get_project_data()`.

    :return: events
    """
    tasks, stories_by_task = _get_project_data()
    events = hasautil.build_project_events(tasks, stories_by_task)
    return events


# #############################################################################
# Test_build_project_events
# #############################################################################


class Test_build_project_events(hunitest.TestCase):
    """
    Test building the events of people acting on the tasks of a project.
    """

    def test1(self) -> None:
        """
        Test filed, assigned, updated, and closed events, without duplicates.
        """
        # Prepare inputs.
        tasks, stories_by_task = _get_project_data()
        # Prepare outputs.
        expected = """
           person    month    metric task_gid
        0   Alice  2026-11     filed      101
        1     Bob  2026-12    closed      101
        2     Bob  2026-11  assigned      101
        3   Alice  2026-11   updated      101
        4     Bob  2026-11   updated      101
        5     Bob  2026-12     filed      102
        6   Alice  2026-12  assigned      102
        7   Alice  2026-12   updated      102
        8   Carol  2026-12  assigned      102
        9   Alice  2026-11     filed      103
        10  Alice  2026-11    closed      103
        11  Alice  2026-11   updated      103
        12  Alice  2026-12   updated      103
        13  Alice  2026-11  assigned      103
        """
        # Run test.
        events = hasautil.build_project_events(tasks, stories_by_task)
        # Check outputs.
        actual = events.to_string()
        self.assert_equal(actual, expected, dedent=True, fuzzy_match=True)

    def test2(self) -> None:
        """
        Test that a project without tasks has no events.
        """
        # Prepare inputs.
        tasks: List[Dict[str, Any]] = []
        stories_by_task: Dict[str, List[Dict[str, Any]]] = {}
        # Prepare outputs.
        expected = ["person", "month", "metric", "task_gid"]
        # Run test.
        events = hasautil.build_project_events(tasks, stories_by_task)
        # Check outputs.
        self.assertEqual(len(events), 0)
        self.assertEqual(events.columns.tolist(), expected)

    def test3(self) -> None:
        """
        Test that only the creator's stories right after filing are skipped.
        """
        # Prepare inputs.
        tasks = [_get_task("101", "2026-11-03T10:00:00.000Z", _ALICE, None)]
        stories_by_task = {
            "101": [
                # Bob's story during the filing window is an update.
                _get_story("2026-11-03T10:01:00.000Z", _BOB, "comment_added"),
                # Alice's story after the filing window is an update.
                _get_story("2026-11-03T10:06:00.000Z", _ALICE, "comment_added"),
            ]
        }
        # Prepare outputs.
        expected = """
          person    month   metric task_gid
        0  Alice  2026-11    filed      101
        1    Bob  2026-11  updated      101
        2  Alice  2026-11  updated      101
        """
        # Run test.
        events = hasautil.build_project_events(tasks, stories_by_task)
        # Check outputs.
        actual = events.to_string()
        self.assert_equal(actual, expected, dedent=True, fuzzy_match=True)


# #############################################################################
# Test_compute_person_month_stats
# #############################################################################


class Test_compute_person_month_stats(hunitest.TestCase):
    """
    Test counting the tasks of a metric per person and month.
    """

    def helper(self, metric: str, expected: str) -> None:
        """
        Compute the stats of a metric for the test project and check them.

        :param metric: metric to compute
        :param expected: expected stats as a string
        """
        # Prepare inputs.
        events = _get_project_events()
        # Run test.
        stats = hasautil.compute_person_month_stats(events, metric)
        # Check outputs.
        actual = stats.to_string()
        self.assert_equal(actual, expected, dedent=True, fuzzy_match=True)

    def test1(self) -> None:
        """
        Test the filed tasks per person and month.
        """
        # Prepare outputs.
        expected = """
        month   2026-11  2026-12  total
        person
        Alice         2        0      2
        Bob           0        1      1
        """
        # Run test.
        self.helper("filed", expected)

    def test2(self) -> None:
        """
        Test the assigned tasks, including a reassigned task.
        """
        # Prepare outputs.
        expected = """
        month   2026-11  2026-12  total
        person
        Alice         1        1      2
        Bob           1        0      1
        Carol         0        1      1
        """
        # Run test.
        self.helper("assigned", expected)

    def test3(self) -> None:
        """
        Test that the total counts a task updated in two months once.
        """
        # Prepare outputs.
        expected = """
        month   2026-11  2026-12  total
        person
        Alice         2        2      3
        Bob           1        0      1
        """
        # Run test.
        self.helper("updated", expected)

    def test4(self) -> None:
        """
        Test the closed tasks per person and month.
        """
        # Prepare outputs.
        expected = """
        month   2026-11  2026-12  total
        person
        Alice         1        0      1
        Bob           0        1      1
        """
        # Run test.
        self.helper("closed", expected)

    def test5(self) -> None:
        """
        Test that a metric without events has no rows.
        """
        # Prepare inputs.
        events = _get_project_events()
        events = events[events["metric"] != "closed"]
        # Run test.
        stats = hasautil.compute_person_month_stats(events, "closed")
        # Check outputs.
        self.assertEqual(len(stats), 0)


# #############################################################################
# Test_compute_person_stats
# #############################################################################


class Test_compute_person_stats(hunitest.TestCase):
    """
    Test counting the tasks of each metric per person over the entire period.
    """

    def test1(self) -> None:
        """
        Test the filed, assigned, updated, and closed tasks per person.
        """
        # Prepare inputs.
        events = _get_project_events()
        # Prepare outputs.
        expected = """
        metric  filed  assigned  updated  closed
        person
        Alice       2         2        3       1
        Bob         1         1        1       1
        Carol       0         1        0       0
        """
        # Run test.
        stats = hasautil.compute_person_stats(events)
        # Check outputs.
        actual = stats.to_string()
        self.assert_equal(actual, expected, dedent=True, fuzzy_match=True)

    def test2(self) -> None:
        """
        Test that a metric without events is a column of zeros.
        """
        # Prepare inputs.
        events = _get_project_events()
        events = events[events["metric"] == "filed"]
        # Prepare outputs.
        expected = """
        metric  filed  assigned  updated  closed
        person
        Alice       2         0        0       0
        Bob         1         0        0       0
        """
        # Run test.
        stats = hasautil.compute_person_stats(events)
        # Check outputs.
        actual = stats.to_string()
        self.assert_equal(actual, expected, dedent=True, fuzzy_match=True)


# #############################################################################
# Test_find_project_gid
# #############################################################################


class Test_find_project_gid(hunitest.TestCase):
    """
    Test finding the GID of a project from its name.
    """

    def test1(self) -> None:
        """
        Test that the name matches ignoring the case.
        """
        # Prepare inputs.
        projects = [
            {"gid": "11", "name": "Noesis"},
            {"gid": "12", "name": "Noesis Ops"},
        ]
        # Prepare outputs.
        expected = "11"
        # Run test.
        actual = hasautil.find_project_gid(projects, "noesis")
        # Check outputs.
        self.assertEqual(actual, expected)

    def test2(self) -> None:
        """
        Test that a name without projects raises an error.
        """
        # Prepare inputs.
        projects = [{"gid": "12", "name": "Noesis Ops"}]
        # Prepare outputs.
        expected = "Found 0 projects named 'Noesis', instead of 1"
        # Run test.
        with self.assertRaises(AssertionError) as cm:
            hasautil.find_project_gid(projects, "Noesis")
        # Check outputs.
        self.assertIn(expected, str(cm.exception))

    def test3(self) -> None:
        """
        Test that a name with many projects raises an error.
        """
        # Prepare inputs.
        projects = [
            {"gid": "11", "name": "Noesis"},
            {"gid": "13", "name": "NOESIS"},
        ]
        # Prepare outputs.
        expected = "Found 2 projects named 'Noesis', instead of 1"
        # Run test.
        with self.assertRaises(AssertionError) as cm:
            hasautil.find_project_gid(projects, "Noesis")
        # Check outputs.
        self.assertIn(expected, str(cm.exception))
