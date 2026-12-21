#!/usr/bin/env python3
"""Inline quoted #include "..." directives in a C source file."""

import re
import sys
from pathlib import Path

# Matches: #include "path/to/file"  (with any leading whitespace, optional trailing comment)
INCLUDE_RE = re.compile(r'^\s*#\s*include\s*"([^"]+)"')


def expand(file_path: Path, seen: set, out: list) -> None:
    file_path = file_path.resolve()
    if file_path in seen:
        return  # dedupe: handles include guards / #pragma once / repeated includes
    seen.add(file_path)

    try:
        text = file_path.read_text()
    except OSError as e:
        sys.stderr.write(f"error: {file_path}: {e}\n")
        return

    base = file_path.parent
    for line in text.splitlines():
        m = INCLUDE_RE.match(line)
        if not m:
            out.append(line)
            continue

        inc = (base / m.group(1)).resolve()
        if not inc.is_file():
            # Fallback: try relative to current working directory
            inc = Path(m.group(1)).resolve()

        if not inc.is_file():
            sys.stderr.write(f"warning: {m.group(1)} not found (from {file_path})\n")
            out.append(line)
            continue

        expand(inc, seen, out)


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: inline.py <source.c>", file=sys.stderr)
        sys.exit(1)

    src = Path(sys.argv[1])
    if not src.is_file():
        print(f"error: {src} not found", file=sys.stderr)
        sys.exit(1)

    out: list = []
    expand(src, set(), out)
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
