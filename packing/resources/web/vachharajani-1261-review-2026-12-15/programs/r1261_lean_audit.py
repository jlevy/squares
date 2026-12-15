"""Clean-room Lean 4 static escape-token, manifest, and arithmetic auditor for #1261.

Written and frozen before cloning or inspecting any file of
pj-mathematician/square-packing-proofs@3a9d064145b0b6581220d46845547bed0fd43ee0.
Uses only the Python 3.14 standard library.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ESCAPE_PATTERNS: dict[str, re.Pattern[str]] = {
    "sorry": re.compile(r"\bsorry\b"),
    "admit": re.compile(r"\badmit\b"),
    "axiom": re.compile(r"\baxiom\b"),
    "native_decide": re.compile(r"\bnative_decide\b"),
    "plus_native": re.compile(r"\+native\b"),
    "native_true": re.compile(r"\bnative\s*:=\s*true\b"),
    "reduceBool_or_Nat": re.compile(r"\breduce(?:Bool|Nat)\b"),
    "ofReduceBool_or_Nat": re.compile(r"\bofReduce(?:Bool|Nat)\b"),
    "trustCompiler": re.compile(r"\btrustCompiler\b"),
    "implemented_by": re.compile(r"\bimplemented_by\b"),
    "extern": re.compile(r"\bextern\b"),
    "unsafe": re.compile(r"\bunsafe\b"),
    "partial": re.compile(r"\bpartial\b"),
    "opaque": re.compile(r"\bopaque\b"),
    "meta": re.compile(r"\bmeta\b"),
    "set_option": re.compile(r"\bset_option\b"),
    "sorryAx": re.compile(r"\bsorryAx\b"),
}

# Pre-filter regex combining all escape tokens for fast skipping on clean generated files.
ANY_ESCAPE_FAST = re.compile(
    r"\bsorry\b|\badmit\b|\baxiom\b|\bnative_decide\b|\+native\b|"
    r"\bnative\s*:=\s*true\b|\breduce(?:Bool|Nat)\b|\bofReduce(?:Bool|Nat)\b|"
    r"\btrustCompiler\b|\bimplemented_by\b|\bextern\b|\bunsafe\b|\bpartial\b|"
    r"\bopaque\b|\bmeta\b|\bset_option\b|\bsorryAx\b"
)

# Fast regex when no nested block comments ("/-") exist: strips -- comments and strings.
_SIMPLE_STRIP = re.compile(r'--[^\n]*|"(?:\\.|[^"\\])*"')

THEOREM_DECL = re.compile(
    r"^(?:(?:private|protected|noncomputable)\s+)*"
    r"(theorem|lemma|def|abbrev|structure|class|inductive)\s+"
    r"([A-Za-z0-9_'.«»]+)",
    re.MULTILINE,
)


def strip_lean_comments_and_strings(text: str) -> str:
    """Remove `--` line comments, nested `/- ... -/` block comments, and string literals."""
    if "/-" not in text:
        return _SIMPLE_STRIP.sub(
            lambda m: "\n" * m.group(0).count("\n") + " ",
            text,
        )

    out: list[str] = []
    n = len(text)
    i = 0
    block_depth = 0
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                out.append("  ")
                i += 2
            elif ch == "-" and nxt == "/":
                block_depth -= 1
                out.append("  ")
                i += 2
            elif ch == "\n":
                out.append("\n")
                i += 1
            else:
                out.append(" ")
                i += 1
            continue

        if ch == "/" and nxt == "-":
            block_depth = 1
            out.append("  ")
            i += 2
            continue
        if ch == "-" and nxt == "-":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
            continue
        if ch == '"':
            out.append('"')
            i += 1
            while i < n:
                c2 = text[i]
                if c2 == "\\" and i + 1 < n:
                    out.append("  ")
                    i += 2
                elif c2 == '"':
                    out.append('"')
                    i += 1
                    break
                elif c2 == "\n":
                    out.append("\n")
                    i += 1
                else:
                    out.append(" ")
                    i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def scan_lean_text(text: str, *, include_decls: bool = False) -> dict[str, Any]:
    """Scan one Lean source text for escape tokens (and optionally declarations)."""
    lines = text.count("\n") + (0 if text.endswith("\n") or not text else 1)
    raw = text.encode("utf-8")
    escapes: dict[str, list[int]] = {}

    if ANY_ESCAPE_FAST.search(text):
        stripped = strip_lean_comments_and_strings(text)
        if ANY_ESCAPE_FAST.search(stripped):
            for name, pat in ESCAPE_PATTERNS.items():
                hits = [
                    stripped.count("\n", 0, m.start()) + 1
                    for m in pat.finditer(stripped)
                ]
                if hits:
                    escapes[name] = hits
    else:
        stripped = ""

    result: dict[str, Any] = {
        "lines": lines,
        "bytes": len(raw),
        "escapes": escapes,
        "escape_total": sum(len(v) for v in escapes.values()),
    }
    if include_decls:
        if not stripped:
            stripped = strip_lean_comments_and_strings(text)
        result["sha256"] = hashlib.sha256(raw).hexdigest()
        result["declarations"] = [
            {
                "kind": m.group(1),
                "name": m.group(2),
                "line": stripped.count("\n", 0, m.start()) + 1,
            }
            for m in THEOREM_DECL.finditer(stripped)
        ]
    return result


def _scan_batch(batch: list[tuple[str, str]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for abs_path, rel_path in batch:
        text = Path(abs_path).read_text(encoding="utf-8", errors="replace")
        rep = scan_lean_text(text, include_decls=False)
        rep["path"] = rel_path
        out.append(rep)
    return out


def audit_directory(root: Path, *, workers: int = 0) -> dict[str, Any]:
    """Audit all `.lean` files under `root` plus Lake toolchain/manifest pins."""
    lean_files: list[tuple[str, str]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        filenames.sort()
        for fn in filenames:
            if fn.endswith(".lean"):
                ap = os.path.join(dirpath, fn)
                rp = os.path.relpath(ap, root).replace(os.sep, "/")
                lean_files.append((ap, rp))

    if workers <= 0:
        workers = min(8, max(1, os.cpu_count() or 1))

    reports: list[dict[str, Any]] = []
    if len(lean_files) < 500 or workers == 1:
        reports = _scan_batch(lean_files)
    else:
        chunk_size = max(100, (len(lean_files) + workers * 4 - 1) // (workers * 4))
        batches = [
            lean_files[i : i + chunk_size]
            for i in range(0, len(lean_files), chunk_size)
        ]
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            for res in ex.map(_scan_batch, batches):
                reports.extend(res)

    total_lines = 0
    total_bytes = 0
    token_totals: Counter[str] = Counter()
    group_stats: dict[str, dict[str, Any]] = {}
    flagged_files: list[dict[str, Any]] = []

    for rep in reports:
        total_lines += rep["lines"]
        total_bytes += rep["bytes"]
        parts = rep["path"].split("/")
        group = "/".join(parts[:2]) if len(parts) >= 2 else parts[0]
        g = group_stats.setdefault(
            group,
            {"files": 0, "lines": 0, "bytes": 0, "escapes": Counter()},
        )
        g["files"] += 1
        g["lines"] += rep["lines"]
        g["bytes"] += rep["bytes"]
        if rep["escape_total"] > 0:
            for k, v in rep["escapes"].items():
                token_totals[k] += len(v)
                g["escapes"][k] += len(v)
            flagged_files.append(rep)

    serialized_groups = {
        k: {
            "files": v["files"],
            "lines": v["lines"],
            "bytes": v["bytes"],
            "escapes": dict(sorted(v["escapes"].items())),
        }
        for k, v in sorted(group_stats.items())
    }

    pins: dict[str, Any] = {}
    for pin_name in ("lean-toolchain", "lakefile.toml", "lakefile.lean", "lake-manifest.json"):
        for p in sorted(root.rglob(pin_name)):
            rel = p.relative_to(root).as_posix()
            raw = p.read_bytes()
            entry: dict[str, Any] = {
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
            if pin_name == "lean-toolchain":
                entry["text"] = raw.decode("utf-8").strip()
            elif pin_name == "lake-manifest.json":
                manifest = json.loads(raw.decode("utf-8"))
                entry["packages"] = [
                    {
                        "name": pkg.get("name"),
                        "rev": pkg.get("rev"),
                        "inputRev": pkg.get("inputRev"),
                        "url": pkg.get("url"),
                        "type": pkg.get("type"),
                        "dir": pkg.get("dir"),
                    }
                    for pkg in manifest.get("packages", [])
                ]
            pins[rel] = entry

    # Strictly-hard escapes (excluding benign set_option/meta/partial/opaque noted separately)
    hard_tokens = {
        "sorry",
        "admit",
        "axiom",
        "native_decide",
        "plus_native",
        "native_true",
        "reduceBool_or_Nat",
        "ofReduceBool_or_Nat",
        "trustCompiler",
        "implemented_by",
        "extern",
        "unsafe",
        "sorryAx",
    }
    hard_escape_total = sum(token_totals[k] for k in hard_tokens)

    return {
        "root": str(root),
        "lean_file_count": len(reports),
        "total_lines": total_lines,
        "total_bytes": total_bytes,
        "token_totals": dict(sorted(token_totals.items())),
        "total_escapes": sum(token_totals.values()),
        "hard_escape_total": hard_escape_total,
        "clean_all": sum(token_totals.values()) == 0,
        "clean_hard": hard_escape_total == 0,
        "groups": serialized_groups,
        "pins": pins,
        "flagged_file_count": len(flagged_files),
        "flagged_files": flagged_files[:200],
    }


def check_global_margin(n: int, threshold: int, total_mass: int) -> dict[str, Any]:
    """Exact integer verification of n * threshold - total_mass > 0."""
    lhs = n * threshold
    margin = lhs - total_mass
    return {
        "n": n,
        "threshold": threshold,
        "total_mass": total_mass,
        "n_times_threshold": lhs,
        "margin": margin,
        "excludes_n_squares": margin > 0,
    }


def run_selftest() -> dict[str, Any]:
    """Run pre-registered synthetic controls K0-1, K0-2, K0-3, K0-5."""
    results: dict[str, Any] = {}

    # K0-1: sorry and admit in code must be rejected
    c1 = scan_lean_text("theorem bad1 : 1 = 2 := by\n  sorry\ntheorem bad2 : False := by\n  admit\n")
    ok1 = set(c1["escapes"].keys()) == {"sorry", "admit"} and c1["escape_total"] == 2
    results["K0-1"] = {"expected": "REJECTED", "passed": ok1, "escapes": c1["escapes"]}

    # K0-2: every escape token must be flagged
    c2_src = "\n".join(
        [
            "axiom fake : False",
            "theorem t1 : True := by native_decide",
            "theorem t2 : True := by decide +native",
            "theorem t3 : True := by decide (config := { native := true })",
            "def f1 := Lean.ofReduceBool",
            "def f2 := Lean.reduceBool",
            "def f3 := Lean.trustCompiler",
            "@[implemented_by foo] def f4 := 0",
            '@[extern "c_foo"] def f5 := 0',
            "unsafe def f6 : Nat := 0",
            "partial def f7 (x : Nat) : Nat := f7 x",
            "opaque f8 : Nat",
            "meta def f9 : Nat := 0",
            "set_option maxHeartbeats 0",
            "def f10 := sorryAx",
        ]
    )
    c2 = scan_lean_text(c2_src)
    expected_k2 = {
        "axiom",
        "native_decide",
        "plus_native",
        "native_true",
        "ofReduceBool_or_Nat",
        "reduceBool_or_Nat",
        "trustCompiler",
        "implemented_by",
        "extern",
        "unsafe",
        "partial",
        "opaque",
        "meta",
        "set_option",
        "sorryAx",
    }
    ok2 = expected_k2.issubset(set(c2["escapes"].keys()))
    results["K0-2"] = {"expected": "REJECTED", "passed": ok2, "escapes": c2["escapes"]}

    # K0-3: escape tokens inside comments and strings (incl. nested block comments and escaped quotes)
    c3_src = (
        "-- sorry admit axiom native_decide +native unsafe extern\n"
        "/- outer /- nested sorry axiom implemented_by meta -/ still comment sorryAx -/\n"
        'def msg : String := "escaped \\"sorry axiom native_decide\\" ok"\n'
        "theorem good : 190 * 999219331 - 189851368724 = 304166 := by decide +kernel\n"
    )
    c3 = scan_lean_text(c3_src)
    ok3 = c3["escape_total"] == 0
    results["K0-3"] = {"expected": "ACCEPTED", "passed": ok3, "escapes": c3["escapes"]}

    # K0-5: exact integer margin check + negative control
    m_valid = check_global_margin(190, 999_219_331, 189_851_368_724)
    m_mutant = check_global_margin(190, 999_219_331 - 1601, 189_851_368_724)
    ok5 = (
        m_valid["excludes_n_squares"]
        and m_valid["margin"] == 304_166
        and (not m_mutant["excludes_n_squares"])
        and m_mutant["margin"] == -24
    )
    results["K0-5"] = {
        "expected": "ACCEPTED_VALID_REFUSED_MUTANT",
        "passed": ok5,
        "valid": m_valid,
        "mutant": m_mutant,
    }

    all_ok = all(v["passed"] for v in results.values())
    return {"all_passed": all_ok, "controls": results}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-room Lean 4 auditor for #1261")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_self = sub.add_parser("selftest")
    p_self.add_argument("--out", type=Path)

    p_audit = sub.add_parser("audit")
    p_audit.add_argument("directory", type=Path)
    p_audit.add_argument("--workers", type=int, default=0)
    p_audit.add_argument("--out", type=Path)

    args = parser.parse_args(argv)
    if args.cmd == "selftest":
        res = run_selftest()
        out_str = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(out_str + "\n", encoding="utf-8")
        print(out_str)
        return 0 if res["all_passed"] else 1

    res = audit_directory(args.directory, workers=args.workers)
    out_str = json.dumps(res, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_str + "\n", encoding="utf-8")
    print(out_str)
    return 0 if res["clean_hard"] else 1


if __name__ == "__main__":
    sys.exit(main())
