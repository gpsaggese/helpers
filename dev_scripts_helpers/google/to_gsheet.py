#!/usr/bin/env -S uv run

# /// script
# dependencies = [
#   "google",
#   "googleapi",
#   "gspread",
#   "pandas",
#   "pyyaml",
#   "tqdm",
# ]
# ///

r"""
Load a CSV, TSV, or the tables of a markdown file to a Google Sheets document.

Input:
- --input_file reads the data from a file and --from_clipboard reads it from the
  system clipboard (with `pbpaste` on macOS, `xclip` or `xsel` on Linux). Exactly
  one of them is required, except with only --rename_tabs_file
- --input_format is the format of the data:
  - `csv` (default): comma-separated values
  - `tsv`: tab-separated values, e.g., the cells copied from a Google Sheet or
    an Excel file
  - `markdown`: a markdown document with one or more tables, e.g., a `.md` file
    or a table copied from it (see Markdown Tables)
- The numbers are parsed in the same way for all the formats, so they are written
  as numbers in the Google Sheet

Markdown Tables:
- A table is a row with `|`, e.g., `| a | b |`, followed by the separator row
  with the same number of cells, e.g., `|---|:-:|`, and by the data rows, until
  a blank line or a line without `|`
  - The text outside the tables (e.g., headings, paragraphs, lists) is ignored,
    and so are the tables inside fenced code blocks
  - An input with only one table can skip the separator row, e.g., a table copied
    from a rendered page: then the first row is the header
  - `\|` is a `|` inside a cell and the markdown in the cells (e.g., `**bold**`)
    is kept as text
- With one table, the table is written to one tab, as for the other formats (see
  Tab Selection)
- With many tables, each table is written to its own tab of the same Google
  Sheet, with the same rules of All Tabs for the existing tabs and for the new
  temporary Google Sheet
  - The tab name is the closest heading before the table, e.g., `## Results`
    gives `Results`, or `table_<N>` for a table without a heading before it,
    where `<N>` is the index of the table starting from 1
  - A repeated tab name gets the suffix ` (<K>)`, e.g., `Results (2)`
  - --tabname and --use_gid cannot be used

Tab Selection:
- By default, the gid in the URL is ignored. Use --tabname to specify which tab
  to write to (default: 'new_data').
- With --use_gid flag, the tab name is extracted from the gid in the URL and the
  --tabname argument is ignored. The URL must contain a gid for this to work.
- Use --tabname _ALL_ to upload many CSV files, one tab for each file (see
  All Tabs). It cannot be used with --from_clipboard or with an --input_format
  other than `csv`.

All Tabs:
- --input_file is the prefix of the files `<input_file without .csv>.<ID>.<tab_name>.csv`,
  e.g., the files saved by `from_gsheet.py --tabname _ALL_`, so that
  `from_gsheet.py` and `to_gsheet.py` do a roundtrip
  - E.g., `--input_file data.csv` finds `data.0.Sheet1.csv` and
    `data.1.My Data.csv` in the dir of `data.csv` and ignores the other files
  - The tab name is the `<tab_name>` of the file, where `%XX` is decoded to the
    character with the hex code `XX`
  - The files are written in the order of `<ID>`
- An empty file gives a tab with no cells. A file with only the header gives a tab
  with only the header
- With --url, the script fails before writing anything if a tab already exists and
  --overwrite is not specified. The tabs that are not in the files are not changed
  and the new tabs are added after them
- Without --url, the new temporary Google Sheet has the tabs of the files, in the
  order of `<ID>`. The script deletes its empty first tab if no file uses its name
- The CSV files store only the values, so formulas and formatting of the original
  Google Sheet are not restored
- --use_gid cannot be used

Temporary Sheet:
- If --url is not specified, a new Google Sheet named `tmp_file_<timestamp>` is
  created in the temporary Google Drive folder and the CSV is written to its
  first tab (unless --tabname is specified).

Formatting:
- By default the header row is frozen (--freeze_header) and bold (--bold_header).
  Use --no_freeze_header and --no_bold_header to skip them. Skipping a format
  leaves the tab as it is: it does not remove a freeze or a bold already there.
- --cell_style controls the style of the text in the cells:
  - `clip` (default): cut the text at the cell border
  - `wrap`: wrap the text in multiple lines and fit the row height to the text
  - `overflow`: let the text spill over the empty neighbor cells

# Usage Example

- Load CSV to a new temporary Google Sheet and open it in the browser:
> to_gsheet.py --input_file data.csv --open

- Load a TSV file to a new temporary Google Sheet:
> to_gsheet.py --input_file data.tsv --input_format tsv --open

- Load a markdown table to a new temporary Google Sheet:
> to_gsheet.py --input_file table.md --input_format markdown --open

- Load a markdown table copied to the clipboard to a new temporary Google Sheet:
> to_gsheet.py --from_clipboard --input_format markdown --open

- Load all the tables of a markdown file to a new temporary Google Sheet, one tab
  for each table:
> to_gsheet.py --input_file notes.md --input_format markdown --open

- Load CSV to a new tab (default tab name: 'new_data'):
> to_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/1UZiJlRqUhNiFEFhdmLzVkxQ1kll7hQhQE-rnzNuIz5c/edit"

- Load CSV to a specific tab:
> to_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/1UZiJlRqUhNiFEFhdmLzVkxQ1kll7hQhQE-rnzNuIz5c/edit" \
    --tabname "my_data"

- Overwrite an existing tab:
> to_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/1UZiJlRqUhNiFEFhdmLzVkxQ1kll7hQhQE-rnzNuIz5c/edit" \
    --tabname "my_data" \
    --overwrite

- Extract tab name from gid in URL (ignores --tabname):
> to_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/1UZiJlRqUhNiFEFhdmLzVkxQ1kll7hQhQE-rnzNuIz5c/edit?gid=123#gid=123" \
    --use_gid

- Open the tab in the browser after the upload:
> to_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/1UZiJlRqUhNiFEFhdmLzVkxQ1kll7hQhQE-rnzNuIz5c/edit" \
    --tabname "my_data" \
    --open

- Wrap the long text in the cells, instead of clipping it:
> to_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/1UZiJlRqUhNiFEFhdmLzVkxQ1kll7hQhQE-rnzNuIz5c/edit" \
    --tabname "my_data" \
    --cell_style wrap

- Do not freeze nor bold the header row:
> to_gsheet.py \
    --input_file data.csv \
    --url "https://docs.google.com/spreadsheets/d/1UZiJlRqUhNiFEFhdmLzVkxQ1kll7hQhQE-rnzNuIz5c/edit" \
    --tabname "my_data" \
    --no_freeze_header \
    --no_bold_header

- Roundtrip of all the tabs: download them to `data.<ID>.<tab_name>.csv` and upload
  them to a new temporary Google Sheet:
> from_gsheet.py \
    --url "https://docs.google.com/spreadsheets/d/1UZiJlRqUhNiFEFhdmLzVkxQ1kll7hQhQE-rnzNuIz5c/edit" \
    --tabname _ALL_ \
    --output_file data.csv
> to_gsheet.py \
    --input_file data.csv \
    --tabname _ALL_ \
    --open

Import as:

import dev_scripts_helpers.google.to_gsheet as dshgotgs
"""

import argparse
import csv
import io
import logging
import re
import webbrowser
from typing import Any, Dict, List, Tuple

import pandas as pd

import helpers.hclipboard as hclipbo
import helpers.hdbg as hdbg
import helpers.hgoogle_drive_api as hgodrapi
import helpers.hio as hio
import helpers.hparser as hparser
import helpers.hprint as hprint
import helpers.htimer as htimer

_LOG = logging.getLogger(__name__)

# Value of `--tabname` to upload all the tabs.
_ALL_TABS = "_ALL_"

# Values of `--input_format`.
_INPUT_FORMATS = ["csv", "tsv", "markdown"]

# #############################################################################


def _split_markdown_row(line: str) -> List[str]:
    r"""
    Split a row of a markdown table into its cells.

    E.g., `| a | b\|c |` gives `["a", "b|c"]`.

    :param line: row of the table, without the leading and trailing spaces
    :return: text of the cells, without the spaces around it
        - The leading and trailing `|` are optional, as in GitHub markdown
        - `\|` is a `|` inside a cell
    """
    # Split on the `|` that are not escaped by a `\`.
    cells = re.split(r"(?<!\\)\|", line)
    # Remove the empty cells before the leading `|` and after the trailing `|`.
    if line.startswith("|"):
        cells = cells[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        cells = cells[:-1]
    cells = [cell.strip().replace("\\|", "|") for cell in cells]
    return cells


def _is_separator_row(cells: List[str]) -> bool:
    """
    Check if the cells of a row are the separator row of a markdown table.

    E.g., the cells of `|---|:-:|` are `["---", ":-:"]` and give True.

    :param cells: text of the cells, as in `_split_markdown_row()`
    :return: whether there is at least a cell and each cell is a sequence of
        `-`, with an optional `:` before and after it for the alignment
    """
    is_separator = len(cells) > 0 and all(
        re.fullmatch(r":?-+:?", cell) for cell in cells
    )
    return is_separator


def _markdown_table_to_csv(text: str) -> str:
    """
    Convert a markdown table to CSV.

    E.g.,
    ```
    | col1 | col2 |
    |------|:----:|
    | 1    | a    |
    ```
    gives
    ```
    col1,col2
    1,a
    ```

    :param text: markdown table, with the header row, the separator row, and
        the data rows
        - The separator row is optional: without it, the first row is the
          header and the other rows are the data
        - The blank lines are ignored
    :return: CSV with the header row and the data rows
    """
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line != ""]
    # Check that the text contains only the table.
    lines_without_pipe = [line for line in lines if "|" not in line]
    hdbg.dassert_eq(
        lines_without_pipe,
        [],
        "The markdown input must contain only a table: found lines without '|'",
    )
    rows = [_split_markdown_row(line) for line in lines]
    header_row = rows[0]
    data_rows = rows[1:]
    # Skip the separator row, e.g., `|---|:-:|`, if there is one. A table
    # without it, e.g., one copied from a rendered page, is still accepted.
    if data_rows and _is_separator_row(data_rows[0]):
        data_rows = data_rows[1:]
    # Check that all the rows have the same number of cells.
    for line, row in zip(lines, rows):
        hdbg.dassert_eq(
            len(row),
            len(header_row),
            "Wrong number of cells in the row of the markdown table: '%s'",
            line,
        )
    # Write the rows as CSV, so that the cells with `,` or `"` are quoted.
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header_row)
    writer.writerows(data_rows)
    csv_text = buffer.getvalue()
    return csv_text


def _is_table_start(line: str, next_line: str) -> bool:
    """
    Check if a line is the header row of a markdown table.

    E.g., `| a | b |` followed by `|---|---|` gives True, while `| a | b |`
    followed by `|---|` gives False.

    :param line: line to check
    :param next_line: line after it
    :return: whether both lines have a `|` and the next line is a separator row
        with the same number of cells
    """
    is_table_start = False
    if "|" in line and "|" in next_line:
        separator_cells = _split_markdown_row(next_line)
        header_cells = _split_markdown_row(line)
        is_table_start = _is_separator_row(separator_cells) and len(
            separator_cells
        ) == len(header_cells)
    return is_table_start


def _extract_markdown_tables(text: str) -> List[Tuple[str, str]]:
    """
    Extract the tables from a markdown document.

    E.g.,
    ```
    # Results

    Some text.

    | col1 | col2 |
    |------|------|
    | 1    | a    |
    ```
    gives one table with the heading `Results` and the text of the 3 rows of
    the table.

    :param text: markdown document
    :return: heading and text of each table, in the order of the document
        - The heading is the text of the closest heading before the table, or
          `""` if there is no heading before it
        - A table is a row with `|`, followed by the separator row with the
          same number of cells, and by the next lines with `|`, until a blank
          line or a line without `|`
        - The tables inside the fenced code blocks are skipped
        - If there is no table with the separator row and each non-blank line
          has a `|`, the whole text is one table, e.g., a table copied from a
          rendered page, as in `_markdown_table_to_csv()`
    """
    # Match an ATX heading, e.g., `## Results ##`, capturing its text without
    # the optional closing `#`.
    heading_re = re.compile(r"#{1,6}\s+(.*?)(?:\s+#+)?")
    lines = [line.strip() for line in text.splitlines()]
    tables: List[Tuple[str, str]] = []
    heading = ""
    # Opening fence of the current code block, e.g., "```", or "" outside a
    # code block.
    fence = ""
    # Rows with `|` that are not in a table, e.g., the rows of a table after a
    # blank line, to warn about them.
    skipped_rows: List[str] = []
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        next_line = lines[idx + 1] if idx + 1 < len(lines) else ""
        fence_match = re.match(r"`{3,}|~{3,}", line)
        heading_match = heading_re.fullmatch(line)
        if fence != "":
            # Skip the lines of the code block, until the closing fence with at
            # least as many of the same characters as the opening fence.
            if line.startswith(fence) and line.strip(fence[0]) == "":
                fence = ""
            idx += 1
        elif fence_match:
            fence = fence_match.group(0)
            idx += 1
        elif heading_match:
            heading = heading_match.group(1)
            idx += 1
        elif _is_table_start(line, next_line):
            # Take the header row, the separator row, and the data rows.
            end_idx = idx + 2
            while end_idx < len(lines) and "|" in lines[end_idx]:
                end_idx += 1
            table_text = "\n".join(lines[idx:end_idx])
            _LOG.debug(hprint.to_str("heading idx end_idx"))
            tables.append((heading, table_text))
            idx = end_idx
        else:
            if line.startswith("|"):
                skipped_rows.append(line)
            idx += 1
    if tables:
        if skipped_rows:
            _LOG.warning(
                "Skipped %d rows with '|' outside the markdown tables, e.g., "
                "a table without the separator row: '%s'",
                len(skipped_rows),
                skipped_rows,
            )
    else:
        # Use the whole text as one table without the separator row.
        lines_without_pipe = [
            line for line in lines if line != "" and "|" not in line
        ]
        hdbg.dassert_eq(
            len(lines_without_pipe),
            0,
            "No markdown table found: a table in a markdown document needs the "
            "separator row, e.g., '|---|---|'. First lines without '|': %s",
            lines_without_pipe[:3],
        )
        tables = [("", text)]
    return tables


def _get_tab_names(headings: List[str]) -> List[str]:
    """
    Get a unique tab name for each table from the heading before it.

    E.g., `["Results", "", "results"]` gives
    `["Results", "table_2", "results (2)"]`.

    :param headings: heading of each table, or `""` for a table without a
        heading
    :return: tab name of each table
        - A table without a heading gets `table_<N>`, where `<N>` is the index
          of the table starting from 1
        - The heading is cut to 90 characters, so that the tab name stays under
          the limit of 100 characters of Google Sheets
        - Google Sheets does not allow two tabs with the same name, ignoring the
          case, so a repeated name gets the suffix ` (<K>)`, where `<K>` is the
          first count that gives a unique name
    """
    tab_names: List[str] = []
    # Lowercase names already used, since Google Sheets ignores the case.
    used_names = set()
    for idx, heading in enumerate(headings):
        base_name = heading[:90] if heading != "" else f"table_{idx + 1}"
        tab_name = base_name
        count = 1
        while tab_name.lower() in used_names:
            count += 1
            tab_name = f"{base_name} ({count})"
        used_names.add(tab_name.lower())
        tab_names.append(tab_name)
    return tab_names


def _read_table(text: str, sep: str) -> pd.DataFrame:
    """
    Parse delimited text, keeping markers like `N/A` as strings.

    `pd.read_csv()` reads `N/A`, `NA`, `null`, etc. as missing values, which
    would be uploaded as empty cells. Only the empty cells are missing values.

    :param text: delimited data with a header
    :param sep: column separator
    :return: DataFrame where the numbers are parsed as by `pd.read_csv()`
    """
    df = pd.read_csv(io.StringIO(text), sep=sep)
    # Read the same data as strings to get the original markers.
    text_df = pd.read_csv(
        io.StringIO(text), sep=sep, dtype=str, keep_default_na=False
    )
    for col in df.columns:
        is_marker = df[col].isna() & (text_df[col] != "")
        # Change only the columns with markers, to keep the type of the others.
        if is_marker.any():
            df[col] = df[col].astype(object).mask(is_marker, text_df[col])
    return df


def _text_to_df(text: str, input_format: str) -> pd.DataFrame:
    """
    Parse data in CSV, TSV, or markdown format.

    :param text: data to parse
    :param input_format: format of the data, one of `_INPUT_FORMATS`
    :return: DataFrame with the data
        - An empty or blank text (i.e., a tab with no cells) gives a DataFrame
          with no columns, instead of the error raised by `pd.read_csv()`
        - The markdown table is converted to CSV first, so that the numbers are
          parsed in the same way for all the formats
        - Markers like `N/A` are kept as strings, as in `_read_table()`
    """
    _LOG.debug(hprint.to_str("input_format"))
    hdbg.dassert_in(input_format, _INPUT_FORMATS)
    if text.strip() == "":
        df = pd.DataFrame()
    elif input_format == "csv":
        df = _read_table(text, ",")
    elif input_format == "tsv":
        df = _read_table(text, "\t")
    else:
        csv_text = _markdown_table_to_csv(text)
        df = _read_table(csv_text, ",")
    return df


def _markdown_to_dfs(text: str) -> Dict[str, pd.DataFrame]:
    """
    Parse all the tables of a markdown document.

    :param text: markdown document
    :return: map from the tab name to the DataFrame of each table, in the order
        of the document
        - The tables are found as in `_extract_markdown_tables()` and the tab
          names are built from their headings as in `_get_tab_names()`
        - There is always at least one table
    """
    tables = _extract_markdown_tables(text)
    headings = [heading for heading, _ in tables]
    tab_names = _get_tab_names(headings)
    tab_name_to_df = {}
    for tab_name, (_, table_text) in zip(tab_names, tables):
        df = _text_to_df(table_text, "markdown")
        _LOG.info(
            "Found markdown table with %d rows and %d columns for tab '%s'",
            len(df),
            len(df.columns),
            tab_name,
        )
        tab_name_to_df[tab_name] = df
    return tab_name_to_df


def _read_csv(file_name: str) -> pd.DataFrame:
    """
    Read a CSV file.

    :param file_name: path to the CSV file
    :return: DataFrame with the content of the file, as in `_text_to_df()`
    """
    _LOG.debug(hprint.to_str("file_name"))
    text = hio.from_file(file_name)
    df = _text_to_df(text, "csv")
    return df


def _read_text(input_file: str, from_clipboard: bool, input_format: str) -> str:
    """
    Read the data to upload from a file or from the system clipboard.

    :param input_file: path to the file with the data, used only if
        `from_clipboard` is False
    :param from_clipboard: whether to read the data from the clipboard
    :param input_format: format of the data, one of `_INPUT_FORMATS`, used
        only to log it
    :return: text of the data, to parse with `_text_to_df()` or
        `_markdown_to_dfs()`
    """
    _LOG.debug(hprint.to_str("input_file from_clipboard input_format"))
    if from_clipboard:
        _LOG.info("Reading %s data from the clipboard", input_format)
        text = hclipbo.get_clipboard_content()
    else:
        hdbg.dassert_path_exists(input_file)
        _LOG.info("Reading %s file: '%s'", input_format, input_file)
        text = hio.from_file(input_file)
    return text


def _read_all_tab_files(input_file: str) -> Dict[str, pd.DataFrame]:
    """
    Read the CSV files that store the tabs of a Google Sheet.

    :param input_file: prefix of the CSV files, as in
        `hgodrapi.get_tab_csv_files()`
    :return: map from the tab name to its DataFrame, in the order of the tab IDs
    """
    _LOG.debug(hprint.to_str("input_file"))
    tab_name_to_df = {}
    for tab_id, tab_name, tab_file in hgodrapi.get_tab_csv_files(input_file):
        _LOG.info(
            "Reading tab '%s' with ID '%d' from CSV file '%s'",
            tab_name,
            tab_id,
            tab_file,
        )
        tab_name_to_df[tab_name] = _read_csv(tab_file)
    return tab_name_to_df


def _write_tab(
    df: pd.DataFrame,
    url: str,
    tab_name: str,
    *,
    freeze_header: bool,
    bold_header: bool,
    cell_style: str,
    credentials: Any,
) -> None:
    """
    Write a DataFrame to a tab of a Google Sheet.

    :param df: data to write
    :param url: URL of the Google Sheets document
    :param tab_name: name of the tab to write to
    :param freeze_header: whether to freeze the header row
    :param bold_header: whether to make the header row bold
    :param cell_style: style of the cells, as in `hgodrapi.to_gsheet()`
    :param credentials: Google credentials object
    """
    _LOG.debug(
        hprint.to_str("url tab_name freeze_header bold_header cell_style")
    )
    _LOG.info(
        "Writing %d rows and %d columns to tab '%s' in Google Sheet",
        len(df),
        len(df.columns),
        tab_name,
    )
    with htimer.TimedScope(logging.INFO, f"Writing tab '{tab_name}'"):
        hgodrapi.to_gsheet(
            df,
            url,
            tab_name=tab_name,
            freeze_rows=freeze_header,
            bold_header=bold_header,
            cell_style=cell_style,
            credentials=credentials,
        )


def _write_all_tabs(
    tab_name_to_df: Dict[str, pd.DataFrame],
    url: str,
    existing_tabs: List[str],
    *,
    is_tmp_gsheet: bool,
    freeze_header: bool,
    bold_header: bool,
    cell_style: str,
    credentials: Any,
    delete_other_tabs: bool = False,
) -> None:
    """
    Write each DataFrame to the tab with the same name in a Google Sheet.

    :param tab_name_to_df: map from the tab name to its DataFrame, in the order
        of the tabs
    :param url: URL of the Google Sheets document
    :param existing_tabs: names of the tabs that are in the Google Sheet
    :param is_tmp_gsheet: whether the Google Sheet is a new temporary one
        - Its tabs become exactly the passed tabs, in order: the script deletes
          the empty first tab, if no tab uses its name, and orders the tabs
    :param freeze_header: whether to freeze the header row of each tab
    :param bold_header: whether to make the header row bold in each tab
    :param cell_style: style of the cells, as in `hgodrapi.to_gsheet()`
    :param credentials: Google credentials object
    :param delete_other_tabs: whether to delete the tabs that are not passed and
        order the other tabs
    """
    _LOG.debug(
        hprint.to_str("url existing_tabs is_tmp_gsheet delete_other_tabs")
    )
    tab_names = list(tab_name_to_df.keys())
    for tab_name, df in tab_name_to_df.items():
        _LOG.info(
            "Writing %d rows and %d columns to tab '%s' in Google Sheet",
            len(df),
            len(df.columns),
            tab_name,
        )
    # Write the tabs in order. The tabs that do not exist are added at the end.
    # The Google Sheet is opened only once for all the tabs.
    hgodrapi.to_gsheet_tabs(
        tab_name_to_df,
        url,
        freeze_rows=freeze_header,
        bold_header=bold_header,
        cell_style=cell_style,
        credentials=credentials,
    )
    # Make the tabs of the Google Sheet match the passed tabs. A new temporary
    # one has only the empty default tab to delete.
    if is_tmp_gsheet or delete_other_tabs:
        with htimer.TimedScope(logging.INFO, "Cleaning up the tabs"):
            for other_tab in existing_tabs:
                if other_tab not in tab_names:
                    _LOG.warning("Deleting tab '%s'", other_tab)
                    hgodrapi.delete_tab_from_gsheet(
                        url, other_tab, credentials=credentials
                    )
            hgodrapi.reorder_tabs_in_gsheet(
                url, tab_names, credentials=credentials
            )


# #############################################################################


def _parse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=hparser.CustomHelpFormatter,
    )
    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument(
        "--input_file",
        action="store",
        default="",
        help="Path to the input file (with `--tabname %s`, the prefix of the "
        "input CSV files)" % _ALL_TABS,
    )
    input_group.add_argument(
        "--from_clipboard",
        action="store_true",
        help="Read the data from the system clipboard, instead of a file",
    )
    parser.add_argument(
        "--input_format",
        action="store",
        choices=_INPUT_FORMATS,
        default="csv",
        help="Format of the input data (`markdown` writes each table of a "
        "markdown document with many tables to its own tab)",
    )
    parser.add_argument(
        "--url",
        action="store",
        default="",
        help="URL of the Google Sheets document (default: create a new "
        "temporary Google Sheet)",
    )
    parser.add_argument(
        "--tabname",
        action="store",
        default="",
        help="Name of the tab to write to, or `%s` to write all the CSV files, "
        "one tab for each (default: 'new_data' for an existing Google Sheet, "
        "the first tab for a new temporary Google Sheet)" % _ALL_TABS,
    )
    parser.add_argument(
        "--use_gid",
        action="store_true",
        default=False,
        help="Extract tab name from gid in the URL instead of using --tabname",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        default=False,
        help="Overwrite the tab(s) if they already exist",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        default=False,
        help="Open the tab in the browser after writing the data",
    )
    hparser.add_bool_arg(
        parser,
        "freeze_header",
        default_value=True,
        help_="Freeze the header row (the option does not unfreeze a tab that "
        "is already frozen)",
    )
    hparser.add_bool_arg(
        parser,
        "bold_header",
        default_value=True,
        help_="Make the header row bold (the option does not remove the bold "
        "from a header that is already bold)",
    )
    parser.add_argument(
        "--cell_style",
        action="store",
        choices=list(hgodrapi.CELL_STYLE_TO_WRAP_STRATEGY),
        default="clip",
        help="Style of the text in the cells: cut at the cell border (clip), "
        "wrapped in multiple lines (wrap), or spilled over the empty neighbor "
        "cells (overflow)",
    )
    hgodrapi.add_tab_management_args(parser)
    hgodrapi.add_google_auth_arg(parser)
    hparser.add_verbosity_arg(parser)
    return parser


def _main(parser: argparse.ArgumentParser) -> None:
    args = parser.parse_args()
    hdbg.init_logger(verbosity=args.log_level, use_exec_path=True)
    hgodrapi.parse_google_auth_arg(args)
    # Measure the total time, to see which phase is slow.
    total_timer = htimer.Timer()
    write_all_tabs = args.tabname == _ALL_TABS
    hdbg.dassert_imply(
        write_all_tabs,
        not args.use_gid,
        "Cannot use --use_gid flag with --tabname %s",
        _ALL_TABS,
    )
    # The files of all the tabs are CSV files on disk.
    hdbg.dassert_imply(
        write_all_tabs,
        not args.from_clipboard,
        "Cannot use --from_clipboard with --tabname %s",
        _ALL_TABS,
    )
    hdbg.dassert_imply(
        write_all_tabs,
        args.input_format == "csv",
        "Cannot use --input_format %s with --tabname %s",
        args.input_format,
        _ALL_TABS,
    )
    has_input = bool(args.input_file) or args.from_clipboard
    hdbg.dassert(
        has_input or args.rename_tabs_file,
        "Specify --input_file, --from_clipboard, or --rename_tabs_file",
    )
    hgodrapi.check_tab_management_args(args)
    if not has_input:
        hdbg.dassert(
            not args.tabname and not args.use_gid and not args.delete_other_tabs,
            "--tabname, --use_gid, and --delete_other_tabs require an input",
        )
    # Read the input, before using the Google Sheet, so that a wrong input does
    # not leave a new temporary Google Sheet behind.
    renames = hgodrapi.read_tab_rename_file(args.rename_tabs_file)
    tab_name_to_df: Dict[str, pd.DataFrame] = {}
    df = pd.DataFrame()
    if not has_input:
        pass
    elif write_all_tabs:
        with htimer.TimedScope(logging.INFO, "Reading the CSV files"):
            tab_name_to_df = _read_all_tab_files(args.input_file)
    else:
        text = _read_text(
            args.input_file, args.from_clipboard, args.input_format
        )
        if args.input_format == "markdown":
            tab_name_to_df = _markdown_to_dfs(text)
            # Write a markdown document with many tables to one tab for each
            # table, named after the heading of the table.
            write_all_tabs = len(tab_name_to_df) > 1
            hdbg.dassert_imply(
                write_all_tabs,
                args.tabname == "" and not args.use_gid,
                "Cannot use --tabname or --use_gid with a markdown input with "
                "%d tables: the tab names come from the headings of the tables",
                len(tab_name_to_df),
            )
            df = next(iter(tab_name_to_df.values()))
        else:
            df = _text_to_df(text, args.input_format)
        if not write_all_tabs:
            _LOG.info("Loaded %d rows and %d columns", len(df), len(df.columns))
    hdbg.dassert_imply(
        args.delete_other_tabs,
        write_all_tabs,
        "--delete_other_tabs requires --tabname %s or many markdown tables",
        _ALL_TABS,
    )
    # Without a URL, create a new temporary Google Sheet.
    url = args.url
    is_tmp_gsheet = url == ""
    # Get credentials.
    with htimer.TimedScope(logging.INFO, "Loading Google API credentials"):
        credentials = hgodrapi.get_credentials(create_files=is_tmp_gsheet)
    hdbg.dassert_imply(
        args.use_gid,
        not is_tmp_gsheet,
        "Cannot use --use_gid flag without --url",
    )
    if is_tmp_gsheet:
        with htimer.TimedScope(logging.INFO, "Creating temporary Google Sheet"):
            url = hgodrapi.create_tmp_gsheet(credentials=credentials)
        _LOG.info("Created temporary Google Sheet: '%s'", url)
    # Print information about the Google Sheet.
    with htimer.TimedScope(logging.INFO, "Getting Google Sheet information"):
        hgodrapi.print_info_about_google_url(url, credentials=credentials)
        existing_tabs = hgodrapi.get_tabs_from_gsheet(
            url, credentials=credentials
        )
    # Check the writes against the renamed tabs, before changing the document.
    existing_tabs = hgodrapi.apply_tab_renames(existing_tabs, renames)
    # Find the tab to write, when writing one tab.
    tab_name = ""
    if has_input and not write_all_tabs:
        # Determine tab name: if --use_gid is provided, extract from URL.
        tab_name = args.tabname
        if args.use_gid:
            gid = hgodrapi._extract_gid_from_url(url)
            hdbg.dassert_is_not(
                gid,
                None,
                "No gid found in URL. Cannot use --use_gid flag without gid in URL: %s",
                url,
            )
            spreadsheet_id = hgodrapi._extract_file_id_from_url(url)
            tab_name = hgodrapi.get_tab_name_from_gid(
                spreadsheet_id, gid, credentials=credentials
            )
            _LOG.info(
                "Using --use_gid flag, extracted tab name '%s' from gid '%s'",
                tab_name,
                gid,
            )
            # The tab of the gid may be renamed below.
            tab_name = dict(renames).get(tab_name, tab_name)
        elif tab_name == "":
            if is_tmp_gsheet:
                # Use the empty first tab of the new Google Sheet.
                tab_name = existing_tabs[0]
            else:
                tab_name = "new_data"
    # Fail before changing the Google Sheet if a tab can't be written. A new
    # temporary one has nothing to lose.
    if not (args.overwrite or args.delete_other_tabs or is_tmp_gsheet):
        tab_names = list(tab_name_to_df) if write_all_tabs else [tab_name]
        hdbg.dassert_eq(
            [name for name in tab_names if name in existing_tabs],
            [],
            "Tabs already exist in the Google Sheet: use --overwrite to replace "
            "them",
        )
    if renames:
        hgodrapi.rename_tabs_in_gsheet(url, renames, credentials=credentials)
    if write_all_tabs:
        # Write one tab for each CSV file or markdown table.
        with htimer.TimedScope(logging.INFO, "Writing all the tabs"):
            _write_all_tabs(
                tab_name_to_df,
                url,
                existing_tabs,
                is_tmp_gsheet=is_tmp_gsheet,
                freeze_header=args.freeze_header,
                bold_header=args.bold_header,
                cell_style=args.cell_style,
                credentials=credentials,
                delete_other_tabs=args.delete_other_tabs,
            )
        # Open the first tab, if requested.
        tab_name = next(iter(tab_name_to_df))
    elif has_input:
        # Write data to Google Sheet.
        _write_tab(
            df,
            url,
            tab_name,
            freeze_header=args.freeze_header,
            bold_header=args.bold_header,
            cell_style=args.cell_style,
            credentials=credentials,
        )
    if has_input:
        _LOG.info("Successfully wrote data to Google Sheet")
    _LOG.info("Total time: %s", htimer.stop_timer(total_timer))
    if args.open:
        tab_url = url
        if tab_name:
            tab_url = hgodrapi.get_gsheet_tab_url(
                url, tab_name, credentials=credentials
            )
        _LOG.info("Opening '%s' in the browser", tab_url)
        webbrowser.open(tab_url)


if __name__ == "__main__":
    _main(_parse())
