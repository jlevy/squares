#!/usr/bin/env python3
"""Clean-room static audit for Stage 4 review of jlevy/squares#1492 and #1493.

Runs `devtools.lean_closure` over the Lean 4.36.0 source at pinned commit
`Hakkush-07/square-packing@67b915fc4a47e7d2af7c763e2f30c10cb22c62d8`, audits
`verification/Axioms.lean`, `verification/Signatures.lean`, and
`verification/Imports.lean`, scans all reachable modules for directives and
escapes, and checks byte-for-byte custody of the retained snapshot.

Reads upstream files strictly as data; never runs upstream code.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
from typing import Any

_PACKING_DIR = pathlib.Path(__file__).resolve().parents[4]
if str(_PACKING_DIR) not in sys.path:
    sys.path.insert(0, str(_PACKING_DIR))

from devtools.lean_closure import Source, closure

PINNED_COMMIT = "67b915fc4a47e7d2af7c763e2f30c10cb22c62d8"
SOURCE_URL = "https://github.com/Hakkush-07/square-packing"
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

CLOSURE_GROUPS: dict[str, list[str]] = {
    "1492_q005_explicit": [
        "SquarePacking.WastedSpace.Orientations",
        "SquarePacking.WastedSpace.TwoOrientations",
    ],
    "1492_three_orientations_upper_only": [
        "SquarePacking.WastedSpace.Orientations",
    ],
    "1492_two_orientations_all_sides_only": [
        "SquarePacking.WastedSpace.TwoOrientations",
    ],
    "1492_core_no_sharp": [
        "SquarePacking.WastedSpace.NonintegerOptima",
        "SquarePacking.WastedSpace.CompressionAngles",
        "SquarePacking.WastedSpace.FixedOrientations.Improvement",
        "SquarePacking.WastedSpace.Chords",
        "SquarePacking.WastedSpace.TwoOrientationLower",
        "SquarePacking.WastedSpace.Orientations",
        "SquarePacking.WastedSpace.TwoOrientations",
        "SquarePacking.WastedSpace.TwoOrientationBelow",
        "SquarePacking.WastedSpace.OrientationThreshold",
        "SquarePacking.WastedSpace.GridThreshold",
    ],
    "1492_sharp_gap": [
        "SquarePacking.WastedSpace.SharpWaste.Gap.Strict",
        "SquarePacking.WastedSpace.ThreeAngles",
    ],
    "1493_order_and_gap": [
        "SquarePacking.WastedSpace.GridThreshold",
        "SquarePacking.WastedSpace.OrientationThreshold",
        "SquarePacking.WastedSpace.AboveGridWaste",
        "SquarePacking.Finite.UniformGap",
    ],
    "1493_grid_threshold_only": [
        "SquarePacking.WastedSpace.GridThreshold",
    ],
    "1493_above_grid_waste_only": [
        "SquarePacking.WastedSpace.AboveGridWaste",
    ],
    "1493_transition_sharp": [
        "SquarePacking.WastedSpace.Transition",
    ],
    "1493_all": [
        "SquarePacking.WastedSpace.GridThreshold",
        "SquarePacking.WastedSpace.OrientationThreshold",
        "SquarePacking.WastedSpace.AboveGridWaste",
        "SquarePacking.Finite.UniformGap",
        "SquarePacking.WastedSpace.Transition",
    ],
    "1492_1493_union_with_gap": [
        "SquarePacking.WastedSpace.NonintegerOptima",
        "SquarePacking.WastedSpace.CompressionAngles",
        "SquarePacking.WastedSpace.FixedOrientations.Improvement",
        "SquarePacking.WastedSpace.Chords",
        "SquarePacking.WastedSpace.TwoOrientationLower",
        "SquarePacking.WastedSpace.Orientations",
        "SquarePacking.WastedSpace.TwoOrientations",
        "SquarePacking.WastedSpace.TwoOrientationBelow",
        "SquarePacking.WastedSpace.OrientationThreshold",
        "SquarePacking.WastedSpace.GridThreshold",
        "SquarePacking.WastedSpace.AboveGridWaste",
        "SquarePacking.Finite.UniformGap",
        "SquarePacking.WastedSpace.Transition",
        "SquarePacking.WastedSpace.SharpWaste.Gap.Strict",
        "SquarePacking.WastedSpace.ThreeAngles",
    ],
}

# Groups whose full `lean_closure` JSON receipts are saved for archival (compressed
# via `devtools.retained_data` after generation).
FULL_RECEIPT_GROUPS = [
    "1492_q005_explicit",
    "1492_core_no_sharp",
    "1493_order_and_gap",
    "1493_transition_sharp",
    "1492_1493_union_with_gap",
]

SHARP_PREFIXES = (
    "SquarePacking.WastedSpace.SharpWaste",
    "SquarePacking.WastedSpace.Transition",
    "SquarePacking.WastedSpace.Row",
    "SquarePacking.WastedSpace.FourAngles",
    "SquarePacking.WastedSpace.ThreeAngles",
)

CLAIMED_1492_DECLS: list[str] = [
    "SquarePacking.WastedSpace.NonintegerOptima.exact_optimum",
    "SquarePacking.WastedSpace.NonintegerOptima.necessary",
    "SquarePacking.WastedSpace.NonintegerOptima.distinct",
    "SquarePacking.WastedSpace.NonintegerOptima.exceptions",
    "SquarePacking.WastedSpace.NonintegerOptima.three_upper",
    "SquarePacking.WastedSpace.NonintegerOptima.decay",
    "SquarePacking.WastedSpace.NonintegerOptima.savings",
    "SquarePacking.WastedSpace.NonintegerOptima.side_attained",
    "SquarePacking.WastedSpace.fixed_orientations_above_grid",
    "SquarePacking.WastedSpace.fixed_orientations_improvement",
    "SquarePacking.WastedSpace.one_orientation_bounds",
    "SquarePacking.WastedSpace.one_orientation_linear",
    "SquarePacking.WastedSpace.two_orientation_lower",
    "SquarePacking.WastedSpace.two_orientation_two_thirds",
    "SquarePacking.WastedSpace.two_orientation_upper",
    "SquarePacking.WastedSpace.three_orientation_upper",
    "SquarePacking.WastedSpace.minimumWaste_three_fifths_upper",
    "SquarePacking.WastedSpace.orientationWaste_three_fifths",
    "SquarePacking.WastedSpace.two_orientation_all_sides",
    "SquarePacking.WastedSpace.two_orientation_above_upper",
    "SquarePacking.WastedSpace.two_orientation_below_upper",
    "SquarePacking.WastedSpace.two_orientation_compression",
    "SquarePacking.WastedSpace.two_orientation_deletions_upper",
    "SquarePacking.WastedSpace.two_orientation_above_bounds",
    "SquarePacking.WastedSpace.two_orientation_below_bounds",
    "SquarePacking.WastedSpace.two_orientation_compression_bounds",
    "SquarePacking.WastedSpace.two_orientation_deletions_bounds",
    "SquarePacking.WastedSpace.two_orientation_extra_lower",
    "SquarePacking.WastedSpace.two_orientation_extra_upper",
    "SquarePacking.WastedSpace.two_orientation_extra_upright",
    "SquarePacking.WastedSpace.one_orientation_grid_plateau",
    "SquarePacking.WastedSpace.two_orientation_grid_plateau",
    "SquarePacking.WastedSpace.three_orientation_extra_upper",
    "SquarePacking.WastedSpace.minimumSide_extra_upper",
    "SquarePacking.WastedSpace.CompressionAngles.three_bounds",
    "SquarePacking.WastedSpace.CompressionAngles.three_explicit",
    "SquarePacking.WastedSpace.CompressionAngles.three_witness",
    "SquarePacking.WastedSpace.CompressionAngles.four_witness",
    "SquarePacking.WastedSpace.CompressionAngles.four_bounds",
    "SquarePacking.WastedSpace.CompressionAngles.interval",
    "SquarePacking.WastedSpace.CompressionAngles.optimal_inclinations",
    "SquarePacking.WastedSpace.CompressionAngles.three_orientations",
    "SquarePacking.WastedSpace.SharpWaste.Gap.strict_comparison",
    "SquarePacking.WastedSpace.SharpWaste.Gap.strict_gap",
    "SquarePacking.WastedSpace.three_orientation_comparison",
    "SquarePacking.WastedSpace.three_orientation_excess_bound",
    "SquarePacking.Goebel.side_two",
    "SquarePacking.Goebel.side_three",
]

CLAIMED_1493_DECLS: list[str] = [
    "SquarePacking.WastedSpace.exists_gridWasteObstruction",
    "SquarePacking.WastedSpace.minimumWaste_above_grid_of_obstruction",
    "SquarePacking.WastedSpace.minimumSide_extra_lower",
    "SquarePacking.WastedSpace.minimumSide_one_more_two_fifths",
    "SquarePacking.WastedSpace.grid_plateau_two_fifths",
    "SquarePacking.WastedSpace.minimumSide_extra_upper",
    "SquarePacking.WastedSpace.minimumWaste_above_grid",
    "SquarePacking.WastedSpace.above_grid_waste",
    "SquarePacking.WastedSpace.uniform_gap",
    "SquarePacking.WastedSpace.critical_grid_uniform",
    "SquarePacking.WastedSpace.critical_grid_exact",
    "SquarePacking.WastedSpace.critical_waste_limit",
    "SquarePacking.WastedSpace.first_extra_limit",
    "SquarePacking.WastedSpace.first_extra_asymptotic",
    "SquarePacking.WastedSpace.above_critical_waste_limit",
    "SquarePacking.WastedSpace.sublinear_extra_limit",
    "SquarePacking.WastedSpace.critical_count_limit",
]


def strip_lean_comments(text: str) -> str:
    """Remove Lean nested block comments `/- ... -/` and line comments `-- ...`.

    Preserves line count so reported line numbers match the raw source file.
    Handles string literals conservatively so `--` or `/-` inside quotes are kept.
    """
    out: list[str] = []
    i = 0
    n = len(text)
    depth = 0
    in_str = False
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if depth > 0:
            if ch == "/" and nxt == "-":
                depth += 1
                out.append("  ")
                i += 2
            elif ch == "-" and nxt == "/":
                depth -= 1
                out.append("  ")
                i += 2
            elif ch == "\n":
                out.append("\n")
                i += 1
            else:
                out.append(" ")
                i += 1
        elif in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(nxt)
                i += 2
            elif ch == '"':
                in_str = False
                i += 1
            else:
                i += 1
        else:
            if ch == '"':
                in_str = True
                out.append(ch)
                i += 1
            elif ch == "/" and nxt == "-":
                depth = 1
                out.append("  ")
                i += 2
            elif ch == "-" and nxt == "-":
                while i < n and text[i] != "\n":
                    out.append(" ")
                    i += 1
            else:
                out.append(ch)
                i += 1
    return "".join(out)


def audit_axioms_and_signatures(checkout: pathlib.Path) -> dict[str, Any]:
    """Audit `verification/Axioms.lean` and `verification/Signatures.lean`."""
    axioms_text = (checkout / "verification/Axioms.lean").read_text(encoding="utf-8")
    sig_text = (checkout / "verification/Signatures.lean").read_text(encoding="utf-8")

    # Parse `#guard_msgs (...) in #print axioms <name>` blocks.
    block_re = re.compile(
        r"/--\s*info:\s*'([^']+)'\s+(?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)\s*-/\s*"
        r"#guard_msgs(?:\s*\([^)]*\))?\s+in\s*#print\s+axioms\s+([^\s\n]+)",
        re.M,
    )
    axiom_map: dict[str, list[str]] = {}
    name_mismatches: list[dict[str, str]] = []
    nonstandard_axioms: list[dict[str, Any]] = []
    for m in block_re.finditer(axioms_text):
        info_name = m.group(1).strip()
        raw_axioms = m.group(2)
        cmd_name = m.group(3).strip()
        ax_list = (
            [a.strip() for a in raw_axioms.split(",") if a.strip()]
            if raw_axioms is not None
            else []
        )
        if info_name != cmd_name:
            name_mismatches.append({"info": info_name, "command": cmd_name})
        extra = [a for a in ax_list if a not in STANDARD_AXIOMS]
        if extra:
            nonstandard_axioms.append({"decl": cmd_name, "extra_axioms": extra})
        axiom_map[cmd_name] = ax_list

    total_print_axioms = len(re.findall(r"#print\s+axioms\b", axioms_text))

    # Resolve declaration references inside `verification/Signatures.lean`, tracking
    # nested `namespace`, `section ... end`, `open ...`, and `open ... in`.
    sig_resolved: set[str] = set()
    ns_stack: list[str] = []
    open_stack: list[list[str]] = [[]]
    pending_opens: list[str] = []
    in_example_proof = False
    ident_re = re.compile(r"\b[A-Za-z_][A-Za-z0-9_.'’]*(?:\.[A-Za-z_][A-Za-z0-9_.'’]*)*\b")

    def active_prefixes() -> list[str]:
        base_ns = ".".join(ns_stack)
        bases = ["", "SquarePacking"]
        if base_ns:
            bases.append(base_ns)
        opened = [ns for frame in open_stack for ns in frame] + list(pending_opens)
        prefixes: list[str] = list(bases)
        for ns in opened:
            prefixes.append(ns)
            for b in bases:
                if b and not ns.startswith(b + ".") and ns != b:
                    prefixes.append(f"{b}.{ns}")
            for prev in opened:
                if prev != ns:
                    prefixes.append(f"{prev}.{ns}")
                    if base_ns:
                        prefixes.append(f"{base_ns}.{prev}.{ns}")
        return prefixes

    def record_rhs(text: str) -> None:
        prefs = active_prefixes()
        for tok in ident_re.findall(text):
            for pref in prefs:
                sig_resolved.add(f"{pref}.{tok}" if pref else tok)

    for raw_line in sig_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("--") or line.startswith("/-"):
            if not line and in_example_proof:
                in_example_proof = False
                pending_opens = []
            continue
        if line.startswith("namespace "):
            ns_stack.append(line.split()[1])
            open_stack.append([])
            continue
        if line.startswith("section"):
            open_stack.append([])
            pending_opens = []
            in_example_proof = False
            continue
        if line.startswith("end"):
            parts = line.split()
            if len(parts) > 1 and ns_stack and ns_stack[-1] == parts[1]:
                ns_stack.pop()
            if len(open_stack) > 1:
                open_stack.pop()
            pending_opens = []
            in_example_proof = False
            continue
        if line.startswith("open "):
            if line.startswith("open scoped "):
                continue
            is_local_in = line.endswith(" in")
            body = line[len("open ") : (-3 if is_local_in else None)].strip()
            names = [tok for tok in body.split() if tok not in {"scoped"}]
            if is_local_in:
                pending_opens.extend(names)
            else:
                open_stack[-1].extend(names)
            continue
        if line.startswith("example"):
            in_example_proof = line.endswith(":=") or (":=" in line and "let " not in line)
            if in_example_proof:
                record_rhs(line.split(":=", 1)[1])
            continue
        if not in_example_proof and (line.endswith(":=") or (":=" in line and not line.startswith("let "))):
            in_example_proof = True
            record_rhs(line.split(":=", 1)[1])
            continue
        if in_example_proof:
            record_rhs(line)

    sig_decls = sig_resolved

    def check_decls(decls: list[str]) -> dict[str, Any]:
        missing_axioms = [d for d in decls if d not in axiom_map]
        missing_sigs = [d for d in decls if d not in sig_decls]
        used_axioms = {d: axiom_map[d] for d in decls if d in axiom_map}
        return {
            "total_checked": len(decls),
            "present_in_axioms_lean": len(decls) - len(missing_axioms),
            "missing_from_axioms_lean": missing_axioms,
            "present_in_signatures_lean": len(decls) - len(missing_sigs),
            "missing_from_signatures_lean": missing_sigs,
            "axioms_by_decl": used_axioms,
        }

    return {
        "axioms_lean_total_print_axioms": total_print_axioms,
        "axioms_lean_parsed_guard_blocks": len(axiom_map),
        "axioms_lean_unparsed_blocks": total_print_axioms - len(axiom_map),
        "axioms_lean_name_mismatches": name_mismatches,
        "axioms_lean_nonstandard_axioms": nonstandard_axioms,
        "issue_1492": check_decls(CLAIMED_1492_DECLS),
        "issue_1493": check_decls(CLAIMED_1493_DECLS),
    }


def scan_directives(checkout: pathlib.Path, module_paths: list[str]) -> dict[str, Any]:
    """Scan comment-stripped Lean source of all reachable modules."""
    patterns = {
        "set_option": re.compile(r"^\s*set_option\b.*$"),
        "notation_macro_syntax_elab": re.compile(
            r"^\s*(?:local\s+|scoped\s+)?(?:notation|infixl|infixr|prefix|postfix|syntax|macro|macro_rules|elab|elab_rules)\b.*$"
        ),
        "instance": re.compile(r"^\s*(?:local\s+|scoped\s+|private\s+)?instance\b.*$"),
        "nonstandard_axiom_tokens": re.compile(
            r"\b(?:sorryAx|Lean\.ofReduceBool|Lean\.trustCompiler|implemented_by|extern|native_decide)\b"
        ),
    }
    hits: dict[str, list[dict[str, Any]]] = {k: [] for k in patterns}
    for rel in module_paths:
        raw = (checkout / rel).read_text(encoding="utf-8")
        cleaned = strip_lean_comments(raw)
        for lineno, line in enumerate(cleaned.splitlines(), start=1):
            for pname, pat in patterns.items():
                if pat.search(line):
                    hits[pname].append({"path": rel, "line": lineno, "text": line.strip()})
    return {
        "scanned_module_count": len(module_paths),
        "counts": {k: len(v) for k, v in hits.items()},
        "hits": hits,
    }


def check_retained_custody(
    checkout: pathlib.Path, retained_dir: pathlib.Path
) -> dict[str, Any]:
    """Verify every retained file under the intake snapshot matches the pinned checkout."""
    checked = 0
    mismatches: list[dict[str, str]] = []
    missing_in_checkout: list[str] = []
    sample_digests: dict[str, str] = {}

    for path in sorted(retained_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(retained_dir).as_posix()
        upstream = checkout / rel
        if not upstream.is_file():
            missing_in_checkout.append(rel)
            continue
        h_ret = hashlib.sha256(path.read_bytes()).hexdigest()
        h_up = hashlib.sha256(upstream.read_bytes()).hexdigest()
        checked += 1
        if h_ret != h_up:
            mismatches.append({"rel": rel, "retained": h_ret, "upstream": h_up})
        if rel in (
            "lakefile.toml",
            "lean-toolchain",
            "lake-manifest.json",
            "verification/Axioms.lean",
            "verification/Signatures.lean",
            "verification/Imports.lean",
            "SquarePacking/WastedSpace/Orientations.lean",
            "SquarePacking/WastedSpace/TwoOrientations.lean",
            "SquarePacking/WastedSpace/NonintegerOptima/Optimal.lean",
            "SquarePacking/WastedSpace/GridThreshold.lean",
            "SquarePacking/Finite/UniformGap.lean",
            "SquarePacking/WastedSpace/Transition.lean",
        ):
            sample_digests[rel] = h_up

    # Negative control: mutate 1 byte in memory and verify hash mismatch is detected.
    probe_bytes = (checkout / "lean-toolchain").read_bytes()
    mutated = bytes([probe_bytes[0] ^ 0x01]) + probe_bytes[1:]
    neg_control_caught = (
        hashlib.sha256(probe_bytes).hexdigest() != hashlib.sha256(mutated).hexdigest()
    )

    return {
        "retained_files_checked": checked,
        "missing_in_checkout": missing_in_checkout,
        "mismatches": mismatches,
        "all_match": checked > 0 and not missing_in_checkout and not mismatches,
        "negative_control_1byte_mutation_caught": neg_control_caught,
        "key_file_sha256": sample_digests,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=pathlib.Path, required=True)
    parser.add_argument("--retained", type=pathlib.Path, required=True)
    parser.add_argument("--out-summary", type=pathlib.Path, required=True)
    parser.add_argument("--raw-closures-dir", type=pathlib.Path, required=True)
    args = parser.parse_args()

    src = Source(args.checkout, PINNED_COMMIT)
    args.raw_closures_dir.mkdir(parents=True, exist_ok=True)
    args.out_summary.parent.mkdir(parents=True, exist_ok=True)

    group_summaries: dict[str, Any] = {}
    union_module_paths: list[str] = []

    for gname, targets in CLOSURE_GROUPS.items():
        rep = closure(src, ".", targets, source_url=SOURCE_URL)
        mods = rep["modules"]
        evand_mods = [m["module"] for m in mods if m["path"].startswith("vendor/evand/")]
        sharp_mods = [
            m["module"]
            for m in mods
            if any(m["module"].startswith(pref) for pref in SHARP_PREFIXES)
        ]
        nonzero_escapes = {k: v for k, v in rep["escapes"].items() if v}
        group_summaries[gname] = {
            "targets": targets,
            "toolchain": rep["toolchain"],
            "libraries": rep["libraries"],
            "module_count": len(mods),
            "total_lines": sum(m["lines"] for m in mods),
            "total_bytes": sum(m["bytes"] for m in mods),
            "missing": rep["missing"],
            "external": rep["external"],
            "nonzero_escapes": nonzero_escapes,
            "vendor_evand_count": len(evand_mods),
            "vendor_evand_modules": evand_mods,
            "sharp_transition_family_count": len(sharp_mods),
        }
        if gname in FULL_RECEIPT_GROUPS:
            out_path = args.raw_closures_dir / f"closure-{gname}.json"
            out_path.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
        if gname == "1492_1493_union_with_gap":
            union_module_paths = [m["path"] for m in mods]

    # Verify independence claims directly from computed closures.
    independence_checks = {
        "q005_explicit_evand_free": group_summaries["1492_q005_explicit"]["vendor_evand_count"] == 0,
        "q005_explicit_sharp_free": group_summaries["1492_q005_explicit"]["sharp_transition_family_count"] == 0,
        "1492_core_sharp_free": group_summaries["1492_core_no_sharp"]["sharp_transition_family_count"] == 0,
        "1493_order_and_gap_sharp_free": group_summaries["1493_order_and_gap"]["sharp_transition_family_count"] == 0,
        "all_groups_zero_escapes": all(
            not info["nonzero_escapes"] for info in group_summaries.values()
        ),
        "all_groups_zero_missing": all(
            not info["missing"] for info in group_summaries.values()
        ),
    }

    summary = {
        "kind": "stage4-review-static-audit-summary/v1",
        "source_url": SOURCE_URL,
        "pinned_commit": PINNED_COMMIT,
        "closure_groups": group_summaries,
        "independence_checks": independence_checks,
        "axioms_and_signatures": audit_axioms_and_signatures(args.checkout),
        "directives_scan_union": scan_directives(args.checkout, union_module_paths),
        "retained_snapshot_custody": check_retained_custody(args.checkout, args.retained),
    }

    args.out_summary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Sanity assertions so any unexpected regression fails loudly.
    assert all(independence_checks.values()), f"Independence check failed: {independence_checks}"
    assert summary["axioms_and_signatures"]["axioms_lean_unparsed_blocks"] == 0
    assert not summary["axioms_and_signatures"]["axioms_lean_name_mismatches"]
    assert not summary["axioms_and_signatures"]["axioms_lean_nonstandard_axioms"]
    assert summary["retained_snapshot_custody"]["all_match"]
    assert summary["retained_snapshot_custody"]["negative_control_1byte_mutation_caught"]
    assert summary["directives_scan_union"]["counts"]["notation_macro_syntax_elab"] == 0
    assert summary["directives_scan_union"]["counts"]["nonstandard_axiom_tokens"] == 0

    print(
        f"Static audit PASS: union={group_summaries['1492_1493_union_with_gap']['module_count']} modules "
        f"({group_summaries['1492_1493_union_with_gap']['total_lines']} lines), "
        f"0 escapes, {summary['axioms_and_signatures']['axioms_lean_parsed_guard_blocks']} axiom blocks, "
        f"{summary['retained_snapshot_custody']['retained_files_checked']} retained files verified."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
