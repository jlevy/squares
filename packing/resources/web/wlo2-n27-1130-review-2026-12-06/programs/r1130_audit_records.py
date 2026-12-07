"""Cross-check all recorded JSONL replay logs, recipes, stored archives, and Data.lean (issue #1130)."""

from __future__ import annotations

import gzip
import hashlib
import json
import re
import zipfile
from pathlib import Path
from typing import Any

SOURCE_REPO = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/wlo2-1130")
OUT_JSON = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1130/"
    "packing/resources/web/wlo2-n27-1130-review-2026-12-06/out/records_audit.json"
)


def load_lean_lists() -> tuple[list[int], list[int]]:
    text = (SOURCE_REPO / "lean27" / "Sq27" / "Data.lean").read_text(encoding="utf-8")

    def extract(name: str) -> list[int]:
        m = re.search(rf"def {name}\s*:\s*List\s+(?:ℕ|Nat)\s*:=\s*\[(.*?)\]", text, re.DOTALL)
        assert m is not None
        return [int(x, 0) for x in re.findall(r"0x[0-9a-fA-F]+|\d+", m.group(1))]

    return extract("supports27"), extract("projA27")


def main() -> None:
    # 1. Compute plaintext SHA-256 of the 48 zip exclusion certificates and 6 attained certificates
    zip_sha: dict[str, str] = {}
    with zipfile.ZipFile(SOURCE_REPO / "s27_shared_exclusions.zip") as zf:
        for info in zf.infolist():
            if not info.is_dir():
                core_key = "archive:" + info.filename[:-5].replace("-", ",")
                zip_sha[core_key] = hashlib.sha256(zf.read(info.filename)).hexdigest()

    attained_files = {
        "attained:6,8,11,20,24": "s27_class_6_8_11_20_24.cert.gz",
        "attained:6,8,16,20,24": "s27_class_6_8_16_20_24.cert.gz",
        "attained:7,11,13,19,20": "s27_class_7_11_13_19_20.cert.gz",
        "attained:7,11,13,20,24": "s27_class_7_11_13_20_24.cert.gz",
        "attained:7,8,11,20,24": "s27_class_7_8_11_20_24.cert.gz",
        "attained:11,12,13,19,20": "s27_endpoint_class.cert.gz",
    }
    attained_plain_sha: dict[str, str] = {}
    attained_gleaves: dict[str, int] = {}
    attained_pleaves: dict[str, int] = {}
    for key, fname in attained_files.items():
        h = hashlib.sha256()
        g_cnt = 0
        p_cnt = 0
        with gzip.open(SOURCE_REPO / fname, "rb") as gf:
            for line in gf:
                h.update(line)
                if line == b"G\n":
                    g_cnt += 1
                elif line == b"P\n":
                    p_cnt += 1
        attained_plain_sha[key] = h.hexdigest()
        attained_gleaves[key] = g_cnt
        attained_pleaves[key] = p_cnt

    # 2. Load expected recipes from recipes_portable/
    recipes_dir = SOURCE_REPO / "recipes_portable"
    excl_recipes: dict[str, tuple[str, int]] = {}  # key -> (sha256, support_mask)
    for fname in (
        "s27_pass2.recipes",
        "s27_pass4_exclusions.recipes",
        "s27_pass5_exclusions.recipes",
        "s27_pass6_exclusions.recipes",
        "s27_pass7_exclusions.recipes",
        "s27_pass8_exclusions.recipes",
        "s27_pass9_exclusions.recipes",
    ):
        for line in (recipes_dir / fname).read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            digest = parts[2]
            occ = [int(x) for x in parts[3:]]
            key = f"{fname}:{','.join(parts[3:])}"
            mask = sum(1 << i for i in occ)
            excl_recipes[key] = (digest, mask)

    proj_recipes: dict[str, tuple[str, int]] = {}  # vac_key -> (sha256, support_mask)
    for fname in (
        "s27_pass3.recipes",
        "s27_pass4_projections.recipes",
        "s27_pass5_projections.recipes",
        "s27_pass7_projections.recipes",
        "s27_pass8_projections.recipes",
        "s27_pass9_projections.recipes",
    ):
        for line in (recipes_dir / fname).read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            vac_key = parts[0]
            vac = {int(x) for x in vac_key.split(",")}
            mask = sum(1 << i for i in range(32) if i not in vac)
            proj_recipes[vac_key] = (parts[3], mask)

    # 3. Audit s27_lean_replay.jsonl
    replay_rows: dict[str, dict[str, Any]] = {}
    replay_dup_keys = 0
    replay_non_accept = 0
    for line in (SOURCE_REPO / "s27_lean_replay.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        k = str(r["key"])
        if k in replay_rows:
            replay_dup_keys += 1
        replay_rows[k] = r
        if r.get("verdict") != "ACCEPT":
            replay_non_accept += 1

    # Verify every expected exclusion (48 zip + 7431 recipes) is in replay_rows with matching sha256
    replay_sha_mismatches = 0
    replay_tile_mismatches = 0
    for k, sha in zip_sha.items():
        r = replay_rows[k]
        if r["sha256"] != sha:
            replay_sha_mismatches += 1
        core = [int(x) for x in k.split(":")[1].split(",")]
        if [int(x) for x in str(r["tiles"]).split(",")] != core:
            replay_tile_mismatches += 1
    for k, (sha, _mask) in excl_recipes.items():
        r = replay_rows[k]
        if r["sha256"] != sha:
            replay_sha_mismatches += 1
        core = [int(x) for x in k.split(":")[1].split(",")]
        if [int(x) for x in str(r["tiles"]).split(",")] != core:
            replay_tile_mismatches += 1

    # 4. Audit s27_lean_headers.jsonl against s27_lean_replay.jsonl
    header_rows: dict[str, dict[str, Any]] = {}
    header_dup_keys = 0
    header_non_accept = 0
    for line in (SOURCE_REPO / "s27_lean_headers.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        k = str(r["key"])
        if k in header_rows:
            header_dup_keys += 1
        header_rows[k] = r
        if r.get("verdict") != "ACCEPT":
            header_non_accept += 1

    header_replay_mismatches = 0
    for k, rr in replay_rows.items():
        hr = header_rows.get(k)
        if hr is None:
            header_replay_mismatches += 1
            continue
        for fld in ("sha256", "steps", "cuts", "pair", "leaves", "splits", "tiles"):
            if hr.get(fld) != rr.get(fld):
                header_replay_mismatches += 1
                break

    # 5. Audit s27_lean_projections.jsonl against proj_recipes + attained_plain_sha
    proj_rows: dict[str, dict[str, Any]] = {}
    proj_dup_keys = 0
    proj_non_accept = 0
    for line in (SOURCE_REPO / "s27_lean_projections.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        k = str(r["key"])
        if k in proj_rows:
            proj_dup_keys += 1
        proj_rows[k] = r
        if r.get("verdict") != "ACCEPT":
            proj_non_accept += 1

    proj_sha_mismatches = 0
    proj_mask_mismatches = 0
    proj_gleaf_mismatches = 0
    for k, (sha, mask) in proj_recipes.items():
        r = proj_rows[k]
        if r["sha256"] != sha:
            proj_sha_mismatches += 1
        if r["mask"] != mask or r["support"] != mask:
            proj_mask_mismatches += 1
    for k, sha in attained_plain_sha.items():
        r = proj_rows[k]
        if r["sha256"] != sha:
            proj_sha_mismatches += 1
        if r["gleaves"] != attained_gleaves[k]:
            proj_gleaf_mismatches += 1
        vac = {int(x) for x in k.split(":")[1].split(",")}
        expected_mask = sum(1 << i for i in range(32) if i not in vac)
        if r["mask"] != expected_mask or r["support"] != expected_mask:
            proj_mask_mismatches += 1

    # 6. Cross-check masks against Data.lean
    lean_supports27, lean_projA27 = load_lean_lists()
    header_masks = sorted(int(r["mask"]) for r in header_rows.values())
    proj_masks = sorted(int(r["mask"]) for r in proj_rows.values())

    # 7. Check receipt file SHA-256 self-references
    replay_jsonl_sha = hashlib.sha256(
        (SOURCE_REPO / "s27_lean_replay.jsonl").read_bytes()
    ).hexdigest()
    proj_jsonl_sha = hashlib.sha256(
        (SOURCE_REPO / "s27_lean_projections.jsonl").read_bytes()
    ).hexdigest()

    # Totals
    excl_total_cuts = sum(int(r["cuts"]) for r in replay_rows.values())
    excl_total_ms = sum(int(r["ms"]) for r in replay_rows.values())
    excl_total_splits = sum(int(r["splits"]) for r in replay_rows.values())
    excl_nonzero_splits = sum(1 for r in replay_rows.values() if int(r["splits"]) > 0)
    proj_total_cuts = sum(int(r["cuts"]) for r in proj_rows.values())
    proj_total_ms = sum(int(r["ms"]) for r in proj_rows.values())
    proj_total_eleaves = sum(int(r["leaves"]) for r in proj_rows.values())
    proj_total_gleaves = sum(int(r["gleaves"]) for r in proj_rows.values())
    proj_zero_gleaves = sum(1 for r in proj_rows.values() if int(r["gleaves"]) == 0)

    out = {
        "replay_jsonl_count": len(replay_rows),
        "replay_dup_keys": replay_dup_keys,
        "replay_non_accept": replay_non_accept,
        "replay_sha_mismatches": replay_sha_mismatches,
        "replay_tile_mismatches": replay_tile_mismatches,
        "replay_total_cuts": excl_total_cuts,
        "replay_total_splits": excl_total_splits,
        "replay_certs_with_splits": excl_nonzero_splits,
        "replay_total_checker_s": round(excl_total_ms / 1000, 1),
        "replay_total_checker_hours": round(excl_total_ms / 3_600_000, 2),
        "replay_jsonl_sha256": replay_jsonl_sha,
        "headers_jsonl_count": len(header_rows),
        "headers_dup_keys": header_dup_keys,
        "headers_non_accept": header_non_accept,
        "headers_replay_mismatches": header_replay_mismatches,
        "headers_masks_eq_supports27": header_masks == sorted(lean_supports27),
        "projections_jsonl_count": len(proj_rows),
        "projections_dup_keys": proj_dup_keys,
        "projections_non_accept": proj_non_accept,
        "projections_sha_mismatches": proj_sha_mismatches,
        "projections_mask_mismatches": proj_mask_mismatches,
        "projections_attained_gleaf_mismatches": proj_gleaf_mismatches,
        "projections_attained_pleaves": attained_pleaves,
        "projections_attained_gleaves": attained_gleaves,
        "projections_total_cuts": proj_total_cuts,
        "projections_total_eleaves": proj_total_eleaves,
        "projections_total_gleaves": proj_total_gleaves,
        "projections_zero_gleaf_cases": proj_zero_gleaves,
        "projections_total_checker_s": round(proj_total_ms / 1000, 1),
        "projections_total_checker_hours": round(proj_total_ms / 3_600_000, 2),
        "projections_jsonl_sha256": proj_jsonl_sha,
        "projections_masks_eq_projA27": proj_masks == sorted(lean_projA27),
    }
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
