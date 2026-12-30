"""Clean-room static closure, escape, axiom, and signature audit for #1491.

Reads Git objects from a local clone of Hakkush-07/square-packing at commit
67b915fc4a47e7d2af7c763e2f30c10cb22c62d8 without checking out or running any
upstream code. Uses devtools.lean_closure and devtools.stage_evand_bentz_lean.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

# Ensure packing/ is on sys.path so `devtools` resolves regardless of CWD
_PACKING_DIR = Path(__file__).resolve().parents[4]
if str(_PACKING_DIR) not in sys.path:
    sys.path.insert(0, str(_PACKING_DIR))

from devtools.lean_closure import Source, closure
from devtools.stage_evand_bentz_lean import strip_comments

PIN = "67b915fc4a47e7d2af7c763e2f30c10cb22c62d8"
SOURCE_URL = "https://github.com/Hakkush-07/square-packing"

WS_ROW_TARGETS = [
    "SquarePacking.WastedSpace",
    "SquarePacking.WastedSpace.Row",
]

ALL_1491_TARGETS = [
    "SquarePacking.WastedSpace",
    "SquarePacking.WastedSpace.Row",
    "SquarePacking.WastedSpace.BelowInteger.Relative",
    "SquarePacking.WastedSpace.ThreeAngles",
    "SquarePacking.WastedSpace.SharpWaste.Gap.Strict",
    "SquarePacking.WastedSpace.Transition",
    "SquarePacking.WastedSpace.FourAngles.Envelope",
]

PUBLIC_THEOREMS_1491 = [
    "SquarePacking.WastedSpace.uniform_row_waste",
    "SquarePacking.WastedSpace.moving_fraction_waste_limits",
    "SquarePacking.WastedSpace.uniform_side_limits",
    "SquarePacking.WastedSpace.later_jumps_small",
    "SquarePacking.WastedSpace.first_jump_largest",
    "SquarePacking.WastedSpace.linear_addition_limit",
    "SquarePacking.WastedSpace.starting_grid_least",
    "SquarePacking.WastedSpace.starting_grid_limit",
    "SquarePacking.WastedSpace.waste_envelope",
    "SquarePacking.WastedSpace.four_orientation_waste_envelope",
    "SquarePacking.WastedSpace.minimumWaste_fixed_fraction_asymptotic",
    "SquarePacking.WastedSpace.fixed_fraction_waste_limits",
    "SquarePacking.WastedSpace.halfInteger_waste_limit",
    "SquarePacking.WastedSpace.critical_waste_limsup",
    "SquarePacking.WastedSpace.critical_grid_interval",
    "SquarePacking.WastedSpace.critical_waste_of_selection",
    "SquarePacking.WastedSpace.critical_waste_limit",
    "SquarePacking.WastedSpace.critical_grid_uniform",
    "SquarePacking.WastedSpace.critical_grid_exact",
    "SquarePacking.WastedSpace.first_extra_limit",
    "SquarePacking.WastedSpace.first_extra_asymptotic",
    "SquarePacking.WastedSpace.above_critical_waste_limit",
    "SquarePacking.WastedSpace.sublinear_extra_limit",
    "SquarePacking.WastedSpace.critical_count_limit",
    "SquarePacking.WastedSpace.BelowInteger.relative_lower",
    "SquarePacking.WastedSpace.BelowInteger.relative_waste",
    "SquarePacking.WastedSpace.FourAngles.envelope",
    "SquarePacking.WastedSpace.ThreeAngles.coefficient_eq",
    "SquarePacking.WastedSpace.three_orientation_comparison",
    "SquarePacking.WastedSpace.three_orientation_excess_bound",
    "SquarePacking.WastedSpace.SharpWaste.Gap.no_sharp_sequence",
    "SquarePacking.WastedSpace.SharpWaste.Gap.strict_gap",
    "SquarePacking.WastedSpace.SharpWaste.Gap.count_gain",
    "SquarePacking.WastedSpace.SharpWaste.Gap.many_outside",
    "SquarePacking.WastedSpace.SharpWaste.Gap.strict_comparison",
]

EXTRA_PATTERNS = {
    "admit": re.compile(r"\badmit\b"),
    "opaque": re.compile(r"^\s*(?:private\s+|protected\s+)?opaque\b", re.M),
    "partial": re.compile(r"^\s*(?:private\s+|protected\s+)?partial\b", re.M),
    "csimp": re.compile(r"\bcsimp\b"),
    "notation": re.compile(
        r"^\s*(?:local\s+|scoped\s+)?(?:notation|prefix|infix|infixl|infixr|postfix)\b", re.M
    ),
    "syntax_macro_elab": re.compile(
        r"^\s*(?:local\s+|scoped\s+)?(?:syntax|macro|macro_rules|elab|elab_rules)\b", re.M
    ),
    "set_option": re.compile(r"^\s*set_option\b", re.M),
    "instance": re.compile(r"^\s*(?:local\s+|scoped\s+|private\s+)?instance\b", re.M),
}

STANDARD_AXIOM_SETS = frozenset(
    {
        "[propext, Classical.choice, Quot.sound]",
        "[propext, Quot.sound]",
        "[propext]",
    }
)


def summarize_closure(report: dict) -> dict:
    modules = report["modules"]
    by_lib = Counter(m["module"].split(".")[0] for m in modules)
    by_ns2 = Counter(".".join(m["module"].split(".")[:2]) for m in modules)
    by_ns3 = Counter(".".join(m["module"].split(".")[:3]) for m in modules)
    return {
        "targets": report["targets"],
        "toolchain": report["toolchain"],
        "packages": report["packages"],
        "libraries": report["libraries"],
        "module_count": len(modules),
        "total_lines": sum(m["lines"] for m in modules),
        "total_bytes": sum(m["bytes"] for m in modules),
        "missing": report["missing"],
        "external": report["external"],
        "escapes": report["escapes"],
        "total_escape_hits": sum(report["escapes"].values()),
        "by_library": dict(sorted(by_lib.items())),
        "by_namespace_2": dict(sorted(by_ns2.items())),
        "top_subtrees": dict(by_ns3.most_common(12)),
    }


def scan_extra_constructs(checkout: Path, modules: list[dict]) -> dict:
    hits: dict[str, list[dict]] = {k: [] for k in EXTRA_PATTERNS}
    for m in modules:
        raw = subprocess.check_output(
            ["git", "-C", str(checkout), "cat-file", "blob", m["blob"]]
        ).decode("utf-8")
        code = strip_comments(raw)
        for key, pat in EXTRA_PATTERNS.items():
            if pat.search(code):
                lines = [
                    f"L{i + 1}: {line.strip()}"
                    for i, line in enumerate(code.splitlines())
                    if pat.search(line)
                ]
                hits[key].append({"module": m["module"], "count": len(lines), "lines": lines})
    return {
        key: {
            "total_hits": sum(x["count"] for x in items),
            "module_count": len(items),
            "entries": items,
        }
        for key, items in hits.items()
    }


def audit_axioms_and_signatures(source: Source) -> dict:
    axioms_text = source.read("verification/Axioms.lean").decode("utf-8")
    sigs_text = source.read("verification/Signatures.lean").decode("utf-8")

    blocks = re.findall(
        r"/--\s*info:\s*(.*?)\s*-/\s*#guard_msgs[^\n]*\n#print axioms\s+(\S+)",
        axioms_text,
        re.S,
    )
    ax_map: dict[str, str] = {}
    non_standard: list[dict[str, str]] = []
    for info, name in blocks:
        flat = " ".join(info.split())
        ax_map[name] = flat
        m = re.search(r"depends on axioms:\s*(\[[^\]]+\])", flat)
        if m:
            ax_set = m.group(1)
            if ax_set not in STANDARD_AXIOM_SETS:
                non_standard.append({"theorem": name, "axioms": ax_set})
        elif "does not depend on any axioms" not in flat:
            non_standard.append({"theorem": name, "axioms": flat})

    sig_lines = sigs_text.splitlines()
    theorem_status: dict[str, dict] = {}
    for thm in PUBLIC_THEOREMS_1491:
        short = thm.split(".")[-1]
        in_ax = thm in ax_map
        # Check exact identifier occurrence as a word in Signatures.lean
        pat = re.compile(rf"\b{re.escape(short)}\b")
        matched_lines = [i + 1 for i, line in enumerate(sig_lines) if pat.search(line)]
        theorem_status[thm] = {
            "in_axioms_lean": in_ax,
            "axioms_entry": ax_map.get(thm),
            "in_signatures_lean": bool(matched_lines),
            "signatures_lines": matched_lines[:10],
        }

    return {
        "axioms_lean_blob": source.blobs["verification/Axioms.lean"],
        "signatures_lean_blob": source.blobs["verification/Signatures.lean"],
        "imports_lean_blob": source.blobs["verification/Imports.lean"],
        "total_axiom_blocks": len(blocks),
        "non_standard_axiom_blocks": non_standard,
        "signatures_lean_lines": len(sig_lines),
        "target_theorem_count": len(PUBLIC_THEOREMS_1491),
        "targets_in_axioms": sum(1 for v in theorem_status.values() if v["in_axioms_lean"]),
        "targets_in_signatures": sum(1 for v in theorem_status.values() if v["in_signatures_lean"]),
        "targets": theorem_status,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("checkout", type=Path, help="local Git clone of upstream repository")
    parser.add_argument("--commit", default=PIN)
    parser.add_argument("--summary-json", type=Path, required=True)
    parser.add_argument("--ws-row-closure-json", type=Path, required=True)
    parser.add_argument("--all-closure-json", type=Path, required=True)
    args = parser.parse_args()

    src = Source(args.checkout, args.commit)
    ws_row = closure(src, ".", WS_ROW_TARGETS, SOURCE_URL)
    all_1491 = closure(src, ".", ALL_1491_TARGETS, SOURCE_URL)

    args.ws_row_closure_json.parent.mkdir(parents=True, exist_ok=True)
    args.ws_row_closure_json.write_text(
        json.dumps(ws_row, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    args.all_closure_json.write_text(
        json.dumps(all_1491, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    extra = scan_extra_constructs(args.checkout, all_1491["modules"])
    ax_sig = audit_axioms_and_signatures(src)

    summary = {
        "kind": "r1491-static-audit-summary/v1",
        "source_url": SOURCE_URL,
        "commit": src.commit,
        "tree": src.tree,
        "ws_row_closure": summarize_closure(ws_row),
        "all_1491_closure": summarize_closure(all_1491),
        "extra_construct_scan": extra,
        "axioms_and_signatures": ax_sig,
    }
    args.summary_json.parent.mkdir(parents=True, exist_ok=True)
    args.summary_json.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"WS+Row: {summary['ws_row_closure']['module_count']} modules, "
        f"{summary['ws_row_closure']['total_lines']} lines, "
        f"escapes={summary['ws_row_closure']['total_escape_hits']}"
    )
    print(
        f"All 7 #1491 targets: {summary['all_1491_closure']['module_count']} modules, "
        f"{summary['all_1491_closure']['total_lines']} lines, "
        f"escapes={summary['all_1491_closure']['total_escape_hits']}"
    )
    print(
        f"Axioms.lean: {ax_sig['total_axiom_blocks']} blocks, "
        f"{len(ax_sig['non_standard_axiom_blocks'])} non-standard; "
        f"targets in Axioms={ax_sig['targets_in_axioms']}/{ax_sig['target_theorem_count']}, "
        f"Signatures={ax_sig['targets_in_signatures']}/{ax_sig['target_theorem_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
