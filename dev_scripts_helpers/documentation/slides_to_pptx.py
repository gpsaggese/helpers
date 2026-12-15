#!/usr/bin/env python

"""
Convert slides in the `.slides.md` format into an editable PowerPoint deck.

Typst and LaTeX render only PDF, and the pandoc PPTX writer drops raw Typst /
LaTeX, so the slides are first rewritten as plain pandoc markdown:
- The `// key=value` header lines become the title slide
- The `* Title` slide headers become `## Title`
- The `@text@` labels become bold labels, with the same colors as the PDF
- The `#styled-table(...)` Typst blocks become markdown pipe tables
- The Graphviz (and other) code blocks become PNG images (`render_images.py`)

Then `pandoc -t pptx` builds the deck, and the label colors are applied to the
PPTX XML, since pandoc can't color text in PPTX.

# Usage Example

- Build the PPTX deck:
> slides_to_pptx.py \
    --input lecture.slides.md \
    --output lecture.slides.pptx

- Build the PPTX deck with a logo on the top right of the slides:
> slides_to_pptx.py \
    --input lecture.slides.md \
    --output lecture.slides.pptx \
    --logo logo.svg

- Build the PPTX deck with the layout and theme of an existing deck:
> slides_to_pptx.py \
    --input lecture.slides.md \
    --output lecture.slides.pptx \
    --reference_doc template.pptx

- Write only the template used by default, e.g., to edit it in PowerPoint:
> slides_to_pptx.py \
    --only_reference_doc \
    --output reference.pptx

Import as:

import dev_scripts_helpers.documentation.slides_to_pptx as dshdstpp
"""

import argparse
import functools
import json
import logging
import math
import os
import re
import shutil
import zipfile
from typing import Callable, Dict, List, Optional, Tuple

import helpers.hdbg as hdbg
import helpers.hgit as hgit
import helpers.hio as hio
import helpers.hmarkdown as hmarkdo
import helpers.hmarkdown_toc as hmartoc
import helpers.hparser as hparser
import helpers.hsystem as hsystem

_LOG = logging.getLogger(__name__)

# #############################################################################
# Constants
# #############################################################################


# Map the header keys of the `.slides.md` file to the pandoc metadata keys.
_HEADER_TO_METADATA = {
    "lesson_title": "title",
    "course_title": "subtitle",
    "Authors": "author",
}

# Hex colors of the `@text@` labels, matching the Typst rendering of the PDF
# (see `_MD_COLORS_TYPST_MAPPING` in `helpers/hmarkdown_coloring.py`).
_LABEL_COLORS = {
    "red": "FF4136",
    "orange": "FF851B",
    "green": "2ECC40",
    # Name of `green` in the LaTeX palette used by `_colorize_labels()`.
    "darkgreen": "2ECC40",
    "teal": "39CCCC",
    "cyan": "00FFFF",
    "blue": "0074D9",
    "violet": "8B00FF",
    "magenta": "FF00FF",
    "brown": "8B4513",
    "olive": "3D9970",
    "gray": "AAAAAA",
    "darkgray": "A9A9A9",
    "black": "000000",
}

# Scale of the font sizes of the default pandoc template, so that the text of
# the dense slides fits (e.g., body text from 24pt to 18pt).
_FONT_SCALE = 3 / 4

# Color of plain `**text**` bold, matching the Typst `luma(30%)` semibold.
_BOLD_COLOR = "4D4D4D"

# Color of the slide titles and of the line below them, matching the Typst
# theme (see `pandoc_touying.typ`).
_TITLE_COLOR = "003366"

# Width of the line below the slide titles, in EMU (i.e., 2pt).
_TITLE_LINE_WIDTH = 25400

# Distance of the line below the slide titles from the top of the slide, and
# gap between the line and the title / logo above it / text below it, in EMU
# (914400 per inch, i.e., 0.875in and 0.1in).
_TITLE_LINE_Y = 800100
_HEADER_GAP = 91440

# Distance of the bottom of the text area from the bottom of the slide, in EMU
# (i.e., 0.25in).
_BODY_BOTTOM_MARGIN = 228600

# Layouts of the pandoc template without placeholders in the body area.
_LAYOUTS_WITHOUT_BODY = ("Title Slide", "Section Header")

# Color of the optional logo on the top right of the slides.
_LOGO_COLOR = "000000"

# Font size of the text in the tables, in hundredths of a point (i.e., 11pt).
_TABLE_FONT_SIZE = 1100

# EMU (English Metric Units, the PPTX unit of length) in a point.
_EMU_PER_POINT = 12700

# Default margins of a table cell in PowerPoint, in EMU (0.1in and 0.05in).
_CELL_MARGIN_X = 91440
_CELL_MARGIN_Y = 45720

# A label is carried through pandoc as a strikeout `~~<color>|<text>~~`, since
# strikeout is not used in the slides and survives in the PPTX XML, e.g.,
# `<a:rPr strike="sngStrike" /><a:t>red|Problem</a:t>`.
_LABEL_MARKER_REGEX = re.compile(
    r"""
    <a:rPr
    (?P<attrs>[^>]*?)       # run properties before the strikeout
    \sstrike="sngStrike"
    (?P<attrs2>[^>]*?)      # run properties after the strikeout
    \s*/>
    <a:t>
    (?P<color>[a-z]+)       # color name, e.g., `red`
    \|
    (?P<text>[^<]*)         # text of the label
    </a:t>
    """,
    re.VERBOSE,
)


# #############################################################################
# Markdown conversion
# #############################################################################


def _extract_metadata(lines: List[str]) -> Tuple[Dict[str, str], List[str]]:
    """
    Extract the `// key=value` lines at the top of the file as pandoc metadata.

    :param lines: lines of the `.slides.md` file
    :return: pandoc metadata (e.g., `{"title": ...}`) and the remaining lines
    """
    metadata: Dict[str, str] = {}
    idx = 0
    while idx < len(lines):
        m = re.match(r"^//\s*(\w+)=(.*)$", lines[idx])
        if not m:
            break
        key, value = m.group(1), m.group(2).strip()
        if key in _HEADER_TO_METADATA:
            metadata[_HEADER_TO_METADATA[key]] = value
        idx += 1
    return metadata, lines[idx:]


def _remove_comments(lines: List[str]) -> List[str]:
    """
    Remove the `// ...` comment lines outside fenced code blocks.

    :param lines: lines of the slides
    :return: lines without comments
    """
    out: List[str] = []
    in_code_block = False
    for line in lines:
        if line.startswith("```"):
            in_code_block = not in_code_block
        if not in_code_block and line.startswith("//"):
            continue
        out.append(line)
    return out


def _styled_table_to_markdown(block: List[str]) -> List[str]:
    """
    Convert a Typst `#styled-table(...)` block into a markdown pipe table.

    E.g.,
    ```
    #styled-table(
      headers: ("Measure", "Signal"),
      rows: (
        ("Correct direction", "65.3%"),
      ),
    )
    ```
    becomes
    ```
    | Measure | Signal |
    |---|---|
    | Correct direction | 65.3% |
    ```

    :param block: lines inside the ```` ```{=typst} ```` fence
    :return: lines of the markdown table
    """
    string_regex = r'"((?:[^"\\]|\\.)*)"'
    headers: List[str] = []
    rows: List[List[str]] = []
    in_rows = False
    for line in block:
        stripped = line.strip()
        if stripped.startswith("headers:"):
            headers = re.findall(string_regex, stripped)
        elif stripped.startswith("rows:"):
            in_rows = True
        elif in_rows and stripped.startswith("("):
            rows.append(re.findall(string_regex, stripped))
        elif in_rows and stripped.startswith(")"):
            in_rows = False
    hdbg.dassert_lt(0, len(headers), "Can't find the headers in:\n%s", block)

    def _to_row(cells: List[str]) -> str:
        cells = [cell.replace("|", r"\|") for cell in cells]
        row = "| " + " | ".join(cells) + " |"
        return row

    out = [_to_row(headers), "|" + "---|" * len(headers)]
    for row in rows:
        hdbg.dassert_eq(len(row), len(headers), "Invalid row: %s", row)
        out.append(_to_row(row))
    return out


def _convert_typst_blocks(lines: List[str]) -> List[str]:
    """
    Convert the ```` ```{=typst} ```` blocks into markdown.

    Only `#styled-table(...)` blocks are supported, the other blocks are
    dropped with a warning, since the PPTX writer ignores raw Typst.

    :param lines: lines of the slides
    :return: lines with the Typst blocks converted
    """
    out: List[str] = []
    block: List[str] = []
    in_typst_block = False
    for line in lines:
        if not in_typst_block and line.strip() == "```{=typst}":
            in_typst_block = True
            block = []
        elif in_typst_block and line.strip() == "```":
            in_typst_block = False
            if any(row.strip().startswith("#styled-table(") for row in block):
                out.extend(_styled_table_to_markdown(block))
            else:
                _LOG.warning("Dropping unsupported Typst block:\n%s", block)
        elif in_typst_block:
            block.append(line)
        else:
            out.append(line)
    hdbg.dassert(not in_typst_block, "Unterminated Typst block")
    return out


def _colorize_labels(txt: str) -> str:
    """
    Replace the `@text@` labels with strikeout markers `~~<color>|<text>~~`.

    The colors are assigned per slide by the same function used for the PDF.

    :param txt: text of the slides
    :return: text with the markers
    """

    def _colorize_slide(slide_text: List[str], **kwargs: object) -> List[str]:
        _ = kwargs
        slide_txt = hmarkdo.colorize_bullet_points_in_slide(
            "\n".join(slide_text), "latex", use_abbreviations=False
        )
        return slide_txt.split("\n")

    txt = hmarkdo.process_slides(txt, _colorize_slide)
    txt = _textcolor_to_markers(txt)
    return txt


def _textcolor_to_markers(txt: str) -> str:
    """
    Replace the LaTeX colored bold with strikeout markers `~~<color>|<text>~~`.

    E.g., `**\\textcolor{red}{Problem}**` -> `~~red|Problem~~`.

    :param txt: text of the slides
    :return: text with the markers
    """
    txt = re.sub(r"\*\*\\textcolor\{(\w+)\}\{(.+?)\}\*\*", r"~~\1|\2~~", txt)
    hdbg.dassert_not_in("\\textcolor", txt)
    return txt


def _add_navigation_slides(txt: str) -> str:
    """
    Replace each `#` / `##` header with a "Table of Content" slide.

    The slide lists all the headers and highlights the current one in red bold
    italic, as `notes_to_pdf.py --toc_type navigation` does for the PDF.
    Otherwise pandoc turns a header above the slide level into a section slide
    with only the title.

    :param txt: text of the slides, with `* Title` slide headers
    :return: text with the navigation slides as `## Table of Content` slides
    """
    # Use the same settings as `--toc_type navigation` in `preprocess_notes.py`.
    max_level = 2
    expand_all = True
    output_format = "latex"
    lines = hmartoc.add_navigation_slides(
        txt.split("\n"),
        max_level,
        expand_all,
        output_format,
        sanity_check=True,
    )
    txt = "\n".join(lines)
    # The navigation slides use level 4, while the PPTX slide level is 2.
    txt = re.sub(
        r"^#### Table of Content$",
        "## Table of Content",
        txt,
        flags=re.MULTILINE,
    )
    # Mark the current header, e.g., `_**\textcolor{red}{Plan}**_` ->
    # `_~~red|Plan~~_`.
    txt = _textcolor_to_markers(txt)
    return txt


def _convert_to_pandoc_markdown(txt: str) -> str:
    """
    Convert the text of a `.slides.md` file into pandoc markdown for PPTX.

    :param txt: text of the `.slides.md` file
    :return: pandoc markdown with a YAML metadata block
    """
    lines = txt.split("\n")
    metadata, lines = _extract_metadata(lines)
    lines = _remove_comments(lines)
    lines = _convert_typst_blocks(lines)
    txt = _colorize_labels("\n".join(lines))
    txt = _add_navigation_slides(txt)
    # Convert the slide titles, e.g., `* Plan` -> `## Plan`.
    out: List[str] = []
    in_code_block = False
    for line in txt.split("\n"):
        if line.startswith("```"):
            in_code_block = not in_code_block
        if not in_code_block:
            line = re.sub(r"^\* (.+)$", r"## \1", line)
        out.append(line)
    # Add the metadata for the title slide, quoting the values as JSON strings,
    # which are valid YAML.
    yaml_lines = [f"{key}: {json.dumps(val)}" for key, val in metadata.items()]
    out = ["---"] + yaml_lines + ["---", ""] + out
    txt = "\n".join(out)
    return txt


def _remove_html_comments(txt: str) -> str:
    """
    Remove the `<!-- ... -->` lines left by `render_images.py`.

    pandoc treats these lines as raw blocks, i.e., as text: a column with the
    commented code followed by the image is "text followed by non-text", which
    makes pandoc pick the "Comparison" layout instead of "Two Content", putting
    the text of the other column in a small header box above the title.

    :param txt: rendered pandoc markdown
    :return: text without the HTML comment lines
    """
    lines = [
        line
        for line in txt.split("\n")
        if not re.match(r"^\s*<!--.*-->\s*$", line)
    ]
    txt = "\n".join(lines)
    return txt


# #############################################################################
# PPTX post-processing
# #############################################################################


def _color_run(color_hex: str) -> str:
    """
    Return the XML closing the properties of a run with the given color.

    :param color_hex: color, e.g., `FF4136`
    :return: XML, e.g., `<a:solidFill>...</a:solidFill></a:rPr>`
    """
    ret = (
        f'<a:solidFill><a:srgbClr val="{color_hex}" /></a:solidFill></a:rPr>'
    )
    return ret


def _colorize_slide_xml(xml: str) -> str:
    """
    Turn the label markers into colored bold text and color the plain bold.

    :param xml: XML of a slide
    :return: XML with the colors applied
    """

    def _replace_label(m: re.Match) -> str:
        color = m.group("color")
        hdbg.dassert_in(color, _LABEL_COLORS)
        attrs = (m.group("attrs") + m.group("attrs2")).rstrip()
        ret = (
            f'<a:rPr{attrs} b="1">'
            + _color_run(_LABEL_COLORS[color])
            + f"<a:t>{m.group('text')}</a:t>"
        )
        return ret

    xml = _LABEL_MARKER_REGEX.sub(_replace_label, xml)
    hdbg.dassert_not_in('strike="sngStrike"', xml)
    # Color the plain bold, e.g., `**Forecast**`.
    xml = xml.replace('<a:rPr b="1" />', '<a:rPr b="1">' + _color_run(_BOLD_COLOR))
    return xml


# A shape of a slide, e.g., a text box, a picture, or a table.
_SHAPE_REGEX = re.compile(r"<p:(sp|pic|graphicFrame)>.*?</p:\1>", re.DOTALL)

# Position and size of a shape, e.g., `<a:off x="457200" y="1193800" />`.
_OFF_REGEX = re.compile(r'<a:off x="(\d+)" y="(\d+)" ?/>')
_EXT_REGEX = re.compile(r'<a:ext cx="(\d+)" cy="(\d+)" ?/>')


def _estimate_row_height(row_xml: str, col_widths: List[int]) -> int:
    """
    Estimate the height of a table row as PowerPoint renders it.

    The height is the number of lines of the cell with the most wrapped text,
    plus the top and bottom cell margins.

    :param row_xml: XML of the row, i.e., `<a:tr ...>...</a:tr>`
    :param col_widths: widths of the columns in EMU
    :return: height of the row in EMU
    """
    font_size = _TABLE_FONT_SIZE / 100 * _EMU_PER_POINT
    line_height = 1.2 * font_size
    # Assume an average character width of about half the font size.
    char_width = 0.55 * font_size
    cells = re.findall(r"<a:tc>.*?</a:tc>", row_xml, re.DOTALL)
    num_lines = 1
    for cell, col_width in zip(cells, col_widths):
        text = "".join(re.findall(r"<a:t>([^<]*)</a:t>", cell))
        text_width = col_width - 2 * _CELL_MARGIN_X
        chars_per_line = max(1, int(text_width / char_width))
        num_lines = max(num_lines, math.ceil(len(text) / chars_per_line))
    height = round(num_lines * line_height + 2 * _CELL_MARGIN_Y)
    return height


def _resize_table(shape: str) -> Tuple[str, int]:
    """
    Set the font size and the row heights of a table, and resize its frame.

    :param shape: XML of a `<p:graphicFrame>` containing a table
    :return: XML of the resized table and the change of its height in EMU
    """
    col_widths = [int(w) for w in re.findall(r'<a:gridCol w="(\d+)"', shape)]
    # Set the font size of the runs without an explicit one, e.g.,
    # `<a:rPr />` -> `<a:rPr sz="1000" />`.
    shape = re.sub(
        r"<a:rPr(?=[\s/>])(?![^>]*\ssz=)",
        f'<a:rPr sz="{_TABLE_FONT_SIZE}"',
        shape,
    )
    # Set the height of each row, e.g., `<a:tr h="0">` -> `<a:tr h="243840">`.
    heights: List[int] = []

    def _set_row_height(m: re.Match) -> str:
        height = _estimate_row_height(m.group(0), col_widths)
        heights.append(height)
        row = re.sub(r'^<a:tr h="\d+"', f'<a:tr h="{height}"', m.group(0))
        return row

    shape = re.sub(
        r"<a:tr h=.*?</a:tr>", _set_row_height, shape, flags=re.DOTALL
    )
    # Resize the frame to the height of the rows.
    ext = _EXT_REGEX.search(shape)
    hdbg.dassert(ext, "Can't find the size of the table in:\n%s", shape)
    cx, cy = int(ext.group(1)), int(ext.group(2))
    new_cy = sum(heights)
    shape = shape.replace(ext.group(0), f'<a:ext cx="{cx}" cy="{new_cy}" />', 1)
    return shape, new_cy - cy


def _fix_table_layout(xml: str, slide_height: int) -> str:
    """
    Size the rows of the tables and move down the shapes below them.

    pandoc writes the rows with an automatic height (`h="0"`) and places the
    shapes below a table using its own estimate of the table height, but
    PowerPoint grows each row to fit its text and margins, so the table
    overlaps the text below it.

    :param xml: XML of a slide
    :param slide_height: height of the slide in EMU, to keep the moved shapes
        inside the slide
    :return: XML with the table rows sized and the shapes below them moved
    """
    # Resize the tables, recording the area below each table, i.e.,
    # `(x_start, x_end, y_bottom, height_change)`.
    shifts: List[Tuple[int, int, int, int]] = []

    def _resize(m: re.Match) -> str:
        shape = m.group(0)
        off = _OFF_REGEX.search(shape)
        ext = _EXT_REGEX.search(shape)
        if "<a:tbl>" in shape and off and ext:
            x, y = int(off.group(1)), int(off.group(2))
            cx, cy = int(ext.group(1)), int(ext.group(2))
            shape, delta = _resize_table(shape)
            shifts.append((x, x + cx, y + cy, delta))
        return shape

    xml = _SHAPE_REGEX.sub(_resize, xml)

    # Move down the shapes below a table that grew, if they overlap it
    # horizontally, shrinking them so that they end inside the slide.
    def _shift(m: re.Match) -> str:
        shape = m.group(0)
        off = _OFF_REGEX.search(shape)
        ext = _EXT_REGEX.search(shape)
        if off and ext:
            x, y = int(off.group(1)), int(off.group(2))
            cx, cy = int(ext.group(1)), int(ext.group(2))
            delta = sum(
                max(0, d)
                for x0, x1, bottom, d in shifts
                if y >= bottom and x < x1 and x0 < x + cx
            )
            if delta > 0:
                new_y = y + delta
                new_cy = max(0, min(cy, slide_height - new_y))
                new_off = f'<a:off x="{x}" y="{new_y}" />'
                new_ext = f'<a:ext cx="{cx}" cy="{new_cy}" />'
                shape = shape.replace(off.group(0), new_off, 1)
                shape = shape.replace(ext.group(0), new_ext, 1)
        return shape

    if shifts:
        xml = _SHAPE_REGEX.sub(_shift, xml)
    return xml


def _rewrite_pptx(
    pptx_file: str, file_regex: str, transform: Callable[[str], str]
) -> None:
    """
    Apply a transform to the XML files of a PPTX file, in place.

    :param pptx_file: path to the PPTX file
    :param file_regex: regex of the files to transform inside the PPTX zip,
        e.g., `ppt/slides/slide\\d+\\.xml$`
    :param transform: function from XML text to XML text
    """
    tmp_file = pptx_file + ".tmp"
    with zipfile.ZipFile(pptx_file) as zin, zipfile.ZipFile(
        tmp_file, "w", zipfile.ZIP_DEFLATED
    ) as zout:
        # Keep the order of the entries, since `[Content_Types].xml` must come
        # first.
        for item in zin.infolist():
            data = zin.read(item.filename)
            if re.match(file_regex, item.filename):
                data = transform(data.decode("utf-8")).encode("utf-8")
            zout.writestr(item, data)
    os.replace(tmp_file, pptx_file)


def _scale_font_sizes(xml: str) -> str:
    """
    Scale the font sizes of a slide master or layout by `_FONT_SCALE`.

    :param xml: XML of a slide master or layout
    :return: XML with the scaled font sizes, e.g., `sz="2400"` -> `sz="1600"`
    """

    def _scale(m: re.Match) -> str:
        # The sizes are in hundredths of a point: round to whole points.
        size = max(1, round(int(m.group(1)) * _FONT_SCALE / 100)) * 100
        return f'sz="{size}"'

    xml = re.sub(r'\bsz="(\d+)"', _scale, xml)
    return xml


def _svg_path_to_subpaths(
    path_data: str, scale: float
) -> List[Tuple[str, Tuple[int, int, int, int]]]:
    """
    Convert the `d` attribute of an SVG path into DrawingML subpaths.

    Only the commands `M`, `L`, `H`, `V`, `C`, `Z` and their relative
    (lowercase) versions are supported.

    E.g., `M0 0h2v1z` with `scale=1` becomes one subpath with bounding box
    `(0, 0, 2, 1)` and commands
    ```
    <a:moveTo><a:pt x="0" y="0"/></a:moveTo>
    <a:lnTo><a:pt x="2" y="0"/></a:lnTo>
    <a:lnTo><a:pt x="2" y="1"/></a:lnTo>
    <a:close/>
    ```

    :param path_data: `d` attribute of the SVG path
    :param scale: factor from SVG units to the units of the DrawingML path
    :return: DrawingML commands and bounding box `(x_min, y_min, x_max,
        y_max)` of each subpath
    """
    # Split into commands and numbers, e.g., `11.379.503` -> `11.379`, `.503`.
    tokens = re.findall(
        r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", path_data
    )
    # Commands and points of each subpath, which starts with a move.
    subpaths: List[Tuple[List[str], List[Tuple[int, int]]]] = []
    # Current point and start point of the current subpath.
    x, y = 0.0, 0.0
    start_x, start_y = 0.0, 0.0
    cmd = ""
    idx = 0

    def _pt(px: float, py: float) -> str:
        point = (round(px * scale), round(py * scale))
        subpaths[-1][1].append(point)
        return f'<a:pt x="{point[0]}" y="{point[1]}"/>'

    def _read(num: int) -> List[float]:
        nonlocal idx
        hdbg.dassert_lte(idx + num, len(tokens), "Truncated path: %s", path_data)
        vals = [float(tok) for tok in tokens[idx : idx + num]]
        idx += num
        return vals

    while idx < len(tokens):
        if tokens[idx].isalpha():
            cmd = tokens[idx]
            idx += 1
        hdbg.dassert_in(cmd.upper(), "MLHVCZ", "Unsupported SVG command")
        if cmd not in "Mm":
            hdbg.dassert_lt(0, len(subpaths), "Path must start with a move")
        # Relative commands are offsets from the current point.
        dx, dy = (x, y) if cmd.islower() else (0.0, 0.0)
        if cmd in "Zz":
            command = "<a:close/>"
            x, y = start_x, start_y
        elif cmd in "Mm":
            px, py = _read(2)
            x, y = dx + px, dy + py
            start_x, start_y = x, y
            subpaths.append(([], []))
            command = f"<a:moveTo>{_pt(x, y)}</a:moveTo>"
            # The pairs after a move are implicit line commands.
            cmd = "l" if cmd == "m" else "L"
        elif cmd in "Ll":
            px, py = _read(2)
            x, y = dx + px, dy + py
            command = f"<a:lnTo>{_pt(x, y)}</a:lnTo>"
        elif cmd in "Hh":
            x = dx + _read(1)[0]
            command = f"<a:lnTo>{_pt(x, y)}</a:lnTo>"
        elif cmd in "Vv":
            y = dy + _read(1)[0]
            command = f"<a:lnTo>{_pt(x, y)}</a:lnTo>"
        else:
            x1, y1, x2, y2, px, py = _read(6)
            pts = _pt(dx + x1, dy + y1) + _pt(dx + x2, dy + y2)
            x, y = dx + px, dy + py
            command = f"<a:cubicBezTo>{pts}{_pt(x, y)}</a:cubicBezTo>"
        subpaths[-1][0].append(command)
    out = []
    for commands, points in subpaths:
        xs = [px for px, _ in points]
        ys = [py for _, py in points]
        out.append(("".join(commands), (min(xs), min(ys), max(xs), max(ys))))
    return out


def _svg_to_custom_geometry(svg: str, height: int) -> Tuple[str, int]:
    """
    Convert an SVG made of paths into a DrawingML custom geometry.

    This draws the logo as a vector shape, which needs no image file and no
    PNG fallback.

    :param svg: text of the SVG file, e.g., of `logo.svg`
    :param height: height of the shape in EMU
    :return: `<a:custGeom>` XML and width of the shape in EMU, keeping the
        aspect ratio of the SVG
    """
    view_box = re.search(r'viewBox="([^"]+)"', svg)
    hdbg.dassert(view_box, "Can't find the viewBox in:\n%s", svg)
    min_x, min_y, svg_w, svg_h = [float(v) for v in view_box.group(1).split()]
    hdbg.dassert_eq((min_x, min_y), (0.0, 0.0), "Unsupported viewBox")
    paths = re.findall(r'<path[^>]*\sd="([^"]+)"', svg)
    hdbg.dassert_lt(0, len(paths), "Can't find any path in:\n%s", svg)
    # Use the size of the shape in EMU as coordinates of the path, since some
    # renderers (e.g., macOS Quick Look) ignore the `w` and `h` of the path.
    scale = height / svg_h
    width = round(svg_w * scale)
    # Put each subpath in its own `<a:path>`, since some renderers (e.g.,
    # macOS Quick Look) draw only the first subpath of a path. A hole (e.g.,
    # the inside of a `D`) must stay in the path of the subpath around it,
    # i.e., the earlier subpath whose bounding box contains it.
    groups: List[Tuple[List[str], Tuple[int, int, int, int]]] = []
    for path in paths:
        for commands, bbox in _svg_path_to_subpaths(path, scale):
            outer = [
                group
                for group in groups
                if group[1][0] <= bbox[0]
                and group[1][1] <= bbox[1]
                and bbox[2] <= group[1][2]
                and bbox[3] <= group[1][3]
            ]
            if outer:
                outer[0][0].append(commands)
            else:
                groups.append(([commands], bbox))
    path_xml = "".join(
        f'<a:path w="{width}" h="{height}">{"".join(commands)}</a:path>'
        for commands, _ in groups
    )
    geometry = (
        "<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>"
        '<a:rect l="0" t="0" r="r" b="b"/>'
        f"<a:pathLst>{path_xml}</a:pathLst></a:custGeom>"
    )
    return geometry, width


def _style_slide_master(xml: str, logo_svg: Optional[str]) -> str:
    """
    Style the header of the slides as in the Typst theme of the PDF.

    - Make the title bold, dark blue, and left aligned, just above a line
    - Draw a line below the title
    - Draw the logo, if any, on the top right, next to the title

    :param xml: XML of the slide master
    :param logo_svg: text of the SVG file of the logo, or None for no logo
    :return: XML of the styled slide master
    """
    # Find the title placeholder, whose box gives the left and right margins.
    title_regex = (
        r'<p:sp>(?:(?!</p:sp>).)*?<p:ph type="title"\s?/>.*?</p:sp>'
    )
    title = re.search(title_regex, xml, re.DOTALL)
    hdbg.dassert(title, "Can't find the title placeholder")
    title_xml = title.group(0)
    off = re.search(r'<a:off x="(\d+)" y="(\d+)"\s?/>', title_xml)
    ext = re.search(r'<a:ext cx="(\d+)" cy="(\d+)"\s?/>', title_xml)
    hdbg.dassert(off and ext, "Can't find the box of the title")
    left = int(off.group(1))
    right = left + int(ext.group(1))
    # Lay out the header (in EMU, 914400 per inch): the title and the 0.3in
    # high logo, if any, end just above the line.
    rule_y = _TITLE_LINE_Y
    gap = _HEADER_GAP
    title_y = 114300
    title_w = right - left
    if logo_svg is not None:
        logo_h = 274320
        logo_geometry, logo_w = _svg_to_custom_geometry(logo_svg, logo_h)
        logo_x = right - logo_w
        logo_y = rule_y - gap - logo_h
        title_w = logo_x - gap - left
    title_h = rule_y - gap - title_y
    # Move the title above the line, aligning its text to the bottom.
    new_title_xml = title_xml.replace(
        off.group(0), f'<a:off x="{left}" y="{title_y}"/>', 1
    )
    new_title_xml = new_title_xml.replace(
        ext.group(0), f'<a:ext cx="{title_w}" cy="{title_h}"/>', 1
    )
    new_title_xml = re.sub(r'anchor="\w+"', 'anchor="b"', new_title_xml)
    xml = xml.replace(title_xml, new_title_xml, 1)
    # Make the title bold, dark blue, and left aligned.
    style = re.search(r"<p:titleStyle>.*?</p:titleStyle>", xml, re.DOTALL)
    hdbg.dassert(style, "Can't find the title style")
    style_xml = style.group(0)
    new_style_xml = style_xml.replace('algn="ctr"', 'algn="l"')
    new_style_xml = new_style_xml.replace("<a:defRPr ", '<a:defRPr b="1" ', 1)
    new_style_xml = re.sub(
        r'<a:schemeClr val="tx1"\s?/>',
        f'<a:srgbClr val="{_TITLE_COLOR}"/>',
        new_style_xml,
    )
    xml = xml.replace(style_xml, new_style_xml, 1)
    # Add the line and the logo, with ids not used by the other shapes.
    shape_id = max(int(i) for i in re.findall(r'<p:cNvPr id="(\d+)"', xml)) + 1
    rule = (
        "<p:cxnSp><p:nvCxnSpPr>"
        f'<p:cNvPr id="{shape_id}" name="Title Line"/>'
        '<p:cNvCxnSpPr/><p:nvPr userDrawn="1"/></p:nvCxnSpPr><p:spPr>'
        f'<a:xfrm><a:off x="{left}" y="{rule_y}"/>'
        f'<a:ext cx="{right - left}" cy="0"/></a:xfrm>'
        '<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
        f'<a:ln w="{_TITLE_LINE_WIDTH}"><a:solidFill>'
        f'<a:srgbClr val="{_TITLE_COLOR}"/></a:solidFill></a:ln>'
        "</p:spPr></p:cxnSp>"
    )
    logo = ""
    if logo_svg is not None:
        logo = (
            "<p:sp><p:nvSpPr>"
            f'<p:cNvPr id="{shape_id + 1}" name="Logo"/>'
            '<p:cNvSpPr/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr>'
            f'<a:xfrm><a:off x="{logo_x}" y="{logo_y}"/>'
            f'<a:ext cx="{logo_w}" cy="{logo_h}"/></a:xfrm>'
            f"{logo_geometry}"
            f'<a:solidFill><a:srgbClr val="{_LOGO_COLOR}"/></a:solidFill>'
            "<a:ln><a:noFill/></a:ln></p:spPr></p:sp>"
        )
    hdbg.dassert_eq(xml.count("</p:spTree>"), 1)
    xml = xml.replace("</p:spTree>", rule + logo + "</p:spTree>")
    return xml


def _center_title_slide_title(xml: str) -> str:
    """
    Keep the title of the title slide centered.

    The title slide inherits the left alignment of the slide master.

    :param xml: XML of the "Title Slide" layout
    :return: XML with the title centered
    """
    title_regex = (
        r'<p:sp>(?:(?!</p:sp>).)*?<p:ph type="ctrTitle"\s?/>.*?</p:sp>'
    )
    title = re.search(title_regex, xml, re.DOTALL)
    hdbg.dassert(title, "Can't find the title placeholder")
    title_xml = title.group(0)
    hdbg.dassert_in("<a:lstStyle/>", title_xml)
    new_title_xml = title_xml.replace(
        "<a:lstStyle/>",
        '<a:lstStyle><a:lvl1pPr algn="ctr"><a:defRPr/></a:lvl1pPr></a:lstStyle>',
        1,
    )
    xml = xml.replace(title_xml, new_title_xml, 1)
    return xml


def _stretch_body_area(
    xml: str, old_top: int, old_bottom: int, new_top: int, new_bottom: int
) -> str:
    """
    Stretch the placeholders in the body area of a slide master or layout.

    The body area of the pandoc template starts well below the line under the
    title: stretching it to the line and to the bottom of the slide leaves
    room for bigger text. The placeholders overlapping `[old_top, old_bottom]`
    are mapped linearly from the area they span into `[new_top, new_bottom]`,
    which keeps the boxes of a layout aligned (e.g., the header and content
    boxes of "Comparison").

    :param xml: XML of a slide master or layout
    :param old_top: top of the body area in the pandoc template, in EMU
    :param old_bottom: bottom of the body area in the pandoc template, in EMU
    :param new_top: top of the stretched body area, in EMU
    :param new_bottom: bottom of the stretched body area, in EMU
    :return: XML with the stretched placeholders
    """
    # Skip the titles and the footers.
    not_body_regex = r'type="(title|ctrTitle|subTitle|dt|ftr|sldNum)"'
    off_regex = r'<a:off x="(\d+)" y="(\d+)"\s?/>'
    ext_regex = r'<a:ext cx="(\d+)" cy="(\d+)"\s?/>'

    def _get_body_box(shape: str) -> Optional[Tuple[int, int, int, int]]:
        # Return the box `(x, y, cx, cy)` of a body placeholder overlapping
        # the body area, or None.
        box = None
        ph = re.search(r"<p:ph[^>]*>", shape)
        off = re.search(off_regex, shape)
        ext = re.search(ext_regex, shape)
        if ph and not re.search(not_body_regex, ph.group(0)) and off and ext:
            x, y = int(off.group(1)), int(off.group(2))
            cx, cy = int(ext.group(1)), int(ext.group(2))
            if y < old_bottom and old_top < y + cy:
                box = (x, y, cx, cy)
        return box

    # The slide master has no name, and it holds the body area of the layouts
    # that don't override it (e.g., "Title and Content").
    name = re.search(r'<p:cSld name="([^"]*)"', xml)
    shape_regex = re.compile(r"<p:sp>.*?</p:sp>", re.DOTALL)
    boxes = [
        box
        for box in map(_get_body_box, shape_regex.findall(xml))
        if box is not None
    ]
    if boxes and (name is None or name.group(1) not in _LAYOUTS_WITHOUT_BODY):
        # Map the area spanned by the body placeholders of this layout.
        top = min(y for _, y, _, _ in boxes)
        bottom = max(y + cy for _, y, _, cy in boxes)
        scale = (new_bottom - new_top) / (bottom - top)

        def _stretch(m: re.Match) -> str:
            shape = m.group(0)
            box = _get_body_box(shape)
            if box is not None:
                x, y, cx, cy = box
                new_y = round(new_top + (y - top) * scale)
                new_cy = round(cy * scale)
                new_off = f'<a:off x="{x}" y="{new_y}"/>'
                new_ext = f'<a:ext cx="{cx}" cy="{new_cy}"/>'
                shape = re.sub(off_regex, new_off, shape, count=1)
                shape = re.sub(ext_regex, new_ext, shape, count=1)
            return shape

        xml = shape_regex.sub(_stretch, xml)
    return xml


def _create_reference_doc(
    reference_file: str, logo_file: Optional[str]
) -> None:
    """
    Create a PPTX template from the pandoc default one.

    The template has smaller fonts, the header of the slides of the Typst
    theme (i.e., bold dark blue title, line below it, optional logo on the
    top right), and a body area from the line to the bottom of the slide.

    :param reference_file: path to the PPTX template to write
    :param logo_file: SVG file of the logo, or None for no logo
    """
    cmd = [
        "pandoc",
        f"-o {reference_file}",
        "--print-default-data-file reference.pptx",
    ]
    hsystem.system(" ".join(cmd))
    _rewrite_pptx(
        reference_file,
        r"ppt/(slideMasters/slideMaster|slideLayouts/slideLayout)\d+\.xml$",
        _scale_font_sizes,
    )
    # Stretch the body area from below the line under the title to the bottom
    # of the slide.
    with zipfile.ZipFile(reference_file) as zin:
        master = zin.read("ppt/slideMasters/slideMaster1.xml").decode("utf-8")
        presentation = zin.read("ppt/presentation.xml").decode("utf-8")
    body = re.search(
        r'<p:ph type="body" idx="1"\s?/>.*?'
        r'<a:off x="\d+" y="(\d+)"\s?/><a:ext cx="\d+" cy="(\d+)"\s?/>',
        master,
        re.DOTALL,
    )
    hdbg.dassert(body, "Can't find the body placeholder of the slide master")
    slide_size = re.search(r'<p:sldSz cx="\d+" cy="(\d+)"', presentation)
    hdbg.dassert(slide_size, "Can't find the slide size")
    old_top = int(body.group(1))
    _rewrite_pptx(
        reference_file,
        r"ppt/(slideMasters/slideMaster|slideLayouts/slideLayout)\d+\.xml$",
        functools.partial(
            _stretch_body_area,
            old_top=old_top,
            old_bottom=old_top + int(body.group(2)),
            new_top=_TITLE_LINE_Y + _HEADER_GAP,
            new_bottom=int(slide_size.group(1)) - _BODY_BOTTOM_MARGIN,
        ),
    )
    # Style the header of the slides.
    logo_svg = None
    if logo_file is not None:
        hdbg.dassert_file_exists(logo_file)
        logo_svg = hio.from_file(logo_file)
    _rewrite_pptx(
        reference_file,
        r"ppt/slideMasters/slideMaster1\.xml$",
        functools.partial(_style_slide_master, logo_svg=logo_svg),
    )
    # The "Title Slide" layout is the first layout of the pandoc template.
    _rewrite_pptx(
        reference_file,
        r"ppt/slideLayouts/slideLayout1\.xml$",
        _center_title_slide_title,
    )


# #############################################################################
# CLI
# #############################################################################


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    parser.add_argument(
        "--input",
        action="store",
        default="",
        help="`.slides.md` file (not needed with `--only_reference_doc`)",
    )
    parser.add_argument(
        "--output", action="store", required=True, help="PPTX file to write"
    )
    parser.add_argument(
        "--reference_doc",
        action="store",
        default=None,
        help=(
            "PPTX file whose layouts and theme are used for the deck"
            " (default: the pandoc template with smaller fonts, bold titles,"
            " a line below them, and the `--logo`, if any)"
        ),
    )
    parser.add_argument(
        "--logo",
        action="store",
        default=None,
        help=(
            "SVG file of the logo on the top right of the slides of the"
            " default template (default: no logo)"
        ),
    )
    parser.add_argument(
        "--only_reference_doc",
        action="store_true",
        default=False,
        help="Only write the default template into `--output`, without a deck",
    )
    hparser.add_verbosity_arg(parser)
    return parser


def _build_deck(
    input_file: str,
    output_file: str,
    reference_doc: Optional[str],
    logo_file: Optional[str],
) -> None:
    """
    Build the PPTX deck from a `.slides.md` file.

    :param input_file: `.slides.md` file
    :param output_file: PPTX file to write
    :param reference_doc: PPTX template of the deck, or None for the default
        template
    :param logo_file: SVG file of the logo of the default template, or None
        for no logo
    """
    hdbg.dassert_file_exists(input_file)
    out_dir = os.path.dirname(os.path.abspath(output_file))
    prefix = os.path.join(out_dir, "tmp.slides_to_pptx")
    # Convert the slides into pandoc markdown.
    txt = hio.from_file(input_file)
    txt = _convert_to_pandoc_markdown(txt)
    md_file = f"{prefix}.md"
    hio.to_file(md_file, txt)
    _LOG.info("Saved pandoc markdown into '%s'", md_file)
    # Render the code blocks (e.g., Graphviz) into images, with the host tools
    # if available, otherwise with Docker.
    rendered_file = f"{prefix}.render_images.md"
    cmd = [
        hgit.find_file_in_git_tree("render_images.py"),
        f"--input {md_file}",
        f"--output {rendered_file}",
        "--action render",
    ]
    if shutil.which("dot"):
        cmd.append("--use_host_tools")
    hsystem.system(" ".join(cmd))
    # Remove the commented code of the rendered images, which confuses the
    # choice of the slide layout.
    pptx_md_file = f"{prefix}.pptx.md"
    txt = _remove_html_comments(hio.from_file(rendered_file))
    hio.to_file(pptx_md_file, txt)
    # Build the PPTX, resolving the images relative to the output dir.
    cmd = [
        "pandoc",
        pptx_md_file,
        "-t pptx",
        f"-o {output_file}",
        "--slide-level=2",
        f"--resource-path={out_dir}",
    ]
    if reference_doc is None:
        reference_doc = f"{prefix}.reference.pptx"
        _create_reference_doc(reference_doc, logo_file)
    hdbg.dassert_file_exists(reference_doc)
    cmd.append(f"--reference-doc={reference_doc}")
    hsystem.system(" ".join(cmd))
    # Apply the label colors.
    _rewrite_pptx(output_file, r"ppt/slides/slide\d+\.xml$", _colorize_slide_xml)
    # Size the tables so that they don't overlap the text below them.
    with zipfile.ZipFile(output_file) as zin:
        presentation = zin.read("ppt/presentation.xml").decode("utf-8")
    slide_size = re.search(r'<p:sldSz cx="\d+" cy="(\d+)"', presentation)
    hdbg.dassert(slide_size, "Can't find the slide size")
    _rewrite_pptx(
        output_file,
        r"ppt/slides/slide\d+\.xml$",
        functools.partial(
            _fix_table_layout, slide_height=int(slide_size.group(1))
        ),
    )
    _LOG.info("Saved PPTX into '%s'", output_file)


def _main(parser: argparse.ArgumentParser) -> None:
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    hdbg.dassert(args.output.endswith(".pptx"), "Invalid output: %s", args.output)
    hdbg.dassert(shutil.which("pandoc"), "Can't find `pandoc` on the host")
    if args.only_reference_doc:
        _create_reference_doc(args.output, args.logo)
        _LOG.info("Saved the reference doc into '%s'", args.output)
    else:
        _build_deck(args.input, args.output, args.reference_doc, args.logo)


if __name__ == "__main__":
    _main(_parse())
