"""Which top-level C definitions of one checker occur in another, for the review of
issue 1512.

A definition is the text from a line that starts a function, a typedef, a macro or a
static object at column 0 to the line before the next such start, with comments and
all white space removed. Two definitions are `same` when those texts are equal, and
`same but for the mesh` when they are equal after the three spellings of the mesh
constants this family uses are made one (`2 * q` and `2*q`; `QU` and the literal 6).
Everything else is `changed` or `absent`, and for a changed definition the number of
differing tokens is given by a sequence match.

Usage: r1512_functions.py SUBJECT.c OUT.json NAME=ANCESTOR.c [NAME=ANCESTOR.c ...]
"""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

START = re.compile(
    r"^(?:static\s+inline\s+|static\s+|typedef\s+|#define\s+|int\s+main)"
    r"(?:[A-Za-z_][A-Za-z_0-9]*[\s\*]+)*([A-Za-z_][A-Za-z_0-9]*)"
)
NAME_OF_TYPEDEF = re.compile(r"\}\s*([A-Za-z_][A-Za-z_0-9]*)\s*;")
TOKEN = re.compile(r"[A-Za-z_][A-Za-z_0-9]*|\d+|\S")


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.DOTALL)
    return re.sub(r"//[^\n]*", " ", text)


def definitions(path: Path) -> dict[str, str]:
    lines = strip_comments(path.read_text(encoding="utf-8")).split("\n")
    out: dict[str, str] = {}
    name: str | None = None
    body: list[str] = []

    def close() -> None:
        if name is None:
            return
        text = "\n".join(body)
        key = name
        if text.lstrip().startswith("typedef"):
            found = NAME_OF_TYPEDEF.findall(text)
            if found:
                key = found[-1]
        while key in out:
            key += "'"
        out[key] = text

    for line in lines:
        match = START.match(line)
        if match and not line.startswith((" ", "\t")):
            close()
            name = match.group(1)
            if line.startswith("#define"):
                name = line.split()[1].split("(")[0]
            body = [line]
        elif name is not None:
            body.append(line)
    close()
    return out


def tokens(text: str, *, mesh: bool) -> list[str]:
    toks = TOKEN.findall(text)
    if mesh:
        toks = ["6" if t == "QU" else t for t in toks]
    return toks


def compare(subject: dict[str, str], other: dict[str, str]) -> dict[str, dict[str, object]]:
    out: dict[str, dict[str, object]] = {}
    for name, text in subject.items():
        if name not in other:
            out[name] = {"status": "absent"}
            continue
        a, b = tokens(text, mesh=False), tokens(other[name], mesh=False)
        if a == b:
            out[name] = {"status": "same"}
            continue
        am, bm = tokens(text, mesh=True), tokens(other[name], mesh=True)
        if am == bm:
            out[name] = {"status": "same but for the mesh"}
            continue
        match = difflib.SequenceMatcher(a=am, b=bm, autojunk=False)
        differing = sum(
            max(i2 - i1, j2 - j1)
            for tag, i1, i2, j1, j2 in match.get_opcodes()
            if tag != "equal"
        )
        out[name] = {"status": "changed", "tokens": len(am), "tokens_differing": differing}
    return out


def main(argv: list[str]) -> int:
    subject_path, out_path = Path(argv[1]), Path(argv[2])
    subject = definitions(subject_path)
    report: dict[str, object] = {
        "subject": subject_path.name,
        "subject_sha256": hashlib.sha256(subject_path.read_bytes()).hexdigest(),
        "definitions": list(subject),
    }
    table: dict[str, dict[str, dict[str, object]]] = {}
    digests: dict[str, str] = {}
    for item in argv[3:]:
        label, _, file = item.partition("=")
        digests[label] = hashlib.sha256(Path(file).read_bytes()).hexdigest()
        table[label] = compare(subject, definitions(Path(file)))
    report["ancestors_sha256"] = digests
    report["by_definition"] = {
        name: {label: table[label][name] for label in table} for name in subject
    }
    out_path.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    for name in subject:
        cells = []
        for label in table:
            row = table[label][name]
            status = str(row["status"])
            if status == "changed":
                status = f"changed {row['tokens_differing']}/{row['tokens']}"
            cells.append(f"{label}: {status}")
        sys.stdout.write(f"{name:14s} " + "; ".join(cells) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
