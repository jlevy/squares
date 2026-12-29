"""Compare the source's checker with the checker of jlevy/squares#1496 over the range
the issue names, and measure what differs outside it.

Written for the triage of jlevy/squares#1498 (bead think-mpqw). It compiles and runs no
checker: it reads both files' bytes. The issue says that the lines of ``verify.c`` from
``#include <stdint.h>`` to the line before ``#ifndef NO_MAIN`` are identical, character
for character, to those of #1496's ``verify.c``. This program finds both markers in each
file (each must occur exactly once), compares the two ranges byte for byte, and counts
the lines GNU ``diff`` removes and adds over the whole files and over the parts outside
the range. For the parts outside the range it then strips C comments, resolves
``#ifdef Q24_GUIDED`` as undefined (the ordinary build, which every full run of
``logs/side*.log``, ``plain*.log`` and ``scalar*.log`` used) and as defined (the guided
build), and prints each run of C statements that differs, so the nature of every
difference is on the receipt.

Usage, from ``packing/``::

    .venv/bin/python -I PACKET/checks/checker_diffs.py OLD_VERIFY_C NEW_VERIFY_C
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
TOKEN = re.compile(
    r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|\w+|!=|==|<=|>=|&&|\|\||<<|>>|\+=|-=|->|\S"
)
COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.DOTALL)


def split(data: bytes) -> tuple[list[bytes], int, int]:
    """The file's lines and the indices of the range: from the START line to the line
    before the END line."""
    lines = data.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == START]
    ends = [i for i, line in enumerate(lines) if line.rstrip(b"\r\n") == END]
    if len(starts) != 1 or len(ends) != 1 or ends[0] <= starts[0]:
        raise ValueError("each marker must occur once, START before END")
    return lines, starts[0], ends[0]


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


def resolve_guided(text: str, *, defined: bool) -> str:
    """``text`` with every ``#ifdef Q24_GUIDED`` block resolved; such blocks do not nest
    here, and any other directive is kept as it is."""
    out: list[str] = []
    state = None  # None outside a block, else whether the current branch is kept
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == "#ifdef Q24_GUIDED":
            if state is not None:
                raise ValueError("nested Q24_GUIDED block")
            state = defined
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


def main(argv: list[str]) -> int:
    """Print the receipt for ``OLD NEW``."""
    if len(argv) != 2:
        sys.stderr.write(__doc__ or "")
        return 2
    paths = [Path(p) for p in argv]
    datas = [p.read_bytes() for p in paths]
    out: list[str] = []
    parts = []
    for name, path, data in zip(("old", "new"), paths, datas, strict=True):
        lines, start, end = split(data)
        parts.append((lines, start, end))
        out.append(
            f"{name}: {path.name}, sha256 {hashlib.sha256(data).hexdigest()},"
            f" {len(lines)} lines; range lines {start + 1}..{end} ({end - start} lines)"
        )
    (ol, os_, oe), (nl, ns, ne) = parts
    old_range, new_range = b"".join(ol[os_:oe]), b"".join(nl[ns:ne])
    same = old_range == new_range
    out.append(
        f"range identical byte for byte: {same} ({len(new_range):,} bytes,"
        f" sha256 {hashlib.sha256(new_range).hexdigest()})"
    )
    middle = ns + (ne - ns) // 2
    altered = nl[middle].replace(b";", b",", 1) if b";" in nl[middle] else nl[middle] + b" "
    control = b"".join([*nl[ns:middle], altered, *nl[middle + 1 : ne]]) != old_range
    out.append(
        f"control, one character changed on range line {middle + 1} of new: detected: {control}"
    )
    removed, added = gnu_diff(datas[0], datas[1])
    out.append(f"whole files: {removed} removed + {added} added = {removed + added} changed")
    old_before, new_before = b"".join(ol[:os_]), b"".join(nl[:ns])
    old_after, new_after = b"".join(ol[oe:]), b"".join(nl[ne:])
    for label, old, new in (
        ("before the range (header comment)", old_before, new_before),
        ("from #ifndef NO_MAIN to the end (main)", old_after, new_after),
    ):
        r, a = gnu_diff(old, new)
        out.append(f"{label}: {r} removed + {a} added = {r + a} changed")
    for label, defined in (("ordinary build", False), ("guided build", True)):
        old_text = resolve_guided((old_before + old_after).decode(), defined=False)
        new_text = resolve_guided((new_before + new_after).decode(), defined=defined)
        changes = token_changes(old_text, new_text)
        out.append(
            f"outside the range, comments stripped, {label}:"
            f" {changes.count('    --')} runs of statements differ"
        )
        out.extend(changes)
    sys.stdout.write("\n".join(out) + "\n")
    return 0 if same and control else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
