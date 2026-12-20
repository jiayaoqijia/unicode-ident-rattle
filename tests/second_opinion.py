# Copyright 2026 The unicode-ident-rattle Authors
# SPDX-License-Identifier: GPL-3.0-only

"""Compares the definition in unicode_ident/specs/Lib.antt with the Unicode data of Python, Perl and Node.js.

It uses those of the three that are installed. If one has the definition's version of Unicode, all characters are
compared. Otherwise it is only those that it knows as assigned. A property may also change for an assigned character
from one version to the next, so a difference needs a look, not always a fix.
"""

import pathlib
import re
import shutil
import subprocess
import sys
import unicodedata

DEFINITION = pathlib.Path(__file__).parent.parent / "unicode_ident" / "specs" / "Lib.antt"
VERSION = "18.0"
CHARACTERS = [c for c in range(0x110000) if not 0xD800 <= c < 0xE000]
PERL = r"""
use strict; use warnings; no warnings 'utf8'; use Unicode::UCD;
print Unicode::UCD::UnicodeVersion(), "\n";
for my $c (0 .. 0x10FFFF) {
    next if $c >= 0xD800 && $c < 0xE000;
    my $s = chr $c;
    print $c, " ", ($s =~ /\p{Unassigned}/ ? 0 : 1), " ", ($s =~ /\p{XIDS}/ ? 1 : 0), " ", ($s =~ /\p{XIDC}/ ? 1 : 0), "\n";
}
"""
NODE = r"""
const lines = [process.versions.unicode];
for (let c = 0; c < 0x110000; c++) {
    if (c >= 0xd800 && c < 0xe000) continue;
    const s = String.fromCodePoint(c);
    const has = [!/\p{Unassigned}/u.test(s), /\p{XID_Start}/u.test(s), /\p{XID_Continue}/u.test(s)];
    lines.push([c, ...has.map(Number)].join(" "));
}
console.log(lines.join("\n"));
"""


def definition(name):
    block = re.search(rf"^{name} = \[(.*?)^\]", DEFINITION.read_text(encoding="utf-8"), re.S | re.M)[1]
    ranges = re.findall(r"\(0x([0-9A-F]+), 0x([0-9A-F]+)\)", block)
    return {c for first, last in ranges for c in range(int(first, 16), int(last, 16) + 1)}


def compare(who, version, answers):
    """`answers` has (code point, whether it is assigned, start, continue) for each character."""
    same_version = version.split(".")[:2] == VERSION.split(".")
    compared = differ = 0
    for c, assigned, start, goes_on in answers:
        if not assigned and not same_version:
            continue
        compared += 1
        for name, theirs, ours in (("XID_Start", start, c in STARTS), ("XID_Continue", goes_on, c in CONTINUES)):
            if theirs != ours:
                differ += 1
                print(f"  U+{c:04X} {unicodedata.name(chr(c), '')}: {name} is {ours} here, and {theirs} in {who}")
    print(f"{who}, Unicode {version}: {compared} characters, {differ} differences")


STARTS, CONTINUES = definition("start_ranges"), definition("continue_ranges")
compare("Python " + sys.version.split()[0], unicodedata.unidata_version,
        [(c, unicodedata.category(chr(c)) != "Cn", c != 0x5F and chr(c).isidentifier(), ("a" + chr(c)).isidentifier())
         for c in CHARACTERS])
for who, command in (("Perl", ["perl", "-e", PERL]), ("Node.js", ["node", "-e", NODE])):
    if not shutil.which(command[0]):
        print(f"{who} isn't installed")
        continue
    lines = subprocess.run(command, capture_output=True, text=True, check=True).stdout.splitlines()
    compare(who, lines[0], [(int(c), *(flag == "1" for flag in flags)) for c, *flags in map(str.split, lines[1:])])
