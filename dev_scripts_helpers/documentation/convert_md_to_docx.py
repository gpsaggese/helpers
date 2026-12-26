#!/usr/bin/env python

"""
Convert a markdown file to a Word docx file using `pandoc`.

The script removes comments (`//`, `%%`, `<!-- -->`, `/* */`) outside code
blocks before the conversion, so TODOs and notes don't end up in the document.
Images are resolved relative to the directory of the input file.

# Usage Example

- Convert a markdown file to a docx file with the same name:
> convert_md_to_docx.py --input theory_store/theory_store_applications.md

- Convert with a table of contents and a custom Word style template:
> convert_md_to_docx.py \
    --input notes.md \
    --output notes.docx \
    --toc \
    --reference_doc template.docx

- Generate the default Word style template to customize:
> pandoc -o template.docx --print-default-data-file reference.docx
"""

import argparse
import logging
import os
from typing import List

import helpers.hdbg as hdbg
import helpers.hio as hio
import helpers.hmarkdown_comments as hmarcomm
import helpers.hparser as hparser
import helpers.hselect_input_output as hseinout

import dev_scripts_helpers.dockerize.lib_pandoc as dshdlipa

_LOG = logging.getLogger(__name__)


def _remove_comments(lines: List[str]) -> List[str]:
    """
    Remove the comment lines and blocks outside code blocks.

    :param lines: lines of the markdown file
    :return: lines without comments
    """
    lines_out = []
    in_code_block = False
    in_skip_block = False
    for line in lines:
        # Keep the code blocks unchanged.
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
        if in_code_block or line.strip().startswith("```"):
            lines_out.append(line)
            continue
        # Skip the comment blocks.
        do_continue, in_skip_block = hmarcomm.process_comment_block(
            line, in_skip_block
        )
        if do_continue:
            continue
        # Skip the single line comments.
        if line.lstrip().startswith(r"//") or line.lstrip().startswith(r"%%"):
            continue
        lines_out.append(line)
    return lines_out


# #############################################################################


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    # The output defaults to the input file with the `.docx` extension.
    hseinout.add_input_output_args(parser, in_required=True, out_required=False)
    parser.add_argument(
        "--toc",
        action="store_true",
        help="Add a table of contents at the beginning of the document",
    )
    parser.add_argument(
        "--reference_doc",
        action="store",
        default="",
        type=str,
        help="Word file whose styles (fonts, headings) are used for the output",
    )
    parser.add_argument(
        "--keep_comments",
        action="store_true",
        help="Keep the comments (e.g., `// TODO`) in the output",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace the output file if it already exists",
    )
    dshdlipa.add_pandoc_backend_arg(parser)
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    md_file = args.input
    hdbg.dassert_file_exists(md_file)
    hdbg.dassert_file_extension(md_file, "md")
    docx_file = args.output or os.path.splitext(md_file)[0] + ".docx"
    hdbg.dassert_file_extension(docx_file, "docx")
    if os.path.exists(docx_file):
        hdbg.dassert(
            args.overwrite,
            "Output file '%s' already exists (use --overwrite to replace)",
            docx_file,
        )
    hio.create_enclosing_dir(docx_file, incremental=True)
    # Save the preprocessed markdown next to the input, so that it is inside
    # the Docker mount and the relative image paths still resolve.
    md_dir = os.path.dirname(os.path.abspath(md_file))
    tmp_md_file = os.path.join(md_dir, "tmp.convert_md_to_docx.md")
    lines = hio.from_file(md_file).split("\n")
    if not args.keep_comments:
        lines = _remove_comments(lines)
    hio.to_file(tmp_md_file, "\n".join(lines))
    # Build the pandoc command.
    cmd = [
        f"pandoc {tmp_md_file}",
        f"--output {docx_file}",
        f"--resource-path {md_dir}",
        "-f markdown -t docx --standalone",
    ]
    if args.toc:
        cmd.append("--toc")
    if args.reference_doc:
        hdbg.dassert_file_exists(args.reference_doc)
        cmd.append(f"--reference-doc {args.reference_doc}")
    cmd = " ".join(cmd)
    container_type = "pandoc_only"
    dshdlipa.run_pandoc(cmd, container_type, args.pandoc_backend)
    _LOG.info("Converted '%s' to '%s'", md_file, docx_file)


if __name__ == "__main__":
    _main(_parse())
