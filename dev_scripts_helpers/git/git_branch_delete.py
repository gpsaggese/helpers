#!/usr/bin/env python3

r"""
Delete a branch locally, delete it on the remote, and close its PR.

This is the inverse of `git_branch_create.py`.

GitHub can't delete a PR: the PR is closed and stays visible as closed.

The worktree and the tmux session of the branch are not handled here: use
`git_worktree_tmux.py --action delete` for that.

# Usage Example

- Delete the current branch, its remote branch, and close its PR:
> git_branch_delete.py

- Delete a branch by name:
> git_branch_delete.py --branch_name HelpersTask123_Fix_bug

- Show what would be done without doing it:
> git_branch_delete.py --branch_name HelpersTask123_Fix_bug --dry_run

- Delete the local branch and close the PR, but keep the remote branch:
> git_branch_delete.py --keep_remote

Import as:

import dev_scripts_helpers.git.git_branch_delete as dsggibrd
"""

import argparse
import json
import logging
import shlex
from typing import Any, Dict, List, Tuple

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)

# Branches that must never be deleted by this script.
_PROTECTED_BRANCHES = ("master", "main", "HEAD")


# #############################################################################
# Checks
# #############################################################################


def _dassert_deletable_branch_name(branch_name: str) -> None:
    """
    Assert that `branch_name` can be deleted.

    :param branch_name: branch name to check
    """
    hdbg.dassert_ne(branch_name, "", "Branch name cannot be empty")
    hdbg.dassert_not_in(
        branch_name,
        _PROTECTED_BRANCHES,
        "Refusing to delete the protected branch '%s'",
        branch_name,
    )


def _get_branch_worktree(branch_name: str) -> str:
    """
    Return the dir of the worktree where `branch_name` is checked out.

    :param branch_name: branch to look up
    :return: dir of the worktree, or "" if the branch is not checked out
    """
    # `%(worktreepath)` is empty when the branch is not checked out anywhere.
    cmd = (
        "git for-each-ref --format='%(worktreepath)' "
        f"refs/heads/{shlex.quote(branch_name)}"
    )
    _, txt = hsystem.system_to_string(cmd)
    worktree_dir = txt.strip()
    _LOG.debug(hprint.to_str("branch_name worktree_dir"))
    return worktree_dir


def _dassert_not_in_linked_worktree(
    branch_name: str, current_branch: str
) -> None:
    """
    Assert that `branch_name` is not checked out in a linked worktree.

    Git refuses to delete a branch checked out in a worktree, and a linked
    worktree can't switch to `master`, which lives in the main repo.

    :param branch_name: branch to delete
    :param current_branch: branch checked out in the current dir
    """
    if branch_name == current_branch:
        in_worktree = hgit.is_git_worktree()
    else:
        in_worktree = _get_branch_worktree(branch_name) != ""
    hdbg.dassert(
        not in_worktree,
        "Branch '%s' is checked out in a worktree: delete the worktree first "
        "with `git_worktree_tmux.py --branch_name %s --action delete`, then "
        "run this script from the main repo",
        branch_name,
        branch_name,
    )


# #############################################################################
# State of the branch
# #############################################################################


def _get_open_prs(branch_name: str) -> List[Dict[str, Any]]:
    """
    Return the open PRs whose head is `branch_name`.

    :param branch_name: branch to look up the PRs for
    :return: PRs, each with the keys `number`, `url`, and `title`
    """
    cmd = (
        f"gh pr list --head {shlex.quote(branch_name)} --state open "
        "--json number,url,title"
    )
    _, txt = hsystem.system_to_string(cmd)
    prs: List[Dict[str, Any]] = json.loads(txt)
    _LOG.debug(hprint.to_str("branch_name prs"))
    return prs


def _get_commit_counts(branch_name: str, remote_exists: bool) -> Tuple[int, int]:
    """
    Count the commits that deleting the local branch can lose.

    :param branch_name: local branch to inspect
    :param remote_exists: whether `origin/<branch_name>` exists
    :return: number of commits not in `origin/master` and number of commits not
        pushed to `origin/<branch_name>`
    """
    _LOG.debug(hprint.to_str("branch_name remote_exists"))
    quoted_branch = shlex.quote(branch_name)
    quoted_remote_branch = shlex.quote(f"origin/{branch_name}")
    cmd = f"git rev-list --count origin/master..{quoted_branch}"
    _, txt = hsystem.system_to_string(cmd)
    num_ahead = int(txt.strip())
    if remote_exists:
        cmd = f"git rev-list --count {quoted_remote_branch}..{quoted_branch}"
        _, txt = hsystem.system_to_string(cmd)
        num_unpushed = int(txt.strip())
    else:
        # Nothing is pushed.
        num_unpushed = num_ahead
    _LOG.debug(hprint.to_str("branch_name num_ahead num_unpushed"))
    return num_ahead, num_unpushed


def _get_summary(
    branch_name: str,
    local_exists: bool,
    remote_exists: bool,
    num_ahead: int,
    num_unpushed: int,
    open_prs: List[Dict[str, Any]],
    *,
    keep_remote: bool = False,
) -> str:
    """
    Describe what deleting the branch will remove.

    :param branch_name: branch to delete
    :param local_exists: whether the local branch exists
    :param remote_exists: whether `origin/<branch_name>` exists
    :param num_ahead: number of commits not in `origin/master`
    :param num_unpushed: number of commits not pushed to the remote
    :param open_prs: open PRs whose head is the branch
    :param keep_remote: whether the remote branch is kept
    :return: multi-line summary
    """
    _LOG.debug(hprint.to_str("branch_name local_exists remote_exists"))
    lines = [f"Branch '{branch_name}':"]
    if local_exists:
        lines.append(
            f"- local: delete ({num_ahead} commits ahead of origin/master, "
            f"{num_unpushed} not pushed)"
        )
    else:
        lines.append("- local: not found")
    if not remote_exists:
        lines.append("- remote: not found")
    elif keep_remote:
        lines.append("- remote: keep")
    else:
        lines.append("- remote: delete")
    if open_prs:
        for pr in open_prs:
            lines.append(f"- PR: close #{pr['number']} {pr['url']}")
    else:
        lines.append("- PR: no open PR")
    summary = "\n".join(lines)
    return summary


# #############################################################################
# Plan
# #############################################################################


def _get_switch_cmd() -> str:
    """
    Return the command to leave the branch to delete.

    Switch to `master`, or detach at `origin/master` when `master` is checked
    out in another worktree, since Git refuses to check it out twice.

    :return: command to run
    """
    if hgit.is_master_checked_out_elsewhere("."):
        _LOG.warning(
            "`master` is checked out in another worktree: detaching at "
            "`origin/master`"
        )
        cmd = "git checkout --detach origin/master"
    else:
        cmd = "git checkout master"
    return cmd


def _get_delete_plan(
    branch_name: str,
    current_branch: str,
    local_exists: bool,
    remote_exists: bool,
    open_prs: List[Dict[str, Any]],
    switch_cmd: str,
    *,
    keep_remote: bool = False,
) -> List[str]:
    """
    Build the commands that delete the branch, in the order to run them.

    Each step is skipped when its target does not exist, so that a re-run
    finishes a cleanup that failed half-way.

    :param branch_name: branch to delete
    :param current_branch: branch checked out in the current dir
    :param local_exists: whether the local branch exists
    :param remote_exists: whether `origin/<branch_name>` exists
    :param open_prs: open PRs whose head is the branch
    :param switch_cmd: command to leave the branch, used only when the branch
        is checked out
    :param keep_remote: whether to keep the remote branch
    :return: commands to run
    """
    _LOG.debug(
        hprint.to_str(
            "branch_name current_branch local_exists remote_exists keep_remote"
        )
    )
    quoted_branch = shlex.quote(branch_name)
    cmds = []
    # A checked-out branch can't be deleted.
    if branch_name == current_branch:
        cmds.append(switch_cmd)
    # Close the PRs explicitly, instead of relying on GitHub closing them when
    # the remote branch goes away.
    for pr in open_prs:
        cmd = [
            f"gh pr close {pr['number']}",
            f"--comment {shlex.quote('Branch deleted')}",
        ]
        cmds.append(" ".join(cmd))
    if remote_exists and not keep_remote:
        cmds.append(f"git push origin --delete {quoted_branch}")
    if local_exists:
        # The PR may be unmerged: the user already confirmed.
        cmds.append(f"git branch -D {quoted_branch}")
    return cmds


# #############################################################################
# Branch deletion
# #############################################################################


def _delete_branch(
    branch_name: str,
    *,
    keep_remote: bool = False,
    confirm: bool = True,
    abort_if_not_clean: bool = True,
    dry_run: bool = False,
) -> None:
    """
    Delete the local branch, the remote branch, and close the open PR.

    :param branch_name: branch to delete, or "" for the current branch
    :param keep_remote: keep the remote branch
    :param confirm: ask for confirmation before deleting
    :param abort_if_not_clean: abort if the client has uncommitted changes and
        the branch to delete is checked out
    :param dry_run: log the commands without running them
    """
    _LOG.debug(
        hprint.to_str(
            "branch_name keep_remote confirm abort_if_not_clean dry_run"
        )
    )
    current_branch = hgit.get_branch_name()
    if branch_name == "":
        branch_name = current_branch
    _LOG.info("branch_name='%s'", branch_name)
    _dassert_deletable_branch_name(branch_name)
    _dassert_not_in_linked_worktree(branch_name, current_branch)
    if branch_name == current_branch:
        # Switching to `master` needs a clean client.
        hgit.is_client_clean(dir_name=".", abort_if_not_clean=abort_if_not_clean)
    # Collect the state of the branch.
    local_exists = hgit.does_branch_exist(branch_name, mode="git_local")
    # This fetches and prunes, so a branch deleted on the remote is not seen.
    remote_exists = hgit.does_branch_exist(branch_name, mode="git_remote")
    open_prs = _get_open_prs(branch_name)
    if not (local_exists or remote_exists or open_prs):
        _LOG.warning("Nothing to delete for branch '%s'", branch_name)
        return
    num_ahead, num_unpushed = 0, 0
    if local_exists:
        num_ahead, num_unpushed = _get_commit_counts(branch_name, remote_exists)
    summary = _get_summary(
        branch_name,
        local_exists,
        remote_exists,
        num_ahead,
        num_unpushed,
        open_prs,
        keep_remote=keep_remote,
    )
    _LOG.info("%s", summary)
    switch_cmd = _get_switch_cmd() if branch_name == current_branch else ""
    cmds = _get_delete_plan(
        branch_name,
        current_branch,
        local_exists,
        remote_exists,
        open_prs,
        switch_cmd,
        keep_remote=keep_remote,
    )
    if dry_run:
        for cmd in cmds:
            _LOG.warning("Skipping '%s' (dry run)", cmd)
        return
    if confirm:
        hsystem.query_yes_no(f"{summary}\nDelete?", abort_on_no=True)
    for cmd in cmds:
        hsystem.system(cmd, suppress_output=False)


# #############################################################################
# CLI
# #############################################################################


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    parser.add_argument(
        "--branch_name",
        type=str,
        default="",
        help="Name of the branch to delete (default: the current branch)",
    )
    parser.add_argument(
        "--keep_remote",
        action="store_true",
        help="Do not delete the remote branch",
    )
    parser.add_argument(
        "--no_confirm",
        action="store_true",
        help="Do not ask for confirmation before deleting",
    )
    parser.add_argument(
        "--no_abort_if_not_clean",
        action="store_true",
        help="Do not abort if the client has uncommitted changes",
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Log the commands without running them",
    )
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    _delete_branch(
        args.branch_name,
        keep_remote=args.keep_remote,
        confirm=not args.no_confirm,
        abort_if_not_clean=not args.no_abort_if_not_clean,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    _main(_parse())
