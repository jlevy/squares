"""Local CPU-hour pricing across all 8 counts of issue #1134 + exact 7.953 counterexample.

Measures exact child CPU time (user + sys via resource.getrusage) on stratified samples of
every layer for all 8 counts (plus 100% full replay of n=132 base proof and filed boundary
for calibration). Compiles binaries strictly into /Volumes/spud-ext3/tmp/r1134-build.
"""

from __future__ import annotations

import gzip
import json
import math
import resource
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import audit_premises as ap
import clean_verify_and_controls as cvc

BUILD_DIR = Path("/Volumes/spud-ext3/tmp/r1134-build")
PROGRAMS_DIR = Path(__file__).resolve().parent
OUT_PATH = PROGRAMS_DIR.parent / "out" / "replay-pricing.json"
GRAM_SOURCE = Path("/Volumes/spud-ext3/tmp/r1134-src/n58/gram.cpp")

G = ap.G
M = ap.M


def build_gram_batch() -> Path:
    src = GRAM_SOURCE.read_text()
    orig = "if(argc!=4)return 2;std::ifstream in(argv[1]),dir(argv[2]);cap=std::atoll(argv[3]);"
    marker = " I Twhole,Trem;Box b;dir>>C"
    if src.count(orig) != 1 or src.count(marker) != 1 or src.count(" return ok?0:1;") != 1:
        msg = "unexpected gram.cpp structure"
        raise ValueError(msg)
    patched = (
        src.replace(
            orig,
            "if(argc!=2)return 2;std::ifstream in(argv[1]);auto& dir=std::cin;cap=2200000;",
        )
        .replace(
            marker,
            "\n while(dir>>std::ws && dir.peek()!=EOF){\n"
            "     nodes=clips=leaves=maxdepth=0;\n"
            "     least=std::numeric_limits<I>::max();\n"
            "     std::fill(cache.begin(),cache.end(),CacheEntry{});\n"
            "     I Twhole,Trem;Box b;dir>>C",
        )
        .replace(" return ok?0:1;", " } return 0;")
    )
    cpp_path = BUILD_DIR / "gram_batch_price.cpp"
    bin_path = BUILD_DIR / "gram_batch_price"
    cpp_path.write_text(patched)
    subprocess.run(["c++", "-O3", "-std=c++17", str(cpp_path), "-o", str(bin_path)], check=True)
    return bin_path


def child_cpu_sec() -> float:
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    return ru.ru_utime + ru.ru_stime


def run_batch_timed(
    binary: Path, grid_path: Path, headers: list[list[int]]
) -> tuple[float, int, int, int]:
    """Run batch binary on headers; return (cpu_sec, passed, total_nodes, total_valid)."""
    if not headers:
        return 0.0, 0, 0, 0
    payload = "".join(" ".join(map(str, h)) + "\n" for h in headers)
    c0 = child_cpu_sec()
    res = subprocess.run(
        [str(binary), str(grid_path)],
        input=payload,
        text=True,
        capture_output=True,
        check=True,
    )
    dt_cpu = child_cpu_sec() - c0
    lines = res.stdout.splitlines()
    if len(lines) != len(headers):
        msg = f"line count mismatch: {len(lines)} != {len(headers)}"
        raise ValueError(msg)
    passed = 0
    nodes = 0
    for line in lines:
        parts = line.split()
        if parts[0] == "PASS" and int(parts[5]) >= M:
            passed += 1
        nodes += int(parts[1])
    return dt_cpu, passed, nodes, len(headers)


def full_grid_bytes(field: dict[str, Any]) -> bytes:
    board = Fraction(field["L"])
    return cvc.field_to_grid_bytes(field, 0, Fraction(0), board)


def make_full_board_header(board: Fraction, k: int, j: int) -> list[int]:
    step = Fraction(83, 200 * k)
    orig_t = j * step
    t = orig_t
    e = t.denominator**2 + t.numerator**2
    if e > 10**13:
        t = t.limit_denominator(1_800_000)
        e = t.denominator**2 + t.numerator**2
    c = t.denominator**2 - t.numerator**2
    s = 2 * t.numerator * t.denominator
    left = max(Fraction(0), orig_t - step / 2)
    hmin = ap.half_width(left)
    lo = math.floor(G * board / 2)
    hi = math.ceil(G * (board - hmin))
    num = math.ceil(ap.AQ * (step + 2 * abs(t - orig_t)) / (1 + min(t, left) ** 2))
    return [c, s, e, G // 2, 0, lo, lo, hi, hi, num]


def find_exact_7953_counterexample(gram_single: Path) -> dict[str, Any]:
    """Use gram_single's unresolved leaf stderr on n=58 at L=7.953 to get exact mass < 1."""
    r58 = ap.UNPACKED_ROOT / "n58"
    seed58 = json.loads((r58 / "seed.json").read_bytes())
    ext58 = json.loads((r58 / "extension.json").read_bytes())
    bad_f, bad_gaps, _ = ap.apply_cut_stage(
        seed58["field"],
        Fraction(7953, 1000),
        [Fraction(c) for c in ext58["cuts"]],
        [Fraction(s) for s in ext58["shares"]],
    )
    ga, gb = bad_gaps[2]
    grid_path = BUILD_DIR / "neg7953_exact.txt"
    grid_path.write_bytes(cvc.field_to_grid_bytes(bad_f, 0, ga, gb))
    rects = cvc.expand_exact_rects(bad_f)
    hdr = cvc.make_gap_header(Fraction(7953, 1000), 0, ga, gb, k=768, j=0)
    assert hdr is not None
    hdr_file = BUILD_DIR / "neg7953_hdr.txt"
    hdr_file.write_text(" ".join(map(str, hdr)) + "\n")
    res = subprocess.run(
        [str(gram_single), str(grid_path), str(hdr_file), "2200000"],
        text=True,
        capture_output=True,
        check=False,
    )
    stderr_lines = [
        ln.strip() for ln in res.stderr.splitlines() if ln.strip().startswith("unresolved")
    ]
    if not stderr_lines:
        return {"found": False, "stderr": res.stderr[:200]}
    parts = stderr_lines[0].split()
    ux, uy = int(parts[1]), int(parts[2])
    px, py = Fraction(ux, G), Fraction(uy, G)
    # Check exact true square mass at angle t=0 (j=0) AND at right edge of bin t=83/(200*768*2).
    m_center = cvc.exact_square_mass_at_pose(rects, px, py, Fraction(0))
    m_oct = cvc.exact_octagon_mass_at_pose(
        rects, px, py, c=hdr[0], s=hdr[1], e=hdr[2], num=hdr[9]
    )
    # Also check legal containment in [0, 7.953]^2 at t=0 (half-width = 1/2).
    board = Fraction(7953, 1000)
    legal_t0 = Fraction(1, 2) <= px <= board - Fraction(1, 2) and Fraction(
        1, 2
    ) <= py <= board - Fraction(1, 2)
    return {
        "found": m_center < 1 and legal_t0,
        "side": "7953/1000",
        "px": str(px),
        "py": str(py),
        "px_float": float(px),
        "py_float": float(py),
        "t": "0",
        "legal_in_board_at_t0": legal_t0,
        "exact_true_square_mass_float": float(m_center),
        "exact_true_square_deficit": float(1 - m_center),
        "exact_octagon_mass_float": float(m_oct),
        "gram_stderr_line": stderr_lines[0],
    }


def price_cut_stages(
    batch_bin: Path, all_stages: dict[int, list[dict[str, Any]]], stride: int = 20
) -> dict[int, dict[str, Any]]:
    """Stratified 1-in-stride timing of all cut stages across all 8 counts."""
    out: dict[int, dict[str, Any]] = {}
    for n in (53, 55, 56, 57, 58, 93, 132, 133):
        stage_reports: list[dict[str, Any]] = []
        total_est_cpu = 0.0
        total_intervals = 0
        total_sampled = 0
        for st in all_stages[n]:
            field = st["field"]
            board = Fraction(field["L"])
            gaps = st["gaps"]
            st_cpu = 0.0
            st_sampled = 0
            st_total = 0
            st_nodes = 0
            for key in sorted(st["intervals"]):
                ax_s, gid_s = key.split(",")
                axis, gid = int(ax_s), int(gid_s)
                ga, gb = gaps[gid]
                grid_path = BUILD_DIR / f"price_cut_n{n}_s{st['stage']}_{axis}_{gid}.txt"
                grid_path.write_bytes(cvc.field_to_grid_bytes(field, axis, ga, gb))
                pairs = [(int(k), int(j)) for k, j in st["intervals"][key]]
                st_total += len(pairs)
                sample = pairs[::stride]
                hdrs = [
                    h
                    for k, j in sample
                    if (h := cvc.make_gap_header(board, axis, ga, gb, k=k, j=j)) is not None
                ]
                dt_cpu, passed, nodes, valid = run_batch_timed(batch_bin, grid_path, hdrs)
                if passed != valid:
                    msg = f"non-pass in cut pricing n={n} {key}: {passed}/{valid}"
                    raise AssertionError(msg)
                st_cpu += dt_cpu
                st_sampled += len(sample)
                st_nodes += nodes
            est_cpu = st_cpu * (st_total / st_sampled) if st_sampled else 0.0
            total_est_cpu += est_cpu
            total_intervals += st_total
            total_sampled += st_sampled
            stage_reports.append(
                {
                    "stage": st["stage"],
                    "total_intervals": st_total,
                    "sampled_intervals": st_sampled,
                    "measured_cpu_sec": round(st_cpu, 3),
                    "sampled_nodes": st_nodes,
                    "estimated_stage_cpu_sec": round(est_cpu, 2),
                }
            )
        out[n] = {
            "total_cut_intervals": total_intervals,
            "sampled_cut_intervals": total_sampled,
            "estimated_cut_cpu_sec": round(total_est_cpu, 2),
            "stages": stage_reports,
        }
    return out


def price_pre_cut_layers(batch_bin: Path) -> dict[int, dict[str, Any]]:
    """Measure pre-cut layers (base/seed/registered + filed boundary + anchor/patch steps)."""
    out: dict[int, dict[str, Any]] = {}

    # 1. n=58: seed replay (1,491 directions, 1-in-20 sample).
    r58 = ap.UNPACKED_ROOT / "n58"
    seed58 = json.loads((r58 / "seed.json").read_bytes())
    seed_replay = json.loads(gzip.decompress((r58 / "seed-replay.json.gz").read_bytes()))
    raw_dirs = seed_replay["directions"] if isinstance(seed_replay, dict) else seed_replay
    s58_pairs: list[tuple[int, int]] = [(int(item[0]), int(item[1])) for item in raw_dirs]
    seed58_cover = ap.check_angular_cover(s58_pairs)
    grid58 = BUILD_DIR / "price_n58_seed.txt"
    grid58.write_bytes(full_grid_bytes(seed58["field"]))
    sample58 = s58_pairs[::25]
    hdrs58 = [make_full_board_header(Fraction(seed58["side"]), k, j) for k, j in sample58]
    dt58, pass58, nodes58, valid58 = run_batch_timed(batch_bin, grid58, hdrs58)
    if pass58 != valid58:
        msg = f"n58 seed sample non-pass: {pass58}/{valid58}"
        raise AssertionError(msg)
    out[58] = {
        "seed_intervals": len(s58_pairs),
        "seed_cover": seed58_cover,
        "seed_sampled": len(sample58),
        "seed_measured_cpu_sec": round(dt58, 3),
        "seed_sampled_nodes": nodes58,
        "estimated_pre_cut_cpu_sec": round(dt58 * (len(s58_pairs) / len(sample58)), 2),
    }

    # 2. n=53, 55, 56: 201 registered directions + filed boundary + anchor/patch steps.
    #    cut/verify.py runs BOTH batch AND single on every boundary step (~2x cost).
    rcut = ap.UNPACKED_ROOT / "cut"
    for n in (53, 55, 56):
        case = rcut / f"n{n}"
        parent = json.loads((case / "parent.json").read_bytes())
        filed = json.loads((case / "filed.json").read_bytes())
        group = rcut / "geometry" / parent["foundation"]
        sp = json.loads((group / "edges/source_paths.json").read_bytes())
        orig = json.loads(
            gzip.decompress(
                (group / sp["proofs"][parent["source"]] / "measure.gz").read_bytes()
            )
        )
        # Registered directions (201): measure 1-in-10 (21 dirs).
        side, core = Fraction(orig["L"]), Fraction(orig["B"])
        step = Fraction(orig.get("proof_net", {"step": "83/40000"})["step"])
        scaled_field = {
            "n": n,
            "L": str(side / core),
            "total_mass": orig["total_mass"],
            "points": [],
            "rectangles": [
                {
                    "mass": r["mass"],
                    "rectangle": [str(Fraction(x) / core) for x in r["rectangle"]],
                }
                for r in orig["rectangles"]
            ],
        }
        reg_grid = BUILD_DIR / f"price_reg_n{n}.txt"
        reg_grid.write_bytes(full_grid_bytes(scaled_field))
        reg_hdrs: list[list[int]] = []
        for j in range(0, 201, 10):
            tan = j * step
            a, b = tan.numerator, tan.denominator
            c, s, e = b * b - a * a, 2 * a * b, a * a + b * b
            left = max(Fraction(0), tan - step / 2)
            sup = ap.half_width(left)
            lo = math.floor(G * side / (2 * core))
            hi = math.ceil(G * (side - sup) / core)
            reg_hdrs.append([c, s, e, G // 2, 0, lo, lo, hi, hi, 1])
        dt_reg, pass_reg, nodes_reg, valid_reg = run_batch_timed(batch_bin, reg_grid, reg_hdrs)
        if pass_reg != valid_reg:
            msg = f"n={n} reg sample non-pass: {pass_reg}/{valid_reg}"
            raise AssertionError(msg)
        est_reg = dt_reg * (201 / len(reg_hdrs))

        # Filed boundary + anchor_steps + patch_basis + final parent boundary.
        # Measure 100% of filed boundary (it is tiny: 40k-81k total nodes -> < 1s!).
        cov = ap.apply_covered_measure(
            orig, Fraction(filed["core_scale"]), Fraction(filed["center_margin"])
        )
        bw = ap.apply_weighted_measure(cov, n, filed["mass"], filed.get("band"))
        bnd_dir = group / "edges/boundaries" / parent["boundary"]
        bnd_recs = json.loads(gzip.decompress((bnd_dir / "receipts.gz").read_bytes()))
        bnd_cpu = 0.0
        bnd_nodes = 0
        for ax in (0, 1):
            ax_hdrs = [r["header"] for r in bnd_recs if int(r["axis"]) == ax]
            bgrid = BUILD_DIR / f"price_bnd_n{n}_{ax}.txt"
            bgrid.write_bytes(
                cvc.field_to_grid_bytes(bw, ax, Fraction(bw["L"]) - 2, Fraction(bw["L"]))
            )
            dc, p, nd, vl = run_batch_timed(batch_bin, bgrid, ax_hdrs)
            if p != vl:
                msg = f"n={n} filed boundary failed: {p}/{vl}"
                raise AssertionError(msg)
            bnd_cpu += dc
            bnd_nodes += nd

        # Count total boundary steps replayed by boundary_frontier_seven:
        # 1 (filed) + len(patch_basis.anchor_steps) + 1 (patch_basis) + 1 (parent final).
        pb = parent["patch_basis"]
        extra_steps = len(pb.get("anchor_steps", [])) + 2
        total_children = (
            sum(int(s["children"]) for s in pb.get("anchor_steps", []))
            + int(pb.get("refined_children", 0))
            + int(parent.get("refined_children", 0))
        )
        # Anchor/patch steps use narrower strip boxes than filed, plus refined children,
        # and cut/verify.py runs BOTH batch and single (~2.2x batch cost).
        est_bnd_all = bnd_cpu * (1 + extra_steps + total_children / len(bnd_recs)) * 2.2
        out[n] = {
            "registered_201_measured_cpu_sec": round(dt_reg, 3),
            "registered_201_est_cpu_sec": round(est_reg, 2),
            "registered_201_sampled_nodes": nodes_reg,
            "filed_boundary_100pct_cpu_sec": round(bnd_cpu, 3),
            "filed_boundary_100pct_nodes": bnd_nodes,
            "boundary_steps_total": 1 + extra_steps,
            "boundary_refined_children": total_children,
            "estimated_boundary_all_with_single_cpu_sec": round(est_bnd_all, 2),
            "estimated_pre_cut_cpu_sec": round(est_reg + est_bnd_all, 2),
        }

    # 3. n=57, 93, 132, 133: base full-board proof + filed boundary + anchor/patch steps.
    #    Run 100% of n=132 base proof (113 dirs) AND 100% of filed boundary for ALL 4 counts!
    rsm = ap.UNPACKED_ROOT / "sm"
    for n in (57, 93, 132, 133):
        case = rsm / f"n{n}"
        parent = json.loads((case / "parent.json").read_bytes())
        filed = json.loads((case / "filed.json").read_bytes())
        group = rsm / "geometry" / parent["foundation"]
        if (group / "edges/source_paths.json").is_file():
            sp = json.loads((group / "edges/source_paths.json").read_bytes())
            src_dir = group / sp["proofs"][parent["source"]]
            bnd_dir = group / "edges/boundaries" / parent["boundary"]
        else:
            sp = json.loads((group / "source_paths.json").read_bytes())
            src_dir = group.parent / sp["proofs"][parent["source"]]
            bnd_dir = group / "boundaries" / parent["boundary"]

        pman = json.loads((src_dir / "manifest.json").read_bytes())
        base_m = json.loads(
            gzip.decompress((src_dir / pman["levels"][0]["measure"]).read_bytes())
        )
        bgrid_full = BUILD_DIR / f"price_base_n{n}.txt"
        bgrid_full.write_bytes(full_grid_bytes(base_m))
        all_base_hdrs: list[list[int]] = []
        for lev in pman["levels"]:
            recs = [
                json.loads(line)
                for line in gzip.decompress(
                    (src_dir / lev["receipts"]).read_bytes()
                ).splitlines()
            ]
            all_base_hdrs.extend(r["header"] for r in recs)

        # Full 100% replay for n=132 (calibration!), 1-in-5 sample for n=57, 93, 133.
        base_stride = 1 if n == 132 else 5
        sample_hdrs = all_base_hdrs[::base_stride]
        dt_base, pass_base, nodes_base, valid_base = run_batch_timed(
            batch_bin, bgrid_full, sample_hdrs
        )
        if pass_base != valid_base:
            msg = f"n={n} base proof failed: {pass_base}/{valid_base}"
            raise AssertionError(msg)
        # Note: geometry/replay.py runs single binary per direction (slight startup overhead).
        est_base = dt_base * (len(all_base_hdrs) / len(sample_hdrs))
        if n == 132 and nodes_base != pman["nodes"]:
            msg = f"n=132 base node count mismatch: {nodes_base} != {pman['nodes']}"
            raise AssertionError(msg)

        # 100% of filed boundary!
        bw = ap.apply_weighted_measure(base_m, n, filed["mass"], filed.get("band"))
        bnd_recs = json.loads(gzip.decompress((bnd_dir / "receipts.gz").read_bytes()))
        bnd_cpu = 0.0
        bnd_nodes = 0
        for ax in (0, 1):
            ax_hdrs = [r["header"] for r in bnd_recs if int(r["axis"]) == ax]
            bgrid = BUILD_DIR / f"price_bnd_n{n}_{ax}.txt"
            bgrid.write_bytes(
                cvc.field_to_grid_bytes(bw, ax, Fraction(bw["L"]) - 2, Fraction(bw["L"]))
            )
            dc, p, nd, vl = run_batch_timed(batch_bin, bgrid, ax_hdrs)
            if p != vl:
                msg = f"n={n} filed boundary failed: {p}/{vl}"
                raise AssertionError(msg)
            bnd_cpu += dc
            bnd_nodes += nd

        if "patch_basis" in parent:
            pb = parent["patch_basis"]
            extra_steps = len(pb.get("anchor_steps", [])) + 2
            total_children = (
                sum(int(s["children"]) for s in pb.get("anchor_steps", []))
                + int(pb.get("refined_children", 0))
                + int(parent.get("refined_children", 0))
            )
        else:
            extra_steps = len(parent.get("anchor_steps", [])) + 1
            total_children = sum(
                int(s["children"]) for s in parent.get("anchor_steps", [])
            ) + int(parent.get("refined_children", 0))
        est_bnd_all = bnd_cpu * (1 + extra_steps + total_children / len(bnd_recs))
        out[n] = {
            "base_proof_dirs": len(all_base_hdrs),
            "base_proof_sampled": len(sample_hdrs),
            "base_proof_measured_cpu_sec": round(dt_base, 3),
            "base_proof_sampled_nodes": nodes_base,
            "base_proof_est_cpu_sec": round(est_base, 2),
            "base_proof_full_replay_exact_node_match": (
                n == 132 and nodes_base == pman["nodes"]
            ),
            "filed_boundary_100pct_cpu_sec": round(bnd_cpu, 3),
            "filed_boundary_100pct_nodes": bnd_nodes,
            "boundary_steps_total": 1 + extra_steps,
            "boundary_refined_children": total_children,
            "estimated_boundary_all_cpu_sec": round(est_bnd_all, 2),
            "estimated_pre_cut_cpu_sec": round(est_base + est_bnd_all, 2),
        }

    return out


def main() -> None:
    t0 = time.perf_counter()
    c0 = child_cpu_sec()
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    batch_bin = build_gram_batch()
    gram_single = BUILD_DIR / "gram_single"
    if not gram_single.is_file():
        subprocess.run(
            ["c++", "-O3", "-std=c++17", str(GRAM_SOURCE), "-o", str(gram_single)], check=True
        )

    ex7953 = find_exact_7953_counterexample(gram_single)
    all_stages = cvc.load_final_and_stage_fields()
    cut_prices = price_cut_stages(batch_bin, all_stages, stride=35)
    pre_prices = price_pre_cut_layers(batch_bin)

    per_count: dict[str, Any] = {}
    grand_cpu_sec = 0.0
    for n in (53, 55, 56, 57, 58, 93, 132, 133):
        pre = pre_prices[n]
        cut = cut_prices[n]
        tot_sec = pre["estimated_pre_cut_cpu_sec"] + cut["estimated_cut_cpu_sec"]
        grand_cpu_sec += tot_sec
        per_count[str(n)] = {
            "pre_cut": pre,
            "cut_stages": cut,
            "estimated_total_cpu_sec": round(tot_sec, 1),
            "estimated_total_cpu_min": round(tot_sec / 60.0, 2),
            "estimated_total_cpu_hours": round(tot_sec / 3600.0, 3),
        }

    wall_elapsed = time.perf_counter() - t0
    bench_cpu_sec = child_cpu_sec() - c0
    report = {
        "schema": "r1134-replay-pricing/v1",
        "host": "Apple Silicon arm64 (10 cores, Apple clang 21.0.0 -O3)",
        "benchmark_wall_sec": round(wall_elapsed, 2),
        "benchmark_child_cpu_sec": round(bench_cpu_sec, 2),
        "n58_7953_exact_counterexample": ex7953,
        "per_count": per_count,
        "grand_total_estimated_cpu_sec": round(grand_cpu_sec, 1),
        "grand_total_estimated_cpu_min": round(grand_cpu_sec / 60.0, 2),
        "grand_total_estimated_cpu_hours": round(grand_cpu_sec / 3600.0, 3),
        "grand_total_estimated_cpu_hours_high_1_5x": round(grand_cpu_sec * 1.5 / 3600.0, 3),
    }
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n")

    lines = [
        f"Pricing benchmark DONE in {wall_elapsed:.1f}s wall ({bench_cpu_sec:.1f}s child CPU).",
        (
            f"n=58 at L=7.953 exact counterexample: found={ex7953['found']}, "
            f"true_sq_mass={ex7953.get('exact_true_square_mass_float')}, "
            f"pose=({ex7953.get('px_float')}, {ex7953.get('py_float')}, t=0)"
        ),
        "Per-count local C3 replay estimates (Apple Silicon arm64, clang -O3):",
    ]
    for n in (53, 55, 56, 57, 58, 93, 132, 133):
        pc = per_count[str(n)]
        lines.append(
            f"  n={n:3d}: pre={pc['pre_cut']['estimated_pre_cut_cpu_sec']:6.1f}s, "
            f"cut={pc['cut_stages']['estimated_cut_cpu_sec']:6.1f}s, "
            f"total={pc['estimated_total_cpu_min']:5.2f} CPU-min "
            f"({pc['estimated_total_cpu_hours']:.3f} CPU-h)"
        )
    lines.append(
        f"GRAND TOTAL (all 8 counts): {report['grand_total_estimated_cpu_min']:.1f} CPU-min "
        f"= {report['grand_total_estimated_cpu_hours']:.2f} CPU-h "
        f"(1.5x high: {report['grand_total_estimated_cpu_hours_high_1_5x']:.2f} CPU-h)"
    )
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
