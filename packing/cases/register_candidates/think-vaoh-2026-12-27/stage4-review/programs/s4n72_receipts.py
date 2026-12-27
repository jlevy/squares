"""Compare the batch's retained measurement receipts with this review's reruns of them.

Decides nothing. ``s4n72_project.py`` (the port of ``s4n72_project.sh``, the shell runner
the review ran, whose text is kept as ``../frozen/s4n72_project.sh.txt``) reruns
``devtools.contraction_margin`` and ``devtools.measure_identity`` with the batch README's
commands, except that it labels the registered certificate ``regularized``; this program
maps the retained receipt's label for that certificate (read from the receipt itself: the
``against`` certificate in a contraction receipt, the ``evand-cert`` input in an identity
receipt) to the rerun's, drops ``cpu_seconds``, and reports whether the two are otherwise
equal, with the paths that differ.

Usage::

    packing/.venv/bin/python -I s4n72_receipts.py RETAINED.json RERUN.json [RETAINED RERUN ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def candidate_label(d: dict) -> str:
    if "against" in d:
        return d["against"]["certificate"]["label"]
    labels = [k for k, v in d["inputs"].items() if v.get("input") == "evand-cert"]
    assert len(labels) == 1, labels
    return labels[0]


def normal(d: dict, label: str) -> object:
    d = json.loads(json.dumps(d))
    d.pop("cpu_seconds", None)
    text = json.dumps(d, sort_keys=True).replace(json.dumps(label), json.dumps("<certificate>"))
    return json.loads(text)


def diffs(a: object, b: object, path: str = "") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in sorted(set(a) | set(b)):
            out += diffs(a.get(k), b.get(k), f"{path}/{k}") if k in a and k in b else [f"{path}/{k} only on one side"]
        return out
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [x for i, (p, q) in enumerate(zip(a, b, strict=True)) for x in diffs(p, q, f"{path}[{i}]")]
    return [] if a == b else [f"{path}: {json.dumps(a)[:80]} != {json.dumps(b)[:80]}"]


def main() -> None:
    args = sys.argv[1:]
    assert args and len(args) % 2 == 0, __doc__
    report = []
    for retained, rerun in zip(args[::2], args[1::2], strict=True):
        a, b = json.loads(Path(retained).read_text()), json.loads(Path(rerun).read_text())
        d = diffs(normal(a, candidate_label(a)), normal(b, candidate_label(b)))
        report.append({"retained": retained, "rerun": rerun, "equal_less_cpu_seconds_and_label": not d, "differences": d})
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
