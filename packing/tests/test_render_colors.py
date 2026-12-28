"""Behavioral checks for deterministic packing color assignment."""

from __future__ import annotations

from decimal import Decimal
from math import dist, sqrt
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from devtools.build_known_best_atlas import frame_from_witness
from sqpack.known_best import KNOWN_BEST_CORPUS
from sqpack.render.color import (
    RESERVED_HUES,
    assign_square_colors,
    hex_oklch,
    square_fill_palette,
)
from sqpack.render.model import (
    HueScheme,
    PackingFrame,
    Point2,
    RenderSpec,
    RigidPose,
    ShadeScheme,
    SquareGeometry,
)
from sqpack.render.numbers import scalar_from_decimal
from sqpack.render.style import SQUARE_FILL_PALETTE, SQUARE_HUE_PALETTE
from sqpack.witness import load_witness

#: The largest number of distinct angle classes any one frame carries, and the case that
#: carries it, per corpus. Per frame rather than corpus-wide because the colorizer
#: registers classes per frame: what a palette has to distinguish is what one drawing
#: puts side by side. Measured from the retained renderings, which record a class per
#: square; it is the number the poster's palette question was decided against, when it
#: was 106 at `n = 273`. Since the #227 intake Couzo's packing is the frame at 273, with
#: 30 classes. The 7 October SQUISH update now carries 81 classes at n = 263,
#: above the 52 at Couzo's n = 301. Since 12 November 2026 Doğa Özden's n = 237 (T-295)
#: carries 103, above the 85 at Couzo's n = 267. Since 16 November 2026 JoeGun's n = 305
#: (T-309, think-0y9m), whose turned squares keep the binary64 pose's many slightly
#: different angles, carries 131, above Özden's 103 at n = 237. Since 18 November 2026
#: Mykhailo Polkovskyi's n = 295 (T-324, think-i38n) carried 165, above JoeGun's 131.
#: Since 7 December 2026 GeiserX / de Winter's n = 295 (T-370, #1037) carried 181.
#: Since 28 December 2026 Joost de Winter's exact Q(sqrt(2)) n = 295 (T-574, #1449) has
#: only 2 angle classes (0 and 45 deg), returning the corpus maximum to Özden's n = 237
#: (T-295) at 103.
GOLDEN_MAX_ANGLE_CLASSES: dict[str, tuple[int, int]] = {
    "n=1..100": (14, 69),
    "n=1..200": (67, 182),
    "n=1..324": (103, 237),
}
ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "atlas"
QUARTER_TURN = 3.141592653589793 / 2
# Separation is measured in OkLCh, not HSL. HSL hue degrees are not
# perceptually uniform, so they misreport how far apart two bases look: the
# closest pair here sits 7.0 deg apart in HSL but 16.6 deg apart in OkLCh, with
# an OkLab distance of 0.062. OkLab distance is the binding guard; the hue gap
# additionally stops two families reading as shades of one colour.
MINIMUM_BASE_HUE_SEPARATION_DEGREES = 14
MINIMUM_BASE_OKLAB_DISTANCE = 0.035
# A shade may drift in hue from its base: lightening in HSL is not hue-preserving
# in OkLCh, and the drift grows at the light end of the ramp, reaching 5.7 deg
# for the sky blue. The bound exists to catch a shade derived from the WRONG
# base, which would be tens of degrees out, not to police this few-degree walk.
MAXIMUM_SHADE_HUE_DRIFT_DEGREES = 7.0
# The version-pinned poster SVG, PNG and PDF retain this original family.
V070_POSTER_SLOT_8 = ("#aa399d", "#bf3db0", "#ca53bc", "#d36bc7", "#dc84d2")


def _point(x: Decimal | int | str, y: Decimal | int | str) -> Point2:
    return Point2(scalar_from_decimal(x), scalar_from_decimal(y))


def _oklab(fill: str) -> tuple[float, float, float]:
    channels = tuple(int(fill[offset : offset + 2], 16) / 255 for offset in (1, 3, 5))
    red, green, blue = (
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    )
    light = 0.4122214708 * red + 0.5363325363 * green + 0.0514459929 * blue
    medium = 0.2119034982 * red + 0.6806995451 * green + 0.1073969566 * blue
    short = 0.0883024619 * red + 0.2817188376 * green + 0.6299787005 * blue
    light, medium, short = light ** (1 / 3), medium ** (1 / 3), short ** (1 / 3)
    return (
        0.2104542553 * light + 0.793617785 * medium - 0.0040720468 * short,
        1.9779984951 * light - 2.428592205 * medium + 0.4505937099 * short,
        0.0259040371 * light + 0.7827717662 * medium - 0.808675766 * short,
    )


def _axis_square(
    square_id: str, x: Decimal | int | str, y: Decimal | int | str
) -> SquareGeometry:
    left = Decimal(str(x))
    bottom = Decimal(str(y))
    return SquareGeometry(
        square_id,
        (
            _point(left, bottom),
            _point(left + 1, bottom),
            _point(left + 1, bottom + 1),
            _point(left, bottom + 1),
        ),
    )


def _grid_frame() -> PackingFrame:
    return PackingFrame(
        scalar_from_decimal(2),
        (
            _axis_square("square-01", 0, 0),
            _axis_square("square-02", 0, 1),
            _axis_square("square-03", 1, 0),
            _axis_square("square-04", 1, 1),
        ),
    )


def _contact_level_frame() -> PackingFrame:
    squares = (
        _axis_square("square-01", 3, 3),
        _axis_square("square-02", 0, 8),
        _axis_square("square-03", 0, 0),
        _axis_square("square-04", 0, 12),
        _axis_square("square-05", 1, 12),
        _axis_square("square-06", 0, 13),
        _axis_square("square-07", 10, 10),
        _axis_square("square-08", 9, 10),
        _axis_square("square-09", 11, 10),
        _axis_square("square-10", 10, 9),
        _axis_square("square-11", 10, 11),
    )
    return PackingFrame(scalar_from_decimal(20), squares)


def test_default_contact_shading_maps_zero_through_four_flush_sides() -> None:
    colors = assign_square_colors(_contact_level_frame(), RenderSpec())

    assert {color.hue_index for color in colors.values()} == {0}
    assert colors["square-01"].contact_sides == 0
    assert colors["square-02"].contact_sides == 1
    assert colors["square-03"].contact_sides == 2
    assert colors["square-04"].contact_sides == 3
    assert colors["square-07"].contact_sides == 4
    assert colors["square-07"].full_side_contacts == (
        "square-10",
        "square-09",
        "square-11",
        "square-08",
    )
    assert colors["square-07"].maximum_contact_residual == 0
    assert [colors[f"square-0{index}"].shade_index for index in range(1, 5)] == [
        4,
        3,
        2,
        1,
    ]
    assert colors["square-07"].shade_index == 0


def test_partial_edge_overlap_does_not_count_as_a_flush_side() -> None:
    frame = PackingFrame(
        scalar_from_decimal(20),
        (
            _axis_square("square-01", 5, 5),
            _axis_square("square-02", 6, "5.25"),
        ),
    )

    colors = assign_square_colors(frame, RenderSpec())

    assert {color.contact_sides for color in colors.values()} == {0}


def test_n68_near_wall_rotations_are_not_full_side_contacts() -> None:
    """Squares turned a thousandth of a radian at a wall are neither axis squares nor flush.

    Rehwaldt's rational refinement of Couzo's construction (T-118) retains the case
    with source-ordered square IDs: `square-020` and `square-063` turn about 0.00096
    and 0.00097 rad. Earlier Couzo and UnitSquare witnesses use different square IDs.
    """
    from devtools import refinement_house_links as houses  # noqa: PLC0415

    rows = houses.house.shared.roster(
        houses.house.shared.read_xz_receipt(houses.METADATA), houses.NUMBERS
    )
    witness = houses.packets.to_witness(houses.source(68), 68)
    witness.update(rows[68]["metadata"])
    spec = RenderSpec()
    colors = assign_square_colors(frame_from_witness(witness), spec)

    quarter_turn = Decimal("1.57079632679489661923132169163975144209858469968755291048747")
    near_wall = ("square-020", "square-063")
    near_axis_offsets = tuple(
        min(
            colors[square_id].orientation_radians,
            quarter_turn - colors[square_id].orientation_radians,
        )
        for square_id in near_wall
    )
    assert min(near_axis_offsets) > spec.angle_tolerance_radians * 100
    assert max(near_axis_offsets) < Decimal("0.002")

    assert colors["square-001"].orientation_radians == 0
    for square_id in near_wall:
        assert colors[square_id].hue_index != colors["square-001"].hue_index
        assert colors[square_id].contact_sides == 0
        assert colors[square_id].full_side_contacts == ()
    assert colors["square-020"].hue_index != colors["square-063"].hue_index


def test_full_side_contacts_join_numerically_split_angle_classes() -> None:
    """Tolerance seeding can split two flush squares; their shared side joins them again.

    Classes are seeded greedily against each class's first orientation, so two squares
    within tolerance of each other can land in different classes when one is also within
    tolerance of an earlier seed. Before the #227 intake the corpus carried the case at
    `n = 105`, whose squares 094 and 101 were 8.5e-7 rad apart; Couzo's packing (T-056)
    replaced that frame, and no stored frame now carries such a pair, so the case is
    built here: `square-02` joins the seed at 0, `square-03` is 1.4e-6 from it and seeds
    its own class, and the two are 8e-7 apart and share a full side. The control moves
    `square-03` off that side and leaves every orientation as it was.
    """

    def frame(third_x: int) -> PackingFrame:
        squares = tuple(
            SquareGeometry(
                square_id,
                _axis_square(f"unused-{square_id}", x, 5).corners,
                RigidPose(
                    _point(Decimal(x) + Decimal("0.5"), "5.5"), scalar_from_decimal(angle)
                ),
            )
            for square_id, x, angle in (
                ("square-01", 2, "0"),
                ("square-02", 5, "6e-7"),
                ("square-03", third_x, "1.4e-6"),
            )
        )
        return PackingFrame(scalar_from_decimal(20), squares)

    colors = assign_square_colors(frame(6), RenderSpec())
    apart = assign_square_colors(frame(8), RenderSpec())

    assert "square-03" in colors["square-02"].full_side_contacts
    assert "square-02" in colors["square-03"].full_side_contacts
    assert colors["square-02"].angle_class == colors["square-03"].angle_class
    assert colors["square-02"].hue_index == colors["square-03"].hue_index

    assert apart["square-02"].full_side_contacts == ()
    assert apart["square-02"].angle_class != apart["square-03"].angle_class


def test_contact_shading_scales_to_a_custom_shade_count() -> None:
    colors = assign_square_colors(_contact_level_frame(), RenderSpec(shades_per_hue=3))

    assert colors["square-01"].shade_index == 2
    assert colors["square-07"].shade_index == 0


def test_contrast_coloring_remains_available_for_edge_neighbors() -> None:
    colors = assign_square_colors(
        _grid_frame(),
        RenderSpec(shade_scheme=ShadeScheme.CONTRAST, shades_per_hue=2),
    )

    assert {color.hue_index for color in colors.values()} == {0}
    assert colors["square-01"].shade_index != colors["square-02"].shade_index
    assert colors["square-01"].shade_index != colors["square-03"].shade_index
    assert colors["square-01"].shade_index == colors["square-04"].shade_index


def test_angle_hues_use_pose_precision_and_fold_quarter_turns() -> None:
    zero = scalar_from_decimal(0)
    quarter_turn = scalar_from_decimal("1.5707963267948966192313216916397514420985846996876")
    diagonal = scalar_from_decimal("0.78539816339744830961566084581987572104929234984378")
    squares = (
        SquareGeometry(
            "square-01",
            _axis_square("unused-01", 0, 0).corners,
            RigidPose(_point(0, 0), zero),
        ),
        SquareGeometry(
            "square-02",
            _axis_square("unused-02", 1, 0).corners,
            RigidPose(_point(1, 0), quarter_turn),
        ),
        SquareGeometry(
            "square-03",
            _axis_square("unused-03", 2, 0).corners,
            RigidPose(_point(2, 0), diagonal),
        ),
    )
    frame = PackingFrame(scalar_from_decimal(3), squares)

    colors = assign_square_colors(frame, RenderSpec(shades_per_hue=1))

    assert colors["square-01"].hue_index == colors["square-02"].hue_index
    assert colors["square-03"].hue_index != colors["square-01"].hue_index
    assert colors["square-03"].angle_class_residual_radians == 0
    assert {color.shade_index for color in colors.values()} == {0}


def test_default_angle_tolerance_absorbs_source_rounding_not_distinct_angles() -> None:
    squares = tuple(
        SquareGeometry(
            f"square-0{index}",
            _axis_square(f"unused-0{index}", index - 1, 0).corners,
            RigidPose(_point(index - 1, 0), scalar_from_decimal(angle)),
        )
        for index, angle in enumerate(("0", "5e-7", "2e-6"), start=1)
    )
    frame = PackingFrame(scalar_from_decimal(3), squares)

    colors = assign_square_colors(frame, RenderSpec(shades_per_hue=1))

    assert colors["square-01"].hue_index == colors["square-02"].hue_index
    assert colors["square-03"].hue_index != colors["square-01"].hue_index


def test_index_sequence_scheme_remains_available() -> None:
    spec = RenderSpec(
        hue_scheme=HueScheme.INDEX,
        shade_scheme=ShadeScheme.SEQUENCE,
        hue_count=3,
        shades_per_hue=2,
    )

    colors = assign_square_colors(_grid_frame(), spec)

    assert [colors[f"square-0{index}"].hue_index for index in range(1, 5)] == [0, 1, 2, 0]
    assert [colors[f"square-0{index}"].shade_index for index in range(1, 5)] == [0, 0, 0, 1]


def test_requested_palette_dimensions_are_unique_and_configurable() -> None:
    palette = square_fill_palette(hue_count=20, shades_per_hue=5)

    assert len(palette) == 20
    assert all(len(family) == 5 for family in palette)
    assert len({fill for family in palette for fill in family}) == 100
    assert set(SQUARE_HUE_PALETTE) == set(SQUARE_FILL_PALETTE)
    assert SQUARE_HUE_PALETTE[:4] == (
        "#1faa8e",
        "#c3c45f",
        "#aa5585",
        "#166eac",
    )
    # The base no longer sits mid-ramp: lightness is compressed toward the mid
    # band and saturation climbs across the family, and the two pinned families
    # are built in OkLCh. What must hold is that every shade still carries its
    # base's hue.
    for base, family in zip(SQUARE_HUE_PALETTE, palette, strict=True):
        base_hue = hex_oklch(base)[2]
        for fill in family:
            drift = abs(hex_oklch(fill)[2] - base_hue)
            assert min(drift, 360 - drift) <= MAXIMUM_SHADE_HUE_DRIFT_DEGREES, (base, fill)
    hues = tuple(hex_oklch(fill)[2] for fill in SQUARE_HUE_PALETTE)
    assert (
        min(
            min(abs(left - right), 360 - abs(left - right))
            for index, left in enumerate(hues)
            for right in hues[index + 1 :]
        )
        >= MINIMUM_BASE_HUE_SEPARATION_DEGREES
    )
    oklab = tuple(_oklab(fill) for fill in SQUARE_HUE_PALETTE)
    assert (
        min(
            sqrt(sum((left[channel] - right[channel]) ** 2 for channel in range(3)))
            for index, left in enumerate(oklab)
            for right in oklab[index + 1 :]
        )
        >= MINIMUM_BASE_OKLAB_DISTANCE
    )
    assert square_fill_palette(hue_count=7, shades_per_hue=3) != palette


def test_pinwheel_pinks_are_visually_separate() -> None:
    palette = square_fill_palette(hue_count=20, shades_per_hue=5)
    common_pink = palette[2][4]
    rare_violet = palette[8][4]

    assert common_pink == "#dd87b8"
    # Both classes in n=109 have zero full-side contacts and use shade 4.
    assert dist(_oklab(common_pink), _oklab(rare_violet)) >= 0.075


def test_every_indexed_atlas_fill_matches_its_declared_color_contract() -> None:
    indexed_files = 0
    indexed_fills = 0
    known_best_cases: set[int] = set()
    palettes: dict[tuple[int, int, Decimal], tuple[tuple[str, ...], ...]] = {}
    for path in sorted(ATLAS.rglob("*.svg")):
        root = ET.fromstring(path.read_text(encoding="utf-8"))
        fills = [
            node for node in root.iter() if node.attrib.get("data-feature") == "square-fill"
        ]
        if not fills:
            continue
        if path.parent == ATLAS / "known-best/rendering":
            n = int(path.stem.removeprefix("n-"))
            assert len(fills) == n, path
            assert len({node.attrib["data-square"] for node in fills}) == n, path
            known_best_cases.add(n)
        indexed_files += 1
        metadata = {
            node.attrib["name"]: node.text or ""
            for node in root.iter()
            if node.tag.endswith("}value") and "name" in node.attrib
        }
        contract = (
            int(metadata["color-hue-count"]),
            int(metadata["color-shades-per-hue"]),
            Decimal(metadata["color-shade-lightness-span"]),
        )
        palette = palettes.setdefault(
            contract,
            square_fill_palette(
                hue_count=contract[0],
                shades_per_hue=contract[1],
                lightness_span=contract[2],
            ),
        )
        pinned_poster = (
            path.parent == ATLAS / "known-best"
            and path.name in {"known-best-1-100.svg", "known-best-1-324.svg"}
            and metadata.get("infographic-version") == "v0.7.0"
        )
        for fill in fills:
            hue_index = int(fill.attrib["data-hue-index"])
            shade_index = int(fill.attrib["data-shade-index"])
            family = (
                V070_POSTER_SLOT_8 if pinned_poster and hue_index == 8 else palette[hue_index]
            )
            assert fill.attrib["fill"] == family[shade_index], path
        indexed_fills += len(fills)

    assert known_best_cases == set(KNOWN_BEST_CORPUS.numbers)
    assert indexed_files >= KNOWN_BEST_CORPUS.count
    assert indexed_fills >= sum(KNOWN_BEST_CORPUS.numbers)


def _angle_classes_by_case() -> dict[int, dict[int, list[tuple[int, float]]]]:
    """Every retained house rendering's squares, grouped by angle class.

    The renderings are where the corpus records what the colorizer decided, one
    `data-angle-class`, `data-hue-index` and `data-orientation-radians` per square, so
    the question "how many classes does a frame carry" is answered by reading them
    rather than by rebuilding 324 frames from their witnesses. Whole corpus, under a
    second.
    """
    by_case: dict[int, dict[int, list[tuple[int, float]]]] = {}
    for path in sorted((ATLAS / "known-best/rendering").glob("n-*.svg")):
        classes: dict[int, list[tuple[int, float]]] = {}
        for node in ET.fromstring(path.read_text(encoding="utf-8")).iter():
            if node.attrib.get("data-feature") != "square-fill":
                continue
            angle_class = node.attrib.get("data-angle-class")
            if angle_class is None:
                continue
            classes.setdefault(int(angle_class), []).append(
                (
                    int(node.attrib["data-hue-index"]),
                    float(node.attrib["data-orientation-radians"]),
                )
            )
        by_case[int(path.stem.split("-")[1])] = classes
    return by_case


def test_the_palette_holds_at_the_largest_angle_class_count_the_corpus_carries() -> None:
    """The current corpus asks for 165 angle classes in one frame; the palette has 20.

    The renderer colors per frame, so the relevant count is the largest class count
    in any single frame: 165 at Mykhailo Polkovskyi's n = 295 (T-324) since its adoption on
    18 November 2026, 131 at JoeGun's n = 305 (T-309) from its adoption on 16 November
    2026, and 103 at Doğa Özden's n = 237 (T-295) from its adoption on 12 November 2026,
    against 14 when the corpus stopped at 100. Before that it was 85 at
    Couzo's n = 267 (T-134) from the house adoption of 11 October 2026. It was 106 at the
    catalogue's n = 273 before the #227 intake, later 81 at the first SQUISH update's
    n = 263 before the second update replaced that pose, and 52 at Couzo's n = 301
    until the adoption replaced Ryan Xu's n = 267.
    The colorizer keeps the 20 checked bases and wraps class registrations onto the
    18 unpinned slots. Repeated hues in a dense frame honestly indicate that a frame
    carries more angles than the palette can distinguish.

    Hues 0 and 1 survive the wrap by construction -- `RESERVED_HUES` is subtracted
    before the modulus -- and that is what the last assertion checks on the record: in
    every frame, a square takes hue 0 exactly when it is a right angle and hue 1 exactly
    when it is a 45 degree tilt, wrapping frames included; the class's other squares
    share one hue, which is 0 or 1 only where the class holds that angle. A class seeded
    just outside the tolerance can hold a square inside it, which takes the pin alone:
    n = 292's class 0 since 18 November 2026 (T-323, review A5 of #1023).
    """
    classes_by_case = _angle_classes_by_case()
    largest, case = max((len(classes), n) for n, classes in classes_by_case.items() if classes)

    assert (largest, case) == GOLDEN_MAX_ANGLE_CLASSES[KNOWN_BEST_CORPUS.label]

    spec = RenderSpec()
    unpinned_slots = spec.hue_count - RESERVED_HUES
    # The premise of the rest: the corpus really does ask for more classes than there
    # are slots, so wrapping is exercised rather than merely available.
    assert largest > unpinned_slots

    hues = tuple(hex_oklch(fill)[2] for fill in SQUARE_HUE_PALETTE)
    assert len(hues) == spec.hue_count
    separation = min(
        min(abs(left - right), 360 - abs(left - right))
        for index, left in enumerate(hues)
        for right in hues[index + 1 :]
    )
    assert separation >= MINIMUM_BASE_HUE_SEPARATION_DEGREES
    oklab = tuple(_oklab(fill) for fill in SQUARE_HUE_PALETTE)
    assert (
        min(
            sqrt(sum((left[channel] - right[channel]) ** 2 for channel in range(3)))
            for index, left in enumerate(oklab)
            for right in oklab[index + 1 :]
        )
        >= MINIMUM_BASE_OKLAB_DISTANCE
    )

    # What widening would cost, measured rather than asserted from the wheel: a palette
    # with one base per class in the densest frame cannot separate them.
    widened = tuple(
        hex_oklch(family[len(family) // 2])[2]
        for family in square_fill_palette(hue_count=largest, shades_per_hue=spec.shades_per_hue)
    )
    assert len(widened) == largest
    assert (
        min(
            min(abs(left - right), 360 - abs(left - right))
            for index, left in enumerate(widened)
            for right in widened[index + 1 :]
        )
        < MINIMUM_BASE_HUE_SEPARATION_DEGREES
    )

    tolerance = float(spec.angle_tolerance_radians)
    wrapped_cases = 0
    straddling: set[tuple[int, int]] = set()
    for n, classes in classes_by_case.items():
        if len(classes) > unpinned_slots:
            wrapped_cases += 1
        for angle_class, members in classes.items():
            right = [min(r, QUARTER_TURN - r) <= tolerance for _hue, r in members]
            diagonal = [abs(r - QUARTER_TURN / 2) <= tolerance for _hue, r in members]
            for (hue, _radians), at_right, at_diagonal in zip(
                members, right, diagonal, strict=True
            ):
                assert hue < spec.hue_count
                if at_right:
                    assert hue == 0, (n, angle_class, hue)
                if at_diagonal:
                    assert hue == 1, (n, angle_class, hue)
            rest = {
                hue
                for (hue, _radians), at_right, at_diagonal in zip(
                    members, right, diagonal, strict=True
                )
                if not (at_right or at_diagonal)
            }
            assert len(rest) <= 1, (n, angle_class, rest)
            if rest == {0}:
                assert any(right), (n, angle_class)
            if rest == {1}:
                assert any(diagonal), (n, angle_class)
            if rest and any(right) and rest != {0}:
                straddling.add((n, angle_class))
        unreserved = [
            next(iter({hue for hue, _ in members}))
            for members in classes.values()
            if all(hue >= RESERVED_HUES for hue, _ in members)
        ]
        if len(unreserved) > unpinned_slots:
            assert len(set(unreserved)) < len(unreserved), n
    assert wrapped_cases > 0
    # T-323 at n = 292 previously held the one class straddling the right-angle tolerance
    # (0.92 microradians off in a class seeded 1.87 off); T-407 replaced T-323 on 15
    # December 2026 (#1243), leaving no straddling class in the corpus.
    assert straddling == set()


def test_color_parameters_reject_nonpositive_values() -> None:
    for spec in (
        RenderSpec(hue_count=0),
        RenderSpec(shades_per_hue=0),
        RenderSpec(full_side_contact_tolerance=Decimal(0)),
    ):
        try:
            assign_square_colors(_grid_frame(), spec)
        except ValueError as error:
            assert "positive" in str(error)
        else:
            raise AssertionError("nonpositive color parameter was accepted")

    try:
        assign_square_colors(_grid_frame(), RenderSpec(shade_lightness_span=Decimal("0.31")))
    except ValueError as error:
        assert "between 0 and 0.3" in str(error)
    else:
        raise AssertionError("excessive shade lightness span was accepted")


def test_default_scheme_is_angle_with_contacts_and_five_shades() -> None:
    spec = RenderSpec()

    assert spec.hue_scheme is HueScheme.ANGLE
    assert spec.shade_scheme is ShadeScheme.CONTACTS
    assert spec.hue_count == 20
    assert spec.shades_per_hue == 5
    assert spec.shade_lightness_span == Decimal("0.2")
    assert spec.angle_tolerance_radians == Decimal("1e-6")
    assert spec.full_side_contact_tolerance == Decimal("2e-6")


def _atlas_frames() -> list[PackingFrame]:
    witnesses = sorted((ROOT / "witnesses/known-best").glob("n-*.yaml"))
    return [frame_from_witness(load_witness(path)) for path in witnesses]


@pytest.mark.slow
def test_right_angles_and_diagonals_are_pinned_across_the_atlas() -> None:
    """Right angles always take hue 0 and 45 degree tilts always take hue 1.

    Orientation is stored modulo a quarter turn, so an axis-aligned class can be
    represented just under 90 degrees rather than at 0; n=69's 42-square class is
    exactly that case. The pin therefore compares modulo the seam.
    """
    spec = RenderSpec(overlays=frozenset())
    # "Right angle" and "diagonal" mean what the renderer's own class tolerance says
    # they mean, not a looser figure: n=110's six-decimal UnitSquare geometry carries a
    # class 1.6 microradians off the axis, which the registered 1-microradian tolerance
    # keeps distinct and therefore colors as its own class rather than as hue 0.
    tolerance = float(spec.angle_tolerance_radians)
    right_angle_hues: set[int] = set()
    diagonal_hues: set[int] = set()
    for frame in _atlas_frames():
        for color in assign_square_colors(frame, spec).values():
            radians = float(color.orientation_radians)
            offset = min(radians, QUARTER_TURN - radians)
            if offset <= tolerance:
                right_angle_hues.add(color.hue_index)
            elif abs(radians - QUARTER_TURN / 2) <= tolerance:
                diagonal_hues.add(color.hue_index)
    assert right_angle_hues == {0}
    assert diagonal_hues == {1}


def test_a_square_at_a_right_angle_takes_hue_zero_whatever_its_class() -> None:
    """Greedy seeding put n = 292's square 0.92 microradians off the axis into a class
    seeded 1.87 microradians off, whose mean, 1.48 off, lies outside the 1-microradian
    tolerance (18 November 2026, T-323). The square takes the pin, and the class's other
    squares keep the class's hue, as n = 110's class 1.6 microradians off does (review A5
    of #1023)."""
    from sqpack.render import color  # noqa: PLC0415

    tolerance = RenderSpec().angle_tolerance_radians
    quarter = color.QUARTER_TURN_RADIANS
    orientations = (
        quarter - Decimal("1.87e-6"),
        quarter - Decimal("1.64e-6"),
        quarter - Decimal("1.48e-6"),
        quarter - Decimal("0.92e-6"),
        color.HALF_QUARTER_RADIANS + Decimal("0.5e-6"),
        Decimal("0.3"),
    )
    square_hues = color._square_hues  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    hues = square_hues(
        (9, 1, 4), {0: 0, 1: 0, 2: 0, 3: 0, 4: 1, 5: 2}, orientations, tolerance=tolerance
    )
    assert hues == {0: 9, 1: 9, 2: 9, 3: 0, 4: 1, 5: 4}
    representative = color._orientation_representative(orientations, (0, 1, 2, 3))  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert color._pinned_hue(representative, tolerance=tolerance) is None  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]


def _regularized_frames() -> list[tuple[str, PackingFrame]]:
    """Every regularized view the layer retains, as a frame, with its file's name."""
    import gzip  # noqa: PLC0415

    from sqpack.witness import validate_witness_document  # noqa: PLC0415
    from sqpack.yamlio import load_yaml  # noqa: PLC0415

    frames = []
    for path in sorted((ATLAS / "known-best/regularized").glob("n-*-regularized.yaml.gz")):
        document = load_yaml(gzip.decompress(path.read_bytes()).decode("utf-8"))
        frames.append(
            (path.name, frame_from_witness(validate_witness_document(document, path=path)))
        )
    return frames


@pytest.mark.slow
def test_only_292_holds_a_pinned_square_in_an_unpinned_class() -> None:
    """Review A6 of #1023 (OR-1): the per-square pin of `_square_hues` changes a drawing
    only where a class whose representative is unpinned holds a square at a pinned angle.
    Over the 324 house witnesses and every retained regularized view, that is n = 292's
    house alone (T-323, one class of four squares 0.92 to 1.87 microradians off the
    axis), measured here rather than once in scratch."""
    from sqpack.render import color  # noqa: PLC0415

    spec = RenderSpec(overlays=frozenset())
    tolerance = spec.angle_tolerance_radians
    witnesses = sorted((ROOT / "witnesses/known-best").glob("n-*.yaml"))
    frames = [(path.name, frame_from_witness(load_witness(path))) for path in witnesses]
    frames += _regularized_frames()
    found = set()
    for name, frame in frames:
        orientations = tuple(color._square_orientation(square) for square in frame.squares)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        contacts = color._full_side_contacts(  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
            frame,
            orientations=orientations,
            angle_tolerance=tolerance,
            contact_tolerance=spec.full_side_contact_tolerance,
        )
        classes, _, _ = color._angle_classes(orientations, tolerance=tolerance)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        classes, representatives = color._merge_contact_angle_classes(  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
            classes,
            orientations=orientations,
            contacts_by_square=contacts,
            square_ids=tuple(square.square_id for square in frame.squares),
        )
        for members, representative in zip(classes, representatives, strict=True):
            if color._pinned_hue(representative, tolerance=tolerance) is None and any(  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
                color._pinned_hue(orientations[member], tolerance=tolerance) is not None  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
                for member in members
            ):
                found.add((name, len(members)))
    assert len(frames) == 324 + len(list((ATLAS / "known-best/regularized").glob("*.yaml.gz")))
    # T-323 at n = 292 previously held the sole four-square class straddling the axis pin;
    # T-407 replaced T-323 on 15 December 2026 (#1243), leaving no straddling class.
    assert found == set()


def test_unpinned_classes_take_hues_by_descending_class_size() -> None:
    """Everything past the two pinned angles is ordered by how many squares it holds."""
    spec = RenderSpec(overlays=frozenset())
    frame = frame_from_witness(load_witness(ROOT / "witnesses/known-best/n-068.yaml"))
    colors = assign_square_colors(frame, spec)
    sizes: dict[int, int] = {}
    for color in colors.values():
        sizes[color.hue_index] = sizes.get(color.hue_index, 0) + 1
    unpinned = sorted((hue, count) for hue, count in sizes.items() if hue >= 2)
    counts = [count for _hue, count in unpinned]
    assert counts == sorted(counts, reverse=True), unpinned
    assert min(hue for hue, _count in unpinned) == 2
