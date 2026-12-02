"""C4 on the source's 18 published test certificates, and the controls K5, K6, K7 on any
folder of mutations (issue 1114).

Written by review lane r1114 before any program of the source was opened; standard
library only.

Usage:
  python -I r1114_testset.py table SRC_ROOT OUT.json
      Reads SRC_ROOT/tests/certificates/TABLE.md as data (file, SHA-256, unowned set,
      correct verdict), runs r1114_check.py on each file with the board 1113/200 of
      SRC_ROOT/data/boards.json, and compares digest and verdict.
  python -I r1114_testset.py mutants MUTDIR BOARDS BOARDKEY OUT.json
      Runs r1114_check.py on every MUTDIR/<id>.cert of MUTDIR/manifest.json with the
      manifest's unowned set, and adds control K6f: the unmutated certificate named by
      --base, checked against an unowned set in which one unowned mark is replaced by a
      mark the certificate uses.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1114_check as chk  # noqa: E402


def table_mode(root: Path, out: Path) -> int:
    rows = []
    wrong = 0
    text = (root / "tests/certificates/TABLE.md").read_text(encoding="utf-8")
    for ln in text.splitlines():
        m = re.match(r"^\| `([^`]+)` \| (\d+) \| `([0-9a-f]{64})` \| ([0-9,]+) \| (ACCEPT|REJECT) \|", ln)
        if not m:
            continue
        rel, nbytes, sha, unowned, want = m.groups()
        verdict, info = chk.check_file(str(root / rel), str(root / "data/boards.json"), "1113_200",
                                       unowned, False, None)
        ok = verdict == want and info["sha256"] == sha and info["bytes"] == int(nbytes)
        wrong += not ok
        rows.append({"file": rel, "expected": want, "r1114_check": verdict, "digest_equal": info["sha256"] == sha,
                     "bytes_equal": info["bytes"] == int(nbytes), "why": info.get("why"),
                     "steps": info.get("steps"), "splits": info.get("splits"), "cpu_s": info["cpu_s"]})
        sys.stdout.write(f"{rel}: expected {want}, got {verdict} ({info.get('why', '')}) {info['cpu_s']}s\n")
        sys.stdout.flush()
    verdict = "TESTSET_AS_EXPECTED" if rows and wrong == 0 else "TESTSET_DIFFERS"
    out.write_text(json.dumps({"verdict": verdict, "files": len(rows), "wrong": wrong, "rows": rows}, indent=1) + "\n")
    sys.stdout.write(f"{verdict} files={len(rows)} wrong={wrong}\n")
    return 0 if wrong == 0 and rows else 1


def mutants_mode(mutdir: Path, boards: str, key: str, out: Path, base: str | None) -> int:
    man = json.loads((mutdir / "manifest.json").read_text())
    unowned = ",".join(str(u) for u in man["unowned"])
    rows = []
    forced_accepted = 0
    for mu in man["mutations"]:
        verdict, info = chk.check_file(str(mutdir / f"{mu['id']}.cert"), boards, key, unowned, False, None)
        rows.append({"id": mu["id"], "kind": mu["kind"], "what": mu["what"], "r1114_check": verdict,
                     "why": info.get("why"), "cpu_s": info["cpu_s"]})
        forced_accepted += mu["kind"] == "forced" and verdict == "ACCEPT"
        sys.stdout.write(f"{mu['id']} [{mu['kind']}]: {verdict} ({info.get('why', '')})\n")
        sys.stdout.flush()
    if base:
        # K6f: an unowned set that contains a mark the certificate uses
        used_mark = next(m for m in range(30) if m not in man["unowned"])
        other = sorted(man["unowned"][1:] + [used_mark])
        verdict, info = chk.check_file(base, boards, key, ",".join(map(str, other)), False, None)
        rows.append({"id": "K6f_other_unowned_set", "kind": "forced",
                     "what": f"unmutated certificate checked against unowned set {other}",
                     "r1114_check": verdict, "why": info.get("why"), "cpu_s": info["cpu_s"]})
        forced_accepted += verdict == "ACCEPT"
        sys.stdout.write(f"K6f_other_unowned_set [forced]: {verdict} ({info.get('why', '')})\n")
    verdict = "ALL_FORCED_REFUSED" if forced_accepted == 0 else "FORCED_CONTROL_ACCEPTED"
    out.write_text(json.dumps({"verdict": verdict, "forced_accepted": forced_accepted, "rows": rows}, indent=1) + "\n")
    sys.stdout.write(f"{verdict}\n")
    return 0 if forced_accepted == 0 else 1


def main() -> int:
    if sys.argv[1] == "table":
        return table_mode(Path(sys.argv[2]), Path(sys.argv[3]))
    if sys.argv[1] == "mutants":
        base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else None
        return mutants_mode(Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5]), base)
    raise SystemExit("usage: table | mutants")


if __name__ == "__main__":
    sys.exit(main())
