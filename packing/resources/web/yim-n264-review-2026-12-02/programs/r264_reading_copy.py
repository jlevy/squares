"""A reading copy of a certificate whose comment lines are not ASCII (lane r264).

    python -I -B r264_reading_copy.py PUBLISHED SHA256 COPY OUT.json

Written after the checker's freeze, when the frozen reader refused the published file
for one non-ASCII character in its comment line. Decides nothing about the packing.
It checks the published bytes against the stated SHA-256, requires every line that is
not a comment to be ASCII, writes a copy in which each non-ASCII character of a comment
line is replaced by one '-', and proves the copy differs in nothing else: undoing the
recorded replacements gives back the published bytes, digest for digest.
"""

from __future__ import annotations

import hashlib
import json
import sys


def main(argv: list[str]) -> int:
    published_path, stated, copy_path, out_path = argv[1:5]
    with open(published_path, "rb") as handle:
        published = handle.read()
    digest = hashlib.sha256(published).hexdigest()
    lines = published.split(b"\n")
    copy_lines: list[bytes] = []
    replacements: list[dict[str, object]] = []
    problems: list[str] = []
    if digest != stated:
        problems.append("the published bytes do not have the stated SHA-256")
    for number, line in enumerate(lines, start=1):
        if line.isascii():
            copy_lines.append(line)
            continue
        if not line.lstrip(b" \t").startswith(b"#"):
            problems.append(f"line {number} is not a comment and is not ASCII")
            copy_lines.append(line)
            continue
        text = line.decode("utf-8")
        rebuilt = []
        for column, character in enumerate(text):
            if ord(character) < 128:
                rebuilt.append(character)
                continue
            replacements.append(
                {
                    "line": number,
                    "character_column": column,
                    "code_point": f"U+{ord(character):04X}",
                    "bytes": character.encode("utf-8").hex(),
                    "written": "-",
                }
            )
            rebuilt.append("-")
        copy_lines.append("".join(rebuilt).encode("ascii"))
    copy = b"\n".join(copy_lines)
    # undo: put each recorded character back and compare with the published bytes
    by_line: dict[int, list[dict[str, object]]] = {}
    for entry in replacements:
        by_line.setdefault(int(str(entry["line"])), []).append(entry)
    restored = list(copy_lines)
    for number, entries in by_line.items():
        characters = list(restored[number - 1].decode("ascii"))
        for entry in entries:
            column = int(str(entry["character_column"]))
            if characters[column] != "-":
                problems.append("a replacement is not where it was recorded")
            characters[column] = bytes.fromhex(str(entry["bytes"])).decode("utf-8")
        restored[number - 1] = "".join(characters).encode("utf-8")
    undone = b"\n".join(restored)
    if undone != published:
        problems.append("undoing the replacements does not give back the published bytes")
    different_lines = [n for n, (a, b) in enumerate(zip(lines, copy_lines, strict=True), start=1) if a != b]
    receipt = {
        "program": "r264_reading_copy.py",
        "python": sys.version.split()[0],
        "published": {"sha256": digest, "stated_sha256": stated, "length": len(published), "lines": len(lines) - 1},
        "copy": {"sha256": hashlib.sha256(copy).hexdigest(), "length": len(copy)},
        "replacements": replacements,
        "lines_that_differ": different_lines,
        "undone_sha256": hashlib.sha256(undone).hexdigest(),
        "problems": problems,
        "verdict": "COPY_DIFFERS_ONLY_IN_COMMENT_CHARACTERS" if not problems else "REFUSE",
    }
    if not problems:
        with open(copy_path, "wb") as handle:
            handle.write(copy)
    with open(out_path, "w", encoding="ascii") as handle:
        json.dump(receipt, handle, indent=1)
        handle.write("\n")
    print(receipt["verdict"], len(replacements), "replacements; copy", receipt["copy"]["sha256"], receipt["copy"]["length"], "bytes")
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
