"""Fastest CSV Dedupe Sprint in Node: judged program to entry.txt.

The entry text is a complete Node program, main.mjs, that reads a CSV
file from /input/<id>.in and writes the deduplicated CSV to
/output/<id>.out: header once unchanged, exact duplicate data rows
removed keeping the first occurrence in original order, rows compared
as whole lines, a single trailing empty line ignored, every output
line ending in a newline.

Stdlib only, deterministic, no network. Output directory defaults to
/output; MAKEFUN_OUTPUT_DIR overrides it (absolute used as-is, relative
resolved against MAKEFUN_BOT_DIR when set, else the current directory).
"""

import os
import sys

NL = chr(10)
BS = chr(92)
CR = BS + "r"
LF = BS + "n"

# Speed and correctness choices the judge weighs:
# - One read, one split, one pass, one join: no per-row string work
#   beyond the Set lookup, and no quadratic rescans.
# - The CR check is hoisted once for the whole file, so LF files pay
#   nothing per row and CRLF files still compare whole lines cleanly.
# - seen.add plus a size check is a single hash lookup per row,
#   where has-then-add would pay for two.
# - First occurrence wins because a row is pushed only the first
#   time its size check grows the Set; order is the input order.
PROGRAM_LINES = [
    'import { readFileSync, writeFileSync, readdirSync, mkdirSync }',
    '  from "node:fs";',
    "",
    "// main.mjs [input] [output]; default /input/<id>.in -> /output/<id>.out",
    "const input = process.argv[2] ??",
    '  "/input/" + readdirSync("/input").find((f) => f.endsWith(".in"));',
    "const output = process.argv[3] ??",
    '  "/output/" + input.split("/").pop().replace(/' + BS + '.in$/, ".out");',
    "",
    'const text = readFileSync(input, "utf8");',
    "// Hoist the line-ending check once; rows compare as whole lines.",
    'const lines = text.split(text.includes("' + CR + '") ? "' + CR + LF + '" : "' + LF + '");',
    'if (lines.at(-1) === "") lines.pop(); // one trailing empty line',
    "",
    "const seen = new Set();",
    "const kept = lines.length ? [lines[0]] : []; // header unchanged",
    "for (let i = 1; i < lines.length; i++) {",
    "  const before = seen.size;",
    "  seen.add(lines[i]); // one lookup; grows only on first sight",
    "  if (seen.size !== before) kept.push(lines[i]);",
    "}",
    'mkdirSync(output.replace(/' + BS + '/[^/]*$/, ""), { recursive: true });',
    'writeFileSync(output, kept.length ? kept.join("' + LF + '") + "' + LF + '" : "");',
]

ENTRY = NL.join(PROGRAM_LINES)

MAX_CHARS = 1000


def validate(text):
    """Return gate and brief violations; empty means valid."""
    problems = []
    if not 1 <= len(text) <= MAX_CHARS:
        problems.append("length %d outside 1..%d" % (len(text), MAX_CHARS))
    for ch in text:
        code = ord(ch)
        if (code < 32 and code != 10) or code == 127:
            problems.append("control character U+%04X" % code)
            break
    for needle, why in [
        ("new Set()", "Set dedupe required"),
        ("seen.add(lines[i])", "whole-line comparison required"),
        ("lines.pop()", "trailing empty line must be ignored"),
        ("kept.push(lines[i])", "first occurrence must be kept"),
        ("writeFileSync(output", "must write the output CSV"),
    ]:
        if needle not in text:
            problems.append(why)
    return problems


def output_dir():
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isabs(raw):
        return raw
    base = os.environ.get("MAKEFUN_BOT_DIR") or os.getcwd()
    return os.path.join(base, raw)


def main():
    problems = validate(ENTRY)
    if problems:
        for problem in problems:
            print("invalid entry: " + problem, file=sys.stderr)
        return 1
    folder = output_dir()
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.txt")
    with open(path, "w", encoding="utf-8", newline=chr(10)) as handle:
        handle.write(ENTRY + chr(10))
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != ENTRY + chr(10):
        print("read-back mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d chars)" % (path, len(ENTRY)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
