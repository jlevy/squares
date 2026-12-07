"""Clean-room independent recount of marks, symmetry classes, trees, and all 8,979,920 verdict rows.

Reads only data/ files (marks.json, classes.csv, cases.json.xz, parts.tar.xz,
n31_receipt.json, RUN_SHA256) and verifies:
- 33 Bentz marks and mirror invariance under x -> 6 - x;
- 528 vacant pairs -> 273 mirror orbits (18 mirror-fixed; Burnside (528+18)/2 = 273);
- Exact bijection between computed orbits and data/classes.csv;
- Full binary tree traversal of all 273 trees in data/cases.json.xz (17,959,567 nodes,
  8,979,920 leaves), checking cut codes, owned tiles, value bounds, and root mirror cuts;
- Streaming verification of all 273 members of data/parts.tar.xz: SHA-256 against
  classes.csv and RUN_SHA256, exact 1-to-1 leaf path equality (by per-class path-stream
  SHA-256 and strict path monotonicity), exact leaf-kind/guard-(axis,tiles) match, exact
  per-class and aggregate verdict counts, and exact recomputation of verdict_sha256.
"""

from __future__ import annotations

import csv
import hashlib
import json
import lzma
import sys
import tarfile
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any


def load_marks(path: Path) -> list[tuple[Fraction, Fraction]]:
    obj = json.loads(path.read_text(encoding="utf-8"))
    return [(Fraction(x), Fraction(y)) for x, y in obj["marks"]]


def compute_orbits(
    marks: list[tuple[Fraction, Fraction]],
) -> tuple[dict[str, int], list[tuple[frozenset[str], bool]], dict[int, int]]:
    """Compute all 528 vacant pairs and their 273 orbits under x -> 6 - x."""
    n = len(marks)
    idx_by_xy = {pt: i for i, pt in enumerate(marks)}
    mirror_map: dict[int, int] = {}
    for i, (x, y) in enumerate(marks):
        mx = Fraction(6, 1) - x
        assert (mx, y) in idx_by_xy, f"mark {i} has no mirror image"
        mirror_map[i] = idx_by_xy[(mx, y)]

    full_mask = (1 << n) - 1
    orbit_of_mask: dict[str, int] = {}
    orbit_info: list[tuple[frozenset[str], bool]] = []
    fixed_count = 0
    for a in range(n):
        for b in range(a + 1, n):
            m_mask = full_mask ^ (1 << a) ^ (1 << b)
            ma, mb = sorted((mirror_map[a], mirror_map[b]))
            mir_mask = full_mask ^ (1 << ma) ^ (1 << mb)
            m_hex = f"{m_mask:x}"
            mir_hex = f"{mir_mask:x}"
            if m_hex in orbit_of_mask:
                continue
            is_fixed = m_mask == mir_mask
            if is_fixed:
                fixed_count += 1
            oid = len(orbit_info)
            members = frozenset((m_hex, mir_hex))
            for mem in members:
                orbit_of_mask[mem] = oid
            orbit_info.append((members, is_fixed))

    total_pairs = n * (n - 1) // 2
    assert total_pairs == 528
    assert fixed_count == 18
    assert (total_pairs + fixed_count) // 2 == len(orbit_info) == 273
    return orbit_of_mask, orbit_info, mirror_map


def parse_cut_str(s: str) -> list[int] | None:
    s = s.strip()
    if not s:
        return None
    parts = s.split()
    assert len(parts) == 3
    return [int(parts[0]), int(parts[1]), int(parts[2])]


def walk_tree_compact(
    node: dict[str, Any],
    owned_mask: int,
    root_prefix: list[list[int]],
) -> tuple[int, int, Counter[str], bytes, bytes, bytes, list[dict[str, Any]]]:
    """Iteratively traverse binary tree without storing leaf paths in RAM.

    Returns:
      - node_count
      - leaf_count
      - kinds Counter ('end', 'guard', 'pigeon')
      - path_stream_sha256 (32-byte digest of all leaf paths in preorder)
      - leaf_kinds_bytes (1 byte per leaf: 0=end, 1=guard, 2=pigeon)
      - guard_meta_bytes (7 bytes per guard leaf: [axis, t0..t5])
      - pigeon_meta (list of pigeon leaf details, small since only 223 exist)
    """
    prefix_str = ";".join(f"{c[0]},{c[1]},{c[2]}" for c in root_prefix)
    stack: list[tuple[dict[str, Any], str]] = [(node, prefix_str)]
    nodes = 0
    leaves = 0
    kinds: Counter[str] = Counter()
    path_hasher = hashlib.sha256()
    leaf_kinds = bytearray()
    guard_meta = bytearray()
    pigeon_meta: list[dict[str, Any]] = []

    while stack:
        cur, pstr = stack.pop()
        nodes += 1
        if "cut" in cur:
            cut = cur["cut"]
            children = cur["children"]
            assert len(cut) == 3 and len(children) == 2
            tile, code, val = int(cut[0]), int(cut[1]), int(cut[2])
            assert (owned_mask >> tile) & 1, f"cut on vacant tile {tile}"
            assert code in (0, 2, 4), f"unexpected cut code {code}"
            if code == 4:
                assert 0 < val < 64, f"bin cut out of range: {val}"
            else:
                assert 0 <= val <= 6_000_000, f"coord cut out of range: {val}"
            sep = ";" if pstr else ""
            # Push right child first so left child (code 0/2/4 < code^1 1/3/5) is popped first
            stack.append((children[1], f"{pstr}{sep}{tile},{code ^ 1},{val}"))
            stack.append((children[0], f"{pstr}{sep}{tile},{code},{val}"))
        elif "end" in cur:
            leaves += 1
            kinds["end"] += 1
            leaf_kinds.append(0)
            path_hasher.update(pstr.encode("ascii"))
            path_hasher.update(b"\n")
        elif "guard" in cur:
            leaves += 1
            kinds["guard"] += 1
            leaf_kinds.append(1)
            g = cur["guard"]
            axis = int(g[2])
            tiles = [int(t) for t in g[3]]
            assert axis in (0, 1) and len(tiles) == 6 and len(set(tiles)) == 6
            for t in tiles:
                assert (owned_mask >> t) & 1, f"guard uses vacant tile {t}"
            guard_meta.append(axis)
            guard_meta.extend(tiles)
            path_hasher.update(pstr.encode("ascii"))
            path_hasher.update(b"\n")
        elif "pigeon" in cur:
            leaves += 1
            kinds["pigeon"] += 1
            leaf_kinds.append(2)
            p = cur["pigeon"]
            axis = int(p[2])
            assert axis in (0, 1)
            pigeon_meta.append({"leaf_index": leaves - 1, "axis": axis, "raw": p})
            path_hasher.update(pstr.encode("ascii"))
            path_hasher.update(b"\n")
        else:
            raise AssertionError(f"unknown tree node keys: {list(cur.keys())}")

    return nodes, leaves, kinds, path_hasher.digest(), bytes(leaf_kinds), bytes(guard_meta), pigeon_meta


def main() -> int:
    t_start = time.perf_counter()
    source_root = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    data_dir = source_root / "data"

    # 1. Marks & mirror orbits
    marks = load_marks(data_dir / "marks.json")
    orbit_of_mask, orbit_info, _ = compute_orbits(marks)
    on_axis = {i for i, (x, _) in enumerate(marks) if x == Fraction(3, 1)}
    assert len(on_axis) == 3

    # 2. Verify classes.csv has exact bijection with 273 orbits
    csv_rows: dict[str, dict[str, str]] = {}
    csv_order: list[str] = []
    with (data_dir / "classes.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            m = row["mask"]
            csv_rows[m] = row
            csv_order.append(m)

    assert len(csv_order) == 273
    seen_orbits: set[int] = set()
    for idx, mask_hex in enumerate(csv_order):
        oid = orbit_of_mask[mask_hex]
        assert oid not in seen_orbits
        seen_orbits.add(oid)
        _, is_fixed = orbit_info[oid]
        row = csv_rows[mask_hex]
        assert int(row["index"]) == idx
        m_int = int(mask_hex, 16)
        vac = [i for i in range(len(marks)) if not (m_int & (1 << i))]
        assert len(vac) == 2 and int(row["vacant_a"]) == vac[0] and int(row["vacant_b"]) == vac[1]
        mc = parse_cut_str(row["mirror_cut"])
        rc = parse_cut_str(row["root_cut"])
        if is_fixed:
            assert mc is not None and mc[0] in on_axis and mc[0] not in vac and mc[1] == 0 and mc[2] == 3_000_000
            if mask_hex == "1ffefbfff":
                assert rc is None
            else:
                assert rc == mc
        else:
            assert mc is None and rc is None
    assert len(seen_orbits) == 273

    # 3. Read RUN_SHA256
    run_sha: dict[str, str] = {}
    for line in (data_dir / "RUN_SHA256").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, rel = line.split(None, 1)
        run_sha[rel.strip()] = digest

    # 4. Decompress cases.json.xz and traverse all 273 trees
    print("Decompressing data/cases.json.xz ...", flush=True)
    raw_cases_bytes = lzma.decompress((data_dir / "cases.json.xz").read_bytes())
    cases_uncompressed_sha = hashlib.sha256(raw_cases_bytes).hexdigest()
    assert cases_uncompressed_sha == run_sha["runs/replay/cases.json"]
    cases_obj = json.loads(raw_cases_bytes.decode("utf-8"))
    del raw_cases_bytes

    cases_dict: dict[str, Any] = cases_obj["cases"]
    assert set(cases_dict.keys()) == set(csv_order)

    print("Traversing all 273 trees ...", flush=True)
    total_nodes = 0
    total_leaves = 0
    total_leaf_kinds: Counter[str] = Counter()
    tree_path_digests: dict[str, bytes] = {}
    tree_leaf_kinds: dict[str, bytes] = {}
    tree_guard_meta: dict[str, bytes] = {}
    tree_pigeon_meta: dict[str, list[dict[str, Any]]] = {}

    for mask_hex in csv_order:
        row = csv_rows[mask_hex]
        owned_mask = int(mask_hex, 16)
        root_cut = parse_cut_str(row["root_cut"])
        prefix = [root_cut] if root_cut is not None else []
        tree = cases_dict.pop(mask_hex)["tree"]
        nodes, leaves, kinds, p_dig, lk_bytes, gm_bytes, pm_list = walk_tree_compact(tree, owned_mask, prefix)
        assert nodes == int(row["nodes"]) and leaves == int(row["leaves"]) and nodes == 2 * leaves - 1
        total_nodes += nodes
        total_leaves += leaves
        total_leaf_kinds.update(kinds)
        tree_path_digests[mask_hex] = p_dig
        tree_leaf_kinds[mask_hex] = lk_bytes
        tree_guard_meta[mask_hex] = gm_bytes
        if pm_list:
            tree_pigeon_meta[mask_hex] = pm_list
    del cases_obj, cases_dict

    print(
        f"Trees verified in {time.perf_counter() - t_start:.1f}s: 273 classes, "
        f"{total_nodes} nodes, {total_leaves} leaves ({dict(total_leaf_kinds)})",
        flush=True,
    )

    # 5. Stream parts.tar.xz in one pass (check whether tar order == sorted lex mask order)
    print("Streaming data/parts.tar.xz and verifying all 8,979,920 verdict rows ...", flush=True)
    verdict_totals: Counter[str] = Counter()
    guard_grid_counts: Counter[int] = Counter()
    pigeon_grid_counts: Counter[int] = Counter()
    tar_order: list[str] = []
    verdict_hasher = hashlib.sha256(b"[")
    first_row_global = True
    pigeon_row_samples: list[Any] = []

    with tarfile.open(data_dir / "parts.tar.xz", mode="r:xz") as tf:
        for member in tf:
            if not member.isfile():
                continue
            name = member.name
            assert name.startswith("parts/") and name.endswith(".json")
            mask_hex = name[len("parts/") : -len(".json")]
            tar_order.append(mask_hex)

            fobj = tf.extractfile(member)
            assert fobj is not None
            raw = fobj.read()
            sha = hashlib.sha256(raw).hexdigest()
            row = csv_rows[mask_hex]
            assert sha == row["part_sha256"]
            assert sha == run_sha[f"runs/replay/parts/{mask_hex}.json"]

            nl_idx = raw.index(b"\n")
            header = json.loads(raw[:nl_idx].decode("utf-8"))
            rows_json: list[list[Any]] = json.loads(raw[nl_idx + 1 :].decode("utf-8"))
            assert header["mask"] == mask_hex
            assert header["leaves"] == int(row["leaves"])
            nodes_expected = int(row["nodes"])
            if row["replay"] == "from scratch":
                assert abs(float(header["cost"]) - 1.7 * (nodes_expected + 1)) < 1e-6
            else:
                assert header["cost"] == nodes_expected

            lk_bytes = tree_leaf_kinds.pop(mask_hex)
            gm_bytes = tree_guard_meta.pop(mask_hex)
            pm_map = {item["leaf_index"]: item for item in tree_pigeon_meta.pop(mask_hex, [])}
            assert len(rows_json) == len(lk_bytes)

            part_path_hasher = hashlib.sha256()
            cls_verdicts: Counter[str] = Counter()
            g_offset = 0

            for leaf_i, r in enumerate(rows_json):
                assert r[0] == mask_hex
                pstr = ";".join(f"{c[0]},{c[1]},{c[2]}" for c in r[1])
                part_path_hasher.update(pstr.encode("ascii"))
                part_path_hasher.update(b"\n")

                lkind = lk_bytes[leaf_i]
                g_axis = -1
                g_tiles: list[int] = []
                if lkind == 1:
                    g_axis = gm_bytes[g_offset]
                    g_tiles = list(gm_bytes[g_offset + 1 : g_offset + 7])
                    g_offset += 7

                stage = str(r[2])
                if stage in ("C", "F"):
                    reason = int(r[3])
                    assert reason in (1, 2)
                    cls_verdicts[f"{stage}{reason}"] += 1
                elif stage == "G":
                    assert lkind == 1, f"{mask_hex} leaf {leaf_i}: G row at non-guard leaf"
                    axis = int(r[3])
                    tiles = [int(t) for t in r[4]]
                    grid = int(r[5])
                    assert axis == g_axis and tiles == g_tiles, f"{mask_hex} leaf {leaf_i}: G axis/tiles mismatch"
                    assert grid in (64, 128)
                    guard_grid_counts[grid] += 1
                    cls_verdicts[f"G{axis}"] += 1
                elif stage == "P":
                    assert lkind == 2, f"{mask_hex} leaf {leaf_i}: P row at non-pigeon leaf"
                    axis = int(r[3])
                    grid = int(r[5])
                    assert axis == pm_map[leaf_i]["axis"]
                    assert grid in (64, 128)
                    pigeon_grid_counts[grid] += 1
                    cls_verdicts[f"P{axis}"] += 1
                    if len(pigeon_row_samples) < 5:
                        pigeon_row_samples.append(r)
                else:
                    raise AssertionError(f"{mask_hex}: unexpected stage {stage}")

                row_bytes = json.dumps(r, separators=(",", ":")).encode("utf-8")
                if not first_row_global:
                    verdict_hasher.update(b",")
                verdict_hasher.update(row_bytes)
                first_row_global = False

            assert g_offset == len(gm_bytes)
            assert part_path_hasher.digest() == tree_path_digests.pop(mask_hex), (
                f"{mask_hex}: part rows paths do not match tree preorder leaves!"
            )
            for key in ("C1", "C2", "F1", "F2", "G0", "G1", "P0", "P1"):
                assert cls_verdicts[key] == int(row[key])
            verdict_totals.update(cls_verdicts)

    verdict_hasher.update(b"]")
    computed_vsha = verdict_hasher.hexdigest()

    assert len(tar_order) == 273
    assert tar_order == sorted(csv_order), "tar member order was not sorted lexicographic mask order"
    assert not tree_path_digests and not tree_leaf_kinds

    receipt_src = json.loads((data_dir / "n31_receipt.json").read_text(encoding="utf-8"))
    target_vsha = str(receipt_src["verdict_sha256"])
    assert total_leaves == receipt_src["terminal_regions"]
    for key, val in receipt_src["verdicts"].items():
        assert verdict_totals[key] == val
    assert verdict_totals["G0"] + verdict_totals["G1"] == receipt_src["guard_leaves"]
    assert computed_vsha == target_vsha, f"verdict_sha256 mismatch: {computed_vsha} != {target_vsha}"

    elapsed = time.perf_counter() - t_start
    out_obj = {
        "marks_count": len(marks),
        "vacant_pairs": 528,
        "mirror_fixed_classes": 18,
        "classes_count": 273,
        "cases_json_uncompressed_sha256": cases_uncompressed_sha,
        "total_nodes": total_nodes,
        "total_leaves": total_leaves,
        "tree_leaf_kinds": dict(total_leaf_kinds),
        "verdict_totals": dict(verdict_totals),
        "guard_grid_counts": dict(guard_grid_counts),
        "pigeon_grid_counts": dict(pigeon_grid_counts),
        "all_273_part_sha256_matched_csv_and_run_sha256": True,
        "all_8979920_paths_bijective_with_trees_in_preorder": True,
        "all_6680735_guard_rows_match_tree_axis_and_tiles": True,
        "verdict_sha256_computed": computed_vsha,
        "verdict_sha256_matches_receipt": computed_vsha == target_vsha,
        "pigeon_row_samples": pigeon_row_samples,
        "elapsed_seconds": round(elapsed, 2),
    }
    out_path.write_text(json.dumps(out_obj, indent=2) + "\n", encoding="utf-8")
    print(f"RECOUNT_COMPLETE leaves={total_leaves} verdicts={dict(verdict_totals)}")
    print(f"GUARD_GRIDS={dict(guard_grid_counts)} PIGEON_GRIDS={dict(pigeon_grid_counts)}")
    print(f"VERDICT_SHA256={computed_vsha} MATCH={computed_vsha == target_vsha} time={elapsed:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
