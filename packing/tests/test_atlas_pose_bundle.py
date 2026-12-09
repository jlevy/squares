"""Unit and integration tests for `devtools.build_atlas_pose_bundle`."""

from __future__ import annotations

import gzip
import json
import math
import re
import struct
from pathlib import Path
from typing import Any

import pytest
import yaml

from devtools import build_atlas_pose_bundle as bundle_mod
from devtools import flip_regularization as flip
from devtools import render_frontier_page as frontier
from devtools.build_atlas_pose_bundle import (
    ANGLE_STEPS,
    BUNDLE_VERSION,
    COORD_MAX,
    GRID_RULE,
    HEADER_BYTES,
    HEADER_FORMAT,
    QUARTER_TURN,
    RECORD_BYTES,
    REPO,
    ROOT,
    SHARD_MAGIC,
    SQ_FLAG_AXIS_ALIGNED,
    CaseGeometry,
    SquarePoseFill,
    angular_distance_quarter_turn,
    build_palette,
    build_pose_bundle,
    canonical_grid_shades,
    canonical_grid_squares,
    check_pose_bundle,
    compile_cases_to_bundle,
    decode_shard,
    dequantize_pose,
    encode_shard,
    grid_side_for_n,
    is_canonical_grid,
    load_evand_preview_cases,
    load_staged_witness_cases,
    main,
    project_witness_side,
    quantize_pose,
    squares_from_witness,
    write_pose_bundle,
)
from devtools.flip_regularization import IDENTITY, Pose
from devtools.render_regularized_atlas import regularized_entries, view_witness
from sqpack.known_best import KNOWN_BEST_CORPUS, exact_grid_witness
from sqpack.yamlio import load_yaml


def test_quantize_dequantize_round_trip_bounds() -> None:
    side = 7.690355937288492
    samples = [
        (0.5, 0.5, 0.0, 0),
        (side - 0.5, side - 0.5, math.pi / 4.0, 5),
        (1.234567, 6.54321, 0.8694892212487544, 17),
        (0.0, side, math.pi / 2.0 - 0.001, 42),
        (3.14159, 2.71828, -0.35, 255),
    ]
    max_pos_err = side / COORD_MAX
    max_angle_err = QUARTER_TURN / COORD_MAX
    for cx, cy, theta, color_idx in samples:
        q = quantize_pose(cx, cy, theta, side, color_idx)
        assert 0 <= q.cx_q <= COORD_MAX
        assert 0 <= q.cy_q <= COORD_MAX
        assert 0 <= q.theta_q < ANGLE_STEPS
        assert q.color_idx == color_idx
        dx_out, dy_out, theta_out = dequantize_pose(q, side)
        assert abs(dx_out - cx) <= max_pos_err
        assert abs(dy_out - cy) <= max_pos_err
        assert angular_distance_quarter_turn(theta_out, theta) <= max_angle_err


def test_quantize_theta_wraparound_and_axis_aligned_flag() -> None:
    side = 4.0
    # Angles very close to 0 or pi/2 (from below or above) must wrap to theta_q=0 and set bit 0.
    for near_axis in (
        0.0,
        1e-9,
        -1e-9,
        QUARTER_TURN - 1e-9,
        QUARTER_TURN,
        math.pi,
        -math.pi / 2,
    ):
        q = quantize_pose(1.5, 2.5, near_axis, side, 0)
        assert q.theta_q == 0
        assert q.flags == SQ_FLAG_AXIS_ALIGNED

    # 45 degrees (pi / 4) is represented exactly at 32768 with flags == 0.
    q45 = quantize_pose(2.0, 2.0, math.pi / 4.0, side, 3)
    assert q45.theta_q == ANGLE_STEPS // 2
    assert q45.flags == 0
    _cx, _cy, theta45 = dequantize_pose(q45, side)
    assert abs(theta45 - math.pi / 4.0) < 1e-15


def test_quantize_clamping_and_validation() -> None:
    # Slightly out-of-bounds centers clamp safely to [0, side].
    q_low = quantize_pose(-1e-6, -0.5, 0.0, 5.0, 0)
    assert (q_low.cx_q, q_low.cy_q) == (0, 0)
    q_high = quantize_pose(5.1, 5.0 + 1e-6, 0.0, 5.0, 0)
    assert (q_high.cx_q, q_high.cy_q) == (COORD_MAX, COORD_MAX)

    with pytest.raises(ValueError, match="container side"):
        quantize_pose(1.0, 1.0, 0.0, 0.0, 0)
    with pytest.raises(ValueError, match="finite"):
        quantize_pose(float("nan"), 1.0, 0.0, 2.0, 0)
    with pytest.raises(ValueError, match="color_idx"):
        quantize_pose(1.0, 1.0, 0.0, 2.0, 256)
    with pytest.raises(ValueError, match="color_idx"):
        quantize_pose(1.0, 1.0, 0.0, 2.0, -1)


def test_shard_encode_decode_round_trip_and_rejections() -> None:
    poses = [
        quantize_pose(0.5, 0.5, 0.0, 3.877, 0),
        quantize_pose(1.4526, 1.2723, 0.869489, 3.877, 12),
        quantize_pose(3.377, 2.5326, math.pi / 4.0, 3.877, 7),
    ]
    blob = encode_shard(poses)
    assert len(blob) == HEADER_BYTES + len(poses) * RECORD_BYTES
    assert blob[:4] == SHARD_MAGIC

    header, decoded = decode_shard(blob)
    assert header.version == BUNDLE_VERSION
    assert header.record_bytes == RECORD_BYTES
    assert header.square_count == len(poses)
    assert header.flags == 0
    assert decoded == poses

    # Empty shard is valid (16-byte header only).
    empty_header, empty_decoded = decode_shard(encode_shard([]))
    assert empty_header.square_count == 0
    assert empty_decoded == []

    # Invalid magic.
    with pytest.raises(ValueError, match="invalid pose shard magic"):
        decode_shard(b"XXXX" + blob[4:])

    # Invalid version.
    bad_ver = struct.pack(HEADER_FORMAT, SHARD_MAGIC, 99, RECORD_BYTES, 0, 0)
    with pytest.raises(ValueError, match="unsupported pose shard version"):
        decode_shard(bad_ver)

    # Invalid record size.
    bad_rec = struct.pack(HEADER_FORMAT, SHARD_MAGIC, BUNDLE_VERSION, 12, 0, 0)
    with pytest.raises(ValueError, match="unsupported pose shard record_bytes"):
        decode_shard(bad_rec)

    # Truncated header and truncated/extra payload.
    with pytest.raises(ValueError, match="truncated"):
        decode_shard(blob[:8])
    with pytest.raises(ValueError, match="length mismatch"):
        decode_shard(blob[:-1])
    with pytest.raises(ValueError, match="length mismatch"):
        decode_shard(blob + b"\x00")


@pytest.mark.parametrize("n", [1, 2, 3, 4, 6, 7, 8, 9, 14, 15, 16])
def test_canonical_grid_matches_live_grid_witnesses(n: int) -> None:
    witness_path = ROOT / "witnesses" / "known-best" / f"n-{n:03d}.yaml"
    witness = load_yaml(witness_path.read_text(encoding="utf-8"))["witness"]
    side, actual_squares = squares_from_witness(witness, pose=flip.poses()[n])

    assert is_canonical_grid(n, side, actual_squares) is True
    synthesized = canonical_grid_squares(n)
    assert len(synthesized) == n
    for actual, expected in zip(actual_squares, synthesized, strict=True):
        assert abs(actual.cx - expected.cx) < 1e-12
        assert abs(actual.cy - expected.cy) < 1e-12
        assert angular_distance_quarter_turn(actual.theta_rad, 0.0) < 1e-12
        assert actual.fill == expected.fill


@pytest.mark.parametrize("n", [5, 10, 11, 17, 18, 19])
def test_non_grid_live_witnesses_rejected_by_canonical_grid(n: int) -> None:
    witness_path = ROOT / "witnesses" / "known-best" / f"n-{n:03d}.yaml"
    witness = load_yaml(witness_path.read_text(encoding="utf-8"))["witness"]
    side, actual_squares = squares_from_witness(witness, pose=flip.poses()[n])
    assert is_canonical_grid(n, side, actual_squares) is False


def test_canonical_grid_rejects_perturbed_or_recolored_squares() -> None:
    good = canonical_grid_squares(6)
    assert is_canonical_grid(6, 3.0, good) is True

    # Slightly shifted square must NOT be treated as procedural grid.
    shifted = list(good)
    shifted[2] = SquarePoseFill(good[2].cx + 0.01, good[2].cy, 0.0, good[2].fill)
    assert is_canonical_grid(6, 3.0, shifted) is False

    # Tilted square must NOT be treated as procedural grid.
    tilted = list(good)
    tilted[0] = SquarePoseFill(good[0].cx, good[0].cy, 0.05, good[0].fill)
    assert is_canonical_grid(6, 3.0, tilted) is False

    # Wrong fill color must NOT be treated as procedural grid.
    recolored = list(good)
    recolored[5] = SquarePoseFill(good[5].cx, good[5].cy, 0.0, "#dd87b8")
    assert is_canonical_grid(6, 3.0, recolored) is False

    # Non-integer side must NOT be treated as procedural grid.
    assert is_canonical_grid(6, 3.001, good) is False


def _svg_square_centers_and_fills(svg_text: str) -> list[tuple[float, float, str]]:
    """Extract normalized `[0, 1]` y-up `(nx, ny, fill)` tuples from a compact site SVG."""
    rect = re.search(r'<rect x="0" y="0" width="(\d+)" height="(\d+)"', svg_text)
    assert rect is not None
    units = float(rect.group(1))
    out: list[tuple[float, float, str]] = []
    for fill, d_attr in re.findall(r'<path fill="(#[0-9a-f]{6})" d="([^"]+)"/>', svg_text):
        for subpath in d_attr.split("z"):
            if not subpath:
                continue
            tokens = re.findall(r"[Mhlv]|-?\d+", subpath)
            idx = 0
            x = y = 0.0
            pts: list[tuple[float, float]] = []
            cmd = ""
            while idx < len(tokens):
                tok = tokens[idx]
                if tok in {"M", "h", "v", "l"}:
                    cmd = tok
                    idx += 1
                    continue
                if cmd == "M":
                    x, y = float(tok), float(tokens[idx + 1])
                    idx += 2
                    pts.append((x, y))
                elif cmd == "h":
                    x += float(tok)
                    idx += 1
                    pts.append((x, y))
                elif cmd == "v":
                    y += float(tok)
                    idx += 1
                    pts.append((x, y))
                elif cmd == "l":
                    x += float(tok)
                    y += float(tokens[idx + 1])
                    idx += 2
                    pts.append((x, y))
            assert len(pts) == 4
            cx_svg = sum(px for px, _py in pts) / 4.0
            cy_svg = sum(py for _px, py in pts) / 4.0
            out.append((cx_svg / units, 1.0 - cy_svg / units, fill.lower()))
    return out


def test_live_bundle_max_n_25_fidelity_regularized_flip_and_check(tmp_path: Path) -> None:
    bundle_svg = build_pose_bundle(max_n=25, workers=1, from_witnesses=False)
    bundle_wit = build_pose_bundle(max_n=25, workers=1, from_witnesses=True)
    bundle_par = build_pose_bundle(max_n=25, workers=2, from_witnesses=False)

    # SVG fast-path, direct witness path, and parallel runs must match byte-for-byte.
    assert bundle_svg.files == bundle_wit.files
    assert bundle_svg.files == bundle_par.files

    meta = bundle_svg.meta
    assert meta["version"] == BUNDLE_VERSION
    assert meta["first_n"] == 1
    assert meta["max_n"] == 25
    assert meta["grid_rule"] == GRID_RULE
    assert meta["grid_fill"] == canonical_grid_shades()[0]
    assert len(meta["shards"]) == 1
    assert meta["shards"][0]["id"] == "1-25"
    assert meta["shards"][0]["file"] == "poses-1-25.bin"

    cases_by_n = {entry["n"]: entry for entry in meta["cases"]}
    assert sorted(cases_by_n) == list(range(1, 26))

    # Grid cases <= 25 carry no binary offset; non-grid cases carry shard + offset.
    for n in (1, 2, 3, 4, 6, 7, 8, 9, 12, 13, 14, 15, 16, 20, 21, 22, 23, 24, 25):
        assert cases_by_n[n]["grid"] is True
        assert "shard" not in cases_by_n[n]
        assert "offset" not in cases_by_n[n]
        assert cases_by_n[n]["has_original"] is False

    for n in (5, 10, 11, 17, 18, 19):
        assert cases_by_n[n]["grid"] is False
        assert cases_by_n[n]["shard"] == 0
        assert isinstance(cases_by_n[n]["offset"], int)

    # n=11 has identity pose and no regularized default -> no original variant.
    assert cases_by_n[11]["has_original"] is False

    # n=17 is flip-turned (90, flip=True) in default mode vs IDENTITY in original mode.
    c17 = cases_by_n[17]
    assert c17["has_original"] is True
    assert "turned to its canonical pose" in c17["credit"]
    assert "turned to its canonical pose" not in c17["orig_credit"]

    # n=18 has BOTH a regularized view default AND a non-identity flip pose (90, False).
    c18 = cases_by_n[18]
    assert c18["has_original"] is True
    assert "Regularized drawing" in c18["credit"]
    assert "Packing as published" in c18["orig_credit"]

    header, shard_poses = decode_shard(bundle_svg.files["poses-1-25.bin"])
    assert header.square_count == meta["shards"][0]["squares"]
    palette = meta["palette"]

    # Verify default and original quantized poses match rendered site SVGs for n=17 and n=18.
    for n in (17, 18):
        entry = cases_by_n[n]
        for mode_is_orig in (False, True):
            off = entry["orig_offset"] if mode_is_orig else entry["offset"]
            side = entry["orig_side"] if mode_is_orig else entry["side"]
            decoded = []
            for q in shard_poses[off : off + n]:
                cx, cy, _theta = dequantize_pose(q, side)
                decoded.append((cx / side, cy / side, palette[q.color_idx]))
            svg = (
                frontier.packing_svg(n, units=1000)
                if mode_is_orig
                else frontier.default_svg(n, units=1000)
            )
            svg_squares = _svg_square_centers_and_fills(svg)
            # Match sets (compact SVG groups paths by color, changing square order).
            assert len(decoded) == len(svg_squares) == n
            remaining = list(svg_squares)
            for nx, ny, fill in decoded:
                match_idx = next(
                    (
                        idx
                        for idx, (sx, sy, sf) in enumerate(remaining)
                        if sf == fill and abs(nx - sx) < 0.002 and abs(ny - sy) < 0.002
                    ),
                    None,
                )
                assert match_idx is not None, (
                    f"n={n} orig={mode_is_orig}: no SVG match for ({nx:.4f}, {ny:.4f}, {fill})"
                )
                remaining.pop(match_idx)

    # Also verify n=18 default exactly matches its regularized view witness after flip pose.
    reg18_entry = next(e for e in regularized_entries() if e["n"] == 18)
    reg18_side, reg18_sq = squares_from_witness(
        view_witness(reg18_entry), pose=flip.poses()[18]
    )
    assert c18["side"] == reg18_side
    off18 = c18["offset"]
    for actual_q, expected_sq in zip(shard_poses[off18 : off18 + 18], reg18_sq, strict=True):
        cx, cy, theta = dequantize_pose(actual_q, reg18_side)
        assert abs(cx - expected_sq.cx) <= reg18_side / COORD_MAX
        assert abs(cy - expected_sq.cy) <= reg18_side / COORD_MAX
        assert (
            angular_distance_quarter_turn(theta, expected_sq.theta_rad)
            <= QUARTER_TURN / COORD_MAX
        )
        assert palette[actual_q.color_idx] == expected_sq.fill

    # Write via CLI, verify `--check` passes, and verify `--check` fails on drift/extra/missing.
    out_dir = tmp_path / "atlas-bundle"
    assert main(["--output", str(out_dir), "--max-n", "25"]) == 0
    assert main(["--output", str(out_dir), "--max-n", "25", "--check"]) == 0
    assert check_pose_bundle(bundle_svg, out_dir) == []

    # Mutate 1 byte of the binary shard -> check must fail.
    shard_path = out_dir / "poses-1-25.bin"
    original_bytes = shard_path.read_bytes()
    mutated = bytearray(original_bytes)
    mutated[-1] ^= 0x01
    shard_path.write_bytes(bytes(mutated))
    assert main(["--output", str(out_dir), "--max-n", "25", "--check"]) == 1

    # Restore shard, add unexpected extra shard -> check must fail.
    shard_path.write_bytes(original_bytes)
    extra_shard = out_dir / "poses-999-1000.bin"
    extra_shard.write_bytes(encode_shard([]))
    assert main(["--output", str(out_dir), "--max-n", "25", "--check"]) == 1

    # Re-writing prunes stale extra shard and restores clean pass.
    write_pose_bundle(bundle_svg, out_dir)
    assert not extra_shard.exists()
    assert check_pose_bundle(bundle_svg, out_dir) == []


def test_split_shard_compilation_and_synthetic_evand_preview(tmp_path: Path) -> None:
    # Build synthetic cases 1..330 (crossing primary_shard_max_n=324) with both grid
    # and non-grid cases in both shards.
    cases: list[CaseGeometry] = []
    for n in range(1, 331):
        k = grid_side_for_n(n)
        if n in {5, 11, 325, 326}:
            # Synthetic non-grid packing (tilted square at center, side < k).
            side = k - 0.1
            squares = tuple(
                SquarePoseFill(
                    cx=min(side - 0.5, (i % k) * 0.8 + 0.5),
                    cy=min(side - 0.5, (i // k) * 0.8 + 0.5),
                    theta_rad=0.25 if i == 0 else 0.0,
                    fill="#dd87b8" if i == 0 else "#257260",
                )
                for i in range(n)
            )
            cases.append(
                CaseGeometry(
                    n=n,
                    side=side,
                    squares=squares,
                    credit=f"Synthetic n={n}",
                    provisional=n > 324,
                )
            )
        else:
            cases.append(
                CaseGeometry(
                    n=n,
                    side=float(k),
                    squares=tuple(canonical_grid_squares(n)),
                    credit=f"Grid n={n}",
                    provisional=n > 324,
                )
            )

    bundle = compile_cases_to_bundle(cases, primary_shard_max_n=324)
    meta = bundle.meta
    assert [s["file"] for s in meta["shards"]] == ["poses-1-324.bin", "poses-325-330.bin"]
    assert meta["shards"][0]["squares"] == 5 + 11
    assert meta["shards"][1]["squares"] == 325 + 326

    h0, p0 = decode_shard(bundle.files["poses-1-324.bin"])
    h1, p1 = decode_shard(bundle.files["poses-325-330.bin"])
    assert h0.square_count == 16
    assert h1.square_count == 651
    assert len(p0) == 16
    assert len(p1) == 651

    by_n = {c["n"]: c for c in meta["cases"]}
    assert "provisional" not in by_n[324]
    assert by_n[325]["provisional"] is True
    assert by_n[325]["shard"] == 1
    assert by_n[325]["offset"] == 0
    assert by_n[326]["shard"] == 1
    assert by_n[326]["offset"] == 325
    assert by_n[327]["grid"] is True
    assert "shard" not in by_n[327]

    # Test synthetic `load_evand_preview_cases` on a self-contained temp directory (no attic/).
    evand_dir = tmp_path / "evand-data"
    evand_dir.mkdir()
    # One non-grid case (n=359) and one real row-19 grid case (n=360 = 19^2 - 1).
    n_non_grid = 359
    side_ng = 18.95
    pose_bytes = bytearray()
    rgb_bytes = bytearray()
    for i in range(n_non_grid):
        pose_bytes.extend(
            struct.pack("<fff", (i % 19) * 0.9 + 0.5, (i // 19) * 0.9 + 0.5, 15.0)
        )
        rgb_bytes.extend(bytes((0xCA, 0x53, 0xBC)))
    (evand_dir / "frontier.bin").write_bytes(bytes(pose_bytes) + bytes(rgb_bytes))
    evand_json = {
        "meta": {
            "grid_rgb": [[37, 114, 96], [54, 129, 110]],
            "bin": {"file": "frontier.bin", "squares": n_non_grid},
        },
        "cells": [
            {
                "n": 359,
                "k": 19,
                "s": side_ng,
                "st": "match",
                "cr": {"who": "Tester", "date": "2026-12-01", "src": "Synthetic"},
                "off": 0,
            },
            {
                "n": 360,
                "k": 19,
                "s": 19.0,
                "st": "grid",
                "lt": [
                    i
                    for i in range(360)
                    if (
                        2
                        + int(i % 19 == 18 or i + 1 < 360)
                        + int(i // 19 == 18 or i + 19 < 360)
                    )
                    < 4
                ],
            },
        ],
    }
    (evand_dir / "frontier.json").write_text(json.dumps(evand_json), encoding="utf-8")

    preview_cases = load_evand_preview_cases(evand_dir, first_n=359, max_n=360)
    assert len(preview_cases) == 2
    assert preview_cases[0].n == 359
    assert preview_cases[0].provisional is True
    assert "Tester 2026-12-01" in preview_cases[0].credit
    assert preview_cases[0].squares[0].fill == "#ca53bc"
    assert is_canonical_grid(360, preview_cases[1].side, preview_cases[1].squares) is True


def test_evand_preview_live_if_attic_present() -> None:
    attic_data = REPO / "attic" / "evand-square-packing" / "site" / "www" / "data"
    if not (attic_data / "frontier.json").is_file():
        pytest.skip("attic/evand-square-packing preview dataset not present")
    # Load just 325..330 on top of synthetic 1..324 (fast, tests real evand format end-to-end).
    preview = load_evand_preview_cases(attic_data, first_n=325, max_n=330)
    assert [c.n for c in preview] == [325, 326, 327, 328, 329, 330]
    assert all(c.provisional for c in preview)
    assert all(len(c.squares) == c.n for c in preview)
    assert all(c.side < grid_side_for_n(c.n) for c in preview)


def test_palette_overflow_quantizes_deterministically() -> None:
    # 300 distinct colors must stay capped at <= 255 entries and map every color cleanly.
    colors = [f"#{i % 256:02x}{(i * 37) % 256:02x}{(i * 91) % 256:02x}" for i in range(300)]
    palette, mapping = build_palette(colors, max_colors=255)
    assert len(palette) <= 255
    for color in colors:
        idx = mapping[color.lower()]
        assert 0 <= idx < len(palette)
    # Deterministic across shuffled input orders.
    palette_rev, mapping_rev = build_palette(reversed(colors), max_colors=255)
    assert palette == palette_rev
    assert mapping == mapping_rev


def test_build_pose_bundle_rejects_max_n_above_corpus_without_preview() -> None:
    with pytest.raises(ValueError, match="preview-evand"):
        build_pose_bundle(max_n=KNOWN_BEST_CORPUS.last_n + 1, preview_evand=None)
    assert bundle_mod.PRIMARY_SHARD_MAX_N == 324


@pytest.mark.parametrize("n", [11, 29, 51])
def test_project_witness_side_matches_full_frame_projection(n: int) -> None:
    """Fast header projection matches `frame_from_witness` bit-for-bit across scalar kinds."""
    witness_path = ROOT / "witnesses" / "known-best" / f"n-{n:03d}.yaml"
    fast_side = project_witness_side(witness_path)
    witness = load_yaml(witness_path.read_text(encoding="utf-8"))["witness"]
    full_side, _squares = squares_from_witness(witness)
    assert fast_side == full_side


def _synthetic_center_angle_witness(
    n: int,
    *,
    side: str,
    last_shift_x: float = 0.0,
    last_angle_deg: float = 0.0,
    witness_id: str | None = None,
) -> dict[str, Any]:
    """Construct a valid `Witness/v2` decimal center-angle document for `n` squares."""
    k = grid_side_for_n(n)
    squares: list[dict[str, Any]] = []
    for index in range(n):
        col = index % k
        row = index // k
        cx = col + 0.5
        cy = row + 0.5
        angle = 0.0
        if index == n - 1:
            cx += last_shift_x
            angle = last_angle_deg
        squares.append(
            {
                "id": index + 1,
                "center": [f"{cx:.6f}", f"{cy:.6f}"],
                "angle": f"{angle:.6f}",
            }
        )
    return {
        "softschema": {
            "contract": "packing.squares:Witness/v2",
            "schema": "witness.schema.yaml",
            "envelope": "witness",
            "status": "enforced",
        },
        "witness": {
            "id": witness_id or f"W-staged-n{n:04d}",
            "n": n,
            "side": side,
            "square_size": "1",
            "representation": "center-angle",
            "scalar": {"kind": "decimal"},
            "coordinates": {
                "origin": "lower-left",
                "axes": "x-right-y-up",
                "angle_unit": "degrees",
            },
            "squares": squares,
            "claim": {
                "coordinate_provenance": "verified",
                "method": "synthetic-test",
                "limitations": "test fixture",
            },
        },
    }


def _stage_synthetic_325_to_328(tmp_path: Path) -> tuple[Path, Path, dict[str, Any]]:
    """Create staged `--witness-dir` and `--regularized-dir` fixtures for `n = 325..328`."""
    witness_dir = tmp_path / "witnesses-325-328"
    regularized_dir = tmp_path / "regularized-325-328"
    views_dir = regularized_dir / "views"
    witness_dir.mkdir(parents=True)
    views_dir.mkdir(parents=True)

    # n=325: non-grid house witness with a distinct regularized view and flip pose (90, True).
    w325_house = _synthetic_center_angle_witness(
        325, side="19.5", last_shift_x=0.35, last_angle_deg=22.5
    )
    w325_reg = _synthetic_center_angle_witness(
        325,
        side="19.5",
        last_shift_x=0.80,
        last_angle_deg=15.0,
        witness_id="W-staged-n0325-regularized",
    )
    (witness_dir / "n-0325.yaml").write_text(
        yaml.safe_dump(w325_house, sort_keys=False), encoding="utf-8"
    )
    with gzip.open(views_dir / "n-0325-regularized.yaml.gz", "wt", encoding="utf-8") as handle:
        handle.write(yaml.safe_dump(w325_reg, sort_keys=False))

    # n=326: non-grid house witness, NOT regularized (decided-no-better), flip (180, False).
    w326_house = _synthetic_center_angle_witness(
        326, side="19.4", last_shift_x=0.25, last_angle_deg=12.0
    )
    (witness_dir / "n-0326.yaml").write_text(
        yaml.safe_dump(w326_house, sort_keys=False), encoding="utf-8"
    )

    # n=327: non-grid house witness, regular-as-published, IDENTITY flip pose.
    w327_house = _synthetic_center_angle_witness(
        327, side="19.3", last_shift_x=0.20, last_angle_deg=30.0
    )
    (witness_dir / "n-0327.yaml").write_text(
        yaml.safe_dump(w327_house, sort_keys=False), encoding="utf-8"
    )

    # n=328: exact canonical row-major y-up grid witness (k=19, side=19) -> must omit 0 bytes!
    w328_grid = exact_grid_witness(
        328,
        19,
        frontier_path="packing/frontier/n-328.md",
        witness_id="W-staged-n0328",
    )
    (witness_dir / "n-0328.yaml").write_text(
        yaml.safe_dump(w328_grid, sort_keys=False), encoding="utf-8"
    )

    manifest = {
        "entries": [
            {
                "n": 325,
                "found_by": "Alice Tester",
                "found_year": 2026,
                "source_key": "staged-n325",
            },
            {
                "n": 326,
                "witness_file": "n-0326.yaml",
                "author": "Bob Tester",
                "source_date": "2026-12-08",
                "source_name": "staged-n326",
            },
            {
                "n": 327,
                "credit": "Carol Tester 2026, staged-n327",
            },
            {
                "n": 328,
                "credit": "Canonical grid packing",
            },
        ]
    }
    (witness_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    reg_manifest = {
        "entries": [
            {
                "n": 325,
                "state": "regularized",
                "view": "views/n-0325-regularized.yaml.gz",
                "same_side": True,
            },
            {"n": 326, "state": "decided-no-better"},
            {"n": 327, "state": "regular-as-published"},
            {"n": 328, "state": "regular-as-published"},
        ]
    }
    (regularized_dir / "regularization-manifest.json").write_text(
        json.dumps(reg_manifest), encoding="utf-8"
    )

    flip_poses = {
        "entries": [
            {"n": 325, "rotate": 90, "flip": True},
            {"n": 326, "rotate": 180, "flip": False},
            {"n": 327, "rotate": 0, "flip": False},
            {"n": 328, "rotate": 0, "flip": False},
        ]
    }
    (regularized_dir / "flip-poses-325-1024.json").write_text(
        json.dumps(flip_poses), encoding="utf-8"
    )

    return (
        witness_dir,
        regularized_dir,
        {
            "w325_house": w325_house["witness"],
            "w325_reg": w325_reg["witness"],
            "w326_house": w326_house["witness"],
            "w327_house": w327_house["witness"],
        },
    )


def test_staged_witness_and_regularized_bundle_fidelity_and_determinism(tmp_path: Path) -> None:
    witness_dir, regularized_dir, fixtures = _stage_synthetic_325_to_328(tmp_path)

    # Parallel and serial loaders must match identically on staged 325..328.
    serial_cases = load_staged_witness_cases(
        witness_dir, first_n=325, max_n=328, regularized_dir=regularized_dir, workers=1
    )
    parallel_cases = load_staged_witness_cases(
        witness_dir, first_n=325, max_n=328, regularized_dir=regularized_dir, workers=2
    )
    assert serial_cases == parallel_cases
    assert [c.n for c in serial_cases] == [325, 326, 327, 328]
    assert all(c.provisional is False for c in serial_cases)

    # Compile full 1..328 bundle (live corpus 1..324 + verified staged 325..328).
    bundle_1 = build_pose_bundle(
        max_n=328,
        witness_dir=witness_dir,
        regularized_dir=regularized_dir,
        workers=1,
    )
    bundle_2 = build_pose_bundle(
        max_n=328,
        witness_dir=witness_dir,
        regularized_dir=regularized_dir,
        workers=2,
    )
    assert bundle_1.files == bundle_2.files
    assert bundle_1.provisional_cases == 0

    meta = bundle_1.meta
    assert meta["max_n"] == 328
    assert [s["file"] for s in meta["shards"]] == ["poses-1-324.bin", "poses-325-328.bin"]

    by_n = {entry["n"]: entry for entry in meta["cases"]}
    for n in range(325, 329):
        assert "provisional" not in by_n[n]

    # n=325: regularized + flip (90, True) default, unflipped house original.
    c325 = by_n[325]
    assert c325["grid"] is False
    assert c325["has_original"] is True
    assert c325["shard"] == 1
    assert c325["orig_shard"] == 1
    assert "Regularized drawing at the published side" in c325["credit"]
    assert "turned to its canonical pose" in c325["credit"]
    assert "Alice Tester 2026" in c325["credit"]
    assert "Packing as published" in c325["orig_credit"]
    assert "turned to its canonical pose" not in c325["orig_credit"]

    # n=326: house + flip (180, False) default, unflipped house original.
    c326 = by_n[326]
    assert c326["grid"] is False
    assert c326["has_original"] is True
    assert "Regularized drawing" not in c326["credit"]
    assert "turned to its canonical pose" in c326["credit"]
    assert "Bob Tester 2026-12-08" in c326["credit"]
    assert "turned to its canonical pose" not in c326["orig_credit"]

    # n=327: house IDENTITY only (no original variant).
    c327 = by_n[327]
    assert c327["grid"] is False
    assert c327["has_original"] is False
    assert "Carol Tester 2026, staged-n327" in c327["credit"]

    # n=328: verified canonical grid -> 0 bytes emitted to poses-325-328.bin!
    c328 = by_n[328]
    assert c328["grid"] is True
    assert "shard" not in c328
    assert "offset" not in c328
    assert c328["has_original"] is False

    # Check exact shard square count: (325 def + 325 orig) + (326 def + 326 orig) + 327 + 0.
    header1, shard1_poses = decode_shard(bundle_1.files["poses-325-328.bin"])
    expected_shard1_squares = 325 * 2 + 326 * 2 + 327
    assert header1.square_count == expected_shard1_squares
    assert meta["shards"][1]["squares"] == expected_shard1_squares

    # Verify exact pose quantization & D4 flip geometry for n=325 (reg+flip vs house+IDENTITY)
    # and n=326 (house+flip vs house+IDENTITY).
    palette = meta["palette"]
    reg325_side, reg325_sq = squares_from_witness(
        fixtures["w325_reg"], pose=Pose(rotate=90, flip=True)
    )
    house325_side, house325_sq = squares_from_witness(fixtures["w325_house"], pose=IDENTITY)
    for offset, side, expected_sq in (
        (c325["offset"], reg325_side, reg325_sq),
        (c325["orig_offset"], house325_side, house325_sq),
    ):
        for actual_q, expected in zip(
            shard1_poses[offset : offset + 325], expected_sq, strict=True
        ):
            cx, cy, theta = dequantize_pose(actual_q, side)
            assert abs(cx - expected.cx) <= side / COORD_MAX
            assert abs(cy - expected.cy) <= side / COORD_MAX
            assert (
                angular_distance_quarter_turn(theta, expected.theta_rad)
                <= QUARTER_TURN / COORD_MAX
            )
            assert palette[actual_q.color_idx] == expected.fill

    # Verify default (regularized+flipped) and original (unflipped house) differ for n=325.
    assert (
        shard1_poses[c325["offset"] : c325["offset"] + 325]
        != shard1_poses[c325["orig_offset"] : c325["orig_offset"] + 325]
    )

    house326_flip_side, house326_flip_sq = squares_from_witness(
        fixtures["w326_house"], pose=Pose(rotate=180, flip=False)
    )
    for actual_q, expected in zip(
        shard1_poses[c326["offset"] : c326["offset"] + 326], house326_flip_sq, strict=True
    ):
        cx, cy, _theta = dequantize_pose(actual_q, house326_flip_side)
        assert abs(cx - expected.cx) <= house326_flip_side / COORD_MAX
        assert abs(cy - expected.cy) <= house326_flip_side / COORD_MAX

    # Verify CLI write + `--check` byte determinism and drift detection.
    out_dir = tmp_path / "staged-bundle-out"
    cli_args = [
        "--output",
        str(out_dir),
        "--max-n",
        "328",
        "--witness-dir",
        str(witness_dir),
        "--regularized-dir",
        str(regularized_dir),
        "--workers",
        "2",
    ]
    assert main(cli_args) == 0
    assert main([*cli_args, "--check"]) == 0
    assert check_pose_bundle(bundle_1, out_dir) == []

    # Mutating 1 byte of shard 1 must fail `--check`.
    shard1_path = out_dir / "poses-325-328.bin"
    mutated = bytearray(shard1_path.read_bytes())
    mutated[-1] ^= 0xFF
    shard1_path.write_bytes(bytes(mutated))
    assert main([*cli_args, "--check"]) == 1


def test_staged_witness_argument_validation(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="cannot combine"):
        build_pose_bundle(max_n=325, witness_dir=tmp_path, preview_evand=tmp_path)
    with pytest.raises(ValueError, match="--regularized-dir requires --witness-dir"):
        build_pose_bundle(max_n=324, regularized_dir=tmp_path)
