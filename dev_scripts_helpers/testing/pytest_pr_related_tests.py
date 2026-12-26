#!/usr/bin/env python

"""
Find the test files related to a PR and run them on multiple builds.

A test file is selected when:
- The PR modifies it, or modifies a file in its `test/` dir (e.g., a golden
  outcome, an input file, a helper)
- It is named after a modified file (e.g., `test_foo.py` for `foo.py`)
- It refers to a modified file (e.g., imports the module, calls the script)

The selection is based on text matching and it prefers to run more tests.

The tests run with `pytest_multi_build.py`, which calls
`pytest_failed_multi_build.py` to merge the failures of all the builds.

# Usage Example

- Show the tests related to the PR of the current branch, without running them:
> pytest_pr_related_tests.py --dry_run

- Run the tests related to PR 123 on all the builds:
> pytest_pr_related_tests.py --pr 123

- Add test files to the selection and run only on one build:
> pytest_pr_related_tests.py --extra_targets helpers/test/test_hio.py \
    --build_names apple
"""

import argparse
import logging
import os
import re
from typing import Dict, List, Set, Tuple

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.hpytest as hpytest
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)


# #############################################################################
# Read the PR
# #############################################################################


def _run_gh(cmd: str) -> List[str]:
    """
    Run a `gh` command and return the lines of its stdout.

    `gh` can print hints on stderr, which must not be mixed with the data.

    :param cmd: `gh` command to run
    :return: non-empty lines of stdout
    """
    _LOG.debug(hprint.to_str("cmd"))
    err_file = "tmp.pytest_pr_related_tests.run_gh.txt"
    rc, txt = hsystem.system_to_string(
        f"{cmd} 2>{err_file}", abort_on_error=False
    )
    hdbg.dassert_eq(
        rc, 0, "Command '%s' failed:\n%s", cmd, hio.from_file(err_file)
    )
    lines = [line.strip() for line in txt.split("\n") if line.strip()]
    return lines


def _get_pr_number() -> int:
    """
    Get the number of the PR of the current branch.

    :return: PR number
    """
    lines = _run_gh("gh pr view --json number --jq .number")
    hdbg.dassert_eq(len(lines), 1, "Expected only the PR number")
    return int(lines[0])


def _check_pr_is_checked_out(pr_number: int) -> None:
    """
    Check that the local client contains the code of the PR.

    Tests are searched and run on the local files, so a different branch gives
    results unrelated to the PR.

    :param pr_number: PR number
    """
    _LOG.debug(hprint.to_str("pr_number"))
    cmd = f"gh pr view {pr_number} --json headRefOid --jq .headRefOid"
    lines = _run_gh(cmd)
    hdbg.dassert_eq(len(lines), 1, "Expected only the commit hash")
    pr_hash = lines[0]
    # The local branch can be ahead of the PR, but it must include it.
    rc = hsystem.system(
        f"git merge-base --is-ancestor {pr_hash} HEAD", abort_on_error=False
    )
    hdbg.dassert_eq(
        rc,
        0,
        "The head of PR %s is not in the current branch: run "
        "`gh pr checkout %s` or `git pull`",
        pr_number,
        pr_number,
    )


def _get_pr_files(pr_number: int) -> List[str]:
    """
    Get the files changed by a PR.

    Deleted files and old names of renamed files are included, since tests can
    still refer to them.

    :param pr_number: PR number
    :return: paths relative to the root of the repo
    """
    cmd = [
        "gh api",
        f'"repos/{{owner}}/{{repo}}/pulls/{pr_number}/files"',
        "--paginate",
        "--jq '.[] | .filename, (.previous_filename // empty)'",
    ]
    cmd = " ".join(cmd)
    files = _run_gh(cmd)
    return files


# #############################################################################
# Find the related tests
# #############################################################################


def _is_test_file(path: str) -> bool:
    """
    Check whether a path is a pytest file, e.g., `helpers/test/test_hio.py`.
    """
    base_name = os.path.basename(path)
    return base_name.startswith("test_") and base_name.endswith(".py")


def _get_test_files_under_dir(
    dir_name: str, test_files: Dict[str, str]
) -> List[str]:
    """
    Get the test files below a dir.

    :param dir_name: dir relative to the repo root, "" for the root
    :param test_files: map from test file to its content
    :return: test files below `dir_name`
    """
    prefix = f"{dir_name}/" if dir_name else ""
    return [path for path in test_files if path.startswith(prefix)]


def _find_tests_for_test_dir_file(
    path: str, test_files: Dict[str, str]
) -> List[str]:
    """
    Find the tests using a file stored in a `test/` dir.

    :param path: file under a `test/` dir that is not a test file, e.g.,
        `a/test/outcomes/TestFoo.test1/output/test.txt`
    :param test_files: map from test file to its content
    :return: related test files
    """
    parts = path.split("/")
    # Find the innermost `test` dir containing the file.
    test_dir_idx = max(i for i, part in enumerate(parts[:-1]) if part == "test")
    test_dir = "/".join(parts[: test_dir_idx + 1])
    candidates = _get_test_files_under_dir(test_dir, test_files)
    # A golden file belongs to the test class named by its dir.
    rest = parts[test_dir_idx + 1 :]
    if len(rest) > 2 and rest[0] == "outcomes":
        class_name = rest[1].split(".")[0]
        regex = rf"^class\s+{re.escape(class_name)}\b"
        matches = [
            test_file
            for test_file in candidates
            if re.search(regex, test_files[test_file], re.MULTILINE)
        ]
        # If the class is not found, keep all the tests of the dir.
        candidates = matches or candidates
    return candidates


def _get_reference_regexes(path: str) -> List[str]:
    """
    Get the regexes matching a reference to a file inside a test.

    :param path: modified file, e.g., `helpers/hio.py`
    :return: regexes, e.g., matching `hio.py`, `helpers.hio`,
        `from helpers import hio`
    """
    base_name = os.path.basename(path)
    # The file name, e.g., used to call a script.
    regexes = [rf"(?<![\w-]){re.escape(base_name)}(?![\w-])"]
    stem, ext = os.path.splitext(base_name)
    if ext != ".py":
        return regexes
    parts = os.path.dirname(path).split("/")
    parent = parts[-1]
    if not parent:
        # Module in the root of the repo.
        regexes.append(rf"(?m)^\s*(?:import|from)\s+{re.escape(stem)}\b")
        return regexes
    parent = re.escape(parent)
    stem = re.escape(stem)
    # E.g., `import helpers.hio` or `mock.patch("helpers.hio.to_file")`.
    regexes.append(rf"\b{parent}\.{stem}\b")
    # E.g., `from helpers import hio` also on multiple lines.
    regexes.append(
        rf"from\s+[\w.]*\b{parent}\s+import\s+"
        rf"(?:\([^)]*|[^(\n]*)\b{stem}\b"
    )
    return regexes


def _find_tests_for_code_file(
    path: str, test_files: Dict[str, str]
) -> Dict[str, str]:
    """
    Find the tests corresponding to a modified file that is not a test.

    :param path: modified file, e.g., `helpers/hio.py`
    :param test_files: map from test file to its content
    :return: map from test file to the reason why it was selected
    """
    tests: Dict[str, str] = {}
    dir_name, base_name = os.path.split(path)
    stem = os.path.splitext(base_name)[0]
    # A package `__init__.py` or a `conftest.py` affects everything below it.
    if base_name in ("__init__.py", "conftest.py", "pytest.ini"):
        for test_file in _get_test_files_under_dir(dir_name, test_files):
            tests[test_file] = f"below the dir of '{path}'"
        return tests
    # Match by name, e.g., `test_foo.py` and `test_foo_bar.py` for `foo.py`.
    name_regex = rf"test_{re.escape(stem)}(_\w+)?\.py"
    regexes = _get_reference_regexes(path)
    for test_file, content in test_files.items():
        if re.fullmatch(name_regex, os.path.basename(test_file)):
            tests[test_file] = f"named after '{path}'"
        elif any(re.search(regex, content) for regex in regexes):
            tests[test_file] = f"refers to '{path}'"
    # When nothing matches, run the tests next to the file.
    if not tests and dir_name:
        test_dir = f"{dir_name}/test"
        for test_file in _get_test_files_under_dir(test_dir, test_files):
            tests[test_file] = f"next to '{path}'"
    return tests


def _find_related_tests(
    pr_files: List[str], test_files: Dict[str, str]
) -> Tuple[Dict[str, Set[str]], List[str]]:
    """
    Find the tests related to the files of a PR.

    :param pr_files: files changed by the PR
    :param test_files: map from test file in the repo to its content
    :return:
        - map from test file to the reasons why it was selected
        - files of the PR without any related test
    """
    # Documentation and images are not code.
    doc_extensions = (".md", ".png", ".jpg", ".jpeg", ".svg", ".pdf")
    tests: Dict[str, Set[str]] = {}
    unmapped_files = []
    for path in pr_files:
        found: Dict[str, str] = {}
        is_in_test_dir = "test" in path.split("/")[:-1]
        if _is_test_file(path):
            # A deleted test file cannot run.
            if path in test_files:
                found[path] = "modified by the PR"
        else:
            if is_in_test_dir:
                for test_file in _find_tests_for_test_dir_file(path, test_files):
                    found[test_file] = f"uses '{path}'"
            # A helper in a `test/` dir can be imported from other dirs too.
            is_code = not path.endswith(doc_extensions)
            if is_code and (not is_in_test_dir or path.endswith(".py")):
                found.update(_find_tests_for_code_file(path, test_files))
        if not found:
            unmapped_files.append(path)
        for test_file, reason in found.items():
            tests.setdefault(test_file, set()).add(reason)
    return tests, unmapped_files


def _read_test_files() -> Dict[str, str]:
    """
    Read all the test files tracked by Git in the current dir.

    :return: map from test file to its content
    """
    _, files = hsystem.system_to_lines("git ls-files")
    return {
        path: hio.from_file(path)
        for path in files
        if _is_test_file(path) and os.path.isfile(path)
    }


def _selection_to_str(
    tests: Dict[str, Set[str]], unmapped_files: List[str]
) -> str:
    """
    Format the selected tests and the files without tests.

    :param tests: map from test file to the reasons why it was selected
    :param unmapped_files: files of the PR without any related test
    :return: report
    """
    lines = [f"# Selected test files: {len(tests)}"]
    for test_file in sorted(tests):
        reasons = "; ".join(sorted(tests[test_file]))
        lines.append(f"{test_file}  # {reasons}")
    lines.append(f"# PR files without related tests: {len(unmapped_files)}")
    lines.extend(f"# - {path}" for path in unmapped_files)
    return "\n".join(lines)


# #############################################################################
# Run the tests
# #############################################################################


def _build_run_cmd(
    targets: List[str],
    build_names: List[str],
    no_delete_cache: bool,
    log_level: str,
) -> str:
    """
    Build the command running the targets with `pytest_multi_build.py`.

    :param targets: pytest targets
    :param build_names: builds to run, empty for all of them
    :param no_delete_cache: do not clear the cache before each build
    :param log_level: verbosity forwarded to the called script
    :return: command line
    """
    script = hgit.find_file_in_git_tree("pytest_multi_build.py")
    cmd = [script, "--target " + " ".join(targets)]
    if build_names:
        cmd.append("--build_names " + " ".join(build_names))
    if no_delete_cache:
        cmd.append("--no_delete_cache")
    cmd.append(f"-v {log_level}")
    return " ".join(cmd)


# #############################################################################
# CLI
# #############################################################################


def _parse() -> argparse.ArgumentParser:
    """
    Parse command line arguments.
    """
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    parser.add_argument(
        "--pr",
        type=int,
        default=0,
        help="PR number. If 0, use the PR of the current branch",
    )
    parser.add_argument(
        "--extra_targets",
        nargs="+",
        default=[],
        help="pytest targets to run on top of the ones found",
    )
    parser.add_argument(
        "--build_names",
        nargs="+",
        default=[],
        choices=list(hpytest.BUILD_CONFIG),
        help="Builds to run. If not provided, run all the builds",
    )
    parser.add_argument(
        "--no_delete_cache",
        action="store_true",
        help="Do not clear the cache before each build",
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Report the tests to run without running them",
    )
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    """
    Find the tests related to a PR and run them.
    """
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    # PR paths are relative to the root of this repo, even if it is a submodule.
    _, root_dir = hsystem.system_to_one_line("git rev-parse --show-toplevel")
    os.chdir(root_dir)
    pr_number = args.pr or _get_pr_number()
    _check_pr_is_checked_out(pr_number)
    # Select the tests.
    pr_files = _get_pr_files(pr_number)
    _LOG.info("PR %s changes %s files", pr_number, len(pr_files))
    tests, unmapped_files = _find_related_tests(pr_files, _read_test_files())
    for target in args.extra_targets:
        tests.setdefault(target, set()).add("passed with --extra_targets")
    report = _selection_to_str(tests, unmapped_files)
    print(report)
    report_file = "tmp.pytest_pr_related_tests.tests.txt"
    hio.to_file(report_file, report)
    _LOG.info("Saved the selected tests in '%s'", report_file)
    if not tests:
        _LOG.warning("No test to run")
        return
    # Run the tests.
    cmd = _build_run_cmd(
        sorted(tests), args.build_names, args.no_delete_cache, args.log_level
    )
    if args.dry_run:
        _LOG.warning("[DRY_RUN] Would run:\n%s", cmd)
        return
    hsystem.system(cmd, suppress_output=False)


if __name__ == "__main__":
    _main(_parse())
