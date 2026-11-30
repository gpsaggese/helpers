"""
Unit tests for `pytest_pr_related_tests.py`.
"""

import logging
import pprint
from typing import List

import helpers.hunit_test as hunitest

import dev_scripts_helpers.testing.pytest_pr_related_tests as dshtpprte

_LOG = logging.getLogger(__name__)


# #############################################################################
# Test_find_related_tests
# #############################################################################


class Test_find_related_tests(hunitest.TestCase):
    """
    Test `pytest_pr_related_tests._find_related_tests()`.
    """

    def helper(
        self,
        pr_files: List[str],
        expected_tests: List[str],
        expected_unmapped_files: List[str],
    ) -> None:
        """
        Check the test files selected for the files of a PR.

        :param pr_files: files changed by the PR
        :param expected_tests: expected selected test files
        :param expected_unmapped_files: expected PR files without tests
        """
        # Prepare inputs: map from test file in the repo to its content.
        test_files = {
            "a/test/test_foo.py": "class TestFoo(hunitest.TestCase):\n",
            "a/test/test_foo_bar.py": "",
            "a/test/test_other.py": "class TestOther(hunitest.TestCase):\n",
            "b/test/test_import.py": "import a.foo as afoo\n",
            "b/test/test_from_import.py": "from a import (\n    x,\n    foo,\n)\n",
            "b/test/test_script.py": 'find_file_in_git_tree("run.sh")\n',
            "b/test/test_unrelated.py": "import a.foobar\n",
        }
        # Run test.
        tests, unmapped_files = dshtpprte._find_related_tests(
            pr_files, test_files
        )
        # Check outputs.
        actual = pprint.pformat((sorted(tests), unmapped_files))
        expected = pprint.pformat((expected_tests, expected_unmapped_files))
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        A modified test file is selected and a deleted one is not.
        """
        # Prepare inputs.
        pr_files = ["a/test/test_other.py", "a/test/test_deleted.py"]
        # Prepare outputs.
        expected_tests = ["a/test/test_other.py"]
        expected_unmapped_files = ["a/test/test_deleted.py"]
        # Run test and check outputs.
        self.helper(pr_files, expected_tests, expected_unmapped_files)

    def test2(self) -> None:
        """
        A modified module selects tests by name and by import.
        """
        # Prepare inputs.
        pr_files = ["a/foo.py"]
        # Prepare outputs.
        expected_tests = [
            "a/test/test_foo.py",
            "a/test/test_foo_bar.py",
            "b/test/test_from_import.py",
            "b/test/test_import.py",
        ]
        expected_unmapped_files: List[str] = []
        # Run test and check outputs.
        self.helper(pr_files, expected_tests, expected_unmapped_files)

    def test3(self) -> None:
        """
        A modified shell script selects the tests referring to it.
        """
        # Prepare inputs.
        pr_files = ["c/run.sh"]
        # Prepare outputs.
        expected_tests = ["b/test/test_script.py"]
        expected_unmapped_files: List[str] = []
        # Run test and check outputs.
        self.helper(pr_files, expected_tests, expected_unmapped_files)

    def test4(self) -> None:
        """
        A golden file selects the test file defining its class.
        """
        # Prepare inputs.
        pr_files = ["a/test/outcomes/TestOther.test1/output/test.txt"]
        # Prepare outputs.
        expected_tests = ["a/test/test_other.py"]
        expected_unmapped_files: List[str] = []
        # Run test and check outputs.
        self.helper(pr_files, expected_tests, expected_unmapped_files)

    def test5(self) -> None:
        """
        A module without matching tests selects the tests next to it.
        """
        # Prepare inputs.
        pr_files = ["a/new_module.py"]
        # Prepare outputs.
        expected_tests = [
            "a/test/test_foo.py",
            "a/test/test_foo_bar.py",
            "a/test/test_other.py",
        ]
        expected_unmapped_files: List[str] = []
        # Run test and check outputs.
        self.helper(pr_files, expected_tests, expected_unmapped_files)

    def test6(self) -> None:
        """
        A `conftest.py` selects all the tests below its dir.
        """
        # Prepare inputs.
        pr_files = ["b/conftest.py"]
        # Prepare outputs.
        expected_tests = [
            "b/test/test_from_import.py",
            "b/test/test_import.py",
            "b/test/test_script.py",
            "b/test/test_unrelated.py",
        ]
        expected_unmapped_files: List[str] = []
        # Run test and check outputs.
        self.helper(pr_files, expected_tests, expected_unmapped_files)

    def test7(self) -> None:
        """
        A documentation file selects no test and is reported.
        """
        # Prepare inputs.
        pr_files = ["a/README.md"]
        # Prepare outputs.
        expected_tests: List[str] = []
        expected_unmapped_files = ["a/README.md"]
        # Run test and check outputs.
        self.helper(pr_files, expected_tests, expected_unmapped_files)
