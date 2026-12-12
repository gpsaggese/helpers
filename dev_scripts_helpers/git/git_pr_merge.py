#!/usr/bin/env python3

r"""
Squash-merge a PR as admin and delete its branch locally and on the remote.

This does what `gh pr merge --squash --admin --delete-branch` does, and it
finishes the local cleanup that `gh` skips when the branch is checked out in a
worktree.

The local branch is deleted only when this is safe:
- the branch is not checked out in a worktree, other than the current dir of
  the main repo, and
- all its commits are pushed to the remote.
Otherwise, the local branch is kept and the reason is logged. A branch checked
out in a worktree is removed with `git_worktree_tmux.py --action delete`, which
also deletes the worktree and the tmux session.

This is the follow-up of `git_branch_create.py`. See `git_branch_delete.py` to
delete a branch without merging it.

# Usage Example

- Merge the PR of the current branch, and delete the branch:
> git_pr_merge.py

- Merge a PR by number:
> git_pr_merge.py --pr_number 1452

- Merge the PR of a branch by name:
> git_pr_merge.py --branch_name HelpersTask123_Fix_bug

- Show what would be done without doing it:
> git_pr_merge.py --dry_run

- Merge without bypassing the branch protection rules:
> git_pr_merge.py --no_admin

- Merge and keep the branch:
> git_pr_merge.py --no_delete_branch

Import as:

import dev_scripts_helpers.git.git_pr_merge as dsggiprm
"""

import argparse
import json
import logging
import re
import shlex
from typing import Any, Dict, List, Tuple

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)


# #############################################################################
# Checks
# #############################################################################


def _dassert_mergeable_pr(pr: Dict[str, Any]) -> None:
    """
    Assert that the PR can be merged and its branch deleted by this script.

    :param pr: PR info with the keys `number`, `state`, `isDraft`,
        `isCrossRepository`, and `headRefName`
    """
    _LOG.debug(hprint.to_str("pr"))
    hdbg.dassert_eq(
        pr["state"],
        "OPEN",
        "PR #%s must be open to be merged",
        pr["number"],
    )
    hdbg.dassert(
        not pr["isDraft"],
        "PR #%s is a draft: run `gh pr ready %s` first",
        pr["number"],
        pr["number"],
    )
    # A fork branch is not `origin/<branch>`, so it can't be deleted from here.
    hdbg.dassert(
        not pr["isCrossRepository"],
        "PR #%s comes from a fork: merge it with `gh pr merge`",
        pr["number"],
    )
    protected_branches = ("master", "main", "HEAD")
    hdbg.dassert_not_in(
        pr["headRefName"],
        protected_branches,
        "Refusing to delete the protected branch '%s'",
        pr["headRefName"],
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


def _is_checked_out_in_worktree(branch_name: str, current_branch: str) -> bool:
    """
    Return whether `branch_name` is checked out where we can't switch it off.

    Git refuses to delete a branch checked out in a worktree, and a linked
    worktree can't switch to `master`, which lives in the main repo. The
    exception is the current dir of the main repo: there we switch to `master`
    and then delete the branch.

    :param branch_name: branch to delete
    :param current_branch: branch checked out in the current dir
    :return: True if the branch can't be deleted from the current dir
    """
    if branch_name == current_branch:
        in_worktree = hgit.is_git_worktree()
    else:
        in_worktree = _get_branch_worktree(branch_name) != ""
    _LOG.debug("return=%s", in_worktree)
    return in_worktree


# #############################################################################
# State of the PR
# #############################################################################


def _get_pr(selector: str) -> Dict[str, Any]:
    """
    Return the info of a PR.

    :param selector: PR number, URL, or head branch name
    :return: PR info
        ```
        {'number': 1452, 'url': 'https://github.com/org/repo/pull/1452',
         'title': 'HelpersTask123_Fix_bug', 'state': 'OPEN', 'isDraft': False,
         'isCrossRepository': False, 'headRefName': 'HelpersTask123_Fix_bug',
         'baseRefName': 'master'}
        ```
    """
    _LOG.debug(hprint.to_str("selector"))
    fields = (
        "number,url,title,state,isDraft,isCrossRepository,headRefName,"
        "baseRefName"
    )
    cmd = f"gh pr view {shlex.quote(selector)} --json {fields}"
    _, txt = hsystem.system_to_string(cmd)
    # `gh` can print hints on stderr, which `hsystem` merges into the output:
    # parse from the line that starts the JSON object.
    match = re.search(r"^\{", txt, flags=re.MULTILINE)
    match = hdbg.dassert_re_match(
        match, "No JSON object in the output of `gh`:\n%s", txt
    )
    pr: Dict[str, Any] = json.loads(txt[match.start() :])
    _LOG.debug(hprint.to_str("pr"))
    return pr


def _get_num_unpushed(branch_name: str) -> int:
    """
    Count the commits of the local branch that are not on the remote branch.

    :param branch_name: local branch to inspect, whose `origin/<branch_name>`
        exists
    :return: number of commits not pushed to `origin/<branch_name>`
    """
    _LOG.debug(hprint.to_str("branch_name"))
    quoted_branch = shlex.quote(branch_name)
    quoted_remote_branch = shlex.quote(f"origin/{branch_name}")
    cmd = f"git rev-list --count {quoted_remote_branch}..{quoted_branch}"
    _, txt = hsystem.system_to_string(cmd)
    num_unpushed = int(txt.strip())
    _LOG.debug("return=%s", num_unpushed)
    return num_unpushed


def _get_local_branch_action(
    branch_name: str,
    current_branch: str,
    local_exists: bool,
    *,
    delete_branch: bool,
) -> Tuple[bool, str]:
    """
    Decide whether the local branch can be deleted after the merge.

    :param branch_name: head branch of the PR
    :param current_branch: branch checked out in the current dir
    :param local_exists: whether the local branch exists
    :param delete_branch: whether the user asked to delete the branch
    :return: whether to delete the local branch, and the reason to keep it
        when it is not deleted
    """
    _LOG.debug(
        hprint.to_str("branch_name current_branch local_exists delete_branch")
    )
    delete_local = False
    reason = ""
    if not delete_branch:
        reason = "--no_delete_branch"
    elif not local_exists:
        reason = "not found"
    elif _is_checked_out_in_worktree(branch_name, current_branch):
        reason = (
            "checked out in a worktree: delete it with "
            f"`git_worktree_tmux.py --branch_name {branch_name} --action "
            "delete`"
        )
    else:
        num_unpushed = _get_num_unpushed(branch_name)
        if num_unpushed > 0:
            reason = f"{num_unpushed} commits not pushed"
        else:
            delete_local = True
    _LOG.debug(hprint.to_str("delete_local reason"))
    return delete_local, reason


# #############################################################################
# Plan
# #############################################################################


def _get_summary(
    pr: Dict[str, Any],
    delete_remote: bool,
    delete_local: bool,
    local_reason: str,
    *,
    admin: bool = True,
) -> str:
    """
    Describe what merging the PR will do.

    :param pr: PR info
    :param delete_remote: whether the remote branch is deleted
    :param delete_local: whether the local branch is deleted
    :param local_reason: reason to keep the local branch
    :param admin: whether the merge bypasses the branch protection rules
    :return: multi-line summary
    """
    _LOG.debug(hprint.to_str("delete_remote delete_local local_reason admin"))
    lines = [f"PR #{pr['number']} '{pr['title']}' {pr['url']}:"]
    admin_str = "as admin" if admin else "without admin"
    lines.append(
        f"- merge: squash '{pr['headRefName']}' into '{pr['baseRefName']}' "
        f"{admin_str}"
    )
    lines.append(f"- remote branch: {'delete' if delete_remote else 'keep'}")
    if delete_local:
        lines.append("- local branch: delete")
    else:
        lines.append(f"- local branch: keep ({local_reason})")
    summary = "\n".join(lines)
    return summary


def _get_merge_cmd(pr_number: int, *, admin: bool = True) -> str:
    """
    Return the command to squash-merge a PR.

    `--delete-branch` is not passed: the branches are deleted by the plan, since
    `gh` skips the local branch when it is checked out in a worktree.

    :param pr_number: number of the PR to merge
    :param admin: whether to bypass the branch protection rules
    :return: command to run
    """
    cmd = [
        f"gh pr merge {pr_number}",
        "--squash",
    ]
    if admin:
        cmd.append("--admin")
    return " ".join(cmd)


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


def _get_cleanup_plan(
    branch_name: str,
    current_branch: str,
    remote_exists: bool,
    delete_local: bool,
    switch_cmd: str,
) -> List[str]:
    """
    Build the commands that delete the branch after the merge.

    :param branch_name: head branch of the PR
    :param current_branch: branch checked out in the current dir
    :param remote_exists: whether `origin/<branch_name>` still exists, since
        GitHub can delete the head branch when the PR is merged
    :param delete_local: whether to delete the local branch
    :param switch_cmd: command to leave the branch, used only when the branch
        is checked out
    :return: commands to run, in order
    """
    _LOG.debug(
        hprint.to_str(
            "branch_name current_branch remote_exists delete_local switch_cmd"
        )
    )
    quoted_branch = shlex.quote(branch_name)
    cmds = []
    if remote_exists:
        cmds.append(f"git push origin --delete {quoted_branch}")
    if delete_local:
        # A checked-out branch can't be deleted.
        if branch_name == current_branch:
            cmds.append(switch_cmd)
        # A squash-merged branch is never "fully merged" for Git, so `-d`
        # would refuse: the PR is merged and all the commits are pushed.
        cmds.append(f"git branch -D {quoted_branch}")
    return cmds


# #############################################################################
# PR merge
# #############################################################################


def _merge_pr(
    pr_number: int,
    branch_name: str,
    *,
    admin: bool = True,
    delete_branch: bool = True,
    confirm: bool = True,
    abort_if_not_clean: bool = True,
    dry_run: bool = False,
) -> None:
    """
    Squash-merge a PR, and delete its branch locally and on the remote.

    :param pr_number: number of the PR to merge, or 0 to find the PR by branch
    :param branch_name: head branch of the PR to merge, or "" for the current
        branch; ignored when `pr_number` is passed
    :param admin: bypass the branch protection rules
    :param delete_branch: delete the local and the remote branch after the
        merge
    :param confirm: ask for confirmation before merging
    :param abort_if_not_clean: abort if the client has uncommitted changes and
        the branch to delete is checked out
    :param dry_run: log the commands without running them
    """
    _LOG.debug(
        hprint.to_str(
            "pr_number branch_name admin delete_branch confirm "
            "abort_if_not_clean dry_run"
        )
    )
    current_branch = hgit.get_branch_name()
    # Find and check the PR before touching anything.
    if pr_number > 0:
        selector = str(pr_number)
    elif branch_name != "":
        selector = branch_name
    else:
        selector = current_branch
    _LOG.info("selector='%s'", selector)
    pr = _get_pr(selector)
    _dassert_mergeable_pr(pr)
    pr_number = pr["number"]
    head_branch = pr["headRefName"]
    # Collect the state of the branch. This fetches and prunes, so the remote
    # branch of an open PR must be there.
    remote_exists = hgit.does_branch_exist(head_branch, mode="git_remote")
    hdbg.dassert(
        remote_exists,
        "The head branch '%s' of PR #%s must exist on the remote",
        head_branch,
        pr_number,
    )
    local_exists = hgit.does_branch_exist(head_branch, mode="git_local")
    delete_local, local_reason = _get_local_branch_action(
        head_branch,
        current_branch,
        local_exists,
        delete_branch=delete_branch,
    )
    switch_cmd = ""
    if delete_local and head_branch == current_branch:
        # Switching to `master` needs a clean client: fail before the merge,
        # which can't be undone. A dry run only reports it.
        is_clean = hgit.is_client_clean(
            dir_name=".", abort_if_not_clean=abort_if_not_clean and not dry_run
        )
        if dry_run and abort_if_not_clean and not is_clean:
            _LOG.warning(
                "[DRY_RUN] The client is not clean: a real run would abort"
            )
        switch_cmd = _get_switch_cmd()
    summary = _get_summary(
        pr, delete_branch, delete_local, local_reason, admin=admin
    )
    _LOG.info("%s", summary)
    merge_cmd = _get_merge_cmd(pr_number, admin=admin)
    if dry_run:
        _LOG.warning("[DRY_RUN] Would run '%s'", merge_cmd)
        cleanup_cmds = []
        if delete_branch:
            cleanup_cmds = _get_cleanup_plan(
                head_branch,
                current_branch,
                remote_exists,
                delete_local,
                switch_cmd,
            )
        for cmd in cleanup_cmds:
            _LOG.warning("[DRY_RUN] Would run '%s'", cmd)
        return
    if confirm:
        hsystem.query_yes_no(f"{summary}\nMerge?", abort_on_no=True)
    hsystem.system(merge_cmd, suppress_output=False)
    if delete_branch:
        # GitHub can delete the head branch on merge, depending on the repo
        # settings: look again instead of using the state before the merge.
        remote_exists = hgit.does_branch_exist(head_branch, mode="git_remote")
        cleanup_cmds = _get_cleanup_plan(
            head_branch,
            current_branch,
            remote_exists,
            delete_local,
            switch_cmd,
        )
        for cmd in cleanup_cmds:
            hsystem.system(cmd, suppress_output=False)
        if local_exists and not delete_local:
            _LOG.warning(
                "The local branch '%s' is kept: %s", head_branch, local_reason
            )


# #############################################################################
# CLI
# #############################################################################


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument(
        "--pr_number",
        type=int,
        default=0,
        help="Number of the PR to merge",
    )
    group.add_argument(
        "--branch_name",
        type=str,
        default="",
        help="Head branch of the PR to merge (default: the current branch)",
    )
    parser.add_argument(
        "--no_admin",
        action="store_true",
        help="Do not bypass the branch protection rules",
    )
    parser.add_argument(
        "--no_delete_branch",
        action="store_true",
        help="Do not delete the branch locally and on the remote",
    )
    parser.add_argument(
        "--no_confirm",
        action="store_true",
        help="Do not ask for confirmation before merging",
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
    _merge_pr(
        args.pr_number,
        args.branch_name,
        admin=not args.no_admin,
        delete_branch=not args.no_delete_branch,
        confirm=not args.no_confirm,
        abort_if_not_clean=not args.no_abort_if_not_clean,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    _main(_parse())
