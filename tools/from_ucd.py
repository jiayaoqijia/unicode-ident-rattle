# Copyright 2026 The unicode-ident-rattle Authors
# SPDX-License-Identifier: GPL-3.0-only

"""Prints the definition from Unicode's DerivedCoreProperties.txt, or compares it with unicode_ident/specs/Lib.antt.

    python3 tools/from_ucd.py DerivedCoreProperties.txt            prints both lists, as they are in Lib.antt
    python3 tools/from_ucd.py DerivedCoreProperties.txt --compare  says which code points differ

Get the file for the version of Unicode that README.md names, from Unicode's site or a copy that you trust.
"""

import pathlib
import re
import sys

NAMES = {"XID_Start": "start_ranges", "XID_Continue": "continue_ranges"}
DEFINITION = pathlib.Path(__file__).parent.parent / "unicode_ident" / "specs" / "Lib.antt"


def from_ucd(text):
    """The ranges of each property, in order, joined where they touch."""
    found = {name: [] for name in NAMES}
    for line in text.splitlines():
        match = re.match(r"([0-9A-F]{4,6})(?:\.\.([0-9A-F]{4,6}))?\s*;\s*(\w+)\s*(?:#|$)", line)
        if match and match[3] in found:
            found[match[3]].append((int(match[1], 16), int(match[2] or match[1], 16)))
    for name, ranges in found.items():
        if not ranges:
            sys.exit(f"the file has no line for {name}")
        joined = []
        for first, last in sorted(ranges):
            if joined and first <= joined[-1][1] + 1:
                joined[-1] = (joined[-1][0], max(last, joined[-1][1]))
            else:
                joined.append((first, last))
        found[name] = joined
    return found


def from_definition(text):
    """The same from Lib.antt."""
    found = {}
    for name, own in NAMES.items():
        block = re.search(rf"^{own} = \[(.*?)^\]", text, re.S | re.M)[1]
        found[name] = [(int(a, 16), int(b, 16)) for a, b in re.findall(r"\(0x([0-9A-F]+), 0x([0-9A-F]+)\)", block)]
    return found


def written(ranges):
    """The ranges in lines, as they are in Lib.antt."""
    lines, line = [], "   "
    for i, (first, last) in enumerate(ranges):
        item = f" (0x{first:04X}, 0x{last:04X})" + ("," if i + 1 < len(ranges) else "")
        if len(line + item) > 100:
            lines.append(line)
            line = "   "
        line += item
    return "\n".join(lines + [line])


def points(ranges):
    return {c for first, last in ranges for c in range(first, last + 1)}


def main():
    if len(sys.argv) not in (2, 3) or sys.argv[2:] not in ([], ["--compare"]):
        sys.exit(__doc__)
    text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    ucd = from_ucd(text)
    if len(sys.argv) == 2:
        print("\n\n".join(f"unfoldable pub {own} : List (ℕ × ℕ)\n{own} = [\n{written(ucd[name])}\n]"
                          for name, own in NAMES.items()))
        return
    print("the file's first line:", text.splitlines()[0])
    own = from_definition(DEFINITION.read_text(encoding="utf-8"))
    differ = 0
    for name in NAMES:
        theirs, ours = points(ucd[name]), points(own[name])
        for c in sorted(theirs ^ ours):
            print(f"U+{c:04X} has {name} only in {'the file' if c in theirs else 'the definition'}")
        differ += len(theirs ^ ours)
        print(f"{name}: {len(ours)} code points in the definition, {len(theirs)} in the file")
    print("the lists are the same" if ucd == own else f"{differ} differences")
    sys.exit(ucd != own)


main()
