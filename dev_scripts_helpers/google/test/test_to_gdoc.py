import os

import helpers.hgoogle_docs_api as hgodoapi
import helpers.hio as hio
import helpers.hunit_test as hunitest

import dev_scripts_helpers.google.to_gdoc as dshgotogd

# #############################################################################
# Test__read_input_files
# #############################################################################


class Test__read_input_files(hunitest.TestCase):
    """
    Test `to_gdoc._read_input_files()`.
    """

    def test1(self) -> None:
        """
        Test that all the tab files are read in the order of their position.
        """
        # Prepare inputs.
        scratch_dir = self.get_scratch_space()
        hio.to_file(os.path.join(scratch_dir, "doc.1.Second.md"), "b")
        hio.to_file(os.path.join(scratch_dir, "doc.0.a%2Fb.md"), "a")
        hio.to_file(os.path.join(scratch_dir, "other.md"), "c")
        input_file = os.path.join(scratch_dir, "doc.md")
        # Prepare outputs.
        expected = [("a/b", "a"), ("Second", "b")]
        # Run test.
        actual = list(dshgotogd._read_input_files(input_file, "_ALL_").items())
        # Check outputs.
        self.assertEqual(actual, expected)


# #############################################################################
# Test__check_target_tabs
# #############################################################################


class Test__check_target_tabs(hunitest.TestCase):
    """
    Test `to_gdoc._check_target_tabs()`.
    """

    def test1(self) -> None:
        """
        Test that an existing tab is not replaced without overwrite.
        """
        # Prepare inputs.
        tabs = [hgodoapi.GdocTab("t.0", "Notes", 0, 2)]
        # Run test and check outputs.
        with self.assertRaises(AssertionError) as cm:
            dshgotogd._check_target_tabs(tabs, ["Notes"], False)
        self.assertIn("use --overwrite", str(cm.exception))
