#!/usr/bin/env python3
"""Inject an HTML snippet before </head> in a generated web export HTML file."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

START_MARKER = "<!-- head-include:start -->"
END_MARKER = "<!-- head-include:end -->"
_MARKER_BLOCK_RE = re.compile(
    rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
    re.DOTALL,
)
_HEAD_CLOSE_RE = re.compile(r"</head>", re.IGNORECASE)


def inject_head(html_path: Path, snippet_path: Path) -> bool:
    """Inject or replace the marked snippet block before </head> in html_path.

    Returns True if the file was modified, False if it was already up to date.
    Raises ValueError if html_path does not contain a closing </head> tag.
    """
    html_text = html_path.read_text(encoding="utf-8")
    snippet_text = snippet_path.read_text(encoding="utf-8").strip()
    block = f"{START_MARKER}\n{snippet_text}\n{END_MARKER}"

    match = _MARKER_BLOCK_RE.search(html_text)
    if match:
        line_start = html_text.rfind("\n", 0, match.start()) + 1
        prefix = html_text[line_start : match.start()]
        indent = prefix if prefix.isspace() else ""
        replacement = (
            "\n".join(f"{indent}{line}" if line else "" for line in block.splitlines())
            if indent
            else block
        )
        updated = html_text[:line_start] + replacement + html_text[match.end() :]
    else:
        match = _HEAD_CLOSE_RE.search(html_text)
        if not match:
            raise ValueError(f"No closing </head> tag found in {html_path}")
        line_start = html_text.rfind("\n", 0, match.start()) + 1
        prefix = html_text[line_start : match.start()]
        indent = prefix if prefix.isspace() else ""
        if indent:
            indented = "\n".join(
                f"{indent}{line}" if line else "" for line in block.splitlines()
            )
            insertion = f"{indented}\n{indent}{match.group(0)}"
            updated = html_text[:line_start] + insertion + html_text[match.end() :]
        else:
            insertion = f"{block}\n{match.group(0)}"
            updated = html_text[: match.start()] + insertion + html_text[match.end() :]

    if updated == html_text:
        return False
    html_path.write_text(updated, encoding="utf-8")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html_file", type=Path, help="Target HTML file to update.")
    parser.add_argument(
        "snippet_file",
        type=Path,
        help="HTML snippet file to inject before </head>.",
    )
    args = parser.parse_args(argv)
    try:
        inject_head(args.html_file, args.snippet_file)
    except ValueError as exc:
        print(f"Error: {exc}", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
