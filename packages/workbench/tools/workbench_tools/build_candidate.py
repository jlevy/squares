#!/usr/bin/env python3
"""Build the workbench candidate: index.html plus transition statistics.

Deterministic: same inputs, same bytes. No network. Reads the known-best witnesses,
the atlas manifest, the per-n renderings (for house fills, contact counts, angle classes
and full-side contacts), the composite figure record (for the facts panel: side, lower
bound, badges, what is open), four kpress woff2 faces and the KaTeX_Main face for the
relation symbols; the glyph tables also set the badges' alignment, the numeral's box
offset (from the regular face's digit bearings) and supply the drawn approximately-equal
sign.

Revision 5: every square has a persistent identity from the step it arrives, the 158
assignment pairs are matched block first (rigid transforms between clusters of
side-by-side squares of one tilt, then the squares inside them), the new square is the
cost-optimal choice under a stated rule rather than the assignment's leftover, and the
record carries the identity chain, the blocks, the residuals, the rule and the census of
squares the arriving square overlaps before the others have moved.

The page is three files that the build makes one: `assets/template.html` holds the markup,
`assets/workbench.css` the stylesheet and the package build supplies the script, and each is
inlined at its `__TOKEN__` the way the embedded faces are. Written as one file none of it
could be read by a formatter, a linter or an editor; written as three, all of it can.

Run with the project interpreter:
    uv run --frozen --all-extras --group dev python -m workbench_tools.build_candidate \
        [--all] [--out DIR]
"""

from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from collections import Counter
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

from sqpack.release import PUBLICATION_EDITION
from sqpack.witness import materialize_exact_witness
from workbench_tools.self_contained import assert_self_contained_html

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
REPO = PACKAGE_ROOT.parents[1]
PACKING = REPO / "packing"
ASSETS = PACKAGE_ROOT / "assets"
WORKBENCH_PACKAGE = PACKAGE_ROOT
WITNESSES = PACKING / "witnesses" / "known-best"
RENDERINGS = PACKING / "atlas" / "known-best" / "rendering"
MANIFEST = PACKING / "atlas" / "known-best" / "manifest.json"
COMPOSITE = PACKING / "atlas" / "known-best" / "composite-figure.json"
#: Where each bound on the stage comes from, generated from the frontier register by
#: `devtools.build_bound_citations` (think-zb78). The page is built without it where it is
#: absent: the CITATION section then has nothing to draw.
CITATIONS = PACKING / "atlas" / "known-best" / "bound-citations.json"
FONTS = REPO / "vendor" / "kpress" / "src" / "kpress" / "format" / "static" / "fonts"
KATEX_FONTS = (
    REPO / "vendor" / "kpress" / "src" / "kpress" / "format" / "static" / "katex" / "fonts"
)

N_MAX = 324
MAX_SUPPORTED_N = 1024
CORPUS_SCHEMA = "squares.workbench.corpus/v1"
CORPUS_SHARD_INDEX_SCHEMA = "squares.workbench.corpus-index/v1"
CORPUS_SHARD_SCHEMA = "squares.workbench.corpus-shard/v1"
MATCH_CACHE_SCHEMA = "squares.workbench.match-cache/v1"
DEFAULT_SHARD_BOUNDS = (324, 600, 1024)

# Square-level cost: squared centre distance in container-normalised coordinates plus an
# angle term. ANGLE_WEIGHT is stated in unit-square units squared: a full 45 degree turn
# costs the same as sliding sqrt(ANGLE_WEIGHT) unit squares (one square width here;
# experiment_angle_weight.py tabulates the alternatives).
ANGLE_WEIGHT = 1.0
ROTATION_TOLERANCE_DEG = 0.05
CROSSING_DISTANCE = 0.7  # centre distance below which two moving unit squares overlap badly
CROSSING_SAMPLES = 21
# A square that travels less than this and turns less than the rotation tolerance is stationary.
MOVE_TOLERANCE = 0.01

# Block-aware matching, revision 5. A frame is clustered into blocks: side-by-side squares
# (centres within 1 + CLUSTER_GAP_TOL) whose tilts agree within CLUSTER_ANGLE_TOL, joined with
# the atlas's own full-side contacts inside one angle class. Every source block and target
# block whose extents can reach each other is searched for rigid transforms - a rotation by
# the blocks' tilt difference and a translation found by consensus of the candidate offsets -
# that carry BLOCK_MIN or more squares of the one onto squares of the other within
# BLOCK_RESIDUAL_TOL, refined by Procrustes on the inliers; a block may split or merge because
# a cluster pair is searched again on what its earlier transforms left over. The transforms'
# inlier pairs enter the square-level assignment as discounted links (travel inside a block
# costs BLOCK_DISCOUNT of the same travel alone, plus the residual), and one rectangular
# assignment settles the conflicts, the remainder and the new square at once: the column it
# leaves out is the square whose removal from n+1 gives the lowest total cost. An infinitesimal
# per-column bonus breaks exact ties by the stated rule (fewest full-side contacts, then the
# highest position), and a sensitivity pass on the optimal assignment reports how many squares
# tied for that choice. experiment_block_matching.py sweeps the discount and the tolerances.
CLUSTER_ANGLE_TOL = (
    4.0  # degrees: side-by-side squares within this tilt of each other share a block
)
CLUSTER_GAP_TOL = 0.2  # unit squares: centres within 1 + this are side by side
BLOCK_RESIDUAL_TOL = (
    0.35  # unit squares: a transform carries a square if it lands within this of a target
)
BLOCK_MIN = 2  # squares a transform must carry to count as a block
# Unit squares: a block's pivot may travel this far; further is a relabelling, not a move.
BLOCK_SLIDE_MAX = 1.5
# Unit squares: a square of the same cluster rides a block whose transform lands it within this
# of its target.
BLOCK_DRIFT_TOL = 0.75
BLOCK_DISCOUNT = 0.1  # travel inside a block costs this fraction of the same travel alone
# Unit squares squared: what a square pays to move alone at all (blocks and staying put pay
# nothing).
INDIVIDUAL_PENALTY = 1.0
BLOCK_HOUGH_TOP = 6  # candidate offsets examined per search
BLOCK_REFIT_ROUNDS = 4  # Procrustes refit and recount rounds per candidate
BLOCK_MAX_TRANSFORMS = 6  # transforms searched per cluster pair
NEW_TIE_TOL = 2e-7  # normalised total-cost difference under which two new-square choices tie
NEW_BONUS = (
    4e-11  # per unit of badness, the column bonus that breaks those ties (range < NEW_TIE_TOL)
)
CONTACT_BADNESS = (
    1000.0  # one full-side contact outweighs any position difference in the tie-break
)
NEW_RULE = (
    "lowest total matching cost after removal from n+1, then fewest full-side contacts, "
    "then highest position (y, then x)"
)

# Timeline defaults, seconds. Revision 2: a little faster (was 1.2 / 1.6 / 0.5).
# The single-step beat, even: a beat to read the packing, a beat to rearrange it, a beat to
# settle. The owner's pacing.
#: The footer `devtools/check_documentation.py` requires on durable Markdown. Written here
#: rather than added by hand afterwards, because this file is regenerated on every build.
#: The banner `devtools/check_generated_markdown.py` requires on a generated view, so that gate
#: can enforce the file's exemption from the auto-formatter rather than trust it. Without it the
#: formatter rewraps what the generator writes unwrapped, and the two never agree again.
STATS_BANNER = "<!-- GENERATED by workbench_tools.build_candidate. Do not edit by hand. -->\n\n"

DOC_FOOTER = (
    "<!-- This document follows common-doc-guidelines.md.\n"
    "See github.com/jlevy/practical-prose and review guidelines before editing.\n"
    "-->\n"
)

#: The beat, in seconds. `move` is the free rearrangement and `correct` the landing; they
#: used to be one span with the landing hidden inside it as a fraction. The owner set this
#: beat on 2026-09-13, replacing 0.8 + 0.55 + 0.25 + 0.8, shortened the landing from 0.4 s
#: to 0.2 s on 2026-09-17, and the rearrangement from 0.5 s to 0.4 s on 2026-09-22.
#:
#: This is the page's data; `motion_settings.DEFAULT_STEP_TIMING` is the browser's own
#: default, and the two must agree. `tests/test_capture_and_export.py` holds them to it,
#: because a page whose editor opens on one beat while the capture prices another is how a
#: cut comes out a length nobody asked for.
TIMING = {"dwell": 0.6, "move": 0.4, "correct": 0.2, "settle": 0.3}
# Revision 5 staging: in the default motion (add, then make room) the new square arrives over
# the first ARRIVAL_FRACTION of the move while the container grows, and the existing squares
# move, as blocks, over the rest; `move-then-add` is the same split the other way round.
ARRIVAL_FRACTION = 0.3
MOTION_PHASES = [
    "add-then-move",
    "move-then-add",
    "simultaneous",
    "rotate-first",
    "slide-first",
]
#: The four spans of a beat, in the order the page plays them.
BEAT_SPANS = ("dwell", "move", "correct", "settle")
#: The pair kinds where nothing rearranges, as the page's `isStillPair` names them.
STATIC_KINDS = frozenset({"prefix", "shared-picture"})
#: The beat a static append plays in a continuous run unless the full beat is asked for. The
#: page does not read it from the payload: it is `CONTINUOUS.staticDwell` to `staticSettle` in
#: `src/application.js`, copied here so the printed run time is the page's. Change both.
STATIC_TIMING = {"dwell": 0.4, "move": 0.28, "correct": 0.12, "settle": 0.35}

# The poster's badge vocabulary, exactly as composite-figure.json states it (glyph, style); the
# recency is `lower.recent_result`. A badge outside this set fails the build rather than
# being drawn.
BADGE_VOCABULARY = {
    ("O", "solid"): "proved optimal",
    ("=", "solid"): "exact value known",
    ("≈", "muted"): "only known numerically",
    ("R", "solid"): "known rigid",
    ("R", "muted"): "known rigid",  # Legacy records are normalized to one solid R.
}
# Legacy corpus geometry retained for decoding previously generated offline pages.
STAR_POINTS = [
    (0, -6),
    (1.411, -1.942),
    (5.706, -1.854),
    (2.283, 0.742),
    (3.527, 4.854),
    (0, 2.4),
    (-3.527, 4.854),
    (-2.283, 0.742),
    (-5.706, -1.854),
    (-1.411, -1.942),
]
STAR_INSET = 6
STAR_SPAN = 0.92
BADGE_SIZE = 19
BADGE_FONT_SIZE = 15
# The approximately-equal badge glyph is KaTeX_Main's U+2248 (the embedded latin subsets carry
# none), drawn as a path at a smaller size because its wave is wider than Source Sans's equals,
# and thickened by a stroke in font units to match the weight-650 letters; as the slideshow
# does.
APPROX_FONT_SIZE = 13
APPROX_STROKE_UNITS = 26
# The type scale, revision 4: four sizes on the 1920 x 1080 stage and nothing below 28 px, so
# the page reads on video. The numeral is PT Serif Regular at 96 px (revision 3 had Bold at
# 132), 3.4 times the smallest size; the `n =` line sits above it at 34. The sizes are in the
# template's CSS; they are stated here so the notes and the test can quote them, and so the
# build can place the numeral's box from the regular face's bearings (see type_metrics).
TYPE_SCALE = [28, 34, 44, 96]
NUMERAL_PX = 96  # .n-val
NUMERAL_WEIGHT = 400
N_LINE_PX = 96  # .nline, the same size as the numeral it labels
N_LINE_LEFT_PX = 6  # .nline left, the panel's text edge
COLOUR_ANGLE_TOLERANCE_DEGREES = 0.5
#: The space between the `=` of `n =` and the first digit beside it, ink to ink. The headline is
#: one line, so this is a word space rather than a line break: 16 px at 96 px is a sixth of an
#: em, tighter than the face's own space, which is what makes `n = 11` read as one statement.
HEADLINE_GAP_PX = 16

#: TeX fragments, written as constants so no escaping has to survive an f-string.
BOLD = chr(92) + "boldsymbol{%s}"
LE = chr(92) + "le"
GE = chr(92) + "ge"
#: The two bound colours, as the panel and the gap bar both draw them: scarlet for what is
#: proved from below, green for the best that is known from above. They are the palette's own
#: `--new` and `--met`, written here because KaTeX colours by value rather than by class.
LOWER_INK = "#a3123f"
UPPER_INK = "#17794a"


def colour(ink: str, body: str) -> str:
    """`body` in `ink`, as TeX."""
    return chr(92) + "textcolor{" + ink + "}{" + body + "}"


# Pairs the demonstration must carry, identified by n (the pair is n -> n+1).
REQUIRED_PAIRS = [4, 9, 10, 17, 99, 100, 147, 272]
EXTRA_PAIRS = [
    110,
    260,
    307,
]  # the block-motion showcases: two collapses into a grid and the largest rotation count
OPENING_RUN = list(
    range(1, 11)
)  # 1->2 ... 10->11, tiny and continuous with 4->5, 9->10, 10->11
SEQUENCE_RUN = list(range(101, 106))  # 101->102 ... 105->106, continuous with 99->100, 100->101
FINALE = [323]

# (family, weight, style, path). "Atlas Symbols" is the slideshow candidate's name for the
# KaTeX_Main-Regular face restricted to the relation and radical code points the latin subsets
# of PT Serif and Source Sans do not carry (≤ ≥ √ ≈ ∈ and the floor and ceiling brackets); it
# follows PT Serif in the serif stack so those glyphs no longer fall back to Georgia.
FONT_FACES = [
    ("PT Serif", 400, "normal", FONTS / "pt-serif-latin-400-normal.woff2"),
    ("PT Serif", 400, "italic", FONTS / "pt-serif-latin-400-italic.woff2"),
    ("PT Serif", 700, "normal", FONTS / "pt-serif-latin-700-normal.woff2"),
    ("Source Sans 3", "300 900", "normal", FONTS / "source-sans-3-latin-wght-normal.woff2"),
    ("Atlas Symbols", 400, "normal", KATEX_FONTS / "KaTeX_Main-Regular.woff2"),
]
# The latin unicode-range kpress's style-tokens.css gives the PT Serif and Source Sans faces.
LATIN_RANGE = (
    "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, "
    "U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, "
    "U+FEFF, U+FFFD"
)
# Relations, the radical, approximately, element-of and the floor/ceiling brackets.
SYMBOL_RANGE = "U+2208, U+221A, U+2248, U+2264-2265, U+2308-230B"
SYMBOL_SIZE_ADJUST = "102.5%"

Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


# --------------------------------------------------------------------------- witnesses


def _angle_degrees(value: str, unit: str) -> float:
    """A center-angle witness's angle in degrees, read in the unit the witness declares.

    The witness contract allows either unit (`sqpack.witness` checks it), and the frames the
    #227 intake draws from packet-derived facts declare radians. Reading those as degrees
    turned n = 68's squares by a factor of 180/pi and overlapped 53 pairs by up to 0.16.
    """
    angle = float(Fraction(value))
    if unit == "degrees":
        return angle
    if unit == "radians":
        return math.degrees(angle)
    raise ValueError(f"center-angle witness declares angle_unit {unit!r}")


def load_witness(n: int) -> dict:
    data = yaml.load((WITNESSES / f"n-{n:03d}.yaml").read_text(), Loader=Loader)["witness"]
    representation = data["representation"]
    angle_unit = data["coordinates"]["angle_unit"]
    exact_geometry = None
    scalar_kind = data.get("scalar", {}).get("kind")
    if scalar_kind == "algebraic-number-field" or (
        scalar_kind == "rational" and representation != "corners"
    ):
        exact_geometry, exact_side = materialize_exact_witness(data)
        side = float(exact_side)
    else:
        side = float(Fraction(data["side"]))
    squares = []
    keys = []
    for index, square in enumerate(data["squares"]):
        if exact_geometry is not None:
            corners = exact_geometry[index]
            cx = float(sum(x for x, _ in corners) / 4)
            cy = float(sum(y for _, y in corners) / 4)
            (x0, y0), (x1, y1) = corners[0], corners[1]
            angle = math.degrees(math.atan2(float(y1 - y0), float(x1 - x0))) % 90.0
            # Animation uses floats; its picture-sharing key keeps the full exact
            # field/root and pose identity rather than the rounded projection.
            identity = {
                "scalar": data["scalar"],
                "coordinates": data["coordinates"],
                "representation": representation,
                "side": data["side"],
                "square": {key: value for key, value in square.items() if key != "id"},
            }
            keys.append(("exact", json.dumps(identity, sort_keys=True, separators=(",", ":"))))
        elif representation == "center-angle":
            cx, cy = (float(Fraction(value)) for value in square["center"])
            angle = _angle_degrees(square["angle"], angle_unit) % 90.0
            keys.append(("ca", square["center"][0], square["center"][1], square["angle"]))
        else:
            corners = [(Fraction(x), Fraction(y)) for x, y in square["corners"]]
            cx = float(sum(x for x, _ in corners) / 4)
            cy = float(sum(y for _, y in corners) / 4)
            (x0, y0), (x1, y1) = corners[0], corners[1]
            angle = math.degrees(math.atan2(float(y1 - y0), float(x1 - x0))) % 90.0
            keys.append(("co", *(v for pair in square["corners"] for v in pair)))
        squares.append((cx, cy, angle))
    xy = np.array([(x, y) for x, y, _ in squares], dtype=float).reshape(len(squares), 2)
    angles = np.array([a for _, _, a in squares], dtype=float)
    return {
        "n": n,
        "side": side,
        "squares": squares,
        "keys": keys,
        "representation": representation,
        "xy": xy,
        "angles": angles,
    }


FILL_RE = re.compile(r'<polygon data-feature="square-fill" ([^>]*?)/>')
ATTR_RE = re.compile(r'([\w-]+)="([^"]*)"')


def load_rendering(n: int) -> list[dict]:
    """Per square, in witness order: the house fill, the full-side contact count, the hue and
    shade indices, the atlas's angle class and the indices of the squares it shares a full side
    with (walls left out)."""
    text = (RENDERINGS / f"n-{n:03d}.svg").read_text()
    rows: dict[int, dict] = {}
    for match in FILL_RE.finditer(text):
        attrs = dict(ATTR_RE.findall(match.group(1)))
        index = int(attrs["data-square"].split("-")[1]) - 1
        contact_ids = [
            int(token.split("-")[1]) - 1
            for token in attrs.get("data-full-side-contacts", "").split()
            if token.startswith("square-")
        ]
        rows[index] = {
            "fill": attrs["fill"],
            "contacts": int(attrs["data-contact-sides"]),
            "hue": int(attrs["data-hue-index"]),
            "shade": int(attrs["data-shade-index"]),
            "angle_class": int(attrs["data-angle-class"]),
            "contact_ids": contact_ids,
        }
    if sorted(rows) != list(range(n)):
        raise ValueError(f"rendering n={n} does not carry squares 1..{n}")
    return [rows[i] for i in range(n)]


# --------------------------------------------------------------------------- blocks


def angle_delta(a: float, b: float) -> float:
    """Shortest signed rotation from a to b modulo 90 degrees, in (-45, 45]; ties turn
    counter-clockwise."""
    d = (b - a) % 90.0
    if d > 45.0 + 1e-9:
        d -= 90.0
    return d


def circular_mean_angle(angles: np.ndarray) -> float:
    """The mean tilt of a set of squares, modulo 90 degrees (a square has four-fold
    symmetry)."""
    a = np.radians(angles * 4.0)
    return float(
        np.degrees(math.atan2(float(np.sin(a).mean()), float(np.cos(a).mean()))) / 4.0 % 90.0
    )


def rotation(deg: float) -> np.ndarray:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return np.array([[c, -s], [s, c]])


def frame_clusters(witness: dict, rendering: list[dict]) -> list[list[int]]:
    """The frame's blocks: connected components of side-by-side squares of one tilt.

    Two squares are joined when their centres are within 1 + CLUSTER_GAP_TOL and their tilts
    within CLUSTER_ANGLE_TOL modulo 90, or when the atlas records a full-side contact between
    them inside one angle class. Sorted by size, then by first member, so the order is stable.
    """
    n = witness["n"]
    if n == 1:
        return [[0]]
    xy, ang = witness["xy"], witness["angles"]
    d = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1))
    da = np.abs(((ang[None, :] - ang[:, None] + 45.0) % 90.0) - 45.0)
    adj = (d <= 1.0 + CLUSTER_GAP_TOL) & (da <= CLUSTER_ANGLE_TOL)
    for i, row in enumerate(rendering):
        for j in row["contact_ids"]:
            if rendering[j]["angle_class"] == row["angle_class"]:
                adj[i, j] = adj[j, i] = True
    np.fill_diagonal(adj, val=False)
    count, labels = connected_components(csr_matrix(adj), directed=False)
    clusters = [sorted(np.flatnonzero(labels == k).tolist()) for k in range(count)]
    clusters.sort(key=lambda c: (-len(c), c[0]))
    return clusters


def procrustes(p: np.ndarray, q: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    """The rotation (degrees) and the two pivots that carry centres p onto centres q with the
    least squared residual: rotate about p's centroid, then place it on q's."""
    cp, cq = p.mean(axis=0), q.mean(axis=0)
    h = (p - cp).T @ (q - cq)
    phi = math.degrees(math.atan2(h[0, 1] - h[1, 0], h[0, 0] + h[1, 1]))
    return phi, cp, cq


def apply_rigid(p: np.ndarray, phi: float, cp: np.ndarray, cq: np.ndarray) -> np.ndarray:
    return (p - cp) @ rotation(phi).T + cq


def nearest_inliers(moved: np.ndarray, targets: np.ndarray) -> list[tuple[int, int]]:
    """Pairs (row of moved, row of targets) within BLOCK_RESIDUAL_TOL, each target claimed once
    by its nearest source. Non-overlapping unit squares of one tilt have centres at least one
    unit apart, so with a tolerance under a half the claim is one-to-one by construction."""
    d = np.sqrt(((moved[:, None, :] - targets[None, :, :]) ** 2).sum(-1))
    nearest = d.argmin(axis=1)
    best_for_target: dict[int, tuple[float, int]] = {}
    for a, b in enumerate(nearest):
        dist = float(d[a, b])
        if dist <= BLOCK_RESIDUAL_TOL and (
            b not in best_for_target or dist < best_for_target[b][0]
        ):
            best_for_target[int(b)] = (dist, a)
    return sorted((a, b) for b, (_, a) in best_for_target.items())


def rigid_links(
    p: np.ndarray, q: np.ndarray, src: list[int], dst: list[int], turn: float
) -> list[dict]:
    """The rigid transforms that carry parts of source cluster src onto parts of target cluster
    dst, largest first. Each is found by consensus: with the rotation fixed by the clusters'
    tilt difference, every source-target offset votes into a cell of BLOCK_RESIDUAL_TOL, the
    best-voted cells are refined to a translation, its inliers are refit by Procrustes and
    recounted; the transform with the most inliers wins, ties going to the least travel. The
    search repeats on the squares left over, so one cluster pair can yield several blocks."""
    links = []
    free_src, free_dst = np.array(src), np.array(dst)
    rot = rotation(turn)
    for _ in range(BLOCK_MAX_TRANSFORMS):
        if len(free_src) < BLOCK_MIN or len(free_dst) < BLOCK_MIN:
            break
        src_rot = p[free_src] @ rot.T
        dst_pts = q[free_dst]
        offsets = dst_pts[None, :, :] - src_rot[:, None, :]
        travel_of = np.sqrt(
            ((q[free_dst][None, :, :] - p[free_src][:, None, :]) ** 2).sum(-1)
        ).ravel()
        cells = np.floor(offsets / BLOCK_RESIDUAL_TOL).astype(np.int64)
        keys = (cells[..., 0] + (1 << 20)) * (1 << 21) + (cells[..., 1] + (1 << 20))
        uniq, inverse, counts = np.unique(keys.ravel(), return_inverse=True, return_counts=True)
        # Only transforms that carry the block a short way are moves; a lattice shift of several
        # squares gathers votes too but is a relabelling. The pivot shift a cell implies is
        # measured on its own voters: the mean of their targets less the mean of their sources
        # (the whole cluster's centroid would be wrong for a sub-block off the cluster's
        # centre, which a rotation about the origin carries a long way even when the sub-block
        # stays put).
        src_of_vote = np.repeat(np.arange(len(free_src)), len(free_dst))
        dst_of_vote = np.tile(np.arange(len(free_dst)), len(free_src))
        mean_src = np.stack(
            [
                np.bincount(inverse, weights=p[free_src][src_of_vote, k], minlength=len(uniq))
                / counts
                for k in (0, 1)
            ],
            axis=1,
        )
        mean_dst = np.stack(
            [
                np.bincount(inverse, weights=q[free_dst][dst_of_vote, k], minlength=len(uniq))
                / counts
                for k in (0, 1)
            ],
            axis=1,
        )
        shift = np.sqrt(((mean_dst - mean_src) ** 2).sum(-1))
        # Against a lattice every lattice translation gathers the same votes, so among equally
        # voted cells the one whose voters travel least comes first.
        cell_travel = np.bincount(inverse, weights=travel_of, minlength=len(uniq)) / counts
        allowed = np.flatnonzero((shift <= BLOCK_SLIDE_MAX) & (counts >= BLOCK_MIN))
        order = allowed[np.lexsort((uniq[allowed], cell_travel[allowed], -counts[allowed]))][
            :BLOCK_HOUGH_TOP
        ]
        best = None
        for key in uniq[order]:
            kx, ky = int(key // (1 << 21)) - (1 << 20), int(key % (1 << 21)) - (1 << 20)
            near = (np.abs(cells[..., 0] - kx) <= 1) & (np.abs(cells[..., 1] - ky) <= 1)
            t = offsets[near].mean(axis=0)
            pairs = nearest_inliers(src_rot + t, dst_pts)
            if len(pairs) < BLOCK_MIN:
                continue
            ia = free_src[[a for a, _ in pairs]]
            jb = free_dst[[b for _, b in pairs]]
            phi, cp, cq = procrustes(p[ia], q[jb])
            # Refit and recount until the inlier set stops growing (a few rounds at most).
            for _round in range(BLOCK_REFIT_ROUNDS):
                refit = nearest_inliers(apply_rigid(p[free_src], phi, cp, cq), dst_pts)
                if len(refit) < len(pairs) or refit == pairs:
                    break
                pairs = refit
                ia = free_src[[a for a, _ in pairs]]
                jb = free_dst[[b for _, b in pairs]]
                phi, cp, cq = procrustes(p[ia], q[jb])
            if float(np.hypot(*(cq - cp))) > BLOCK_SLIDE_MAX:
                continue
            # The transform is final; keep only the pairs it lands within tolerance (the last
            # refit moved it a little from the transform that chose them), so every member of a
            # block lands within BLOCK_RESIDUAL_TOL of its target under the block's own
            # transform.
            residual = np.sqrt(((q[jb] - apply_rigid(p[ia], phi, cp, cq)) ** 2).sum(-1))
            keep = residual <= BLOCK_RESIDUAL_TOL
            if int(keep.sum()) < BLOCK_MIN:
                continue
            ia, jb, residual = ia[keep], jb[keep], residual[keep]
            travel = float(np.sqrt(((q[jb] - p[ia]) ** 2).sum(-1)).mean())
            candidate = {
                "pairs": [(int(i), int(j)) for i, j in zip(ia, jb, strict=True)],
                "residual": residual,
                "turn": phi,
                "from": cp,
                "to": cq,
                "travel": travel,
            }
            if best is None or (-len(candidate["pairs"]), candidate["travel"]) < (
                -len(best["pairs"]),
                best["travel"],
            ):
                best = candidate
        if best is None:
            break
        links.append(best)
        used_src = {i for i, _ in best["pairs"]}
        used_dst = {j for _, j in best["pairs"]}
        free_src = np.array([i for i in free_src if i not in used_src])
        free_dst = np.array([j for j in free_dst if j not in used_dst])
    return links


def cluster_extent(xy: np.ndarray, members: list[int]) -> tuple[np.ndarray, float]:
    pts = xy[members]
    centroid = pts.mean(axis=0)
    return centroid, float(np.sqrt(((pts - centroid) ** 2).sum(-1)).max())


def block_links(
    prev: dict, nxt: dict, prev_render: list[dict], nxt_render: list[dict]
) -> tuple[list[dict], list[list[int]], list[list[int]]]:
    """Every rigid transform between reachable cluster pairs of the two frames, each tagged
    with its source cluster, and the two frames' clusters."""
    clusters_from = frame_clusters(prev, prev_render)
    clusters_to = frame_clusters(nxt, nxt_render)
    p, q = prev["xy"], nxt["xy"]
    links = []
    for index_a, a in enumerate(clusters_from):
        if len(a) < BLOCK_MIN:
            continue
        ca, ra = cluster_extent(p, a)
        theta_a = circular_mean_angle(prev["angles"][a])
        for b in clusters_to:
            if len(b) < BLOCK_MIN:
                continue
            cb, rb = cluster_extent(q, b)
            if float(np.hypot(*(cb - ca))) > ra + rb + 1.5:
                continue
            turn = angle_delta(theta_a, circular_mean_angle(nxt["angles"][b]))
            for link in rigid_links(p, q, a, b, turn):
                link["cluster"] = index_a
                links.append(link)
    return links, clusters_from, clusters_to


# --------------------------------------------------------------------------- matching


def base_cost(prev: dict, nxt: dict) -> tuple[np.ndarray, float, np.ndarray]:
    """Revision 4's square-level cost, n by n+1, the normalising scale, and which pairs move."""
    scale = max(prev["side"], nxt["side"])
    p, q = prev["xy"] / scale, nxt["xy"] / scale
    pa, qa = prev["angles"], nxt["angles"]
    d2 = ((p[:, None, :] - q[None, :, :]) ** 2).sum(-1)
    dang = np.abs(((qa[None, :] - pa[:, None] + 45.0) % 90.0) - 45.0)
    moves = (np.sqrt(d2) * scale > MOVE_TOLERANCE) | (dang > ROTATION_TOLERANCE_DEG)
    return d2 + ANGLE_WEIGHT * (dang / 45.0) ** 2 / scale**2, scale, moves


#: A swap has to save more than this, in the normalised cost's own units, to be taken. It is
#: there only to stop churn on exact ties: any real saving is a shorter journey and is worth
#: having.
CROSSING_TOL = 1e-12


def repair_crossings(mapping: list[int], base: np.ndarray) -> tuple[list[int], int]:
    """Undo any pairing where two squares would be shorter off in each other's place.

    **The assignment does not minimise travel, and it is not meant to.** A block pairing is
    discounted so a shingled row lands as one rigid group, and a square that moves alone pays a
    penalty on top of its distance; both are worth having. But either can buy its coherence
    with a detour, and a detour that two squares take past each other is a swap -- which is what
    a viewer sees, and the one thing the motion cannot explain. At `n = 10 -> 11` the discount
    sent square 1 to target 8, 1.425 unit sides away, and square 8 to target 9, 0.872 away; in
    each other's place they travel 0.586 and 0.248. Two squares crossing the packing to trade
    positions, for 2.3 unit sides of motion that buys nothing.

    So every pair of squares is offered the exchange, and it is taken whenever it shortens the
    two journeys together. The measure is `base`, the cost before any discount or penalty:
    squared centre distance plus the angle term, which is what "minimal relative to where the
    square is" means when a square can also turn.

    A block survives this untouched unless it was the thing causing the crossing. Swapping two
    members of a row that shifts by one cell sends each further, not nearer, so the exchange is
    refused; and the blocks are rebuilt from the repaired mapping by the caller, so a member
    that was swapped out simply is not one any more.

    The leftover column cannot change: an exchange moves two assigned targets between two
    squares and never touches the one no square took, so which square is *new* is decided before
    this runs and is unaffected by it.
    """
    order = list(mapping)
    swaps = 0
    while True:
        improved = False
        for i in range(len(order)):
            for j in range(i + 1, len(order)):
                keep = base[i, order[i]] + base[j, order[j]]
                trade = base[i, order[j]] + base[j, order[i]]
                if trade < keep - CROSSING_TOL:
                    order[i], order[j] = order[j], order[i]
                    swaps += 1
                    improved = True
        if not improved:
            return order, swaps


def exclusion_costs(cost: np.ndarray, rows: np.ndarray, cols: np.ndarray) -> np.ndarray:
    """For every column c, the least total cost of an assignment that leaves c out, from the
    optimal one: the cost of the shortest alternating path from c to the free column, found
    by relaxation over the columns (no negative cycles exist at optimality)."""
    _n, m = cost.shape
    source_of = np.full(m, -1)
    source_of[cols] = rows
    (free,) = np.flatnonzero(source_of < 0)
    total = float(cost[rows, cols].sum())
    matched = np.flatnonzero(source_of >= 0)
    weights = np.full((m, m), np.inf)
    ia = source_of[matched]
    weights[matched, :] = cost[ia, :] - cost[ia, matched][:, None]
    dist = np.full(m, np.inf)
    dist[free] = 0.0
    for _ in range(m):
        relaxed = np.minimum(dist, (weights + dist[None, :]).min(axis=1))
        if np.array_equal(relaxed, dist):
            break
        dist = relaxed
    return total + dist


def shared_picture_removal(prev: dict, nxt: dict) -> int | None:
    """Index in n+1 whose removal gives n exactly, order preserved; None if not so."""
    a, b = prev["keys"], nxt["keys"]
    if len(b) != len(a) + 1:
        return None
    # Find the first divergence; the rest must line up shifted by one.
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    if a[i:] == b[i + 1 :]:
        return i
    return None


def static_match(kind: str, n: int, mapping: list[int], new: int, rule: str, **extra) -> dict:
    return {
        "kind": kind,
        "map": mapping,
        "new": new,
        "cost": 0.0,
        "new_rule": rule,
        "new_tied": 1,
        "new_hungarian": new,
        "blocks": [],
        "block_of": [-1] * n,
        "clusters": (1, 1),
        "links": 0,
        **extra,
    }


def recorded_shared_picture(previous: dict, following: dict) -> bool:
    """A catalogue relation applies only while both selected houses use that picture.

    The next source's listed counts describe its retained upstream catalogue; a newly
    selected source at the previous count does not inherit that historical relation.
    """
    n = previous["n"]
    a, b = previous.get("source", {}), following.get("source", {})
    return bool(
        b.get("source_n") == n + 1
        and a.get("source_n") == b.get("source_n")
        and a.get("kind") == b.get("kind")
        and a.get("url")
        and a.get("url") == b.get("url")
        and {n, n + 1}.issubset(a.get("listed_n", []))
        and {n, n + 1}.issubset(b.get("listed_n", []))
    )


def match_pair(
    prev: dict,
    nxt: dict,
    prev_render: list[dict],
    nxt_render: list[dict],
    manifest_entry_next: dict,
    *,
    manifest_entry_previous: dict,
) -> dict:
    n = prev["n"]
    a_keys, b_keys = prev["keys"], nxt["keys"]
    if b_keys[:n] == a_keys:
        return static_match("prefix", n, list(range(n)), n, "prefix: square n+1 is appended")
    recorded = recorded_shared_picture(manifest_entry_previous, manifest_entry_next)
    removed = shared_picture_removal(prev, nxt)
    if recorded and removed is None:
        raise ValueError(
            f"pair {n}->{n + 1} is recorded as a shared picture but the poses differ"
        )
    if removed is not None:
        mapping = [i if i < removed else i + 1 for i in range(n)]
        extra = {} if recorded else {"unrecorded": True}
        return static_match(
            "shared-picture",
            n,
            mapping,
            removed,
            "shared picture: the catalogue's removed square",
            **extra,
        )

    base, scale, moves = base_cost(prev, nxt)
    # Revision 4's assignment, kept for the comparison the notes report.
    _h_rows, h_cols = linear_sum_assignment(base)
    (hungarian_new,) = sorted(set(range(n + 1)) - {int(c) for c in h_cols})

    links, clusters_a, clusters_b = block_links(prev, nxt, prev_render, nxt_render)
    # Blocks first, then staying put, then moving alone: a square that moves alone pays the
    # penalty on top of its travel; a block member and a square that stays pay nothing extra.
    cost = base + moves * (INDIVIDUAL_PENALTY / scale**2)
    link_of: dict[tuple[int, int], int] = {}
    for k, link in enumerate(links):
        for (i, j), r in zip(link["pairs"], link["residual"], strict=True):
            cost[i, j] = BLOCK_DISCOUNT * base[i, j] + (float(r) / scale) ** 2
            link_of[(i, j)] = k
    # The tie-break, as an infinitesimal bonus on every column: the leftover column pays its own
    # badness, so among exactly tied choices the assignment leaves out the square with the
    # fewest full-side contacts, then the highest, then the rightmost.
    side = nxt["side"]
    badness = np.array(
        [
            CONTACT_BADNESS * row["contacts"] + (side - y) + (side - x) / CONTACT_BADNESS
            for (x, y, _), row in zip(nxt["squares"], nxt_render, strict=True)
        ]
    )
    cost -= NEW_BONUS * badness[None, :]
    rows, cols = linear_sum_assignment(cost)
    mapping = [0] * n
    for r, c in zip(rows, cols, strict=True):
        mapping[int(r)] = int(c)
    (new_index,) = sorted(set(range(n + 1)) - set(mapping))
    # Before anything is derived from it: no two squares may be shorter off in each other's
    # place. The blocks below are built by walking this mapping, so a repaired pairing rebuilds
    # them.
    mapping, crossings_undone = repair_crossings(mapping, base)
    exclusion = exclusion_costs(cost, rows, cols)
    tied = sorted(
        int(c) for c in np.flatnonzero(exclusion - exclusion[new_index] <= NEW_TIE_TOL)
    )
    if len(tied) == 1:
        rule = "lowest cost"
    else:
        contacts = {c: nxt_render[c]["contacts"] for c in tied}
        fewest = min(contacts.values())
        rule = (
            "lowest cost, fewest contacts"
            if sum(1 for c in tied if contacts[c] == fewest) == 1
            else "lowest cost, fewest contacts, highest position"
        )

    # The blocks that survive the assignment: a link's members that were assigned along it,
    # under the link's own transform (its pivot travels at most BLOCK_SLIDE_MAX and every
    # member lands within BLOCK_RESIDUAL_TOL, both by construction); fewer than BLOCK_MIN
    # members is not a block and moves alone.
    members_of: dict[int, list[int]] = {}
    for i, j in enumerate(mapping):
        k = link_of.get((i, j))
        if k is not None:
            members_of.setdefault(k, []).append(i)
    blocks = []
    block_of = [-1] * n
    for k in sorted(members_of):
        members = members_of[k]
        if len(members) < BLOCK_MIN:
            continue
        link = links[k]
        residual_of = {
            i: float(r) for (i, _), r in zip(link["pairs"], link["residual"], strict=True)
        }
        residual = np.array([residual_of[i] for i in members])
        for i in members:
            block_of[i] = len(blocks)
        blocks.append(
            {
                "members": members,
                "riders": [],
                "cluster": link["cluster"],
                "turn": round(float(link["turn"]), 6),
                "from": [round(float(link["from"][0]), 6), round(float(link["from"][1]), 6)],
                "to": [round(float(link["to"][0]), 6), round(float(link["to"][1]), 6)],
                "residual_mean": round(float(residual.mean()), 4),
                "residual_max": round(float(residual.max()), 4),
                "drift_max": 0.0,
            }
        )
    # Riders: a moving square no core carries, whose assigned target lies within BLOCK_DRIFT_TOL
    # of where a core of its own cluster would take it, rides that core and drifts the rest of
    # the way, so a shingled row that shears as it lands still turns with its block.
    cluster_of = {i: k for k, members in enumerate(clusters_a) for i in members}
    drifts: dict[int, list[float]] = {}
    for i in range(n):
        if block_of[i] >= 0 or not moves[i, mapping[i]]:
            continue
        best = None
        for k, block in enumerate(blocks):
            if block["cluster"] != cluster_of[i]:
                continue
            landed = apply_rigid(
                prev["xy"][[i]], block["turn"], np.array(block["from"]), np.array(block["to"])
            )[0]
            drift = float(np.hypot(*(nxt["xy"][mapping[i]] - landed)))
            if drift <= BLOCK_DRIFT_TOL and (best is None or drift < best[0]):
                best = (drift, k)
        if best is not None:
            block_of[i] = best[1]
            blocks[best[1]]["riders"].append(i)
            drifts.setdefault(best[1], []).append(best[0])
    for k, block in enumerate(blocks):
        if k in drifts:
            block["drift_max"] = round(max(drifts[k]), 4)
    return {
        "kind": "matched",
        "map": mapping,
        "new": new_index,
        "cost": float(cost[rows, cols].sum()),
        "crossings_undone": crossings_undone,
        "new_rule": rule,
        "new_tied": len(tied),
        "new_hungarian": hungarian_new,
        "blocks": blocks,
        "block_of": block_of,
        "clusters": (len(clusters_a), len(clusters_b)),
        "links": len(links),
    }


def _match_params_digest() -> str:
    params = {
        "angle_weight": ANGLE_WEIGHT,
        "rotation_tolerance_deg": ROTATION_TOLERANCE_DEG,
        "move_tolerance": MOVE_TOLERANCE,
        "cluster_angle_tol": CLUSTER_ANGLE_TOL,
        "cluster_gap_tol": CLUSTER_GAP_TOL,
        "block_residual_tol": BLOCK_RESIDUAL_TOL,
        "block_min": BLOCK_MIN,
        "block_slide_max": BLOCK_SLIDE_MAX,
        "block_drift_tol": BLOCK_DRIFT_TOL,
        "block_discount": BLOCK_DISCOUNT,
        "individual_penalty": INDIVIDUAL_PENALTY,
        "block_hough_top": BLOCK_HOUGH_TOP,
        "block_refit_rounds": BLOCK_REFIT_ROUNDS,
        "block_max_transforms": BLOCK_MAX_TRANSFORMS,
        "new_tie_tol": NEW_TIE_TOL,
        "new_bonus": NEW_BONUS,
        "contact_badness": CONTACT_BADNESS,
        "crossing_tol": CROSSING_TOL,
        "new_rule": NEW_RULE,
    }
    raw = json.dumps(params, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


MATCH_PARAMS_DIGEST = _match_params_digest()


def frame_digest(witness: dict[str, Any], rendering: list[dict[str, Any]]) -> str:
    """Deterministic SHA-256 digest of everything in frame `n` that affects pair matching."""
    canonical = {
        "n": witness["n"],
        "side": witness["side"],
        "representation": witness.get("representation"),
        "squares": [[float(x), float(y), float(angle)] for x, y, angle in witness["squares"]],
        "keys": [list(key) if isinstance(key, tuple) else key for key in witness["keys"]],
        "rendering": [
            {
                "contacts": int(row["contacts"]),
                "angle_class": int(row["angle_class"]),
                "contact_ids": [int(cid) for cid in row["contact_ids"]],
            }
            for row in rendering
        ],
    }
    raw = json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def match_cache_key_digest(
    n: int,
    prev_sha256: str,
    next_sha256: str,
    *,
    recorded_shared: bool = False,
) -> str:
    """Deterministic SHA-256 filename key for `(n, sha256(frame_n), sha256(frame_{n+1}))`."""
    payload = {
        "schema": MATCH_CACHE_SCHEMA,
        "params_digest": MATCH_PARAMS_DIGEST,
        "n": n,
        "prev_sha256": prev_sha256,
        "next_sha256": next_sha256,
        "recorded_shared": recorded_shared,
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _normalize_match(match: dict[str, Any]) -> dict[str, Any]:
    copied = copy.deepcopy(match)
    clusters = copied.get("clusters")
    if isinstance(clusters, list) and len(clusters) == 2:
        copied["clusters"] = (int(clusters[0]), int(clusters[1]))
    return copied


class MatchCache:
    """Deterministic memory + optional disk cache for per-pair Hungarian match results.

    Entries are keyed by `(n, sha256(frame_n), sha256(frame_{n+1}))` together with the
    recorded-shared flag and matching parameter digest, so rebuilding an `n = 1..1024`
    corpus skips recomputing unchanged transition pairs while invalidating automatically
    whenever either endpoint frame or the matcher parameters change.
    """

    def __init__(self, cache_dir: Path | None = None) -> None:
        self.cache_dir = cache_dir
        self._memory: dict[tuple[int, str, str, bool], dict[str, Any]] = {}
        self.hits = 0
        self.misses = 0
        self.memory_hits = 0
        self.disk_hits = 0

    def entry_path(
        self,
        n: int,
        prev_sha256: str,
        next_sha256: str,
        *,
        recorded_shared: bool = False,
    ) -> Path | None:
        if self.cache_dir is None:
            return None
        digest = match_cache_key_digest(
            n, prev_sha256, next_sha256, recorded_shared=recorded_shared
        )
        return self.cache_dir / f"pair-{n:04d}-{digest[:24]}.json"

    def get(
        self,
        n: int,
        prev_sha256: str,
        next_sha256: str,
        *,
        recorded_shared: bool = False,
    ) -> dict[str, Any] | None:
        key = (n, prev_sha256, next_sha256, recorded_shared)
        cached = self._memory.get(key)
        if cached is not None:
            self.hits += 1
            self.memory_hits += 1
            return _normalize_match(cached)
        path = self.entry_path(n, prev_sha256, next_sha256, recorded_shared=recorded_shared)
        if path is None or not path.is_file():
            return None
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except OSError, json.JSONDecodeError:
            return None
        if (
            not isinstance(doc, dict)
            or doc.get("schema") != MATCH_CACHE_SCHEMA
            or doc.get("params_digest") != MATCH_PARAMS_DIGEST
            or doc.get("n") != n
            or doc.get("prev_sha256") != prev_sha256
            or doc.get("next_sha256") != next_sha256
            or doc.get("recorded_shared") != recorded_shared
            or not isinstance(doc.get("match"), dict)
        ):
            return None
        normalized = _normalize_match(doc["match"])
        self._memory[key] = normalized
        self.hits += 1
        self.disk_hits += 1
        return _normalize_match(normalized)

    def put(
        self,
        n: int,
        prev_sha256: str,
        next_sha256: str,
        match: dict[str, Any],
        *,
        recorded_shared: bool = False,
    ) -> None:
        key = (n, prev_sha256, next_sha256, recorded_shared)
        normalized = _normalize_match(match)
        self._memory[key] = normalized
        path = self.entry_path(n, prev_sha256, next_sha256, recorded_shared=recorded_shared)
        if path is None:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        serializable = copy.deepcopy(normalized)
        if isinstance(serializable.get("clusters"), tuple):
            serializable["clusters"] = list(serializable["clusters"])
        envelope = {
            "schema": MATCH_CACHE_SCHEMA,
            "params_digest": MATCH_PARAMS_DIGEST,
            "n": n,
            "prev_sha256": prev_sha256,
            "next_sha256": next_sha256,
            "recorded_shared": recorded_shared,
            "match": serializable,
        }
        body = json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(body)
            tmp_path.replace(path)
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise

    def match_pair(
        self,
        prev: dict[str, Any],
        nxt: dict[str, Any],
        prev_render: list[dict[str, Any]],
        nxt_render: list[dict[str, Any]],
        manifest_entry_next: dict[str, Any],
        *,
        manifest_entry_previous: dict[str, Any],
        prev_sha256: str | None = None,
        next_sha256: str | None = None,
    ) -> dict[str, Any]:
        n = int(prev["n"])
        left_digest = (
            prev_sha256 if prev_sha256 is not None else frame_digest(prev, prev_render)
        )
        right_digest = next_sha256 if next_sha256 is not None else frame_digest(nxt, nxt_render)
        recorded = recorded_shared_picture(manifest_entry_previous, manifest_entry_next)
        hit = self.get(n, left_digest, right_digest, recorded_shared=recorded)
        if hit is not None:
            return hit
        self.misses += 1
        computed = match_pair(
            prev,
            nxt,
            prev_render,
            nxt_render,
            manifest_entry_next,
            manifest_entry_previous=manifest_entry_previous,
        )
        self.put(n, left_digest, right_digest, computed, recorded_shared=recorded)
        return computed


# ------------------------------------------------------------------------ motion and statistics


def block_pose(a: tuple, b: tuple, block: dict | None, u: float) -> tuple[float, float, float]:
    """Where a square is at progress u of the move, as the page draws it: a block member rides
    its block's rotation about the source pivot while the pivot slides to its target, plus its
    own residual; a square alone slides straight and turns about its own centre."""
    if block is None:
        return (
            a[0] + (b[0] - a[0]) * u,
            a[1] + (b[1] - a[1]) * u,
            a[2] + angle_delta(a[2], b[2]) * u,
        )
    turn = block["turn"]
    dx, dy = a[0] - block["from"][0], a[1] - block["from"][1]
    ct, st = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    rx = b[0] - (block["to"][0] + ct * dx - st * dy)
    ry = b[1] - (block["to"][1] + st * dx + ct * dy)
    c, s = math.cos(math.radians(turn * u)), math.sin(math.radians(turn * u))
    px = block["from"][0] + (block["to"][0] - block["from"][0]) * u
    py = block["from"][1] + (block["to"][1] - block["from"][1]) * u
    return (
        px + c * dx - s * dy + rx * u,
        py + s * dx + c * dy + ry * u,
        a[2] + member_turn(turn, a[2], b[2]) * u,
    )


def member_turn(block_turn: float, a: float, b: float) -> float:
    """A block member's own turn, as the page computes it: the block's turn plus the correction
    to its own final tilt, taken the way round that keeps the total smallest (a square riding a
    45 degree block that ends upright is an exact tie, and stays upright rather than going round
    by 90)."""
    d = (b - a - block_turn) % 90.0
    one, other = block_turn + d, block_turn + d - 90.0
    return one if abs(one) <= abs(other) + 1e-9 else other


def crossing_count(prev: dict, nxt: dict, match: dict) -> tuple[int, float]:
    """Square pairs whose centres come within CROSSING_DISTANCE along the page's own paths."""
    n = prev["n"]
    if n < 2:
        return 0, float("inf")
    mapping = match["map"]
    p = prev["xy"]
    q = np.array([nxt["squares"][j][:2] for j in mapping])
    moving = np.linalg.norm(q - p, axis=1) > 1e-6
    if not moving.any():
        return 0, float("inf")
    close = np.zeros((n, n), dtype=bool)
    min_distance = float("inf")
    iu = np.triu_indices(n, 1)
    involved = (moving[:, None] | moving[None, :])[iu]
    blocks = match["blocks"]
    for t in np.linspace(0.0, 1.0, CROSSING_SAMPLES):
        c = np.array(
            [
                block_pose(
                    prev["squares"][i],
                    nxt["squares"][mapping[i]],
                    blocks[match["block_of"][i]] if match["block_of"][i] >= 0 else None,
                    float(t),
                )[:2]
                for i in range(n)
            ]
        )
        d = np.sqrt(((c[:, None, :] - c[None, :, :]) ** 2).sum(-1))[iu]
        # Stationary touching neighbours sit at distance exactly 1; only moving pairs count.
        if involved.any():
            min_distance = min(min_distance, float(d[involved].min()))
        close[iu] |= (d < CROSSING_DISTANCE) & involved
    return int(close[iu].sum()), min_distance


def square_corners(x: float, y: float, angle: float) -> np.ndarray:
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return np.array(
        [
            (x + c * dx - s * dy, y + s * dx + c * dy)
            for dx, dy in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
        ]
    )


def squares_overlap(a: tuple, b: tuple, depth: float = 1e-6) -> bool:
    """Two unit squares overlap with positive area (separating-axis test; touching does not
    count)."""
    ca, cb = square_corners(*a), square_corners(*b)
    for angle in (a[2], b[2]):
        for axis_angle in (angle, angle + 90.0):
            axis = np.array(
                [math.cos(math.radians(axis_angle)), math.sin(math.radians(axis_angle))]
            )
            pa, pb = ca @ axis, cb @ axis
            if pa.max() <= pb.min() + depth or pb.max() <= pa.min() + depth:
                return False
    return True


def arrival_overlaps(prev: dict, nxt: dict, new_index: int) -> list[int]:
    """The squares of n that the arriving square covers when it appears at its final pose before
    anything else has moved: the instant the default staging shows."""
    new = nxt["squares"][new_index]
    return [i for i, sq in enumerate(prev["squares"]) if squares_overlap(sq, new)]


def pair_stats(prev: dict, nxt: dict, match: dict) -> dict:
    n = prev["n"]
    mapping = match["map"]
    disp = []
    rot = []
    for i in range(n):
        x0, y0, a0 = prev["squares"][i]
        x1, y1, a1 = nxt["squares"][mapping[i]]
        disp.append(math.hypot(x1 - x0, y1 - y0))
        rot.append(abs(angle_delta(a0, a1)))
    crossings, min_pass = crossing_count(prev, nxt, match)
    scale = max(prev["side"], nxt["side"])
    moving = [
        i for i in range(n) if disp[i] > MOVE_TOLERANCE or rot[i] > ROTATION_TOLERANCE_DEG
    ]
    in_block = [i for i in range(n) if match["block_of"][i] >= 0]
    moving_in_block = [i for i in moving if match["block_of"][i] >= 0]
    rigid = [i for b in match["blocks"] for i in b["members"]]
    riders = [i for b in match["blocks"] for i in b["riders"]]
    # A hop: a square sliding alone by half a unit or more without turning, the conveyor's step.
    hops = [
        i
        for i in moving
        if match["block_of"][i] < 0 and disp[i] >= 0.5 and rot[i] <= ROTATION_TOLERANCE_DEG
    ]
    overlaps = arrival_overlaps(prev, nxt, match["new"])
    return {
        "n": n,
        "kind": match["kind"],
        "side_from": round(prev["side"], 6),
        "side_to": round(nxt["side"], 6),
        "mean_displacement": round(sum(disp) / n, 4),
        "max_displacement": round(max(disp), 4),
        "max_displacement_normalised": round(max(disp) / scale, 4),
        "moved_over_0_5": sum(1 for d in disp if d > 0.5),
        "moved_over_1_0": sum(1 for d in disp if d > 1.0),
        "rotated": sum(1 for r in rot if r > ROTATION_TOLERANCE_DEG),
        "max_rotation_deg": round(max(rot), 3),
        "crossings": crossings,
        # How many exchanges the repair took on this pair: the number of times two squares were
        # shorter off in each other's place than in the one the assignment gave them.
        "crossings_undone": match.get("crossings_undone", 0),
        "min_pass_distance": None if min_pass == float("inf") else round(min_pass, 3),
        "matching_cost": round(match["cost"], 6),
        "new_index": match["new"],
        "new_rule": match["new_rule"],
        "new_tied": match["new_tied"],
        "new_index_hungarian": match["new_hungarian"],
        "new_choice_differs": match["new"] != match["new_hungarian"],
        "clusters_from": match["clusters"][0],
        "clusters_to": match["clusters"][1],
        "links_found": match["links"],
        "block_count": len(match["blocks"]),
        "in_block": len(in_block),
        "rigid_members": len(rigid),
        "riders": len(riders),
        "individual": n - len(in_block),
        "moving": len(moving),
        "moving_in_block": len(moving_in_block),
        "moving_individually": len(moving) - len(moving_in_block),
        "alone_hops": len(hops),
        "stationary": n - len(moving),
        "block_residual_mean": round(
            sum(b["residual_mean"] * len(b["members"]) for b in match["blocks"]) / len(rigid), 4
        )
        if rigid
        else 0.0,
        "block_residual_max": max((b["residual_max"] for b in match["blocks"]), default=0.0),
        "rider_drift_max": max((b["drift_max"] for b in match["blocks"]), default=0.0),
        "arrival_overlaps": len(overlaps),
        "arrival_overlap_ids": overlaps,
        "blocks": match["blocks"],
        "block_of": match["block_of"],
        "map": mapping,
    }


def identity_chain(matches: dict[int, dict], *, n_max: int = N_MAX) -> dict[int, list[int]]:
    """For each n, the global identity of every positional square: identity k is born as the new
    square of step k and follows the per-pair maps ever after."""
    identities = {1: [1]}
    for n in range(1, n_max):
        match = matches[n]
        nxt = [0] * (n + 1)
        for i, j in enumerate(match["map"]):
            nxt[j] = identities[n][i]
        nxt[match["new"]] = n + 1
        if sorted(nxt) != list(range(1, n + 2)):
            raise ValueError(f"identity chain breaks at {n}->{n + 1}")
        identities[n + 1] = nxt
    return identities


# --------------------------------------------------------------------------- facts


FRACTION_RE = re.compile(r"\((\d+)/(\d+)\)")
SQRT_RE = re.compile(r"\s*sqrt\((\d+)\)")
VULGAR = {"1/2": "½", "1/3": "⅓", "2/3": "⅔", "1/4": "¼", "3/4": "¾"}
# `side.display` and `lower.display` as the composite record writes them: s(n), a relation, a
# value.
SIDE_DISPLAY = re.compile(r"^s\((\d+)\) ([=≤≥]) (.+)$")


def pretty_exact(form: str | None) -> str | None:
    if not form:
        return None
    text = SQRT_RE.sub(lambda m: f"√{m.group(1)}", form)

    def fraction(m: re.Match) -> str:
        key = f"{m.group(1)}/{m.group(2)}"
        # U+2044 FRACTION SLASH and, below, U+2212 MINUS SIGN: the typography the page
        # draws. ASCII substitutes would change the rendered bytes.
        return VULGAR.get(key, f"({m.group(1)}⁄{m.group(2)})")  # noqa: RUF001

    text = FRACTION_RE.sub(fraction, text)
    return text.replace(" + ", " + ").replace(" - ", " − ")  # noqa: RUF001


def load_facts(manifest_entries: dict[int, dict]) -> dict[str, dict]:
    figure = json.loads(COMPOSITE.read_text())["figure"]
    facts = {}
    for entry in figure["entries"]:
        n = entry["n"]
        side = entry["side"]
        relation = "=" if side["relation"] == "equality" else "≤"
        match = SIDE_DISPLAY.match(side["display"])
        if (
            match is None
            or int(match.group(1)) != n
            or (match.group(2) == "=") != (relation == "=")
        ):
            raise ValueError(
                f"n={n}: side display {side['display']!r} does not read as s({n}) with its "
                f"relation"
            )
        value_text = match.group(3)
        # The proved lower bound, read as the slideshow reads it: shown for every open n, and
        # the record's own display must read `s(n) ≥ value`. Proved n leave the slot empty.
        lower = entry["lower"]
        lower_value = None
        if lower["shown"]:
            lmatch = SIDE_DISPLAY.match(lower["display"])
            if lmatch is None or lmatch.group(2) != "≥" or int(lmatch.group(1)) != n:
                raise ValueError(
                    f"n={n}: lower display {lower['display']!r} does not read as s({n}) ≥ value"
                )
            lower_value = lmatch.group(3)
        kind = manifest_entries[n]["source"]["kind"]
        badges = []
        for badge in entry["badges"]:
            key = (badge["glyph"], badge["style"])
            if key not in BADGE_VOCABULARY:
                raise ValueError(f"n={n}: badge {key} is not in the poster's vocabulary")
            if badge["glyph"] != "R":
                badges.append(
                    {
                        "glyph": badge["glyph"],
                        "style": badge["style"],
                        "meaning": badge["meaning"],
                    }
                )
        # The producer assesses the displayed witness; alternate catalogue variants do
        # not establish rigidity for this geometry. Legacy records carry the same fact
        # through their R badge until the binary assessment is regenerated.
        known_rigid = entry["rigidity"].get(
            "known_rigid", any(badge["glyph"] == "R" for badge in entry["badges"])
        )
        if known_rigid:
            badges.append({"glyph": "R", "style": "solid", "meaning": "known rigid"})
        # What the record leaves open for this n, in the panel's fixed order.
        open_items = []
        if entry["optimality"]["status"] == "open":
            open_items.append("optimality")
        if entry["exactness"]["state"] not in ("closed-form", "minimal-polynomial"):
            open_items.append("exact value")
        # A missing known-rigid assessment is not an open question. The panel displays
        # one dark R where the selected geometry is known rigid; proof/source assurance
        # and dates remain in the canonical rigidity record.
        facts[str(n)] = {
            "relation": relation,
            # The TeX the panel's lines are set from, rendered below, once, for every n.
            # The bound is the panel's statement and has to carry across a room, so it is set in
            # the bold companions of the same faces rather than in a heavier weight of something
            # else. The closed form stays regular: it annotates the bound rather than competing
            # with it.
            #
            # **One chained inequality, not two lines.** `4.59 <= s(17) <= 4.67553` is what is
            # known about s(17), and writing it as two statements made a reader assemble it --
            # and put the lower bound, which is the harder half to prove, second. Where the
            # value is known exactly there is nothing to chain and nothing to distinguish, so
            # the equality is stated alone and in ink: a colour there would imply a bound it is
            # not.
            #
            # Only the VALUES take a colour, never `s(n)` or a relation. `s(n)` names the same
            # quantity throughout and colouring it would say two different things were meant.
            "tex_side": BOLD % bound_tex(n, relation, value_text, lower_value),
            "tex_lower": None,
            # The headline under the packing, set as mathematics like everything else.
            "tex_headline": BOLD % f"n = {n}",
            "tex_exact": (
                None
                if not entry["exactness"].get("exact_form")
                else "= " + tex_of_exact(entry["exactness"]["exact_form"])
            ),
            "side": value_text,
            "exact": pretty_exact(entry["exactness"].get("exact_form")),
            "exact_state": entry["exactness"]["state"],
            "degree": entry["exactness"].get("degree"),
            "status": entry["optimality"]["status"],
            "lower": lower_value,
            "kind": kind,
            "badges": badges,
            "star": bool(lower["recent_result"]),
            "open": open_items,
        }
    # One call to KaTeX for the whole corpus rather than one per expression: the cost is a node
    # start, and there are about a thousand expressions behind it.
    keys = ("tex_side", "tex_lower", "tex_exact", "tex_headline")
    order = [
        (n, key) for n in sorted(facts, key=int) for key in keys if facts[n][key] is not None
    ]
    rendered = katex_html([facts[n][key] for n, key in order])
    for (n, key), html in zip(order, rendered, strict=True):
        facts[n][key.replace("tex_", "html_")] = html
    for fact in facts.values():
        for key in keys:
            fact.setdefault(key.replace("tex_", "html_"), None)
            del fact[key]
    return facts


# --------------------------------------------------------------------------- citations


#: The contract `CITATIONS` is written under, and the shape of the tool that writes it. The
#: generator is matched rather than named: the page is built from the file, not from the tool,
#: and a module named here would read as one this build runs (`test_build_site_inputs`).
CITATIONS_CONTRACT = "packing.squares:BoundCitations/v1"
CITATIONS_GENERATOR = re.compile(r"devtools\.\w+")
#: The longest line the facts column takes at the stage's small type, the reference and its
#: note together. The contract's own limit, repeated here because this is where a longer one
#: would reach the page.
CITATION_TEXT_MAX = 66
#: One aside after a reference: what the register and this project have to say about the
#: bound, as `build_bound_citations.note` composes it.
CITATION_NOTE = re.compile(
    r"\((reported|confirmed T-\d{3}(, T-\d{3})*|reported; confirmed T-\d{3}(, T-\d{3})*)\)"
)
CITATION_BASES = frozenset({"external", "project"})
CITATION_ASSURANCES = frozenset({"verified", "reported"})
RESULT_ID = re.compile(r"T-\d{3,}")
DECIMAL = re.compile(r"\d+(?:\.(\d+))?")


def latin_face_covers(text: str) -> bool:
    """Whether every character of `text` is drawn by the embedded latin faces.

    A reference line outside `LATIN_RANGE` would be set in whatever system face the browser
    falls back to, a different face on every machine a capture is cut on.
    """
    spans = []
    for part in LATIN_RANGE.split(","):
        low, _, high = part.strip().removeprefix("U+").partition("-")
        spans.append((int(low, 16), int(high or low, 16)))
    return all(any(low <= ord(ch) <= high for low, high in spans) for ch in text)


def stage_spelling(text: str) -> str:
    """`text` as the embedded latin faces can set it: a letter outside Latin-1 that
    decomposes to a Latin-1 letter and accents is set as that letter alone.

    The faces draw Latin-1 and little beyond it (`LATIN_RANGE`), so Karakuş's `ş` would
    fall back to whatever system face a browser has. The fold is the stage's alone and is
    made here, as the page loads its citations: `bound-citations.json`, the bibliography,
    the case records and every other page keep the whole spelling. Characters with no
    Latin-1 base, such as dashes and quotation marks, are left for the faces' own ranges to
    cover or `latin_face_covers` to refuse.
    """
    folded = []
    for character in text:
        if ord(character) <= 0xFF:
            folded.append(character)
            continue
        decomposed = unicodedata.normalize("NFKD", character)
        base = "".join(part for part in decomposed if not unicodedata.combining(part))
        latin = bool(base) and all(ord(part) <= 0xFF for part in base)
        folded.append(base if latin else character)
    return "".join(folded)


def same_decimal(cited: str, drawn: str) -> bool:
    """Whether a citation's value names the number the stage draws, where both are decimals.

    Compared to one unit in the last place of the shorter, since the stage rounds the register's
    value to its own precision; a value that is not a plain decimal is not compared.
    """
    a, b = DECIMAL.fullmatch(cited), DECIMAL.fullmatch(drawn)
    if a is None or b is None:
        return True
    places = min(len(a.group(1) or ""), len(b.group(1) or ""))
    return abs(Fraction(cited) - Fraction(drawn)) <= Fraction(1, 10**places)


def _citation(value: Any, n: int, bound: str) -> dict[str, str | None] | None:
    """One bound's citation, checked against the contract, as the page carries it."""
    if value is None:
        return None
    where = f"bound citations, n = {n}, {bound}"
    if not isinstance(value, dict):
        raise TypeError(f"{where}: a citation is an object or null, not {value!r}")
    text, basis, assurance = value.get("text"), value.get("basis"), value.get("assurance")
    if not isinstance(text, str) or not text or text != text.strip() or "\n" in text:
        raise ValueError(f"{where}: the reference must be one trimmed line, not {text!r}")
    text = stage_spelling(text)
    # Everything this project has to say about the bound is one parenthesis after the
    # reference, and the two share the column's one line, so they are measured together.
    note = value.get("note")
    if note is not None and not (isinstance(note, str) and CITATION_NOTE.fullmatch(note)):
        raise ValueError(f"{where}: the note {note!r} is not one parenthesis of text")
    # A lower bound that stands in for a published result found unsound names that work
    # between its reference and its note, `corrects Nagamochi 2005` (the owner,
    # 2026-10-02); it shares the one line, so it is measured with them.
    corrects = _corrects_tag(value.get("corrects"), where, bound)
    line = " ".join(part for part in (text, corrects, note) if part)
    if len(line) > CITATION_TEXT_MAX:
        raise ValueError(
            f"{where}: {line!r} is {len(line)} characters, over the {CITATION_TEXT_MAX} the "
            f"facts column takes"
        )
    if not latin_face_covers(line):
        raise ValueError(f"{where}: {line!r} has characters the page's faces do not draw")
    if basis not in CITATION_BASES or assurance not in CITATION_ASSURANCES:
        raise ValueError(
            f"{where}: basis {basis!r} and assurance {assurance!r} are not the contract's"
        )
    result, key = value.get("result"), value.get("source_key")
    if result is not None and not (isinstance(result, str) and RESULT_ID.fullmatch(result)):
        raise ValueError(f"{where}: result {result!r} is not a T-NNN identifier")
    if key is not None and not isinstance(key, str):
        raise TypeError(f"{where}: source_key {key!r} is not a string")
    if not isinstance(value.get("value"), str):
        raise TypeError(f"{where}: the value it cites is not a string: {value.get('value')!r}")
    return {
        "text": text,
        "corrects": corrects,
        "note": note,
        "basis": basis,
        "assurance": assurance,
    }


def _corrects_tag(value: Any, where: str, bound: str) -> str | None:
    """`corrects Nagamochi 2005` for a citation naming the published work it corrects."""
    if value is None:
        return None
    if bound != "lower":
        raise ValueError(f"{where}: only a lower bound corrects a published result")
    if not isinstance(value, dict) or not isinstance(value.get("credit"), str):
        raise TypeError(f"{where}: corrects is an object with a credit, not {value!r}")
    result = value.get("result")
    if not (isinstance(result, str) and RESULT_ID.fullmatch(result)):
        raise ValueError(f"{where}: corrects names result {result!r}, not a T-NNN identifier")
    return f"corrects {stage_spelling(value['credit'])}"


def load_citations(
    path: Path = CITATIONS,
    facts: dict[str, dict] | None = None,
    *,
    n_max: int = N_MAX,
) -> dict[str, Any]:
    """The stage's citations: the file's digest, and per n its lower and upper bound's source
    and the frontier case record that holds them.

    Absent, the page has nothing to cite and says so with a null digest; present, the file is
    admitted whole or the build stops, because a line the stage draws is a claim about who
    established a bound. Every n from 1 to `n_max` has one entry, in order, naming its own
    record, `n-017` for `packing/frontier/n-017.md`. An n that cites neither
    bound is left out of what the page carries. Where `facts` is given, each cited value must be
    the number the stage's bound line draws for that bound, so the section never cites a bound
    the line above it does not state.
    """
    if not path.is_file():
        return {"sha256": None, "entries": {}}
    raw = path.read_bytes()
    document = json.loads(raw)
    contract = (document.get("softschema") or {}).get("contract")
    body = document.get("citations") or {}
    generator = body.get("generated_by")
    if contract != CITATIONS_CONTRACT or not (
        isinstance(generator, str) and CITATIONS_GENERATOR.fullmatch(generator)
    ):
        raise ValueError(
            f"{path}: not a {CITATIONS_CONTRACT} file from a project tool "
            f"(contract {contract!r}, generated by {generator!r})"
        )
    entries = body.get("entries")
    if not isinstance(entries, list) or [
        entry.get("n") if isinstance(entry, dict) else None for entry in entries
    ] != list(range(1, n_max + 1)):
        raise ValueError(f"{path}: the entries are not one per n = 1..{n_max}, in order")
    cited: dict[str, dict[str, Any]] = {}
    for entry in entries:
        n = entry["n"]
        record = entry.get("record")
        if record != f"n-{n:03d}":
            raise ValueError(
                f"{path}: n = {n} names the record {record!r}, not its own frontier case "
                f"record n-{n:03d}"
            )
        pair = {bound: _citation(entry.get(bound), n, bound) for bound in ("lower", "upper")}
        if facts is not None:
            fact = facts[str(n)]
            drawn = {"lower": fact["lower"] or fact["side"], "upper": fact["side"]}
            for bound in ("lower", "upper"):
                value = (entry.get(bound) or {}).get("value")
                if value is not None and not same_decimal(value, drawn[bound]):
                    raise ValueError(
                        f"{path}: n = {n} cites {value} for its {bound} bound, and the stage "
                        f"draws {drawn[bound]}"
                    )
        if pair["lower"] is not None or pair["upper"] is not None:
            cited[str(n)] = {**pair, "record": record}
    return {"sha256": hashlib.sha256(raw).hexdigest(), "entries": cited}


#: What the page may call its version: the edition's status word while it has one, then its
#: semver core and the data commit it is pinned to, as `sqpack.release` writes the edition.
VERSION = re.compile(
    r"(?:[A-Za-z][A-Za-z-]* )?v\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?-[0-9a-f]{4,40}"
)


def checked_version(version: str) -> str:
    """A version held to the shape the page's decoder admits, which is refused rather than
    drawn on every frame of a video when it is not one."""
    if VERSION.fullmatch(version) is None:
        raise ValueError(f"{version!r} is not a version: vMAJOR.MINOR.PATCH-<data commit>")
    return version


def page_version() -> str:
    """The shared version the stage draws: `sqpack.release.PUBLICATION_EDITION`, which the
    explainer and the atlas print too. It is pinned there, so the page never asks git and builds
    alike from a shallow checkout, where git would name the checkout's commit as the data's."""
    return checked_version(PUBLICATION_EDITION)


# --------------------------------------------------------------------------- type metrics


def glyph_bounds(font, char: str) -> tuple[float, float]:
    """(yMin, yMax) of one glyph's ink in font units, from the glyf table."""
    name = font.getBestCmap()[ord(char)]
    glyph = font["glyf"][name]
    if glyph.numberOfContours == 0:
        raise ValueError(f"{char!r} has no outline")
    return float(glyph.yMin), float(glyph.yMax)


def approx_outline() -> dict:
    """KaTeX_Main's U+2248 as an SVG path in font units, with its advance and ink bounds.

    Coordinates are rounded to a tenth of a font unit, so the emitted path is the same
    bytes on every build (the slideshow candidate does the same). The page draws it in
    the badge box with `translate(tx baseline) scale(k -k)`, k = APPROX_FONT_SIZE / 1000,
    centred on its own ink as the atlas centres a math symbol.
    """
    from fontTools.pens.boundsPen import BoundsPen  # noqa: PLC0415
    from fontTools.pens.svgPathPen import SVGPathPen  # noqa: PLC0415
    from fontTools.ttLib import TTFont  # noqa: PLC0415

    # Read untyped, as `glyph_bounds` and `left_bearing` below also read their fonts: fontTools
    # fills a table's fields in when it decompiles it, so the stubs declare none of them and
    # `getBestCmap` is typed as optional even though a face without a cmap cannot be loaded.
    katex: Any = TTFont(KATEX_FONTS / "KaTeX_Main-Regular.woff2")
    if katex["head"].unitsPerEm != 1000:
        raise ValueError("KaTeX_Main is not on a 1000-unit em")
    glyph_set = katex.getGlyphSet()
    name = katex.getBestCmap()[ord("≈")]
    pen = SVGPathPen(glyph_set, ntos=lambda v: format(round(v, 1), "g"))
    glyph_set[name].draw(pen)
    bounds = BoundsPen(glyph_set)
    glyph_set[name].draw(bounds)
    _x0, y0, _x1, y1 = bounds.bounds
    return {
        "d": pen.getCommands(),
        "advance": glyph_set[name].width,
        "y0": round(y0, 1),
        "y1": round(y1, 1),
        "font_size": APPROX_FONT_SIZE,
        "stroke_units": APPROX_STROKE_UNITS,
    }


def median(values: list[float]) -> float:
    ordered = sorted(values)
    mid = len(ordered) // 2
    return ordered[mid] if len(ordered) % 2 else (ordered[mid - 1] + ordered[mid]) / 2


def left_bearing(font, char: str) -> float:
    """The glyph's left side bearing in em, from the hmtx table."""
    name = font.getBestCmap()[ord(char)]
    return font["hmtx"][name][1] / font["head"].unitsPerEm


def type_metrics() -> dict:
    """Lengths the page needs to place type and marks, read from the embedded faces.

    A badge glyph is centred in its box the way the atlas does it: letters on their cap
    height, `=` on the middle of its own ink, and `?` likewise; the approximately-equal
    sign is drawn from KaTeX_Main's outline. The numeral's box is offset from the `n =`
    line's so the two align on their ink: the italic n's left bearing at the line's size
    less the median digit's at the numeral's size, in the faces the page sets them in
    (revision 4: the regular face, whose digits carry more side bearing than the bold).
    """
    from fontTools.ttLib import TTFont  # noqa: PLC0415

    # Untyped for the same reason as in `approx_glyph`: `OS/2.sCapHeight` and `head.unitsPerEm`
    # are set when fontTools decompiles those tables, not declared by the stubs.
    sans: Any = TTFont(FONTS / "source-sans-3-latin-wght-normal.woff2")
    serif = TTFont(FONTS / f"pt-serif-latin-{NUMERAL_WEIGHT}-normal.woff2")
    italic = TTFont(FONTS / "pt-serif-latin-400-italic.woff2")

    def centre(font, chars: str) -> float:
        """The middle of the ink, in em; over several glyphs, the median."""
        return (
            median([(lo + hi) / 2 for lo, hi in (glyph_bounds(font, c) for c in chars)])
            / font["head"].unitsPerEm
        )

    cap = sans["OS/2"].sCapHeight / sans["head"].unitsPerEm
    letter_baseline = (BADGE_SIZE + BADGE_FONT_SIZE * cap) / 2
    math_baseline = BADGE_SIZE / 2 + BADGE_FONT_SIZE * centre(sans, "=")
    query_baseline = BADGE_SIZE / 2 + BADGE_FONT_SIZE * centre(sans, "?")
    digit_bearing_px = median([left_bearing(serif, d) for d in "0123456789"]) * NUMERAL_PX
    n_bearing_px = left_bearing(italic, "n") * N_LINE_PX
    return {
        "type_scale": TYPE_SCALE,
        "numeral_px": NUMERAL_PX,
        "numeral_weight": NUMERAL_WEIGHT,
        "n_line_px": N_LINE_PX,
        "headline_gap_px": HEADLINE_GAP_PX,
        # The gap bar's two ends, set by the same KaTeX as the panel's lines. They are the same
        # expression at every n, so they are rendered once here rather than per pair.
        "bound_html": dict(
            zip(
                ("area", "grid", "side_of", "n"),
                # `s(n)` for the stage's legend goes through the same KaTeX as everything else
                # it sits under: a legend that explained the panel's notation in a different
                # face would be explaining something the panel does not draw. So does the `n`
                # in its sentence, which is the same variable (the owner, 2026-09-21).
                katex_html([r"\sqrt{n}", r"\sqrt{n} + 1", r"s(n)", r"n"]),
                strict=True,
            )
        ),
        "digit_bearing_px": round(digit_bearing_px, 2),
        "n_bearing_px": round(n_bearing_px, 2),
        "badge_baseline": {
            "letter": round(letter_baseline, 3),
            "math": round(math_baseline, 3),
            "query": round(query_baseline, 3),
        },
        "approx": approx_outline(),
        "star_inset": STAR_INSET,
        "star_span": STAR_SPAN,
    }


# --------------------------------------------------------------------------- html


# --------------------------------------------------------------------------- the mathematics
KATEX_JS = KATEX_FONTS.parent / "katex.min.js"


def katex_css() -> str:
    """KaTeX's stylesheets, through the explainer's own inliner.

    **Reused rather than rewritten, and the reuse is the point.**
    `render_n11_lower_bounds_explainer.katex_css` already does this for the paper: it takes
    kpress's two stylesheets in kpress's order, inlines the faces the page can actually reach
    and drops the rest (every face is 30-40 kB), and it includes `katex-text-face.css` -- the
    composite that draws the letters and digits of mathematics from PT Serif and leaves the rest
    to the KaTeX faces. That composite is what makes the paper's mathematics look like the paper
    rather than like generic KaTeX, and it is exactly what the owner asked this panel to match.
    A second implementation here would have been a second thing to keep in step with kpress, and
    would have got the visual match wrong by leaving it out.
    """
    rendered = subprocess.run(
        (
            sys.executable,
            "-m",
            "devtools.render_n11_lower_bounds_explainer",
            "--emit-katex-css",
        ),
        cwd=PACKING,
        check=False,
        capture_output=True,
        text=True,
    )
    if rendered.returncode != 0:
        raise ValueError(
            "KaTeX CSS render failed\n"
            f"--- stderr ---\n{rendered.stderr.strip() or '(empty)'}\n"
            f"--- stdout ---\n{rendered.stdout.strip() or '(empty)'}"
        )
    return rendered.stdout


def bound_tex(n: int, relation: str, value: str, lower: str | None) -> str:
    """What is known about `s(n)`, as one statement.

    Three shapes, and which one is right is a question about the record rather than about
    typography: an exact value is an equality and stands alone in ink; an open value with a
    proved lower bound is a chain, scarlet on the left and green on the right; an open value
    with no lower bound on this page is the upper bound alone.
    """
    if relation == "=":
        return f"s({n}) = {value}"
    if lower is None:
        return f"s({n}) {LE} " + colour(UPPER_INK, value)
    return colour(LOWER_INK, lower) + f" {LE} s({n}) {LE} " + colour(UPPER_INK, value)


def tex_of_exact(form: str) -> str:
    """The recorded closed form as TeX.

    The composite writes these in a plain algebraic notation -- `(7/2) + (3/2)sqrt(2)` -- which
    is readable and is not typeset. This is the one translation between the two: a parenthesised
    quotient becomes a fraction and `sqrt(x)` becomes a radical. Everything else passes through
    because everything else is already TeX-safe: digits, signs and spaces.
    """

    def fraction(match: re.Match[str]) -> str:
        # `\dfrac`, not `\frac`. Inline style compresses a fraction to script size and squeezes
        # it between the lines around it, which on a poster reads as a smudge rather than as a
        # number. Display style gives it its full height, which is what the line has room for.
        return "\\dfrac{" + match.group(1) + "}{" + match.group(2) + "}"

    def radical(match: re.Match[str]) -> str:
        return "\\sqrt{" + match.group(1) + "}"

    out = re.sub(r"\((\d+)/(\d+)\)", fraction, form)
    return re.sub(r"sqrt\(([^()]+)\)", radical, out)


def katex_html(sources: list[str]) -> list[str]:
    """Render every expression once, through the vendored KaTeX, at build time.

    **Build time, not run time, and this is the point of it.** The panel's expressions are a
    fixed set -- three per n -- so there is nothing to render while anyone is watching, and the
    page does not have to carry a 280 kB typesetting engine to show them. It carries the
    answers.

    It is the same KaTeX the explainer sets its mathematics with, from the same vendored copy,
    so the panel's `s(11) <= 3.877084` is set the way the paper's is rather than approximated
    with hand-placed spans in a face that happens to have a relation glyph.
    """
    if not sources:
        return []
    done = subprocess.run(
        ["node", str(PACKAGE_ROOT / "tools/render-katex.ts"), str(KATEX_JS)],
        input=json.dumps(sources),
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        raise SystemExit(f"KaTeX rendering failed:\n{done.stderr[-2000:]}")
    return json.loads(done.stdout)


def font_css() -> str:
    """The embedded faces. Each latin face is limited to kpress's latin range and the symbols
    face to the relation code points, and the symbols face is size-adjusted to sit with PT
    Serif, as the slideshow candidate declares them."""
    blocks = []
    for family, weight, style, path in FONT_FACES:
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        symbols = family == "Atlas Symbols"
        unicode_range = SYMBOL_RANGE if symbols else LATIN_RANGE
        extra = f"size-adjust:{SYMBOL_SIZE_ADJUST};" if symbols else ""
        blocks.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:{style};"
            f"font-display:block;{extra}src:url(data:font/woff2;base64,{data}) format('woff2');"
            f"unicode-range:{unicode_range};}}"
        )
    return "\n".join(blocks)


def compact_frame(witness: dict, rendering: list[dict], identities: list[int]) -> dict:
    squares = []
    for (x, y, angle), row in zip(witness["squares"], rendering, strict=True):
        squares.append(
            [round(x, 6), round(y, 6), round(angle, 4), row["fill"], row["contacts"]]
        )
    return {"side": round(witness["side"], 9), "squares": squares, "ident": identities}


def default_shard_ranges(n_max: int) -> list[tuple[int, int]]:
    """Split `1..n_max` into contiguous shard ranges (`1-324`, `325-600`, `601-1024`, ...)."""
    if n_max < 1:
        raise ValueError(f"n_max must be >= 1 (got {n_max})")
    ranges: list[tuple[int, int]] = []
    start = 1
    for bound in DEFAULT_SHARD_BOUNDS:
        if start > n_max:
            break
        end = min(bound, n_max)
        ranges.append((start, end))
        start = end + 1
    while start <= n_max:
        end = min(start + 399, n_max)
        ranges.append((start, end))
        start = end + 1
    return ranges


def exact_grid_descriptor(
    n: int,
    frame: dict[str, Any],
    right_angle_shades: list[str],
) -> dict[str, Any] | None:
    """Return a compact `{ kind: "grid", k, n }` descriptor when `frame` is an exact row-major
    axis-aligned grid whose expanded poses, fills, and contact counts match bit-for-bit."""
    if frame.get("kind") == "grid":
        return copy.deepcopy(frame)
    side = frame.get("side")
    squares = frame.get("squares")
    ident = frame.get("ident")
    if (
        not isinstance(side, (int, float))
        or not isinstance(squares, list)
        or not isinstance(ident, list)
        or len(squares) != n
        or len(ident) != n
        or len(right_angle_shades) != 5
    ):
        return None
    k = round(side)
    if k < 1 or abs(side - k) > 1e-9 or n > k * k:
        return None
    for idx, entry in enumerate(squares):
        if not isinstance(entry, (list, tuple)) or len(entry) != 5:
            return None
        x, y, angle, fill, contacts = entry
        col = idx % k
        row = idx // k
        expected_contacts = (
            2
            + (1 if (col == k - 1 or idx + 1 < n) else 0)
            + (1 if (row == k - 1 or idx + k < n) else 0)
        )
        shade_index = 0 if expected_contacts >= 4 else 4 - expected_contacts
        expected_fill = right_angle_shades[shade_index]
        if (
            abs(float(x) - (col + 0.5)) > 1e-9
            or abs(float(y) - (row + 0.5)) > 1e-9
            or abs(float(angle)) > 1e-9
            or fill != expected_fill
            or int(contacts) != expected_contacts
        ):
            return None
    descriptor: dict[str, Any] = {"kind": "grid", "k": k, "n": n}
    if ident != list(range(1, n + 1)):
        descriptor["ident"] = [int(item) for item in ident]
    return descriptor


def write_sharded_corpus(
    payload: dict[str, Any],
    out_dir: Path,
    *,
    shard_ranges: list[tuple[int, int]] | None = None,
    compact_grids: bool = True,
) -> dict[str, Any]:
    """Write a corpus payload as `corpus-index.json` plus content-hashed range shards.

    Exact axis-aligned grid frames can be compacted to `{ kind: "grid", k, n }` descriptors so
    high-`n` exact grids carry zero JSON pose bloat and expand deterministically in O(n).
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    n_max = int(payload["n_max"])
    ranges = shard_ranges if shard_ranges is not None else default_shard_ranges(n_max)
    right_angle_shades = list(payload["colour"]["shades"][0])
    frames_by_n = {int(k): v for k, v in payload["frames"].items()}
    facts_by_n = {int(k): v for k, v in payload["facts"].items()}
    pairs_by_n = sorted(payload["pairs"], key=lambda item: int(item["n"]))

    shard_descriptors: list[dict[str, Any]] = []
    for lo, hi in ranges:
        shard_frames: dict[str, Any] = {}
        shard_facts: dict[str, Any] = {}
        for n in range(lo, hi + 1):
            if n in frames_by_n:
                frame = frames_by_n[n]
                if compact_grids:
                    compacted = exact_grid_descriptor(n, frame, right_angle_shades)
                    shard_frames[str(n)] = compacted if compacted is not None else frame
                else:
                    shard_frames[str(n)] = frame
            if n in facts_by_n:
                shard_facts[str(n)] = facts_by_n[n]
        shard_pairs = [pair for pair in pairs_by_n if lo <= int(pair["n"]) <= hi]
        if not shard_frames and not shard_facts and not shard_pairs:
            continue
        shard_doc = {
            "schema": CORPUS_SHARD_SCHEMA,
            "from": lo,
            "to": hi,
            "frames": shard_frames,
            "facts": shard_facts,
            "pairs": shard_pairs,
        }
        shard_name = f"corpus-shard-{lo}-{hi}.json"
        shard_bytes = json.dumps(
            shard_doc, separators=(",", ":"), sort_keys=True, ensure_ascii=False
        ).encode("utf-8")
        (out_dir / shard_name).write_bytes(shard_bytes)
        shard_descriptors.append(
            {
                "path": shard_name,
                "from": lo,
                "to": hi,
                "sha256": hashlib.sha256(shard_bytes).hexdigest(),
            }
        )

    index_doc = {
        "schema": CORPUS_SHARD_INDEX_SCHEMA,
        "version": payload["version"],
        "citations": payload["citations"],
        "timing": payload["timing"],
        "arrival_fraction": payload["arrival_fraction"],
        "motion_phases": payload["motion_phases"],
        "n_max": n_max,
        "metrics": payload["metrics"],
        "star_points": payload["star_points"],
        "sequence_kinds": payload["sequence_kinds"],
        "colour": payload["colour"],
        "shards": shard_descriptors,
    }
    index_bytes = json.dumps(
        index_doc, separators=(",", ":"), sort_keys=True, ensure_ascii=False
    ).encode("utf-8")
    (out_dir / "corpus-index.json").write_bytes(index_bytes)
    return index_doc


def _fold_quarter_turn(angle: float) -> float:
    """An angle folded into [0, 90), with the arithmetic `foldAngle` in `colour.ts` uses."""
    return math.fmod(math.fmod(angle, 90.0) + 90.0, 90.0)


#: Under the 0.0001 step between four-place angles, over float noise (`atlas_angle_centres`).
_TIE = 1e-9


def _quarter_turn_gap(left: float, right: float) -> float:
    distance = abs(_fold_quarter_turn(left) - _fold_quarter_turn(right))
    return min(distance, 90.0 - distance)


def atlas_angle_centres(
    witnesses: dict[int, dict], tolerance: float = COLOUR_ANGLE_TOLERANCE_DEGREES
) -> list[float]:
    """The angle classes every frame shares, as one centre each, sorted.

    The colourer used to cluster each frame's tilts on their own and cut the folded quarter
    turn into fixed five-degree bands, so two frames' classes less than the tolerance apart
    could fall either side of a band edge and draw in two colours: n = 29's 64.9387 and
    T-151's 65.2889 at n = 272 did, in slots 14 and 15 (#553, review C1; #554). These centres
    are drawn once from every witness of the atlas, whichever pairs a payload embeds, so a
    class means the same thing in every frame and the colourer takes a class's slot from its
    shared centre.

    Each angle is taken as the page receives it (rounded to four places, as `compact_frame`
    writes it) and folded. Angles within the tolerance of 0 or 45 degrees are the two pinned
    classes and are left out. The rest are visited most frequent first, ties by angle, and an
    angle further than the tolerance from every centre so far becomes a centre. So every
    atlas angle lies within the tolerance of a centre, and the page puts it in the nearest;
    and no two centres are within the tolerance of each other, so no two classes of any two
    frames are, which is what lets the contract hold every shared angle to one slot. A tilt
    can still sit a little either side of the line between two neighbouring classes, but that
    line is the atlas's, the same in every frame. Single linkage would leave no such line, but
    it chains the atlas's 1,009 distinct tilts into one class from 45.6 to 73.8 degrees.

    Four-place angles lie a multiple of 0.0001 apart, so `_TIE` only decides the one case
    float arithmetic could tip either way: an angle exactly the tolerance from a centre is
    held by it, here and on the page (`SHARED_TIE` in `colour.ts`), and never a centre itself.
    """
    counts: Counter[float] = Counter()
    for witness in witnesses.values():
        for _x, _y, angle in witness["squares"]:
            folded = round(_fold_quarter_turn(round(angle, 4)), 4)
            if (
                _quarter_turn_gap(folded, 0.0) > tolerance
                and _quarter_turn_gap(folded, 45.0) > tolerance
            ):
                counts[folded] += 1
    centres: list[float] = []
    for angle, _count in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        if all(_quarter_turn_gap(angle, centre) > tolerance + _TIE for centre in centres):
            centres.append(angle)
    return sorted(centres)


def colour_contract(witnesses: dict[int, dict]) -> dict:
    """The workbench colour inputs, derived from the shared renderer once per payload, and
    the angle classes shared across the whole atlas."""
    from sqpack.render.color import square_fill_palette  # noqa: PLC0415
    from sqpack.render.style import SQUARE_HUE_PALETTE  # noqa: PLC0415

    shades = square_fill_palette(
        hue_count=len(SQUARE_HUE_PALETTE),
        shades_per_hue=5,
    )
    return {
        "palette": SQUARE_HUE_PALETTE,
        "shades": shades,
        "angleToleranceDegrees": COLOUR_ANGLE_TOLERANCE_DEGREES,
        "angleCentres": atlas_angle_centres(witnesses),
    }


def asset(name: str) -> str:
    """The text of `assets/<name>`, without its final newline.

    The page's stylesheet and script live beside the template rather than inside it, because
    nothing could read them where they were: 395 lines of CSS and 5,079 of JavaScript sealed in
    an HTML file that is itself composed by Python string operations, so no formatter indented
    them, no linter parsed them and no editor coloured them as code. Each is now a file in the
    language it is written in, and every tool for that language applies to it.

    They are inlined here the way the faces are -- a `__TOKEN__` alone on a line, replaced with
    `str.replace`. **`str.replace` and not `%` or `.format`,** which is not a preference: the
    script is full of `{`, `}` and `%`, and a format string would read every one of them as its
    own punctuation. Interpolating code into a template is the seam that put a doubled backslash
    from an f-string into the rendered page and broke a line of mathematics in two.

    The final newline goes because the token's own line supplies it. The split was required to
    leave the built page byte-for-byte what it was, and the newline is where that is won or
    lost.
    """
    return (ASSETS / name).read_text(encoding="utf-8").removesuffix("\n")


def workbench_script() -> str:
    """The package-built classic browser application.

    The package build bundles `src/application.js` and the typed modules it imports into one
    strict script, and also compiles the browser benchmark probe. Building into a private
    temporary directory keeps generated assets out of the source tree and lets this generator
    continue producing one self-contained page.
    """
    tool = WORKBENCH_PACKAGE / "tools" / "build-assets.ts"
    with tempfile.TemporaryDirectory(prefix="squares-workbench-bundle-") as scratch:
        output = Path(scratch) / "workbench.js"
        built = subprocess.run(
            ("node", str(tool), scratch),
            cwd=REPO,
            check=False,
            capture_output=True,
            text=True,
        )
        if built.returncode != 0:
            msg = (
                f"workbench asset build exited {built.returncode}\n"
                f"--- stderr ---\n{built.stderr.strip() or '(empty)'}\n"
                f"--- stdout ---\n{built.stdout.strip() or '(empty)'}"
            )
            raise ValueError(msg)
        return output.read_text(encoding="utf-8").removesuffix("\n")


def build_html(template: str, payload: dict) -> str:
    data = json.dumps(payload, separators=(",", ":"), sort_keys=True, ensure_ascii=False)
    # A closing script tag inside JSON would end the data block early; there is none, but be
    # safe.
    data = data.replace("</", "<\\/")
    html = (
        # The page is assembled before it is filled: the stylesheet and the script go in first,
        # so a face, KaTeX or data token is substituted wherever it ends up standing.
        template.replace("__WORKBENCH_CSS__", asset("workbench.css"))
        .replace(
            "__WORKBENCH_JS__",
            workbench_script(),
        )
        .replace("__FONT_CSS__", font_css())
        .replace("__KATEX_CSS__", katex_css())
        .replace("__DATA__", data)
    )
    # Resource-bearing markup and CSS are inspected structurally. Script bodies are opaque:
    # `URL.createObjectURL(...)` creates a local download and is not a CSS `url(...)` fetch.
    assert_self_contained_html(html)
    return html


NUMBER_ARRAY_RE = re.compile(
    r"\[\s*((?:(?:-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?|null|true|false)\s*,\s*)*(?:-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?|null|true|false))\s*\]"
)


def compact_json(document: dict) -> str:
    """Indented JSON whose arrays of scalars sit on one line each, so the maps, the identity
    chain and the block members stay readable without a line per integer."""
    text = json.dumps(document, indent=1, sort_keys=True)
    return (
        NUMBER_ARRAY_RE.sub(lambda m: "[" + re.sub(r"\s+", " ", m.group(1)) + "]", text) + "\n"
    )


# --------------------------------------------------------------------------- summary


HISTOGRAM_BINS = [0.0, 0.001, 0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 12.0, float("inf")]


def summary_text(stats: list[dict]) -> str:
    lines = []
    kinds = {}
    for s in stats:
        kinds.setdefault(s["kind"], []).append(s)
    lines.append(
        "| kind | pairs | mean of max displacement | max of max displacement | "
        "pairs with any rotation | mean crossings |"
    )
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: |")
    for kind in ("prefix", "shared-picture", "matched"):
        rows = kinds.get(kind, [])
        if not rows:
            continue
        lines.append(
            f"| {kind} | {len(rows)} | "
            f"{sum(r['max_displacement'] for r in rows) / len(rows):.3f} | "
            f"{max(r['max_displacement'] for r in rows):.3f} | "
            f"{sum(1 for r in rows if r['rotated'] > 0)} | "
            f"{sum(r['crossings'] for r in rows) / len(rows):.1f} |"
        )
    lines.append("")
    total = len(stats)

    def under(x: float) -> int:
        return sum(1 for s in stats if s["max_displacement"] < x)

    lines.append(f"Pairs with max displacement under 1 unit: {under(1.0)} of {total}")
    lines.append(f"Pairs with max displacement under 3 units: {under(3.0)} of {total}")
    lines.append(
        f"Pairs with max displacement over 5 units: "
        f"{sum(1 for s in stats if s['max_displacement'] > 5.0)} of {total}"
    )
    lines.append(
        f"Pairs with max displacement over 10 units: "
        f"{sum(1 for s in stats if s['max_displacement'] > 10.0)} of {total}"
    )
    lines.append("")
    lines.append(
        f"Histogram of maximum matched displacement (unit-square units), all {total} pairs:"
    )
    lines.append("")
    lines.append("```")
    labels = [
        "exactly 0",
        "(0, 0.5)",
        "[0.5, 1)",
        "[1, 2)",
        "[2, 3)",
        "[3, 5)",
        "[5, 8)",
        "[8, 12)",
        "12 and over",
    ]
    counts = [0] * len(labels)
    for s in stats:
        d = s["max_displacement"]
        for i in range(len(labels)):
            lo, hi = HISTOGRAM_BINS[i], HISTOGRAM_BINS[i + 1]
            if (lo <= d < hi) if i > 0 else d < hi:
                counts[i] += 1
                break
    width = max(counts) or 1
    for label, count in zip(labels, counts, strict=True):
        bar = "#" * round(40 * count / width)
        lines.append(f"{label:>12} | {count:3d} {bar}")
    lines.append("```")
    lines.append("")
    matched = sorted(kinds.get("matched", []), key=lambda s: -s["max_displacement"])
    lines.append("Most chaotic pairs (by maximum displacement):")
    lines.append("")
    lines.append(
        "| pair | side | max disp | mean disp | moved >1 | rotated | crossings | blocks | "
        "moving in blocks | alone |"
    )
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    lines.extend(
        f"| {s['n']}→{s['n'] + 1} | {s['side_from']:.3f}→{s['side_to']:.3f} | "
        f"{s['max_displacement']:.2f} | {s['mean_displacement']:.2f} | "
        f"{s['moved_over_1_0']} | {s['rotated']} | {s['crossings']} | "
        f"{s['block_count']} | {s['moving_in_block']} | {s['moving_individually']} |"
        for s in matched[:15]
    )
    lines.append("")
    graceful = sorted(kinds.get("matched", []), key=lambda s: s["max_displacement"])
    lines.append("Most graceful matched pairs (by maximum displacement):")
    lines.append("")
    lines.append(
        "| pair | side | max disp | mean disp | moved >1 | rotated | crossings | blocks | "
        "moving in blocks | alone |"
    )
    lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    lines.extend(
        f"| {s['n']}→{s['n'] + 1} | {s['side_from']:.3f}→{s['side_to']:.3f} | "
        f"{s['max_displacement']:.2f} | {s['mean_displacement']:.2f} | "
        f"{s['moved_over_1_0']} | {s['rotated']} | {s['crossings']} | "
        f"{s['block_count']} | {s['moving_in_block']} | {s['moving_individually']} |"
        for s in graceful[:12]
    )
    lines.append("")
    by_rot = max(stats, key=lambda s: (s["rotated"], s["n"]))
    by_disp = max(stats, key=lambda s: (s["max_displacement"], s["n"]))
    lines.append(
        f"Largest matched rotation count: {by_rot['n']}→{by_rot['n'] + 1} "
        f"({by_rot['rotated']} squares rotate)"
    )
    lines.append(
        f"Largest maximum displacement: {by_disp['n']}→{by_disp['n'] + 1} "
        f"({by_disp['max_displacement']:.2f} units)"
    )
    lines.append("")
    lines.extend(block_summary_lines(kinds.get("matched", []), stats))
    lines.append("")
    lines.extend(run_time_lines([s["kind"] for s in stats]))
    return "\n".join(lines)


def beat_seconds(timing: dict[str, float]) -> float:
    """One pair's duration: all four spans, as the page's `timingDuration` adds them."""
    return sum(timing[span] for span in BEAT_SPANS)


def spans_text(timing: dict[str, float]) -> str:
    return ", ".join(f"{span} {timing[span]:g} s" for span in BEAT_SPANS)


def run_time_lines(
    kinds: list[str],
    *,
    timing: dict[str, float] = TIMING,
    static_timing: dict[str, float] = STATIC_TIMING,
) -> list[str]:
    """How long a continuous run over pairs of these kinds lasts, at the timings the page plays.

    The first line is the page's range duration at the default annealing level: a pair that
    rearranges plays `timing`, a static append `static_timing`, and nothing follows the last
    pair, whose dwell opens it. The second is the same run with the full beat for every pair.
    """
    static = sum(1 for kind in kinds if kind in STATIC_KINDS)
    moving = len(kinds) - static
    beat, static_beat = beat_seconds(timing), beat_seconds(static_timing)
    seconds = moving * beat + static * static_beat
    full = len(kinds) * beat
    # U+00D7 MULTIPLICATION SIGN: the character the summary prints.
    return [
        (
            f"A continuous run over all {len(kinds)} transitions, a pair that rearranges at "
            f"{spans_text(timing)} and a static append at {spans_text(static_timing)}: "
            f"{moving} × {beat:g} + {static} × {static_beat:g} = "  # noqa: RUF001
            f"{seconds:.2f} s = {seconds / 60:.1f} min"
        ),
        (
            f"With the full beat for every pair: {len(kinds)} × {beat:g} = "  # noqa: RUF001
            f"{full:.2f} s = {full / 60:.1f} min"
        ),
    ]


def block_summary_lines(matched: list[dict], stats: list[dict]) -> list[str]:
    """Revision 5's headline numbers: how the 158 assignment pairs move, the residuals, the
    new-square rule and the arrival overlap census."""
    lines = []
    m = len(matched)
    moving = sum(s["moving"] for s in matched)
    in_blocks = sum(s["moving_in_block"] for s in matched)
    lines.append(
        f"Block matching over the {m} assignment pairs "
        f"(clusters within {CLUSTER_ANGLE_TOL:g} degrees and a gap of {CLUSTER_GAP_TOL:g}, "
        f"residual tolerance {BLOCK_RESIDUAL_TOL:g}, discount {BLOCK_DISCOUNT:g}):"
    )
    lines.append("")
    mostly = sum(
        1 for s in matched if s["moving"] and s["moving_in_block"] >= 0.5 * s["moving"]
    )
    nearly_all = sum(
        1 for s in matched if s["moving"] and s["moving_in_block"] >= 0.9 * s["moving"]
    )
    entirely = sum(1 for s in matched if s["moving"] and s["moving_individually"] == 0)
    fallback = sum(1 for s in matched if s["moving_individually"] > 0)
    lines.append(
        f"- Moving squares carried by a block: {in_blocks} of {moving} "
        f"({100 * in_blocks / max(1, moving):.1f}%)"
    )
    lines.append(
        f"- Pairs whose moving squares are at least half in blocks: {mostly} of {m}; "
        f"at least nine in ten: {nearly_all}; all of them: {entirely}"
    )
    lines.append(
        f"- Pairs where some moving square fell back to a square-level move: {fallback} of {m}"
    )
    lines.append(
        f"- Blocks per pair: mean {sum(s['block_count'] for s in matched) / max(1, m):.1f}, "
        f"max {max((s['block_count'] for s in matched), default=0)}; "
        f"clusters per frame (from, to): "
        f"mean {sum(s['clusters_from'] for s in matched) / max(1, m):.1f}, "
        f"{sum(s['clusters_to'] for s in matched) / max(1, m):.1f}"
    )
    with_blocks = [s for s in matched if s["block_count"]]
    mean_res = sum(s["block_residual_mean"] * s["in_block"] for s in with_blocks) / max(
        1, sum(s["in_block"] for s in with_blocks)
    )
    lines.append(
        f"- Residual after the block transform, over block members: "
        f"mean {mean_res:.3f} units, "
        f"max {max((s['block_residual_max'] for s in with_blocks), default=0):.3f}; "
        f"pairs with a max residual over 0.2: "
        f"{sum(1 for s in with_blocks if s['block_residual_max'] > 0.2)}"
    )
    lines.append("")
    lines.append(f"New-square rule: {NEW_RULE}.")
    lines.append("")
    by_rule: dict[str, int] = {}
    for s in matched:
        by_rule[s["new_rule"]] = by_rule.get(s["new_rule"], 0) + 1
    for rule, count in sorted(by_rule.items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"- decided by {rule}: {count} pairs")
    differs = [s["n"] for s in matched if s["new_choice_differs"]]
    lines.append(f"- choice differs from revision 4's leftover: {len(differs)} of {m} pairs")
    lines.append(
        f"- tie sets larger than one: {sum(1 for s in matched if s['new_tied'] > 1)} pairs, "
        f"the largest {max((s['new_tied'] for s in matched), default=0)} candidates"
    )
    lines.append("")
    overlapping = [s for s in stats if s["arrival_overlaps"]]
    lines.append(
        f"Arrival overlap census (the new square at its final pose against the squares of n "
        f"before they move): {len(overlapping)} of {len(stats)} pairs, "
        f"{sum(s['arrival_overlaps'] for s in overlapping)} squares covered in all; "
        f"max {max((s['arrival_overlaps'] for s in stats), default=0)} in one pair; "
        f"mean over the overlapping pairs "
        f"{sum(s['arrival_overlaps'] for s in overlapping) / max(1, len(overlapping)):.2f}"
    )
    return lines


# --------------------------------------------------------------------------- main


class Stopwatch:
    """Wall time per named stage of the build, so a stage that gets slow says so.

    Every stage here is at least O(n^2) in the number of squares and one of them is a Hungarian
    assignment, which is cubic; the corpus runs them 323 times. A change that makes one of them
    quadratically worse would still finish, just slowly, and would be noticed as "the build
    feels slow" some weeks later. The timings go into the stats record beside the measurements
    they produced, so a regression is a diff rather than a memory.
    """

    def __init__(self) -> None:
        self.totals: dict[str, float] = {}

    @contextmanager
    def stage(self, name: str):
        started = time.perf_counter()
        try:
            yield
        finally:
            self.totals[name] = self.totals.get(name, 0.0) + (time.perf_counter() - started)

    def record(self) -> dict[str, float]:
        return {name: round(seconds, 3) for name, seconds in sorted(self.totals.items())}

    def report(self) -> str:
        rows = sorted(self.totals.items(), key=lambda kv: -kv[1])
        total = sum(self.totals.values())
        body = "\n".join(f"  {seconds:7.2f}s  {name}" for name, seconds in rows)
        return f"Build timings ({total:.1f}s in all):\n{body}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=PACKAGE_ROOT / "dist")
    parser.add_argument(
        "--all", action="store_true", help="also write index-all.html with every pair embedded"
    )
    parser.add_argument(
        "--citations",
        type=Path,
        default=CITATIONS,
        help="the bound citations the stage draws (default: the frontier register's)",
    )
    parser.add_argument(
        "--n-max",
        type=int,
        default=N_MAX,
        help=f"maximum n to include (default: {N_MAX}, up to {MAX_SUPPORTED_N})",
    )
    parser.add_argument(
        "--match-cache",
        type=Path,
        default=None,
        help="directory for deterministic per-pair Hungarian match cache files",
    )
    parser.add_argument(
        "--sharded-out",
        type=Path,
        default=None,
        help="optional output directory for sharded corpus-index.json + range shards",
    )
    args = parser.parse_args(argv)
    n_max: int = args.n_max
    if not 2 <= n_max <= MAX_SUPPORTED_N:
        raise SystemExit(f"--n-max must be between 2 and {MAX_SUPPORTED_N} (got {n_max})")
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)

    clock = Stopwatch()
    manifest = json.loads(MANIFEST.read_text())["atlas"]["entries"]
    manifest_by_n = {entry["n"]: entry for entry in manifest}
    with clock.stage("read the witnesses and renderings"):
        witnesses = {n: load_witness(n) for n in range(1, n_max + 1)}
        renderings = {n: load_rendering(n) for n in range(1, n_max + 1)}
    with clock.stage("read the facts"):
        facts = load_facts(manifest_by_n)
        citations = load_citations(args.citations, facts, n_max=n_max)
    version = page_version()

    match_cache = MatchCache(args.match_cache)
    frame_digests = {n: frame_digest(witnesses[n], renderings[n]) for n in range(1, n_max + 1)}

    stats = []
    matches = {}
    for n in range(1, n_max):
        with clock.stage("match the pairs"):
            match = match_cache.match_pair(
                witnesses[n],
                witnesses[n + 1],
                renderings[n],
                renderings[n + 1],
                manifest_by_n[n + 1],
                manifest_entry_previous=manifest_by_n[n],
                prev_sha256=frame_digests[n],
                next_sha256=frame_digests[n + 1],
            )
        matches[n] = match
        with clock.stage("measure the pairs"):
            stats.append(pair_stats(witnesses[n], witnesses[n + 1], match))
    with clock.stage("chain the identities"):
        identities = identity_chain(matches, n_max=n_max)

    summary = summary_text(stats)
    print(summary)
    if args.match_cache is not None:
        print(
            f"\nmatch cache ({args.match_cache}): "
            f"{match_cache.hits} hits ({match_cache.disk_hits} disk, "
            f"{match_cache.memory_hits} memory), {match_cache.misses} misses"
        )

    by_rot = max(stats, key=lambda s: (s["rotated"], s["n"]))["n"]
    by_disp = max(stats, key=lambda s: (s["max_displacement"], s["n"]))["n"]
    demo = sorted(
        n
        for n in set(
            REQUIRED_PAIRS
            + EXTRA_PAIRS
            + OPENING_RUN
            + SEQUENCE_RUN
            + [n_max - 1]
            + [by_rot, by_disp]
        )
        if 1 <= n < n_max
    )

    stats_doc = {
        "generated_by": "workbench_tools.build_candidate",
        "angle_weight": ANGLE_WEIGHT,
        "rotation_tolerance_deg": ROTATION_TOLERANCE_DEG,
        "crossing_distance": CROSSING_DISTANCE,
        # The build's own timings are deliberately NOT recorded here. They are a measurement of
        # this machine on this run, and writing them into the record made two runs differ in
        # bytes, against this generator's "two runs give identical bytes".
        # They are printed to stdout instead, where a measurement of the run belongs.
        "block_matching": {
            "cluster_angle_tol_deg": CLUSTER_ANGLE_TOL,
            "cluster_gap_tol": CLUSTER_GAP_TOL,
            "residual_tol": BLOCK_RESIDUAL_TOL,
            "block_min": BLOCK_MIN,
            "discount": BLOCK_DISCOUNT,
            "new_square_rule": NEW_RULE,
            "new_tie_tol": NEW_TIE_TOL,
        },
        "timing": TIMING,
        "arrival_fraction": ARRIVAL_FRACTION,
        "motion_phases": MOTION_PHASES,
        "embedded_pairs": demo,
        "largest_max_displacement_pair": by_disp,
        "largest_rotation_count_pair": by_rot,
        "identities": {str(n): identities[n] for n in range(1, n_max + 1)},
        "pairs": stats,
    }
    (out / "transition-stats.json").write_text(compact_json(stats_doc))
    # The footer the documentation floor requires on every durable Markdown file. It was being
    # maintained by HAND on a generated file, so every rebuild silently dropped it and the
    # floor only noticed on the next commit. A generated document's footer is the generator's to
    # write.
    (out / "stats-summary.md").write_text(STATS_BANNER + summary + "\n\n" + DOC_FOOTER)

    template = (ASSETS / "template.html").read_text()
    metrics = type_metrics()

    colour = colour_contract(witnesses)

    def payload_for(pair_ns: list[int]) -> dict:
        frame_ns = sorted({n for p in pair_ns for n in (p, p + 1)})
        return {
            "schema": CORPUS_SCHEMA,
            "version": version,
            "colour": colour,
            "frames": {
                str(n): compact_frame(witnesses[n], renderings[n], identities[n])
                for n in frame_ns
            },
            "pairs": [
                {
                    "n": n,
                    "kind": matches[n]["kind"],
                    "map": matches[n]["map"],
                    "new": matches[n]["new"],
                    "new_rule": matches[n]["new_rule"],
                    "new_tied": matches[n]["new_tied"],
                    "blocks": [
                        {
                            k: v
                            for k, v in b.items()
                            if k not in {"residual_mean", "residual_max"}
                        }
                        for b in matches[n]["blocks"]
                    ],
                    "block_of": matches[n]["block_of"],
                    # The square of frame n that arrived in the pair before: it keeps its
                    # scarlet outline through this pair's dwell. Known for every n from the
                    # full matching.
                    "prev_new": matches[n - 1]["new"] if n > 1 else None,
                    "stats": {
                        k: stats[n - 1][k]
                        for k in (
                            "max_displacement",
                            "mean_displacement",
                            "rotated",
                            "moved_over_1_0",
                            "crossings",
                            "block_count",
                            "moving",
                            "moving_in_block",
                            "moving_individually",
                            "block_residual_mean",
                            "block_residual_max",
                            "arrival_overlaps",
                        )
                    },
                }
                for n in pair_ns
            ],
            "facts": {str(n): facts[str(n)] for n in frame_ns},
            "citations": {
                "sha256": citations["sha256"],
                "entries": {
                    str(n): citations["entries"][str(n)]
                    for n in frame_ns
                    if str(n) in citations["entries"]
                },
            },
            "timing": TIMING,
            "arrival_fraction": ARRIVAL_FRACTION,
            "motion_phases": MOTION_PHASES,
            "n_max": n_max,
            "metrics": metrics,
            "star_points": STAR_POINTS,
            "sequence_kinds": {str(s["n"]): s["kind"] for s in stats},
        }

    print(
        f"\nversion {version}; citations: "
        + (
            f"{len(citations['entries'])} n cited, from {args.citations} "
            f"(sha256 {citations['sha256'][:12]})"
            if citations["sha256"] is not None
            else f"none, {args.citations} is absent"
        )
    )
    html = build_html(template, payload_for(demo))
    (out / "index.html").write_text(html)
    print(
        f"\nindex.html: {len(html.encode('utf-8'))} bytes, {len(demo)} pairs embedded: {demo}"
    )
    print()
    print(clock.report())
    if args.all or args.sharded_out is not None:
        full_payload = payload_for(list(range(1, n_max)))
        if args.sharded_out is not None:
            index_doc = write_sharded_corpus(full_payload, args.sharded_out)
            print(
                f"sharded corpus ({args.sharded_out}): "
                f"{len(index_doc['shards'])} shards written for n = 1..{n_max}"
            )
        if args.all:
            html_all = build_html(template, full_payload)
            (out / "index-all.html").write_text(html_all)
            print(
                f"index-all.html: {len(html_all.encode('utf-8'))} bytes, "
                f"{n_max - 1} pairs embedded"
            )
            # Revision 8: the workbench is the all-pairs build under the name the owner opens.
            # The sequence tab defaults to 1..100 and the single-step tab to 16 -> 17, and
            # neither exists in the 25-pair demo, so the file with everything in it is the one
            # that should be obvious.
            (out / "workbench.html").write_text(html_all)
            wb_size = len(html_all.encode("utf-8"))
            print(f"workbench.html: the same {wb_size} bytes, the file to open")
    return 0


if __name__ == "__main__":
    sys.exit(main())
