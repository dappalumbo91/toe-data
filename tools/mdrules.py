"""Split a markdown or text document into verbatim blocks for rule records.

A block is a paragraph, one top-level list item (with its continuation lines),
a table, or a fenced code block. The text is kept byte for byte; the heading
path becomes the title; the first line of the block is the origin line.
"""

from __future__ import annotations

import re

_ITEM = re.compile(r"^(\s{0,1})([-*+]|\d+[.)])\s+")
_HEAD = re.compile(r"^(#{1,6})\s+(.*)$")


def blocks(text: str) -> list[tuple[int, str, str]]:
    lines = text.splitlines()
    out: list[tuple[int, str, str]] = []
    heads: list[tuple[int, str]] = []
    cur: list[str] = []
    start = 0
    fence = False

    def title() -> str:
        return " > ".join(h for _, h in heads)

    def flush():
        nonlocal cur
        body = "\n".join(cur).strip("\n")
        if body.strip():
            out.append((start, title(), body))
        cur = []

    for i, line in enumerate(lines, 1):
        if fence:
            cur.append(line)
            if line.strip().startswith("```"):
                fence = False
                flush()
            continue
        if line.strip().startswith("```"):
            flush()
            start, fence = i, True
            cur = [line]
            continue
        h = _HEAD.match(line)
        if h:
            flush()
            level = len(h.group(1))
            heads = [x for x in heads if x[0] < level] + [(level, h.group(2).strip())]
            continue
        if not line.strip():
            flush()
            continue
        is_table = line.lstrip().startswith("|")
        if _ITEM.match(line) or (is_table and cur and not cur[-1].lstrip().startswith("|")):
            flush()
        if not cur:
            start = i
        cur.append(line)
    flush()
    return out
