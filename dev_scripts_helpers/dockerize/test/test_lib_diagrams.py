import logging
import os
import re
import unittest.mock as umock
import zlib
from typing import List

import pytest

import helpers.hdbg as hdbg
import helpers.hio as hio
import helpers.hprint as hprint
import helpers.hunit_test as hunitest

import dev_scripts_helpers.dockerize.lib_diagrams as dshdlidi

_LOG = logging.getLogger(__name__)


# #############################################################################
# Test__get_job_script
# #############################################################################


class Test__get_job_script(hunitest.TestCase):
    """
    Test `_get_job_script()`.
    """

    def helper(
        self, code_type: str, expected: str, *, output_format: str = "png"
    ) -> None:
        """
        Test helper for `_get_job_script()`.

        :param code_type: type of the diagram
        :param expected: expected script
        :param output_format: format of the image
        """
        # Prepare inputs.
        job = dshdlidi.RenderJob(
            code_type, "code", "out.png", output_format, 300
        )
        # Run test.
        actual = dshdlidi._get_job_script(
            job, "/app/job/input.txt", "/app/figs/out.png", "/app/job"
        )
        # Check outputs.
        self.assert_equal(actual, expected, dedent=True)

    def test_graphviz(self) -> None:
        """
        Test the script of a Graphviz diagram.
        """
        # Prepare outputs.
        expected = """
        set -e
        dot -T png -Gdpi=300 -o /app/figs/out.png /app/job/input.txt
        """
        # Run test.
        self.helper("graphviz", expected)

    def test_svg(self) -> None:
        """
        Test the script of an SVG diagram.
        """
        # Prepare outputs.
        expected = """
        set -e
        rsvg-convert -d 300 -p 300 -f png -o /app/figs/out.png /app/job/input.txt
        """
        # Run test.
        self.helper("svg", expected)

    def test_tikz(self) -> None:
        """
        Test the script of a TikZ diagram.
        """
        # Prepare outputs.
        expected = """
        set -e
        pdflatex -interaction=nonstopmode -halt-on-error -shell-escape -output-directory=/app/job /app/job/input.txt
        magick -density 300 -quality 95 /app/job/input.pdf /app/figs/out.png
        """
        # Run test.
        self.helper("tikz", expected)

    def test_graphviz_pdf(self) -> None:
        """
        Test the script of a Graphviz diagram rendered as PDF.
        """
        # Prepare outputs.
        expected = """
        set -e
        dot -T svg -o /app/job/output.svg /app/job/input.txt
        rsvg-convert -f pdf -o /app/figs/out.png /app/job/output.svg
        """
        # Run test.
        self.helper("graphviz", expected, output_format="pdf")

    def test_svg_pdf(self) -> None:
        """
        Test the script of an SVG diagram rendered as PDF.
        """
        # Prepare outputs.
        expected = """
        set -e
        rsvg-convert -f pdf -o /app/figs/out.png /app/job/input.txt
        """
        # Run test.
        self.helper("svg", expected, output_format="pdf")

    def test_tikz_pdf(self) -> None:
        """
        Test that the PDF of a TikZ diagram is used without conversion.
        """
        # Prepare outputs.
        expected = """
        set -e
        pdflatex -interaction=nonstopmode -halt-on-error -shell-escape -output-directory=/app/job /app/job/input.txt
        cp /app/job/input.pdf /app/figs/out.png
        """
        # Run test.
        self.helper("tikz", expected, output_format="pdf")


# #############################################################################
# Test__get_batch_script
# #############################################################################


class Test__get_batch_script(hunitest.TestCase):
    """
    Test `_get_batch_script()`.
    """

    def helper(self, num_threads: str, expected_num_jobs: str) -> None:
        """
        Test helper for `_get_batch_script()`.

        :param num_threads: requested number of threads
        :param expected_num_jobs: expected value of `xargs -P`
        """
        # Run test.
        actual = dshdlidi._get_batch_script(["/app/0", "/app/1"], num_threads)
        # Check outputs.
        expected = (
            r"""printf '%s\0' /app/0 /app/1 |"""
            f" xargs -0 -n 1 -P {expected_num_jobs}"
            """ bash -c 'bash "$1/job.sh" > "$1/log.txt" 2>&1;"""
            """ echo $? > "$1/status.txt"' _\n"""
        )
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that serial execution runs one job at a time.
        """
        self.helper("serial", "1")

    def test2(self) -> None:
        """
        Test that the requested number of jobs is used.
        """
        self.helper("4", "4")

    def test3(self) -> None:
        """
        Test that -1 uses all the CPUs of the container.
        """
        self.helper("-1", "$(nproc)")

    def test4(self) -> None:
        """
        Test that an invalid number of threads is rejected.
        """
        # Run test.
        with self.assertRaises(AssertionError) as cm:
            dshdlidi._get_batch_script(["/app/0"], "0")
        # Check outputs.
        self.assertIn("num_threads must be", str(cm.exception))


# #############################################################################
# Test__select_container
# #############################################################################


class Test__select_container(hunitest.TestCase):
    """
    Test `_select_container()`.
    """

    def helper(self, code_types: List[str], expected: str) -> None:
        """
        Test helper for `_select_container()`.

        :param code_types: types of the diagrams in the batch
        :param expected: expected prefix of the container image
        """
        # Prepare inputs.
        jobs = [
            dshdlidi.RenderJob(code_type, "code", "out.png", "png", 300)
            for code_type in code_types
        ]
        # Run test.
        actual, _ = dshdlidi._select_container(jobs)
        # Check outputs.
        self.assert_equal(actual, expected)

    def test1(self) -> None:
        """
        Test that Graphviz and SVG diagrams don't need the TeX image.
        """
        self.helper(["graphviz", "svg"], "tmp.diagrams")

    def test2(self) -> None:
        """
        Test that one TeX diagram selects the TeX image for the whole batch.
        """
        self.helper(["graphviz", "tikz"], "tmp.diagrams_tex")


# #############################################################################
# Test_run_dockerized_render_batch1
# #############################################################################


class Test_run_dockerized_render_batch1(hunitest.TestCase):
    """
    Test `run_dockerized_render_batch()`.

    The container is replaced by a fake, since it needs a container engine.
    """

    def helper(self, code_txts: List[str], *, failed_jobs: int = 0) -> List[str]:
        """
        Render one batch with one job per code, with a fake container.

        :param code_txts: code of each diagram
        :param failed_jobs: number of leading jobs that the container fails
        :return: names of the images rendered by the container
        """
        out_dir = self.get_scratch_space()
        jobs = [
            dshdlidi.RenderJob(
                "graphviz",
                code_txt,
                os.path.join(out_dir, f"doc.{idx}.png"),
                "png",
                300,
                source=f"doc.md: diagram {idx}",
            )
            for idx, code_txt in enumerate(code_txts, start=1)
        ]
        rendered: List[str] = []
        prepare_job_dir = dshdlidi._prepare_job_dir

        def _prepare_and_record_job_dir(
            job: dshdlidi.RenderJob, job_dir: str
        ) -> None:
            prepare_job_dir(job, job_dir)
            hio.to_file(os.path.join(job_dir, "job.txt"), job.out_img_path)

        def _fake_run_container(
            batch_script_path: str, *args: str, **kwargs: bool
        ) -> None:
            batch_dir = os.path.dirname(batch_script_path)
            job_dirs = sorted(
                os.path.join(batch_dir, name)
                for name in os.listdir(batch_dir)
                if name.isdigit()
            )
            for idx, job_dir in enumerate(job_dirs):
                out_img_path = hio.from_file(os.path.join(job_dir, "job.txt"))
                status = "1" if idx < failed_jobs else "0"
                if status == "0":
                    # The fake image is the code of the diagram.
                    code_txt = hio.from_file(os.path.join(job_dir, "input.txt"))
                    hio.to_file(os.path.join(job_dir, "output.png"), code_txt)
                    rendered.append(os.path.basename(out_img_path))
                hio.to_file(os.path.join(job_dir, "status.txt"), status)

        # The batch dir is created relative to the current dir.
        with (
            umock.patch.object(
                dshdlidi, "_prepare_job_dir", _prepare_and_record_job_dir
            ),
            umock.patch.object(dshdlidi, "_run_container", _fake_run_container),
            umock.patch.object(
                dshdlidi, "_convert_to_container_path", lambda path: path
            ),
            umock.patch.object(
                dshdlidi,
                "_WORK_DIR",
                os.path.join(self.get_scratch_space(), "work"),
            ),
        ):
            dshdlidi.run_dockerized_render_batch(jobs)
        return rendered

    def test1(self) -> None:
        """
        Test that an unchanged diagram is not rendered again, unlike a changed
        one.
        """
        # Run test.
        first = self.helper(["a", "b"])
        second = self.helper(["a", "b"])
        third = self.helper(["a", "c"])
        # Check outputs.
        actual = str([first, second, third])
        expected = "[['doc.1.png', 'doc.2.png'], [], ['doc.2.png']]"
        self.assert_equal(actual, expected)

    def test2(self) -> None:
        """
        Test that going back to a previous version renders the image again.
        """
        # Run test.
        results = [self.helper([code_txt]) for code_txt in ("a", "b", "a")]
        # Check outputs.
        actual = str(results)
        expected = "[['doc.1.png'], ['doc.1.png'], ['doc.1.png']]"
        self.assert_equal(actual, expected)

    def test3(self) -> None:
        """
        Test that every failed job is reported and the others are rendered.
        """
        # Run test.
        with self.assertRaises(RuntimeError) as cm:
            self.helper(["a", "b", "c"], failed_jobs=2)
        # Check outputs.
        actual = str(cm.exception)
        for expected in (
            "Failed to render 2 diagrams",
            "doc.md: diagram 1",
            "doc.md: diagram 2",
        ):
            self.assertIn(expected, actual)
        self.assertNotIn("doc.md: diagram 3", actual)
        # Only the successful job is up to date on the next run.
        self.assert_equal(
            str(self.helper(["a", "b", "c"])),
            "['doc.1.png', 'doc.2.png']",
        )

    def test4(self) -> None:
        """
        Test that a failed rendering keeps the previous image.
        """
        # Prepare inputs.
        self.helper(["a"])
        # Run test.
        with self.assertRaises(RuntimeError):
            self.helper(["b"], failed_jobs=1)
        # Check outputs.
        out_img_path = os.path.join(self.get_scratch_space(), "doc.1.png")
        self.assert_equal(hio.from_file(out_img_path), "a")
        # The image is still up to date with the previous code.
        self.assert_equal(str(self.helper(["a"])), "[]")


# #############################################################################
# Test_run_dockerized_render_batch2
# #############################################################################


class Test_run_dockerized_render_batch2(hunitest.TestCase):
    """
    Test `run_dockerized_render_batch()` in a real container.
    """

    @pytest.mark.slow
    def test1(self) -> None:
        """
        Test that Graphviz and TikZ diagrams are rendered in one container.
        """
        # Prepare inputs.
        out_dir = self.get_scratch_space()
        tikz_code = hprint.dedent(
            r"""
            \documentclass{standalone}
            \usepackage{tikz}
            \begin{document}
            \begin{tikzpicture}
            \draw (0,0) -- (1,1);
            \end{tikzpicture}
            \end{document}
            """
        )
        jobs = [
            dshdlidi.RenderJob(
                "graphviz",
                "digraph { A -> B }",
                os.path.join(out_dir, "figs/doc.1.png"),
                "png",
                300,
            ),
            dshdlidi.RenderJob(
                "tikz",
                tikz_code,
                os.path.join(out_dir, "figs/doc.2.png"),
                "png",
                300,
            ),
        ]
        # Run test.
        dshdlidi.run_dockerized_render_batch(jobs)
        # Check outputs.
        for job in jobs:
            with open(job.out_img_path, "rb") as f:
                self.assertEqual(f.read(4), b"\x89PNG")

    @pytest.mark.slow
    def test2(self) -> None:
        """
        Test that serial and parallel runs produce the same images.
        """
        # Prepare inputs.
        out_dir = self.get_scratch_space()
        results = []
        for num_threads in ("serial", "4"):
            jobs = [
                dshdlidi.RenderJob(
                    "graphviz",
                    f"digraph {{ A -> B{idx} }}",
                    os.path.join(out_dir, num_threads, f"doc.{idx}.png"),
                    "png",
                    300,
                )
                for idx in range(4)
            ]
            # Run test.
            dshdlidi.run_dockerized_render_batch(jobs, num_threads=num_threads)
            images = []
            for job in jobs:
                with open(job.out_img_path, "rb") as f:
                    images.append(f.read())
            results.append(images)
        # Check outputs.
        self.assertEqual(results[0], results[1])

    @pytest.mark.slow
    def test3(self) -> None:
        """
        Test that two jobs failing in parallel are both reported.
        """
        # Prepare inputs.
        out_dir = self.get_scratch_space()
        codes = ["not a graph {", "digraph { A -> B }", "also not a graph {"]
        jobs = [
            dshdlidi.RenderJob(
                "graphviz",
                code,
                os.path.join(out_dir, f"doc.{idx}.png"),
                "png",
                300,
                source=f"doc.md: diagram {idx}",
            )
            for idx, code in enumerate(codes, start=1)
        ]
        # Run test.
        with self.assertRaises(RuntimeError) as cm:
            dshdlidi.run_dockerized_render_batch(jobs, num_threads="3")
        # Check outputs.
        actual = str(cm.exception)
        self.assertIn("Failed to render 2 diagrams", actual)
        self.assertNotIn("doc.md: diagram 2", actual)
        self.assertTrue(os.path.exists(jobs[1].out_img_path))

    @pytest.mark.slow
    def test4(self) -> None:
        """
        Test that the aspect ratio of a Graphviz PDF matches the one of the SVG.
        """
        # Prepare inputs.
        out_dir = self.get_scratch_space()
        code = "digraph { rankdir=LR; subgraph cluster_a { A -> B -> C } }"
        jobs = [
            dshdlidi.RenderJob(
                "graphviz",
                code,
                os.path.join(out_dir, f"doc.1.{output_format}"),
                output_format,
                300,
            )
            for output_format in ("svg", "pdf")
        ]
        # Run test.
        dshdlidi.run_dockerized_render_batch(jobs)
        # Check outputs.
        svg_txt = hio.from_file(jobs[0].out_img_path)
        match = re.search(
            r'<svg width="([\d.]+)pt" height="([\d.]+)pt"', svg_txt
        )
        match = hdbg.dassert_re_match(match, "No size in the SVG")
        svg_ratio = float(match.group(1)) / float(match.group(2))
        with open(jobs[1].out_img_path, "rb") as f:
            data = f.read()
        # The page size can be inside a compressed object stream.
        chunks = [data] + [
            zlib.decompressobj().decompress(stream)
            for stream in re.findall(
                rb"stream\r?\n(\x78.*?)endstream", data, re.DOTALL
            )
        ]
        match = re.search(
            rb"/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)", b"".join(chunks)
        )
        match = hdbg.dassert_re_match(match, "No page size in the PDF")
        pdf_ratio = float(match.group(1)) / float(match.group(2))
        self.assertAlmostEqual(pdf_ratio / svg_ratio, 1.0, delta=0.01)
