#!/usr/bin/env -S uv run

# /// script
# dependencies = ["asana", "pandas", "python-dateutil", "tqdm"]
# ///

"""
Compute how many tasks each person filed, was assigned, updated, and closed in
an Asana project, per month and over the entire period.

- filed: the person created the task
- assigned: the task was assigned to the person, by anyone, including at
  creation
- updated: the person commented on the task or changed it (e.g., assignee,
  section, due date, custom field), except marking it complete and setting it
  up right after filing it
- closed: the person marked the task complete
- See `helpers.asana_utils.build_project_events()` for the details

The script:
- Prints a person x month table for each metric and a summary for the entire
  period
- Saves the tables and the events as CSV files in `--dst_dir`
- Reads the Asana personal access token from `ASANA_ACCESS_TOKEN`

# Usage Example

- Compute the stats of the Noesis project, from its name:
> compute_asana_project_stats.py --project_name Noesis

- Compute the stats of a project from its GID, the number after `/project/` in
  its URL:
> compute_asana_project_stats.py --project_gid 1219347388864440

- Also count the subtasks, and overwrite the results of a previous run:
> compute_asana_project_stats.py --project_name Noesis \
    --include_subtasks --dst_dir noesis_stats --overwrite
"""

import argparse
import logging
import os

import pandas as pd

import helpers.asana_utils as hasautil
import helpers.hdbg as hdbg
import helpers.hio as hio
import helpers.hparser as hparser
import helpers.hselect_input_output as hseinout

_LOG = logging.getLogger(__name__)


# #############################################################################


def _save_stats(events: pd.DataFrame, dst_dir: str) -> str:
    """
    Save the events and the stats in a directory, and build a report.

    :param events: events from `hasautil.build_project_events()`
    :param dst_dir: directory storing the CSV files and the report
    :return: report with a table per metric and a summary
    """
    events.to_csv(os.path.join(dst_dir, "events.csv"), index=False)
    sections = []
    # Add a person x month table for each metric.
    for metric in hasautil.PROJECT_STATS_METRICS:
        stats = hasautil.compute_person_month_stats(events, metric)
        stats.to_csv(os.path.join(dst_dir, f"{metric}.csv"))
        sections.append(f"# {metric}\n{stats.to_string()}")
    # Add the summary for the entire period.
    stats = hasautil.compute_person_stats(events)
    stats.to_csv(os.path.join(dst_dir, "summary.csv"))
    sections.append(f"# summary\n{stats.to_string()}")
    report = "\n\n".join(sections)
    hio.to_file(os.path.join(dst_dir, "report.txt"), report)
    return report


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    project_group = parser.add_mutually_exclusive_group(required=True)
    project_group.add_argument(
        "--project_gid", action="store", help="Asana project GID"
    )
    project_group.add_argument(
        "--project_name",
        action="store",
        help="Asana project name (e.g., `Noesis`), ignoring the case",
    )
    hparser.add_bool_arg(
        parser,
        "include_subtasks",
        help_="Also count the subtasks of the project tasks",
    )
    hseinout.add_dst_dir_arg(
        parser, dst_dir_required=False, dst_dir_default="asana_project_stats"
    )
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    dst_dir = hseinout.parse_dst_dir_arg(args)
    analytics = hasautil.EnhancedAsanaAnalytics()
    if args.project_name:
        project_gid = analytics.get_project_gid(args.project_name)
    else:
        project_gid = args.project_gid
    events = analytics.get_project_events(
        project_gid, include_subtasks=args.include_subtasks
    )
    report = _save_stats(events, dst_dir)
    _LOG.info("Stats:\n%s", report)
    _LOG.info("Saved the stats in '%s'", dst_dir)


if __name__ == "__main__":
    _main(_parse())
