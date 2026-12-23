"""Word search of a source folder for the frozen token list (lane-r1375, controls K4).

Written after the findings freeze; the token list is the frozen one of
`controls-plan.json`.  Reads the files as data.  A hit is a token standing as a whole
word outside a line comment; hits inside block comments and doc comments are counted
apart, by a scan that knows nested `/- -/`.  `#print axioms` lines are not hits of
`axiom`.  For each token the report gives the count in code, the count in comments, and
the files and lines of the code hits (the first 40).

Usage: python3 -I r1375_words.py CONTROLS_PLAN_JSON ROOT SUFFIX[,SUFFIX...]
"""

from __future__ import annotations

import json
import os
import re
import sys


def split_comments(text: str) -> tuple[str, str]:
    """The text with comments blanked, and the text with code blanked; same line breaks."""
    code: list[str] = []
    note: list[str] = []
    depth = 0
    index = 0
    line = False
    while index < len(text):
        two = text[index : index + 2]
        char = text[index]
        if char == "\n":
            line = False
            code.append("\n")
            note.append("\n")
            index += 1
        elif line:
            code.append(" ")
            note.append(char)
            index += 1
        elif two == "/-":
            depth += 1
            code.append("  ")
            note.append(two)
            index += 2
        elif two == "-/" and depth:
            depth -= 1
            code.append("  ")
            note.append(two)
            index += 2
        elif depth:
            code.append(" ")
            note.append(char)
            index += 1
        elif two == "--":
            line = True
            code.append("  ")
            note.append(two)
            index += 2
        else:
            code.append(char)
            note.append(" ")
            index += 1
    return "".join(code), "".join(note)


def main() -> int:
    """Search and report."""
    plan, root, suffixes = sys.argv[1:4]
    tokens = json.load(open(plan, encoding="utf-8"))["tokens"]
    wanted = tuple(suffixes.split(","))
    report: dict[str, dict[str, object]] = {token: {"code": 0, "comments": 0, "hits": []} for token in tokens}
    files = 0
    for folder, _, names in sorted(os.walk(root)):
        for name in sorted(names):
            if not name.endswith(wanted):
                continue
            files += 1
            path = os.path.join(folder, name)
            lean = name.endswith(".lean") or name in {"Part.txt", "Late.txt", "Rest.txt"}
            text = open(path, encoding="utf-8", errors="replace").read()
            code, note = split_comments(text) if lean else (text, "")
            code = re.sub(r"#print axioms", "#print       ", code)
            for token in tokens:
                pattern = re.compile(r"(?<![\w.])" + re.escape(token) + r"(?![\w])")
                row = report[token]
                row["comments"] = int(row["comments"]) + len(pattern.findall(note))  # type: ignore[call-overload]
                for number, content in enumerate(code.split("\n"), 1):
                    found = len(pattern.findall(content))
                    if found:
                        row["code"] = int(row["code"]) + found  # type: ignore[call-overload]
                        hits = row["hits"]
                        assert isinstance(hits, list)
                        if len(hits) < 40:
                            hits.append(f"{os.path.relpath(path, root)}:{number}")
    out = {"root_name": os.path.basename(os.path.normpath(root)), "suffixes": list(wanted), "files": files, "tokens": report}
    sys.stdout.write(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
