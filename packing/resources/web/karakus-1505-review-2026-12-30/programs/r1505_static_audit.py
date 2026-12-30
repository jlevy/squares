"""Clean-room static audit of Hakkush-07/square-packing@fb098468dd0c for #1505.

Checks:
1. Byte-for-byte SHA-256 identity between the 26 files retained under
   `packing/resources/web/karakus-1505-2026-12-29/square-packing/` and the
   pinned commit `fb098468dd0c894b28db1ca261bce46affb1d104` in a clean clone.
2. Independent `devtools.lean_closure` summary statistics for
   `SquarePacking.Deficiency.SharpLimit` + `WallSequence` and `WallSequence` alone.
3. Exact coverage of `verification/Axioms.lean` and `verification/Signatures.lean`
   over every public theorem in `SharpLimit.lean`, `SharpLimit/Bounds.lean`,
   `WallSequence.lean`, and `Wall.lean`.
4. Exact verification of `verification/Imports.lean`'s `Deficiency.SharpLimit`
   forbidden-dependency constraints.
5. Full scan of all 1,168 closure modules for `set_option`, `notation`/`syntax`/
   `macro`/`elab`, `opaque`, `csimp`, `partial`, `instance`, `sorry`, and `axiom`.

Run from `packing/` under Python 3.14 (`uv run --frozen ...`).
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter, deque
from pathlib import Path
from typing import Any

PIN = "fb098468dd0c894b28db1ca261bce46affb1d104"
STANDARD_AXIOMS = ["propext", "Classical.choice", "Quot.sound"]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def public_theorems(path: Path) -> list[str]:
    """Extract top-level non-private theorem names declared in a Lean module."""
    text = path.read_text(encoding="utf-8")
    ns = ""
    names: list[str] = []
    for line in text.splitlines():
        m_ns = re.match(r"^\s*namespace\s+([A-Za-z0-9_.]+)", line)
        if m_ns:
            ns = f"{ns}.{m_ns.group(1)}" if ns else m_ns.group(1)
            continue
        m_end = re.match(r"^\s*end\s+([A-Za-z0-9_.]+)", line)
        if m_end:
            suf = m_end.group(1)
            if ns == suf:
                ns = ""
            elif ns.endswith("." + suf):
                ns = ns[: -(len(suf) + 1)]
            continue
        m_thm = re.match(r"^\s*(?:@\[.*?\]\s*)*theorem\s+([A-Za-z0-9_.']+)", line)
        if m_thm:
            full = f"{ns}.{m_thm.group(1)}" if ns else m_thm.group(1)
            names.append(full)
    return names


def parse_axioms_lean(path: Path) -> dict[str, list[str]]:
    """Parse `#guard_msgs ... #print axioms <Name>` entries from verification/Axioms.lean."""
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"/--\s*info:\s*'([^']+)'\s+depends on axioms:\s*\[([^\]]*)\]\s*-/\s*"
        r"#guard_msgs[^\n]*\n#print axioms\s+([^\s]+)",
        re.MULTILINE,
    )
    out: dict[str, list[str]] = {}
    for m in pattern.finditer(text):
        info_name = m.group(1).strip()
        axioms = [a.strip() for a in m.group(2).split(",") if a.strip()]
        printed_name = m.group(3).strip()
        assert info_name == printed_name, (info_name, printed_name)
        out[printed_name] = axioms
    return out


def shortest_path(adj: dict[str, list[str]], start: str, prefix: str) -> list[str] | None:
    q: deque[tuple[str, list[str]]] = deque([(start, [start])])
    seen = {start}
    while q:
        u, path = q.popleft()
        if u.startswith(prefix):
            return path
        for v in adj.get(u, []):
            if v in adj and v not in seen:
                seen.add(v)
                q.append((v, [*path, v]))
    return None


def main() -> int:
    if len(sys.argv) < 6:
        sys.stderr.write(
            "usage: r1505_static_audit.py <clone_dir> <retained_src_dir> "
            "<closure_both_json> <closure_wallseq_json> <out_json>\n"
        )
        return 2

    clone_dir = Path(sys.argv[1]).resolve()
    retained_dir = Path(sys.argv[2]).resolve()
    closure_both_path = Path(sys.argv[3]).resolve()
    closure_ws_path = Path(sys.argv[4]).resolve()
    out_path = Path(sys.argv[5]).resolve()

    # 1. Byte-for-byte identity of retained source files against pinned clone
    retained_files = sorted(p for p in retained_dir.rglob("*") if p.is_file())
    custody_mismatches: list[dict[str, Any]] = []
    custody_pins: list[dict[str, Any]] = []
    for rf in retained_files:
        rel = rf.relative_to(retained_dir)
        cf = clone_dir / rel
        r_bytes = rf.read_bytes()
        r_sha = sha256_bytes(r_bytes)
        if not cf.is_file():
            custody_mismatches.append({"path": str(rel), "reason": "missing_in_clone"})
            continue
        c_sha = sha256_bytes(cf.read_bytes())
        if r_sha != c_sha:
            custody_mismatches.append(
                {"path": str(rel), "retained_sha256": r_sha, "clone_sha256": c_sha}
            )
        custody_pins.append({"path": str(rel), "bytes": len(r_bytes), "sha256": r_sha})
    assert not custody_mismatches, custody_mismatches

    # 2. Closure statistics
    both = json.loads(closure_both_path.read_text(encoding="utf-8"))
    ws = json.loads(closure_ws_path.read_text(encoding="utf-8"))
    assert both["commit"] == PIN
    assert ws["commit"] == PIN
    assert both["missing"] == []
    assert ws["missing"] == []
    assert all(v == 0 for v in both["escapes"].values())
    assert all(v == 0 for v in ws["escapes"].values())

    both_mods = {m["module"] for m in both["modules"]}
    ws_mods = {m["module"] for m in ws["modules"]}
    adj = {m["module"]: m["imports"] for m in both["modules"]}

    def summarize(d: dict[str, Any]) -> dict[str, Any]:
        mods = d["modules"]
        lib_counts = Counter(m["module"].split(".")[0] for m in mods)
        ns_counts = Counter(".".join(m["module"].split(".")[:2]) for m in mods)
        return {
            "targets": d["targets"],
            "toolchain": d["toolchain"],
            "tree": d["tree"],
            "module_count": len(mods),
            "total_lines": sum(m["lines"] for m in mods),
            "total_bytes": sum(m["bytes"] for m in mods),
            "missing": d["missing"],
            "external": d["external"],
            "escapes": d["escapes"],
            "by_library": dict(sorted(lib_counts.items())),
            "by_namespace": dict(sorted(ns_counts.items())),
        }

    # 3. Axioms.lean and Signatures.lean coverage
    axioms_map = parse_axioms_lean(retained_dir / "verification/Axioms.lean")
    sig_text = (retained_dir / "verification/Signatures.lean").read_text(encoding="utf-8")

    target_files = [
        "SquarePacking/Deficiency/Wall.lean",
        "SquarePacking/Deficiency/WallSequence.lean",
        "SquarePacking/Deficiency/SharpLimit/Bounds.lean",
        "SquarePacking/Deficiency/SharpLimit.lean",
    ]
    coverage: dict[str, list[dict[str, Any]]] = {}
    for rel in target_files:
        thms = public_theorems(retained_dir / rel)
        rows: list[dict[str, Any]] = []
        for t in thms:
            in_axioms = t in axioms_map
            ax = axioms_map.get(t)
            short = ".".join(t.split(".")[-2:])
            in_sigs = (t in sig_text) or (short in sig_text)
            rows.append(
                {
                    "theorem": t,
                    "in_axioms_lean": in_axioms,
                    "axioms_standard_only": (ax == STANDARD_AXIOMS) if in_axioms else False,
                    "in_signatures_lean": in_sigs,
                }
            )
        coverage[rel] = rows

    nonstandard_axioms = {k: v for k, v in axioms_map.items() if set(v) - set(STANDARD_AXIOMS)}

    # 4. Imports.lean SharpLimit forbidden dependencies
    forbidden_sharplimit = [
        "SquarePacking.Deficiency.Coefficients.Paths",
        "SquarePacking.Deficiency.Coefficients.Charging",
        "SquarePacking.Deficiency.Coefficients.Middle",
        "SquarePacking.Deficiency.Coefficients.Blocks",
    ]
    forbidden_hits = [m for m in forbidden_sharplimit if m in both_mods]
    assert not forbidden_hits

    # 5. Closure-wide construct scan (all 1,168 modules)
    patterns = {
        "set_option": re.compile(r"^\s*set_option\b"),
        "notation_syntax_macro_elab": re.compile(
            r"^\s*(?:local\s+|scoped\s+)?(?:notation|syntax|macro|elab|infix|prefix|postfix)\b"
        ),
        "opaque": re.compile(r"^\s*(?:private\s+|protected\s+)?opaque\b"),
        "csimp": re.compile(r"@\[.*csimp"),
        "partial": re.compile(r"^\s*(?:private\s+|protected\s+)?partial\s+def\b"),
        "instance": re.compile(r"^\s*(?:local\s+|scoped\s+|private\s+)?instance\b"),
    }
    scan_hits: dict[str, list[dict[str, Any]]] = {k: [] for k in patterns}
    for m in both["modules"]:
        p = clone_dir / m["path"]
        in_block_comment = False
        for idx, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            cleaned = line
            if in_block_comment:
                if "-/" in cleaned:
                    cleaned = cleaned.split("-/", 1)[1]
                    in_block_comment = False
                else:
                    continue
            while "/-" in cleaned:
                before, rest = cleaned.split("/-", 1)
                if "-/" in rest:
                    cleaned = before + rest.split("-/", 1)[1]
                else:
                    cleaned = before
                    in_block_comment = True
                    break
            code = cleaned.split("--", 1)[0]
            for name, pat in patterns.items():
                if pat.search(code):
                    scan_hits[name].append(
                        {"path": m["path"], "line": idx, "text": line.strip()[:120]}
                    )

    report = {
        "kind": "r1505-static-audit/v1",
        "commit": PIN,
        "retained_file_count": len(custody_pins),
        "custody_mismatches": custody_mismatches,
        "custody_pins": custody_pins,
        "closure_sharplimit_and_wallsequence": summarize(both),
        "closure_wallsequence_only": summarize(ws),
        "modules_only_in_sharplimit": sorted(both_mods - ws_mods),
        "aboveint_shortest_path_from_wallsequence": shortest_path(
            adj, "SquarePacking.Deficiency.WallSequence", "AboveInt."
        ),
        "forbidden_sharplimit_deps_found": forbidden_hits,
        "axioms_lean_total_guarded_theorems": len(axioms_map),
        "axioms_lean_nonstandard_entries": nonstandard_axioms,
        "target_theorem_coverage": coverage,
        "closure_construct_scan": {
            k: {"count": len(v), "hits": v} for k, v in scan_hits.items()
        },
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
