"""Clean-room exact premise, custody, D4-orbit, dilation, and receipt audit for #1112.

Written from the mathematical specification (SOUNDNESS.md Lemma N0, Lemma D, and D4
measure expansion) and the Format M JSON schema before opening any source script in
wlo2/s31-lower-bound-5978. Uses only the Python 3.14 standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import tarfile
import time
import zlib
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def decompress_single_member_gzip(data: bytes) -> bytes:
    """Decompress a single gzip member and refuse trailing bytes or second members."""
    d = zlib.decompressobj(16 + zlib.MAX_WBITS)
    out = d.decompress(data) + d.flush()
    if not d.eof:
        raise ValueError("gzip stream truncated before EOF")
    if d.unused_data:
        raise ValueError(
            f"gzip stream has {len(d.unused_data)} trailing bytes / extra member"
        )
    return out


def strict_json_loads(text: str) -> Any:
    """Parse JSON while refusing duplicate object keys at any nesting level."""

    def no_dups(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        obj: dict[str, Any] = {}
        for k, v in pairs:
            if k in obj:
                raise ValueError(f"duplicate JSON key: {k!r}")
            obj[k] = v
        return obj

    return json.loads(text, object_pairs_hook=no_dups)


def parse_exact_rational(val: Any) -> Fraction:
    """Parse exact rational from string 'p/q', decimal string, or int (never float)."""
    if isinstance(val, bool):
        raise TypeError(f"boolean is not a rational: {val!r}")
    if isinstance(val, int):
        return Fraction(val)
    if isinstance(val, str):
        s = val.strip()
        if not s:
            raise ValueError("empty rational string")
        return Fraction(s)
    raise TypeError(f"unsupported rational token type {type(val).__name__}: {val!r}")


def parse_sha256sums(path: Path) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            raise ValueError(f"malformed SHA256SUMS line: {raw!r}")
        digest, rel = parts[0], parts[1].lstrip("./")
        entries.append((digest, rel))
    return entries


def d4_images(
    rect: tuple[Fraction, Fraction, Fraction, Fraction], side: Fraction
) -> list[tuple[Fraction, Fraction, Fraction, Fraction]]:
    """Return all 8 D4 symmetry images of [x1, x2] x [y1, y2] inside [0, L]^2."""
    x1, x2, y1, y2 = rect
    return [
        (x1, x2, y1, y2),
        (side - y2, side - y1, x1, x2),
        (side - x2, side - x1, side - y2, side - y1),
        (y1, y2, side - x2, side - x1),
        (side - x2, side - x1, y1, y2),
        (x1, x2, side - y2, side - y1),
        (y1, y2, x1, x2),
        (side - y2, side - y1, side - x2, side - x1),
    ]


def expand_d4_rectangles(
    rows: list[dict[str, Any]], side: Fraction
) -> tuple[dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction], Counter[int]]:
    """Expand orbit representatives by D4, merging coincident images by summing densities."""
    merged_density: dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction] = {}
    orbit_sizes: Counter[int] = Counter()
    for idx, row in enumerate(rows):
        coords = row["rectangle"]
        if not isinstance(coords, list) or len(coords) != 4:
            raise ValueError(f"row {idx}: expected 4 coordinates")
        x1, y1, x2, y2 = (parse_exact_rational(c) for c in coords)
        mass = parse_exact_rational(row["mass"])
        if not (0 <= x1 < x2 <= side and 0 <= y1 < y2 <= side):
            raise ValueError(f"row {idx}: rectangle out of [0, L]^2 or degenerate")
        if mass <= 0:
            raise ValueError(f"row {idx}: non-positive mass {mass}")
        area = (x2 - x1) * (y2 - y1)
        imgs = d4_images((x1, x2, y1, y2), side)
        orbit_sizes[len(set(imgs))] += 1
        img_density = mass / (8 * area)
        for img in imgs:
            merged_density[img] = merged_density.get(img, Fraction(0)) + img_density
    return merged_density, orbit_sizes


def rho_half_width(a: Fraction) -> Fraction:
    """Format M half-width rho(a) = (1 + 2a - a^2) / (2(1 + a^2))."""
    return (1 + 2 * a - a * a) / (2 * (1 + a * a))


def audit_premises(
    src_dir: Path, ref_t232_path: Path | None
) -> dict[str, Any]:
    t0 = time.monotonic()

    # 1. Custody, file sizes, and SHA256SUMS
    sha_entries = parse_sha256sums(src_dir / "SHA256SUMS")
    sha_results: list[dict[str, Any]] = []
    sha_all_ok = True
    total_repo_bytes = 0
    for expected, rel in sha_entries:
        fpath = src_dir / rel
        actual = sha256_file(fpath)
        size = fpath.stat().st_size
        total_repo_bytes += size
        ok = actual == expected
        if not ok:
            sha_all_ok = False
        sha_results.append(
            {"path": rel, "bytes": size, "sha256": actual, "matches": ok}
        )

    cand_gz = (src_dir / "candidate.json.gz").read_bytes()
    cand_raw = decompress_single_member_gzip(cand_gz)
    cand_gz_sha = sha256_bytes(cand_gz)
    cand_raw_sha = sha256_bytes(cand_raw)

    src_cand_gz = (src_dir / "source/mixed_n31_L59775_candidate.json.gz").read_bytes()
    src_cand_raw = decompress_single_member_gzip(src_cand_gz)
    src_cand_gz_sha = sha256_bytes(src_cand_gz)
    src_cand_raw_sha = sha256_bytes(src_cand_raw)

    ref_t232_match: dict[str, Any] | None = None
    if ref_t232_path is not None:
        ref_gz = ref_t232_path.read_bytes()
        ref_raw = decompress_single_member_gzip(ref_gz)
        ref_t232_match = {
            "path": str(ref_t232_path),
            "gz_sha256": sha256_bytes(ref_gz),
            "raw_sha256": sha256_bytes(ref_raw),
            "gz_byte_identical": ref_gz == src_cand_gz,
            "raw_byte_identical": ref_raw == src_cand_raw,
        }

    # 2. Strict JSON parse of candidate & source
    cand = strict_json_loads(cand_raw.decode("utf-8"))
    src_cand = strict_json_loads(src_cand_raw.decode("utf-8"))

    n = cand["n"]
    side = parse_exact_rational(cand["L"])
    core_b = parse_exact_rational(cand["B"])
    declared_total_mass = parse_exact_rational(cand["total_mass"])
    points = cand.get("points", [])
    segments = cand.get("segments", [])
    rects = cand["rectangles"]
    proof_net = cand["proof_net"]

    if not isinstance(proof_net, dict):
        raise TypeError("proof_net is not a JSON object")
    unknown_net_keys = set(proof_net.keys()) - {"step", "last", "count"}
    if unknown_net_keys:
        raise ValueError(f"unknown proof_net keys: {unknown_net_keys}")

    step_d = parse_exact_rational(proof_net["step"])
    last_idx = proof_net["last"]
    if not isinstance(last_idx, int) or isinstance(last_idx, bool) or last_idx < 1:
        raise ValueError(f"invalid proof_net.last: {last_idx!r}")
    if "count" in proof_net and proof_net["count"] != last_idx + 1:
        raise ValueError("proof_net.count != last + 1")
    n_theta = last_idx + 1

    # 3. Exact mass & D4 orbit expansion
    orbit_masses = [parse_exact_rational(r["mass"]) for r in rects]
    exact_sum_mass = sum(orbit_masses, Fraction(0))
    merged_density, orbit_sizes = expand_d4_rectangles(rects, side)
    expanded_mass = sum(
        dens * (r[1] - r[0]) * (r[3] - r[2]) for r, dens in merged_density.items()
    )
    max_density = max(merged_density.values())

    # Verify exact D4 invariance of the merged table
    d4_invariant = True
    for r, dens in merged_density.items():
        for img in d4_images(r, side):
            if merged_density.get(img) != dens:
                d4_invariant = False
                break
        if not d4_invariant:
            break

    # 4. Exact dilation relation against T-232 (mixed_n31_L59775)
    n_old = src_cand["n"]
    side_old = parse_exact_rational(src_cand["L"])
    core_b_old = parse_exact_rational(src_cand["B"])
    step_d_old = parse_exact_rational(src_cand["proof_net"]["step"])
    last_idx_old = src_cand["proof_net"]["last"]
    rects_old = src_cand["rectangles"]
    mass_old = parse_exact_rational(src_cand["total_mass"])

    lam = side / side_old
    dilation_coords_exact = len(rects) == len(rects_old)
    dilation_masses_exact = len(rects) == len(rects_old)
    if dilation_coords_exact:
        for r_new, r_old in zip(rects, rects_old, strict=True):
            c_new = [parse_exact_rational(c) for c in r_new["rectangle"]]
            c_old = [parse_exact_rational(c) for c in r_old["rectangle"]]
            if any(a != lam * b for a, b in zip(c_new, c_old, strict=True)):
                dilation_coords_exact = False
            if parse_exact_rational(r_new["mass"]) != parse_exact_rational(
                r_old["mass"]
            ):
                dilation_masses_exact = False

    b_dilated = core_b_old * lam
    b_excess = core_b - b_dilated
    b_rel_excess = b_excess / b_dilated
    lam_ceiling = Fraction(1, 1) / core_b_old
    side_ceiling = side_old * lam_ceiling

    # Exact direction coincidence between old net (step 1/5002) and new net (step 1/14300)
    coincident_directions: list[tuple[int, int]] = []
    ratio_d = step_d_old / step_d
    for r_old in range(last_idx_old + 1):
        r_new_q = r_old * ratio_d
        if r_new_q.denominator == 1 and 0 <= r_new_q.numerator <= last_idx:
            coincident_directions.append((r_old, r_new_q.numerator))

    # 5. Lemma N0 declared-net premises (a)-(e) and Lemma D per-bin domains
    t_max = last_idx * step_d
    t_prev = (last_idx - 1) * step_d
    endpoint_poly = t_max * t_max + 2 * t_max - 1
    prev_poly = t_prev * t_prev + 2 * t_prev - 1
    shrink_linear = core_b * (1 + step_d)
    shrink_tangent = core_b * (1 + step_d / (1 - step_d * step_d / 4))
    shrink_sharp = (
        core_b * (1 + step_d - step_d * step_d / 4) / (1 + step_d * step_d / 4)
    )
    lin_margin = 1 - shrink_linear
    tan_margin = 1 - shrink_tangent

    lemma_n0 = {
        "a_step_pos_and_count_cap": (step_d > 0) and (2 <= n_theta <= (1 << 16)),
        "b_linear_shrink_lt_1": shrink_linear < 1,
        "b_linear_shrink_exact": f"{shrink_linear.numerator}/{shrink_linear.denominator}",
        "b_linear_margin_exact": f"{lin_margin.numerator}/{lin_margin.denominator}",
        "c_endpoint_poly_gt_0": endpoint_poly > 0,
        "c_t_max_exact": f"{t_max.numerator}/{t_max.denominator}",
        "c_endpoint_poly_exact": f"{endpoint_poly.numerator}/{endpoint_poly.denominator}",
        "c_prev_index_below_tan_pi_8": prev_poly < 0,
        "d_t_max_le_half": t_max <= Fraction(1, 2),
        "e_tangent_shrink_lt_1": shrink_tangent < 1,
        "e_tangent_shrink_exact": f"{shrink_tangent.numerator}/{shrink_tangent.denominator}",
        "e_tangent_margin_exact": f"{tan_margin.numerator}/{tan_margin.denominator}",
        "sharp_shrink_exact": f"{shrink_sharp.numerator}/{shrink_sharp.denominator}",
        "sharp_shrink_lt_1": shrink_sharp < 1,
        "L_sq_ge_2_B_sq": side * side >= 2 * core_b * core_b,
        "L_le_1000": side <= 1000,
        "max_density_lt_2_pow_96": max_density < (1 << 96),
        "max_density_float": float(max_density),
    }

    # Check per-bin centre domain U_r = L - rho(a_r) > L/2 for all r = 0..last_idx
    min_u_margin = None
    for r in range(n_theta):
        a_r = max(Fraction(0), r * step_d - step_d / 2)
        u_r = side - rho_half_width(a_r)
        margin = u_r - side / 2
        if min_u_margin is None or margin < min_u_margin:
            min_u_margin = margin
    assert min_u_margin is not None

    # 6. Audit mutant_99_100.json.gz
    mut_gz = (src_dir / "controls/mutant_99_100.json.gz").read_bytes()
    mut_raw = decompress_single_member_gzip(mut_gz)
    mut = strict_json_loads(mut_raw.decode("utf-8"))
    mut_scale = Fraction(99, 100)
    mut_geom_identical = (
        mut["n"] == n
        and parse_exact_rational(mut["L"]) == side
        and parse_exact_rational(mut["B"]) == core_b
        and mut["proof_net"] == proof_net
        and len(mut["rectangles"]) == len(rects)
        and all(
            [parse_exact_rational(c) for c in a["rectangle"]]
            == [parse_exact_rational(c) for c in b["rectangle"]]
            for a, b in zip(mut["rectangles"], rects, strict=True)
        )
    )
    mut_masses_exact = all(
        parse_exact_rational(a["mass"]) == mut_scale * parse_exact_rational(b["mass"])
        for a, b in zip(mut["rectangles"], rects, strict=True)
    )
    mut_total_exact = parse_exact_rational(mut["total_mass"]) == mut_scale * exact_sum_mass

    # 7. Audit verify/directions.jsonl.gz, verify/summary.json, and verify/receipts.tar.gz
    dir_raw = decompress_single_member_gzip(
        (src_dir / "verify/directions.jsonl.gz").read_bytes()
    )
    dir_raw_sha = sha256_bytes(dir_raw)
    dir_lines = dir_raw.decode("utf-8").splitlines()
    dir_rows: list[dict[str, Any]] = []
    summary_tail: dict[str, Any] | None = None
    for line in dir_lines:
        rec = json.loads(line)
        if rec.get("kind") == "sqverify-fast-summary/v1":
            summary_tail = rec
        else:
            dir_rows.append(rec)

    summary_file = json.loads(
        (src_dir / "verify/summary.json").read_text(encoding="utf-8")
    )
    seen_r = sorted(int(r["r"]) for r in dir_rows)
    all_r_covered = seen_r == list(range(n_theta))
    all_verified = all(r.get("verdict") == "verified" for r in dir_rows)
    all_threshold_one = all(r.get("threshold") == "1" for r in dir_rows)
    total_nodes = sum(int(r.get("nodes", 0)) for r in dir_rows)
    total_dir_seconds = sum(float(r.get("seconds", 0.0)) for r in dir_rows)

    rot_rows = [r for r in dir_rows if int(r["r"]) >= 1]
    axis_row = next(r for r in dir_rows if int(r["r"]) == 0)

    tightest = sorted(
        rot_rows, key=lambda r: float(r["min_certified_lower_bound"])
    )[:15]
    hardest = sorted(rot_rows, key=lambda r: int(r["nodes"]), reverse=True)[:15]
    easiest = sorted(rot_rows, key=lambda r: int(r["nodes"]))[:15]

    with tarfile.open(src_dir / "verify/receipts.tar.gz", "r:gz") as tf:
        tar_members = [m for m in tf.getmembers() if m.isfile()]

    wall = time.monotonic() - t0
    decl_mass_str = f"{declared_total_mass.numerator}/{declared_total_mass.denominator}"
    exact_mass_str = f"{exact_sum_mass.numerator}/{exact_sum_mass.denominator}"
    mass_slack = n - exact_sum_mass
    mass_slack_str = f"{mass_slack.numerator}/{mass_slack.denominator}"
    return {
        "schema": "r1112-premises/v1",
        "elapsed_seconds": round(wall, 3),
        "custody": {
            "sha256sums_count": len(sha_results),
            "sha256sums_all_ok": sha_all_ok,
            "total_tracked_bytes": total_repo_bytes,
            "candidate_gz_bytes": len(cand_gz),
            "candidate_gz_sha256": cand_gz_sha,
            "candidate_raw_bytes": len(cand_raw),
            "candidate_raw_sha256": cand_raw_sha,
            "candidate_single_gzip_member": True,
            "source_gz_sha256": src_cand_gz_sha,
            "source_raw_sha256": src_cand_raw_sha,
            "reference_t232": ref_t232_match,
            "files": sha_results,
        },
        "certificate": {
            "n": n,
            "L": f"{side.numerator}/{side.denominator}",
            "L_decimal": float(side),
            "B": f"{core_b.numerator}/{core_b.denominator}",
            "B_decimal": float(core_b),
            "step_D": f"{step_d.numerator}/{step_d.denominator}",
            "last": last_idx,
            "angle_count": n_theta,
            "points_count": len(points),
            "segments_count": len(segments),
            "orbit_rectangles": len(rects),
            "expanded_rectangles": len(merged_density),
            "orbit_size_histogram": {str(k): v for k, v in sorted(orbit_sizes.items())},
            "declared_total_mass": decl_mass_str,
            "exact_sum_mass": exact_mass_str,
            "expanded_mass_matches": expanded_mass == exact_sum_mass,
            "declared_mass_matches": declared_total_mass == exact_sum_mass,
            "mass_lt_n": exact_sum_mass < n,
            "mass_slack": mass_slack_str,
            "d4_invariant": d4_invariant,
            "all_domains_nonempty": min_u_margin > 0,
            "min_domain_halfwidth_float": float(min_u_margin),
        },
        "lemma_n0": lemma_n0,
        "dilation_from_t232": {
            "n_old": n_old,
            "L_old": f"{side_old.numerator}/{side_old.denominator}",
            "B_old": f"{core_b_old.numerator}/{core_b_old.denominator}",
            "D_old": f"{step_d_old.numerator}/{step_d_old.denominator}",
            "last_old": last_idx_old,
            "total_mass_old": f"{mass_old.numerator}/{mass_old.denominator}",
            "lambda_exact": f"{lam.numerator}/{lam.denominator}",
            "lambda_decimal": float(lam),
            "all_coordinates_exact_lambda": dilation_coords_exact,
            "all_masses_exact_unchanged": dilation_masses_exact,
            "B_dilated_exact": f"{b_dilated.numerator}/{b_dilated.denominator}",
            "B_dilated_decimal": float(b_dilated),
            "B_gt_B_dilated": core_b > b_dilated,
            "B_excess_exact": f"{b_excess.numerator}/{b_excess.denominator}",
            "B_excess_float": float(b_excess),
            "B_rel_excess_float": float(b_rel_excess),
            "no_shrink_ceiling_lambda": f"{lam_ceiling.numerator}/{lam_ceiling.denominator}",
            "no_shrink_ceiling_L": f"{side_ceiling.numerator}/{side_ceiling.denominator}",
            "no_shrink_ceiling_L_float": float(side_ceiling),
            "coincident_net_directions": coincident_directions,
        },
        "mutant_99_100": {
            "gz_sha256": sha256_bytes(mut_gz),
            "geometry_identical": mut_geom_identical,
            "masses_exact_99_100": mut_masses_exact,
            "total_mass_exact_99_100": mut_total_exact,
        },
        "source_receipts_audit": {
            "directions_raw_sha256": dir_raw_sha,
            "direction_rows": len(dir_rows),
            "all_indices_0_to_5924": all_r_covered,
            "all_verified": all_verified,
            "all_threshold_one": all_threshold_one,
            "summary_tail_matches_summary_json": summary_tail == summary_file,
            "total_nodes": total_nodes,
            "summary_nodes_matches": total_nodes == int(summary_file["nodes"]),
            "total_direction_seconds": round(total_dir_seconds, 3),
            "summary_seconds_matches": math.isclose(
                total_dir_seconds, float(summary_file["direction_seconds"]), rel_tol=1e-9
            ),
            "mean_nodes_rotated": round(total_nodes / len(rot_rows), 1),
            "mean_seconds_rotated": round(
                (total_dir_seconds - float(axis_row["seconds"])) / len(rot_rows), 4
            ),
            "receipts_tar_file_count": len(tar_members),
            "axis_row": axis_row,
            "tightest_15": [
                {
                    "r": r["r"],
                    "min_certified_lower_bound": r["min_certified_lower_bound"],
                    "nodes": r["nodes"],
                    "seconds": r["seconds"],
                    "least_bound_box": r["least_bound_box"],
                }
                for r in tightest
            ],
            "hardest_15": [
                {
                    "r": r["r"],
                    "nodes": r["nodes"],
                    "seconds": r["seconds"],
                    "min_certified_lower_bound": r["min_certified_lower_bound"],
                }
                for r in hardest
            ],
            "easiest_15": [
                {
                    "r": r["r"],
                    "nodes": r["nodes"],
                    "seconds": r["seconds"],
                    "min_certified_lower_bound": r["min_certified_lower_bound"],
                }
                for r in easiest
            ],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src_dir", type=Path, help="Cloned wlo2/s31-lower-bound-5978 dir")
    parser.add_argument("out_json", type=Path, help="Output JSON receipt path")
    parser.add_argument(
        "--ref-t232",
        type=Path,
        default=None,
        help="Optional local T-232 candidate.json.gz to verify byte equality",
    )
    args = parser.parse_args()
    result = audit_premises(args.src_dir, args.ref_t232)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(
        json.dumps(result, indent=2, sort_keys=False) + "\n", encoding="utf-8"
    )
    c = result["certificate"]
    d = result["dilation_from_t232"]
    n0 = result["lemma_n0"]
    sr = result["source_receipts_audit"]
    n0_keys = (
        "a_step_pos_and_count_cap",
        "b_linear_shrink_lt_1",
        "c_endpoint_poly_gt_0",
        "d_t_max_le_half",
        "e_tangent_shrink_lt_1",
    )
    dil_ok = d["all_coordinates_exact_lambda"] and d["all_masses_exact_unchanged"]
    n0_ok = all(n0[k] for k in n0_keys)
    rec_ok = sr["all_indices_0_to_5924"] and sr["all_verified"]
    sys.stdout.write(
        f"PREMISES_OK sha256sums={result['custody']['sha256sums_all_ok']} "
        f"orbits={c['orbit_rectangles']} expanded={c['expanded_rectangles']} "
        f"mass={c['exact_sum_mass']} d4={c['d4_invariant']} "
        f"dilation_exact={dil_ok} N0={n0_ok} receipts={rec_ok} "
        f"wall={result['elapsed_seconds']}s\n"
    )


if __name__ == "__main__":
    main()
