"""Compare this lane's replay receipts with the reviewed source's own tables (K4, K5).

Written after the freeze. Reads, from a directory of the pinned source written with
`git archive`: `Kit/ORDER.tsv`, `evidence/builds.tsv`, `evidence/axioms.tsv` and the
module files (for their digests only). Reads this lane's closure receipt
(`devtools.lean_closure`) and replay receipts (`r1297_build.py`). Reports:

- K4: whether the import closure of `TriFinal` is exactly the modules of `ORDER.tsv`, and
  whether each module's SHA-256, line count and byte count are the ones the table gives;
- K5: the rows of `axioms.tsv`, the set of axioms each names, and whether the theorems
  the issue names are among them;
- for every module compiled here, whether the `.olean` SHA-256 equals both digests the
  source records for its two builds; and
- for every audit input elaborated here, each `#print axioms` answer, held against the
  row of `axioms.tsv` for the same declaration.

Usage: `python3 r1297_receipts.py SOURCE_DIR CLOSURE.json OUT.json REPLAY.json...`.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

STANDARD = {"propext", "Classical.choice", "Quot.sound"}
NAMED = (
    "S11.Single.completed",
    "S11.Single.exact_pose",
    "S11.Single.describe",
    "S11.Single.count_eight",
)
_AXIOMS = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
_NO_AXIOMS = re.compile(r"'([^']+)' does not depend on any axioms")


def table(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def printed_axioms(output: str) -> dict[str, list[str]]:
    flat = " ".join(output.split())
    found = {
        name: sorted(a.strip() for a in axioms.split(",") if a.strip())
        for name, axioms in _AXIOMS.findall(flat)
    }
    found.update({name: [] for name in _NO_AXIOMS.findall(flat)})
    return found


def main(argv: list[str]) -> int:
    source, closure_path, out = Path(argv[0]), Path(argv[1]), Path(argv[2])
    order = table(source / "Kit/ORDER.tsv")
    builds = {row["module"]: row for row in table(source / "evidence/builds.tsv")}
    axioms = table(source / "evidence/axioms.tsv")
    closure = json.loads(closure_path.read_text(encoding="utf-8"))
    closed = {Path(m["path"]).stem: m for m in closure["modules"]}

    mismatched = []
    for row in order:
        path = source / "Kit/src" / f"{row['module']}.lean"
        data = path.read_bytes()
        module = closed.get(row["module"])
        if (
            hashlib.sha256(data).hexdigest() != row["source"]
            or len(data) != int(row["bytes"])
            or module is None
            or module["lines"] != int(row["lines"])
            or module["bytes"] != int(row["bytes"])
        ):
            mismatched.append(row["module"])
    report: dict[str, Any] = {
        "K4": {
            "order_modules": len(order),
            "closure_modules": len(closed),
            "same_module_set": {row["module"] for row in order} == set(closed),
            "order_lines": sum(int(row["lines"]) for row in order),
            "order_bytes": sum(int(row["bytes"]) for row in order),
            "modules_with_a_digest_or_size_mismatch": mismatched,
            "closure_missing": closure["missing"],
            "closure_external_roots": closure["external"],
            "closure_escape_total": sum(sum(m["escapes"].values()) for m in closed.values()),
        },
        "K5": {
            "rows": len(axioms),
            "rows_with_only_standard_axioms": sum(
                set(row["axioms"].split(",")) == STANDARD for row in axioms
            ),
            "named_theorems_present": {
                name: any(row["theorem"] == name for row in axioms) for name in NAMED
            },
        },
    }
    recorded = {row["theorem"]: sorted(row["axioms"].split(",")) for row in axioms}
    replays = []
    for path in argv[3:]:
        receipt = json.loads(Path(path).read_text(encoding="utf-8"))
        modules = receipt["modules"]
        passed = [m for m, r in modules.items() if r["exit"] == 0]
        equal = [
            m
            for m in passed
            if modules[m]["olean_sha256"]
            == builds[m]["first_olean_sha256"]
            == builds[m]["rebuild_olean_sha256"]
        ]
        audits = {}
        for name, result in receipt.get("audits", {}).items():
            answers = printed_axioms(result.get("output", ""))
            audits[name] = {
                "exit": result.get("exit"),
                "skipped": result.get("skipped"),
                "source_sha256": result.get("source_sha256"),
                "axiom_answers": len(answers),
                "answers_equal_to_axioms_tsv": all(
                    recorded.get(k) == v for k, v in answers.items()
                ),
                "answers_with_only_standard_axioms": sum(
                    set(v) == STANDARD for v in answers.values()
                ),
                "declarations": sorted(answers),
                "errors": len(re.findall(r"\berror\b", result.get("output", ""))),
            }
        replays.append(
            {
                "receipt": Path(path).name,
                "lean_version": receipt.get("lean_version"),
                "modules_compiled": len(passed),
                "modules_failed": sorted(m for m, r in modules.items() if r["exit"] != 0),
                "not_reached": receipt.get("not_reached", []),
                "olean_digest_equal_to_both_recorded_builds": len(equal),
                "olean_digest_differs": sorted(set(passed) - set(equal)),
                "wall_s_sum": round(sum(r.get("wall_s", 0) for r in modules.values()), 1),
                "slowest": sorted(
                    ((r.get("wall_s", 0), m) for m, r in modules.items()), reverse=True
                )[:5],
                "audits": audits,
            }
        )
    report["replays"] = replays
    out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(report, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
