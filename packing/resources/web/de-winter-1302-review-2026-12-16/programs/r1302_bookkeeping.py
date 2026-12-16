#!/usr/bin/env python3
"""Custody, format equivalence and figure comparisons for the review of issue 1302.

Written after the folder's README, data files and witness header were read, and before
any program of the source was opened. It decides nothing about validity: that is the
work of the two routes of the 1278 packet. It answers five bookkeeping questions.

  custody       byte length, Git blob id and SHA-256 of every extracted file, and whether
                the folder's own SHA256SUMS lists the same digests
  pin           does exact/n373.pin hold the witness's packing, square by square? Line 1
                is `n P D`, the side is P/D; a row `x y t` is centre (x/D, y/D) with
                tan(theta/2) = t/D, so basis ((D^2 - t^2)/(D^2 + t^2), 2tD/(D^2 + t^2))
  coordinates   does coordinates/n0373.txt (line 1 `n side`, then `cx cy bx by`) hold it?
  figures       the issue's and the folder's stated numbers against the exact side, the
                standing side and their difference (reads standing-comparison.json)
  neighbours    would the new side break monotonicity against the manifest's sides?

    python3 -I r1302_bookkeeping.py SRC_ROOT STANDING_DIR RECEIPTS_DIR ISSUE.json OUT_DIR

SRC_ROOT holds `LICENSE` and `n373_dec16/` as extracted with `git show`.
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path

PACKET_1278 = Path(__file__).resolve().parents[2] / "de-winter-1278-review-2026-12-16" / "programs"
sys.path.insert(0, str(PACKET_1278))
import r1278_exact as clean  # noqa: E402

N = 373
FOLDER = "n373_dec16"
ISSUE_BOUND_12 = "19.800019930720"
ISSUE_PRINTED = "19.8000199307192932203"
ISSUE_CURRENT = "19.80369543625592"
ISSUE_DECREASE = "0.003675506"


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def custody(root: Path) -> dict:
    files = {}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        data = path.read_bytes()
        files[path.relative_to(root).as_posix()] = {
            "bytes": len(data),
            "git_blob": blob_id(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
    listed = {}
    for line in (root / FOLDER / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split(maxsplit=1)
        listed[f"{FOLDER}/{name.strip().lstrip('*')}"] = digest
    mismatched = sorted(name for name, digest in listed.items() if files.get(name, {}).get("sha256") != digest)
    unlisted = sorted(name for name in files if name.startswith(FOLDER) and name not in listed)
    return {
        "files": files,
        "folder_sha256sums": {"listed": len(listed), "mismatched": mismatched, "not_listed": unlisted},
    }


def witness_squares(root: Path) -> tuple[F, list[tuple[tuple[F, F], tuple[F, F]]]]:
    witness = clean.unwrap(clean.load(root / FOLDER / "SquareMath" / "n373.yaml"))
    squares = [(clean.point(entry["center"]), clean.point(entry["basis"])) for entry in witness["squares"]]
    return clean.rational(witness["side"]), squares


def pin(root: Path, side: F, squares: list) -> dict:
    rows = [line.split() for line in (root / FOLDER / "exact" / "n373.pin").read_text(encoding="ascii").splitlines() if line.strip()]
    head, body = rows[0], rows[1:]
    count, p, d = (int(token) for token in head)
    differing = 0
    for row, (centre, basis) in zip(body, squares, strict=False):
        x, y, t = (int(token) for token in row)
        mine = (F(d * d - t * t, d * d + t * t), F(2 * t * d, d * d + t * t))
        if (F(x, d), F(y, d)) != centre or mine != basis:
            differing += 1
    power = len(str(d)) - 1
    return {
        "pin_count": count,
        "pin_rows": len(body),
        "witness_squares": len(squares),
        "denominator_is_10_to_the": power if d == 10**power else None,
        "same_side": F(p, d) == side,
        "squares_differing": differing,
        "same": count == N == len(body) == len(squares) and F(p, d) == side and differing == 0,
    }


def coordinates(root: Path, side: F, squares: list) -> dict:
    rows = [line.split() for line in (root / FOLDER / "coordinates" / "n0373.txt").read_text(encoding="ascii").splitlines() if line.strip()]
    head, body = rows[0], rows[1:]
    differing = 0
    for row, (centre, basis) in zip(body, squares, strict=False):
        cx, cy, bx, by = (F(token) for token in row)
        if (cx, cy) != centre or (bx, by) != basis:
            differing += 1
    same_side = int(head[0]) == N and F(head[1]) == side
    side_txt = (root / FOLDER / "exact" / "side.txt").read_text(encoding="ascii").strip()
    return {
        "rows": len(body),
        "same_side": same_side,
        "squares_differing": differing,
        "same": same_side and len(body) == len(squares) and differing == 0,
        "side_txt_equals_exact_side": F(side_txt) == side,
        "side_txt_decimals": len(side_txt.split(".")[1]),
    }


def figures(side: F, receipts: Path, issue: Path) -> dict:
    standing = F(json.loads((receipts / "standing-comparison.json").read_text())["comparison"][str(N)]["standing_side"])
    margin = standing - side
    body = json.loads(issue.read_text())["body"]
    exact_text = clean.decimal_text(side, 130)
    return {
        "issue_figures_found_in_body": all(text in body for text in (ISSUE_BOUND_12, ISSUE_PRINTED, ISSUE_CURRENT, ISSUE_DECREASE)),
        "side": str(side),
        "side_decimal": exact_text.rstrip("0"),
        "side_times_10_to_124_is_an_integer": (side * 10**124).denominator == 1,
        "issue_printed_is_prefix_of_side": exact_text.startswith(ISSUE_PRINTED),
        "issue_bound_is_ceil12": clean.ceil12(side) == F(ISSUE_BOUND_12),
        "side_le_issue_bound": side <= F(ISSUE_BOUND_12),
        "standing_side": str(standing),
        "standing_decimal": clean.decimal_text(standing, 16),
        "issue_current": ISSUE_CURRENT,
        "issue_current_minus_standing": clean.decimal_text(F(ISSUE_CURRENT) - standing, 20),
        "issue_current_is_standing_rounded_to_14": abs(F(ISSUE_CURRENT) - standing) <= F(1, 2 * 10**14),
        "margin_exact": str(margin),
        "margin_decimal_30": clean.decimal_text(margin, 30),
        "issue_decrease": ISSUE_DECREASE,
        "issue_decrease_is_margin_rounded_to_9": abs(F(ISSUE_DECREASE) - margin) <= F(1, 2 * 10**9),
        "new_strictly_below_standing": side < standing,
    }


def neighbours(side: F, standing_dir: Path) -> dict:
    entries = json.loads((standing_dir / "manifest.json").read_text())["entries"]
    below_with_larger, above_with_smaller, inexact = [], [], 0
    nearest: dict[str, dict] = {}
    for entry in entries:
        n = entry["n"]
        exact = str(entry.get("side_exact") or "")
        if entry.get("kind") == "rational" and exact.replace("/", "").isdigit():
            value = F(exact)
        else:
            value = F(entry["side_float"])
            inexact += 1
        if n < N and value > side:
            below_with_larger.append(n)
        if n > N and value < side:
            above_with_smaller.append(n)
        if n in (N - 1, N, N + 1):
            nearest[str(n)] = {"side": clean.decimal_text(value, 16), "author": entry.get("author"), "source_name": entry.get("source_name")}
    return {
        "entries": len(entries),
        "entries_read_as_binary64": inexact,
        "counts_below_373_with_standing_side_above_new": below_with_larger,
        "counts_above_373_with_standing_side_below_new": above_with_smaller,
        "nearest": nearest,
    }


def main() -> int:
    root, standing_dir, receipts, issue, out = (Path(arg) for arg in sys.argv[1:6])
    side, squares = witness_squares(root)
    results = {
        "custody.json": custody(root),
        "pin-equivalence.json": {"pin": pin(root, side, squares), "coordinates_txt": coordinates(root, side, squares)},
        "figures.json": {"figures": figures(side, receipts, issue), "neighbours": neighbours(side, standing_dir)},
    }
    out.mkdir(parents=True, exist_ok=True)
    for name, value in results.items():
        (out / name).write_text(json.dumps({"program": "r1302_bookkeeping.py", **value}, indent=1) + "\n")
    ok = results["pin-equivalence.json"]["pin"]["same"] and results["pin-equivalence.json"]["coordinates_txt"]["same"]
    print("pin and coordinates equal the witness:", ok)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
