import logging
import os
import unicodedata

import pytest

import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hserver as hserver
import helpers.hsystem as hsystem
import helpers.hunit_test as hunitest

_LOG = logging.getLogger(__name__)


# #############################################################################
# Test_gallery
# #############################################################################


@pytest.mark.superslow
@pytest.mark.skipif(
    not hserver.is_host_mac(),
    reason="Run only on a Mac: Docker issues of the dockerized tools elsewhere",
)
class Test_gallery(hunitest.TestCase):
    """
    Test the rendering of the table examples in `gallery.smd`.
    """

    def test1(self) -> None:
        """
        Test that the gallery renders and that the columns fit their content.
        """
        # Prepare inputs.
        exec_file = hgit.find_file_in_git_tree("notes_to_pdf.py")
        in_file = hgit.find_file_in_git_tree("gallery.smd")
        # The scratch dir is inside the repo, as required by `typst --root`.
        scratch_dir = self.get_scratch_space()
        pdf_file = os.path.join(scratch_dir, "gallery.pdf")
        txt_file = os.path.join(scratch_dir, "gallery.txt")
        script_file = os.path.join(scratch_dir, "script.sh")
        # Render with the dockerized `pandoc` and `typst`.
        render_cmd = [
            exec_file,
            f"--input {in_file}",
            f"--output {pdf_file}",
            f"--script {script_file}",
            "--type slides",
            "--toc_type navigation",
            "--skip_action open_pdf",
        ]
        render_cmd = " ".join(render_cmd)
        # Extract the text through `uv`, pinning the version since the text
        # layout can change across versions.
        extract_cmd = [
            "uv run",
            # Do not create a `uv.lock` in the repo.
            "--no-project",
            "--with pymupdf==2.3",
            "python -m pymupdf gettext",
            "-mode layout",
            f"-output {txt_file}",
            pdf_file,
        ]
        extract_cmd = " ".join(extract_cmd)
        # Prepare outputs.
        expected = """
        Instructor: Dr. GP Saggese - gsaggese@umd.edu
                                                                                                              1 / 7
        Table of Content
        – Tables
                                                                                                              2 / 7
        Columns Fit Their Content
        – By default each column is as wide as its content
                   Dimension Data Science                   Decision Science
                   Goal          Predict outcomes           Choose best actions
                   Method        Statistical models, ML Causal models, decision theory
                   Output        Forecast                   Action, uncertainty, expected outcome
                   Data          Observations               Observations + causal structure
                                                                                                              3 / 7
        Short Table
        – A table with little content is narrow and centered
        – bold-first-col: false is for columns of the same kind
                                                 Cause       Effect
                                                 Rain        Wet road
                                                 Price cut More sales
                                                                                                              4 / 7
        Long Cells Wrap
        – A column with long text wraps, and the short columns stay on one line
                   Level         Meaning
                   Predictive Estimates what will happen if the system keeps behaving as it
                                 did when the data was collected
                   Causal        Estimates what will happen if somebody acts on the system
                                 and changes how it behaves
                                                                                                              5 / 7
        Explicit Column Widths
        – col-widths sets the relative size of each column and fills the whole table width,
           here (1fr, 2fr, 1fr)
                   Method               Idea                                       Cost
                   Baseline             Predict the average                        Low
                   Proposed             Model the causal graph                     High
                                                                                                              6 / 7
        Caption, Font Size, and Table Width
        – caption adds a title, size scales the text, and width is the share of the slide that
           the table can use
        Method                               Accuracy                              Speed
        Baseline                             75%                                   Fast
        Proposed                             92%                                   Slow
                                               Table 5: Comparison of two methods
                                                                                                                  7 / 7
        """
        # Run test.
        hsystem.system(render_cmd)
        hsystem.system(extract_cmd)
        actual = hio.from_file(txt_file)
        # Expand ligatures (e.g., in `fit`) and drop page breaks and empty lines.
        actual = unicodedata.normalize("NFKC", actual).replace("\f", "")
        actual = hprint.remove_empty_lines(actual.split("\n"))
        actual = "\n".join(actual)
        # Check outputs.
        self.assert_equal(actual, expected, dedent=True)
