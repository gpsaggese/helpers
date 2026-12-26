#!/usr/bin/env python3

r"""
Rename a branch to `<Repo>Task<NUM>_<Title>`, locally, on the remote, and in its
PR, and set the description of the PR.

The name comes from an existing GitHub issue of this repo (`--gh_issue_id`),
or is given as is with `--new_name`, e.g., for an issue of another repo. The
local branch and the remote branch get that name. So does the PR title, unless it
was customized, i.e., it differs from the name of the branch. The issue is only
read: the script never creates or changes it.

The description (`--gh_pr_body` or `--gh_pr_body_file`) is set on the PR and on
the local branch (`git config branch.<name>.description`): Git has no
description for a remote branch. Without it, the current PR description is kept.

GitHub can't change the head branch of a PR, and closes the PR when that branch
is renamed. So a renamed branch with an open PR gets a new PR, with the same
base, draft state, labels, reviewers, and assignees, and the old PR is closed
with a link to the new one. Comments and reviews stay on the old PR.

The directory of a worktree and the tmux session named after the old branch are
not renamed.

A run that failed half-way can be repeated: the steps already done are skipped.

# Usage Example

- Rename the current branch after an issue:
> git_branch_rename.py --gh_issue_id 123

- Show what would be done without doing it:
> git_branch_rename.py --gh_issue_id 123 --dry_run

- Set the description from a file:
> git_branch_rename.py --gh_issue_id 123 --gh_pr_body_file description.md

- Name the branch after an issue of another repo:
> git_branch_rename.py --new_name UmdTask244_gp_scratch

- Rename a branch that is not checked out, adding a suffix to the name:
> git_branch_rename.py --branch_name gp_20 --gh_issue_id 123 --suffix 2

Import as:

import dev_scripts_helpers.git.git_branch_rename as dsggigrr
"""

import argparse
import json
import logging
import os
import re
import shlex
import tempfile
from typing import Any, Dict, List, Tuple

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hsystem as hsystem
import helpers.lib_tasks.lib_tasks_gh as hltltagh

import dev_scripts_helpers.git.git_branch_create as dsggibrc
import dev_scripts_helpers.git.git_branch_delete as dsggibrd
import dev_scripts_helpers.git.git_create_issue_and_branch as dsggiab

_LOG = logging.getLogger(__name__)


# #############################################################################
# Commands
# #############################################################################


def _to_repo_cmd(dir_name: str, cmd: str) -> str:
    """
    Make a command run in a repo.

    :param dir_name: directory of the repo
    :param cmd: command to run
    :return: command that runs `cmd` in `dir_name`
    """
    return f"cd {shlex.quote(dir_name)} && {cmd}"


def _run(dir_name: str, cmd: str, *, dry_run: bool = False) -> str:
    """
    Run a command that changes a repo or GitHub.

    :param dir_name: directory of the repo
    :param cmd: command to run
    :param dry_run: log the command without running it
    :return: output of the command, or "" in a dry run
    """
    cmd = _to_repo_cmd(dir_name, cmd)
    output = ""
    if dry_run:
        _LOG.warning("[DRY_RUN] Would run '%s'", cmd)
    else:
        _, output = hsystem.system_to_string(cmd, log_level=logging.INFO)
    return output


# #############################################################################
# State of the branch
# #############################################################################


def _get_remote_branch(dir_name: str, branch_name: str) -> str:
    """
    Return the name on `origin` of a local branch.

    This is its upstream branch, or the branch with the same name. An upstream
    that is a protected branch (e.g., `master`) is ignored, since it is where
    the branch starts from.

    :param dir_name: directory of the repo
    :param branch_name: local branch
    :return: name of the branch on `origin`, or "" if it was not pushed
    """
    cmd = (
        "git for-each-ref --format='%(upstream:short)' "
        f"refs/heads/{shlex.quote(branch_name)}"
    )
    _, txt = hsystem.system_to_string(_to_repo_cmd(dir_name, cmd))
    upstream = txt.strip()
    candidates = [branch_name]
    if upstream.startswith("origin/"):
        upstream_branch = upstream.removeprefix("origin/")
        if upstream_branch not in dsggibrd._PROTECTED_BRANCHES:
            candidates.insert(0, upstream_branch)
    remote_branch = ""
    for candidate in candidates:
        if hgit.does_branch_exist(candidate, "git_remote", dir_name=dir_name):
            remote_branch = candidate
            break
    _LOG.debug(hprint.to_str("branch_name upstream remote_branch"))
    return remote_branch


def _get_sha(dir_name: str, ref: str) -> str:
    """
    Return the hash of the commit of a ref.

    :param dir_name: directory of the repo
    :param ref: ref to resolve
    :return: commit hash
    """
    cmd = f"git rev-parse {shlex.quote(ref)}"
    _, txt = hsystem.system_to_string(_to_repo_cmd(dir_name, cmd))
    return txt.strip()


def _dassert_safe_to_rename(
    dir_name: str, branch_name: str, remote_branch: str, new_name: str
) -> None:
    """
    Assert that renaming a branch loses no commit and overwrites no branch.

    :param dir_name: directory of the repo
    :param branch_name: local branch to rename
    :param remote_branch: name of the branch on `origin`, or ""
    :param new_name: new name of the branch
    """
    if remote_branch:
        # The old remote branch is deleted, so it must have nothing more.
        cmd = (
            "git merge-base --is-ancestor "
            f"{shlex.quote('refs/remotes/origin/' + remote_branch)} "
            f"{shlex.quote('refs/heads/' + branch_name)}"
        )
        rc = hsystem.system(_to_repo_cmd(dir_name, cmd), abort_on_error=False)
        hdbg.dassert_eq(
            rc,
            0,
            "'origin/%s' has commits that '%s' does not have: pull them first",
            remote_branch,
            branch_name,
        )
    if new_name != branch_name:
        hdbg.dassert(
            not hgit.does_branch_exist(new_name, "git_local", dir_name=dir_name),
            "Local branch '%s' already exists",
            new_name,
        )
    if new_name != remote_branch and hgit.does_branch_exist(
        new_name, "git_remote", dir_name=dir_name
    ):
        # The same commit means that a previous run already pushed it.
        hdbg.dassert_eq(
            _get_sha(dir_name, f"refs/remotes/origin/{new_name}"),
            _get_sha(dir_name, f"refs/heads/{branch_name}"),
            "Remote branch '%s' already exists with other commits",
            new_name,
        )


def _get_open_pr(dir_name: str, branch_name: str) -> Dict[str, Any]:
    """
    Return the open PR of this repo whose head is a branch.

    :param dir_name: directory of the repo
    :param branch_name: head branch of the PR, or ""
    :return: PR info, or `{}` if there is no PR
        ```
        {'number': 12, 'url': 'https://github.com/org/repo/pull/12',
         'title': '...', 'body': '...', 'isDraft': True,
         'isCrossRepository': False, 'baseRefName': 'master', 'labels': [],
         'reviewRequests': [], 'assignees': []}
        ```
    """
    pr: Dict[str, Any] = {}
    if branch_name == "":
        return pr
    fields = (
        "number,url,title,body,isDraft,isCrossRepository,baseRefName,labels,"
        "reviewRequests,assignees"
    )
    cmd = (
        f"gh pr list --head {shlex.quote(branch_name)} --state open "
        f"--json {fields}"
    )
    _, txt = hsystem.system_to_string(_to_repo_cmd(dir_name, cmd))
    # `gh` can print hints on stderr, which `hsystem` merges into the output:
    # decode only the JSON list.
    match = re.search(r"^\[", txt, flags=re.MULTILINE)
    match = hdbg.dassert_re_match(
        match, "No JSON list in the output of `gh`:\n%s", txt
    )
    prs, _ = json.JSONDecoder().raw_decode(txt[match.start() :])
    # A fork can have a branch with the same name: leave its PR alone.
    prs = [pr_ for pr_ in prs if not pr_["isCrossRepository"]]
    hdbg.dassert_lte(
        len(prs), 1, "Branch '%s' has several open PRs: %s", branch_name, prs
    )
    if prs:
        pr = prs[0]
    return pr


# #############################################################################
# PR
# #############################################################################


def _add_issue_ref(body: str, issue_ref: str) -> str:
    """
    Add a reference to the issue to a PR description, if there is none.

    :param body: PR description
    :param issue_ref: e.g., `#12`, or `org/repo#12` for another repo
    :return: PR description with the reference
    """
    # The lookarounds keep `#12` from matching `#123` or `org/repo#12`.
    pattern = rf"(?<![\w/]){re.escape(issue_ref)}(?!\d)"
    if not re.search(pattern, body):
        body = f"Related to {issue_ref}\n\n{body}".strip()
    return body


def _get_pr_title(
    prs: List[Dict[str, Any]], old_names: List[str], new_name: str
) -> str:
    """
    Return the title of the PR of the renamed branch.

    A title that is not a name of the branch was customized, so it is kept.

    :param prs: PRs of the branch, in order of precedence, `{}` if missing
    :param old_names: old local and remote names of the branch
    :param new_name: new name of the branch
    :return: PR title
    """
    branch_names = ["", new_name, *old_names]
    custom_titles = [
        pr["title"] for pr in prs if pr.get("title", "") not in branch_names
    ]
    title = custom_titles[0] if custom_titles else new_name
    return title


def _create_pr(
    dir_name: str,
    branch_name: str,
    title: str,
    old_pr: Dict[str, Any],
    body_file: str,
    *,
    dry_run: bool = False,
) -> str:
    """
    Create the PR of the renamed branch, titled as the branch.

    :param dir_name: directory of the repo
    :param branch_name: head branch of the PR
    :param title: title of the PR
    :param old_pr: PR to replace, whose base, draft state, labels, reviewers,
        and assignees are copied, or `{}` for a draft PR against `master`
    :param body_file: file with the PR description
    :param dry_run: log the command without running it
    :return: URL of the new PR
    """
    cmd = [
        "gh pr create",
        f"--head {shlex.quote(branch_name)}",
        f"--base {shlex.quote(old_pr.get('baseRefName', 'master'))}",
        f"--title {shlex.quote(title)}",
        f"--body-file {shlex.quote(body_file)}",
    ]
    if old_pr.get("isDraft", True):
        cmd.append("--draft")
    cmd.extend(
        f"--label {shlex.quote(label['name'])}"
        for label in old_pr.get("labels", [])
    )
    cmd.extend(
        f"--assignee {shlex.quote(assignee['login'])}"
        for assignee in old_pr.get("assignees", [])
    )
    for reviewer in old_pr.get("reviewRequests", []):
        # A user has a `login`, a team has a `slug`, i.e., `<org>/<team>`.
        name = reviewer.get("login") or reviewer["slug"]
        cmd.append(f"--reviewer {shlex.quote(name)}")
    output = _run(dir_name, " ".join(cmd), dry_run=dry_run)
    url = "<new PR>"
    if not dry_run:
        match = re.search(r"https://\S+/pull/\d+", output)
        match = hdbg.dassert_re_match(
            match, "No PR URL in the output of `gh`:\n%s", output
        )
        url = match.group(0)
    return url


# #############################################################################
# Rename
# #############################################################################


def _rename_in_repo(
    dir_name: str,
    branch_name: str,
    new_name: str,
    *,
    body: str = "",
    issue_ref: str = "",
    create_pr: bool = True,
    dry_run: bool = False,
) -> None:
    """
    Rename a branch in one repo, and set the title and description of its PR.

    The new branch and PR are created before the old ones are removed, and the
    local branch is renamed last, so that a failed run can be repeated.

    :param dir_name: directory of the repo
    :param branch_name: local branch to rename
    :param new_name: new name of the branch, and title of the PR unless it was
        customized
    :param body: new description, or "" to keep the one of the PR
    :param issue_ref: reference to the issue added to the description, or ""
    :param create_pr: create a draft PR for a branch without one
    :param dry_run: log the commands without running them
    """
    _LOG.debug(hprint.to_str("dir_name branch_name new_name issue_ref"))
    remote_branch = _get_remote_branch(dir_name, branch_name)
    old_pr: Dict[str, Any] = {}
    if remote_branch != new_name:
        old_pr = _get_open_pr(dir_name, remote_branch)
    new_pr = _get_open_pr(dir_name, new_name)
    pr_body = body or old_pr.get("body") or new_pr.get("body", "")
    if issue_ref:
        pr_body = _add_issue_ref(pr_body, issue_ref)
    body_file = os.path.join(
        tempfile.gettempdir(), "tmp.git_branch_rename.pr_body.md"
    )
    hio.to_file(body_file, pr_body)
    # Push the branch under the new name.
    if remote_branch != new_name:
        refspec = f"refs/heads/{branch_name}:refs/heads/{new_name}"
        _run(
            dir_name,
            f"git push origin {shlex.quote(refspec)}",
            dry_run=dry_run,
        )
    # Set the title and the description of the PR. `old_pr` comes first, since a
    # failed run can leave a new PR behind.
    title = _get_pr_title(
        [old_pr, new_pr], [branch_name, remote_branch], new_name
    )
    new_url = new_pr.get("url", "")
    if new_pr:
        cmd = (
            f"gh pr edit {new_pr['number']} --title {shlex.quote(title)} "
            f"--body-file {shlex.quote(body_file)}"
        )
        _run(dir_name, cmd, dry_run=dry_run)
    elif old_pr or create_pr:
        new_url = _create_pr(
            dir_name, new_name, title, old_pr, body_file, dry_run=dry_run
        )
    # Remove the old PR and remote branch.
    if old_pr:
        comment = (
            f"Superseded by {new_url}: the branch was renamed to `{new_name}`"
        )
        cmd = f"gh pr close {old_pr['number']} --comment {shlex.quote(comment)}"
        _run(dir_name, cmd, dry_run=dry_run)
    if remote_branch and remote_branch != new_name:
        cmd = f"git push origin --delete {shlex.quote(remote_branch)}"
        _run(dir_name, cmd, dry_run=dry_run)
    # Rename the local branch and track the new remote branch.
    if branch_name != new_name:
        cmd = f"git branch -m {shlex.quote(branch_name)} {shlex.quote(new_name)}"
        _run(dir_name, cmd, dry_run=dry_run)
    cmd = (
        f"git branch --set-upstream-to={shlex.quote('origin/' + new_name)} "
        f"{shlex.quote(new_name)}"
    )
    _run(dir_name, cmd, dry_run=dry_run)
    # Read the description from the file, to keep the logged command short.
    config_key = f"branch.{new_name}.description"
    cmd = (
        f'git config {shlex.quote(config_key)} "$(cat {shlex.quote(body_file)})"'
    )
    _run(dir_name, cmd, dry_run=dry_run)


def _get_new_name(issue_id: int, suffix: str) -> str:
    """
    Return the branch name of an issue, i.e., `<Repo>Task<NUM>_<Title>`.

    :param issue_id: GitHub issue number
    :param suffix: if not empty, append `_<suffix>`
    :return: branch name
    """
    hdbg.dassert(
        not suffix.startswith(("_", "-", ".")),
        "suffix='%s' should not start with _, -, or .",
        suffix,
    )
    new_name, _ = hltltagh._get_gh_issue_title(issue_id, "current")
    if suffix:
        new_name += "_" + suffix
    dsggibrc._dassert_valid_branch_name(new_name)
    return new_name


def _get_summary(
    branch_name: str,
    new_name: str,
    repo_states: List[Tuple[str, str, Dict[str, Any]]],
) -> str:
    """
    Describe what renaming the branch will do.

    :param branch_name: branch to rename
    :param new_name: new name of the branch
    :param repo_states: for each repo, its directory, the name of the branch on
        `origin` (or ""), and its open PR (or `{}`)
    :return: multi-line summary
    """
    lines = [f"Rename branch '{branch_name}' to '{new_name}':"]
    for dir_name, remote_branch, pr in repo_states:
        remote = f"'origin/{remote_branch}'" if remote_branch else "not pushed"
        lines.append(f"- repo '{dir_name}': remote branch {remote}")
        if not pr:
            lines.append("  - PR: no open PR")
        elif remote_branch == new_name:
            lines.append(f"  - PR: update #{pr['number']} {pr['url']}")
        else:
            lines.append(
                f"  - PR: close #{pr['number']} {pr['url']} and open a new one"
            )
            lines.append("    - Comments and reviews stay on the closed PR")
    return "\n".join(lines)


def _rename_branch(args: argparse.Namespace) -> None:
    """
    Rename the branch in every repo target.

    :param args: parsed command-line arguments
    """
    current_branch = hgit.get_branch_name()
    branch_name = args.branch_name or current_branch
    dsggibrd._dassert_deletable_branch_name(branch_name)
    hdbg.dassert(
        hgit.does_branch_exist(branch_name, "git_local"),
        "Local branch '%s' does not exist",
        branch_name,
    )
    # A submodule without the branch has nothing to rename.
    repo_targets = [
        target
        for target in dsggiab._get_repo_targets(args.submodules)
        if hgit.does_branch_exist(branch_name, "git_local", dir_name=target)
    ]
    dsggiab._dassert_all_targets_clean(
        repo_targets, no_abort_if_not_clean=args.no_abort_if_not_clean
    )
    body = dsggiab._get_issue_body(args.gh_pr_body, args.gh_pr_body_file)
    if args.new_name:
        hdbg.dassert_eq(args.suffix, "", "--suffix does not apply to --new_name")
        new_name = args.new_name
        dsggibrc._dassert_valid_branch_name(new_name)
    else:
        new_name = _get_new_name(args.gh_issue_id, args.suffix)
    # Check every repo before changing any of them.
    repo_states = []
    for target in repo_targets:
        remote_branch = _get_remote_branch(target, branch_name)
        _dassert_safe_to_rename(target, branch_name, remote_branch, new_name)
        pr = _get_open_pr(target, remote_branch)
        repo_states.append((target, remote_branch, pr))
    summary = _get_summary(branch_name, new_name, repo_states)
    _LOG.info("%s", summary)
    if not args.no_confirm and not args.dry_run:
        hsystem.query_yes_no(f"{summary}\nProceed?", abort_on_no=True)
    # A submodule must refer to the issue of the outer repo by its full name.
    repo_full_name_with_host, _ = hltltagh._get_repo_full_name_from_cmd(
        "current"
    )
    repo_full_name = repo_full_name_with_host.split("/", 1)[1]
    for target in repo_targets:
        repo_prefix = "" if target == "." else repo_full_name
        issue_ref = (
            f"{repo_prefix}#{args.gh_issue_id}" if args.gh_issue_id else ""
        )
        _rename_in_repo(
            target,
            branch_name,
            new_name,
            body=body,
            issue_ref=issue_ref,
            create_pr=args.create_pr,
            dry_run=args.dry_run,
        )


# #############################################################################
# CLI
# #############################################################################


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    name_group = parser.add_mutually_exclusive_group(required=True)
    name_group.add_argument(
        "--gh_issue_id",
        type=int,
        default=0,
        help="Existing GitHub issue of this repo to name the branch after",
    )
    name_group.add_argument(
        "--new_name",
        type=str,
        default="",
        help="Full branch name, also used as PR title unless it was customized, "
        "e.g., for an issue of another repo; no issue reference is added to the "
        "description",
    )
    body_group = parser.add_mutually_exclusive_group()
    body_group.add_argument(
        "--gh_pr_body",
        type=str,
        default="",
        help="Description of the PR",
    )
    body_group.add_argument(
        "--gh_pr_body_file",
        type=str,
        default="",
        help="Path to a file with the description of the PR",
    )
    parser.add_argument(
        "--branch_name",
        type=str,
        default="",
        help="Local branch to rename (default: the current branch)",
    )
    parser.add_argument(
        "--suffix",
        type=str,
        default="",
        help="Suffix (e.g., '1') to append to the branch name",
    )
    parser.add_argument(
        "--no_create_pr",
        action="store_false",
        dest="create_pr",
        help="Do not create a PR for a branch without an open one",
    )
    parser.add_argument(
        "--submodules",
        action="store_true",
        help="Also rename the branch, and its PR, in every submodule",
    )
    parser.add_argument(
        "--no_abort_if_not_clean",
        action="store_true",
        help="Warn, instead of aborting, if a repo target is not clean",
    )
    parser.add_argument(
        "--no_confirm",
        action="store_true",
        help="Do not ask for confirmation before renaming",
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
    _rename_branch(args)


if __name__ == "__main__":
    _main(_parse())
