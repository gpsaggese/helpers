import logging
from typing import Any, Dict, List, Tuple

import pandas as pd
import pytest

# Skip this test suite if the Asana SDK is not installed.
pytest.importorskip("asana")

import helpers.asana_utils as hasautil
import helpers.hunit_test as hunitest

_LOG = logging.getLogger(__name__)


def _get_project_data() -> Tuple[
    List[Dict[str, Any]], Dict[str, List[Dict[str, Any]]]
]:
    """
    Build the tasks and stories of a project, as returned by the Asana API.

    - Task `101`: filed by Alice, updated by Alice and Bob, closed by Bob
    - Task `102`: filed by Bob, updated by Alice, still open
    - Task `103`: filed, updated in two months, and closed by Alice

    :return: tasks and task GID to stories
    """
    alice = {"gid": "1", "name": "Alice"}
    bob = {"gid": "2", "name": "Bob"}
    tasks = [
        {
            "gid": "101",
            "created_at": "2026-11-03T10:00:00.000Z",
            "created_by": alice,
            "completed_at": "2026-12-02T10:00:00.000Z",
            "completed_by": bob,
        },
        {
            "gid": "102",
            "created_at": "2026-12-01T10:00:00.000Z",
            "created_by": bob,
            "completed_at": None,
            "completed_by": None,
        },
        {
            "gid": "103",
            "created_at": "2026-11-10T10:00:00.000Z",
            "created_by": alice,
            "completed_at": "2026-11-15T10:00:00.000Z",
            "completed_by": alice,
        },
    ]
    stories_by_task = {
        "101": [
            _get_story("2026-11-03T11:00:00.000Z", alice, "comment_added"),
            _get_story("2026-11-20T10:00:00.000Z", bob, "assigned"),
            # A second update by Bob in the same month is the same event.
            _get_story("2026-11-25T10:00:00.000Z", bob, "comment_added"),
            # Closing the task is not an update.
            _get_story("2026-12-02T10:00:00.000Z", bob, "marked_complete"),
            # A story without an author (e.g., from a rule) is skipped.
            _get_story("2026-12-02T10:01:00.000Z", None, "section_changed"),
        ],
        "102": [
            _get_story("2026-12-05T10:00:00.000Z", alice, "section_changed"),
            _get_story("2026-12-06T10:00:00.000Z", alice, "comment_added"),
        ],
        "103": [
            _get_story("2026-11-12T10:00:00.000Z", alice, "comment_added"),
            _get_story("2026-12-01T10:00:00.000Z", alice, "comment_added"),
        ],
    }
    return tasks, stories_by_task


def _get_story(
    created_at: str, created_by: Any, resource_subtype: str
) -> Dict[str, Any]:
    """
    Build a story of a task, as returned by the Asana API.

    :param created_at: timestamp of the story
    :param created_by: author of the story, or `None` for no author
    :param resource_subtype: kind of story (e.g., `comment_added`)
    :return: story
    """
    story = {
        "created_at": created_at,
        "created_by": created_by,
        "resource_subtype": resource_subtype,
    }
    return story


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
        Test filed, updated, and closed events, without duplicates.
        """
        # Prepare inputs.
        tasks, stories_by_task = _get_project_data()
        # Prepare outputs.
        expected = """
          person    month   metric task_gid
        0  Alice  2026-11    filed      101
        1    Bob  2026-12   closed      101
        2  Alice  2026-11  updated      101
        3    Bob  2026-11  updated      101
        4    Bob  2026-12    filed      102
        5  Alice  2026-12  updated      102
        6  Alice  2026-11    filed      103
        7  Alice  2026-11   closed      103
        8  Alice  2026-11  updated      103
        9  Alice  2026-12  updated      103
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

    def test3(self) -> None:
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

    def test4(self) -> None:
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
        Test the filed, updated, and closed tasks per person.
        """
        # Prepare inputs.
        events = _get_project_events()
        # Prepare outputs.
        expected = """
        metric  filed  updated  closed
        person
        Alice       2        3       1
        Bob         1        1       1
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
        metric  filed  updated  closed
        person
        Alice       2        0       0
        Bob         1        0       0
        """
        # Run test.
        stats = hasautil.compute_person_stats(events)
        # Check outputs.
        actual = stats.to_string()
        self.assert_equal(actual, expected, dedent=True, fuzzy_match=True)
