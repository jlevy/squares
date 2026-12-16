"""Synthetic self-tests K0a to K0e of the stage 4 review of issue 1306.

Reads nothing of the source. K0a to K0c rerun the self-test of the reused
``r1293_lean_audit.py`` from its own packet; K0d and K0e build two synthetic case
directories for ``r1306_register.py``. ``python3 r1306_selftest.py OUT``.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BYSTROV = HERE.parent.parent / "bystrov-1293-review-2026-12-16" / "programs"

CASE = """---
title: synthetic
packing:
  n: {n}
  status: open
  reported_status: open
  reported_upper_bound:
    value: '{u}'
    exact_form: '{u}'
  verified_upper_bound:
    value: '{u}'
    exact_form: '{u}'
  verified_lower_bound:
    value: '10.5'
    exact_form: 21/2
---
body
"""


def register(bad: int | None) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for n in range(115, 122):
            u = "10999/1000" if n == bad else "11"
            (d / f"n-{n:03d}.md").write_text(CASE.format(n=n, u=u), encoding="utf-8")
        r = subprocess.run(
            [sys.executable, "-I", str(HERE / "r1306_register.py"), str(d), "--kmin", "11", "--kmax", "11"],
            capture_output=True, text=True, check=False,
        )
        return {"exit": r.returncode, "last": r.stdout.strip().splitlines()[-1],
                "refusals": [x for x in r.stdout.splitlines() if x.startswith("REFUSED:")]}


def main() -> int:
    out: dict = {}
    with tempfile.TemporaryDirectory() as tmp:
        receipt = Path(tmp) / "selftest.json"
        r = subprocess.run([sys.executable, "-I", str(BYSTROV / "r1293_selftest.py"), str(receipt)],
                           capture_output=True, text=True, check=False)
        got = json.loads(receipt.read_text()) if receipt.exists() else {}
    for k in ("K0a", "K0b", "K0c"):
        out[k] = {"pass": bool(got.get(k, {}).get("pass")), "from": "r1293_selftest.py", "exit": r.returncode}
    d = register(118)
    out["K0d"] = {"pass": d["exit"] == 1 and d["last"] == "REFUSED" and any("n=118" in x for x in d["refusals"]), **d}
    e = register(None)
    out["K0e"] = {"pass": e["exit"] == 0 and e["last"] == "ACCEPTED", **e}
    out["all_pass"] = all(v["pass"] for v in out.values())
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))
    return 0 if out["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
