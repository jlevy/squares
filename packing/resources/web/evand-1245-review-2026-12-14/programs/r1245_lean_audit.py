"""Clean-room Lean 4 static escape-token, manifest, and theorem-signature auditor for #1245.

Written before inspecting any file of evand/square-packing or Hakkush-07/square-packing.
Uses only the Python 3.14 standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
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
    "unsafe": re.compile(r"\bunsafe\b"),
    "implemented_by": re.compile(r"\bimplemented_by\b"),
    "extern": re.compile(r"\bextern\b"),
    "partial": re.compile(r"\bpartial\b"),
    "set_option": re.compile(r"\bset_option\b"),
    "sorryAx": re.compile(r"\bsorryAx\b"),
}

THEOREM_DECL = re.compile(
    r"^(?:(?:private|protected|noncomputable)\s+)*"
    r"(theorem|lemma|def|abbrev|structure|class|inductive)\s+"
    r"([A-Za-z0-9_'.«»]+)",
    re.MULTILINE,
)

SWAPPED_QUANTIFIER = re.compile(
    r"(?:\(\s*k\s*:\s*(?:\u2115|Nat)\s*\)|\u2200\s*k\b).*?(?:\u2203|Exists)\s*c\b",
    re.DOTALL,
)


def strip_lean_comments_and_strings(text: str) -> str:
    """Remove `--` line comments, nested `/- ... -/` block comments, and string literals."""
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


def scan_lean_text(text: str) -> dict[str, Any]:
    """Scan one Lean source text for escape tokens and theorem declarations."""
    stripped = strip_lean_comments_and_strings(text)
    escapes: dict[str, list[int]] = {}
    for name, pat in ESCAPE_PATTERNS.items():
        lines: list[int] = []
        for match in pat.finditer(stripped):
            line_no = stripped.count("\n", 0, match.start()) + 1
            lines.append(line_no)
        if lines:
            escapes[name] = lines

    declarations: list[dict[str, Any]] = []
    for m in THEOREM_DECL.finditer(stripped):
        line_no = stripped.count("\n", 0, m.start()) + 1
        declarations.append({"kind": m.group(1), "name": m.group(2), "line": line_no})

    return {
        "lines": text.count("\n") + (0 if text.endswith("\n") or not text else 1),
        "bytes": len(text.encode("utf-8")),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "escapes": escapes,
        "escape_total": sum(len(v) for v in escapes.values()),
        "declarations": declarations,
    }


def check_theorem_signature_quantifiers(sig_text: str) -> dict[str, Any]:
    """Check whether a theorem signature has swapped `forall k, exists c` quantifiers."""
    stripped = strip_lean_comments_and_strings(sig_text)
    swapped = bool(SWAPPED_QUANTIFIER.search(stripped))
    return {"swapped_quantifier": swapped, "ok": not swapped}


def audit_directory(root: Path) -> dict[str, Any]:
    """Audit all `.lean` files, `lean-toolchain`, `lakefile.toml`, and `lake-manifest.json`."""
    lean_files = sorted(root.rglob("*.lean"))
    file_reports: list[dict[str, Any]] = []
    total_escapes = 0
    total_lines = 0
    for path in lean_files:
        rel = path.relative_to(root).as_posix()
        rep = scan_lean_text(path.read_text(encoding="utf-8"))
        rep["path"] = rel
        total_escapes += rep["escape_total"]
        total_lines += rep["lines"]
        file_reports.append(rep)

    pins: dict[str, Any] = {}
    for pin_name in ("lean-toolchain", "lakefile.toml", "lakefile.lean", "lake-manifest.json"):
        p = root / pin_name
        if p.exists():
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
                    }
                    for pkg in manifest.get("packages", [])
                ]
            pins[pin_name] = entry

    return {
        "root": str(root),
        "lean_file_count": len(file_reports),
        "total_lines": total_lines,
        "total_escapes": total_escapes,
        "clean": total_escapes == 0,
        "pins": pins,
        "files": file_reports,
    }


def run_selftest() -> dict[str, Any]:
    """Run synthetic controls E-CTRL-1, E-CTRL-2, E-CTRL-3, E-CTRL-6."""
    results: dict[str, Any] = {}

    # E-CTRL-1: sorry in code must be rejected
    c1 = scan_lean_text("theorem bad : 1 = 2 := by\n  sorry\n")
    ok1 = "sorry" in c1["escapes"] and c1["escape_total"] == 1
    results["E-CTRL-1"] = {"expected": "REJECTED", "passed": ok1, "escapes": c1["escapes"]}

    # E-CTRL-2: multiple escape tokens must all be caught
    c2_src = (
        "axiom fake : False\n"
        "set_option linter.unusedVariables false\n"
        "unsafe def u : Nat := 0\n"
        "theorem t1 : True := by native_decide\n"
        "theorem t2 : True := by decide +native\n"
    )
    c2 = scan_lean_text(c2_src)
    expected_keys = {"axiom", "set_option", "unsafe", "native_decide", "plus_native"}
    ok2 = expected_keys.issubset(set(c2["escapes"].keys()))
    results["E-CTRL-2"] = {"expected": "REJECTED", "passed": ok2, "escapes": c2["escapes"]}

    # E-CTRL-3: escape tokens inside line/nested block comments and strings must pass
    c3_src = (
        "-- sorry axiom native_decide\n"
        "/- outer /- nested sorry axiom unsafe -/ still comment sorry -/\n"
        'def msg : String := "sorry axiom native_decide"\n'
        "theorem good : 1 = 1 := rfl\n"
    )
    c3 = scan_lean_text(c3_src)
    ok3 = c3["escape_total"] == 0
    results["E-CTRL-3"] = {"expected": "ACCEPTED", "passed": ok3, "escapes": c3["escapes"]}

    # E-CTRL-6: swapped quantifiers must be caught; valid uniform quantifier must pass
    bad_sig = "theorem swapped (k : \u2115) (hk : 1 \u2264 k) : \u2203 c : \u211d, 0 < c \u2227 c \u2264 k := by rfl"
    good_sig = "theorem uniform : \u2203 c : \u211d, 0 < c \u2227 \u2200 k : \u2115, 1 \u2264 k \u2192 c \u2264 k := by rfl"
    s_bad = check_theorem_signature_quantifiers(bad_sig)
    s_good = check_theorem_signature_quantifiers(good_sig)
    ok6 = (not s_bad["ok"]) and s_good["ok"]
    results["E-CTRL-6"] = {
        "expected": "REJECTED_BAD_ACCEPTED_GOOD",
        "passed": ok6,
        "bad": s_bad,
        "good": s_good,
    }

    all_ok = all(v["passed"] for v in results.values())
    return {"all_passed": all_ok, "controls": results}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean-room Lean 4 auditor for #1245")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_self = sub.add_parser("selftest")
    p_self.add_argument("--out", type=Path)

    p_audit = sub.add_parser("audit")
    p_audit.add_argument("directory", type=Path)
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

    res = audit_directory(args.directory)
    out_str = json.dumps(res, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_str + "\n", encoding="utf-8")
    print(out_str)
    return 0 if res["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
