#!/usr/bin/env python

"""
Convert a "notes" text file into markdown suitable for 'notes_to_pdf.py'.

The full list of transformations is:
- Handle banners around chapters
- Handle comments
- Prepend some directive for pandoc
- Remove comments
- Expand abbreviations
- Process questions "* ..."
- Remove empty lines in the questions and answers
- Remove all the lines with only spaces
- Add TOC

Import as:

import dev_scripts_helpers.documentation.preprocess_notes as dsdoprno
"""

import argparse
import datetime
import logging
import os
import re
import shlex
from re import Match
from typing import List, Optional, cast

from tqdm import tqdm

import helpers.hmarkdown as hmarkdo
import helpers.hmarkdown_toc as hmartoc
import helpers.hselect_action as hselacti
from helpers import hdbg, hio, hparser, hprint, hsystem

_LOG = logging.getLogger(__name__)

# #############################################################################
# Constants
# #############################################################################


_DEFAULT_ACTIONS: list[str] = ["process_links", "colorize_bullets"]
_VALID_ACTIONS = [
    "process_links",
    "colorize_bullets",
    "validate_slide_names",
    "add_duplicate_counters",
    "validate_unique_slide_names",
]

# Title-slide settings for each value of the `// type=` metadata directive.
# - `logo`: logo path, relative to the repo root since pandoc runs in a
#   container that mounts the repo
# - `people_label` and `people`: label and string of people shown on the title
#   slide when the file has no `// Authors=` directive; an empty `people`
#   means that the line is omitted
_SLIDE_TYPES: dict[str, dict[str, str]] = {
    "UMD_slides": {
        "logo": "msml610/lectures_source/figures/UMD_Logo.png",
        "people_label": "Instructor",
        "people": "Dr. GP Saggese - gsaggese@umd.edu",
    },
    # Like `UMD_slides`, but a book has authors and not an instructor.
    "UMD_book_slides": {
        "logo": "msml610/lectures_source/figures/UMD_Logo.png",
        "people_label": "Authors",
        "people": "Dr. GP Saggese - gsaggese@umd.edu",
    },
    "ADIA_slides": {
        "logo": "assets/images/ADIA_Logo.svg",
        "people_label": "Instructor",
        "people": "",
    },
}

# #############################################################################
# Helper functions
# #############################################################################


def _colorize_backticks(
    in_line: str, output_format: str, *, color: str = "blue"
) -> str:
    r"""
    Convert backtick-wrapped strings to colored format.

    For LaTeX output, converts backticks to `\textcolor{color}{\texttt{content}}`
    E.g., `store` into `\textcolor{blue}{\texttt{store}}`
    E.g., `weeks_to_xmas` into `\textcolor{blue}{\texttt{weeks\_to\_xmas}}`

    For Typst output, converts backticks to `#text(fill: color)[#raw("content")]`
    (colored monospace text)
    E.g., `store` into `#text(fill: blue)[#raw("store")]`
    E.g., `weeks_to_xmas` into `#text(fill: blue)[#raw("weeks_to_xmas")]`

    :param in_line: input line to process
    :param color: color name
    :param output_format: "latex" or "typst"
    :return: transformed line with backticks replaced
    """
    hdbg.dassert_in(output_format, ("latex", "typst"))
    line = in_line
    # Pattern to match single backticks (not triple backticks).
    # This matches backtick-wrapped text that doesn't contain triple backticks
    # and is not followed by curly braces (e.g., excludes `hello`{...}).
    pattern = re.compile(
        r"""
        (?<!})      # opening backtick: not preceded by `}` (excludes `hello`{...})
        `           # opening backtick
        (?!`|\{)    # opening backtick: not followed by another backtick or `{`
        ([^`]+?)    # capture: content between backticks, non-greedy, no backticks
        (?<!`)      # closing backtick: not preceded by another backtick
        `           # closing backtick
        (?!`)       # closing backtick: not followed by another backtick
        (?!\{)      # closing backtick: not followed by `{`
        """,
        re.VERBOSE,
    )

    def replace_func(m: Match) -> str:
        """
        Replace function that converts backticks to format-specific syntax.
        """
        matched_text = m.group(1)
        if output_format == "latex":
            # Escape underscores and carets for LaTeX (`^` is a special
            # character that triggers math mode otherwise).
            escaped_text = matched_text.replace("_", r"\_").replace("^", r"\^{}")
            txt = rf"\textcolor{{{color}}}{{\texttt{{{escaped_text}}}}}"
        else:  # typst
            # For Typst, wrap the content in a `raw` element so it keeps the
            # monospace font and the `#show raw.where(block: false)` rules of
            # the template, and color it with `#text(fill: color)`.
            # Pass the content as a Typst string, so the only characters to
            # escape are the backslash and the double quote (no markup
            # escaping is needed, since a string is not parsed as markup).
            # Wrap in backticks with {=typst} so pandoc treats it as raw typst
            # code.
            escaped_text = matched_text.replace("\\", r"\\").replace('"', r"\"")
            txt = f'`#text(fill: {color})[#raw("{escaped_text}")]`{{=typst}}'
        return txt

    line = pattern.sub(replace_func, line)
    if line != in_line:
        _LOG.debug("    -> line=%s", line)
    return line


def _process_abbreviations(in_line: str) -> str:
    r"""
    Transform some abbreviations into LaTeX.

    E.g., - `->` into `$\rightarrow$`

    :param in_line: input line to process
    :return: transformed line with abbreviations replaced
    """
    line = in_line
    for x, y in [
        (r"=>", r"\implies"),
        # TODO(gp): This collides with the arrow in graphviz commands. We
        # should skip this transformation if we are in a graphviz block.
        # (r"->", r"\rightarrow"),
        # (r"-^", r"\uparrow"),
        # (r"-v", r"\downarrow"),
    ]:
        line = re.sub(rf"(\s){re.escape(x)}(\s)", rf"\1${re.escape(y)}$\2", line)
    if line != in_line:
        _LOG.debug("    -> line=%s", line)
    return line


def _process_enumerated_list(in_line: str) -> str:
    """
    Transform enumerated list with parenthesis to `.`.

    E.g., "1) foo bar" is transformed into "1. foo bar".

    :param in_line: input line to process
    :return: transformed line with enumerated lists updated
    """
    line = re.sub(r"^(\s*)(\d+)\)\s", r"\1\2. ", in_line)
    return line


def _process_question_to_markdown(line: str) -> tuple[bool, str]:
    """
    Transform `* foo bar` into `- **foo bar**`.

    :param line: input line to process
    :return: tuple of (should_continue, transformed_line)
    """
    # Bold.
    meta = "**"
    # Bold + italic: meta = "_**"
    # Underline (not working): meta = "__"
    # Italic: meta = "_"
    do_continue = False
    regex = r"^(\*|\*\*|\*:)(\s+)(\S.*)\s*$"
    m = re.search(regex, line)
    if m:
        # TODO(gp): Not sure why we need to use the same number of spaces and
        # not just one.
        spaces = m.group(2)
        tag = m.group(3)
        line = f"-{spaces}{meta}{tag}{meta}"
        do_continue = True
    return do_continue, line


def _process_question_to_slides(
    line: str, *, level: int = 4
) -> tuple[bool, str]:
    """
    Transform `* foo bar` into `#### foo bar`.

    :param line: input line to process
    :param level: header level to use (default: 4)
    :return: tuple of (should_continue, transformed_line)
    """
    hdbg.dassert_lte(1, level)
    prefix = "#" * level
    do_continue = False
    regex = r"^(\*|\*\*|\*:)\s+(\S.*)\s*$"
    m = re.search(regex, line)
    if m:
        tag = m.group(2)
        line = f"{prefix} {tag}"
        do_continue = True
    return do_continue, line


def _is_section_boundary(line: str) -> tuple[bool, str]:
    """
    Check if a line starts an include-able section.

    A section can be introduced either by a level-1 Markdown header
    (`# <title>`) or by a slide marker (`* <title>`), matching the two
    conventions used across the `.smd` lecture files. The title can contain
    spaces.

    :param line: line to check
    :return: tuple (is_boundary, title); title is "" if not a boundary
    """
    is_header_, level, header_title = hmarkdo.is_header(line)
    if is_header_ and level == 1:
        return True, header_title.strip()
    m = re.match(r"^\*\s+(.*\S)\s*$", line)
    if m:
        return True, m.group(1)
    return False, ""


def _extract_section(lines: List[str], title: str) -> Optional[List[str]]:
    r"""
    Extract the body content under a section marker with the given title.

    A section can be introduced by a level-1 header (`# <title>`) or by a
    slide marker (`* <title>`). Returns the lines immediately following the
    marker up to (but not including) the next section boundary of either
    kind. The marker line itself is excluded from the result.

    :param lines: list of lines to search
    :param title: the section title to find (exact match)
    :return: list of body lines, or None if the title is not found
    """
    hdbg.dassert_isinstance(lines, list)
    hdbg.dassert_isinstance(title, str)
    # Find the line starting a section with the given title.
    header_line_idx = None
    for i, line in enumerate(lines):
        is_boundary, line_title = _is_section_boundary(line)
        if is_boundary and line_title == title:
            header_line_idx = i
            break
    if header_line_idx is None:
        return None
    # Find the next section boundary (or end of file).
    end_idx = len(lines)
    for i in range(header_line_idx + 1, len(lines)):
        is_boundary, _ = _is_section_boundary(lines[i])
        if is_boundary:
            end_idx = i
            break
    # Return the body lines (excluding the marker line itself).
    result = lines[header_line_idx + 1 : end_idx]
    return result


# #############################################################################
# Process title slide.
# #############################################################################


# TODO(ai_gp): Rename to _extract_slide_metadata() since it's only used
# internally (coding.rules.md:## Mark Private Functions)
# Not renamed: this function is not module-internal. It is imported and
# called as `dshdprno.extract_slide_metadata()` from
# `dev_scripts_helpers/documentation/lib_notes_to_pdf.py::resolve_slides_engine()`,
# so it is part of this module's public interface.
def extract_slide_metadata(
    lines: list[str],
) -> tuple[dict[str, str], list[str]]:
    r"""
    Extract metadata directives from the top of the file.

    Scans for consecutive lines matching `^// (\\w+)=(.*)$` at the start of the
    file. Stops at the first non-matching line. Returns a tuple of the metadata
    dict and the remaining lines (without the metadata directives).

    An empty value (e.g., `// course_title=`) is a valid directive, e.g., to
    leave the course title of the title slide blank. If it were not, it would
    end the block and hide the directives that follow, like `slides_engine`.

    :param lines: list of input lines
    :return: (metadata_dict, remaining_lines)
    """
    metadata: dict[str, str] = {}
    i = 0
    pattern = re.compile(r"^//\s*(\w+)=(.*)$")
    for i, line in enumerate(lines):
        m = pattern.match(line)
        if m:
            metadata[m.group(1).strip()] = m.group(2).strip()
        else:
            break
    else:
        # All lines were metadata
        i += 1
    return metadata, lines[i:]


def _get_logo_path(metadata: dict[str, str]) -> str:
    """
    Get the logo to show on the title slide.

    An explicit `// logo=` directive wins over the default of the slide type.

    :param metadata: dict with keys 'type', 'course_title' and optionally
        'logo'
    :return: logo path relative to the repo root
    """
    _LOG.debug(hprint.to_str("metadata"))
    slide_type = metadata.get("type", "UMD_slides")
    hdbg.dassert_in(slide_type, _SLIDE_TYPES, "Unknown `// type=` directive")
    if "logo" in metadata:
        logo_path = metadata["logo"]
    else:
        logo_path = _SLIDE_TYPES[slide_type]["logo"]
        # data605 has its own copy of the UMD logo.
        course_title = metadata.get("course_title", "")
        if slide_type == "UMD_slides" and "data605" in course_title.lower():
            logo_path = "data605/lectures_source/images/UMD_Logo.png"
    _LOG.debug("return=%s", logo_path)
    return logo_path


def _get_people(metadata: dict[str, str]) -> tuple[str, str]:
    """
    Get the label and the free-form string of people for the title slide.

    An explicit `// Authors=` directive (or `// authors=`) wins over the default
    of the slide type and is shown with the label "Authors".

    :param metadata: dict with key 'type' and optionally 'Authors'
    :return: label and string of people, e.g., ("Authors", "GP, Rui, Emanuele
        (FA)"); the string is empty if the title slide has no such line
    """
    _LOG.debug(hprint.to_str("metadata"))
    slide_type = metadata.get("type", "UMD_slides")
    hdbg.dassert_in(slide_type, _SLIDE_TYPES, "Unknown `// type=` directive")
    # Metadata keys are case sensitive, so accept both spellings of the key.
    authors_keys = [key for key in ("Authors", "authors") if key in metadata]
    if authors_keys:
        label = "Authors"
        people = metadata[authors_keys[0]]
    else:
        label = _SLIDE_TYPES[slide_type]["people_label"]
        people = _SLIDE_TYPES[slide_type]["people"]
    _LOG.debug("return=%s", hprint.to_str("label people"))
    return label, people


def _escape_typst(txt: str) -> str:
    r"""
    Escape the characters that Typst markup treats as syntax.

    E.g., "A_B #1" -> "A\_B \#1"

    :param txt: plain text to show in Typst markup
    :return: text that Typst renders literally
    """
    # Escape backslash, `#`, `$`, `*`, `_`, `@`, backtick, `<`, `>`, `[`, `]`,
    # `~`, and `/` (since `//` starts a comment that would swallow the `]`
    # closing the text).
    txt = re.sub(r"([\\#$*_@`<>\[\]~/])", r"\\\1", txt)
    return txt


def _format_people_typst(people: str) -> str:
    r"""
    Format a free-form string of people as Typst markup.

    The text is shown literally and each email address becomes a `mailto:`
    link, e.g.,
    "GP Saggese, gp@x.com" -> 'GP Saggese, #link("mailto:gp@x.com")[_gp\@x.com_]'

    :param people: string of people, possibly with email addresses
    :return: Typst markup
    """
    _LOG.debug(hprint.to_str("people"))
    # Match an email address: a local part, `@`, and a dotted domain. A trailing
    # period of a sentence is not part of the match.
    email_regex = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
    parts = []
    pos = 0
    for match in email_regex.finditer(people):
        # Text before the email.
        parts.append(_escape_typst(people[pos : match.start()]))
        # The email as a link.
        email = match.group(0)
        parts.append(f'#link("mailto:{email}")[_{_escape_typst(email)}_]')
        pos = match.end()
    # Text after the last email.
    parts.append(_escape_typst(people[pos:]))
    txt = "".join(parts)
    _LOG.debug("return=%s", txt)
    return txt


def _split_people(people: str) -> list[str]:
    """
    Split a string of people into one string per line of the title slide.

    E.g., "Alice - a@x.com; Bob" -> ["Alice - a@x.com", "Bob"]

    :param people: string of people, separated by `;` to use one line each
    :return: non-empty strings of people
    """
    parts = [part.strip() for part in people.split(";")]
    return [part for part in parts if part]


def _format_time(time: datetime.datetime) -> str:
    """
    Format a time in the local time zone.

    E.g., "2026-12-31 14:05 EST"

    :param time: time with or without time zone (without means local time)
    :return: date, time, and local time zone
    """
    return time.astimezone().strftime("%Y-%m-%d %H:%M %Z")


def _get_last_modified_time(file_name: str) -> datetime.datetime:
    """
    Get the time of the last change of a file.

    The file system time is reset by a Git checkout, so use the author date of
    the last commit touching the file. Use the file system time only when Git
    can't tell, i.e., the file has uncommitted changes, is untracked, or is
    outside a Git repo.

    :param file_name: path of the file
    :return: time of the last change
    """
    _LOG.debug(hprint.to_str("file_name"))
    dir_name, base_name = os.path.split(os.path.abspath(file_name))
    git_cmd = f"git -C {shlex.quote(dir_name)}"
    base_name = shlex.quote(base_name)
    # A non-empty status means that the file differs from the last commit.
    cmd = f"{git_cmd} status --porcelain -- {base_name}"
    rc, status = hsystem.system_to_string(cmd, abort_on_error=False)
    commit_date = ""
    if rc == 0 and not status.strip():
        cmd = f"{git_cmd} log -1 --format=%aI -- {base_name}"
        _, commit_date = hsystem.system_to_string(cmd)
        commit_date = commit_date.strip()
    if commit_date:
        time = datetime.datetime.fromisoformat(commit_date)
    else:
        time = datetime.datetime.fromtimestamp(os.path.getmtime(file_name))
    _LOG.debug("return=%s", time)
    return time


def _get_timestamps(file_name: str) -> dict[str, str]:
    """
    Get the dates shown on the title slide.

    :param file_name: slides source file
    :return: metadata with keys 'last_modified' and 'compiled'
    """
    timestamps = {
        "last_modified": _format_time(_get_last_modified_time(file_name)),
        "compiled": _format_time(datetime.datetime.now()),
    }
    return timestamps


def _get_footer(metadata: dict[str, str]) -> list[tuple[str, str]]:
    """
    Get the lines in small print at the bottom of the title slide.

    :param metadata: dict with optional keys 'version', 'last_modified',
        'compiled'
    :return: (label, value) for each value that is not empty
    """
    keys = [
        ("Version", "version"),
        ("Last modified", "last_modified"),
        ("Compiled", "compiled"),
    ]
    footer = [(label, metadata[key]) for label, key in keys if metadata.get(key)]
    return footer


# TODO(ai_gp2): Move this to the umd_repo.
def _generate_title_slide_latex(metadata: dict[str, str]) -> list[str]:
    r"""
    Generate LaTeX title slide from metadata.

    Creates a pandoc Div-based title slide using `\vspace`, `\begingroup`,
    and `\blue{}` commands matching existing hand-crafted format.

    :param metadata: dict with keys 'type', 'course_title', 'lesson_title',
        and optionally 'logo', 'Authors', 'version', 'last_modified',
        'compiled'
    :return: list of lines forming the title slide
    """
    course_title = metadata.get("course_title", "")
    lesson_title = metadata.get("lesson_title", "")
    logo_path = _get_logo_path(metadata)
    people_label, people = _get_people(metadata)
    footer = _get_footer(metadata)
    # With several small-print lines, tighten the slide so that they fit.
    is_compact = len(footer) > 1
    lines = [
        "::: columns",
        ":::: {.column width=20%}",
        f"![]({logo_path})",
        "::::",
        ":::: {.column width=80%}",
        "",
        course_title,
        "::::",
        ":::",
        "",
        r"\vspace{1cm}" if is_compact else r"\vspace{2cm}",
        "",
        f"**$$\\text{{\\blue{{{lesson_title}}}}}$$**",
        "",
        r"\vspace{1cm}" if is_compact else r"\vspace{3cm}",
        "",
    ]
    if people:
        # A trailing backslash is a hard line break in pandoc.
        people = "\\\n".join(_split_people(people))
        lines += [
            f"**{people_label}**: {people}",
            "",
        ]
    if footer:
        if is_compact:
            lines += [r"\footnotesize", ""]
        footer_lines = [f"**{label}**: {value}" for label, value in footer]
        lines += ["\\\n".join(footer_lines), ""]
    return lines


# TODO(ai_gp2): Move this to the umd_repo.
def _generate_title_slide_typst(metadata: dict[str, str]) -> list[str]:
    """
    Generate Typst title slide from metadata.

    Creates a Typst grid-based title slide with text formatting and colors.

    :param metadata: dict with keys 'type', 'course_title', 'lesson_title',
        and optionally 'logo', 'Authors', 'version', 'last_modified',
        'compiled'
    :return: list of lines forming the title slide
    """
    course_title = metadata.get("course_title", "")
    lesson_title = metadata.get("lesson_title", "")
    logo_path = _get_logo_path(metadata)
    people_label, people = _get_people(metadata)
    footer = _get_footer(metadata)
    # With several small-print lines, tighten the slide so that they fit.
    people_gap = "1.2cm" if len(footer) > 1 else "2.5cm"
    # Note: the leading blank lines and the 10-space indentation of
    # `people_line` and `footer_line` below are important: they are
    # spliced into `txt`'s last two `{}` below, and the single
    # `hprint.dedent(txt)` call at the end of this function relies on this
    # indentation matching the sibling Typst lines (e.g. `#v(1.5cm)`) to
    # compute the common indentation to strip. Dedenting them on their own
    # here would zero out their indentation and corrupt that later
    # computation.
    if people:
        # A backslash followed by a space is a line break in Typst.
        people_typst = " \\ ".join(
            _format_people_typst(person) for person in _split_people(people)
        )
        label_typst = _escape_typst(people_label)
        people_line = rf"""

          #v({people_gap})
          #text(size: 24pt)[{label_typst}: {people_typst}]"""
    else:
        people_line = ""
    if footer:
        footer_typst = " \\ ".join(
            f"{label}: {_escape_typst(value)}" for label, value in footer
        )
        footer_line = rf"""
          #v(0.3cm)
          #text(size: 14pt, fill: rgb("#666666"))[{footer_typst}]"""
    else:
        footer_line = ""
    txt = rf"""
        ====

        #slide[
          #grid(
            columns: (20%, 80%),
            gutter: 0.5cm,
            align(top + left)[#image("{logo_path}", width: 3.5cm)],
            align(top + left)[
              #v(0.2cm)
              #text(size: 28pt)[{course_title}]
            ]
          )

          #v(1.5cm)
          #align(center)[#text(size: 32pt, weight: "bold", fill: rgb("#0066CC"))[{lesson_title}]]{people_line}{footer_line}
        ]
    """
    txt = hprint.dedent(txt)
    lines = [
        "```{=typst}",
        txt,
        "```",
        "",
    ]
    return lines


def _generate_title_slide(
    metadata: dict[str, str], output_format: str
) -> list[str]:
    """
    Dispatch to format-specific title slide generator.

    :param metadata: slide metadata, i.e., the `// <key>=<value>` directives
        (see `_get_logo_path()` and `_get_people()` for the optional ones)
    :param output_format: 'latex' or 'typst'
    :return: list of lines forming the title slide
    """
    hdbg.dassert_in(output_format, ("latex", "typst"))
    if output_format == "latex":
        txt = _generate_title_slide_latex(metadata)
    elif output_format == "typst":
        txt = _generate_title_slide_typst(metadata)
    else:
        raise ValueError(f"Invalid output_format='{output_format}'")
    return txt


# #############################################################################
# Process and transform lines.
# #############################################################################


def _expand_includes(lines: list[str]) -> list[str]:
    r"""
    Expand `// include:<FILE> "<TITLE>"` directives by inlining file sections.

    - Scan lines for include directives
    - Replace them with the body content of the specified section from the
      included file
        - The included file must have a header `# <TITLE>` (level 1),
        - Only the body content under that header (until the next level-1
          header) is inlined
        - The header itself is stripped.

    Relative file paths are resolved from the current working directory.

    :param lines: list of input lines
    :return: list of lines with includes expanded
    """
    hdbg.dassert_isinstance(lines, list)
    out: list[str] = []
    # Pattern: // include:<FILE> "<TITLE>"
    include_pattern = r'^\s*//\s*include:\s*(\S+)\s+"([^"]+)"\s*$'
    for i, line in enumerate(lines):
        m = re.match(include_pattern, line)
        if m:
            file_path = m.group(1)
            title = m.group(2)
            _LOG.debug(
                "Found include directive: file='%s' title='%s'",
                file_path,
                title,
            )
            # Resolve file path from current working directory if relative.
            if not os.path.isabs(file_path):
                file_path = os.path.join(os.getcwd(), file_path)
            file_path = os.path.abspath(file_path)
            hdbg.dassert_file_exists(
                file_path,
                "Include file not found: %s (resolved from relative path in line %d)",
                file_path,
                i,
            )
            # Read the included file.
            included_txt = hio.from_file(file_path)
            included_lines = included_txt.split("\n")
            # Check for nested includes and reject.
            for j, inc_line in enumerate(included_lines):
                hdbg.dassert(
                    not re.match(include_pattern, inc_line),
                    "Nested include directives not allowed: "
                    "file=%s line=%d has include directive",
                    file_path,
                    j,
                )
            # Extract section under `# <TITLE>`.
            section_lines = _extract_section(included_lines, title)
            hdbg.dassert_is_not(
                section_lines,
                None,
                "Section not found: file=%s title=%s",
                file_path,
                title,
            )
            out.extend(cast(list[str], section_lines))
        else:
            out.append(line)
    hdbg.dassert_isinstance(out, list)
    return out


def _validate_slide_names(lines: list[str]) -> None:
    """
    Validate that all slides (lines starting with '*') have non-whitespace titles.

    :param lines: list of lines to validate
    """
    header_list, _ = hmarkdo.extract_slides_from_markdown(lines)
    for header_info in header_list:
        hdbg.dassert_ne(
            header_info.description.strip(),
            "",
            "Slide at line %d has no title (only whitespace)",
            header_info.line_number,
        )


def _assert_no_existing_counters(lines: list[str]) -> None:
    """
    Assert that no slides already have counter-like format.

    Prevents conflicts with automatically-added counters.

    :param lines: list of lines to check
    """
    header_list, _ = hmarkdo.extract_slides_from_markdown(lines)
    counter_pattern = r"\(\d+/\d+\)\s*$"
    for header_info in header_list:
        hdbg.dassert(
            not re.search(counter_pattern, header_info.description),
            "Slide at line %d already has counter format (x/y): '%s'",
            header_info.line_number,
            header_info.description,
        )


def _add_duplicate_slide_counters(lines: list[str]) -> list[str]:
    """
    Add counters (x/y) to slides with duplicate names.

    For slides with identical titles, appends counter in format:
    "Original Title (1/n)", "Original Title (2/n)", etc.

    :param lines: list of lines to process
    :return: list of lines with counters added to duplicate slide names
    """
    header_list, _ = hmarkdo.extract_slides_from_markdown(lines)
    # Count occurrences of each slide name.
    name_counts: dict[str, int] = {}
    for header_info in header_list:
        name = header_info.description
        name_counts[name] = name_counts.get(name, 0) + 1
    # Build a mapping from line number to new title.
    line_updates: dict[int, str] = {}
    name_indices: dict[str, int] = {}
    for header_info in header_list:
        name = header_info.description
        count = name_counts[name]
        if count > 1:
            # This name appears multiple times, add counter.
            name_indices[name] = name_indices.get(name, 0) + 1
            new_name = f"{name} ({name_indices[name]}/{count})"
            line_updates[header_info.line_number] = new_name
    # Apply updates to the lines.
    out: list[str] = []
    for i, line in enumerate(lines, start=1):
        if i in line_updates:
            # Replace the slide title with the new title (with counter).
            new_title = line_updates[i]
            line = f"* {new_title}"
        out.append(line)
    return out


def _validate_unique_slide_names(lines: list[str]) -> None:
    """
    Validate that all slides have unique titles.

    :param lines: list of lines to validate
    """
    header_list, _ = hmarkdo.extract_slides_from_markdown(lines)
    seen_names: dict[str, int] = {}
    for header_info in header_list:
        name = header_info.description
        hdbg.dassert_not_in(
            name,
            seen_names,
            "Duplicate slide name found: '%s' at lines %d and %d",
            name,
            seen_names.get(name),
            header_info.line_number,
        )
        seen_names[name] = header_info.line_number


# TODO(gp): Use hmarkdown.process_lines().
# TODO(gp): Add a way to control the list of transformations.
def _transform_lines(
    lines: list[str],
    type_: str,
    is_qa: bool,
    output_format: str,
    *,
    actions: list[str] = _VALID_ACTIONS,
) -> list[str]:
    """
    Process the notes to convert them into a format suitable for pandoc.

    :param lines: list of lines of the notes
    :param type_: type of output to generate (e.g., `pdf`, `html`, `slides`)
    :param is_qa: True if the input is a QA file
    :param actions: list of actions to perform (default: all valid actions)
    :param output_format: output format for color commands (latex or typst)
    :return: list of processed lines
    """
    # Number of spaces used to indent QA answer lines.
    _NUM_SPACES = 2
    # Enable verbose per-step tracing of the line transformation pipeline.
    _TRACE = False
    _LOG.debug("\n%s", hprint.frame("transform_lines"))
    hdbg.dassert_isinstance(lines, list)
    lines = [line.rstrip("\n") for line in lines]
    # `hselacti.mark_action()` returns `Optional[List[str]]`, so track the
    # remaining actions in a separately typed variable instead of narrowing
    # the `actions` parameter's non-`Optional` type.
    remaining_actions: Optional[List[str]] = actions
    out: list[str] = []
    # a) Prepend some directive for pandoc, if they are missing.
    if output_format == "latex" and lines[0] != "---":
        txt = r"""
        ---
        fontsize: 10pt
        ---
        \let\emph\textit
        \let\uline\underline
        \let\ul\underline
        """
        txt = hprint.dedent(txt)
        out.append(txt)
    # b) Process text.
    # TODO(gp): We should use the approach of replacing chunks of text
    # that doesn't have to be transformed with placeholders.
    # True inside a block to skip.
    in_skip_block = False
    # True inside a code block.
    in_code_block = False
    # True inside a display math block ($$...$$).
    in_math_block = False
    # True inside an inline math context ($...$).
    in_inline_math = False
    for i, line in enumerate(tqdm(lines, desc="Transforming lines")):
        _LOG.debug("%s:line=%s", i, line)
        # 1) Remove comment block.
        if _TRACE:
            _LOG.debug("# Process comment block.")
        do_continue, in_skip_block = hmarkdo.process_comment_block(
            line, in_skip_block
        )
        # _LOG.debug("  -> do_continue=%s in_skip_block=%s",
        #   do_continue, in_skip_block)
        if do_continue:
            continue
        # 2) Process code block.
        if _TRACE:
            _LOG.debug("# Process code block.")
        # TODO(gp): Not sure why this is needed. For sure the extra spacing
        # creates a problem with the Python code blocks rendered by pandoc beamer.
        if False:
            do_continue, in_code_block, out_tmp = hmarkdo.process_code_block(
                line, in_code_block, i, lines
            )
            out.extend(out_tmp)
            if do_continue:
                continue
        # 3) Remove single line comment.
        if _TRACE:
            _LOG.debug("# Process single line comment.")
        do_continue = hmarkdo.process_single_line_comment(line)
        if do_continue:
            continue
        # 4) Expand abbreviations.
        if _TRACE:
            _LOG.debug("# Process abbreviations.")
        line = _process_abbreviations(line)
        # 5) Process enumerated list.
        if _TRACE:
            _LOG.debug("# Process enumerated list.")
        line = _process_enumerated_list(line)
        # 6) Colorize backticks (skip if inside code block).
        if _TRACE:
            _LOG.debug("# Colorize backticks.")
        if not in_code_block:
            line = _colorize_backticks(line, output_format=output_format)
        # TODO(gp): Not sure about this.
        # Update code block status based on triple backticks.
        if line.startswith("```"):
            in_code_block = not in_code_block
        # Update math block status based on $$ and $ BEFORE color processing.
        # This ensures we skip colors on lines with math delimiters for typst output.
        # Count how many times $$ appears and toggle in_math_block accordingly.
        dollar_pair_count = line.count("$$")
        for _ in range(dollar_pair_count):
            in_math_block = not in_math_block
        # For lines without $$, check for single $ (inline math).
        if dollar_pair_count == 0:
            single_dollar_count = line.count("$")
            if single_dollar_count % 2 == 1:
                in_inline_math = not in_inline_math
        # 7) Process color commands.
        if _TRACE:
            _LOG.debug("# Process color commands.")
        # For LaTeX output: \textcolor{} works in math mode, so process colors everywhere.
        # For Typst output: The backtick-wrapped syntax can't be used in LaTeX math
        # blocks, so skip processing on lines with or inside math delimiters.
        has_math_delimiters = ("$$" in line) or in_math_block or in_inline_math
        should_skip_for_typst = (
            output_format == "typst"
        ) and has_math_delimiters
        if output_format == "latex" or not should_skip_for_typst:
            line = hmarkdo.process_color_commands(
                line, output_format=output_format, skip_inline_math=True
            )
        # 7) Process question (skip if inside a fenced code block, so a
        # `* Title`-looking line that is really literal example text inside
        # the fence is not mistaken for a new slide/question boundary).
        if _TRACE:
            _LOG.debug("# Process question.")
        if not in_code_block:
            if type_ == "slides":
                do_continue, line = _process_question_to_slides(line)
            else:
                do_continue, line = _process_question_to_markdown(line)
            if do_continue:
                out.append(line)
                continue
        # 8) Process empty lines in the questions and answers.
        if _TRACE:
            _LOG.debug("# Process empty lines in the questions and answers.")
        if not is_qa:
            out.append(line)
        else:
            is_empty = line.rstrip(" ").lstrip(" ") == ""
            if not is_empty:
                # TODO(gp): Use is_header
                if line.startswith("#"):
                    # It's a chapter.
                    out.append(line)
                else:
                    # It's a line in an answer.
                    out.append(" " * _NUM_SPACES + line)
            else:
                # Empty line.
                prev_line_is_verbatim = ((i - 1) > 0) and lines[
                    i - 1
                ].startswith("```")
                next_line_is_verbatim = ((i + 1) < len(lines)) and (
                    lines[i + 1].startswith("```")
                )
                # The next line has a chapter or the start of a new note.
                next_line_is_chapter = ((i + 1) < len(lines)) and (
                    lines[i + 1].startswith("#") or lines[i + 1].startswith("* ")
                )
                _LOG.debug(
                    "  is_empty='%s' prev_line_is_verbatim='%s' next_line_is_chapter='%s'",
                    is_empty,
                    prev_line_is_verbatim,
                    next_line_is_chapter,
                )
                if (
                    next_line_is_chapter
                    or prev_line_is_verbatim
                    or next_line_is_verbatim
                ):
                    out.append(" " * _NUM_SPACES + line)
    # Post-process slides: colorize links and bullet points.
    if type_ == "slides":
        # Colorize links.
        to_execute, remaining_actions = hselacti.mark_action(
            "process_links", remaining_actions
        )
        # to_execute = False
        if to_execute:
            out = hmarkdo.format_md_links_to_latex_format(
                out, output_format=output_format
            )
        # Colorize bullets in the slides.

        def _colorize_bullets(
            slide_text: list[str],
            *,
            slide_title: str = "",
            slide_line_number: int = 0,
        ) -> list[str]:
            """
            Color bullet points in the slide.

            :param slide_text: list of lines in the slide
            :param slide_title: title of the slide (for error reporting)
            :param slide_line_number: line number where slide starts (for error
                reporting)
            :return: colorized slide text as a list of lines
            """
            slide_text_str = "\n".join(slide_text)
            try:
                text_out = hmarkdo.colorize_bullet_points_in_slide(
                    slide_text_str, output_format, use_abbreviations=False
                )
            except AssertionError as e:
                context = (
                    f"\nError occurred while processing slide:\n"
                    f"  Title: {slide_title}\n"
                    f"  Line: {slide_line_number}"
                )
                raise AssertionError(str(e) + context) from e
            text_out = text_out.split("\n")
            return text_out

        out_str = "\n".join(out)
        to_execute, remaining_actions = hselacti.mark_action(
            "colorize_bullets", remaining_actions
        )
        if to_execute:
            out_str = hmarkdo.process_slides(out_str, _colorize_bullets)
        out = out_str.split("\n")
    # out = out.split("\n")
    out_tmp = []
    # True inside a fenced code block (recomputed here since `out` was
    # rejoined/resplit above, so the per-line loop's `in_code_block` state
    # from step 7 no longer applies).
    in_code_block2 = False
    for line in out:
        if line.startswith("```"):
            in_code_block2 = not in_code_block2
            out_tmp.append(line)
            continue
        if in_code_block2:
            out_tmp.append(line)
            continue
        if type_ == "slides":
            do_continue, line = _process_question_to_slides(line)
        else:
            do_continue, line = _process_question_to_markdown(line)
        if do_continue:
            out_tmp.append(line)
            continue
        out_tmp.append(line)
    out = out_tmp
    # c) Clean up.
    _LOG.debug("Clean up")
    hdbg.dassert_isinstance(out, list)
    # Remove all the lines with only spaces.
    out_tmp = []
    for line in out:
        if re.search(r"^\s+$", line):
            line = ""
        out_tmp.append(line)
    # Return result.
    hdbg.dassert_isinstance(out_tmp, list)
    return out_tmp


def _remove_headers(lines: list[str], max_level: int) -> list[str]:
    """
    Remove all markdown headers from the lines that are smaller than level 3.

    :param lines: list of lines to process
    :param max_level: maximum level of headers to consider (default: 3)
    :return: list of lines with relevant headers removed
    """
    _LOG.debug("\n%s", hprint.frame("Remove headers smaller than level 3"))
    hdbg.dassert_isinstance(lines, list)
    out: list[str] = []
    for line in lines:
        is_header_line, level, _ = hmarkdo.is_header(line)
        # Exclude header lines with level 1 or 2 (i.e., smaller than level 3).
        if not (is_header_line and level < max_level):
            out.append(line)
    hdbg.dassert_isinstance(out, list)
    return out


def _preprocess_lines(
    lines: list[str],
    type_: str,
    toc_type: str,
    is_qa: bool,
    output_format: str,
    *,
    actions: list[str] = _VALID_ACTIONS,
) -> list[str]:
    """
    Preprocess the lines of the notes.

    :param lines: list of lines of the notes
    :param type_: type of output to generate
    :param toc_type: type of table of contents to add
    :param is_qa: True if the input is a QA file
    :param output_format: "latex" (default) or "typst"
    :param actions: list of actions to perform (default: all valid actions)
    :param output_format: output format for color commands (latex or typst)
    :return: list of preprocessed lines
    """
    hdbg.dassert_isinstance(lines, list)
    hdbg.dassert_in(output_format, ("latex", "typst"))
    # `hselacti.mark_action()` returns `Optional[List[str]]`, so track the
    # remaining actions in a separately typed variable instead of narrowing
    # the `actions` parameter's non-`Optional` type.
    remaining_actions: Optional[List[str]] = actions
    # Apply transformations.
    out = _transform_lines(lines, type_, is_qa, output_format, actions=actions)
    # Add TOC, if needed.
    if toc_type == "navigation":
        hdbg.dassert_eq(type_, "slides")
        max_level = 2
        expand_all_navigation = True
        out = hmartoc.add_navigation_slides(
            out,
            max_level,
            expand_all_navigation,
            output_format,
            sanity_check=True,
        )
    elif toc_type == "partial_navigation":
        hdbg.dassert_eq(type_, "slides")
        max_level = 2
        expand_all_navigation = False
        out = hmartoc.add_navigation_slides(
            out,
            max_level,
            expand_all_navigation,
            output_format,
            sanity_check=True,
        )
    elif toc_type == "remove_headers":
        # Remove headers smaller than level 4 so that we leave only the `*`.
        out = _remove_headers(out, max_level=4)
    # Validate slide names.
    to_execute, remaining_actions = hselacti.mark_action(
        "validate_slide_names", remaining_actions
    )
    if to_execute:
        _validate_slide_names(out)
    # Add duplicate slide counters.
    to_execute, remaining_actions = hselacti.mark_action(
        "add_duplicate_counters", remaining_actions
    )
    if to_execute:
        _assert_no_existing_counters(out)
        out = _add_duplicate_slide_counters(out)
    # Validate unique slide names.
    to_execute, remaining_actions = hselacti.mark_action(
        "validate_unique_slide_names", remaining_actions
    )
    if to_execute:
        _validate_unique_slide_names(out)
    hdbg.dassert_isinstance(out, list)
    return out


# #############################################################################
# CLI / entry points.
# #############################################################################


def _parse() -> argparse.ArgumentParser:
    """
    Parse command line arguments.

    :return: argument parser
    """
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    parser.add_argument("-i", "--input", action="store", type=str, required=True)
    parser.add_argument("-o", "--output", action="store", type=str, default="")
    parser.add_argument(
        "--type",
        required=True,
        choices=["pdf", "html", "slides"],
        action="store",
        help="Type of output to generate",
    )
    parser.add_argument(
        "--toc_type",
        action="store",
        default="none",
        choices=[
            "none",
            "pandoc_native",
            "navigation",
            "partial_navigation",
            "remove_headers",
        ],
        help=(
            "Type of table of contents to generate: "
            "'none' = no TOC; "
            "'pandoc_native' = use pandoc's native --toc option (depth 2); "
            "'navigation' = add custom navigation slides for headers (levels 1-3); "
            "'partial_navigation' = add custom navigation slides for headers (levels 1-3); "
            "'remove_headers' = remove headers smaller than level 3"
        ),
    )
    # TODO(gp): Unclear what it does.
    parser.add_argument(
        "--qa", action="store_true", default=False, help="The input file is QA"
    )
    parser.add_argument(
        "--output_format",
        action="store",
        default="latex",
        choices=["latex", "typst"],
        help="Output format (latex or typst)",
    )
    parser.add_argument(
        "--source_file",
        action="store",
        default="",
        help=(
            "File whose last change is shown on the title slide, when --input "
            "is derived from it (e.g., filtered). Default: --input"
        ),
    )
    parser.add_argument(
        "--no_timestamps",
        action="store_true",
        default=False,
        help=(
            "Don't show the last modification and compilation dates on the "
            "title slide, e.g., to get a reproducible output"
        ),
    )
    hselacti.add_action_arg(parser, _VALID_ACTIONS, _DEFAULT_ACTIONS)
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    """
    Execute the main preprocessing logic.

    :param parser: argument parser
    """
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    _LOG.info(
        "%s", hprint.color_highlight(f"> {hdbg.get_command_line()}", "green")
    )
    # Get the selected actions.
    actions = hselacti.select_actions(args, _VALID_ACTIONS, _DEFAULT_ACTIONS)
    _LOG.info("Selected actions: '%s'", actions)
    # Read file.
    txt = hio.from_file(args.input)
    # Process.
    lines = txt.split("\n")
    # Expand include directives before other preprocessing.
    lines = _expand_includes(lines)
    # Extract and expand metadata directives into title slide.
    metadata, lines = extract_slide_metadata(lines)
    slide_type = metadata.get("type", "")
    if slide_type:
        # A typo in the type (e.g., `ADIA_slide`) must not silently drop the
        # title slide.
        hdbg.dassert_in(slide_type, _SLIDE_TYPES, "Unknown `// type=` directive")
        if not args.no_timestamps:
            source_file = args.source_file or args.input
            metadata.update(_get_timestamps(source_file))
        title_lines = _generate_title_slide(metadata, args.output_format)
        lines = title_lines + lines
    out = _preprocess_lines(
        lines,
        args.type,
        args.toc_type,
        args.qa,
        args.output_format,
        actions=actions,
    )
    out = "\n".join(out)
    # Save results.
    hio.to_file(args.output, out)


if __name__ == "__main__":
    _main(_parse())
