"""Stage 4 audit of issue #1131 source custody, hashes, and 574-leaf cover."""

from __future__ import annotations

import csv
import hashlib
import json
import sys
import zipfile
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, pairwise, product
from pathlib import Path
from typing import Any

SOURCE_DIR = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/zeng-1131")
OUT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1131/"
    "packing/resources/web/zeng-n18-1131-review-2026-12-06/out/inventory-and-cover.json"
)

EDGES = tuple(
    map(
        Fraction,
        (
            "0",
            ".04",
            ".08",
            ".12",
            ".16",
            ".20",
            ".24",
            ".28",
            ".32",
            ".36",
            ".39",
            ".41422",
        ),
    )
)
GROUPS = tuple(
    tuple(range(i, min(i + 4, 2 * (len(EDGES) - 1))))
    for i in range(0, 2 * (len(EDGES) - 1), 4)
)
NUM_POSES = 2 * (len(EDGES) - 1)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def lanes(short: int) -> tuple[tuple[int, int], ...]:
    full = [i for i in range(4) if i != short]
    ends = [-1, *full, 4]
    return tuple((a, b) for a, b in pairwise(ends) if (a, b) not in ((-1, 0), (3, 4)))


def cell_kind(hole: tuple[int, int], cell: tuple[tuple[int, int], tuple[int, int]]) -> str:
    x, y = cell
    sx = x[0] < hole[0] < x[1]
    sy = y[0] < hole[1] < y[1]
    if sy:
        return "X" if sx else "R"
    return "C" if sx else "O"


def transpose_cells(
    cells: tuple[tuple[tuple[int, int], tuple[int, int]], ...],
) -> tuple[tuple[tuple[int, int], tuple[int, int]], ...]:
    return tuple(sorted((y, x) for x, y in cells))


def canonical_rep(
    hole: tuple[int, int],
    cells: tuple[tuple[tuple[int, int], tuple[int, int]], ...],
) -> tuple[tuple[tuple[int, int], tuple[int, int]], ...]:
    if hole[0] == hole[1]:
        return min(cells, transpose_cells(cells))
    return cells


def unpack_job(
    row: dict[str, Any],
) -> tuple[tuple[int, int], tuple[tuple[tuple[int, int], tuple[int, int]], ...]]:
    hole = (int(row["hole"][0]), int(row["hole"][1]))
    cells = tuple(
        ((int(c[0][0]), int(c[0][1])), (int(c[1][0]), int(c[1][1]))) for c in row["cells"]
    )
    return hole, cells


def audit_hashes() -> dict[str, Any]:
    repo_files = sorted(
        p for p in SOURCE_DIR.iterdir() if p.is_file() and p.name != ".DS_Store"
    )
    file_inventory = {
        p.name: {"size": p.stat().st_size, "sha256": sha256_file(p)} for p in repo_files
    }

    sha_entries: dict[str, str] = {}
    for line in (SOURCE_DIR / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        sha_entries[name.strip()] = digest.strip()

    sha_mismatches = [
        name
        for name, expected in sha_entries.items()
        if file_inventory.get(name, {}).get("sha256") != expected
    ]

    zip_path = SOURCE_DIR / "n18-15flat-complete-replay.zip"
    zip_mismatches: list[str] = []
    zip_names: list[str] = []
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            zip_names.append(info.filename)
            zhash = sha256_bytes(zf.read(info.filename))
            rhash = file_inventory.get(info.filename, {}).get("sha256")
            if zhash != rhash:
                zip_mismatches.append(info.filename)

    licence_files = [
        p.name
        for p in repo_files
        if any(tok in p.name.lower() for tok in ("licen", "copying", "notice"))
    ]

    return {
        "file_count": len(repo_files),
        "files": file_inventory,
        "sha256sums_count": len(sha_entries),
        "sha256sums_mismatches": sha_mismatches,
        "files_not_in_sha256sums": sorted(set(file_inventory) - set(sha_entries)),
        "zip_member_count": len(zip_names),
        "zip_mismatches_vs_repo": zip_mismatches,
        "licence_files": licence_files,
    }


def audit_census_and_cover() -> dict[str, Any]:
    def axis_lanes(h: int) -> list[tuple[int, int]]:
        return [(h - 1, h + 1)] + [(i, i + 1) for i in range(3) if h not in (i, i + 1)]

    def flip_lane(v: tuple[int, int]) -> tuple[int, int]:
        return (3 - v[1], 3 - v[0])

    raw_count = 0
    reduced_241: set[
        tuple[tuple[int, int], tuple[tuple[tuple[int, int], tuple[int, int]], ...]]
    ] = set()
    reduced_161: set[
        tuple[tuple[int, int], tuple[tuple[tuple[int, int], tuple[int, int]], ...]]
    ] = set()

    for hx, hy in product(range(4), repeat=2):
        cells_all = list(product(axis_lanes(hx), axis_lanes(hy)))
        for triple in product(cells_all, repeat=3):
            raw_count += 1
            h = (min(hx, 3 - hx), min(hy, 3 - hy))
            ts = tuple(
                (flip_lane(a) if hx > 1 else a, flip_lane(b) if hy > 1 else b)
                for a, b in triple
            )
            if h[0] > h[1]:
                h = (h[1], h[0])
                ts = tuple((b, a) for a, b in ts)
            ts_sorted = tuple(sorted(ts))
            reduced_241.add((h, ts_sorted))
            reduced_161.add((h, canonical_rep(h, ts_sorted)))

    holes = ((0, 0), (0, 1), (1, 1))
    direct_241 = [
        (h, triple)
        for h in holes
        for triple in combinations_with_replacement(list(product(lanes(h[0]), lanes(h[1]))), 3)
    ]
    direct_161 = sorted({(h, canonical_rep(h, t)) for h, t in direct_241})

    assert raw_count == 4900
    assert set(direct_241) == reduced_241
    assert len(direct_241) == 241
    assert set(direct_161) == reduced_161
    assert len(direct_161) == 161

    def load_stage(name: str, key_field: str | None = None) -> dict[Any, str]:
        out: dict[Any, str] = {}
        stage_text = (SOURCE_DIR / f"n18_fifteen_{name}.jsonl").read_text(encoding="utf-8")
        for line in stage_text.splitlines():
            row = json.loads(line)
            job = unpack_job(row)
            k: Any = (job, tuple(row[key_field])) if key_field else job
            assert k not in out, f"Duplicate key in {name}: {k}"
            out[k] = str(row["status"])
        return out

    first = load_stage("first")
    second = load_stage("second")
    refine = load_stage("refine", "groups")
    pinned = load_stage("pinned", "pair")
    pinned_ord = load_stage("pinned_ordinary", "pair")
    assert set(pinned).isdisjoint(pinned_ord)
    all_pinned = pinned | pinned_ord

    verified_lines = (
        (SOURCE_DIR / "n18_fifteen_verified.jsonl").read_text(encoding="utf-8").splitlines()
    )
    verified_fields: set[str] = set()
    verified_leaves: dict[Any, str] = {}
    for line in verified_lines:
        row = json.loads(line)
        verified_fields.update(row.keys())
        job = unpack_job(row)
        leaf_key = (job, str(row["mode"]), tuple(row["key"]))
        assert leaf_key not in verified_leaves
        verified_leaves[leaf_key] = str(row["status"])

    all_pose_pairs = list(combinations_with_replacement(range(NUM_POSES), 2))
    assert len(all_pose_pairs) == 253

    expected_leaves: list[tuple[Any, str, tuple[int, ...]]] = []
    stage_breakdown: dict[str, list[dict[str, Any]]] = {
        "base": [],
        "strong": [],
        "refined_jobs": [],
    }
    for job in direct_161:
        h, cells = job
        types = "".join(sorted(cell_kind(h, c) for c in cells))
        if first[job] == "INFEASIBLE":
            expected_leaves.append((job, "base", ()))
            stage_breakdown["base"].append({"hole": h, "types": types})
        elif second[job] == "INFEASIBLE":
            expected_leaves.append((job, "strong", ()))
            stage_breakdown["strong"].append({"hole": h, "types": types, "cells": cells})
        else:
            assert [cell_kind(h, c) for c in cells[:2]] == ["X", "X"]
            assert cells[0] == cells[1]
            covered_pairs: list[tuple[int, int]] = []
            n_group = 0
            n_pair = 0
            for gi, gj in combinations_with_replacement(range(len(GROUPS)), 2):
                ps = [(a, b) for a in GROUPS[gi] for b in GROUPS[gj] if a <= b]
                covered_pairs.extend(ps)
                if refine[(job, (gi, gj))] == "INFEASIBLE":
                    expected_leaves.append((job, "group", (gi, gj)))
                    n_group += 1
                else:
                    for p in ps:
                        assert all_pinned[(job, p)] == "INFEASIBLE"
                        expected_leaves.append((job, "pair", p))
                        n_pair += 1
            assert sorted(covered_pairs) == all_pose_pairs
            stage_breakdown["refined_jobs"].append(
                {
                    "hole": h,
                    "types": types,
                    "cells": cells,
                    "all_three_equal": cells[0] == cells[1] == cells[2],
                    "group_leaves": n_group,
                    "pair_leaves": n_pair,
                }
            )

    expected_set = set(expected_leaves)
    assert len(expected_set) == len(expected_leaves) == 574
    assert set(verified_leaves.keys()) == expected_set
    assert all(v == "INFEASIBLE" for v in verified_leaves.values())

    with (SOURCE_DIR / "census.csv").open(encoding="utf-8-sig") as f:
        census_rows = list(csv.reader(f))

    return {
        "raw_labelled_ordered": raw_count,
        "raw_unordered_241": len(direct_241),
        "symmetry_reps_161": len(direct_161),
        "reps_by_hole": dict(Counter(str(h) for h, _ in direct_161)),
        "first_counts": dict(Counter(first.values())),
        "second_counts": dict(Counter(second.values())),
        "refine_counts": dict(Counter(refine.values())),
        "pinned_counts": dict(Counter(pinned.values())),
        "pinned_ordinary_counts": dict(Counter(pinned_ord.values())),
        "verified_total": len(verified_leaves),
        "verified_mode_counts": dict(Counter(mode for _, mode, _ in expected_leaves)),
        "verified_status_counts": dict(Counter(verified_leaves.values())),
        "verified_fields": sorted(verified_fields),
        "verified_has_timings": any(
            k in verified_fields for k in ("time", "seconds", "wall", "cpu", "elapsed")
        ),
        "strong_jobs": stage_breakdown["strong"],
        "refined_jobs": stage_breakdown["refined_jobs"],
        "census_csv_data_rows": len(census_rows) - 1,
        "cover_exact_match": True,
    }


def main() -> None:
    report = {
        "hashes_and_custody": audit_hashes(),
        "census_and_cover": audit_census_and_cover(),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(report["census_and_cover"], indent=2) + "\n")


if __name__ == "__main__":
    main()
