"""Undo hand wrapping in Markdown, as GitHub shows each newline in a PR.

Only a line that looks wrapped is joined to the one before. Where in doubt, the
newline stays, as that can't break the Markdown.
"""

import re

# A line is wrapped if the next word would have taken it past this width
WIDTH = 65

FENCE = re.compile(r"\s*(?:(?:[-*+]|\d+[.)])\s+)?(`{3,}|~{3,})")
ITEM = re.compile(r"\s*(?:[-*+]|\d+[.)])\s")
# A heading, quote, HTML, underline, rule or link definition
BLOCK = re.compile(r"\s*(?:#|>|<|=+\s*$|([-*_])(?:\s*\1){2,}\s*$|\[.*\]:)")
# A link or code span is one word, as a wrapper doesn't break it
WORD = re.compile(r"\[[^\]]*\]\([^)]*\)\S*|`[^`]*`\S*|\S+")


def is_text(line):
    """Whether a line is part of a paragraph or list item."""
    # A pipe may make it a table row
    return bool(line.strip()) and "|" not in line and not BLOCK.match(line)


def unwrap(text):
    """The text with each wrapped paragraph and list item on one line."""
    lines = []
    fence = None  # the marker that opened the code block we're in
    raw = None  # what ends the HTML we're in
    before = ""  # the line before, as written, if the next may join it
    for line in text.split("\n"):
        line = line.removesuffix("\r")
        marker = FENCE.match(line)
        if fence:
            lines.append(line)
            if marker and marker[1].startswith(fence):
                if not line[marker.end() :].strip():
                    fence = None
            continue
        if raw is not None:
            lines.append(line)
            if raw in line if raw else not line.strip():
                raw = None
            continue
        if marker:
            fence = marker[1]
        elif line.lstrip().startswith("<!--"):
            raw = None if "-->" in line else "-->"
        elif line.lstrip().startswith("<"):
            raw = ""  # to the next blank line
        item = ITEM.match(line)
        joins = (
            before
            and not marker
            and not item
            and is_text(line)
            and len(f"{before} {WORD.search(line)[0]}") > WIDTH
        )
        if joins:
            lines[-1] = f"{lines[-1].rstrip()} {line.lstrip()}"
        else:
            lines.append(line)
        # An indented line that follows no text is code
        code = not before and not item and line.startswith(("    ", "\t"))
        hard_break = line.endswith(("  ", "\\"))
        may_join = is_text(line) and not (marker or code or hard_break)
        before = line if may_join and raw is None else ""
    return "\n".join(lines)
