"""Equivalence, edge-case, and scaling checks for spatial bucketing in color contacts."""

from __future__ import annotations

import time
from collections.abc import Sequence
from decimal import Decimal, localcontext
from math import cos, sin
from pathlib import Path

from devtools.build_known_best_atlas import frame_from_witness
from sqpack.render import color
from sqpack.render.color import SideContact, assign_square_colors
from sqpack.render.model import PackingFrame, Point2, RenderSpec, RigidPose, SquareGeometry
from sqpack.render.numbers import scalar_from_decimal
from sqpack.witness import load_witness

ROOT = Path(__file__).resolve().parents[1]
REPRESENTATIVE_WITNESS_COUNTS = (1, 5, 11, 29, 83, 182, 270, 324)

_contact_box = color._contact_box  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
_edge_match_residual = color._edge_match_residual  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
_edge_wall_candidates = color._edge_wall_candidates  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
_edges = color._edges  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
_full_side_contacts = color._full_side_contacts  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
_orientation_distance = color._orientation_distance  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
_overlapping_box_pairs = color._overlapping_box_pairs  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
_overlapping_box_pairs_sweep = color._overlapping_box_pairs_sweep  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
_square_orientation = color._square_orientation  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]


def _point(x: Decimal | int | str, y: Decimal | int | str) -> Point2:
    return Point2(scalar_from_decimal(x), scalar_from_decimal(y))


def _axis_square(
    square_id: str,
    x: Decimal | int | str,
    y: Decimal | int | str,
    *,
    side: Decimal | int | str = 1,
) -> SquareGeometry:
    left = Decimal(str(x))
    bottom = Decimal(str(y))
    span = Decimal(str(side))
    with localcontext() as context:
        context.prec = 80
        right = left + span
        top = bottom + span
    return SquareGeometry(
        square_id,
        (
            _point(left, bottom),
            _point(right, bottom),
            _point(right, top),
            _point(left, top),
        ),
    )


def _rotated_square(
    square_id: str,
    center_x: Decimal,
    center_y: Decimal,
    angle_radians: float,
) -> SquareGeometry:
    half = Decimal("0.5")
    cos_a = Decimal(repr(cos(angle_radians)))
    sin_a = Decimal(repr(sin(angle_radians)))
    local_corners = (
        (-half, -half),
        (half, -half),
        (half, half),
        (-half, half),
    )
    with localcontext() as context:
        context.prec = 80
        corners = tuple(
            _point(
                center_x + dx * cos_a - dy * sin_a,
                center_y + dx * sin_a + dy * cos_a,
            )
            for dx, dy in local_corners
        )
    return SquareGeometry(
        square_id,
        corners,
        RigidPose(_point(center_x, center_y), scalar_from_decimal(repr(angle_radians))),
    )


def _reference_overlapping_box_pairs(
    boxes: Sequence[tuple[Decimal, Decimal, Decimal, Decimal]],
) -> list[tuple[int, int]]:
    pairs: list[tuple[int, int]] = []
    for left_index, (left_low_x, left_high_x, left_low_y, left_high_y) in enumerate(boxes):
        if left_low_x > left_high_x or left_low_y > left_high_y:
            continue
        for right_index in range(left_index + 1, len(boxes)):
            right_low_x, right_high_x, right_low_y, right_high_y = boxes[right_index]
            if right_low_x > right_high_x or right_low_y > right_high_y:
                continue
            if (
                left_high_x < right_low_x
                or right_high_x < left_low_x
                or left_high_y < right_low_y
                or right_high_y < left_low_y
            ):
                continue
            pairs.append((left_index, right_index))
    return pairs


def _reference_full_side_contacts(
    frame: PackingFrame,
    *,
    orientations: tuple[Decimal, ...],
    angle_tolerance: Decimal,
    contact_tolerance: Decimal,
) -> dict[int, tuple[SideContact, ...]]:
    """Unbucketed O(n^2) reference matching the original `_full_side_contacts` contract."""
    square_edges = tuple(_edges(square) for square in frame.squares)
    candidates: dict[int, list[list[SideContact]]] = {
        index: [[] for _edge in edges] for index, edges in enumerate(square_edges)
    }
    for square_index, edges in enumerate(square_edges):
        if _orientation_distance(orientations[square_index], Decimal(0)) > angle_tolerance:
            continue
        for edge_index, edge in enumerate(edges):
            candidates[square_index][edge_index].extend(
                contact
                for contact in _edge_wall_candidates(
                    edge, container_side=frame.container_side.projected
                )
                if contact.residual <= contact_tolerance
            )
    boxes = [_contact_box(edges, tolerance=contact_tolerance) for edges in square_edges]
    for left_index, left_edges in enumerate(square_edges):
        left_low_x, left_high_x, left_low_y, left_high_y = boxes[left_index]
        for right_index in range(left_index + 1, len(square_edges)):
            right_low_x, right_high_x, right_low_y, right_high_y = boxes[right_index]
            if (
                left_high_x < right_low_x
                or right_high_x < left_low_x
                or left_high_y < right_low_y
                or right_high_y < left_low_y
            ):
                continue
            if (
                _orientation_distance(orientations[left_index], orientations[right_index])
                > angle_tolerance
            ):
                continue
            for left_edge_index, left_edge in enumerate(left_edges):
                for right_edge_index, right_edge in enumerate(square_edges[right_index]):
                    residual = _edge_match_residual(left_edge, right_edge)
                    if residual > contact_tolerance:
                        continue
                    candidates[left_index][left_edge_index].append(
                        SideContact(frame.squares[right_index].square_id, residual)
                    )
                    candidates[right_index][right_edge_index].append(
                        SideContact(frame.squares[left_index].square_id, residual)
                    )
    return {
        square_index: tuple(
            min(edge_candidates, key=lambda contact: (contact.residual, contact.contact_id))
            for edge_candidates in edge_candidate_groups
            if edge_candidates
        )
        for square_index, edge_candidate_groups in candidates.items()
    }


def _contact_signature(
    contacts: dict[int, tuple[SideContact, ...]],
) -> dict[int, tuple[tuple[str, str], ...]]:
    """Preserve exact Decimal text (scale/exponent) as well as value and order."""
    return {
        square_index: tuple((contact.contact_id, str(contact.residual)) for contact in group)
        for square_index, group in contacts.items()
    }


def _assert_contacts_match_reference(
    frame: PackingFrame,
    *,
    angle_tolerance: Decimal,
    contact_tolerance: Decimal,
) -> dict[int, tuple[SideContact, ...]]:
    orientations = tuple(_square_orientation(square) for square in frame.squares)
    actual = _full_side_contacts(
        frame,
        orientations=orientations,
        angle_tolerance=angle_tolerance,
        contact_tolerance=contact_tolerance,
    )
    expected = _reference_full_side_contacts(
        frame,
        orientations=orientations,
        angle_tolerance=angle_tolerance,
        contact_tolerance=contact_tolerance,
    )
    assert actual == expected
    assert _contact_signature(actual) == _contact_signature(expected)
    return actual


def test_overlapping_box_pairs_matches_reference_across_grid_and_sweep() -> None:
    tiny = Decimal("1e-55")
    with localcontext() as context:
        context.prec = 80
        boxes_cases: list[list[tuple[Decimal, Decimal, Decimal, Decimal]]] = [
            [],
            [(Decimal(0), Decimal(1), Decimal(0), Decimal(1))],
            # Boundary straddling around -1, 0, +1 with 55-digit precision and -0.0.
            [
                (Decimal(-2) - tiny, Decimal(-1) - tiny, Decimal(-1), Decimal(0)),
                (Decimal(-1) - tiny, Decimal(0) - tiny, Decimal(-1), Decimal(0)),
                (Decimal("-0.0"), Decimal(1) - tiny, Decimal(-1) + tiny, Decimal(0) + tiny),
                (Decimal(1) - tiny, Decimal(2), Decimal(0), Decimal(1)),
                (Decimal(1), Decimal(2), Decimal(0), Decimal(1)),
                (Decimal(1) + tiny, Decimal(2), Decimal(0), Decimal(1)),
                (Decimal(1), Decimal(1), Decimal(0), Decimal(0)),
                # Inverted empty box should never match anything.
                (Decimal(2), Decimal(1), Decimal(0), Decimal(1)),
            ],
            # Large-span box triggers sweep-and-prune fallback (> 64 cells).
            [
                (Decimal(-50), Decimal(50), Decimal(-50), Decimal(50)),
                (Decimal(0), Decimal(1), Decimal(0), Decimal(1)),
                (Decimal(50), Decimal(51), Decimal(50), Decimal(51)),
                (Decimal(50) + tiny, Decimal(51), Decimal(50), Decimal(51)),
            ],
            # Huge-exponent coordinates trigger sweep-and-prune fallback cleanly.
            [
                (Decimal("1e20"), Decimal("1e20") + Decimal(1), Decimal(0), Decimal(1)),
                (
                    Decimal("1e20") + Decimal(1),
                    Decimal("1e20") + Decimal(2),
                    Decimal(0),
                    Decimal(1),
                ),
                (Decimal("-1e20"), Decimal("-1e20") + Decimal(1), Decimal(0), Decimal(1)),
            ],
        ]
    # Confirm the 55-digit separation really survived Decimal construction.
    assert boxes_cases[2][2][1] < Decimal(1) < boxes_cases[2][5][0]
    for boxes in boxes_cases:
        expected = _reference_overlapping_box_pairs(boxes)
        assert _overlapping_box_pairs(boxes) == expected
        assert _overlapping_box_pairs_sweep(boxes) == expected

    # Verify exactness is unaffected even under an adversarially tiny Decimal context.
    tricky = boxes_cases[2]
    expected_tricky = _reference_overlapping_box_pairs(tricky)
    with localcontext() as context:
        context.prec = 5
        assert _overlapping_box_pairs(tricky) == expected_tricky
        assert _overlapping_box_pairs_sweep(tricky) == expected_tricky


def test_real_witnesses_match_reference_quadratic_contacts() -> None:
    spec = RenderSpec()
    for count in REPRESENTATIVE_WITNESS_COUNTS:
        path = ROOT / "witnesses" / "known-best" / f"n-{count:03d}.yaml"
        frame = frame_from_witness(load_witness(path))
        _assert_contacts_match_reference(
            frame,
            angle_tolerance=spec.angle_tolerance_radians,
            contact_tolerance=spec.full_side_contact_tolerance,
        )
        boxes = [
            _contact_box(_edges(square), tolerance=spec.full_side_contact_tolerance)
            for square in frame.squares
        ]
        expected_pairs = _reference_overlapping_box_pairs(boxes)
        assert _overlapping_box_pairs(boxes) == expected_pairs
        assert _overlapping_box_pairs_sweep(boxes) == expected_pairs


def test_negative_coordinates_and_boundary_straddling_contacts() -> None:
    spec = RenderSpec()
    tiny = Decimal("1e-45")
    angle = 0.6
    cos_a = Decimal(repr(cos(angle)))
    sin_a = Decimal(repr(sin(angle)))
    with localcontext() as context:
        context.prec = 80
        neg1_minus_tiny = Decimal(-1) - tiny
        neg2_plus_tiny = Decimal(-2) + tiny
        rot_x = Decimal("-5.5") + cos_a
        rot_y = Decimal("-5.5") + sin_a
    squares = (
        # Axis-aligned cluster spanning negative, zero, and positive integer cell lines.
        _axis_square("sq-01", -3, -2),
        _axis_square("sq-02", -2, -2),
        _axis_square("sq-03", neg1_minus_tiny, neg2_plus_tiny),
        _axis_square("sq-04", -1, -1),
        _axis_square("sq-05", 0, -1),
        _axis_square("sq-06", Decimal("1e-6"), 0),
        # Just beyond contact tolerance across the y=0 cell boundary.
        _axis_square("sq-07", -1, Decimal("3e-6")),
        # Flush rotated pair sitting entirely in negative coordinates.
        _rotated_square("sq-08", Decimal("-5.5"), Decimal("-5.5"), angle),
        _rotated_square("sq-09", rot_x, rot_y, angle),
    )
    frame = PackingFrame(scalar_from_decimal(10), squares)
    contacts = _assert_contacts_match_reference(
        frame,
        angle_tolerance=spec.angle_tolerance_radians,
        contact_tolerance=spec.full_side_contact_tolerance,
    )
    assert "sq-02" in {contact.contact_id for contact in contacts[0]}
    assert "sq-03" in {contact.contact_id for contact in contacts[1]}
    assert "sq-09" in {contact.contact_id for contact in contacts[7]}
    assert "sq-08" in {contact.contact_id for contact in contacts[8]}


def test_zero_and_large_contact_tolerances_and_wall_rounding_match_reference() -> None:
    spec = RenderSpec()
    tol = spec.full_side_contact_tolerance
    # Exact 0 tolerance: exact flush touch counts; 1e-50 separation does not.
    two_plus_eps = Decimal("2." + "0" * 49 + "1")
    zero_frame = PackingFrame(
        scalar_from_decimal(4),
        (
            _axis_square("sq-01", 0, 0),
            _axis_square("sq-02", 1, 0),
            _axis_square("sq-03", two_plus_eps, 0),
            _axis_square("sq-04", 0, 1),
        ),
    )
    zero_contacts = _assert_contacts_match_reference(
        zero_frame,
        angle_tolerance=spec.angle_tolerance_radians,
        contact_tolerance=Decimal(0),
    )
    assert {contact.contact_id for contact in zero_contacts[0]} == {
        "wall-left",
        "wall-bottom",
        "sq-02",
        "sq-04",
    }
    assert {contact.contact_id for contact in zero_contacts[2]} == {"wall-bottom"}

    # Large tolerances trigger the sweep-and-prune fallback (> 64 cells per box).
    large_frame = PackingFrame(
        scalar_from_decimal(200),
        (
            _axis_square("sq-01", 0, 0),
            _axis_square("sq-02", 5, 0),
            _axis_square("sq-03", 10, 5),
            _axis_square("sq-04", 120, 120, side=20),
            _axis_square("sq-05", 140, 120, side=20),
        ),
    )
    for large_tolerance in (Decimal(10), Decimal(100), Decimal(1_000_000)):
        _assert_contacts_match_reference(
            large_frame,
            angle_tolerance=spec.angle_tolerance_radians,
            contact_tolerance=large_tolerance,
        )
    assert assign_square_colors(
        large_frame,
        RenderSpec(full_side_contact_tolerance=Decimal(50)),
    )

    # Wall rounding boundary: right edge at 10 - tol - 1e-40 has exact gap > tol at 60 digits,
    # yet default-precision abs(x - 10) rounds to tol <= tol. Screening must agree.
    near_right_x = Decimal("8.9999979999999999999999999999999999999999")
    wall_frame = PackingFrame(
        scalar_from_decimal(10),
        (
            _axis_square("sq-wall", near_right_x, 4),
            _axis_square("sq-inner", 4, 4),
        ),
    )
    wall_contacts = _assert_contacts_match_reference(
        wall_frame,
        angle_tolerance=spec.angle_tolerance_radians,
        contact_tolerance=tol,
    )
    assert "wall-right" in {contact.contact_id for contact in wall_contacts[0]}
    assert wall_contacts[1] == ()


def test_synthetic_n1024_frame_completes_well_under_one_second() -> None:
    grid_side = 32
    # High-precision coordinates exercise realistic Decimal comparisons at n=1024.
    shift = Decimal("0.00000000000000000000000000000000000000000000000000")
    squares = tuple(
        _axis_square(
            f"square-{row * grid_side + col + 1:04d}",
            Decimal(col) + shift,
            Decimal(row) + shift,
        )
        for row in range(grid_side)
        for col in range(grid_side)
    )
    frame = PackingFrame(scalar_from_decimal(grid_side), squares)
    spec = RenderSpec()

    start = time.perf_counter()
    colors = assign_square_colors(frame, spec)
    elapsed = time.perf_counter() - start

    assert len(colors) == 1024
    assert elapsed < 1.0, f"n=1024 assign_square_colors took {elapsed:.3f}s"
    assert all(square_color.contact_sides == 4 for square_color in colors.values())
    assert all(square_color.shade_index == 0 for square_color in colors.values())
    assert all(square_color.hue_index == 0 for square_color in colors.values())

    boxes = [
        _contact_box(_edges(square), tolerance=spec.full_side_contact_tolerance)
        for square in frame.squares
    ]
    assert _overlapping_box_pairs(boxes) == _overlapping_box_pairs_sweep(boxes)
