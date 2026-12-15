#!/usr/bin/env python3
"""Strict large-n regularization and flip-regularization batch driver.

Usage, from `packing/`, after
`uv run --frozen --all-extras --group dev python -m devtools.regularize_n1024_batch`:

    --witness-dir DIR --output-dir DIR [--n N ...] [--workers 8]
        [--time-limit 20] [--wall-timeout 90] [--near-axis-degrees 0.5]
        [--trust 0.45] [--refine-from V2_DIR [--refine-n N ...]] [--resume]

Applies the repository's exact strict regularization pipeline uniformly to every staged
`Witness/v2` file in `--witness-dir` (zero exemptions, zero `pending` states), honoring
the owner's standing ruling (`think-68js`, 2026-12-09):

1. **Measure house drawing.** Exact house regularity (`census_drawing_regularity.regularity`)
   and full shared side totals (`regularize_evand.contact_partners`), yielding all seven
   measures of `devtools.improvement_rule`.
2. **Fast exact canonical grid detection.** If `side == ceil(sqrt(n))`, every square is
   exact axis-aligned at an exact half-integer centre `(i + 1/2, j + 1/2)` in `[0, k)^2`,
   and `uneven_axis == 0 and near_axis == 0`, classify immediately as `regular-as-published`
   without running the MILP or emitting a view file.
3. **Strong regularization (`regularize_grid_slack/3`) + Cohesive Gravity refinement
   (`regularize_grid_blocks/2`).** On every non-grid witness, run the exact maintained
   `devtools.regularize_grid_slack` pipeline at the witness's own exact side (`s_W`, over
   `Q` or the witness's number field `Q(alpha)`): near-axis straightening, HiGHS
   coincidence MILP preserving existing house and stage contacts, elastic flush
   re-placement LP (with exact penetration margin retry), and exact re-solve. Short-circuits
   when zero squares move or straighten on an already exact-verified witness. Whenever
   `grid_slack/3` yields no admitted view — or its admitted view still leaves light, uneven,
   or near-axis squares — also run `devtools.regularize_grid_blocks` (fast continuous IRL1
   LP + independent 1D X/Y-lattice group decomposition over `Q` or `Q(alpha)`) and keep the
   stronger admitted view under `improvement_rule`.
4. **Two-route exact verification and strict improvement rule.** Any candidate view is
   schema-validated as `Witness/v2`, decided on BOTH maintained exact routes
   (`sqpack.witness.exact_verify` and `check_rational_witness_independent` /
   `check_algebraic_witness_independent` via `register_regularized_bounds.decide_view`),
   checked for exact `view_side <= witness_side`, checked for zero per-square contact
   regressions (Policy Row 7), and judged strictly by `devtools.improvement_rule.judge`.
5. **Fallback axis-components pass (`regularize_axis_components/2`).** If neither strong
   pass yields an admitted view and the witness still has `uneven_axis > 0` or
   `near_axis > 0`, run `devtools.regularize_axis_components.regularize` and apply the same
   two-route exact verification and strict improvement gate.
6. **Strict resting state.** Every count lands in one of `default_drawings.RESTING`:
   `regularized` (compressed `views/n-NNNN-regularized.yaml.gz` written),
   `regular-as-published` (`uneven_axis == 0 and near_axis == 0` with no admitted
   improvement), or `decided-no-better` (strong regularizer ran cleanly and found no
   admitted improving view). `pending` is always 0.
7. **Flip regularization (all counts).** Run `devtools.flip_regularization.decide` on the
   chosen default picture's binary64 squares to determine the canonical D4 `Pose(rotate,
   flip)`, `decided_by` stage, and quadrant weights.

Per-count receipts are written atomically to `per_n/n-NNNN.json` immediately on completion
so `--resume` is crash-safe and incremental, then aggregated into deterministic
`regularization-manifest.json` and `flip-poses-325-1024.json` (in the exact
`packing.squares:FlipRegularization/v1` schema).
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import re
import shutil
import signal
import time
from collections.abc import Iterator, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import contextmanager
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from types import FrameType
from typing import Any

import numpy as np
from strif import atomic_output_file

from devtools import census_drawing_regularity as census
from devtools import check_algebraic_witness_independent as algebraic
from devtools import check_rational_witness_independent as independent
from devtools import default_drawings as defaults
from devtools import exact_scalars as scalars
from devtools import flip_regularization as flip
from devtools import improvement_rule
from devtools import register_regularized_bounds as rrb
from devtools import regularize_axis_components as axis
from devtools import regularize_evand as driver
from devtools import regularize_grid_blocks as blocks
from devtools import regularize_grid_slack as grid
from devtools import regularize_same_side as same
from devtools.build_known_best_atlas import frame_from_witness
from sqpack import retained_json
from sqpack.witness import exact_verify, validate_witness_document, witness_document
from sqpack.yamlio import load_yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
WITNESS_SCHEMA = ROOT / "witnesses/witness.schema.yaml"
FORBIDDEN_OUTPUT_ROOTS = (ROOT / "witnesses", ROOT / "atlas")

MANIFEST_CONTRACT = "packing.squares:RegularizeBatchManifest/v1"
MANIFEST_FILENAME = "regularization-manifest.json"
FLIP_FILENAME = "flip-poses-325-1024.json"
GENERATOR_CMD = "python -m devtools.regularize_n1024_batch"

DEFAULT_WORKERS = 8
DEFAULT_TIME_LIMIT = 20.0
DEFAULT_WALL_TIMEOUT = 90.0
DEFAULT_NEAR_AXIS_DEGREES = grid.NEAR_AXIS_DEGREES
DEFAULT_TRUST = grid.TRUST
BLOCKS_TIMEOUT_CAP = 180.0
AXIS_FALLBACK_TIMEOUT_CAP = 120.0
LARGE_N_ANCHORED_THRESHOLD = 400

RESTING_STATES = frozenset(defaults.RESTING)
WITNESS_FILE_PATTERN = re.compile(r"^n-(\d+)\.yaml(?:\.gz)?$")
SUMMARY_MEASURES = ("uneven_axis", "near_axis", "light_axis", "house_total", "stage_total")
HALF = Fraction(1, 2)


class BatchError(ValueError):
    """Configuration or input error for the batch regularization driver."""


class _CountWallTimeoutError(TimeoutError):
    """Per-count wall-clock timeout expired."""


@dataclass(frozen=True)
class BatchConfig:
    """Parameters governing a strict large-n regularization batch."""

    near_axis_degrees: float = DEFAULT_NEAR_AXIS_DEGREES
    trust: float = DEFAULT_TRUST
    time_limit: float = DEFAULT_TIME_LIMIT
    wall_timeout: float = DEFAULT_WALL_TIMEOUT
    workers: int = DEFAULT_WORKERS
    resume: bool = False

    def __post_init__(self) -> None:
        if not (math.isfinite(self.near_axis_degrees) and self.near_axis_degrees > 0):
            raise BatchError(f"near_axis_degrees must be positive: {self.near_axis_degrees}")
        if not (math.isfinite(self.trust) and self.trust > 0):
            raise BatchError(f"trust must be positive: {self.trust}")
        if not (math.isfinite(self.time_limit) and self.time_limit > 0):
            raise BatchError(f"time_limit must be positive: {self.time_limit}")
        if not (math.isfinite(self.wall_timeout) and self.wall_timeout > 0):
            raise BatchError(f"wall_timeout must be positive: {self.wall_timeout}")
        if self.workers < 1:
            raise BatchError(f"workers must be at least 1: {self.workers}")


@dataclass(frozen=True)
class DrawingMetrics:
    """House renderer regularity and contact metrics for one witness or view."""

    measures: dict[str, int]
    house_histogram: list[int]
    stage_histogram: list[int]
    partners: dict[str, list[list[str]]]
    axis: int
    variation: int


@dataclass(frozen=True)
class CandidateEvaluation:
    """Result of validating, verifying, and judging a candidate regularized view."""

    generator: str
    admitted: bool
    reason: str
    view: dict[str, Any]
    view_text: str
    routes: dict[str, Any]
    measures: dict[str, int]
    house_histogram: list[int]
    stage_histogram: list[int]
    better: list[str]
    worse: list[str]
    per_square_regressions: int
    side_relation: str
    seam_relocation_admitted: bool = False
    admitted_seam_relocations: int = 0


def _expire(_signum: int, _frame: FrameType | None) -> None:
    raise _CountWallTimeoutError


@contextmanager
def _wall_timer(seconds: float | None) -> Iterator[None]:
    """Enforce a per-count POSIX wall-clock ceiling while restoring any prior alarm."""
    if seconds is None:
        yield
        return
    previous_timer = signal.getitimer(signal.ITIMER_REAL)
    previous_handler = signal.signal(signal.SIGALRM, _expire)
    try:
        signal.setitimer(signal.ITIMER_REAL, seconds)
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)
        signal.setitimer(signal.ITIMER_REAL, *previous_timer)


def guard_output_dir(output_dir: Path) -> Path:
    """Refuse to write derived batch outputs under `witnesses/` or `atlas/`."""
    resolved = output_dir.resolve()
    for forbidden in FORBIDDEN_OUTPUT_ROOTS:
        if resolved.is_relative_to(forbidden.resolve()):
            raise BatchError(f"refusing to write batch outputs under {forbidden}")
    return resolved


def discover_witnesses(
    witness_dir: Path, counts: Sequence[int] | None = None
) -> dict[int, Path]:
    """Discover `n-NNNN.yaml` / `n-NNNN.yaml.gz` files in `witness_dir`, sorted by n."""
    if not witness_dir.is_dir():
        raise BatchError(f"witness directory does not exist: {witness_dir}")
    found: dict[int, Path] = {}
    for path in sorted(witness_dir.iterdir()):
        if not path.is_file():
            continue
        match = WITNESS_FILE_PATTERN.fullmatch(path.name)
        if match is None:
            continue
        n = int(match.group(1))
        if n not in found or (found[n].suffix == ".gz" and path.suffix == ".yaml"):
            found[n] = path
    if counts is not None:
        wanted = sorted(set(counts))
        missing = [n for n in wanted if n not in found]
        if missing:
            raise FileNotFoundError(
                f"missing witness files in {witness_dir} for n = {', '.join(map(str, missing))}"
            )
        return {n: found[n] for n in wanted}
    if not found:
        raise BatchError(f"no Witness/v2 files matching n-NNNN.yaml(.gz) in {witness_dir}")
    return dict(sorted(found.items()))


def load_witness_dict(path: Path) -> dict[str, Any]:
    """Read and schema-validate one `Witness/v2` file (`.yaml` or `.yaml.gz`)."""
    raw = path.read_bytes()
    text = (gzip.decompress(raw) if path.suffix == ".gz" else raw).decode("utf-8")
    document = load_yaml(text)
    validate_witness_document(document, path=path, fallback_schema=WITNESS_SCHEMA)
    if not isinstance(document, dict) or not isinstance(document.get("witness"), dict):
        raise BatchError(f"{path} is not a valid Witness/v2 document")
    return dict(document["witness"])


def measure_drawing(witness: Mapping[str, Any]) -> DrawingMetrics:
    """Measure all seven `improvement_rule.MEASURES` using the maintained evaluators."""
    shape = census.regularity(witness)
    partners = driver.contact_partners(witness)
    house_hist = driver.histogram(partners["house"])
    stage_hist = driver.histogram(partners["stage"])
    measures = {
        "light_axis": int(shape["light_axis"]),
        "uneven_axis": int(shape["uneven_axis"]),
        "near_axis": int(shape["near_axis"]),
        "classes": int(shape["classes"]),
        "hues": int(shape["hues"]),
        "house_total": driver.total_contacts(house_hist),
        "stage_total": driver.total_contacts(stage_hist),
    }
    return DrawingMetrics(
        measures=measures,
        house_histogram=house_hist,
        stage_histogram=stage_hist,
        partners=partners,
        axis=int(shape["axis"]),
        variation=int(shape["variation"]),
    )


def witness_float_squares(
    witness: Mapping[str, Any],
) -> tuple[list[list[tuple[float, float]]], float]:
    """Convert any `Witness/v2` to binary64 corner polygons and container side for flip."""
    frame = frame_from_witness(dict(witness))
    side = float(frame.container_side.projected)
    squares = [
        [(float(pt.x.projected), float(pt.y.projected)) for pt in sq.corners]
        for sq in frame.squares
    ]
    return squares, side


def is_canonical_grid(witness: Mapping[str, Any], metrics: DrawingMetrics) -> bool:
    """Exact canonical integer grid detection (`side == ceil(sqrt(n))`, integer grid cells).

    Returns True iff the witness is rational, unit-square, has exact side `k = ceil(sqrt(n))`,
    zero uneven and zero near-axis squares, every square is exact axis-aligned, and all `n`
    squares sit at distinct half-integer centres `(i + 1/2, j + 1/2)` with `0 <= i, j < k`.
    """
    n = int(witness["n"])
    if (
        witness["scalar"]["kind"] != "rational"
        or witness.get("square_size") != "1"
        or metrics.measures["uneven_axis"] != 0
        or metrics.measures["near_axis"] != 0
        or n < 1
    ):
        return False
    k = math.isqrt(n - 1) + 1
    try:
        frame = same.exact_frame(witness, number_field=True)
    except same.SameSideError:
        return False
    if not isinstance(frame.side, Fraction) or frame.side != Fraction(k):
        return False
    seen: set[tuple[int, int]] = set()
    for (cx, cy), rotation in zip(frame.centers, frame.rotations, strict=True):
        gx, gy = cx - HALF, cy - HALF
        if (
            grid.canonical(rotation) != same.AXIS
            or gx.denominator != 1
            or gy.denominator != 1
            or not (0 <= gx.numerator < k and 0 <= gy.numerator < k)
        ):
            return False
        seen.add((gx.numerator, gy.numerator))
    return len(seen) == n


def _compare_exact_sides(
    witness: Mapping[str, Any], view: Mapping[str, Any]
) -> tuple[bool, bool, str]:
    """Compare candidate `view` side against `witness` side exactly."""
    view_field = scalars.field_of(view)
    view_side = scalars.parse(view["side"], view_field)
    wit_kind = str(witness["scalar"]["kind"])
    if wit_kind in {"rational", scalars.NUMBER_FIELD}:
        wit_side = scalars.parse(witness["side"], scalars.field_of(witness))
    else:
        wit_side = Fraction(str(witness["side"]))
    order = scalars.compare(view_side, wit_side)
    if order < 0:
        return True, False, "smaller"
    if order > 0:
        return False, True, "larger"
    return False, False, "same"


def verify_both_routes(view: Mapping[str, Any]) -> dict[str, Any]:
    """Decide one view on BOTH maintained exact routes using exact GMP rationals over Q.

    Route 1 is `sqpack.witness.exact_verify(..., rational_backend="gmp")`; Route 2 is
    `check_algebraic_witness_independent.check_witness` over a number field or
    `check_rational_witness_independent.check_squares(..., rational_backend="gmp")` over Q.
    """
    started = time.perf_counter()
    first, report = exact_verify(dict(view), rational_backend="gmp")
    first_seconds = time.perf_counter() - started
    side, corners = rrb.corners_of(view)
    started = time.perf_counter()
    if scalars.field_of(view) is not None:
        second = algebraic.check_witness(view)
    else:
        second = independent.check_squares(corners, side, rational_backend="gmp")
    second_seconds = time.perf_counter() - started
    return {
        "exact_verify": {
            "passed": bool(report.valid),
            "pairs_tested": int(first["pairs_tested"]),
            "touching_pairs": int(report.touching_pairs),
            "container_contacts": int(report.container_contacts),
            "minimum_containment_clearance": str(first["minimum_containment_clearance"]),
            "minimum_best_pair_gap": str(first["minimum_best_pair_gap"]),
            "failures": len(first["failures"]),
            "seconds": round(first_seconds, 3),
        },
        "independent": {
            "passed": bool(second["verification_passed"]),
            "pairs_tested": int(second["pairs_tested"]),
            "minimum_containment_clearance": str(second["minimum_containment_clearance"]),
            "minimum_best_pair_gap": str(second["minimum_best_pair_gap"]),
            "failures": len(second["failures"]),
            "seconds": round(second_seconds, 3),
        },
    }


def evaluate_candidate(
    witness: Mapping[str, Any],
    house_metrics: DrawingMetrics,
    candidate: Mapping[str, Any],
    *,
    generator: str,
    preverified_routes: Mapping[str, Any] | None = None,
) -> CandidateEvaluation:
    """Validate, run both exact routes, check side <= witness, and apply improvement_rule."""
    n = int(witness["n"])
    text = witness_document(dict(candidate))
    parsed_doc = load_yaml(text)
    validate_witness_document(
        parsed_doc,
        path=Path(f"n-{n:04d}-regularized.yaml"),
        fallback_schema=WITNESS_SCHEMA,
    )
    parsed_view: dict[str, Any] = dict(parsed_doc["witness"])
    if (
        preverified_routes is not None
        and parsed_view["side"] == candidate["side"]
        and parsed_view["squares"] == candidate["squares"]
    ):
        verdicts = dict(preverified_routes)
    else:
        verdicts = verify_both_routes(parsed_view)
    exact_ok = bool(verdicts["exact_verify"]["passed"])
    indep_ok = bool(verdicts["independent"]["passed"])
    both_routes = exact_ok and indep_ok

    smaller, larger, relation = _compare_exact_sides(witness, parsed_view)
    view_metrics = measure_drawing(parsed_view)
    ids = [square["id"] for square in witness["squares"]]
    per_sq_regs = driver.regressions(house_metrics.partners, view_metrics.partners, ids)

    house_verified = (witness.get("claim") or {}).get("coordinate_provenance") == "verified"
    gains, worse = improvement_rule.compare(view_metrics.measures, house_metrics.measures)
    judgement = improvement_rule.judge(
        gains,
        worse,
        smaller=smaller,
        larger=larger,
        exact_gain=(not house_verified) and both_routes,
    )
    disallowed_regs = improvement_rule.disallowed_row7_regressions(
        per_sq_regs, house_metrics.measures, view_metrics.measures, judgement
    )
    seam_ok = bool(per_sq_regs) and not disallowed_regs

    if not both_routes:
        admitted, reason = False, defaults.ROUTE_REFUSED
    elif larger:
        admitted, reason = False, "view side exceeds witness side"
    elif disallowed_regs:
        admitted = False
        reason = f"Policy Row 7: {len(disallowed_regs)} per-square contact regressions"
    elif not judgement.improves:
        admitted, reason = False, judgement.reason
    else:
        admitted = True
        reason = f"better on {', '.join(judgement.better)}"

    return CandidateEvaluation(
        generator=generator,
        admitted=admitted,
        reason=reason,
        view=parsed_view,
        view_text=text,
        routes={
            "exact_verify": verdicts["exact_verify"],
            "independent": verdicts["independent"],
        },
        measures=view_metrics.measures,
        house_histogram=view_metrics.house_histogram,
        stage_histogram=view_metrics.stage_histogram,
        better=list(judgement.better),
        worse=list(judgement.worse),
        per_square_regressions=len(disallowed_regs),
        seam_relocation_admitted=seam_ok,
        admitted_seam_relocations=len(per_sq_regs) if seam_ok else 0,
        side_relation=relation,
    )


def _exact_view_gmp(
    witness: Mapping[str, Any],
    frame: same.Frame,
    poses: Sequence[same.GeneratorPose],
    changed: set[int],
) -> tuple[dict[str, Any] | None, dict[str, Any], dict[str, Any] | None]:
    """Run `regularize_grid_slack`'s exact re-solve variants, deciding via GMP two-route."""
    started = time.perf_counter()
    view_id = grid.regularized_id(witness)
    report: dict[str, Any] = {
        "relation": "same",
        "side": same.literal(frame.side),
        "settled": [],
    }
    matched = same.match_rotations(frame, poses, own=True)
    tight = same.tight_rows(frame, poses, matched)
    report["tight"] = len(tight)
    keys = {row.priority for row in tight}
    watched = [
        row
        for row in same.tight_rows(frame, poses, matched, tight=grid.WATCH)
        if row.priority not in keys
    ]
    high_prec = (
        frame.kind == "rational"
        and isinstance(frame.side, Fraction)
        and max(frame.side.numerator.bit_length(), frame.side.denominator.bit_length()) > 256
    )
    if high_prec or int(witness["n"]) >= LARGE_N_ANCHORED_THRESHOLD:
        order: tuple[str, ...] = (*grid.ANCHORED, "witness-contacts", "all-tight")
    elif frame.kind in ("rational", scalars.NUMBER_FIELD):
        order = ("witness-contacts", "all-tight", *grid.ANCHORED)
    else:
        order = ("all-tight", "witness-contacts", *grid.ANCHORED)
    report["watched"] = len(watched)
    tried: list[grid.Settled] = []
    for rows_mode in order:
        variant = grid.settle_variant(
            rows_mode,
            frame=frame,
            poses=poses,
            matched=matched,
            tight=tight,
            watched=watched,
            changed=changed,
        )
        tried.append(variant)
        report["settled"].append(variant.record)
        if variant.refusal is not None:
            continue
        try:
            document = same.same_side_witness(
                witness, frame, variant.centers, matched, view_id=view_id
            )
        except ValueError as error:
            variant.refusal = variant.record["refusal"] = f"literal-too-long: {error}"
            continue
        verdicts = verify_both_routes(document)
        variant.record["verdicts"] = verdicts
        if not (verdicts["exact_verify"]["passed"] and verdicts["independent"]["passed"]):
            variant.refusal = variant.record["refusal"] = (
                "overlap: an exact route refuses the re-solved pose"
            )
            continue
        solution = variant.solution
        document["claim"]["coordinate_provenance"] = "verified"
        document["certificate"] = {
            "side_relation": "same",
            "derived_from": witness["id"],
            "exact_frame": {"kind": frame.kind, "derivation": frame.derivation},
            "resolve": {
                "tool": (
                    "devtools.regularize_same_side's parts, in devtools.regularize_grid_slack"
                ),
                "mode": "relax",
                "rows": variant.rows,
                "rows_used": len(solution.used),
                "rows_left_open": variant.record["left_open"],
                "rows_relaxed": len(solution.relaxed),
                "free_coordinates": len(solution.free_columns),
                "anchored_squares": variant.record["anchored"],
            },
            "replay": "uv run --frozen packing-witness verify <this file>",
        }
        report["verdicts"] = verdicts
        report["seconds"] = round(time.perf_counter() - started, 2)
        return document, report, verdicts

    report["seconds"] = round(time.perf_counter() - started, 2)
    report["refusal"] = "; ".join(f"{v.rows}: {v.refusal}" for v in tried)
    return None, report, None


def _grid_attempt_direct(
    witness: Mapping[str, Any],
    frame: same.Frame,
    settings: grid.Settings,
    *,
    freeze: bool,
    house_verified: bool,
) -> tuple[dict[str, Any] | None, dict[str, Any], dict[str, Any] | None]:
    """Run one `regularize_grid_slack` attempt directly on `frame` at `s_W`.

    Reuses `regularize_grid_slack`'s exact straightening, coincidence MILP, elastic flush
    LP, and exact re-solve without consulting `known-best/` or `frontier/cases/`. When zero
    squares move or straighten on an already exact-verified witness, skips exact elimination
    because the pose is identical to the witness.
    """
    started = time.perf_counter()
    record: dict[str, Any] = {"relation": "same", "frozen_tilted": freeze}
    snaps, unsnapped, tilts = grid.choose_snaps(witness, frame, settings, freeze=freeze)
    record["straightened"] = [
        {"square": index + 1, "degrees": round(tilts[index], 6)} for index in snaps
    ]
    record["not_straightened"] = [
        {"square": index + 1, "degrees": round(tilts[index], 6)} for index in unsnapped
    ]
    g = grid.geometry(frame, snaps, freeze=freeze)
    kept = grid.kept_contacts(witness, g)
    record["kept_rows"] = len(kept.rows.entries)
    record["unstated_contacts"] = kept.unstated
    placement = grid.place(g, kept.rows, settings, source=witness)
    record["placement"] = {
        "status": placement.status,
        "objective": placement.objective,
        "dual_bound": placement.bound,
        "coincidences": len(placement.chosen),
        "seconds": round(placement.seconds, 2),
        **placement.detail,
    }
    if placement.status != "placed" or placement.x is None or placement.y is None:
        record["refusal"] = f"placement: {placement.status}"
        record["seconds"] = round(time.perf_counter() - started, 2)
        return None, record, None

    moves = np.hypot(np.asarray(placement.x) - g.x0, np.asarray(placement.y) - g.y0)
    record["float_moves"] = {
        "max": float(moves.max()),
        "moved_beyond_1e-6": int((moves > 1e-6).sum()),
    }
    poses, changed = grid.float_poses(frame, g, placement)
    record["changed_squares"] = len(changed)
    if not changed and house_verified:
        record["status"] = "no-change"
        record["refusal"] = "no squares moved or straightened"
        record["seconds"] = round(time.perf_counter() - started, 2)
        return None, record, None

    view, exact_report, verdicts = _exact_view_gmp(witness, frame, poses, changed)
    if (
        view is None
        and "penetrated:" in str(exact_report.get("refusal") or "")
        and settings.contact_mode == grid.CONTACT_MODE_PAIR
        and not settings.disjunctive_corners
    ):
        widened = grid.replace_flush(
            g,
            kept.rows,
            placement.chosen,
            settings,
            separation_margin=grid.REPAIR_LP_MARGIN,
        )
        if widened.status == "placed" and widened.x is not None and widened.y is not None:
            repaired_poses, repaired_changed = grid.float_poses(frame, g, widened)
            repaired_view, repaired_report, repaired_verdicts = _exact_view_gmp(
                witness, frame, repaired_poses, repaired_changed
            )
            if repaired_view is not None:
                record["placement"]["lp_margin_repair"] = grid.REPAIR_LP_MARGIN
                record["placement"]["lp_margin_dropped"] = widened.detail.get("dropped", 0)
                record["changed_squares"] = len(repaired_changed)
                view, exact_report, verdicts = (
                    repaired_view,
                    repaired_report,
                    repaired_verdicts,
                )
    record["exact"] = exact_report
    if view is None:
        record["refusal"] = exact_report.get("refusal")
        record["seconds"] = round(time.perf_counter() - started, 2)
        return None, record, None

    certificate = view.setdefault("certificate", {})
    certificate.update(
        kind="regularized-view",
        label="regularized",
        generator=grid.GENERATOR,
        straightened=[index + 1 for index in snaps],
        frozen_tilted=freeze,
        method=grid.METHOD,
    )
    record["seconds"] = round(time.perf_counter() - started, 2)
    return view, record, verdicts


def run_grid_slack_pass(
    witness: Mapping[str, Any],
    house_metrics: DrawingMetrics,
    config: BatchConfig,
    *,
    house_verified: bool,
) -> tuple[CandidateEvaluation | None, dict[str, Any]]:
    """Run `regularize_grid_slack/3` on an arbitrary witness under a wall-clock timeout."""
    started = time.perf_counter()
    settings = grid.Settings(
        near_axis_degrees=config.near_axis_degrees,
        trust=config.trust,
        time_limit=config.time_limit,
    )
    report: dict[str, Any] = {
        "generator": grid.GENERATOR,
        "settings": {
            "near_axis_degrees": config.near_axis_degrees,
            "trust": config.trust,
            "time_limit": config.time_limit,
            "wall_timeout": config.wall_timeout,
        },
        "attempts": [],
        "timed_out": False,
    }
    try:
        with _wall_timer(config.wall_timeout):
            try:
                frame = same.exact_frame(witness, number_field=True)
            except same.SameSideError as error:
                report["refusal"] = f"no-exact-frame: {error.detail}"
                report["seconds"] = round(time.perf_counter() - started, 2)
                return None, report

            for freeze in (False, True):
                view, attempt_rec, verdicts = _grid_attempt_direct(
                    witness, frame, settings, freeze=freeze, house_verified=house_verified
                )
                report["attempts"].append(attempt_rec)
                if view is not None:
                    evaluation = evaluate_candidate(
                        witness,
                        house_metrics,
                        view,
                        generator=grid.GENERATOR,
                        preverified_routes=verdicts,
                    )
                    attempt_rec["evaluation"] = {
                        "admitted": evaluation.admitted,
                        "reason": evaluation.reason,
                        "better": evaluation.better,
                        "worse": evaluation.worse,
                        "per_square_regressions": evaluation.per_square_regressions,
                        "side_relation": evaluation.side_relation,
                        "measures": evaluation.measures,
                    }
                    if evaluation.admitted:
                        report["seconds"] = round(time.perf_counter() - started, 2)
                        return evaluation, report
                elif attempt_rec.get("status") == "no-change" and not freeze:
                    # Freezing tilted squares only restricts freedom; if unrestricted moved
                    # nothing, freezing cannot move anything either.
                    break
    except _CountWallTimeoutError:
        report["timed_out"] = True
        report["refusal"] = f"wall-clock timeout after {config.wall_timeout:g}s"
    except (grid.GridSlackError, same.SameSideError) as error:
        report["refusal"] = f"grid-slack refused: {error}"

    if "refusal" not in report:
        report["refusal"] = (
            "; ".join(
                f"freeze={attempt['frozen_tilted']}: "
                f"{attempt.get('evaluation', {}).get('reason') or attempt.get('refusal')}"
                for attempt in report["attempts"]
            )
            or "no view"
        )
    report["seconds"] = round(time.perf_counter() - started, 2)
    return None, report


def run_grid_blocks_pass(
    witness: Mapping[str, Any],
    house_metrics: DrawingMetrics,
    config: BatchConfig,
    *,
    wall_timeout: float,
    start_view: Mapping[str, Any] | None = None,
) -> tuple[CandidateEvaluation | None, dict[str, Any]]:
    """Run `regularize_grid_blocks/2` (Cohesive Gravity + 1D lattices) under a wall timer."""
    started = time.perf_counter()
    blocks_trust = min(config.trust, blocks.TRUST)
    blocks_time_limit = min(config.time_limit, wall_timeout)
    report: dict[str, Any] = {
        "generator": blocks.ALGORITHM,
        "from_current": start_view is not None,
        "settings": {
            "near_axis_degrees": config.near_axis_degrees,
            "trust": blocks_trust,
            "time_limit": blocks_time_limit,
            "wall_timeout": wall_timeout,
        },
        "timed_out": False,
    }
    try:
        with _wall_timer(wall_timeout):
            active = witness if start_view is None else start_view
            origin = None if start_view is None else witness
            view, blocks_report = blocks.regularize(
                active,
                near_axis_degrees=config.near_axis_degrees,
                trust=blocks_trust,
                time_limit=blocks_time_limit,
                source_witness=origin,
            )
            report["status"] = blocks_report.get("status")
            if "blocks" in blocks_report:
                report["blocks"] = blocks_report["blocks"]
            if view is None:
                report["refusal"] = blocks_report.get("refusal") or "no view"
                report["seconds"] = round(time.perf_counter() - started, 2)
                return None, report
            evaluation = evaluate_candidate(
                witness,
                house_metrics,
                view,
                generator=blocks.ALGORITHM,
                preverified_routes=blocks_report.get("routes"),
            )
            report["evaluation"] = {
                "admitted": evaluation.admitted,
                "reason": evaluation.reason,
                "better": evaluation.better,
                "worse": evaluation.worse,
                "per_square_regressions": evaluation.per_square_regressions,
                "seam_relocation_admitted": evaluation.seam_relocation_admitted,
                "admitted_seam_relocations": evaluation.admitted_seam_relocations,
                "side_relation": evaluation.side_relation,
                "measures": evaluation.measures,
            }
            report["seconds"] = round(time.perf_counter() - started, 2)
            if evaluation.admitted:
                return evaluation, report
            report["refusal"] = evaluation.reason
            return None, report
    except _CountWallTimeoutError:
        report["timed_out"] = True
        report["refusal"] = f"wall-clock timeout after {wall_timeout:g}s"
    except blocks.GridBlocksError as error:
        report["refusal"] = f"grid-blocks refused: {error}"
    report["seconds"] = round(time.perf_counter() - started, 2)
    return None, report


def _candidate_rank(evaluation: CandidateEvaluation) -> tuple[int, ...]:
    """Deterministic tie-breaking rank among already-admitted views (smaller is better)."""
    m = evaluation.measures
    side_rank = 0 if evaluation.side_relation == "smaller" else 1
    return (
        side_rank,
        m["light_axis"] + m["near_axis"],
        m["uneven_axis"] + m["near_axis"],
        m["near_axis"],
        -m["house_total"],
        -m["stage_total"],
        m["hues"],
        m["classes"],
    )


def prefer_candidate(challenger: CandidateEvaluation, incumbent: CandidateEvaluation) -> bool:
    """Return True iff `challenger` should replace an already-admitted `incumbent` view."""
    gains, worse = improvement_rule.compare(challenger.measures, incumbent.measures)
    if gains and not worse:
        return True
    if worse and not gains:
        return False
    return _candidate_rank(challenger) < _candidate_rank(incumbent)


def run_axis_components_pass(
    witness: Mapping[str, Any],
    house_metrics: DrawingMetrics,
    *,
    source_path: str,
    wall_timeout: float,
) -> tuple[CandidateEvaluation | None, dict[str, Any]]:
    """Secondary pass with `regularize_axis_components/2` on an arbitrary witness."""
    started = time.perf_counter()
    report: dict[str, Any] = {
        "generator": axis.ALGORITHM,
        "timed_out": False,
    }
    try:
        with _wall_timer(wall_timeout):
            axis_report, view = axis.regularize(dict(witness), source_path=source_path)
            changed = int(axis_report["regularization"]["changed_squares"])
            report["changed_squares"] = changed
            report["residual_regressions"] = int(
                axis_report["regularization"]["non_regression"]["residual_regressions"]
            )
            if changed == 0:
                report["status"] = "no-change"
                report["refusal"] = "no squares changed"
                report["seconds"] = round(time.perf_counter() - started, 2)
                return None, report
            evaluation = evaluate_candidate(
                witness, house_metrics, view, generator=axis.ALGORITHM
            )
            report["evaluation"] = {
                "admitted": evaluation.admitted,
                "reason": evaluation.reason,
                "better": evaluation.better,
                "worse": evaluation.worse,
                "per_square_regressions": evaluation.per_square_regressions,
                "side_relation": evaluation.side_relation,
                "measures": evaluation.measures,
            }
            report["seconds"] = round(time.perf_counter() - started, 2)
            if evaluation.admitted:
                return evaluation, report
            report["refusal"] = evaluation.reason
            return None, report
    except _CountWallTimeoutError:
        report["timed_out"] = True
        report["refusal"] = f"wall-clock timeout after {wall_timeout:g}s"
    except axis.RegularizeError as error:
        report["refusal"] = f"{error.kind}: {error}"
    report["seconds"] = round(time.perf_counter() - started, 2)
    return None, report


def _receipt_path(output_dir: Path, n: int) -> Path:
    return output_dir / "per_n" / f"n-{n:04d}.json"


def _view_path(output_dir: Path, n: int) -> Path:
    return output_dir / "views" / f"n-{n:04d}-regularized.yaml.gz"


def _witness_identity(witness: Mapping[str, Any], witness_path: Path) -> dict[str, str | None]:
    source = witness.get("source") or {}
    return {
        "id": str(witness["id"]),
        "source": None if source.get("key") is None else str(source["key"]),
        "path": None if source.get("path") is None else str(source["path"]),
        "revision": None if source.get("revision") is None else str(source["revision"]),
        "side": str(witness["side"]),
        "scalar_kind": str(witness["scalar"]["kind"]),
        "witness_file": witness_path.name,
    }


def _load_settled_receipt(
    n: int, witness: Mapping[str, Any], output_dir: Path
) -> dict[str, Any] | None:
    """Return an existing settled receipt if valid, matching `witness`, and complete."""
    path = _receipt_path(output_dir, n)
    if not path.is_file():
        return None
    try:
        receipt = json.loads(path.read_text(encoding="utf-8"))
    except OSError, ValueError:
        return None
    if (
        not isinstance(receipt, dict)
        or receipt.get("n") != n
        or receipt.get("state") not in RESTING_STATES
        or not isinstance(receipt.get("flip"), dict)
    ):
        return None
    recorded_wit = receipt.get("witness") or {}
    if recorded_wit.get("side") != str(witness["side"]) or recorded_wit.get("id") != str(
        witness["id"]
    ):
        return None
    if (
        receipt.get("state") == defaults.REGULARIZED_STATE
        and not _view_path(output_dir, n).is_file()
    ):
        return None
    return receipt


def _write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with atomic_output_file(path) as temporary:
        temporary.write_bytes(data)


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with atomic_output_file(path) as temporary:
        temporary.write_text(text, encoding="utf-8")


def regularize_one(
    n: int, witness_path: Path, output_dir: Path, config: BatchConfig
) -> dict[str, Any]:
    """Run the full strict regularization and flip pipeline on one witness and save receipt."""
    started = time.perf_counter()
    witness = load_witness_dict(witness_path)
    if int(witness["n"]) != n:
        raise BatchError(f"{witness_path} declares n={witness['n']}, expected {n}")

    if config.resume:
        cached = _load_settled_receipt(n, witness, output_dir)
        if cached is not None:
            return cached

    house_metrics = measure_drawing(witness)
    house_verified = (witness.get("claim") or {}).get("coordinate_provenance") == "verified"
    canonical_grid = is_canonical_grid(witness, house_metrics)

    admitted: CandidateEvaluation | None = None
    grid_report: dict[str, Any] | None = None
    blocks_report: dict[str, Any] | None = None
    axis_report: dict[str, Any] | None = None

    if not canonical_grid:
        admitted, grid_report = run_grid_slack_pass(
            witness, house_metrics, config, house_verified=house_verified
        )
        needs_blocks = admitted is None or (
            admitted.measures["light_axis"] > 0
            or admitted.measures["uneven_axis"] > 0
            or admitted.measures["near_axis"] > 0
        )
        if needs_blocks and (
            house_metrics.measures["light_axis"] > 0
            or house_metrics.measures["uneven_axis"] > 0
            or house_metrics.measures["near_axis"] > 0
        ):
            blocks_timeout = min(config.wall_timeout, BLOCKS_TIMEOUT_CAP)
            blocks_eval, blocks_report = run_grid_blocks_pass(
                witness,
                house_metrics,
                config,
                wall_timeout=blocks_timeout,
                start_view=None if admitted is None else admitted.view,
            )
            if blocks_eval is not None and (
                admitted is None or prefer_candidate(blocks_eval, admitted)
            ):
                admitted = blocks_eval
        if admitted is None and (
            house_metrics.measures["uneven_axis"] > 0 or house_metrics.measures["near_axis"] > 0
        ):
            axis_timeout = min(config.wall_timeout, AXIS_FALLBACK_TIMEOUT_CAP)
            admitted, axis_report = run_axis_components_pass(
                witness,
                house_metrics,
                source_path=witness_path.name,
                wall_timeout=axis_timeout,
            )

    view_file = _view_path(output_dir, n)
    if admitted is not None:
        state = defaults.REGULARIZED_STATE
        drawn = flip.VIEW
        generator: str | None = admitted.generator
        compressed = gzip.compress(admitted.view_text.encode("utf-8"), mtime=0)
        _write_bytes(view_file, compressed)
        view_rel: str | None = f"views/{view_file.name}"
        after_measures = admitted.measures
        after_house_hist = admitted.house_histogram
        after_stage_hist = admitted.stage_histogram
        why = f"admitted {admitted.generator} view ({admitted.reason})"
        chosen_witness: Mapping[str, Any] = admitted.view
    else:
        view_file.unlink(missing_ok=True)
        drawn = flip.HOUSE
        generator = None
        view_rel = None
        after_measures = house_metrics.measures
        after_house_hist = house_metrics.house_histogram
        after_stage_hist = house_metrics.stage_histogram
        chosen_witness = witness
        if (
            house_metrics.measures["uneven_axis"] == 0
            and house_metrics.measures["near_axis"] == 0
        ):
            state = defaults.REGULAR_AS_PUBLISHED
            why = (
                "canonical integer grid (uneven=0, near_axis=0)"
                if canonical_grid
                else "house drawing has no uneven and no near-axis square; no strong view "
                "strictly improves on it"
            )
        else:
            state = defaults.DECIDED
            why = (
                "strong regularizer ran cleanly and found no valid exact view improving under "
                "improvement_rule"
            )

    squares_f, side_f = witness_float_squares(chosen_witness)
    flip_decision = flip.decide(squares_f, side_f)
    rendering_root = flip.VIEW_RENDERINGS if drawn == flip.VIEW else flip.RENDERINGS
    flip_entry: dict[str, Any] = {
        "n": n,
        "drawn": drawn,
        "rendering": f"{rendering_root}/n-{n:03d}.svg",
        **flip_decision.record(),
    }

    timed_out = (
        bool((grid_report or {}).get("timed_out"))
        or bool((blocks_report or {}).get("timed_out"))
        or bool((axis_report or {}).get("timed_out"))
    )
    receipt: dict[str, Any] = {
        "n": n,
        "state": state,
        "drawn": drawn,
        "canonical_grid": canonical_grid,
        "generator": generator,
        "view": view_rel,
        "why": why,
        "timed_out": timed_out,
        "witness": _witness_identity(witness, witness_path),
        "before": {
            "measures": house_metrics.measures,
            "house_histogram": house_metrics.house_histogram,
            "stage_histogram": house_metrics.stage_histogram,
        },
        "after": {
            "measures": after_measures,
            "house_histogram": after_house_hist,
            "stage_histogram": after_stage_hist,
        },
        "improvement": None
        if admitted is None
        else {
            "better": admitted.better,
            "worse": admitted.worse,
            "per_square_regressions": admitted.per_square_regressions,
            "seam_relocation_admitted": admitted.seam_relocation_admitted,
            "admitted_seam_relocations": admitted.admitted_seam_relocations,
            "side_relation": admitted.side_relation,
            "routes": admitted.routes,
        },
        "runs": {
            "grid_slack": grid_report,
            "grid_blocks": blocks_report,
            "axis_components": axis_report,
        },
        "flip": flip_entry,
        "seconds": round(time.perf_counter() - started, 3),
        "finished": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    _write_text(_receipt_path(output_dir, n), json.dumps(receipt, indent=1, default=str) + "\n")
    return receipt


def _copy_prior_count(
    n: int,
    prior_dir: Path,
    prior_receipt: Mapping[str, Any],
    output_dir: Path,
    *,
    blocks_report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Copy a settled prior-version receipt (and its view, if regularized) into `output_dir`."""
    receipt = json.loads(json.dumps(prior_receipt))
    if blocks_report is not None:
        runs = dict(receipt.get("runs") or {})
        runs["grid_blocks_v2"] = blocks_report
        receipt["runs"] = runs
        if blocks_report.get("timed_out"):
            receipt["timed_out"] = True
    if receipt.get("state") == defaults.REGULARIZED_STATE:
        src_view = _view_path(prior_dir, n)
        dst_view = _view_path(output_dir, n)
        if not src_view.is_file():
            raise BatchError(f"n={n}: prior regularized view missing: {src_view}")
        dst_view.parent.mkdir(parents=True, exist_ok=True)
        with atomic_output_file(dst_view) as temporary:
            shutil.copyfile(src_view, temporary)
    else:
        _view_path(output_dir, n).unlink(missing_ok=True)
    _write_text(_receipt_path(output_dir, n), json.dumps(receipt, indent=1, default=str) + "\n")
    return receipt


def refine_one(
    n: int,
    witness_path: Path,
    prior_dir: Path,
    output_dir: Path,
    config: BatchConfig,
    *,
    should_refine: bool,
) -> dict[str, Any]:
    """Refine one count from a settled prior batch directory with `regularize_grid_blocks/2`."""
    started = time.perf_counter()
    witness = load_witness_dict(witness_path)
    if int(witness["n"]) != n:
        raise BatchError(f"{witness_path} declares n={witness['n']}, expected {n}")

    if config.resume:
        cached = _load_settled_receipt(n, witness, output_dir)
        if cached is not None:
            return cached

    prior_receipt = _load_settled_receipt(n, witness, prior_dir)
    if prior_receipt is None:
        return regularize_one(n, witness_path, output_dir, config)

    prior_after = prior_receipt["after"]["measures"]
    has_residual = (
        int(prior_after["uneven_axis"]) > 0
        or int(prior_after["light_axis"]) > 0
        or int(prior_after["near_axis"]) > 0
    )
    if not should_refine or bool(prior_receipt.get("canonical_grid")) or not has_residual:
        return _copy_prior_count(n, prior_dir, prior_receipt, output_dir)

    house_metrics = measure_drawing(witness)
    prior_view: dict[str, Any] | None = None
    if prior_receipt.get("state") == defaults.REGULARIZED_STATE:
        prior_view = load_witness_dict(_view_path(prior_dir, n))
        current_metrics = measure_drawing(prior_view)
    else:
        current_metrics = house_metrics

    blocks_timeout = min(config.wall_timeout, BLOCKS_TIMEOUT_CAP)
    blocks_eval, blocks_report = run_grid_blocks_pass(
        witness,
        house_metrics,
        config,
        wall_timeout=blocks_timeout,
        start_view=prior_view,
    )
    if (
        blocks_eval is None
        and prior_view is not None
        and not blocks_report.get("timed_out")
        and str(blocks_report.get("refusal") or "").startswith("Policy Row 7")
    ):
        raw_eval, raw_report = run_grid_blocks_pass(
            witness,
            house_metrics,
            config,
            wall_timeout=blocks_timeout,
            start_view=None,
        )
        blocks_report["raw_fallback"] = raw_report
        if raw_eval is not None:
            blocks_eval = raw_eval

    admitted: CandidateEvaluation | None = None
    if blocks_eval is not None and blocks_eval.admitted:
        gains_cur, worse_cur = improvement_rule.compare(
            blocks_eval.measures, current_metrics.measures
        )
        if gains_cur and not worse_cur:
            admitted = blocks_eval
        else:
            blocks_report["refusal"] = (
                f"no strict improvement over prior view (worse={worse_cur})"
            )

    if admitted is None:
        return _copy_prior_count(
            n, prior_dir, prior_receipt, output_dir, blocks_report=blocks_report
        )

    view_file = _view_path(output_dir, n)
    compressed = gzip.compress(admitted.view_text.encode("utf-8"), mtime=0)
    _write_bytes(view_file, compressed)
    squares_f, side_f = witness_float_squares(admitted.view)
    flip_decision = flip.decide(squares_f, side_f)
    flip_entry: dict[str, Any] = {
        "n": n,
        "drawn": flip.VIEW,
        "rendering": f"{flip.VIEW_RENDERINGS}/n-{n:03d}.svg",
        **flip_decision.record(),
    }
    runs = dict(prior_receipt.get("runs") or {})
    runs["grid_blocks"] = blocks_report
    receipt: dict[str, Any] = {
        "n": n,
        "state": defaults.REGULARIZED_STATE,
        "drawn": flip.VIEW,
        "canonical_grid": False,
        "generator": admitted.generator,
        "view": f"views/{view_file.name}",
        "why": f"admitted {admitted.generator} view ({admitted.reason})",
        "timed_out": False,
        "witness": _witness_identity(witness, witness_path),
        "before": {
            "measures": house_metrics.measures,
            "house_histogram": house_metrics.house_histogram,
            "stage_histogram": house_metrics.stage_histogram,
        },
        "after": {
            "measures": admitted.measures,
            "house_histogram": admitted.house_histogram,
            "stage_histogram": admitted.stage_histogram,
        },
        "improvement": {
            "better": admitted.better,
            "worse": admitted.worse,
            "per_square_regressions": admitted.per_square_regressions,
            "seam_relocation_admitted": admitted.seam_relocation_admitted,
            "admitted_seam_relocations": admitted.admitted_seam_relocations,
            "side_relation": admitted.side_relation,
            "routes": admitted.routes,
        },
        "runs": runs,
        "flip": flip_entry,
        "seconds": round(time.perf_counter() - started, 3),
        "finished": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    _write_text(_receipt_path(output_dir, n), json.dumps(receipt, indent=1, default=str) + "\n")
    return receipt


def _worker_task(unit: tuple[int, Path, Path, BatchConfig]) -> dict[str, Any]:
    n, witness_path, output_dir, config = unit
    return regularize_one(n, witness_path, output_dir, config)


def _refine_worker_task(
    unit: tuple[int, Path, Path, Path, BatchConfig, bool],
) -> dict[str, Any]:
    n, witness_path, prior_dir, output_dir, config, should_refine = unit
    return refine_one(
        n, witness_path, prior_dir, output_dir, config, should_refine=should_refine
    )


def aggregate_outputs(
    receipts: Sequence[Mapping[str, Any]], output_dir: Path, config: BatchConfig
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Aggregate per-count receipts into deterministic manifest and flip-poses records."""
    ordered = sorted(receipts, key=lambda row: int(row["n"]))
    state_counts = dict.fromkeys(defaults.STATES, 0)
    for row in ordered:
        state = str(row["state"])
        if state not in RESTING_STATES:
            raise BatchError(f"n={row['n']}: non-resting state {state!r} is forbidden")
        state_counts[state] += 1

    before_totals = {
        key: sum(int(row["before"]["measures"][key]) for row in ordered)
        for key in SUMMARY_MEASURES
    }
    after_totals = {
        key: sum(int(row["after"]["measures"][key]) for row in ordered)
        for key in SUMMARY_MEASURES
    }
    manifest: dict[str, Any] = {
        "contract": MANIFEST_CONTRACT,
        "generated_by": GENERATOR_CMD,
        "policy_document": improvement_rule.POLICY_DOCUMENT,
        "rule": improvement_rule.SECTION,
        "settings": {
            "near_axis_degrees": config.near_axis_degrees,
            "trust": config.trust,
            "time_limit": config.time_limit,
            "wall_timeout": config.wall_timeout,
            "workers": config.workers,
        },
        "totals": {
            "counts": len(ordered),
            "states": state_counts,
            "pending": state_counts[defaults.PENDING],
            "canonical_grids": sum(1 for row in ordered if row.get("canonical_grid")),
            "timed_out": sum(1 for row in ordered if row.get("timed_out")),
            "before": before_totals,
            "after": after_totals,
            "seconds_sum": round(sum(float(row.get("seconds") or 0.0) for row in ordered), 2),
        },
        "entries": [
            {
                "n": int(row["n"]),
                "state": row["state"],
                "drawn": row["drawn"],
                "canonical_grid": bool(row.get("canonical_grid")),
                "generator": row.get("generator"),
                "view": row.get("view"),
                "timed_out": bool(row.get("timed_out")),
                "before": row["before"]["measures"],
                "after": row["after"]["measures"],
                "flip": {
                    "rotate": row["flip"]["rotate"],
                    "flip": row["flip"]["flip"],
                    "decided_by": row["flip"]["decided_by"],
                },
                "seconds": row.get("seconds"),
            }
            for row in ordered
        ],
    }

    flip_rows = [dict(row["flip"]) for row in ordered]
    flip_doc = flip.document(flip_rows)

    _write_text(
        output_dir / MANIFEST_FILENAME, retained_json.dumps(manifest, ensure_ascii=False) + "\n"
    )
    _write_text(output_dir / FLIP_FILENAME, flip.text(flip_doc))
    return manifest, flip_doc


def run_batch(
    witness_dir: Path,
    output_dir: Path,
    config: BatchConfig,
    *,
    counts: Sequence[int] | None = None,
    refine_from: Path | None = None,
    refine_counts: Sequence[int] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Run strict regularization + flip regularization over `witness_dir` into `output_dir`."""
    safe_output = guard_output_dir(output_dir)
    witnesses = discover_witnesses(witness_dir, counts=counts)
    if refine_from is not None:
        if not refine_from.is_dir():
            raise BatchError(f"--refine-from directory does not exist: {refine_from}")
        if refine_from.resolve() == safe_output:
            raise BatchError("--refine-from must differ from --output-dir")
        refine_set = None if refine_counts is None else set(refine_counts)
        refine_units = [
            (
                n,
                path,
                refine_from,
                safe_output,
                config,
                refine_set is None or n in refine_set,
            )
            for n, path in witnesses.items()
        ]
        if config.workers > 1 and len(refine_units) > 1:
            with ProcessPoolExecutor(max_workers=config.workers) as pool:
                futures = [pool.submit(_refine_worker_task, unit) for unit in refine_units]
                receipts = [future.result() for future in as_completed(futures)]
        else:
            receipts = [_refine_worker_task(unit) for unit in refine_units]
        return aggregate_outputs(receipts, safe_output, config)

    units = [(n, path, safe_output, config) for n, path in witnesses.items()]

    if config.workers > 1 and len(units) > 1:
        with ProcessPoolExecutor(max_workers=config.workers) as pool:
            futures = [pool.submit(_worker_task, unit) for unit in units]
            receipts = [future.result() for future in as_completed(futures)]
    else:
        receipts = [_worker_task(unit) for unit in units]

    return aggregate_outputs(receipts, safe_output, config)


def _positive_float(text: str) -> float:
    value = float(text)
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError(f"{text} must be a positive finite number")
    return value


def _positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError(f"{text} must be at least 1")
    return value


def parser() -> argparse.ArgumentParser:
    command = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    command.add_argument(
        "--witness-dir",
        type=Path,
        required=True,
        help="directory containing exact-verified Witness/v2 files (n-NNNN.yaml)",
    )
    command.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="directory for per_n/, views/, regularization-manifest.json, and flip poses",
    )
    command.add_argument(
        "--n",
        type=int,
        nargs="+",
        help="optional subset of counts to process (default: all files in --witness-dir)",
    )
    command.add_argument(
        "--workers",
        type=_positive_int,
        default=DEFAULT_WORKERS,
        help=f"worker processes (default {DEFAULT_WORKERS})",
    )
    command.add_argument(
        "--time-limit",
        type=_positive_float,
        default=DEFAULT_TIME_LIMIT,
        help=f"MILP solver time limit per count in seconds (default {DEFAULT_TIME_LIMIT:g})",
    )
    command.add_argument(
        "--wall-timeout",
        type=_positive_float,
        default=DEFAULT_WALL_TIMEOUT,
        help=f"hard wall-clock timeout per count in seconds (default {DEFAULT_WALL_TIMEOUT:g})",
    )
    command.add_argument(
        "--near-axis-degrees",
        type=_positive_float,
        default=DEFAULT_NEAR_AXIS_DEGREES,
        help=(
            "near-axis straightening threshold in degrees "
            f"(default {DEFAULT_NEAR_AXIS_DEGREES})"
        ),
    )
    command.add_argument(
        "--trust",
        type=_positive_float,
        default=DEFAULT_TRUST,
        help=f"per-coordinate trust region (default {DEFAULT_TRUST})",
    )
    command.add_argument(
        "--refine-from",
        type=Path,
        default=None,
        help="settled prior batch directory to refine with regularize_grid_blocks/2",
    )
    command.add_argument(
        "--refine-n",
        type=int,
        nargs="+",
        default=None,
        help="optional subset of counts to refine under --refine-from (others copied verbatim)",
    )
    command.add_argument(
        "--resume",
        action="store_true",
        help="skip counts already settled in --output-dir/per_n/n-NNNN.json",
    )
    return command


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    config = BatchConfig(
        near_axis_degrees=args.near_axis_degrees,
        trust=args.trust,
        time_limit=args.time_limit,
        wall_timeout=args.wall_timeout,
        workers=args.workers,
        resume=args.resume,
    )
    started = time.perf_counter()
    manifest, flip_doc = run_batch(
        args.witness_dir,
        args.output_dir,
        config,
        counts=args.n,
        refine_from=args.refine_from,
        refine_counts=args.refine_n,
    )
    wall = time.perf_counter() - started
    totals = manifest["totals"]
    states = totals["states"]
    print(
        f"regularize_n1024_batch complete ({totals['counts']} counts in {wall:.2f}s wall): "
        f"regularized={states[defaults.REGULARIZED_STATE]}, "
        f"regular-as-published={states[defaults.REGULAR_AS_PUBLISHED]}, "
        f"decided-no-better={states[defaults.DECIDED]}, "
        f"pending={totals['pending']}, "
        f"canonical_grids={totals['canonical_grids']}, "
        f"timed_out={totals['timed_out']}"
    )
    before = totals["before"]
    after = totals["after"]
    print(
        f"  uneven_axis: {before['uneven_axis']} -> {after['uneven_axis']}, "
        f"near_axis: {before['near_axis']} -> {after['near_axis']}, "
        f"house_total: {before['house_total']} -> {after['house_total']}, "
        f"stage_total: {before['stage_total']} -> {after['stage_total']}"
    )
    ft = flip_doc["totals"]
    print(
        f"  flip regularization: {ft['counts']} counts "
        f"({ft['identity']} identity, {ft['turned']} turned)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
