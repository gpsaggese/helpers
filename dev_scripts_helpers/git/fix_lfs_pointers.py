#!/usr/bin/env python

"""
Find files stored as raw blobs that `.gitattributes` routes to Git LFS, convert
them to LFS pointers, and check that none is left.

Git LFS reports the problem as `Encountered N files that should have been
pointers, but weren't`. It happens when files matching an LFS pattern (e.g.,
`*.png`) are committed while the LFS filter is not active (e.g., a fresh clone
without `git lfs install`).

The script:
- finds the problematic files in `HEAD` with `git lfs fsck --pointers`
- converts them to pointers with `git add --renormalize`, which stages the
  change but does not commit it
- checks again, on a snapshot of the index (i.e., what `HEAD` will be after
  committing), that no problematic file is left and fails otherwise

Only the files in the tip of the branch are fixed. Raw blobs left in older
unpushed commits are removed by rewriting the history with
`git lfs migrate import`.

# Usage Example

- List the problematic files without changing anything:
> fix_lfs_pointers.py --dry_run

- Fix the problematic files and check that none is left:
> fix_lfs_pointers.py
"""

import argparse
import logging
import os
import re
from typing import List

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hparser as hparser
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)

# `git lfs fsck --pointers` reports a raw blob that should be a pointer as:
#   pointer: unexpectedGitObject: "a/b.png" (treeish 63ae76...) should have been
#   a pointer but was not
_UNEXPECTED_OBJECT_REGEX = re.compile(
    r'^pointer: unexpectedGitObject: "(?P<path>.*)" \(treeish [0-9a-f]+\) '
    r"should have been a pointer but was not$"
)

# #############################################################################
# Find the problematic files
# #############################################################################


def _parse_fsck_output(output: str) -> List[str]:
    """
    Extract the files that should be LFS pointers from `git lfs fsck` output.

    :param output: output of `git lfs fsck --pointers`
    :return: sorted unique paths, relative to the root of the git repo
    """
    paths = set()
    for line in output.splitlines():
        match = _UNEXPECTED_OBJECT_REGEX.match(line)
        if match:
            paths.add(match.group("path"))
    return sorted(paths)


def _find_problematic_files(git_root: str, revision: str) -> List[str]:
    """
    Find the files that should be LFS pointers in a commit but are raw blobs.

    :param git_root: root of the git repo
    :param revision: commit to inspect (e.g., `HEAD`)
    :return: sorted paths, relative to the root of the git repo
    """
    _LOG.debug("Looking for problematic files in '%s'", revision)
    cmd = f"git -C {git_root} lfs fsck --pointers {revision}"
    # `fsck` exits with an error code when it finds a problem.
    rc, output = hsystem.system_to_string(cmd, abort_on_error=False)
    paths = _parse_fsck_output(output)
    # An error without any problematic file means that the check itself failed
    # (e.g., unknown revision), which must not be read as "all good".
    hdbg.dassert(
        rc == 0 or paths,
        "`git lfs fsck` failed without reporting problematic files:\n%s",
        output,
    )
    _LOG.debug("Found %d problematic files in '%s'", len(paths), revision)
    return paths


# #############################################################################
# Fix the problematic files
# #############################################################################


def _renormalize_files(git_root: str, paths: List[str]) -> None:
    """
    Stage the files so that the LFS filter converts them into pointers.

    :param git_root: root of the git repo
    :param paths: files to convert, relative to the root of the git repo
    """
    for path in paths:
        # A missing file would be staged as deleted instead of converted.
        hdbg.dassert_file_exists(
            os.path.join(git_root, path),
            "Cannot convert a file that is missing from the working tree",
        )
    # Pass the paths in a NUL-separated file, so that special characters (e.g.,
    # spaces, quotes, `*`) are not interpreted by the shell or by git.
    file_name = os.path.join(
        git_root, "tmp.fix_lfs_pointers._renormalize_files.txt"
    )
    hio.to_file(file_name, "\0".join(paths))
    cmd = [
        f"git -C {git_root}",
        "--literal-pathspecs",
        "add --renormalize",
        f"--pathspec-from-file={file_name}",
        "--pathspec-file-nul",
    ]
    cmd = " ".join(cmd)
    hsystem.system(cmd)


def _commit_index_snapshot(git_root: str) -> str:
    """
    Create an unreferenced commit with the content of the index.

    The commit is not on any branch, so the history and the working tree do not
    change. It is the state that `HEAD` will have after committing the index.

    :param git_root: root of the git repo
    :return: hash of the commit
    """
    _, tree = hsystem.system_to_one_line(f"git -C {git_root} write-tree")
    cmd = [
        f"git -C {git_root}",
        f"commit-tree {tree}",
        "-p HEAD",
        "-m 'Snapshot of the index'",
    ]
    cmd = " ".join(cmd)
    _, commit = hsystem.system_to_one_line(cmd)
    return commit


# #############################################################################
# Find, fix, and check
# #############################################################################


def _fix_lfs_pointers(git_root: str, *, dry_run: bool) -> List[str]:
    """
    Find the files that should be LFS pointers, convert them, and check again.

    :param git_root: root of the git repo
    :param dry_run: only find the problematic files
    :return: files that were problematic in `HEAD`, before the fix
    """
    # Find the problematic files.
    paths = _find_problematic_files(git_root, "HEAD")
    if not paths:
        _LOG.info("No problematic files found")
        return paths
    _LOG.info("Found %d problematic files:\n%s", len(paths), "\n".join(paths))
    if dry_run:
        _LOG.warning("Dry run: the files are not fixed")
        return paths
    # Fix them.
    _renormalize_files(git_root, paths)
    # Check again on what `HEAD` will be after committing the fix.
    commit = _commit_index_snapshot(git_root)
    remaining = _find_problematic_files(git_root, commit)
    hdbg.dassert_eq(
        len(remaining),
        0,
        "Problematic files left after the fix:\n%s",
        "\n".join(remaining),
    )
    _LOG.info("Fixed %d files and no problematic file is left", len(paths))
    return paths


# #############################################################################


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Only list the problematic files, without fixing them",
    )
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    git_root = hgit.find_git_root()
    paths = _fix_lfs_pointers(git_root, dry_run=args.dry_run)
    if paths and not args.dry_run:
        _LOG.info("The fix is staged: review it with `git status` and commit it")


if __name__ == "__main__":
    _main(_parse())
