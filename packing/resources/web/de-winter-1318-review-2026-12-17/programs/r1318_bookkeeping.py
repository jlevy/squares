#!/usr/bin/env python3
"""Custody, encodings, number system, figures, tilt classes and neighbours for issue 1318.

Written by lane-r1318 after the folder's READMEs and data files were read and before any
program of the source was opened. It decides nothing about validity: that is the work of
the two routes. Every comparison is exact; the folder's decimal estimates are read as
exact decimals and compared as rationals.

  custody      byte length, Git blob id and SHA-256 of every extracted file, each
               subfolder's SHA256SUMS against them, and whether references/n-NNNN.yaml
               is the standing witness of this repository's partition, byte for byte
  encodings    does witnesses/n-NNNN.txt hold the packing of witnesses/n-NNNN.yaml,
               square by square?
  number       the number system of each certificate: denominators, rotation data
  figures      the issue's and the READMEs' numbers against the exact side, the standing
               side (read from the standing witness) and their difference
  tilts        the READMEs' exact tilt-class counts for the new and the standing packing
  neighbours   would the new side break monotonicity against the manifest's sides?

    python3 -I r1318_bookkeeping.py SRC_ROOT STANDING_DIR OUT_DIR

SRC_ROOT holds `LICENSE` and `kaggle_level_dec17/` as extracted with `git archive`.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1318_exact as clean

F = Fraction

FOLDER = "kaggle_level_dec17"
COUNTS = (544, 581, 902)
ISSUE = {
    544: {
        "side12": "23.794129545300",
        "current": "23.79570472205076",
        "below": "0.00157518",
        "beyond": "0.00010159",
    },
    581: {
        "side12": "24.593774881787",
        "current": "24.59604311779712",
        "below": "0.00226824",
        "beyond": "0.00226823",
    },
    902: {
        "side12": "30.514078774062",
        "current": "30.51665781869815",
        "below": "0.00257904",
        "beyond": "0.00021285",
    },
}
README = {
    544: {
        "side": "23.7941295452996529005056",
        "saved": "0.0015751767511036994944",
        "beyond": "0.0001015873631237674944",
    },
    581: {
        "side": "24.5937748817863849602048",
        "saved": "0.0022682360107272397952",
        "beyond": "0.0022682348453668867952",
    },
    902: {
        "side": "30.5140787740619704216119",
        "saved": "0.0025790446361763783881",
        "beyond": "0.0002128479188072863881",
    },
}
# |2cs| compared with a threshold, as each README states its class; (numerator, denominator).
TILT_CLASS = {544: F(1, 2), 581: F(24, 25), 902: F(1, 2)}
README_TILTS = {544: (143, 155), 581: (93, 94), 902: (299, 300)}


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def custody(root: Path, standing: Path) -> dict[str, Any]:
    files = {}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        data = path.read_bytes()
        files[path.relative_to(root).as_posix()] = {
            "bytes": len(data),
            "git_blob": blob_id(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
    receipt = json.loads((standing / "_receipt.json").read_text(encoding="utf-8"))
    listed_by_receipt = {entry["path"]: entry["sha256"] for entry in receipt["files"]}
    sums = {}
    references = {}
    for n in COUNTS:
        prefix = f"{FOLDER}/n{n}"
        listed = {}
        for line in (root / prefix / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
            value, name = line.split(maxsplit=1)
            listed[f"{prefix}/{name.strip().lstrip('*')}"] = value
        sums[str(n)] = {
            "listed": len(listed),
            "mismatched": sorted(
                k for k, v in listed.items() if files.get(k, {}).get("sha256") != v
            ),
            "not_listed": sorted(
                k for k in files if k.startswith(prefix + "/") and k not in listed
            ),
        }
        name = f"n-{n:04d}.yaml"
        reference = files[f"{prefix}/references/{name}"]["sha256"]
        fetched = hashlib.sha256((standing / name).read_bytes()).hexdigest()
        references[str(n)] = {
            "reference_sha256": reference,
            "standing_fetched_sha256": fetched,
            "partition_receipt_sha256": listed_by_receipt.get(name),
            "reference_is_the_standing_witness": reference
            == fetched
            == listed_by_receipt.get(name),
        }
    return {
        "file_count": len(files),
        "files": files,
        "folder_sha256sums": sums,
        "references": references,
    }


def load_new(root: Path, n: int) -> tuple[clean.Packing, clean.Packing]:
    folder = root / FOLDER / f"n{n}" / "witnesses"
    pin = clean.parse_pin((folder / f"n-{n:04d}.txt").read_text(encoding="ascii"))
    witness = clean.parse_witness_json((folder / f"n-{n:04d}.yaml").read_text(encoding="utf-8"))
    return pin, witness


def load_standing(standing: Path, n: int) -> clean.Packing:
    text = (standing / f"n-{n:04d}.yaml").read_text(encoding="utf-8")
    return clean.from_center_basis(yaml.load(text, Loader=yaml.CSafeLoader))


def encodings(pin: clean.Packing, witness: clean.Packing) -> dict[str, Any]:
    same_list = sum(a == b for a, b in zip(pin.quads, witness.quads, strict=False))
    same_set = sum(set(a) == set(b) for a, b in zip(pin.quads, witness.quads, strict=False))
    return {
        "squares_pin": len(pin.quads),
        "squares_witness": len(witness.quads),
        "side_equal": pin.side == witness.side,
        "squares_with_the_same_four_corners": same_set,
        "squares_with_the_same_corner_order": same_list,
        "same_packing": pin.side == witness.side
        and len(pin.quads) == len(witness.quads) == same_set,
    }


def number_system(
    root: Path, n: int, pin: clean.Packing, witness: clean.Packing
) -> dict[str, Any]:
    rows = [
        line.split()
        for line in (root / FOLDER / f"n{n}" / "witnesses" / f"n-{n:04d}.txt")
        .read_text(encoding="ascii")
        .splitlines()[1:]
        if line.strip()
    ]
    ts = [int(row[2]) for row in rows]
    d = int(pin.notes["common_denominator"])
    corner_denominators = [
        c.denominator for quad in witness.quads for point in quad for c in point
    ]
    return {
        "pin_common_denominator": str(d),
        "pin_common_denominator_is_10_to_the": len(str(d)) - 1
        if d == 10 ** (len(str(d)) - 1)
        else None,
        "pin_side_numerator": pin.notes["side_numerator"],
        "rows": len(rows),
        "rows_with_t_zero": sum(t == 0 for t in ts),
        "distinct_t": len(set(ts)),
        "rows_with_0_lt_abs_t_over_d_lt_1e-9": sum(0 < abs(t) * 10**9 < d for t in ts),
        "largest_abs_t_over_d": clean.decimal_text(F(max(abs(t) for t in ts), d), 12),
        "witness_side": str(witness.side),
        "witness_side_denominator": str(witness.side.denominator),
        "witness_corner_denominator_digits_max": max(len(str(q)) for q in corner_denominators),
        "witness_corner_coordinates_integer": sum(q == 1 for q in corner_denominators),
        "rotation": (
            "tan(theta/2) = t/D, edge ((D^2 - t^2)/(D^2 + t^2), 2Dt/(D^2 + t^2)), "
            "a rational point of the unit circle"
        ),
        "squares": "exactly unit, not scaled; square_size is '1'",
    }


def rounded(value: F, places: int) -> str:
    """Half-up rounding of a non-negative rational at `places` decimals."""
    scaled = (2 * value.numerator * 10**places + value.denominator) // (2 * value.denominator)
    whole, fraction = divmod(scaled, 10**places)
    return f"{whole}.{fraction:0{places}d}"


def figures(root: Path, n: int, side: F, old: F) -> dict[str, Any]:
    issue, readme = ISSUE[n], README[n]
    margin = old - side
    audit = root / FOLDER / f"n{n}" / "audit"
    with (audit / "best.csv").open(encoding="utf-8", newline="") as handle:
        best = next(csv.DictReader(handle))
    board = json.loads((audit / "leaderboard.json").read_text(encoding="utf-8"))
    public, kaggle = F(best["adjusted"]), F(board["L_full"])
    return {
        "side": str(side),
        "side_terminating_decimal": clean.decimal_text(side, 22),
        "side_is_exactly_22_places": side * 10**22 == int(side * 10**22),
        "side_ceil12": clean.decimal_text(clean.ceil_at(side, 12), 12),
        "issue_side12": issue["side12"],
        "issue_side12_is_exact_ceil12": clean.ceil_at(side, 12) == F(issue["side12"]),
        "readme_side": readme["side"],
        "readme_side_is_exact": F(readme["side"]) == side,
        "standing_side": str(old),
        "standing_side_decimal": clean.decimal_text(old, 20),
        "standing_rounded_14": rounded(old, 14),
        "issue_current": issue["current"],
        "issue_current_is_standing_rounded_14": rounded(old, 14) == issue["current"],
        "margin_exact": str(margin),
        "margin_decimal_30": clean.decimal_text(margin, 30),
        "margin_rounded_8": rounded(margin, 8),
        "issue_below": issue["below"],
        "issue_below_is_margin_rounded_8": rounded(margin, 8) == issue["below"],
        "readme_saved": readme["saved"],
        "readme_saved_is_exact_margin": F(readme["saved"]) == margin,
        "folder_public_estimate": best["adjusted"],
        "folder_public_estimate_source": (
            f"{best['collection']} v{best['version']}, {best['member']}"
        ),
        "public_estimate_minus_side": clean.decimal_text(public - side, 22),
        "public_estimate_minus_side_rounded_8": rounded(public - side, 8),
        "issue_beyond": issue["beyond"],
        "issue_beyond_is_that_rounded_8": rounded(public - side, 8) == issue["beyond"],
        "readme_beyond": readme["beyond"],
        "readme_beyond_is_exact": F(readme["beyond"]) == public - side,
        "folder_kaggle_score": board["L_full"],
        "folder_kaggle_team": board["team"],
        "folder_kaggle_date": board["date"],
        "kaggle_score_minus_side": clean.decimal_text(kaggle - side, 30),
        "abs_difference_below_2e-10": abs(kaggle - side) < F(2, 10**10),
        "side_below_kaggle_score": side < kaggle,
        "kaggle_score_ceil12": clean.decimal_text(clean.ceil_at(kaggle, 12), 12),
        "folder_leaderboard_L": board["L"],
    }


def tilt_counts(packing: clean.Packing, threshold: F) -> dict[str, Any]:
    over = exact_axis = low = 0
    for quad in packing.quads:
        c, s = clean.sub(quad[1], quad[0])
        twice = abs(2 * c * s)
        over += twice > threshold
        exact_axis += twice == 0
        low += twice < F(3, 100)
    return {
        "squares": len(packing.quads),
        "abs_2cs_above_threshold": over,
        "abs_2cs_zero": exact_axis,
        "abs_2cs_below_3_over_100": low,
    }


def neighbours(standing: Path, n: int, side: F) -> dict[str, Any]:
    manifest = json.loads((standing / "manifest.json").read_text(encoding="utf-8"))
    sides: dict[int, tuple[F, str]] = {}
    for entry in manifest["entries"]:
        exact = entry.get("side_exact")
        try:
            value = F(exact) if isinstance(exact, str) else F(str(entry["side_float"]))
            how = "exact" if isinstance(exact, str) else "binary64 text"
        except ValueError, ZeroDivisionError:
            value, how = F(str(entry["side_float"])), "binary64 text"
        sides[int(entry["n"])] = (value, how)
    entry = next(e for e in manifest["entries"] if int(e["n"]) == n)
    return {
        "manifest_counts": len(sides),
        "manifest_author": entry.get("author"),
        "manifest_source_name": entry.get("source_name"),
        "manifest_source_tier": entry.get("source_tier"),
        "manifest_source_url": entry.get("source_url"),
        "manifest_source_date": entry.get("source_date"),
        "manifest_evand_credit": entry.get("evand_credit"),
        "manifest_side_exact": entry.get("side_exact"),
        "below_n_with_standing_side_above_new": sorted(
            m for m, (v, _) in sides.items() if m < n and v > side
        ),
        "above_n_with_standing_side_below_new": sorted(
            m for m, (v, _) in sides.items() if m > n and v < side
        ),
        "standing_side_n_minus_1": clean.decimal_text(sides[n - 1][0], 16),
        "standing_side_n_plus_1": clean.decimal_text(sides[n + 1][0], 16),
        "non_exact_entries": sum(how != "exact" for _, how in sides.values()),
    }


def main() -> int:
    root, standing, out = (Path(arg) for arg in sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    meta = {"program": "r1318_bookkeeping.py", "python": sys.version.split()[0]}
    report: dict[str, Any] = {
        name: {} for name in ("encodings", "number-system", "figures", "tilts", "neighbours")
    }
    for n in COUNTS:
        pin, witness = load_new(root, n)
        old = load_standing(standing, n)
        key = str(n)
        report["encodings"][key] = encodings(pin, witness)
        report["number-system"][key] = number_system(root, n, pin, witness)
        report["figures"][key] = figures(root, n, pin.side, old.side)
        new_tilts, old_tilts = tilt_counts(pin, TILT_CLASS[n]), tilt_counts(old, TILT_CLASS[n])
        report["tilts"][key] = {
            "threshold_on_abs_2cs": str(TILT_CLASS[n]),
            "new": new_tilts,
            "standing": old_tilts,
            "readme_standing_and_new": list(README_TILTS[n]),
            "readme_counts_confirmed": (
                old_tilts["abs_2cs_above_threshold"],
                new_tilts["abs_2cs_above_threshold"],
            )
            == README_TILTS[n],
            "counts_differ": old_tilts["abs_2cs_above_threshold"]
            != new_tilts["abs_2cs_above_threshold"],
        }
        report["neighbours"][key] = neighbours(standing, n, pin.side)
    report["custody"] = custody(root, standing)
    for name, payload in report.items():
        (out / f"{name}.json").write_text(
            json.dumps({**meta, **payload}, indent=1) + "\n", encoding="utf-8"
        )
    ok = all(v["same_packing"] for v in report["encodings"].values())
    sys.stdout.write(f"encodings_same {ok}\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
