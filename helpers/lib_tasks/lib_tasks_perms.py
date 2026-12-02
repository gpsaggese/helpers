"""
Import as:

import helpers.lib_tasks.lib_tasks_perms as hlitaper
"""

import logging
import os

from invoke import task

# We want to minimize the dependencies from non-standard Python packages since
# this code needs to run with minimal dependencies and without Docker.
import helpers.hserver as hserver
import helpers.lib_tasks.lib_tasks_utils as hlitauti

_LOG = logging.getLogger(__name__)

# #############################################################################
# Fix permission
# #############################################################################


@task
def fix_perms(  # type: ignore
    ctx, dir_name=".", action="all", fix=True, abort_on_error=True
):
    """
    Fix the permissions of the files in a dir.

    The fixes were needed only on the shared servers, which are not supported
    anymore, so this task does nothing on a developer machine.

    :param dir_name: dir to fix
    :param action: kept for backward compatibility
    :param fix: kept for backward compatibility
    :param abort_on_error: kept for backward compatibility
    """
    _ = ctx, dir_name, action, fix, abort_on_error
    hlitauti.report_task()
    if hserver.is_external_dev():
        # Nothing to do.
        pass
    else:
        raise ValueError(f"Invalid machine {os.uname()[1]}")
