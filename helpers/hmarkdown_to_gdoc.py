"""
Convert Markdown to the requests of the Google Docs API `batchUpdate` method.

The Docs API has no Markdown import, so the Markdown is translated in requests
that insert and format the text of an empty tab.

Supported elements: headings, bold, italic, strikethrough, links, inline code,
code blocks, bulleted and numbered lists, block quotes and tables. The other
elements (e.g., images, HTML, horizontal rules) are written as plain text.

Import as:

import helpers.hmarkdown_to_gdoc as hmatogdo
"""

import dataclasses
import logging
import re
from typing import Any, Dict, List, Union

import markdown_it
import markdown_it.token

_LOG = logging.getLogger(__name__)


@dataclasses.dataclass
class _Run:
    """
    Store a piece of text with a single style.
    """

    text: str
    # Fields of the `TextStyle` of the Docs API.
    style: Dict[str, Any] = dataclasses.field(default_factory=dict)


@dataclasses.dataclass
class _Paragraph:
    """
    Store a paragraph of a Google Doc.
    """

    runs: List[_Run]
    named_style: str = "NORMAL_TEXT"
    # Indentation in points.
    indent: int = 0
    # ID of the outermost list containing the paragraph, or 0 outside lists.
    list_id: int = 0
    # Nesting level in the list, starting from 0.
    list_level: int = 0
    # Whether the outermost list is numbered.
    is_ordered: bool = False


@dataclasses.dataclass
class _Table:
    """
    Store a table as a list of rows of cells, each one with its text runs.
    """

    rows: List[List[List[_Run]]]


# #############################################################################
# Parsing
# #############################################################################


def _clean_text(text: str) -> str:
    """
    Remove the characters that the Docs API strips from the inserted text.

    Removing them in advance keeps the computed indices correct.

    :param text: text to clean
    :return: cleaned text
    """
    # Keep the tab and the vertical tab, which is a line break in a paragraph.
    text = re.sub(r"[\x00-\x08\x0a\x0c-\x1f\ue000-\uf8ff]", "", text)
    return text


def _parse_inline(tokens: List[markdown_it.token.Token]) -> List[_Run]:
    """
    Convert the children of an inline token in text runs.

    :param tokens: children of an inline token
    :return: text runs
    """
    runs: List[_Run] = []
    style: Dict[str, Any] = {}
    # Text to add after a link that can't be a link in a Google Doc.
    link_suffix = ""
    style_keys = {"strong": "bold", "em": "italic", "s": "strikethrough"}
    code_style = {"weightedFontFamily": {"fontFamily": "Courier New"}}
    for token in tokens:
        name, _, action = token.type.rpartition("_")
        if name in style_keys:
            if action == "open":
                style[style_keys[name]] = True
            else:
                style.pop(style_keys[name], None)
        elif token.type == "link_open":
            url = str(token.attrGet("href"))
            if re.match("(https?|mailto):", url):
                style["link"] = {"url": url}
            elif not url.startswith("#"):
                link_suffix = f" ({url})"
        elif token.type == "link_close":
            style.pop("link", None)
            if link_suffix:
                runs.append(_Run(_clean_text(link_suffix), dict(style)))
                link_suffix = ""
        elif token.type == "code_inline":
            runs.append(
                _Run(_clean_text(token.content), {**style, **code_style})
            )
        elif token.type == "softbreak":
            runs.append(_Run(" ", dict(style)))
        elif token.type == "hardbreak":
            runs.append(_Run("\x0b", dict(style)))
        elif token.type == "image":
            src = str(token.attrGet("src"))
            if src.startswith("data:"):
                _LOG.warning("Skipping an image embedded in the Markdown")
                text = f"[image: {token.content}]"
            else:
                text = f"![{token.content}]({src})"
            runs.append(_Run(_clean_text(text), dict(style)))
        else:
            runs.append(_Run(_clean_text(token.content), dict(style)))
    runs = [run for run in runs if run.text]
    return runs


def _parse_markdown(markdown: str) -> List[Union[_Paragraph, _Table]]:
    """
    Convert Markdown in a list of paragraphs and tables.

    :param markdown: Markdown text
    :return: blocks in the order of the document
    """
    parser = markdown_it.MarkdownIt("commonmark").enable(
        ["table", "strikethrough"]
    )
    blocks: List[Union[_Paragraph, _Table]] = []
    # Whether each of the open lists is numbered.
    lists: List[bool] = []
    # Whether the marker of each open list item was already used.
    item_used: List[bool] = []
    list_id = 0
    quote_depth = 0
    named_style = "NORMAL_TEXT"
    table_rows: List[List[List[_Run]]] = []
    in_table = False
    for token in parser.parse(markdown):
        if token.type in ("bullet_list_open", "ordered_list_open"):
            if not lists:
                list_id += 1
            lists.append(token.type == "ordered_list_open")
        elif token.type in ("bullet_list_close", "ordered_list_close"):
            lists.pop()
        elif token.type == "list_item_open":
            item_used.append(False)
        elif token.type == "list_item_close":
            item_used.pop()
        elif token.type == "blockquote_open":
            quote_depth += 1
        elif token.type == "blockquote_close":
            quote_depth -= 1
        elif token.type == "heading_open":
            named_style = f"HEADING_{token.tag[1:]}"
        elif token.type == "heading_close":
            named_style = "NORMAL_TEXT"
        elif token.type == "table_open":
            in_table = True
            table_rows = []
        elif token.type == "table_close":
            in_table = False
            blocks.append(_Table(table_rows))
        elif token.type == "tr_open":
            table_rows.append([])
        elif token.type == "inline":
            runs = _parse_inline(token.children or [])
            if in_table:
                # Make the header row bold.
                if len(table_rows) == 1:
                    for run in runs:
                        run.style["bold"] = True
                table_rows[-1].append(runs)
                continue
            paragraph = _Paragraph(
                runs, named_style=named_style, indent=36 * quote_depth
            )
            if lists:
                if item_used[-1]:
                    # Continuation of a list item: indent it without a marker.
                    paragraph.indent += 36 * len(lists)
                else:
                    item_used[-1] = True
                    paragraph.list_id = list_id
                    paragraph.list_level = len(lists) - 1
                    paragraph.is_ordered = lists[0]
            blocks.append(paragraph)
        elif token.type in ("fence", "code_block", "html_block"):
            style: Dict[str, Any] = {}
            if token.type != "html_block":
                style = {"weightedFontFamily": {"fontFamily": "Courier New"}}
            for line in token.content.rstrip("\n").split("\n"):
                runs = [_Run(_clean_text(line), dict(style))]
                runs = [run for run in runs if run.text]
                blocks.append(_Paragraph(runs, indent=36 * quote_depth))
        elif token.type == "hr":
            blocks.append(_Paragraph([_Run("---")]))
    return blocks


# #############################################################################
# Requests
# #############################################################################


def _get_length(text: str) -> int:
    """
    Get the length of a text in UTF-16 code units, as used by the Docs API.
    """
    return len(text.encode("utf-16-le")) // 2


class _RequestBuilder:
    """
    Build the requests that append blocks at the end of an empty tab.
    """

    def __init__(self, tab_id: str) -> None:
        self._tab_id = tab_id
        # Index of the empty paragraph at the end of the tab.
        self._index = 1
        self._inserts: List[Dict[str, Any]] = []
        self._paragraph_styles: List[Dict[str, Any]] = []
        self._text_styles: List[Dict[str, Any]] = []
        # `[list_id, start, end, is_ordered]` of each contiguous list chunk.
        self._list_ranges: List[List[Any]] = []

    def add_paragraph(self, paragraph: _Paragraph) -> None:
        """
        Append a paragraph.
        """
        # The Docs API derives the nesting level from the leading tabs.
        tabs = "\t" * paragraph.list_level
        text = tabs + "".join(run.text for run in paragraph.runs) + "\n"
        start = self._index
        end = start + _get_length(text)
        self._insert_text(start, text)
        self._add_paragraph_style(
            start, end, paragraph.named_style, paragraph.indent
        )
        self._add_text_styles(start + len(tabs), paragraph.runs)
        if paragraph.list_id:
            last = self._list_ranges[-1] if self._list_ranges else None
            if last and last[0] == paragraph.list_id and last[2] == start:
                last[2] = end
            else:
                self._list_ranges.append(
                    [paragraph.list_id, start, end, paragraph.is_ordered]
                )
        self._index = end

    def add_table(self, table: _Table) -> None:
        """
        Append a table.
        """
        num_rows = len(table.rows)
        num_cols = max(len(row) for row in table.rows)
        start = self._index
        self._inserts.append(
            {
                "insertTable": {
                    "rows": num_rows,
                    "columns": num_cols,
                    "location": self._location(start),
                }
            }
        )
        # The API adds an empty paragraph before the table.
        self._add_paragraph_style(start, start + 1, "NORMAL_TEXT", 0)
        # In an empty table each cell takes 2 indices and each row 1 more.
        row_length = 2 * num_cols + 1
        text_length = 0
        for row_idx, row in enumerate(table.rows):
            for col_idx, runs in enumerate(row):
                text = "".join(run.text for run in runs)
                if not text:
                    continue
                index = (
                    start + 4 + row_idx * row_length + 2 * col_idx + text_length
                )
                self._insert_text(index, text)
                self._add_text_styles(index, runs)
                text_length += _get_length(text)
        # 1 for the paragraph before the table, 2 for its start and end.
        self._index = start + 3 + num_rows * row_length + text_length

    def get_requests(self) -> List[Dict[str, Any]]:
        """
        Return all the requests, in the order in which they must be applied.
        """
        # Creating the bullets removes the leading tabs and shifts the following
        # text, so the bullets are created last, from the end to the start.
        bullets = []
        for _, start, end, is_ordered in reversed(self._list_ranges):
            preset = (
                "NUMBERED_DECIMAL_ALPHA_ROMAN"
                if is_ordered
                else "BULLET_DISC_CIRCLE_SQUARE"
            )
            bullets.append(
                {
                    "createParagraphBullets": {
                        "range": self._range(start, end),
                        "bulletPreset": preset,
                    }
                }
            )
        requests = (
            self._inserts + self._paragraph_styles + self._text_styles + bullets
        )
        return requests

    def _location(self, index: int) -> Dict[str, Any]:
        return {"index": index, "tabId": self._tab_id}

    def _range(self, start: int, end: int) -> Dict[str, Any]:
        return {"startIndex": start, "endIndex": end, "tabId": self._tab_id}

    def _insert_text(self, index: int, text: str) -> None:
        self._inserts.append(
            {"insertText": {"location": self._location(index), "text": text}}
        )

    def _add_paragraph_style(
        self, start: int, end: int, named_style: str, indent: int
    ) -> None:
        style: Dict[str, Any] = {"namedStyleType": named_style}
        if indent:
            style["indentStart"] = {"magnitude": indent, "unit": "PT"}
            style["indentFirstLine"] = {"magnitude": indent, "unit": "PT"}
        self._paragraph_styles.append(
            {
                "updateParagraphStyle": {
                    "range": self._range(start, end),
                    "paragraphStyle": style,
                    "fields": ",".join(style),
                }
            }
        )

    def _add_text_styles(self, index: int, runs: List[_Run]) -> None:
        for run in runs:
            end = index + _get_length(run.text)
            if run.style:
                self._text_styles.append(
                    {
                        "updateTextStyle": {
                            "range": self._range(index, end),
                            "textStyle": run.style,
                            "fields": ",".join(sorted(run.style)),
                        }
                    }
                )
            index = end


def markdown_to_gdoc_requests(
    markdown: str, tab_id: str
) -> List[Dict[str, Any]]:
    """
    Build the requests that write Markdown in an empty tab of a Google Doc.

    :param markdown: Markdown text
    :param tab_id: ID of the tab to write, which must be empty
    :return: requests for the `batchUpdate` method of the Docs API
    """
    builder = _RequestBuilder(tab_id)
    for block in _parse_markdown(markdown):
        if isinstance(block, _Table):
            builder.add_table(block)
        else:
            builder.add_paragraph(block)
    requests = builder.get_requests()
    return requests
