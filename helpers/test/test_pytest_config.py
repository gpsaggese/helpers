import os
import sys
from typing import Tuple

import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

# #############################################################################
# Test_pytest_config1
# #############################################################################


class Test_pytest_config1(hunitest.TestCase):
    """
    Test the pytest config of the repo: `pytest.ini` and `conftest.py`.
    """

    def _write_test_file(self, file_name: str, txt: str) -> str:
        """
        Write a test file in the scratch space.

        :param file_name: name of the test file, e.g., `test_fake.py`
        :param txt: code of the test file
        :return: path to the test file
        """
        file_path = os.path.join(self.get_scratch_space(), file_name)
        hio.to_file(file_path, hprint.dedent(txt))
        return file_path

    def _run_pytest(self, pytest_args: str) -> Tuple[int, str]:
        """
        Run pytest from the root of the repo in a subprocess.

        The repo root holds `pytest.ini` and `conftest.py`, so the subprocess
        uses the config of the repo.

        :param pytest_args: arguments to pass to pytest
        :return: exit code and output of pytest
        """
        root_dir = hgit.get_client_root(False)
        cmd = (
            f"cd {root_dir} && {sys.executable} -m pytest -p no:cacheprovider"
            f" {pytest_args}"
        )
        rc, output = hsystem.system_to_string(cmd, abort_on_error=False)
        return rc, output

    def test1(self) -> None:
        """
        Test that a misspelled marker fails the collection.
        """
        # Prepare inputs.
        txt = """
        import pytest

        @pytest.mark.misspelled
        def test_fake() -> None:
            pass
        """
        test_file_path = self._write_test_file("test_misspelled.py", txt)
        # Run test.
        rc, output = self._run_pytest(test_file_path)
        # Check outputs.
        self.assertNotEqual(rc, 0)
        self.assertIn("'misspelled' not found in `markers`", output)

    def test2(self) -> None:
        """
        Test that `--dbg` without `-s` stops with a usage error.
        """
        # Prepare inputs.
        txt = """
        def test_fake() -> None:
            pass
        """
        test_file_path = self._write_test_file("test_dbg_no_s.py", txt)
        # Run test.
        rc, output = self._run_pytest(f"--dbg {test_file_path}")
        # Check outputs: pytest exits with 4 on a usage error.
        self.assertEqual(rc, 4)
        self.assertIn("--dbg and --dbg_verbosity need -s", output)

    def test3(self) -> None:
        """
        Test that `--dbg` with `-s` runs the tests.
        """
        # Prepare inputs.
        txt = """
        def test_fake() -> None:
            pass
        """
        test_file_path = self._write_test_file("test_dbg_with_s.py", txt)
        # Run test.
        rc, output = self._run_pytest(f"-s --dbg {test_file_path}")
        # Check outputs.
        self.assertEqual(rc, 0)
        self.assertNotIn("need -s", output)
