"""A published manifest against files written out of Git objects (lane-r1399, control K6).

Taken from the packet of the review of issue 1375 with the names changed.  Each line of a `sha256sum` manifest is compared with
the SHA-256 of the named file under ROOT.  The control K6 then changes one hexadecimal
digit of one manifest line in memory and requires the comparison to report it.

Usage: python3 -I r1399_custody.py MANIFEST ROOT
"""

from __future__ import annotations

import hashlib
import json
import os
import sys


def compare(lines: list[str], root: str) -> dict[str, object]:
    """Count the lines whose file has the stated digest."""
    equal = 0
    bad: list[str] = []
    for line in lines:
        digest, _, name = line.partition("  ")
        path = os.path.join(root, name.lstrip("*"))
        if os.path.isfile(path) and hashlib.sha256(open(path, "rb").read()).hexdigest() == digest:
            equal += 1
        else:
            bad.append(name)
    return {"lines": len(lines), "equal": equal, "not_equal_or_missing": bad[:5]}


def main() -> int:
    """Compare, then plant a defect."""
    manifest, root = sys.argv[1:3]
    raw = open(manifest, "rb").read()
    lines = [line for line in raw.decode("utf-8").split("\n") if line]
    honest = compare(lines, root)
    first = lines[0]
    planted = [("f" if first[0] != "f" else "0") + first[1:], *lines[1:]]
    control = compare(planted, root)
    out = {
        "manifest": os.path.basename(manifest),
        "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "comparison": honest,
        "K6_one_digit_changed": control,
        "K6_detected": control["equal"] == int(honest["equal"]) - 1 and len(control["not_equal_or_missing"]) == 1,  # type: ignore[arg-type, call-overload]
    }
    sys.stdout.write(json.dumps(out) + "\n")
    return 0 if honest["equal"] == honest["lines"] and out["K6_detected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
