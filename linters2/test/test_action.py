import os
from typing import List

import helpers.hio as hio
import helpers.hunit_test as hunitest

import linters2.action as liaction

# #############################################################################
# _FixedLintsAction
# #############################################################################


class _FixedLintsAction(liaction.Action):
    """
    Action that returns one fixed lint per file.
    """

    def check_if_possible(self) -> bool:
        return True

    def _execute(self, file_name: str, pedantic: int) -> List[str]:
        lints = [f"{file_name}:1: fixed lint (pedantic={pedantic})"]
        return lints


# #############################################################################
# Test_Action1
# #############################################################################


class Test_Action1(hunitest.TestCase):
    def _write_file(self, file_name: str) -> str:
        """
        Write an empty file in the scratch dir and return its path.
        """
        scratch_dir = self.get_scratch_space()
        file_path = os.path.join(scratch_dir, file_name)
        hio.to_file(file_path, "")
        return file_path

    def test_execute1(self) -> None:
        """
        Check that `execute()` returns the lints of `_execute()`.
        """
        # Prepare inputs.
        file_path = self._write_file("file.py")
        action = _FixedLintsAction()
        # Run test.
        actual = action.execute(file_path, pedantic=1)
        # Check outputs.
        expected = [f"{file_path}:1: fixed lint (pedantic=1)"]
        self.assertEqual(actual, expected)

    def test_skip_if_not_py1(self) -> None:
        """
        Check that only the non-Python files are skipped.
        """
        # Prepare inputs.
        action = _FixedLintsAction()
        py_file = self._write_file("file.py")
        md_file = self._write_file("file.md")
        # Run test and check outputs.
        self.assertFalse(action.skip_if_not_py(py_file))
        self.assertTrue(action.skip_if_not_py(md_file))

    def test_skip_if_not_ipynb1(self) -> None:
        """
        Check that only the non-notebook files are skipped.
        """
        # Prepare inputs.
        action = _FixedLintsAction()
        # Run test and check outputs.
        self.assertFalse(action.skip_if_not_ipynb("file.ipynb"))
        self.assertTrue(action.skip_if_not_ipynb("file.py"))

    def test_skip_if_not_markdown1(self) -> None:
        """
        Check that only the non-Markdown files are skipped.
        """
        # Prepare inputs.
        action = _FixedLintsAction()
        # Run test and check outputs.
        self.assertFalse(action.skip_if_not_markdown("file.md"))
        self.assertTrue(action.skip_if_not_markdown("file.txt"))

    def test_skip_if_not_py_or_ipynb1(self) -> None:
        """
        Check that only the files that are neither Python nor notebooks are
        skipped.
        """
        # Prepare inputs.
        action = _FixedLintsAction()
        py_file = self._write_file("file.py")
        # Run test and check outputs.
        self.assertFalse(action.skip_if_not_py_or_ipynb(py_file))
        self.assertFalse(action.skip_if_not_py_or_ipynb("file.ipynb"))
        self.assertTrue(action.skip_if_not_py_or_ipynb("file.md"))
