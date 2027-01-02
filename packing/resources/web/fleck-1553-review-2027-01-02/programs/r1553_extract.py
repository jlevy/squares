#!/usr/bin/env python3
"""Extract the certificate and the checker of issue 1553 from the issue body, byte for byte.

Written by lane-r1553. Standard library only; it runs nothing it reads. The input is the
JSON that `gh api repos/jlevy/squares/issues/1553` returned. The body holds exactly two
fenced blocks: the reporter's `check266.py` and the certificate `cert266.txt`. Each block is
written as the bytes between its opening fence line and its closing fence line, every line
ending in one line feed. The certificate is then held to its form: 266 lines, each three
plain decimals (no exponent, no sign other than a leading minus), and the receipt records
byte lengths, SHA-256 digests and the decimal places used.

    python3 -I r1553_extract.py ISSUE.json OUT_DIR CUSTODY.json
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z")
EXPECTED = 266


def blocks(body: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    label: str | None = None
    held: list[str] = []
    for line in body.split("\n"):
        if line.startswith("```"):
            if label is None:
                label, held = line[3:], []
            else:
                found.append((label, "".join(item + "\n" for item in held)))
                label = None
        elif label is not None:
            held.append(line)
    if label is not None:
        message = "unclosed fence"
        raise ValueError(message)
    return found


def main() -> int:
    issue_path, out_dir, custody_path = (Path(arg) for arg in sys.argv[1:4])
    raw = issue_path.read_bytes()
    issue = json.loads(raw)
    body: str = issue["body"]
    found = blocks(body)
    if [label for label, _ in found] != ["python", ""]:
        message = f"expected a python block and a bare block, found {[b[0] for b in found]}"
        raise ValueError(message)
    script, certificate = found[0][1], found[1][1]
    lines = certificate.split("\n")[:-1]
    problems = []
    places: dict[str, set[int]] = {"x": set(), "y": set(), "t": set()}
    for number, line in enumerate(lines, start=1):
        fields = line.split(" ")
        if len(fields) != 3 or any(DECIMAL.fullmatch(field) is None for field in fields):
            problems.append(number)
            continue
        for name, field in zip("xyt", fields, strict=True):
            places[name].add(len(field.partition(".")[2]))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "check266.py").write_bytes(script.encode("utf-8"))
    (out_dir / "cert266.txt").write_bytes(certificate.encode("utf-8"))
    custody = {
        "issue": "jlevy/squares#1553",
        "title": issue["title"],
        "account": issue["user"]["login"],
        "created_at": issue["created_at"],
        "updated_at": issue["updated_at"],
        "comments": issue["comments"],
        "author_association": issue["author_association"],
        "issue_json_sha256": hashlib.sha256(raw).hexdigest(),
        "body_bytes": len(body.encode("utf-8")),
        "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
        "body_has_carriage_return": "\r" in body,
        "files": {
            name: {
                "bytes": len(text.encode("utf-8")),
                "lines": text.count("\n"),
                "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "ascii": text.isascii(),
            }
            for name, text in (("check266.py", script), ("cert266.txt", certificate))
        },
        "certificate": {
            "lines": len(lines),
            "expected_lines": EXPECTED,
            "lines_not_three_plain_decimals": problems,
            "decimal_places": {name: sorted(values) for name, values in places.items()},
            "distinct_lines": len(set(lines)),
        },
        "form_holds": len(lines) == EXPECTED and not problems and len(set(lines)) == EXPECTED,
    }
    custody_path.write_text(json.dumps(custody, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(custody, indent=2) + "\n")
    return 0 if custody["form_holds"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
