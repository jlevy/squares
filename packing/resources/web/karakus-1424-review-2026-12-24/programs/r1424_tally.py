"""Tabulate the runs of r1424_matrix.sh: violations per corpus and per copy of the verifier.

Usage: r1424_tally.py DIR OUT.json NAME [NAME ...], where DIR holds run-NAME.json and
run-NAME-MNN.json. Prints a table of the number of violations and writes OUT.json with,
for each corpus and each copy, the violations by kind of box and by test and the first
violation found. A violation is a bound above an exact value in its box, or an area value
that falls further than its allowance. Written after the source was read; standard
library only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

COPIES = ["unchanged"] + [f"M{i:02d}" for i in range(1, 14)]


def main(argv: list[str]) -> int:
    folder, out_path, names = Path(argv[1]), Path(argv[2]), argv[3:]
    report: dict[str, dict[str, object]] = {}
    width = max(8, *(len(n) for n in names)) + 2
    sys.stdout.write("copy       " + "".join(f"{n:>{width}}" for n in names) + "\n")
    for copy in COPIES:
        cells = []
        for name in names:
            suffix = "" if copy == "unchanged" else f"-{copy}"
            path = folder / f"run-{name}{suffix}.json"
            if not path.exists():
                cells.append("-")
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            by_test = {
                f"{kind}.{key.removesuffix('_violations')}": int(value)
                for kind, row in data["by_kind"].items()
                for key, value in row.items()
                if key.endswith("_violations")
            }
            first = data["first_violations"][:1]
            report.setdefault(name, {})[copy] = {
                "table_sha256": data["table_sha256"],
                "boxes": sum(int(row["boxes"]) for row in data["by_kind"].values()),
                "violations": data["violations"],
                "by_kind_and_test": by_test,
                "first_violation": first[0] if first else None,
            }
            cells.append(str(data["violations"]))
        sys.stdout.write(f"{copy:<11}" + "".join(f"{c:>{width}}" for c in cells) + "\n")
    out_path.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
