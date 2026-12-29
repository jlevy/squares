"""Compare the source's checker with earlier checkers over the range the issue names, and
measure what differs outside it.

Written for the triage of jlevy/squares#1500 (bead think-9c2z), after the program of the
same name in the packet de-winter-s775-s832-exact-2026-12-29. It compiles and runs no
checker: it reads the files' bytes. The issue says that the mathematical part of
``verify.c`` is identical, character for character, to that of #1496's checker, and
``Changes.md`` puts that part between the ``#include <stdint.h>`` and ``#ifndef NO_MAIN``
markers. For each earlier checker named, this program finds both markers in each file
(each must occur exactly once) and compares the two ranges, from the first marker's
line to the line before the second, byte for byte. An identical range compiles
identically only if nothing before it changes what the preprocessor and the compiler see
when they reach it, so it also reads each file's prefix, the lines before the range,
with comments blanked: it counts the preprocessor directives there, the lines holding
anything but comments and whitespace, and the lines continued by a final backslash,
which spaces, tabs, form feeds, vertical tabs or NUL bytes after it do not stop, and
calls the range's compilation unchanged only when the ranges are identical and all three
counts are zero in both files. It has three controls, copies of the new file with one
line inserted before ``#include <stdint.h>``, whose ranges are still identical byte for
byte, so that only the check of the prefix can refuse them: the directive ``#define
SQPACK_CONTROL 1``, the comment ``// SQPACK_CONTROL`` ending in a backslash, which
continues it onto the include line and which only the count of continued lines can see,
and the same comment with a space after the backslash, which GCC splices all the same.
Each is a prefix the check must refuse, and the program exits 1 if it does not refuse
all three. It then counts the lines GNU ``diff`` removes and adds over the whole files and
over the parts outside the range. For the parts outside the range it strips C comments,
resolves every ``#ifdef Q24_GUIDED`` block as undefined (the ordinary build, which the
source's launcher compiles; the side-40 checker has no such block) and prints each run
of C statements that differs, so the nature of every difference is on the receipt.

Usage, from ``packing/``::

    .venv/bin/python -I PACKET/checks/checker_diffs.py NEW_VERIFY_C OLD_VERIFY_C [OLD ...]
"""

import difflib
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

START = b"#include <stdint.h>"
END = b"#ifndef NO_MAIN"
GUIDED = "#ifdef Q24_GUIDED"
TOKEN = re.compile(
    r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|\w+|!=|==|<=|>=|&&|\|\||<<|>>|\+=|-=|->|\S"
)
COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.DOTALL)
#: A string or character literal, kept, or a comment, blanked to spaces with its newlines
#: kept, so that line numbers survive and a comment marker inside a literal is not read.
LEXEME = re.compile(
    rb"\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|/\*.*?\*/|//[^\n]*", re.DOTALL
)
#: A line a final backslash continues onto the next. Spaces, tabs, form feeds, vertical
#: tabs and NUL bytes between the backslash and the line's end do not stop it: GCC 13.3.0
#: splices the line after each of them, with a warning.
CONTINUED = re.compile(rb"\\[ \t\f\v\x00]*$")
#: The three controls: lines inserted before the range that the prefix check must refuse,
#: one a directive and two comments continued by a final backslash onto the next line,
#: the second with a space after the backslash.
CONTROLS = (
    ("a directive", b"#define SQPACK_CONTROL 1\n"),
    ("a continued comment", b"// SQPACK_CONTROL \\\n"),
    ("a continued comment, a space after the backslash", b"// SQPACK_CONTROL \\ \n"),
)


def split(data: bytes) -> tuple[list[bytes], int, int]:
    """The file's lines and the indices of the range: from the START line to the line
    before the END line."""
    lines = data.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == START]
    ends = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == END]
    if len(starts) != 1 or len(ends) != 1 or ends[0] <= starts[0]:
        raise ValueError("each marker must occur once, START before END")
    return lines, starts[0], ends[0]


def blank_comments(data: bytes) -> bytes:
    """``data`` with every comment's characters but its newlines turned to spaces. An
    unterminated ``/*`` is left as it is, so it reads as code."""

    def blank(match: re.Match[bytes]) -> bytes:
        found = match.group()
        if found.startswith((b"/*", b"//")):
            return re.sub(rb"[^\n]", b" ", found)
        return found

    return LEXEME.sub(blank, data)


def prefix_report(lines: list[bytes], start: int) -> tuple[list[int], list[int], list[int]]:
    """For the lines before the range, the 1-based numbers of the preprocessor
    directives, of the lines holding anything but comments and whitespace, and of the
    lines a final backslash continues onto the next, whitespace after it included."""
    raw = lines[:start]
    masked = blank_comments(b"".join(raw)).splitlines()
    directives = [i + 1 for i, line in enumerate(masked) if line.lstrip().startswith(b"#")]
    code = [i + 1 for i, line in enumerate(masked) if line.strip()]
    continued = [i + 1 for i, line in enumerate(raw) if CONTINUED.search(line.rstrip(b"\r\n"))]
    return directives, code, continued


def compiles_alike(
    old: tuple[list[bytes], int, int], new: tuple[list[bytes], int, int]
) -> tuple[bool, list[str]]:
    """Whether the new file's range compiles as the old one's does, by the identity of
    the ranges and the emptiness of both prefixes, with one line of evidence per file."""
    (ol, os_, oe), (nl, ns, ne) = old, new
    same = b"".join(ol[os_:oe]) == b"".join(nl[ns:ne])
    clean = True
    notes = []
    for name, lines, start in (("old", ol, os_), ("new", nl, ns)):
        directives, code, continued = prefix_report(lines, start)
        clean = clean and not (directives or code or continued)
        notes.append(
            f"{name} prefix, lines 1..{start}: preprocessor directives {_lines(directives)};"
            f" lines with anything but comments and whitespace {_lines(code)};"
            f" lines continued by a backslash {_lines(continued)}"
        )
    return same and clean, notes


def _lines(numbers: list[int]) -> str:
    return "none" if not numbers else "at line " + ", ".join(map(str, numbers))


def gnu_diff(old: bytes, new: bytes) -> tuple[int, int]:
    """The lines GNU diff removes from ``old`` and adds in ``new``."""
    with tempfile.TemporaryDirectory() as scratch:
        a, b = Path(scratch, "old"), Path(scratch, "new")
        a.write_bytes(old)
        b.write_bytes(new)
        result = subprocess.run(["diff", str(a), str(b)], capture_output=True, check=False)
    if result.returncode not in {0, 1}:
        raise RuntimeError(result.stderr.decode())
    out = result.stdout.decode(errors="replace").splitlines()
    return sum(x.startswith("< ") for x in out), sum(x.startswith("> ") for x in out)


def ordinary(text: str) -> str:
    """``text`` with every ``#ifdef Q24_GUIDED`` block resolved as undefined; such blocks
    do not nest here, and any other directive is kept as it is."""
    out: list[str] = []
    state = None  # None outside a block, else whether the current branch is kept
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == GUIDED:
            if state is not None:
                raise ValueError("nested Q24_GUIDED block")
            state = False
        elif stripped == "#else" and state is not None:
            state = not state
        elif stripped == "#endif" and state is not None:
            state = None
        elif state is None or state:
            out.append(line)
    if state is not None:
        raise ValueError("an unterminated Q24_GUIDED block")
    return "\n".join(out)


def statements(text: str) -> list[str]:
    """The C statements of ``text``, comments removed, as space-joined tokens, split after
    each ``;``, ``{`` and ``}`` and at each preprocessor line, so that a statement moved
    to lines of its own compares equal."""
    out: list[str] = []
    for line in COMMENT.sub(" ", text).splitlines():
        if line.lstrip().startswith("#"):
            out.append(" ".join(TOKEN.findall(line)))
            continue
        for token in TOKEN.findall(line):
            if not out or out[-1].endswith((";", "{", "}")) or out[-1].startswith("#"):
                out.append(token)
            else:
                out[-1] += " " + token
    return out


def token_changes(old: str, new: str) -> list[str]:
    """Each run of statements that differs, as removed (-) and added (+) lines."""
    a, b = statements(old), statements(new)
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
        None, a, b, autojunk=False
    ).get_opcodes():
        if tag != "equal":
            out.extend(f"    - {x}" for x in a[i1:i2])
            out.extend(f"    + {x}" for x in b[j1:j2])
            out.append("    --")
    return out


def describe(label: str, path: Path, data: bytes) -> tuple[list[bytes], int, int, str]:
    """The file's split and its receipt line."""
    lines, start, end = split(data)
    guided = sum(line.strip() == GUIDED.encode() for line in lines)
    line = (
        f"{label}: {path.parent.name}/{path.name}, sha256 {hashlib.sha256(data).hexdigest()},"
        f" {len(lines)} lines; range lines {start + 1}..{end} ({end - start} lines);"
        f" {guided} Q24_GUIDED blocks"
    )
    return lines, start, end, line


def compare(new_path: Path, old_path: Path) -> tuple[list[str], bool]:
    """The receipt for one earlier checker against the new one, and whether the ranges
    are identical, compile alike, and all three controls are refused."""
    new, old = new_path.read_bytes(), old_path.read_bytes()
    nl, ns, ne, new_line = describe("new", new_path, new)
    ol, os_, oe, old_line = describe("old", old_path, old)
    out = [old_line, new_line]
    old_range, new_range = b"".join(ol[os_:oe]), b"".join(nl[ns:ne])
    same = old_range == new_range
    out.append(
        f"range identical byte for byte: {same} ({len(new_range):,} bytes,"
        f" sha256 {hashlib.sha256(new_range).hexdigest()})"
    )
    alike, notes = compiles_alike((ol, os_, oe), (nl, ns, ne))
    out.extend(notes)
    out.append(
        "the range compiles as in old (identical range, nothing but comments and"
        f" whitespace before it in either file): {alike}"
    )
    control = True
    for kind, inserted in CONTROLS:
        control_parts = split(b"".join([*nl[:ns], inserted, *nl[ns:]]))
        copy_same = b"".join(control_parts[0][control_parts[1] : control_parts[2]]) == old_range
        copy_alike, copy_notes = compiles_alike((ol, os_, oe), control_parts)
        text = inserted.decode().rstrip("\n")
        must = text.lstrip().startswith("#") or bool(CONTINUED.search(text.encode()))
        refused = not copy_alike
        control = control and copy_same and must and refused
        out.append(
            f"control, {kind}: new with '{text}' inserted as line {ns + 1}, before"
            f" {START.decode()}: range identical byte for byte: {copy_same};"
            f" {copy_notes[1].removeprefix('new ')}"
        )
        out.append(
            f"control, {kind}: a prefix the check must refuse: {must}; refused: {refused}"
        )
    removed, added = gnu_diff(old, new)
    out.append(f"whole files: {removed} removed + {added} added = {removed + added} changed")
    old_before, new_before = b"".join(ol[:os_]), b"".join(nl[:ns])
    old_after, new_after = b"".join(ol[oe:]), b"".join(nl[ne:])
    for label, a, b in (
        ("before the range (header comment)", old_before, new_before),
        ("from #ifndef NO_MAIN to the end (main)", old_after, new_after),
    ):
        r, s = gnu_diff(a, b)
        out.append(f"{label}: {r} removed + {s} added = {r + s} changed")
    changes = token_changes(
        ordinary((old_before + old_after).decode()), ordinary((new_before + new_after).decode())
    )
    out.append(
        "outside the range, comments stripped, ordinary build:"
        f" {changes.count('    --')} runs of statements differ"
    )
    out.extend(changes)
    return out, same and alike and control


def main(argv: list[str]) -> int:
    """Print the receipt for ``NEW OLD [OLD ...]``."""
    if len(argv) < 2:
        sys.stderr.write(__doc__ or "")
        return 2
    new = Path(argv[0])
    out: list[str] = []
    ok = True
    for old in argv[1:]:
        lines, passed = compare(new, Path(old))
        if out:
            out.append("")
        out.extend(lines)
        ok = ok and passed
    sys.stdout.write("\n".join(out) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
