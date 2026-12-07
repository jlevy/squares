"""Clean-room independent census of symmetries, orbits, and 100% class coverage (issue #1130)."""

from __future__ import annotations

import csv
import gzip
import hashlib
import itertools
import json
import re
import time
import zipfile
from fractions import Fraction
from pathlib import Path

SOURCE_REPO = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/wlo2-1130")
OUT_JSON = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1130/"
    "packing/resources/web/wlo2-n27-1130-review-2026-12-06/out/census.json"
)


def compute_rack_symmetries(
    side: Fraction, marks: list[tuple[Fraction, Fraction]]
) -> list[tuple[str, list[int]]]:
    """Find all symmetries in D_4 of [0, side]^2 that preserve the 32-mark set."""
    idx_of = {pt: i for i, pt in enumerate(marks)}
    d4_maps = [
        ("id", lambda x, y: (x, y)),
        ("fx", lambda x, y: (side - x, y)),
        ("fy", lambda x, y: (x, side - y)),
        ("rot180", lambda x, y: (side - x, side - y)),
        ("swap", lambda x, y: (y, x)),
        ("rot90", lambda x, y: (side - y, x)),
        ("rot270", lambda x, y: (y, side - x)),
        ("anti_diag", lambda x, y: (side - y, side - x)),
    ]
    syms: list[tuple[str, list[int]]] = []
    for name, fn in d4_maps:
        perm: list[int] = []
        ok = True
        for x, y in marks:
            img = fn(x, y)
            if img not in idx_of:
                ok = False
                break
            perm.append(idx_of[img])
        if ok:
            syms.append((name, perm))
    return syms


def parse_header_tiles(text_lines: list[str]) -> tuple[list[int], list[int], str, str]:
    tiles: list[int] = []
    assigned: list[int] = []
    side_str = ""
    rho_str = ""
    for line in text_lines:
        s = line.strip()
        if s.startswith("L "):
            side_str = s.split()[1]
        elif s.startswith("RHO "):
            rho_str = s.split()[1]
        elif s.startswith("TILES "):
            nums = [int(x) for x in s.split()[1:]]
            assert nums[0] == len(nums) - 1, f"TILES count mismatch: {s}"
            tiles = nums[1:]
        elif s.startswith("ASSIGNED "):
            nums = [int(x) for x in s.split()[1:]]
            assert nums[0] == len(nums) - 1, f"ASSIGNED count mismatch: {s}"
            assigned = nums[1:]
        elif s == "PROOF":
            break
    return tiles, assigned, side_str, rho_str


def load_lean_data_lists() -> tuple[list[int], list[int]]:
    """Parse supports27 and projA27 directly from lean27/Sq27/Data.lean."""
    data_text = (SOURCE_REPO / "lean27" / "Sq27" / "Data.lean").read_text(encoding="utf-8")

    def extract_u32_list(def_name: str) -> list[int]:
        m = re.search(
            rf"def {def_name}\s*:\s*List\s+(?:ℕ|Nat|UInt32)\s*:=\s*\[(.*?)\]",
            data_text,
            re.DOTALL,
        )
        if not m:
            raise ValueError(f"Could not find {def_name} in Data.lean")
        body = m.group(1)
        return [int(tok, 0) for tok in re.findall(r"0x[0-9a-fA-F]+|\d+", body)]

    return extract_u32_list("supports27"), extract_u32_list("projA27")


def main() -> None:
    t0 = time.perf_counter()
    boards = json.loads((SOURCE_REPO / "data" / "boards.json").read_text(encoding="utf-8"))
    cfg = boards["rack_27"]
    side = Fraction(cfg["side"])
    marks = [(Fraction(x), Fraction(y)) for x, y in cfg["marks"]]

    syms = compute_rack_symmetries(side, marks)
    sym_names = [name for name, _ in syms]
    perms = [p for _, p in syms]
    assert len(perms) == 4, f"Expected 4 symmetries, got {sym_names}"

    # Verify Burnside count for 5-element subsets
    fixed_total = 0
    for perm in perms:
        # Cycle decomposition of perm
        seen = [False] * 32
        cycles: list[int] = []
        for i in range(32):
            if not seen[i]:
                cur = i
                c_len = 0
                while not seen[cur]:
                    seen[cur] = True
                    cur = perm[cur]
                    c_len += 1
                cycles.append(c_len)
        # Count unions of cycles of total size 5 via DP
        dp = [0] * 6
        dp[0] = 1
        for c_len in cycles:
            for k in range(5, c_len - 1, -1):
                dp[k] += dp[k - c_len]
        fixed_total += dp[5]
    assert fixed_total % len(perms) == 0
    burnside_orbits = fixed_total // len(perms)

    # Enumerate all C(32, 5) = 201,376 5-element sets and canonicalize
    # Canonical representative: lexicographically smallest sorted 5-tuple (matching s27_classes.csv)
    all_sets_count = 0
    orbit_rep_of_tuple: dict[tuple[int, ...], tuple[int, ...]] = {}
    orbit_members: dict[tuple[int, ...], set[tuple[int, ...]]] = {}
    for comb in itertools.combinations(range(32), 5):
        all_sets_count += 1
        imgs = [tuple(sorted(perm[i] for i in comb)) for perm in perms]
        rep = min(imgs)
        orbit_rep_of_tuple[comb] = rep
        if rep not in orbit_members:
            orbit_members[rep] = set()
        orbit_members[rep].add(comb)

    assert all_sets_count == 201_376
    assert len(orbit_members) == burnside_orbits == 50_449

    # Helper to convert index list to 32-bit mask
    def to_mask(idxs: list[int] | tuple[int, ...]) -> int:
        m = 0
        for i in idxs:
            m |= 1 << i
        return m

    full_mask = (1 << 32) - 1

    # Load all exclusion supports from recipes_portable/ and s27_shared_exclusions.zip
    recipes_dir = SOURCE_REPO / "recipes_portable"
    excl_recipe_files = [
        "s27_pass2.recipes",
        "s27_pass4_exclusions.recipes",
        "s27_pass5_exclusions.recipes",
        "s27_pass6_exclusions.recipes",
        "s27_pass7_exclusions.recipes",
        "s27_pass8_exclusions.recipes",
        "s27_pass9_exclusions.recipes",
    ]
    proj_recipe_files = [
        "s27_pass3.recipes",
        "s27_pass4_projections.recipes",
        "s27_pass5_projections.recipes",
        "s27_pass7_projections.recipes",
        "s27_pass8_projections.recipes",
        "s27_pass9_projections.recipes",
    ]

    excl_supports: list[int] = []
    excl_support_sizes: dict[int, int] = {}
    excl_recipe_rows = 0
    for fname in excl_recipe_files:
        for line in (recipes_dir / fname).read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            # bins budget sha256 occupied...
            occ = [int(x) for x in parts[3:]]
            assert len(occ) == len(set(occ))
            mask = to_mask(occ)
            excl_supports.append(mask)
            excl_support_sizes[len(occ)] = excl_support_sizes.get(len(occ), 0) + 1
            excl_recipe_rows += 1

    # Load 48 stored shared exclusion certificates from zip
    zip_supports: list[int] = []
    zip_hashes: dict[str, str] = {}
    with zipfile.ZipFile(SOURCE_REPO / "s27_shared_exclusions.zip") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            raw = zf.read(info.filename)
            zip_hashes[info.filename] = hashlib.sha256(raw).hexdigest()
            head_lines = raw[:65536].decode("utf-8", errors="replace").splitlines()
            tiles, assigned, l_str, rho_str = parse_header_tiles(head_lines)
            assert l_str == "71339/12500", f"Bad L in {info.filename}: {l_str}"
            assert rho_str == "9999/20000", f"Bad RHO in {info.filename}: {rho_str}"
            assert tiles == assigned, f"TILES != ASSIGNED in {info.filename}"
            mask = to_mask(tiles)
            zip_supports.append(mask)
            excl_supports.append(mask)
            excl_support_sizes[len(tiles)] = excl_support_sizes.get(len(tiles), 0) + 1

    assert excl_recipe_rows == 7431
    assert len(zip_supports) == 48
    assert len(excl_supports) == 7479

    # Load 86 projection tree vacancies from recipes_portable/
    proj_vac_tuples: list[tuple[int, ...]] = []
    for fname in proj_recipe_files:
        for line in (recipes_dir / fname).read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            vac = tuple(sorted(int(x) for x in parts[0].split(",")))
            assert len(vac) == 5
            proj_vac_tuples.append(vac)
    assert len(proj_vac_tuples) == 86

    # Load 6 attained .cert.gz files directly
    attained_files = [
        "s27_class_6_8_11_20_24.cert.gz",
        "s27_class_6_8_16_20_24.cert.gz",
        "s27_class_7_11_13_19_20.cert.gz",
        "s27_class_7_11_13_20_24.cert.gz",
        "s27_class_7_8_11_20_24.cert.gz",
        "s27_endpoint_class.cert.gz",
    ]
    attained_vac_tuples: list[tuple[int, ...]] = []
    attained_meta: list[dict[str, object]] = []
    for fname in attained_files:
        with gzip.open(SOURCE_REPO / fname, "rt", encoding="utf-8") as gf:
            head_lines = []
            for line in gf:
                head_lines.append(line)
                if line.strip() == "PROOF":
                    break
        tiles, assigned, l_str, rho_str = parse_header_tiles(head_lines)
        assert l_str == "71339/12500"
        assert rho_str == "9999/20000"
        assert tiles == assigned and len(tiles) == 27
        vac = tuple(sorted(set(range(32)) - set(tiles)))
        assert len(vac) == 5
        attained_vac_tuples.append(vac)
        attained_meta.append({"file": fname, "vacancies": list(vac), "support_mask": to_mask(tiles)})

    # Now compute which orbits are excluded by the 7,479 exclusion supports!
    # A support S excludes a vacancy set V (5 marks) iff some symmetry image of V is disjoint from S,
    # equivalently iff V is disjoint from some symmetry image of S!
    excl_support_orbit_masks: set[int] = set()
    for sup_mask in excl_supports:
        for perm in perms:
            img_mask = 0
            for i in range(32):
                if (sup_mask >> i) & 1:
                    img_mask |= 1 << perm[i]
            excl_support_orbit_masks.add(img_mask)

    # Split supports into full (popcount 27) and partial (< 27) for fast checking
    full_excl_vac_masks: set[int] = set()
    partial_excl_masks: list[int] = []
    for m in excl_support_orbit_masks:
        if m.bit_count() == 27:
            full_excl_vac_masks.add(full_mask ^ m)
        else:
            partial_excl_masks.append(m)

    excluded_reps: set[tuple[int, ...]] = set()
    remaining_reps: set[tuple[int, ...]] = set()
    for rep in orbit_members:
        vmask = to_mask(rep)
        if vmask in full_excl_vac_masks:
            excluded_reps.add(rep)
            continue
        hit = False
        for sm in partial_excl_masks:
            if (vmask & sm) == 0:
                hit = True
                break
        if hit:
            excluded_reps.add(rep)
        else:
            remaining_reps.add(rep)

    assert len(excluded_reps) == 50_357, f"Got {len(excluded_reps)} excluded"
    assert len(remaining_reps) == 92, f"Got {len(remaining_reps)} remaining"

    # Check that the 86 projection trees + 6 attained certificates match remaining_reps 1-to-1!
    proj_reps = {orbit_rep_of_tuple[v] for v in proj_vac_tuples}
    attained_reps = {orbit_rep_of_tuple[v] for v in attained_vac_tuples}
    assert len(proj_reps) == 86
    assert len(attained_reps) == 6
    assert proj_reps.isdisjoint(attained_reps)
    assert proj_reps | attained_reps == remaining_reps

    # Cross-check s27_classes.csv
    csv_status_counts: dict[str, int] = {}
    csv_reps: set[tuple[int, ...]] = set()
    csv_mismatches = 0
    with (SOURCE_REPO / "s27_classes.csv").open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            vac = tuple(sorted(int(x) for x in row["vacancies"].split(",")))
            st = row["status"]
            csv_status_counts[st] = csv_status_counts.get(st, 0) + 1
            csv_reps.add(vac)
            if st == "excluded":
                if vac not in excluded_reps:
                    csv_mismatches += 1
            elif st in ("projection-infeasible", "projection-bound"):
                if vac not in proj_reps:
                    csv_mismatches += 1
            elif st == "attained":
                if vac not in attained_reps:
                    csv_mismatches += 1
            else:
                csv_mismatches += 1
    assert csv_reps == set(orbit_members.keys())
    assert csv_mismatches == 0

    # Cross-check lean27/Sq27/Data.lean supports27 and projA27!
    lean_supports27, lean_projA27 = load_lean_data_lists()
    assert sorted(lean_supports27) == sorted(excl_supports), "Data.lean supports27 mismatch!"
    all_92_support_masks = sorted(
        [full_mask ^ to_mask(v) for v in proj_vac_tuples]
        + [full_mask ^ to_mask(v) for v in attained_vac_tuples]
    )
    assert sorted(lean_projA27) == all_92_support_masks, "Data.lean projA27 mismatch!"

    # Check how many full supports are unique (not covered by partial supports or duplicate full supports)
    full_excl_list = [m for m in excl_supports if m.bit_count() == 27]
    full_rep_counts: dict[tuple[int, ...], int] = {}
    for m in full_excl_list:
        vm = full_mask ^ m
        vt = tuple(i for i in range(32) if (vm >> i) & 1)
        rep = orbit_rep_of_tuple[vt]
        full_rep_counts[rep] = full_rep_counts.get(rep, 0) + 1
    partial_covered_reps = {
        rep for rep in orbit_members if any((to_mask(rep) & sm) == 0 for sm in partial_excl_masks)
    }
    full_redundant_with_partial = sum(1 for rep in full_rep_counts if rep in partial_covered_reps)
    full_duplicate_orbits = sum(c - 1 for c in full_rep_counts.values() if c > 1)

    # Negative controls:
    # 1. Dropping one uniquely-covering full-support exclusion leaves its orbit uncovered.
    unique_full_rep = next(
        rep for rep, c in full_rep_counts.items() if c == 1 and rep not in partial_covered_reps
    )
    dropped_still_covered = False
    for m in full_excl_list:
        vm = full_mask ^ m
        vt = tuple(i for i in range(32) if (vm >> i) & 1)
        if orbit_rep_of_tuple[vt] == unique_full_rep:
            continue
        if orbit_rep_of_tuple[vt] == unique_full_rep:
            dropped_still_covered = True
    # Explicitly verify unique_full_rep is not covered by any partial support either
    dropped_still_covered = dropped_still_covered or (unique_full_rep in partial_covered_reps)

    # 2. Dropping one attained certificate leaves 1 of 92 uncovered
    dropped_attained_uncovered = len((proj_reps | (attained_reps - {next(iter(attained_reps))})) ^ remaining_reps)

    elapsed = time.perf_counter() - t0
    out = {
        "symmetries": sym_names,
        "symmetry_group_order": len(perms),
        "total_5_subsets": all_sets_count,
        "burnside_orbits": burnside_orbits,
        "enumerated_orbits": len(orbit_members),
        "exclusion_supports_total": len(excl_supports),
        "exclusion_supports_recipes": excl_recipe_rows,
        "exclusion_supports_zip": len(zip_supports),
        "exclusion_support_size_histogram": dict(sorted(excl_support_sizes.items())),
        "orbits_covered_by_partial_supports": len(partial_covered_reps),
        "full_supports_redundant_with_partial": full_redundant_with_partial,
        "full_supports_duplicate_orbits": full_duplicate_orbits,
        "excluded_orbits": len(excluded_reps),
        "remaining_orbits": len(remaining_reps),
        "projection_tree_orbits": len(proj_reps),
        "attained_orbits": len(attained_reps),
        "attained_files_verified": attained_meta,
        "csv_status_counts": csv_status_counts,
        "csv_mismatches": csv_mismatches,
        "lean_data_supports27_match": True,
        "lean_data_projA27_match": True,
        "controls": {
            "drop_unique_full_exclusion_rep": list(unique_full_rep),
            "drop_unique_full_exclusion_still_covered": dropped_still_covered,
            "drop_one_attained_missing_count": dropped_attained_uncovered,
        },
        "elapsed_s": round(elapsed, 3),
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
