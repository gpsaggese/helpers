import os
import shlex
import unittest.mock as umock

import helpers.hio as hio
import helpers.hunit_test as hunitest

import dev_scripts_helpers.google.sync_utils as dshgosyut

# #############################################################################
# Test_get_tmp_prefix
# #############################################################################


class Test_get_tmp_prefix(hunitest.TestCase):
    """
    Test `sync_utils.get_tmp_prefix()`.
    """

    def helper(self, input_file: str, script_name: str, expected: str) -> None:
        """
        Get the prefix of the downloaded files and check it.

        :param input_file: path to the local file
        :param script_name: name of the script syncing the file
        :param expected: expected prefix
        """
        # Run test.
        actual = dshgosyut.get_tmp_prefix(input_file, script_name)
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that the downloaded files are in a dir next to the local files.
        """
        self.helper("docs/a.csv", "sync_gsheet", "docs/tmp.sync_gsheet.a/a.csv")

    def test2(self) -> None:
        """
        Test a name with a dot.
        """
        self.helper(
            "docs/a.how_to_guide.md",
            "sync_gdoc",
            "docs/tmp.sync_gdoc.a.how_to_guide/a.how_to_guide.md",
        )


# #############################################################################
# Test__get_status
# #############################################################################


class Test__get_status(hunitest.TestCase):
    """
    Test `sync_utils._get_status()`.
    """

    def helper(self, ext: str, expected: str) -> None:
        """
        Compare two files that differ only for trailing spaces.

        :param ext: extension of the files
        :param expected: expected status
        """
        # Prepare inputs.
        local_file = os.path.join(self.get_scratch_space(), f"local{ext}")
        remote_file = os.path.join(self.get_scratch_space(), f"remote{ext}")
        hio.to_file(local_file, "a \n")
        hio.to_file(remote_file, "a\n")
        # Run test.
        actual = dshgosyut._get_status(local_file, remote_file, "Google Doc")
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that trailing spaces don't matter in Markdown.
        """
        self.helper(".md", "identical")

    def test2(self) -> None:
        """
        Test that trailing spaces are part of a CSV cell.
        """
        self.helper(".csv", "different")


# #############################################################################
# Test__merge_files
# #############################################################################


class Test__merge_files(hunitest.TestCase):
    """
    Test `sync_utils._merge_files()`.
    """

    def test1(self) -> None:
        """
        Test that `vimdiff` opens the downloaded tab read-only.
        """
        # Prepare outputs.
        expected = (
            "vimdiff local.csv remote.csv -c 'wincmd b' "
            "-c 'setlocal readonly nomodifiable' -c 'wincmd t'"
        )
        # Run test.
        with umock.patch.object(dshgosyut.os, "system") as mock_system:
            dshgosyut._merge_files(
                "local.csv", "remote.csv", accept="", dry_run=False
            )
        # Check outputs.
        mock_system.assert_called_once_with(expected)


# #############################################################################
# Test_build_cmd
# #############################################################################


class Test_build_cmd(hunitest.TestCase):
    """
    Test `sync_utils.build_cmd()`.
    """

    def test1(self) -> None:
        """
        Test a URL and a file with characters special for the shell.
        """
        # Prepare inputs.
        url = "https://docs.google.com/document/d/abc/edit?tab=t.1&x=2"
        # Prepare outputs.
        expected = ["to_gdoc.py", "--url", url, "--tabname", "_ALL_"]
        expected += ["--input_file", "my doc.md", "--overwrite"]
        expected += ["--google_auth", "oauth", "-v", "INFO"]
        # Run test.
        with umock.patch.object(
            dshgosyut.hgit,
            "find_file_in_git_tree",
            side_effect=lambda name: name,
        ):
            cmd = dshgosyut.build_cmd(
                "to_gdoc.py", url, "--input_file", "my doc.md", "oauth", "INFO"
            )
        # Check outputs.
        self.assertEqual(shlex.split(cmd), expected)
