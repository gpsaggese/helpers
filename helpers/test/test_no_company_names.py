import re

import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

# The paths whose matches stay, per `D37` of
# `specs/HelpersTask1465/03-decisions.md`.
_KEPT_PATHS = [
    # The history of the cleanup project.
    "specs",
    "docs/reorg_plan.txt",
    # The old MkDocs site, until `PR_W3`.
    "docs_mkdocs",
    # The papers and the blogs, per `D26`.
    "papers",
    "docs/blogging",
    ".claude/skills/blog.rules.md",
    # The S3 buckets and the AWS profiles, until `PR_A1` and `PR_A3`.
    "helpers/hs3.py",
    "helpers/haws.py",
    "helpers/hcache_simple.py",
    "helpers/test/test_hs3.py",
    "dev_scripts_helpers/update_devops_packages/notebooks/Master_buildmeister_dashboard.ipynb",
    "dev_scripts_helpers/update_devops_packages/notebooks/Master_buildmeister_dashboard.py",
    # The copyright notice.
    "LICENSE",
    # The scratch notes of the maintainer, which name old docs, issues, and
    # repos.
    "docs/todos.md",
    "dev_scripts_helpers/documentation/todos.md",
    # The old -> new tables of the migration notes and the tests that grep for
    # the old names.
    "docs/tools/dev_system/all.devops_docker.reference.md",
    "helpers/test/test_no_company_env_vars.py",
    "helpers/test/test_no_company_names.py",
]

# The matches that stay in any file, per `D37`.
_KEPT_LINE_REGEXES = [
    # The S3 buckets, until `PR_A1` and `PR_A3`.
    r"cryptokaizen-(data|unit-test|html)",
]


# #############################################################################
# Test_no_company_names1
# #############################################################################


class Test_no_company_names1(hunitest.TestCase):
    """
    Check that no Causify or CK name is left outside the matches of `D37`.
    """

    def test1(self) -> None:
        """
        Check that `git grep` finds no company name outside the kept paths and
        the kept matches.
        """
        # Prepare inputs.
        excluded_paths = " ".join(f"':!{path}'" for path in _KEPT_PATHS)
        cmd = (
            "git grep -I -n -i -E "
            '"causify|csfy|cryptokaizen|kaizen|623860924167|ck\\.infra" '
            f"-- . {excluded_paths}"
        )
        # Run test.
        _, txt = hsystem.system_to_string(cmd, abort_on_error=False)
        lines = [
            line
            for line in txt.split("\n")
            if line
            and not any(re.search(regex, line) for regex in _KEPT_LINE_REGEXES)
        ]
        actual = "\n".join(lines)
        # Check outputs.
        self.assert_equal(actual, "")
