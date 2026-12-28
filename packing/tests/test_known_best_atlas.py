#!/usr/bin/env python3
"""Coverage and source-adapter checks for the retained known-best atlas."""

from __future__ import annotations

import base64
import copy
import ctypes
import ctypes.util
import hashlib
import io
import json
import lzma
import math
import os
import re
import subprocess
import sys
import zlib
from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import replace
from datetime import date
from decimal import Decimal
from fractions import Fraction
from functools import partial
from itertools import pairwise
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

import cairocffi as cairo
import cairosvg
import jsonschema
import pytest
import yaml
from fontTools.ttLib import TTFont
from PIL import Image, PngImagePlugin

from devtools import (
    atlas_credit_attributions,
    atlas_print_font,
    build_bound_citations,
    build_composite_figure_data,
    render_composite_pdf,
    rigidity_status,
)
from devtools import build_known_best_atlas as known_best_builder
from devtools import evand_arrangement_houses as evand_houses
from devtools import evand_arrangement_reports as evand_reports
from devtools import gupta_house_links as gupta_houses
from devtools import refinement_house_links as refinement_houses
from devtools import refinement_packets as refinement_sources
from devtools import ryxu_arrangement_reports as ryxu_reports
from devtools import ryxu_house_links as ryxu_houses
from devtools import ryxu_radical_n51 as ryxu_radical
from devtools import upper_bound_houses as adopted_houses
from devtools.atlas_legend import AtlasLegendCounts, atlas_legend
from devtools.result_status import RecentContributions, recent_contributions_by_case
from devtools.retained_data import read_retained_bytes
from sqpack.known_best import (
    ATLAS_SAMPLE_STRIDE,
    COMPOSITE_PDF_EDITION_DATE,
    CompositeSpec,
    CorpusRange,
    GridTransition,
    SourceGeometryError,
    catalogue_source_map,
    composite_pdf_name,
    parse_kingbird_svg,
    parse_unitsquare_svg,
    sampled_sequence,
)
from sqpack.release import (
    COMPOSITES_MAY_TRAIL,
    DATA_PATHS,
    INFOGRAPHIC_VERSION,
    data_pathspec,
    infographic_edition_at,
)
from sqpack.render.color import ANGLE_CLASS_CONTRACT
from sqpack.render.model import PackingFrame, RenderSpec, ScalarKind, ScalarSource
from sqpack.render.style import FIRST_PARTY_ACCENT_COLOR
from sqpack.render.svg import PRINT_FONT_MARKER, element, serialize_svg, sub
from sqpack.witness import load_witness
from sqpack.workers import worker_count
from sqpack.yamlio import safe_load

#: Catalogue-derived witnesses above the hand-audited hundred, per corpus (think-93on).
#: The first SQUISH update moved n = 179 and 258 onto packet-derived facts;
#: the second also moved n = 88. Complete evand and Xu packets now supersede
#: earlier catalogue sources. These inventory counts follow the current corpus; the house
#: adoption of 12 October 2026 moved n = 176 onto SQUISH's issue 500 packet (think-fvz4),
#: and its pass for issue 528 moved n = 264 onto Daniil Ostashev's packet (think-cq95), and
#: that of 15 October n = 204 onto his issue 562 packet (T-162), and that of 19 October
#: n = 229 onto Evan Daniel's issue 674 packet (T-199), and that of 20 October n = 227 and
#: 260 onto Joost de Winter's issue 668 packet (T-196), and that of 21 October n = 260 onto
#: Francisco Couzo's issue 678 packet (T-223), and that of 15 November n = 147 onto Roberto
#: Ono's issue 985 packet (T-302), and that of 18 November n = 262 onto Mykhailo
#: Polkovskyi's issue 1009 packet (T-319). On 21 November n = 109 moved to Samanyu-dev's
#: canonical packet (T-335); on 22 November n = 202 moved to the GeiserX quadratic packet
#: (T-344); on 7 December n = 234 moved to Evan Daniel's issue-1135 packet (T-349);
#: on 11 December n = 298 moved to Joost de Winter's issue-1198 packet (T-390).
GOLDEN_DERIVED_ABOVE_100: dict[str, int] = {"n=1..100": 0, "n=1..200": 20, "n=1..324": 35}
#: The cases whose retained upstream rendering is the UnitSquare release, per corpus.
GOLDEN_UNITSQUARE: dict[str, set[int]] = {
    # 68, 103, 105, 110 and 131 moved onto Francisco Couzo's packet on 2026-09-29, and 69
    # onto the catalogue's later side for the same packing on 2026-10-05 (T-088).
    "n=1..100": set(),
    "n=1..200": set(),
    "n=1..324": set(),
}
#: How the corpus splits by source kind at each corpus; a case switching kind fails here.
GOLDEN_SOURCE_KINDS: dict[str, dict[str, int]] = {
    # 29 moved from Kingbird to PR #622's packet (T-195) on 17 October 2026, the first
    # adoption under the house rule (think-30n2), and 90 from the grid to jazivxt's issue 989
    # packet on 15 November 2026 (T-303), and 72 from the grid to Ender Bailey's issue 1467
    # packet on 27 December 2026 (T-532, think-307l).
    "n=1..100": {
        "exact-grid": 62,
        "kingbird-derived-facts": 29,
        "packet-derived-facts": 9,
    },
    # 176 moved from Kingbird to SQUISH's issue 500 packet on 12 October 2026 (think-fvz4),
    # and 183 from the grid to Evan Daniel's issue 680 packet on 19 October (T-220), and 157
    # from the grid to Joost de Winter's issue 958 packet on 11 November (T-293), and 90 from
    # the grid to jazivxt's issue 989 packet on 15 November (T-303). On 21 November 109
    # moved from Kingbird to Samanyu-dev's canonical packet (T-335). On 27 December 72 moved
    # from the grid to Ender Bailey's issue 1467 packet (T-532).
    "n=1..200": {
        "exact-grid": 110,
        "kingbird-derived-facts": 49,
        "packet-derived-facts": 41,
    },
    # 232 (from Kingbird) and 308 (from the grid) moved to packet houses in the house
    # adoption of 11 October 2026, and 176 (from Kingbird) on 12 October (think-fvz4), as
    # did 264 (from Kingbird) in the pass for issue 528 (think-cq95), and 204 (from
    # Kingbird) on 15 October, to Daniil Ostashev's issue 562 packet (T-162), and 29 (from
    # Kingbird) on 17 October, to PR #622's packet (T-195), and on 19 October 183 (from the
    # grid), to Evan Daniel's issue 680 packet (T-220, think-jh4w), and 229 (from
    # Kingbird), to his issue 674 packet (T-199), and on 20 October 227 and 260 (both from
    # Kingbird), to Joost de Winter's issue 668 packet (T-196), and on 21 October 260 again,
    # to Francisco Couzo's issue 678 packet (T-223, think-xu4d), and on 31 October 293 and
    # 299 (both from Kingbird), to Evan Daniel's issue 845 and issue 824 update packets, and
    # on 11 November 157 (from the grid), to Joost de Winter's issue 958 packet (T-293), and
    # on 15 November 147 (from Kingbird), to Roberto Ono's issue 985 packet (T-302), and 90
    # (from the grid), to jazivxt's issue 989 packet (T-303), and on 18 November 262 (from
    # Kingbird), to Mykhailo Polkovskyi's issue 1009 packet (T-319). On 21 November 109
    # moved from Kingbird to Samanyu-dev's canonical packet (T-335).
    # On 22 November n = 202 moved from Kingbird to the GeiserX quadratic packet.
    # On 7 December n = 234 moved from Kingbird to Evan Daniel's issue-1135 packet (T-349).
    # On 11 December n = 298 moved from Kingbird to Joost de Winter's issue-1198 packet (T-390).
    # On 27 December n = 72 moved from the grid to Ender Bailey's issue-1467 packet (T-532).
    "n=1..324": {
        "exact-grid": 171,
        "kingbird-derived-facts": 64,
        "packet-derived-facts": 89,
    },
}

#: What the poster's vector may cost a clone. Eight mebibytes is the ceiling the
#: encoding was chosen against; the house encoding would have spent 24 MB on the same
#: 52,650 squares. A ceiling rather than a golden size, because the exact figure follows
#: from the corpus's geometry and a witness gaining a digit may move it.
POSTER_SVG_BUDGET_BYTES = 8 * 1024 * 1024

ROOT = Path(__file__).resolve().parent.parent
REPOSITORY = ROOT.parent
ATLAS = ROOT / "atlas/known-best"
SOURCES = ROOT / "resources/web/known-best-packings"
WITNESSES = ROOT / "witnesses/known-best"
SCHEMA = ROOT / "witnesses/witness.schema.yaml"
UNITSQUARE_RESULTS = ROOT / "resources/web/unitsquare-release1-2026/results.json"
SVG = {"svg": "http://www.w3.org/2000/svg"}


def _assert_poster_text_clears_cards(
    information: ET.Element, canvas: known_best_builder.CompositeCanvas
) -> None:
    text_width = known_best_builder._text_width  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    positions = [canvas.card_position(n) for n in canvas.spec.numbers]
    for node in information.iter(f"{{{SVG['svg']}}}text"):
        x, y = Decimal(node.attrib["x"]), Decimal(node.attrib["y"])
        size = Decimal(node.attrib["font-size"])
        content = "".join(node.itertext())
        extent = text_width(content, str(size))
        extent += Decimal(node.attrib.get("letter-spacing", "0")) * max(len(content) - 1, 0)
        extent += sum((Decimal(span.attrib.get("dx", "0")) for span in node), Decimal(0))
        anchor = node.attrib.get("text-anchor", "start")
        left = x - extent if anchor == "end" else x - extent / 2 if anchor == "middle" else x
        right = left + extent
        for position in positions:
            assert (
                y + size * Decimal("0.3") <= position.top
                or y - size >= position.top + 242
                or right <= position.left
                or left >= position.left + 216
            ), (node.attrib.get("data-feature"), position)


def _assert_print_body_ink(nodes: Sequence[ET.Element]) -> None:
    recent = [
        node
        for node in nodes
        if node.attrib.get("data-feature") == "legend-label"
        and (node.text or "").startswith("recent result")
    ]
    assert len(recent) == 1
    assert len(recent[0]) == 1
    assert recent[0][0].text == " (since August, 2026)"
    assert recent[0][0].attrib["fill"] == "#000000"
    assert all(node.attrib["fill"] == "#000000" for node in nodes)


@pytest.fixture
def isolated_atlas_build_cache():
    """For tests that repoint a source root.

    The builder memoizes the hundred cases so one process builds them once.
    A test that points UNITSQUARE_ROOT at a corrupted copy must neither read a
    memo built against the real root nor leave its own behind. Only those tests
    need this; clearing for every test would rebuild repeatedly and cost more
    than the memo saves.
    """
    known_best_builder.clear_build_caches()
    yield
    known_best_builder.clear_build_caches()


def test_catalogue_map_and_retained_unitsquare_geometry() -> None:
    source_page = ROOT / "resources/web/kingbird-squares-in-squares.html"
    catalogue = catalogue_source_map(source_page)
    assert catalogue[11] == ("square-11.svg", 11, (11,))
    assert catalogue[47] == ("square-48.svg", 48, (47, 48))

    prospective = catalogue_source_map(source_page, first_n=101, last_n=324)
    assert len(prospective) == 127
    assert len({record[0] for record in prospective.values()}) == 114
    assert prospective[119] == ("square-120.svg", 120, (119, 120))
    assert 111 not in prospective

    with pytest.raises(ValueError, match="nonempty and positive"):
        catalogue_source_map(source_page, first_n=324, last_n=101)

    release = json.loads(UNITSQUARE_RESULTS.read_text(encoding="utf-8"))
    release_by_n = {record["n"]: record for record in release["results"]}
    for n in (68, 69):
        geometry = parse_unitsquare_svg(
            (SOURCES / "unitsquare" / f"n{n:03d}.svg").read_text(encoding="utf-8"),
            expected_n=n,
        )
        assert len(geometry.squares) == n
        assert (
            geometry.upstream_declared_parent_content_sha256 == release_by_n[n]["record_sha256"]
        )


def test_kingbird_sources_are_metadata_only_derived_facts() -> None:
    assert not (SOURCES / "kingbird").exists()

    source_index = json.loads((SOURCES / "sources.json").read_text(encoding="utf-8"))
    assert source_index["contract"] == "packing.squares:KnownBestSourceInventory/v1"
    kingbird = [
        record
        for record in source_index["sources"]
        if record["kind"] == "kingbird-derived-facts"
    ]
    expected_n = {
        5,
        10,
        11,
        17,
        18,
        19,
        26,
        27,
        28,
        37,
        38,
        39,
        40,
        41,
        50,
        52,
        53,
        54,
        55,
        65,
        66,
        67,
        69,
        71,
        82,
        83,
        85,
        87,
        89,
    }
    # The hand-audited hundred stay a literal; above it the count of derived records is
    # pinned per corpus, so a case silently switching source kind still fails.
    assert {record["n"] for record in kingbird if record["n"] <= 100} == expected_n
    above = sorted(record["n"] for record in kingbird if record["n"] > 100)
    assert len(above) == GOLDEN_DERIVED_ABOVE_100[known_best_builder.CORPUS.label]
    assert len(kingbird) == len(expected_n) + len(above)
    for record in kingbird:
        assert record["attribution"].startswith("SVG and high-precision updates")
        # Above the hundred a catalogue picture can serve two sizes (147 was the 148
        # picture with a square removed until 15 November 2026), so the record names the
        # picture's own n.
        assert record["n"] in record["listed_n"]
        assert record["source_n"] == max(record["listed_n"])
        if record["n"] <= 100:
            assert record["listed_n"] == [record["n"]]
        assert record["raw_asset_retained"] is False
        assert record["license_status"] == "no-express-reuse-terms-found"
        assert record["retention_policy"] == "metadata-and-derived-numerical-facts-only"
        assert {"bytes", "path", "sha256"}.isdisjoint(record)

    unitsquare = [
        record for record in source_index["sources"] if record["kind"] == "unitsquare-rendering"
    ]
    release = json.loads(UNITSQUARE_RESULTS.read_text(encoding="utf-8"))
    release_by_n = {record["n"]: record for record in release["results"]}
    assert {record["n"] for record in unitsquare} == GOLDEN_UNITSQUARE[
        known_best_builder.CORPUS.label
    ]
    for record in unitsquare:
        assert record["raw_asset_retained"] is True
        assert record["bytes"] > 0
        assert record["upstream_declared_sha256"] == release_by_n[record["n"]]["svg_sha256"]
        assert "sha256" not in record
        path = ROOT / record["path"]
        assert path.is_file()
        assert (
            hashlib.sha256(path.read_bytes()).hexdigest() == record["upstream_declared_sha256"]
        )


def _packet_acquisition(packet: Path) -> tuple[str, dict[str, str]]:
    """The revision a packet acquired its source at, and each upstream file's SHA-256 by
    its path in the source tree, read from the packet's own acquisition record."""
    acquisition = packet / "acquisition"
    inputs = acquisition / "upstream-factual-inputs.json"
    if inputs.is_file():
        record = json.loads(inputs.read_text(encoding="utf-8"))
        return record["revision"], {row["path"]: row["sha256"] for row in record["files"]}
    (source,) = json.loads((acquisition / "sources.json").read_text(encoding="utf-8"))[
        "sources"
    ]
    manifest = (acquisition / "upstream-subtree.sha256").read_text(encoding="utf-8")
    digests = {}
    for line in manifest.splitlines():
        digest, name = line.split(maxsplit=1)
        digests[name.removeprefix("./")] = digest
    return source["source_commit"], digests


def _retained_container(path: Path) -> dict[str, Any]:
    assert path.name.endswith(".json.xz"), path
    return json.loads(lzma.decompress(path.read_bytes()))


def _assert_container_retains(
    row: dict[str, Any], container: dict[str, Any], acquisition: tuple[str, dict[str, str]]
) -> None:
    """The container's one entry for the row's `url` is the upstream file's exact text."""
    revision, digests = acquisition
    assert container["revision"] == revision, row["url"]
    entries = [
        entry
        for entry in container["cases"]
        if f"{container['source']}/blob/{revision}/{entry['source_path']}" == row["url"]
    ]
    assert len(entries) == 1, row["url"]
    (entry,) = entries
    assert entry["n"] == row["source_n"], row["url"]
    retained = hashlib.sha256(entry["source_certificate"].encode("utf-8")).hexdigest()
    assert retained == digests[entry["source_path"]], row["url"]


def _assert_file_retains(row: dict[str, Any], path: Path) -> None:
    """A house adopted on 11 October 2026 (think-fvz4) keeps its certificate as the
    upstream file itself under its packet's archive: its bytes, or the bytes it holds
    compressed, carry the SHA-256 the packet's acquisition record pinned upstream."""
    packet = adopted_houses.source_for(row["n"]).packet
    acquisition = packet / "acquisition/sources.json"
    if acquisition.is_file():
        record = json.loads(acquisition.read_text(encoding="utf-8"))
        if record.get("format") == "issue-attachment-sources-v1":
            archive, marker, name = row["url"].partition("#")
            assert marker, row["url"]
            if archive == record["attachment"]["url"]:
                (member,) = (entry for entry in record["members"] if entry["path"] == name)
                assert path == packet / member["retained_at"], row["url"]
                data = (
                    read_retained_bytes(path, limit=member["bytes"])
                    if member.get("storage") == "deterministic-gzip"
                    else path.read_bytes()
                )
                assert len(data) == member["bytes"], row["url"]
                assert hashlib.sha256(data).hexdigest() == member["sha256"], row["url"]
                return
    multi_acquisition = packet / "acquisition.json"
    if multi_acquisition.is_file():
        record = json.loads(multi_acquisition.read_text(encoding="utf-8"))
        if "attachments" in record and "facts" in record:
            archive, marker, name = row["url"].partition("#")
            assert marker, row["url"]
            (archive_name,) = (
                key for key, info in record["attachments"].items() if info["url"] == archive
            )
            (entry,) = (
                item
                for item in record["facts"]
                if item.get("archive") == archive_name and item.get("archive_member") == name
            )
            assert path == packet / entry["retained"], row["url"]
            data = path.read_bytes()
            assert len(data) == entry["source_stored_bytes"], row["url"]
            assert hashlib.sha256(data).hexdigest() == entry["source_stored_sha256"], row["url"]
            return
    revision, digests = _packet_acquisition(packet)
    _, marker, upstream = row["url"].partition(f"/blob/{revision}/")
    assert marker, row["url"]
    data = (
        path.read_bytes()
        if path.name == Path(upstream).name
        else read_retained_bytes(path, limit=adopted_houses.reports.MAX_SOURCE_BYTES)
    )
    assert hashlib.sha256(data).hexdigest() == digests[upstream], row["url"]


def _project_candidate_house(n: int) -> adopted_houses.Source | None:
    if n not in adopted_houses.ADOPTED:
        return None
    source = adopted_houses.source_for(n)
    return source if source.key in adopted_houses.reports.PROJECT_CANDIDATE_BATCHES else None


def test_every_retained_packet_source_holds_its_upstream_bytes() -> None:
    """An acquired raw asset matches the bytes pinned in its acquisition record.
    A project candidate links directly to its own retained certificate. The witness
    checks below verify that certificate against its native jobs.
    """
    source_index = json.loads((SOURCES / "sources.json").read_text(encoding="utf-8"))
    rows = [
        record
        for record in source_index["sources"]
        if record["kind"] == "packet-derived-facts" and record["raw_asset_retained"]
    ]
    assert rows
    containers: dict[str, dict[str, Any]] = {}
    for row in rows:
        path = ROOT / row["path"]
        if (project := _project_candidate_house(row["n"])) is not None:
            origin = project.origin(row["n"])
            assert path.is_file()
            assert path == origin.path
            assert row["url"] == origin.url
            continue
        if not row["path"].endswith(".json.xz"):
            _assert_file_retains(row, path)
            continue
        if row["path"] not in containers:
            containers[row["path"]] = _retained_container(path)
        _assert_container_retains(
            row, containers[row["path"]], _packet_acquisition(path.parent.parent)
        )


@pytest.mark.parametrize("change", ["edited text", "other revision"])
def test_a_retained_source_row_refuses_a_copy_that_is_not_upstream(change: str) -> None:
    path = ryxu_reports.fact_path()
    container = _retained_container(path)
    acquisition = _packet_acquisition(path.parent.parent)
    url = ryxu_houses.source_url(70)
    row = {"path": path.relative_to(ROOT).as_posix(), "source_n": 70, "url": url}
    _assert_container_retains(row, container, acquisition)
    if change == "edited text":
        entry = next(entry for entry in container["cases"] if entry["n"] == 70)
        edited = entry["source_certificate"].replace("1", "2", 1)
        assert edited != entry["source_certificate"]
        entry["source_certificate"] = edited
    else:
        row["url"] = url.replace(ryxu_reports.REVISION, "0" * 40)
    with pytest.raises(AssertionError):
        _assert_container_retains(row, container, acquisition)


@pytest.mark.usefixtures("isolated_atlas_build_cache")
def test_known_best_rejects_corrupted_retained_unitsquare_svg(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # No case reports the release since n = 69 moved to the catalogue (T-088), so the
    # guard is driven through a plan for a record that would: the corpus build no longer
    # reaches it, and a corrupted retained rendering must still be refused.
    source = SOURCES / "unitsquare/n069.svg"
    monkeypatch.setattr(known_best_builder, "UNITSQUARE_ROOT", tmp_path)
    (tmp_path / "n069.svg").write_bytes(source.read_bytes() + b"\n")
    plan = _plan_for(_case(69, "8.8272055078159206568807", "[UnitSquare 2026]"))
    assert plan.path == tmp_path / "n069.svg"

    with pytest.raises(ValueError, match="upstream-declared SVG SHA-256"):
        known_best_builder._source_index({69: plan})  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001


@pytest.mark.parametrize(
    ("svg", "kind"),
    [
        (
            (
                '<svg xmlns="http://www.w3.org/2000/svg">'
                '<rect id="outer" width="2" height="3" fill="none"/>'
                "</svg>"
            ),
            "outer-frame-not-square",
        ),
        (
            (
                '<svg xmlns="http://www.w3.org/2000/svg">'
                '<rect id="outer" width="2" height="2" fill="none"/>'
                '<path d="M0 0 C0 1 1 1 1 0 Z"/>'
                "</svg>"
            ),
            "unsupported-path",
        ),
    ],
)
def test_kingbird_adapter_rejects_unsupported_source_geometry(svg: str, kind: str) -> None:
    with pytest.raises(SourceGeometryError) as captured:
        parse_kingbird_svg(svg)

    assert captured.value.kind == kind


def test_kingbird_adapter_uses_first_duplicate_id_in_tree_order() -> None:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg">'
        '<defs><rect id="outer" width="3" height="3" fill="none"/>'
        '<rect id="one" width="1" height="1"/>'
        '<g id="two"><rect id="one" width="2" height="1"/></g></defs>'
        '<use href="#one"/><use href="#one" x="1"/><use href="#one" x="2"/>'
        "</svg>"
    )

    geometry = parse_kingbird_svg(svg, expected_n=3)

    assert len(geometry.poses) == 3


@pytest.mark.parametrize(
    "href", ["missing", "#missing", "packing.svg#one", "https://example/one"]
)
def test_kingbird_adapter_rejects_nonlocal_or_unresolved_use(href: str) -> None:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg">'
        '<defs><rect id="outer" width="2" height="2" fill="none"/>'
        '<rect id="one" width="1" height="1"/></defs>'
        f'<use href="{href}"/>'
        "</svg>"
    )

    with pytest.raises(SourceGeometryError) as captured:
        parse_kingbird_svg(svg)

    assert captured.value.kind == "broken-reference"


def test_kingbird_adapter_ignores_bare_local_use_only_after_count_reconciliation() -> None:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg">'
        '<defs><rect id="outer" width="2" height="2" fill="none"/></defs>'
        '<g id="corner"><rect width="2" height="1"/></g>'
        '<use href="corner" y="1"/>'
        "</svg>"
    )

    with pytest.raises(SourceGeometryError) as missing_count:
        parse_kingbird_svg(svg)
    with pytest.raises(SourceGeometryError) as wrong_count:
        parse_kingbird_svg(svg, expected_n=4)
    geometry = parse_kingbird_svg(svg, expected_n=2)

    assert missing_count.value.kind == "broken-reference"
    assert wrong_count.value.kind == "broken-reference"
    assert len(geometry.poses) == 2


def test_known_best_atlas_covers_every_frontier_case() -> None:
    document = json.loads((ATLAS / "manifest.json").read_text(encoding="utf-8"))
    release = json.loads(UNITSQUARE_RESULTS.read_text(encoding="utf-8"))
    release_by_n = {record["n"]: record for record in release["results"]}
    assert document["softschema"]["contract"] == "packing.squares:KnownBestAtlas/v1"
    entries = document["atlas"]["entries"]
    # A list, because the corpus can publish more than one composite of itself. The
    # values are the golden ones for this figure: every number here is computed from
    # `known_best_builder.PRIMARY_COMPOSITE`, and these are what the formulas return.
    assert document["atlas"]["composites"] == [
        {
            "columns": 10,
            "layout": "10 by 10, row-major n=1..100",
            "png_high_resolution": {
                "derived_from": "atlas/known-best/known-best-1-100.svg",
                "height": 6712,
                "path": "atlas/known-best/known-best-1-100@2x.png",
                "scale": 2,
                "width": 4300,
            },
            "png_link_preview_card": {
                "derived_from": "atlas/known-best/known-best-1-100.svg",
                "height": 1256,
                "path": "atlas/known-best/known-best-1-100-card.png",
                "scale": 1,
                "top_crop": True,
                "width": 2150,
            },
            "png_preview": {
                "derived_from": "atlas/known-best/known-best-1-100.svg",
                "height": 3356,
                "path": "atlas/known-best/known-best-1-100.png",
                "scale": 1,
                "width": 2150,
            },
            "range": {"count": 100, "first_n": 1, "last_n": 100},
            "renderer": "sqpack deterministic composite renderer",
            "rows": 10,
            "square_count": 5050,
            "stem": "known-best-1-100",
            "svg": {
                "height": 3356,
                "path": "atlas/known-best/known-best-1-100.svg",
                "width": 2150,
            },
        },
        # Eighteen complete rows share a right edge at the retained drawing scale.
        # One raster and no link-preview crop; the PDF carries detail at any zoom.
        {
            "columns": 35,
            "layout": "35 by 18, right-aligned square-bound triangle n=1..324",
            "png_preview": {
                "derived_from": "atlas/known-best/known-best-1-324.svg",
                "height": 5361,
                "path": "atlas/known-best/known-best-1-324.png",
                "scale": 1,
                "width": 7497,
            },
            "range": {"count": 324, "first_n": 1, "last_n": 324},
            "renderer": "sqpack deterministic composite renderer",
            "rows": 18,
            "square_count": 52650,
            "stem": "known-best-1-324",
            "svg": {
                "height": 5361,
                "path": "atlas/known-best/known-best-1-324.svg",
                "width": 7497,
            },
        },
    ]
    corpus = known_best_builder.CORPUS
    assert document["atlas"]["range"] == {
        "count": corpus.count,
        "first_n": corpus.first_n,
        "last_n": corpus.last_n,
    }
    assert [entry["n"] for entry in entries] == list(corpus.numbers)
    assert (
        Counter(entry["source"]["kind"] for entry in entries)
        == GOLDEN_SOURCE_KINDS[corpus.label]
    )

    # The record-level checks reach every case; the witness files themselves, which are
    # the expensive part (a schema-validated load of a 30 KB YAML each, 8 s of call time
    # over 324 on this host and past the quick lane's 12 s ceiling on the hosted
    # runner), are opened on the atlas sample's own stride here and on every case in
    # the slow twin below -- the same split the gate makes for the atlas rebuild.
    sampled = set(sampled_sequence([entry["n"] for entry in entries], ATLAS_SAMPLE_STRIDE))
    for entry in entries:
        n = entry["n"]
        assert (ROOT / entry["witness"]["path"]).is_file()
        assert (ROOT / entry["rendering"]["path"]).is_file()
        frontier = (ROOT / entry["frontier_path"]).read_text(encoding="utf-8")
        case = safe_load(frontier.split("---\n", 2)[1])["packing"]
        assert entry["witness"]["id"] in case["reported_upper_bound"]["witnesses"]
        if n in sampled:
            _assert_witness_agrees_with_entry(entry, release_by_n)

    # Until the adoption of 17 October 2026 n = 29's reported lane named the catalogue's
    # witness, W-n029-kingbird, beside the atlas's; it now names the house's alone (T-195).
    n29_frontier = (ROOT / "frontier/n-029.md").read_text(encoding="utf-8")
    n29_case = safe_load(n29_frontier.split("---\n", 2)[1])["packing"]
    assert n29_case["reported_upper_bound"]["witnesses"] == ["W-known-best-n029"]


def _assert_witness_agrees_with_entry(entry: dict, release_by_n: dict) -> None:
    n = entry["n"]
    if n in ryxu_houses.NUMBERS and entry["source"]["url"] == ryxu_houses.source_url(n):
        assert ROOT / entry["witness"]["path"] == ryxu_houses.house_path(n)
    if (
        n in adopted_houses.ADOPTED
        and entry["source"]["url"] == adopted_houses.source_for(n).origin(n).url
    ):
        assert ROOT / entry["witness"]["path"] == adopted_houses.house_path(n)
    witness = load_witness(ROOT / entry["witness"]["path"], fallback_schema=SCHEMA)
    assert witness["n"] == n
    assert witness["id"] == entry["witness"]["id"]
    assert len(witness["squares"]) == n
    if entry["source"]["kind"] == "kingbird-derived-facts":
        assert entry["source"]["path"] == ("resources/web/known-best-packings/sources.json")
        assert witness["source"]["key"] == "Kingbird derived numerical facts"
        assert witness["source"]["path"] == entry["source"]["path"]
        assert "not a legal conclusion" in witness["claim"]["limitations"]
    elif entry["source"]["kind"] == "packet-derived-facts":
        if _project_candidate_house(n) is None:
            assert entry["source"]["path"].startswith("resources/web/")
        evand_url = (
            f"{evand_reports.SOURCE}/blob/{evand_reports.REVISION}/{evand_reports.source_path(n)}"
            if n in evand_houses.NUMBERS
            else None
        )
        source = refinement_houses.source(n) if n in refinement_houses.NUMBERS else None
        if (
            n in adopted_houses.ADOPTED
            and witness["source"]["key"] == adopted_houses.source_for(n).key
        ):
            # A house adopted on 11 October 2026 (think-fvz4) is drawn from its
            # certificate's retained file; admit the whole house it rebuilds, with the
            # count's native jobs, not a matching path alone.
            origin = adopted_houses.source_for(n).origin(n)
            assert entry["source"]["path"] == origin.path.relative_to(ROOT).as_posix()
            assert witness["source"]["path"] == entry["source"]["path"]
            adopted_houses.check_houses([n])
        elif (
            n in gupta_houses.NUMBERS
            and witness["source"]["key"] == gupta_houses.reports.SOURCE_KEY
        ):
            assert ROOT / entry["witness"]["path"] == gupta_houses.house_path(n)
            assert (
                entry["source"]["path"]
                == gupta_houses.reports.fact_path().relative_to(ROOT).as_posix()
            )
            assert witness["source"]["path"] == entry["source"]["path"]
            gupta_houses.check_houses([n])
        elif n in ryxu_houses.NUMBERS and entry["source"]["url"] == ryxu_houses.source_url(n):
            # Complete rational and number-field records retain all poses and deciding
            # inputs. Admit their entire house; a matching path alone is insufficient.
            facts = ryxu_radical.fact_path() if n == 51 else ryxu_reports.fact_path()
            assert entry["source"]["path"] == facts.relative_to(ROOT).as_posix()
            assert witness == ryxu_houses.check_houses([n])[n]
            assert witness["source"]["path"] == entry["source"]["path"]
        elif entry["source"]["url"] == evand_url:
            assert (
                entry["witness"]["path"]
                == evand_houses.house_path(n).relative_to(ROOT).as_posix()
            )
            assert (
                entry["source"]["path"]
                == evand_reports.fact_path().relative_to(ROOT).as_posix()
            )
            assert witness["source"]["path"] == "packing/" + entry["source"]["path"]
            evand_houses.check_houses([n])
        elif source is not None and entry["source"]["url"] == source.url(n):
            assert entry["source"]["path"].endswith(
                (f"/facts/n-{n:03d}.yaml", f"/facts/n-{n:03d}.json.gz")
            )
            # New source facts use repository-relative custody paths. Admit the whole
            # imported house, not merely an accepted alternative path spelling.
            assert witness["source"] == refinement_sources.to_witness(source, n)["source"]
            assert witness["source"]["path"] == "packing/" + entry["source"]["path"]
            refinement_houses.check_houses([n])
        else:
            assert entry["source"]["path"].endswith(
                (f"/facts/n-{n:03d}.yaml", f"/facts/n-{n:03d}.json.gz")
            )
            assert witness["source"]["path"] == entry["source"]["path"]
            assert "not a legal conclusion" in witness["claim"]["limitations"]
        assert witness["source"]["url"] == entry["source"]["url"]
    elif entry["source"]["kind"] == "unitsquare-rendering":
        assert witness["source"]["revision"] == (
            f"upstream-declared parent-content SHA-256 {release_by_n[n]['record_sha256']}"
        )


@pytest.mark.parametrize("n", [51, 70, 261, 308])
def test_a_linked_house_manifest_refuses_a_noncanonical_house_path(n: int) -> None:
    """A Xu house (51) or one adopted on 11 October 2026 (70, 261, 308) is read only
    from its canonical leaf."""
    document = json.loads((ATLAS / "manifest.json").read_text(encoding="utf-8"))
    entry = next(row for row in document["atlas"]["entries"] if row["n"] == n)
    changed = {**entry, "witness": {**entry["witness"], "path": "witnesses/other-house.yaml"}}
    with pytest.raises(AssertionError):
        _assert_witness_agrees_with_entry(changed, {})


@pytest.mark.slow
def test_every_known_best_witness_agrees_with_its_manifest_entry() -> None:
    """The whole-corpus copy of the sampled check above, on the slow lane."""
    document = json.loads((ATLAS / "manifest.json").read_text(encoding="utf-8"))
    release = json.loads(UNITSQUARE_RESULTS.read_text(encoding="utf-8"))
    release_by_n = {record["n"]: record for record in release["results"]}
    for entry in document["atlas"]["entries"]:
        _assert_witness_agrees_with_entry(entry, release_by_n)


def test_known_best_v1_schema_accepts_a_manifest_without_the_new_composite() -> None:
    atlas = json.loads((ATLAS / "manifest.json").read_text(encoding="utf-8"))["atlas"]
    atlas.pop("composites")
    schema = yaml.safe_load(
        (ATLAS / "known-best-atlas.schema.yaml").read_text(encoding="utf-8")
    )

    jsonschema.validate(atlas, schema)


def test_known_best_schema_accepts_current_poster_dimensions_and_rejects_drift() -> None:
    atlas = json.loads((ATLAS / "manifest.json").read_text(encoding="utf-8"))["atlas"]
    schema = yaml.safe_load(
        (ATLAS / "known-best-atlas.schema.yaml").read_text(encoding="utf-8")
    )
    validator = jsonschema.Draft202012Validator(schema)
    atlas["composites"] = [
        known_best_builder._composite_record(canvas)  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        for canvas in known_best_builder.resolved_composites(atlas["entries"])
    ]
    validator.validate(atlas)
    changed_layout = copy.deepcopy(atlas)
    poster = next(
        composite
        for composite in changed_layout["composites"]
        if composite["stem"] == "known-best-1-324"
    )
    poster["layout"] = "35 by 18, left-aligned square-bound triangle n=1..324"
    with pytest.raises(jsonschema.ValidationError):
        validator.validate(changed_layout)
    for export in ("svg", "png_preview"):
        for dimension in ("width", "height"):
            changed = copy.deepcopy(atlas)
            poster = next(
                composite
                for composite in changed["composites"]
                if composite["stem"] == "known-best-1-324"
            )
            poster[export][dimension] -= 1
            with pytest.raises(jsonschema.ValidationError):
                validator.validate(changed)


def _committed_composite_svg() -> str:
    """The retained composite vector, read the way its drift checks compare it.

    Four tests below ask what the composite *contains* or what an export was drawn
    *from*, and a valid composite answers both; none of them needs a freshly built one.
    Building it costs about 80s on CI's two-core runner and was billed to whichever of
    them ran first in each xdist worker, which is why two of them reported 82.00s and
    78.78s against a 5s per-test ceiling (run for `c1120c44`, job 101371257966). `BC-214`
    deferred the neighbour that used to pay it; `BC-218` measured that the cost belongs
    to the build rather than to any test, so no marker can place it.

    `read_text(encoding="utf-8")` rather than the bytes, deliberately: it is what
    `test_known_best_composite_contains_every_case_and_square` compares below and what
    `build_known_best_atlas.check()` compares in the full gate, so what those two pin is
    exactly the string these tests read, and the substitution composes rather than
    nearly composes.
    """
    return (ATLAS / "known-best-1-100.svg").read_text(encoding="utf-8")


#: The cases the retained `n = 1..100` poster prints as an exact value: the 50 of its
#: v0.8.0 drawing, matching the current audited frontier.
RETAINED_EQUALITIES = frozenset(
    {
        *range(1, 12),
        *range(13, 17),
        *range(21, 26),
        27,
        *range(32, 37),
        44,
        *range(45, 50),
        *range(59, 65),
        76,
        *range(77, 82),
        95,
        96,
        *range(97, 101),
    }
)
#: What a rebuild from the current records prints: those 50 cases plus n = 17 (T-417)
#: and n = 20 (T-397 promoted to V3/C3), closed in Wave 4 on 2026-12-15, plus n = 75
#: (T-424), n = 94 (T-425), and n = 19 (T-436), closed on 2026-12-19, plus n = 18
#: (T-383 promoted to V3/C3) and n = 31 (T-382 promoted to V3/C3), closed on 2026-12-20.
REBUILT_EQUALITIES = RETAINED_EQUALITIES | {17, 18, 19, 20, 31, 75, 94}


def _assert_current_composite_equalities(bounds: list[str], expected: frozenset[int]) -> None:
    assert len(bounds) == 100
    assert all(re.fullmatch(r"s\(\d+\) [=≤] .+", bound) for bound in bounds)
    assert all(bound.startswith(f"s({n}) ") for n, bound in enumerate(bounds, 1))
    equalities = {n for n, bound in enumerate(bounds, 1) if " = " in bound}
    assert equalities == expected
    assert bounds[10] == "s(11) = 3.877084"
    figure = json.loads((ATLAS / "composite-figure.json").read_text(encoding="utf-8"))["figure"]
    n11 = next(entry for entry in figure["entries"] if entry["n"] == 11)
    assert n11["optimality"]["status"] == "proved"
    assert n11["lower"]["evidence"] == ["E-n011-global-optimality-independent"]


def test_retained_composite_equalities_match_classified_cases() -> None:
    root = ET.fromstring(_committed_composite_svg())
    bounds = [
        "".join(node.itertext())
        for node in root.findall(".//svg:text[@data-feature='side-bound']", SVG)
    ]
    _assert_current_composite_equalities(bounds, RETAINED_EQUALITIES)


def test_a_pool_worker_builds_the_same_bytes_as_this_process() -> None:
    """The corpus is built across processes, and every derived byte must be unmoved.

    `build_known_best_atlas` gained a pool on 2026-09-07 because the widened corpus made
    its check 691.19s; four workers took that to 184.34s. What a pool can quietly cost is
    a differently rounded output, because a `spawn` child inherits none of this process's
    global arithmetic state -- and the failure would be silent, since a witness rounded
    at a different precision is still a witness.

    So the comparison is on bytes rather than on a status, and it is over a range that
    reaches all three source layers: an exact grid (n=4), a Kingbird-derived record
    (n=11) and a UnitSquare rendering (n=68). `built_cases` is called directly, because
    what needs checking is the path the tool takes rather than a re-implementation of it.

    Not marked `slow`: three cases is a second or two, and the property is one a pull
    request should learn about rather than a merge.
    """
    numbers = (4, 11, 68)
    serial = known_best_builder.built_cases(numbers, 1)
    pooled = known_best_builder.built_cases(numbers, 2)

    assert [item.frontier.n for item in serial] == list(numbers)
    assert [item.witness_text for item in pooled] == [item.witness_text for item in serial]
    assert [item.rendering_text for item in pooled] == [item.rendering_text for item in serial]
    assert [item.witness for item in pooled] == [item.witness for item in serial]


@pytest.mark.slow
@pytest.mark.pool_heavy
def test_known_best_composite_contains_every_case_and_square() -> None:
    # Pooled rather than serial, and the count comes from the same policy every other
    # pool-backed step reads: `PACK_JOBS` where a gate has capped it, the machine where
    # nothing has. The rebuild is of the poster's own hundred cases and no others. Until
    # 2026-10-19 this test paid the whole corpus build, which grew with the adopted
    # houses' exact replays above n = 100 until it alone took 1033 to 1373s of the
    # deferred slow lane's wall (runs 39292263543, 39262635681, 39297968153) and held one
    # xdist worker to its 1800s deadline. That the data layer `--update` writes leaves
    # the composites out is held by the whole `--check`, which builds that layer anyway.
    # The builds are memoized on the worker count and the case.
    workers = worker_count(known_best_builder.CORPUS.count)
    composite_path = ATLAS / "known-best-1-100.svg"
    canvas = known_best_builder.PRIMARY_COMPOSITE
    assert canvas.svg_path == composite_path

    retained = composite_path.read_text(encoding="utf-8")
    identity = known_best_builder.retained_identity(retained)
    rebuilt = known_best_builder.expected_composite(canvas, identity, workers)

    # A composite is drawn from the retained witnesses, which costs seconds where a
    # rebuild costs minutes. That is sound exactly when the two drawings are one, which
    # is held here for the figure and by `--check` for every witness it is drawn from.
    cards = known_best_builder.retained_cases(canvas.spec.numbers)
    assert known_best_builder.render_known_best_summary_svg(cards, canvas, identity) == rebuilt

    # The pin the quick lane's four composite tests stand on: they read the retained
    # vector, and this is where "retained" and "built" are made one thing inside pytest.
    # Free here -- the build above is already paid -- and checked again from the other
    # side by the full gate's `known-best atlas rebuild` step. A composite that
    # trails the pin may differ from the rebuild (`sqpack.release`, rule 5), and then the
    # quick lane's tests describe the drawing as it was released.
    if identity.current or not COMPOSITES_MAY_TRAIL:
        assert retained == rebuilt

    root = ET.fromstring(rebuilt)
    metadata = {
        node.attrib["name"]: node.text or ""
        for node in root.iter()
        if node.tag.endswith("}value") and "name" in node.attrib
    }
    spec = RenderSpec()
    expected_color_metadata = {
        "angle-class-contract": ANGLE_CLASS_CONTRACT,
        "color-angle-tolerance-radians": str(spec.angle_tolerance_radians),
        "color-full-side-contact-tolerance": str(spec.full_side_contact_tolerance),
        "color-hue-count": str(spec.hue_count),
        "color-hue-scheme": spec.hue_scheme.value,
        "color-shade-lightness-span": str(spec.shade_lightness_span),
        "color-shade-scheme": spec.shade_scheme.value,
        "color-shades-per-hue": str(spec.shades_per_hue),
    }
    assert expected_color_metadata.items() <= metadata.items()
    cards = root.findall(".//svg:g[@data-n]", SVG)
    assert [int(card.attrib["data-n"]) for card in cards] == list(range(1, 101))
    assert len(root.findall(".//svg:polygon[@data-feature='square-fill']", SVG)) == 5050
    assert [card.attrib["data-row"] for card in cards[:10]] == ["0"] * 10
    assert [card.attrib["data-column"] for card in cards[:10]] == [
        str(column) for column in range(10)
    ]

    labels = [
        node.text for node in root.findall(".//svg:text[@data-feature='packing-label']", SVG)
    ]
    # The bound is split into tspans so the variable s can be italic, so join
    # the runs rather than reading the element's own text.
    bounds = [
        "".join(node.itertext())
        for node in root.findall(".//svg:text[@data-feature='side-bound']", SVG)
    ]
    assert labels == [str(n) for n in range(1, 101)]
    # The slow rebuild and the quick retained-vector control share the same contract, each
    # against its own data: the rebuild reads the current records, and the retained poster
    # may trail them until the next version.
    _assert_current_composite_equalities(bounds, REBUILT_EQUALITIES)


def test_known_best_composite_png_is_derived_from_current_svg() -> None:
    svg_text = _committed_composite_svg()
    png = (ATLAS / "known-best-1-100.png").read_bytes()

    assert known_best_builder.png_summary_receipt(png) == (
        2150,
        3356,
        hashlib.sha256(svg_text.encode("utf-8")).hexdigest(),
    )


def test_known_best_composite_high_resolution_png_is_derived_from_current_svg() -> None:
    """The 2x export is pinned to the same canvas and the same source as the preview.

    It exists so the atlas can be attached or downscaled without going back to the
    vector, which means it is the copy most likely to be handed to someone who cannot
    check it. Pinning the exact pixel count matters as much as pinning the receipt:
    4300 by 6712 is twice 2150 by 3356, and the whole-number scale is what keeps the
    file small. A fractional scale puts every edge on a fractional pixel boundary, and
    the antialiasing shades the rasteriser then invents cost more bytes than the extra
    pixels do -- a 4096-wide export of this drawing is 11% larger than this one while
    carrying 27% fewer pixels.
    """
    svg_text = _committed_composite_svg()
    png = (ATLAS / "known-best-1-100@2x.png").read_bytes()

    assert known_best_builder.png_summary_receipt(png) == (
        4300,
        6712,
        hashlib.sha256(svg_text.encode("utf-8")).hexdigest(),
    )


def test_known_best_composite_exports_all_carry_one_source_receipt() -> None:
    """Every export of the composite names the same SVG, so they cannot disagree.

    The vector, both rasters and the PDF are one family drawn in one `--update` run.
    What makes "the PNG matches the PDF" checkable rather than asserted is that all
    four receipts are the digest of the same source: two rasterisers of one drawing
    differ only in how they antialias an edge, whereas two drawings differ in what
    they show. This is the pin that would fail if an export were refreshed alone.
    """
    svg_text = _committed_composite_svg()
    expected = hashlib.sha256(svg_text.encode("utf-8")).hexdigest()

    receipts = {
        export.path.name: known_best_builder.png_summary_receipt(export.path.read_bytes())[2]
        for export in known_best_builder.PRIMARY_COMPOSITE.rasters
    }
    receipts["square-packings-100-2026-12-14-7477d6.pdf"] = render_composite_pdf.pdf_receipt(
        (ATLAS / "square-packings-100-2026-12-14-7477d6.pdf").read_bytes()
    )

    assert set(receipts) == {
        "known-best-1-100.png",
        "known-best-1-100@2x.png",
        "known-best-1-100-card.png",
        "square-packings-100-2026-12-14-7477d6.pdf",
    }
    assert set(receipts.values()) == {expected}


def test_known_best_composite_rasters_scale_the_one_canvas_by_whole_numbers() -> None:
    """Every raster is a whole multiple of the canvas, in width always and in height
    unless it declares a crop.

    The dimensions are derived from the composite's own canvas rather than stored, so a
    resized canvas moves every export together. This pins the facts that derivation
    relies on: the scales are integers, no two exports collide on one path or on one
    manifest key, and a cropped export is shorter than the canvas rather than a
    differently scaled drawing -- the link-preview card is the top of the same picture,
    not a second one.
    """
    canvas = known_best_builder.PRIMARY_COMPOSITE
    exports = canvas.rasters

    assert sorted(export.scale for export in exports) == [1, 1, 2]
    assert len({export.path for export in exports}) == len(exports)
    assert len({export.manifest_key for export in exports}) == len(exports)
    for export in exports:
        assert (export.canvas_width, export.canvas_height) == (canvas.width, canvas.height)
        assert export.width == canvas.width * export.scale
        if export.crop_units is None:
            assert export.height == canvas.height * export.scale
            continue
        assert export.height == export.crop_units * export.scale
        assert 0 < export.crop_units < canvas.height
    # Exactly one crop, and it is the card the page's link preview names.
    cropped = [export for export in exports if export.crop_units is not None]
    assert [export.path.name for export in cropped] == ["known-best-1-100-card.png"]


def test_the_1_100_canvas_is_what_its_specification_computes() -> None:
    """Pin minimal footer geometry without moving the ten-by-ten drawing grid.

    Body text is 19 units. The minimal footer keeps only the centered two-column
    legend and compact two-column closing credits, giving a 3356-unit page height.
    Literal baselines hold the maintained derivation to the published drawing.
    """
    canvas = known_best_builder.PRIMARY_COMPOSITE
    composite = canvas.spec

    assert (composite.first_n, composite.last_n, composite.columns) == (1, 100, 10)
    assert (composite.count, composite.rows, composite.square_count) == (100, 10, 5050)
    assert composite.layout == "10 by 10, row-major n=1..100"
    assert composite.card_units == 1256
    assert (canvas.width, canvas.height) == (2150, 3356)
    assert canvas.grid_bottom == 3044
    assert float(canvas.legend_baseline) == pytest.approx(3089.0)
    assert canvas.explainer_baseline is None
    assert canvas.header_reference_baseline == 114
    assert float(canvas.citations_baseline) == pytest.approx(3249.2939453125)
    assert float(canvas.credit_baseline) == pytest.approx(3249.2939453125)
    assert float(canvas.stamp_baseline) == pytest.approx(3277.7939453125)
    assert float(canvas.website_baseline) == pytest.approx(3306.2939453125)
    assert (composite.svg_name, composite.pdf_name) == (
        "known-best-1-100.svg",
        "square-packings-100-2026-12-14-7477d6.pdf",
    )
    assert composite.raster_name(1) == "known-best-1-100.png"
    assert composite.raster_name(2) == "known-best-1-100@2x.png"
    assert composite.card_png_name == "known-best-1-100-card.png"


def test_published_pdf_paths_use_fixed_edition_names_and_generic_stems_keep_their_name(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert COMPOSITE_PDF_EDITION_DATE == "2026-12-14"
    monkeypatch.setattr(render_composite_pdf, "ATLAS_ROOT", tmp_path)
    for canvas, expected in zip(
        known_best_builder.COMPOSITES,
        (
            "square-packings-100-2026-12-14-7477d6.pdf",
            "square-packings-324-2026-12-14-7477d6.pdf",
        ),
        strict=True,
    ):
        assert composite_pdf_name(canvas.spec.stem) == canvas.spec.pdf_name == expected
        assert render_composite_pdf.composite_pdf(canvas.spec.stem) == tmp_path / expected
        assert canvas.spec.svg_name == f"{canvas.spec.stem}.svg"
    generic = CompositeSpec(1, 1, 1, "synthetic")
    assert composite_pdf_name(generic.stem) == generic.pdf_name == "synthetic.pdf"
    assert render_composite_pdf.composite_pdf(generic.stem) == tmp_path / "synthetic.pdf"


def test_the_poster_canvas_is_what_its_specification_computes() -> None:
    """The poster's numbers, as the golden answer to the same formulas.

    Eighteen complete rows retain the figure's card scale and share a right edge.
    The thirty-five-column envelope has 120-unit outside margins and shares the
    same 287-unit row pitch as the primary figure.
    """
    canvas = known_best_builder.resolved_composites()[1]
    composite = canvas.spec

    assert (composite.first_n, composite.last_n, composite.columns) == (1, 324, 35)
    assert (composite.count, composite.rows, composite.square_count) == (324, 18, 52650)
    assert composite.square_count == 324 * 325 // 2
    assert composite.layout == "35 by 18, right-aligned square-bound triangle n=1..324"
    assert composite.cases.label == "n=1..324"
    assert (canvas.width, canvas.height) == (7497, 5361)
    assert (canvas.physical_columns, canvas.physical_rows) == (35, 18)
    assert canvas.grid_top == 120
    assert canvas.grid_bottom == 120 + 18 * 287 == 5286
    assert canvas.height == 120 + 17 * 287 + 242 + 120 == 5361
    assert (canvas.information_left, canvas.information_right) == (204, 2804)
    assert float(canvas.legend_baseline) == pytest.approx(778.7511853125)
    assert canvas.explainer_baseline is not None
    assert float(canvas.explainer_baseline) == pytest.approx(484.16015625)
    # Four packing, five lower-bound, and eleven optimality/formalization credit lines
    # tapered along the triangle diagonal from PosterCredits/v1, then the four tapered
    # lines of the regularization credit, precede the closing anchors and three-line
    # project credit. The default canvas reserves the deepest possible date descender.
    assert float(canvas.citations_baseline) == pytest.approx(3640.0480603125)
    assert float(canvas.credit_baseline) == pytest.approx(3379.0949353125)
    assert float(canvas.stamp_baseline) == pytest.approx(3451.0949353125)
    assert float(canvas.website_baseline) == pytest.approx(3784.0480603125)
    assert (composite.svg_name, composite.pdf_name) == (
        "known-best-1-324.svg",
        "square-packings-324-2026-12-14-7477d6.pdf",
    )
    assert composite.raster_name(1) == "known-best-1-324.png"
    # One raster and no crop: the export set is part of the specification.
    assert composite.card_units is None
    assert [export.manifest_key for export in canvas.rasters] == ["png_preview"]
    assert composite.stem in known_best_builder.SUMMARY_PROSE


def test_layout_record_refresh_preserves_facts_and_refuses_unrelated_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    canvas = known_best_builder.CompositeCanvas(CompositeSpec(1, 1, 1, "synthetic"))
    entries = [{"n": 1, "reported_side": "1"}]
    current_manifest = known_best_builder._manifest_document(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        entries,
        [known_best_builder._composite_record(canvas)],  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    )
    current_figure = {
        "figure": {
            "entries": [{"n": 1, "side": {"display": "s(1) = 1"}}],
            "composites": [
                {
                    "stem": "synthetic",
                    "columns": 1,
                    "rows": 1,
                    "layout": canvas.spec.layout,
                    "totals": {"proved_optimal": 1},
                }
            ],
        }
    }
    old_manifest = copy.deepcopy(current_manifest)
    old_manifest["atlas"]["composites"][0]["columns"] = 2
    old_manifest["atlas"]["composites"][0]["svg"]["width"] = 576
    old_figure = copy.deepcopy(current_figure)
    old_figure["figure"]["composites"][0]["columns"] = 2
    manifest_path, figure_path = tmp_path / "manifest.json", tmp_path / "composite-figure.json"
    manifest_text = json.dumps(old_manifest)
    manifest_path.write_text(manifest_text)
    monkeypatch.setattr(known_best_builder, "MANIFEST", manifest_path)
    monkeypatch.setattr(known_best_builder, "COMPOSITES", (canvas,))
    monkeypatch.setattr(build_composite_figure_data, "RECORD", figure_path)
    monkeypatch.setattr(build_composite_figure_data, "build_record", lambda: current_figure)
    monkeypatch.setattr(
        known_best_builder, "_retained_problems", lambda **_kwargs: ([], entries)
    )
    monkeypatch.setattr(known_best_builder, "retained_cases", lambda _numbers: [entries[0]])
    monkeypatch.setattr(known_best_builder, "_manifest_entry", lambda case: case)
    for envelope, location, key, wrong in (
        ("figure", "entries", "side", {"display": "s(1) = 2"}),
        ("figure", "composites", "totals", {"proved_optimal": 0}),
        ("atlas", "entries", "reported_side", "2"),
    ):
        unrelated_manifest, unrelated_figure = (
            copy.deepcopy(old_manifest),
            copy.deepcopy(old_figure),
        )
        unrelated = unrelated_figure if envelope == "figure" else unrelated_manifest
        unrelated[envelope][location][0][key] = wrong
        manifest_text, figure_text = (
            json.dumps(unrelated_manifest),
            json.dumps(unrelated_figure),
        )
        manifest_path.write_text(manifest_text)
        figure_path.write_text(figure_text)
        with pytest.raises(ValueError, match="unrelated"):
            known_best_builder.update_composite_records()
        assert manifest_path.read_text() == manifest_text
        assert figure_path.read_text() == figure_text
    manifest_path.write_text(json.dumps(old_manifest))
    figure_path.write_text(json.dumps(old_figure))
    assert known_best_builder.main(["--update-composite-records"]) == 0
    assert json.loads(manifest_path.read_text()) == current_manifest
    assert json.loads(figure_path.read_text()) == current_figure


def test_poster_preserves_logical_square_bound_row_coordinates() -> None:
    poster = known_best_builder.resolved_composites()[1].spec
    positions = []
    for k in range(1, 19):
        numbers = range((k - 1) ** 2 + 1, k**2 + 1)
        expected = [(k - 1, column) for column in range(len(numbers))]
        observed = [poster.card_position(n) for n in numbers]
        assert observed == expected, k
        positions.extend(observed)
    assert len(set(positions)) == 324
    figure = known_best_builder.PRIMARY_COMPOSITE.spec
    assert [figure.card_position(n) for n in (1, 10, 11, 100)] == [
        (0, 0),
        (0, 9),
        (1, 0),
        (9, 9),
    ]


def test_retained_poster_preserves_triangle_card_sizes_and_positions() -> None:
    svg_text = _committed_poster_svg()
    root = ET.fromstring(svg_text)
    cards = [card for card in root if card.attrib.get("data-feature") == "packing-card"]
    transitions = known_best_builder.resolved_composites()[1].transitions
    by_row = {transition.row: transition for transition in transitions}
    # A poster that trails the pin (`sqpack.release`, rule 3) is laid out by the grid
    # transitions of the data it was drawn from, which its cards record: a count that has
    # left the grid since, as 157 did on 11 November 2026 (T-293), keeps its grid card
    # until the next edition redraws the poster. Each such row is held to the layout the
    # poster drew; every other row to the current one.
    identity = known_best_builder.retained_identity(svg_text)
    if not identity.current and COMPOSITES_MAY_TRAIL:
        drawn: dict[int, int] = {}
        for card in cards:
            if card.attrib["data-segment"] == "grid":
                drawn.setdefault(int(card.attrib["data-row"]) + 1, int(card.attrib["data-n"]))
        # Since the 14 December 2026 redraw (7477d6), no row differs from the current
        # layout. A count that leaves or joins the grid before the next redraw adds its
        # row here, on purpose. Row 9 since the adoption of 27 December 2026 (think-307l):
        # 72 left the 9 x 9 grid for T-532, so the poster's grid card at 72 trails it.
        moved = sorted(row for row, first in drawn.items() if by_row[row].first_grid_n != first)
        assert moved == [9], moved
        by_row = {row: GridTransition(row, first) for row, first in drawn.items()}
    assert [int(card.attrib["data-n"]) for card in cards] == list(range(1, 325))
    for card in cards:
        n = int(card.attrib["data-n"])
        k = next(k for k in range(1, 19) if n <= k**2)
        row, column = k - 1, n - (k - 1) ** 2 - 1
        assert (int(card.attrib["data-row"]), int(card.attrib["data-column"])) == (
            row,
            column,
        ), n
        outline = card.find('svg:rect[@data-feature="container-outline"]', SVG)
        assert outline is not None
        position = known_best_builder.resolved_composites()[1].card_position(n, by_row[k])
        assert int(card.attrib["data-physical-row"]) == position.physical_row
        assert card.attrib["data-segment"] == position.segment
        assert (Decimal(outline.attrib["x"]), Decimal(outline.attrib["y"])) == (
            position.left + 24,
            position.top + 12,
        ), n
        assert (outline.attrib["width"], outline.attrib["height"]) == ("158", "158"), n
        for feature, baseline, font_size in (
            ("packing-label", 203, "29"),
            ("side-bound", 220, "14"),
        ):
            label = card.find(f'svg:text[@data-feature="{feature}"]', SVG)
            assert label is not None
            assert Decimal(label.attrib["y"]) == position.top + baseline, n
            assert label.attrib["font-size"] == font_size, n


def test_poster_complete_rows_share_a_right_edge_and_leave_room_for_left_information() -> None:
    canvas = known_best_builder.resolved_composites()[1]
    resolve = known_best_builder._poster_grid_transitions  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    transitions = {transition.row: transition for transition in resolve(canvas)}
    positions = [
        canvas.card_position(n, transitions[canvas.spec.card_position(n)[0] + 1])
        for n in canvas.spec.numbers
    ]
    assert {position.physical_row for position in positions} == set(range(18))
    for position in positions:
        assert position.physical_row == position.row
        assert position.top == 120 + 287 * position.row
    assert (
        min(position.left for position in positions),
        min(position.top for position in positions),
        max(position.left + 216 for position in positions),
        max(position.top + 242 for position in positions),
    ) == (180, 120, 7377, 5241)
    for n, position in zip(canvas.spec.numbers, positions, strict=True):
        transition = transitions[position.row + 1]
        gap = 79 if n in transition.grid.numbers and not transition.non_grid.empty else 0
        # Independent complete-row calculation: right-align the whole row before
        # inserting the retained prefix/grid separator, rather than either segment alone.
        row_left = 7497 - 120 - 216 - 203 * (2 * transition.row - 2)
        if transition.has_irregular_prefix:
            row_left -= 79
        assert position.left == row_left + 203 * position.column + gap
        assert position.left + 216 <= canvas.width - 120
        assert position.top + 242 <= canvas.height - 120
    for row, top, prefix_left, first_grid_left in (
        (17, 4712, 586, 4116),
        # 308 left the grid on 11 October 2026 (think-fvz4), so row 18's grid starts at 309.
        (18, 4999, 180, 4116),
    ):
        transition = transitions[row]
        non_grid, grid = canvas.segment_lines(transition)
        assert (non_grid.kind, grid.kind) == ("non-grid", "grid")
        assert non_grid.numbers == transition.non_grid
        assert grid.numbers == transition.grid
        assert (non_grid.top, grid.top, non_grid.left, grid.left) == (
            top,
            top,
            prefix_left,
            first_grid_left,
        )
        assert grid.physical_row == non_grid.physical_row == row - 1
    assert {
        canvas.card_position(transition.last_n, transition).left + 24 + 158
        for transition in transitions.values()
    } == {7343}
    assert canvas.information_left == canvas.card_left(290, transitions[18]) + 24 == 204
    assert canvas.information_right == 2804
    assert canvas.width - 7377 == 120
    assert canvas.height - 5241 == 120
    assert canvas.grid_top == 120
    assert known_best_builder.POSTER_INFORMATION_TOP == 120
    primary = known_best_builder.PRIMARY_COMPOSITE
    assert (primary.width, primary.height, primary.row_pitch) == (2150, 3356, 287)
    assert primary.card_left(1) == 60
    assert primary.grid_top == 174
    assert Decimal("1.39") <= Decimal(canvas.width) / canvas.height <= Decimal("1.40")


def test_poster_grid_transition_gap_uses_the_retained_group_and_preserves_card_scale() -> None:
    canvas = known_best_builder.resolved_composites()[1]
    resolve = known_best_builder._poster_grid_transitions  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    transitions = resolve(canvas)
    by_row = {transition.row: transition for transition in transitions}
    assert canvas.card_left(211, by_row[15]) == 4240
    assert canvas.card_left(212, by_row[15]) == 4522
    assert canvas.card_left(213, by_row[15]) - canvas.card_left(212, by_row[15]) == 203
    assert [canvas.card_left(n, by_row[2]) for n in (2, 3, 4)] == [6755, 6958, 7161]
    assert (
        known_best_builder.POSTER_GRID_GAP == known_best_builder.SUMMARY_PACKING_SIZE / 2 == 79
    )
    root = ET.Element("svg")
    append_card = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for case in known_best_builder.retained_cases((5, 6, 7)):
        append_card(
            root,
            case,
            spec=RenderSpec(overlays=frozenset()),
            canvas=canvas,
            grid_transition=by_row[3],
        )
    cards = root.findall("svg:g[@data-feature='packing-card']", SVG)
    outlines = [card.find("svg:rect[@data-feature='container-outline']", SVG) for card in cards]
    assert all(outline is not None for outline in outlines)
    assert [Decimal(outline.attrib["x"]) for outline in outlines if outline is not None] == [
        6294,
        6576,
        6779,
    ]
    for outline in outlines:
        assert outline is not None
        assert (outline.attrib["width"], outline.attrib["height"], outline.attrib["y"]) == (
            "158",
            "158",
            "706",
        )
    labels = [card.find("svg:text[@data-feature='packing-label']", SVG) for card in cards]
    assert len(labels) == 3
    for label in labels:
        assert label is not None
        assert label.attrib["font-size"] == "29"


def test_row_comparison_keeps_bottom_left_anchor_and_original_square_geometry() -> None:
    canvas = known_best_builder.resolved_composites()[1]
    append = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for case in known_best_builder.retained_cases((5, 6, 7, 8, 9, 11)):
        original, comparison = ET.Element("svg"), ET.Element("svg")
        spec = RenderSpec(overlays=frozenset())
        append(original, case, spec=spec, canvas=canvas)
        append(comparison, case, spec=spec, canvas=canvas, row_sizing=True)
        fixed = original[0].find("svg:rect[@data-feature='container-outline']", SVG)
        scaled = comparison[0].find("svg:rect[@data-feature='container-outline']", SVG)
        assert fixed is not None
        assert scaled is not None
        x, y, size = (Decimal(fixed.attrib[key]) for key in ("x", "y", "width"))
        draw_x, draw_y, draw_size = (Decimal(scaled.attrib[key]) for key in ("x", "y", "width"))
        assert draw_x == x
        assert draw_y + draw_size == pytest.approx(y + size, abs=Decimal("0.000001"))
        side = known_best_builder.frame_from_witness(case.witness).container_side.projected
        row = canvas.spec.card_position(case.frontier.n)[0] + 1
        ratio = side / row
        assert draw_size == pytest.approx(size * ratio, abs=Decimal("0.000001"))
        reference = comparison[0].find("svg:rect[@data-feature='row-reference-frame']", SVG)
        if ratio == 1:
            assert reference is None
        else:
            assert reference is not None
            assert {key: reference.attrib[key] for key in ("x", "y", "width", "height")} == {
                key: fixed.attrib[key] for key in ("x", "y", "width", "height")
            }
            assert reference.attrib["stroke-width"] == scaled.attrib["stroke-width"]
            assert list(comparison[0]).index(reference) < list(comparison[0]).index(scaled)
        before = known_best_builder.summary_square_polygons(original)
        after = known_best_builder.summary_square_polygons(comparison)
        assert len(before) == len(after) == case.frontier.n
        for old, new in zip(before, after, strict=True):
            assert old.attrib["fill"] == new.attrib["fill"]
            old_points = [
                tuple(map(Decimal, pair.split(","))) for pair in old.attrib["points"].split()
            ]
            new_points = [
                tuple(map(Decimal, pair.split(","))) for pair in new.attrib["points"].split()
            ]
            for (px, py), (qx, qy) in zip(old_points, new_points, strict=True):
                assert qx == pytest.approx(x + (px - x) * ratio, abs=Decimal("0.001"))
                assert qy == pytest.approx(
                    y + size + (py - y - size) * ratio, abs=Decimal("0.001")
                )
        old_labels = original[0].findall("svg:text", SVG)
        new_labels = comparison[0].findall("svg:text", SVG)
        assert [ET.tostring(node) for node in old_labels] == [
            ET.tostring(node) for node in new_labels
        ]


def test_poster_grid_markers_fit_the_separator_or_the_all_grid_margin() -> None:
    canvas = known_best_builder.resolved_composites()[1]
    resolve = known_best_builder._poster_grid_transitions  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append = known_best_builder._append_grid_transition_marker  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    root = ET.Element("svg")
    transitions = resolve(canvas)
    for transition in transitions:
        append(root, transition, canvas=canvas)
    markers = root.findall("svg:g[@data-feature='grid-transition']", SVG)
    assert len(markers) == 18
    assert [int(marker.attrib["data-first-grid-n"]) for marker in markers] == [
        transition.first_grid_n for transition in transitions
    ]
    atlas_print_font.register_print_fonts()
    atlas_print_font.verify_cairo_face()
    context = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None))
    options = cairo.FontOptions()
    options.set_hint_metrics(cairo.HINT_METRICS_OFF)
    context.set_font_options(options)
    context.select_font_face(
        atlas_print_font.FAMILY, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD
    )
    context.set_font_size(15)
    for marker, transition in zip(markers, transitions, strict=True):
        assert "data-n" not in marker.attrib
        has_inline_gap = transition.has_irregular_prefix
        assert Decimal(marker.attrib["data-extra-gap"]) == (79 if has_inline_gap else 0)
        position = canvas.card_position(transition.first_grid_n, transition)
        drawing_left, drawing_top = position.left + 24, position.top + 12
        assert int(marker.attrib["data-physical-row"]) == position.physical_row
        assert marker.attrib["data-gap-axis"] == ("horizontal" if has_inline_gap else "none")
        labels = marker.findall("svg:text", SVG)
        assert [label.text for label in labels] == [
            f"{transition.row}\u00d7{transition.row} GRID"
        ]
        assert [Decimal(label.attrib["y"]) for label in labels] == [0]
        assert marker.attrib["data-grid-side"] == str(transition.row)
        assert marker.attrib["aria-label"].endswith(f"n={transition.first_grid_n}")
        assert marker.attrib["aria-label"].startswith(
            f"{transition.row}\u00d7{transition.row} grid "
        )
        assert marker.attrib["data-rotation"] == "-90"
        match = re.fullmatch(
            r"translate\(([-\d.]+) ([-\d.]+)\) rotate\(-90\)", marker.attrib["transform"]
        )
        assert match is not None
        center_x, center_y = map(float, match.groups())
        actual = []
        for node in labels:
            assert node.attrib["font-size"] == "15"
            assert node.attrib["font-family"] == atlas_print_font.FAMILY
            assert node.attrib["text-anchor"] == "start"
            x, y = float(node.attrib["x"]), float(node.attrib["y"])
            left, top, width, height, _advance, _dy = context.text_extents(node.text or "")
            actual.append(
                (
                    center_x + y + top,
                    center_y - x - left - width,
                    center_x + y + top + height,
                    center_y - x - left,
                )
            )
        bounds = (
            min(box[0] for box in actual),
            min(box[1] for box in actual),
            max(box[2] for box in actual),
            max(box[3] for box in actual),
        )
        recorded = tuple(
            float(marker.attrib[f"data-{edge}"]) for edge in ("left", "top", "right", "bottom")
        )
        assert bounds == pytest.approx(recorded, abs=1.0)
        assert max(120, position.left - (79 if has_inline_gap else 60)) <= bounds[0]
        assert bounds[2] < drawing_left
        assert Decimal(marker.attrib["data-drawing-clearance"]) == Decimal("39.465")
        assert float(drawing_left) - 0.575 - bounds[2] == pytest.approx(39.465, abs=1.0)
        assert drawing_top <= bounds[1] < bounds[3] <= drawing_top + 158
        assert (bounds[1] + bounds[3]) / 2 == pytest.approx(float(drawing_top + 79), abs=1.0)
    assert resolve(known_best_builder.PRIMARY_COMPOSITE) == ()


@pytest.mark.parametrize("index", [0, 1])
def test_print_cards_color_recent_numbers_and_keep_independent_accents(index: int) -> None:
    canvas = known_best_builder.resolved_composites()[index]
    root = ET.Element("svg")
    append = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    flags = {
        9: RecentContributions(upper=False, lower=False, optimal=False),
        11: RecentContributions(upper=False, lower=True, optimal=True),
        26: RecentContributions(upper=True, lower=True, optimal=False),
    }
    for case in known_best_builder.retained_cases(tuple(flags)):
        append(
            root,
            case,
            spec=RenderSpec(overlays=frozenset()),
            canvas=canvas,
            recent=flags[case.frontier.n],
        )
    assert not root.findall(".//svg:polygon[@data-feature='legend-star']", SVG)
    cards = {int(card.attrib["data-n"]): card for card in root}
    for card in cards.values():
        number = card.find("svg:text[@data-feature='packing-label']", SVG)
        assert number is not None
        assert number.attrib["fill"] == known_best_builder.LABEL_MUTED_COLOR
    optimal = cards[11].find("svg:rect[@data-evidence='proved optimal']", SVG)
    assert optimal is not None
    assert optimal.attrib["fill"] != FIRST_PARTY_ACCENT_COLOR
    for card in cards.values():
        label = card.find("svg:text[@data-feature='packing-label']", SVG)
        assert label is not None
        assert label.attrib["fill"] == known_best_builder.LABEL_MUTED_COLOR
    for feature in ("side-bound", "lower-bound"):
        line = cards[26].find(f"svg:text[@data-feature='{feature}']", SVG)
        assert line is not None
        assert (
            len([span for span in line if span.attrib.get("fill") == FIRST_PARTY_ACCENT_COLOR])
            == 1
        )
    legend = ET.Element("svg")
    add_legend = known_best_builder._append_summary_legend  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    add_legend(legend, spec=RenderSpec(overlays=frozenset()), canvas=canvas)
    assert not legend.findall(".//svg:polygon[@data-feature='legend-star']", SVG)
    recent = [
        node
        for node in legend.findall(".//svg:text[@data-feature='legend-label']", SVG)
        if (node.text or "").startswith("recent result")
    ]
    assert len(recent) == 1
    assert recent[0].attrib["fill"] == known_best_builder.SUMMARY_SMALL_FILL


def test_print_arrangements_share_measured_outline_and_annotation_clearances() -> None:
    append = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    gaps = []
    for canvas in known_best_builder.resolved_composites():
        next_n = 17 if canvas.information_in_corner else 22
        root = ET.Element("svg")
        for case in known_best_builder.retained_cases((12, 13, next_n)):
            append(root, case, spec=RenderSpec(overlays=frozenset()), canvas=canvas)
        cards = [
            root.find(f"svg:g[@data-feature='packing-card'][@data-n='{n}']", SVG)
            for n in (12, 13, next_n)
        ]
        assert all(card is not None for card in cards)
        outlines = [
            card.find("svg:rect[@data-feature='container-outline']", SVG)
            for card in cards
            if card is not None
        ]
        assert all(outline is not None for outline in outlines)
        first, adjacent, below = [outline for outline in outlines if outline is not None]
        stroke = Decimal(first.attrib["stroke-width"])
        horizontal = (
            Decimal(adjacent.attrib["x"])
            - Decimal(first.attrib["x"])
            - Decimal(first.attrib["width"])
            - stroke
        )
        card = cards[0]
        assert card is not None
        bottom = max(_print_text_ink_bounds(node)[1] for node in card.findall("svg:text", SVG))
        next_outline = Decimal(below.attrib["y"]) - stroke / 2
        gaps.append((float(horizontal), float(next_outline) - bottom))
        assert float(horizontal) / 54.85 == pytest.approx(0.8, abs=0.005)
        assert (float(next_outline) - bottom) / 78.5197265625 == pytest.approx(0.75, abs=0.005)
    assert gaps[0] == pytest.approx(gaps[1])


def test_triangle_bound_captions_round_safely_and_clear_every_degree() -> None:
    format_caption = known_best_builder._composite_bound_display  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    text_width = known_best_builder._text_width  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    entries = _figure_entries()
    before = copy.deepcopy(entries)
    canvas = known_best_builder.resolved_composites()[1]
    assert format_caption("s(11) = 3.877084", canvas, degree=2) == "s(11) = 3.87708"
    assert format_caption("s(211) ≤ 14.997961", canvas) == "s(211) ≤ 14.99797"
    assert format_caption("s(211) ≥ 14.544571", canvas) == "s(211) ≥ 14.54457"
    assert format_caption("s(146) ≤ 12.600908", canvas, degree=16) == "s(146) ≤ 12.6010"
    for entry in entries.values():
        degree = entry["exactness"]["degree"]
        for field in ("side", "lower"):
            if field == "lower" and not entry[field]["shown"]:
                continue
            original = entry[field]["display"]
            caption = format_caption(
                original, canvas, degree=degree if field == "side" else None
            )
            assert (
                format_caption(original, known_best_builder.PRIMARY_COMPOSITE, degree=degree)
                == original
            )
            value = Decimal(caption.rsplit(" ", 1)[1])
            stored = Decimal(original.rsplit(" ", 1)[1])
            decimals = len(caption.partition(".")[2]) if "." in caption else 0
            assert decimals <= 5
            if " ≤ " in caption:
                assert value >= stored
            elif " ≥ " in caption:
                assert value <= stored
            else:
                assert abs(value - stored) <= Decimal(1).scaleb(-decimals) / 2
            if field == "side" and degree is not None and degree >= 2:
                extent = (
                    text_width(caption, "14")
                    + Decimal(14) * known_best_builder.SUMMARY_ITALIC_KERN
                    + text_width(f"deg {degree}", "14")
                )
                assert extent + 5 <= 158, entry["n"]
    assert entries == before


def test_triangle_fast_label_check_requires_the_compact_caption() -> None:
    canvas = known_best_builder.resolved_composites()[1]
    format_caption = known_best_builder._composite_bound_display  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    check = known_best_builder._composite_label_problems  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    root = ET.Element(f"{{{SVG['svg']}}}svg")
    for n, entry in _figure_entries().items():
        card = ET.SubElement(
            root, f"{{{SVG['svg']}}}g", {"data-feature": "packing-card", "data-n": str(n)}
        )
        labels = {
            "packing-label": str(n),
            "side-bound": format_caption(
                entry["side"]["display"], canvas, degree=entry["exactness"]["degree"]
            ),
        }
        if entry["lower"]["shown"]:
            labels["lower-bound"] = format_caption(entry["lower"]["display"], canvas)
        for feature, label in labels.items():
            ET.SubElement(card, f"{{{SVG['svg']}}}text", {"data-feature": feature}).text = label
    assert check(canvas, root) == []
    upper = root.find("svg:g[@data-n='211']/svg:text[@data-feature='side-bound']", SVG)
    assert upper is not None
    upper.text = "s(211) ≤ 14.997961"
    assert check(canvas, root) == [
        (
            "atlas/known-best/known-best-1-324.svg n=211 side-bound is "
            "('s(211) ≤ 14.997961',); expected ('s(211) ≤ 14.99327',)"
        )
    ]


def test_triangle_crop_resolves_complete_records_and_row_major_skips_grid_preflight(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    resolve = known_best_builder._poster_grid_transitions  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    crop = known_best_builder.CompositeCanvas(
        CompositeSpec(
            1,
            5,
            5,
            "triangle-crop",
            placement=known_best_builder.CompositePlacement.square_bound_triangle,
        )
    )
    assert [transition.first_grid_n for transition in resolve(crop)] == [1, 2, 6]
    selected = crop.with_transitions(known_best_builder.resolved_composites()[1].transitions)
    assert [transition.row for transition in selected.transitions] == [1, 2, 3]
    assert selected.physical_rows == 3
    assert [
        (line.kind, list(line.numbers.numbers))
        for line in selected.segment_lines(resolve(crop)[-1])
    ] == [("non-grid", [5])]
    prefix_crop = known_best_builder.CompositeCanvas(
        CompositeSpec(
            1,
            211,
            29,
            "prefix-crop",
            placement=known_best_builder.CompositePlacement.square_bound_triangle,
        )
    )
    prefix_crop = prefix_crop.with_transitions(resolve(prefix_crop))
    assert prefix_crop.physical_rows == 15
    assert prefix_crop.height == 4500
    assert [
        (line.kind, line.numbers.count)
        for line in prefix_crop.segment_lines(prefix_crop.transitions[-1])
    ] == [("non-grid", 15)]
    split_crop = known_best_builder.CompositeCanvas(
        CompositeSpec(
            1,
            212,
            29,
            "split-crop",
            placement=known_best_builder.CompositePlacement.square_bound_triangle,
        )
    )
    split_crop = split_crop.with_transitions(resolve(split_crop))
    assert split_crop.physical_rows == 15
    assert split_crop.height == 4500
    non_grid, grid = split_crop.segment_lines(split_crop.transitions[-1])
    assert grid.numbers.count == 1
    assert grid.top == non_grid.top
    for last_n, physical_rows, expected_height in ((273, 17, 5074), (274, 17, 5074)):
        wrapped_crop = known_best_builder.CompositeCanvas(
            CompositeSpec(
                1,
                last_n,
                33,
                "wrapped-crop",
                placement=known_best_builder.CompositePlacement.square_bound_triangle,
            )
        )
        wrapped_crop = wrapped_crop.with_transitions(resolve(wrapped_crop))
        assert wrapped_crop.physical_rows == physical_rows
        assert wrapped_crop.height == expected_height
        selected_lines = wrapped_crop.segment_lines(wrapped_crop.transitions[-1])
        if last_n == 273:
            assert [(line.kind, line.numbers.count) for line in selected_lines] == [
                ("non-grid", 17)
            ]
        else:
            non_grid, grid = selected_lines
            assert grid.numbers.count == 1
            assert grid.top == non_grid.top
    monkeypatch.setattr(known_best_builder, "MANIFEST", tmp_path / "absent.json")
    assert resolve(known_best_builder.PRIMARY_COMPOSITE) == ()
    assert (
        known_best_builder.PRIMARY_COMPOSITE.width,
        known_best_builder.PRIMARY_COMPOSITE.height,
    ) == (2150, 3356)


def test_composite_tiles_draw_each_case_s_default_picture_and_credit_it() -> None:
    """Regularization policy, section 12 (the owner, 13 October 2026): a card draws its
    case's regularized view where `devtools.default_drawings` records the view as the
    default picture, and the house witness everywhere else; the card's labels are the
    record's either way.

    Each retained composite is held to itself always: the cards it marks as drawn from a
    regularized view (`data-source-id` ending in `-regularized`) are the cases its
    regularization block lists in structured metadata. The printed text is the approved
    two-line credit; full generator attribution remains in SVG metadata. It is held to
    the current record only while it shows the pinned data, or
    when trailing is off: a composite that trails the pin may show defaults the record
    has since changed (`sqpack.release`, rule 5), as its sibling tests allow and
    `--check-composites` lists (review A1 of #591)."""
    from devtools.default_drawings import regularized_defaults  # noqa: PLC0415

    for canvas in known_best_builder.resolved_composites():
        svg_text = canvas.svg_path.read_text(encoding="utf-8")
        root = ET.fromstring(svg_text)
        cards = {
            int(card.attrib["data-n"]): card
            for card in root.iter(f"{{{SVG['svg']}}}g")
            if card.attrib.get("data-feature") == "packing-card"
        }
        assert list(cards) == list(canvas.spec.numbers)
        marked = [
            n
            for n, card in cards.items()
            if card.attrib["data-source-id"].endswith("-regularized")
        ]
        assert marked, canvas.spec.stem
        for card in cards.values():
            label = card.find("svg:text[@data-feature='packing-label']", SVG)
            assert label is not None
            assert label.attrib["fill"] == known_best_builder.LABEL_MUTED_COLOR
        block = root.find("svg:g/svg:g[@data-feature='regularization-credits']", SVG)
        if not canvas.information_in_corner:
            # The minimal 1..100 diagram drops long explanation and credit paragraphs.
            assert block is None, canvas.spec.stem
        else:
            assert block is not None, canvas.spec.stem
            assert json.loads(block.attrib["data-regularized-cases"]) == marked
            feature = "svg:text[@data-feature='regularization-credit-line']"
            printed = " ".join("".join(node.itertext()) for node in block.findall(feature, SVG))
            assert printed == known_best_builder.POSTER_REGULARIZATION_CREDIT
            assert printed.count("Squares Project") == 1
            assert "Daniel\u2019s regularizer" in printed
            assert "regularized" in printed
        # The owner, 14 October 2026: people are named by surname, as in every other print
        # credit; the only full name in the information block is the diagram's credit.
        information = root.find("svg:g[@data-feature='poster-information']", SVG)
        assert information is not None
        text = " ".join(
            "".join(node.itertext()) for node in information.iter(f"{{{SVG['svg']}}}text")
        )
        full_names = known_best_builder._full_names()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        assert [full for full, _name in full_names if full in text] == ["Joshua Levy"]
        assert text.count("Joshua Levy") == text.count(known_best_builder.POSTER_DIAGRAM_CREDIT)
        description = root.find("svg:desc", SVG)
        assert description is not None
        assert known_best_builder.POSTER_REGULARIZATION_PROSE in (description.text or "")
        identity = known_best_builder.retained_identity(svg_text)
        if identity.current or not COMPOSITES_MAY_TRAIL:
            defaults = regularized_defaults()
            assert marked == [n for n in canvas.spec.numbers if n in defaults], canvas.spec.stem
            if canvas.information_in_corner:
                sentences = known_best_builder.regularization_sentences(
                    tuple(marked), canvas.spec.count
                )
                assert block is not None
                feature = "svg:text[@data-feature='regularization-credit-line']"
                printed = " ".join(
                    "".join(node.itertext()) for node in block.findall(feature, SVG)
                )
                assert printed == " ".join(" ".join(atoms) for atoms in sentences)


type ExactPoint = tuple[tuple[Fraction, ...], tuple[Fraction, ...]]


def _exact_value(value: ScalarSource) -> tuple[Fraction, ...]:
    """A frame coordinate's exact value, parsed back from the scalar's source: a rational
    or a decimal as itself, a number-field element as its power-basis coefficients."""
    match value.kind:
        case ScalarKind.RATIONAL:
            return (Fraction(value.exact_source or value.source),)
        case ScalarKind.DECIMAL:
            return (Fraction(Decimal(value.source)),)
        case ScalarKind.EXACT:
            return tuple(Fraction(c) for c in json.loads(value.source)["coefficients"])
        case _:
            raise AssertionError(f"a witness frame has no {value.kind} scalars")


def _exact_corners(frame: PackingFrame) -> list[list[ExactPoint]]:
    return [
        [(_exact_value(point.x), _exact_value(point.y)) for point in square.corners]
        for square in frame.squares
    ]


def _mapped_corners(frame: PackingFrame, pose: Any) -> list[list[ExactPoint]]:
    """The reference map: each square's exact corners turned by `pose` with
    `orient_polygon` over `Fraction`s, which reverses a mirrored square's corners. A
    number-field element is mapped coefficient by coefficient, since `side - v` is
    linear in the power basis."""
    from devtools.flip_regularization import orient_polygon  # noqa: PLC0415

    side = _exact_value(frame.container_side)
    mapped: list[list[ExactPoint]] = []
    for corners in _exact_corners(frame):
        by_coefficient = [
            orient_polygon(pose, [(x[index], y[index]) for x, y in corners], side[index])
            for index in range(len(side))
        ]
        mapped.append(
            [
                (
                    tuple(points[corner][0] for points in by_coefficient),
                    tuple(points[corner][1] for points in by_coefficient),
                )
                for corner in range(len(corners))
            ]
        )
    return mapped


def test_a_pose_maps_each_kind_of_witness_exactly_as_its_frame_is_built() -> None:
    """Flip regularization (regularization policy, section 13) turns a composite card's
    picture as its frame is built: `frame_from_witness(pose=)` maps the exact corners in
    their own arithmetic before any scalar is made, rather than mapping a finished frame.
    For a witness of each kind, under each of the eight poses, every corner is exactly
    the identity frame's corner under the reference map (`_mapped_corners`), read back
    from the scalars' sources: rational corners (n = 3 and 62), rational centres and bases
    (n = 68), decimal centres and angles (n = 5 and 11), the same decimals given as
    corners, the number field (n = 51), and a regularized view, which `regularized_frame`
    turns while its source frame gives only the tier and check. The side, square ids,
    labels and order and every other field are the identity frame's, and `IDENTITY` is
    the default."""
    from devtools.flip_regularization import IDENTITY, POSES  # noqa: PLC0415
    from devtools.render_regularized_atlas import regularized_frame  # noqa: PLC0415

    witnesses = {
        case.frontier.n: case.witness
        for case in known_best_builder.retained_cases((3, 5, 11, 51, 62, 68))
    }
    kinds = {
        n: (witness["scalar"]["kind"], witness["representation"])
        for n, witness in witnesses.items()
    }
    assert kinds == {
        3: ("rational", "corners"),
        5: ("decimal", "center-angle"),
        11: ("decimal", "center-angle"),
        51: ("algebraic-number-field", "center-basis"),
        62: ("rational", "corners"),
        # 68, not 70: the adoption of 23 October 2026 took 70 to PR #574's algebraic
        # certificate (T-174, think-ot5c), a kind n = 51 already covers.
        68: ("rational", "center-basis"),
    }
    # The decimal corners branch, which no retained witness takes: n = 11's projection
    # given as corners, one coordinate spelled with a trailing zero.
    projection = known_best_builder.frame_from_witness(witnesses[11])
    corners = [
        [[point.x.source, point.y.source] for point in square.corners]
        for square in projection.squares
    ]
    corners[0][0][0] += "0"
    decimal_corners = {
        **witnesses[11],
        "representation": "corners",
        "squares": [{"corners": square} for square in corners],
    }
    builders: dict[str, Any] = {
        f"n = {n}": partial(known_best_builder.frame_from_witness, witness)
        for n, witness in witnesses.items()
    }
    builders["n = 11 as decimal corners"] = partial(
        known_best_builder.frame_from_witness, decimal_corners
    )
    view = min(known_best_builder._regularized_tiles())  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    entry = known_best_builder._regularized_tiles()[view]  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    builders[f"n = {view}'s regularized view"] = partial(regularized_frame, entry)

    for name, build in builders.items():
        identity = build()
        assert build(pose=IDENTITY) == identity, name
        kind = identity.container_side.kind
        for pose in POSES:
            frame = build(pose=pose)
            assert _exact_corners(frame) == _mapped_corners(identity, pose), (name, pose)
            assert replace(frame, squares=identity.squares) == identity, (name, pose)
            for square, source in zip(frame.squares, identity.squares, strict=True):
                assert replace(square, corners=source.corners) == source, (name, pose)
                assert {point.x.kind for point in square.corners} == {kind}, (name, pose)
                assert {point.y.kind for point in square.corners} == {kind}, (name, pose)
            if kind is ScalarKind.EXACT:
                fields = {
                    json.dumps(json.loads(value.source)["field"], sort_keys=True)
                    for square in frame.squares
                    for point in square.corners
                    for value in (point.x, point.y)
                }
                assert fields == {
                    json.dumps(
                        json.loads(identity.container_side.source)["field"], sort_keys=True
                    )
                }, pose


def test_a_card_draws_its_case_in_its_recorded_flip_regularization(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Regularization policy, section 13 (the owner, 23 October 2026): a composite's card
    draws its case's default picture in the pose its flip regularization record states
    (`flip_regularization.poses`). `tile_frame` applies it, and only for the card, so
    `frame_from_witness` keeps the source's pose for every measure, overlay and rendering
    that reads it. Every square keeps its id, and its colour and
    `data-orientation-radians` are the oriented picture's: a mirror changes a tilted
    square's orientation. Each of the eight poses is set here rather than read, turns
    each square's exact corners as the reference map does (`_mapped_corners`), and moves
    each square's centre on the card exactly as `Pose.point` moves it in the drawing's
    own frame, y up."""
    from devtools import flip_regularization  # noqa: PLC0415
    from devtools.flip_regularization import IDENTITY, POSES, Pose  # noqa: PLC0415
    from sqpack.render.color import assign_square_colors  # noqa: PLC0415

    canvas = known_best_builder.PRIMARY_COMPOSITE
    spec = RenderSpec(overlays=frozenset())
    append = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001

    def card(case: Any, pose: Pose) -> tuple[ET.Element, dict[str, ET.Element]]:
        monkeypatch.setattr(
            flip_regularization, "poses", dict.fromkeys(range(1, 325), pose).copy
        )
        root = ET.Element("svg")
        append(root, case, spec=spec, canvas=canvas)
        squares = {
            node.attrib["data-square"]: node for node in root.iter(f"{{{SVG['svg']}}}polygon")
        }
        outline = root.find(".//svg:rect[@data-feature='container-outline']", SVG)
        assert outline is not None
        return outline, squares

    def centre(outline: ET.Element, square: ET.Element) -> tuple[Decimal, Decimal]:
        x, y, size = (Decimal(outline.attrib[key]) for key in ("x", "y", "width"))
        points = [
            tuple(map(Decimal, pair.split(","))) for pair in square.attrib["points"].split()
        ]
        count = Decimal(len(points))
        return (
            (sum((px for px, _ in points), Decimal(0)) / count - x) / size,
            (y + size - sum((py for _, py in points), Decimal(0)) / count) / size,
        )

    for case in known_best_builder.retained_cases((3, 11)):
        n = case.frontier.n
        witness_frame = known_best_builder.frame_from_witness(case.witness)
        outline, drawn = card(case, IDENTITY)
        source = known_best_builder.tile_frame(case)
        turned_any = False
        for pose in POSES:
            posed_outline, posed = card(case, pose)
            frame = known_best_builder.tile_frame(case)
            assert _exact_corners(frame) == _mapped_corners(source, pose), (n, pose)
            assert known_best_builder.frame_from_witness(case.witness) == witness_frame
            colors = assign_square_colors(frame, spec)
            assert list(posed) == list(drawn)
            for name, square in posed.items():
                color = colors[name.removeprefix(f"n-{n:03d}-")]
                assert square.attrib["fill"] == color.fill
                assert square.attrib["data-orientation-radians"] == str(
                    color.orientation_radians
                )
                turned_any |= (
                    square.attrib["data-orientation-radians"]
                    != drawn[name].attrib["data-orientation-radians"]
                )
                expected = pose.point(*centre(outline, drawn[name]), Decimal(1))
                for got, want in zip(centre(posed_outline, square), expected, strict=True):
                    assert got == pytest.approx(want, abs=Decimal("1e-9")), (pose, name)
        assert turned_any is (n == 11)


def test_a_composite_trailing_the_pin_may_show_defaults_the_record_has_changed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Review A1 of #591: when a regularization pass withdraws a default, as #559 does at
    180, the record moves, the pin moves with it, and the retained posters trail until
    they are redrawn (`sqpack.release`, rule 5). The composite test then holds each poster
    to itself and passes. While a poster still claims the pinned data, the same change
    fails it, as every claim on a current poster must agree with the record."""
    from devtools import default_drawings  # noqa: PLC0415

    canvas = known_best_builder.resolved_composites()[-1]
    svg_text = canvas.svg_path.read_text(encoding="utf-8")
    retained = known_best_builder.retained_identity(svg_text)
    root = ET.fromstring(svg_text)
    marked = {
        int(card.attrib["data-n"]): {}
        for card in root.iter(f"{{{SVG['svg']}}}g")
        if card.attrib.get("data-feature") == "packing-card"
        and card.attrib["data-source-id"].endswith("-regularized")
    }
    block = root.find("svg:g/svg:g[@data-feature='regularization-credits']", SVG)
    assert block is not None
    printed = " ".join(
        "".join(node.itertext())
        for node in block.findall("svg:text[@data-feature='regularization-credit-line']", SVG)
    )
    # Freeze unrelated credit changes so the only failing claim is the withdrawn card.
    monkeypatch.setattr(known_best_builder, "resolved_composites", lambda: (canvas,))
    monkeypatch.setattr(
        known_best_builder, "regularization_sentences", lambda *_a: ((printed,),)
    )
    monkeypatch.setattr(known_best_builder, "DATA_REVISION", retained.data_revision)
    monkeypatch.setattr(default_drawings, "regularized_defaults", lambda *_a, **_k: marked)
    test_composite_tiles_draw_each_case_s_default_picture_and_credit_it()
    withdrawn_n = next(n for n in sorted(marked) if n > 100)
    withdrawn = {n: row for n, row in marked.items() if n != withdrawn_n}
    monkeypatch.setattr(default_drawings, "regularized_defaults", lambda *_a, **_k: withdrawn)
    with pytest.raises(AssertionError, match=re.escape(canvas.spec.stem)):
        test_composite_tiles_draw_each_case_s_default_picture_and_credit_it()
    monkeypatch.setattr(known_best_builder, "DATA_REVISION", "0" * 40)
    test_composite_tiles_draw_each_case_s_default_picture_and_credit_it()


def test_the_regularization_credit_is_compact_and_preserves_full_generator_attribution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from devtools import default_drawings  # noqa: PLC0415

    generator_credits = {
        1: "Regularized by tool A (MIT)",
        2: "Regularized by tool B",
        3: "Regularized by tool A (MIT)",
    }
    monkeypatch.setattr(default_drawings, "credit_line", generator_credits.__getitem__)
    assert [
        " ".join(atoms) for atoms in known_best_builder.regularization_sentences((1, 2, 3), 9)
    ] == [
        (
            "Drawn packings are regularized for cleaner display using Squares Project rules, "
            "based on Daniel\u2019s regularizer"
        )
    ]
    assert known_best_builder.regularization_sentences((), 9) == ()
    found = known_best_builder._regularization_generator_credits((1, 2, 3))  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert found == (
        generator_credits[1],
        generator_credits[2],
    )


def test_poster_enlarges_information_type_without_changing_card_geometry() -> None:
    canvas = known_best_builder.resolved_composites()[1]
    root = ET.Element("svg")
    spec = RenderSpec(overlays=frozenset())
    append_information = known_best_builder._append_composite_information  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append_card = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append_information(
        root,
        spec=spec,
        canvas=canvas,
        identity=known_best_builder.retained_identity(_committed_poster_svg()),
    )
    baseline_sizes = {
        "poster-title": 48,
        "legend-label": 19,
        "explainer": 19,
        "problem-explainer": 19,
        "credit": 19,
        "release-stamp": 19,
        "packing-credit-line": 19,
        "lower-bound-credit-line": 19,
        "optimality-credit-line": 19,
        "regularization-credit-line": 19,
    }
    block = root.find("svg:g[@data-feature='poster-information']", SVG)
    assert block is not None
    assert block.find("svg:text[@data-feature='release']", SVG) is None
    assert block.find("svg:g[@data-feature='release-star']", SVG) is None
    assert "Including new results" not in "".join(block.itertext())
    assert block.find("svg:text[@data-feature='poster-details']", SVG) is None
    assert block.find("svg:text[@data-feature='grid-explainer']", SVG) is None
    assert "GRID marks the first regular grid packing" not in "".join(block.itertext())
    assert "52,650 unit squares" not in "".join(block.itertext())
    information_text = list(block.iter(f"{{{SVG['svg']}}}text"))
    assert baseline_sizes.keys() <= {
        node.attrib.get("data-feature") for node in information_text
    }
    body_features = {
        "legend-label",
        "packing-credit-line",
        "lower-bound-credit-line",
        "optimality-credit-line",
        "regularization-credit-line",
        "credit",
        "release-stamp",
        "citations",
        "repository",
        "website",
    }
    body_lines = [
        node for node in information_text if node.attrib.get("data-feature") in body_features
    ]
    regularization = known_best_builder._regularization_lines(canvas)  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert regularization
    packing_line_count = len(known_best_builder._print_credit_lines())  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    # 8 legend labels + 2 diagram/stamp + 3 project/repo/website = 13 fixed body lines
    assert len(body_lines) == 13 + packing_line_count + len(regularization) + sum(
        len(lines)
        for lines in known_best_builder._print_attribution_lines()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    )
    assert {
        (node.attrib["font-family"], node.attrib["font-size"], node.attrib["font-weight"])
        for node in body_lines
    } == {(known_best_builder.POSTER_BODY_FONT, "48", "700")}
    _assert_print_body_ink(body_lines)
    marks = [
        node
        for node in information_text
        if node not in body_lines
        and node.attrib.get("data-feature")
        not in {"poster-title", "explainer", "problem-explainer"}
    ]
    assert marks
    assert all(
        node.attrib["font-family"] == known_best_builder.POSTER_BODY_FONT for node in marks
    )
    assert all(node.attrib["font-weight"] == "700" for node in marks)
    for node in information_text:
        feature = node.attrib.get("data-feature", "")
        size = Decimal(node.attrib["font-size"])
        if feature in {"citations", "repository", "website"}:
            assert size == 48
            assert node.attrib["font-weight"] == "700"
            assert node.attrib["font-family"] == known_best_builder.POSTER_BODY_FONT
        elif feature == "poster-title":
            assert size == baseline_sizes[feature] * 3
        elif feature in {"explainer", "problem-explainer"}:
            assert size == Decimal(known_best_builder.POSTER_PROBLEM_SIZE) == 66
        elif feature in baseline_sizes:
            assert size == 48
            assert size >= baseline_sizes[feature] * 2
        elif "data-swatch-label" in node.attrib:
            assert size == Decimal(body_lines[0].attrib["font-size"]) * Decimal("0.6")
        else:
            assert Decimal(29) < size < Decimal(38)
    problem = [
        block.find(f"svg:text[@data-feature='{feature}']", SVG)
        for feature in ("explainer", "problem-explainer")
    ]
    assert all(node is not None for node in problem)
    problem_baselines = [Decimal(node.attrib["y"]) for node in problem if node is not None]
    assert (problem_baselines[1] - problem_baselines[0]) / 66 == Decimal("1.50")
    columns = block.findall("svg:g/svg:g[@data-feature='legend-column']", SVG)
    for column in columns:
        nodes = column.findall("svg:text[@data-feature='legend-label']", SVG)
        assert len(nodes) == 4
        assert all(
            (Decimal(b.attrib["y"]) - Decimal(a.attrib["y"])) / 48 == Decimal("1.50")
            for a, b in pairwise(nodes)
        )
    credit_nodes = block.findall("svg:g/svg:text[@data-feature='packing-credit-line']", SVG)
    assert len(credit_nodes) == 4
    assert all(
        (Decimal(b.attrib["y"]) - Decimal(a.attrib["y"])) / 48 == Decimal("1.50")
        for a, b in pairwise(credit_nodes)
    )
    closing = list(block)[-5:]
    assert (Decimal(closing[1].attrib["y"]) - Decimal(closing[0].attrib["y"])) / 48 == Decimal(
        "1.50"
    )
    assert (Decimal(closing[3].attrib["y"]) - Decimal(closing[2].attrib["y"])) / 48 == Decimal(
        "1.50"
    )
    assert (Decimal(closing[4].attrib["y"]) - Decimal(closing[3].attrib["y"])) / 48 == Decimal(
        "1.50"
    )
    assert _print_text_ink_bounds(closing[2])[0] - _print_text_ink_bounds(closing[1])[
        1
    ] == pytest.approx(144, abs=1)
    assert (canvas.width, canvas.height) == (7497, 5361)
    assert (canvas.grid_top, canvas.grid_bottom) == (120, 5286)
    for case in known_best_builder.retained_cases((11, 12)):
        append_card(root, case, spec=spec, canvas=canvas)
        card = root.find(
            f"svg:g[@data-feature='packing-card'][@data-n='{case.frontier.n}']", SVG
        )
        assert card is not None
        outline = card.find("svg:rect[@data-feature='container-outline']", SVG)
        assert outline is not None
        assert (outline.attrib["x"], outline.attrib["y"]) == (
            str(6091 if case.frontier.n == 11 else 6373),
            "993",
        )
        assert (outline.attrib["width"], outline.attrib["height"]) == ("158", "158")
        for node in card.iter(f"{{{SVG['svg']}}}text"):
            feature = node.attrib.get("data-feature", "")
            expected_size = "29" if feature == "packing-label" else "14" if feature else "15"
            assert node.attrib["font-size"] == expected_size
        for badge in card.findall("svg:rect[@data-feature='evidence-badge']", SVG):
            assert (badge.attrib["width"], badge.attrib["height"]) == ("19", "19")


def test_poster_math_variables_are_italic_above_its_legend_and_degree_precedes_recent() -> None:
    root = ET.Element(f"{{{SVG['svg']}}}svg", {"width": "7497", "height": "5361"})
    append = known_best_builder._append_composite_information  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append(
        root,
        spec=RenderSpec(overlays=frozenset()),
        canvas=known_best_builder.resolved_composites()[1],
        identity=known_best_builder.retained_identity(_committed_poster_svg()),
    )
    block = root.find("svg:g[@data-feature='poster-information']", SVG)
    assert block is not None
    first = block.find("svg:text[@data-feature='explainer']", SVG)
    assert first is not None
    assert block.find("svg:text[@data-feature='degree-explainer']", SVG) is None
    column = block.find("svg:g/svg:g[@data-column='right']", SVG)
    assert column is not None
    second = column.findall("svg:text[@data-feature='legend-label']", SVG)[-2]
    continuation = block.find("svg:text[@data-feature='problem-explainer']", SVG)
    assert continuation is not None
    assert " ".join("".join(line.itertext()) for line in (first, continuation)) == (
        "The square packing problem asks for the side s(n) of the smallest square that can "
        "hold n unit squares, where the squares are free to rotate but cannot overlap"
    )
    assert "".join(second.itertext()) == "deg is the algebraic degree of that side length"
    spans = [*first, *continuation]
    assert [(span.text, span.attrib.get("font-style", "normal")) for span in spans] == [
        ("The square packing problem asks for the side ", "normal"),
        ("s", "italic"),
        ("(", "normal"),
        ("n", "italic"),
        (") of the smallest square that can", "normal"),
        ("hold ", "normal"),
        ("n", "italic"),
        (" unit squares, where the squares are free to rotate but cannot overlap", "normal"),
    ]
    assert all(
        span.attrib["font-family"] == known_best_builder.POSTER_ITALIC_FONT
        for span in spans
        if span.attrib.get("font-style") == "italic"
    )
    text_width = known_best_builder._text_width  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for line in (first, continuation):
        extent = text_width("".join(line.itertext()), line.attrib["font-size"])
        extent += sum((Decimal(span.attrib.get("dx", "0")) for span in line), Decimal(0))
        assert Decimal(line.attrib["x"]) == 204
        assert Decimal(line.attrib["x"]) + extent <= 2804
    assert second.attrib["text-anchor"] == "start"
    assert second.attrib["font-size"] == "48"
    assert Decimal(second.attrib["x"]) == Decimal(column.attrib["data-left"])
    assert (
        Decimal(second.attrib["y"])
        == known_best_builder.resolved_composites()[1].legend_baseline + 2 * 72
    )
    features = (
        "explainer",
        "problem-explainer",
        "credit",
        "release-stamp",
        "citations",
        "repository",
        "website",
    )
    lines = [block.find(f"svg:text[@data-feature='{feature}']", SVG) for feature in features]
    assert all(line is not None for line in lines)
    baselines = [Decimal(line.attrib["y"]) for line in lines if line is not None]
    canvas = known_best_builder.resolved_composites()[1]
    layout = known_best_builder._information_layout(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        canvas, known_best_builder.retained_identity(_committed_poster_svg())
    )
    assert baselines == [
        *layout.problem_baselines,
        layout.diagram_baseline,
        layout.stamp_baseline,
        layout.project_baseline,
        layout.repository_baseline,
        layout.website_baseline,
    ]
    assert _print_text_ink_bounds(continuation)[1] < float(canvas.legend_baseline - 60)
    assert not any(node.attrib.get("data-evidence") == second.text for node in column)
    line_bounds = [
        (Decimal(line.attrib["y"]), Decimal(line.attrib["font-size"]))
        for line in lines
        if line is not None
    ]
    assert all(
        above + above_size * Decimal("0.3") <= below - below_size
        for (above, above_size), (below, below_size) in pairwise(line_bounds)
    )
    final_line = lines[-1]
    assert final_line is not None
    assert _print_text_ink_bounds(final_line)[1] <= float(layout.bottom) + 1
    _assert_poster_text_clears_cards(block, known_best_builder.resolved_composites()[1])
    atlas_print_font.register_print_fonts()
    pdf = cairosvg.svg2pdf(bytestring=ET.tostring(root))
    assert isinstance(pdf, bytes)
    fonts = re.findall(rb"/FontName\s*/([^\s/>]+)", pdf)
    assert any(b"italic" in font.lower() or b"oblique" in font.lower() for font in fonts)
    assert any(
        b"italic" not in font.lower() and b"oblique" not in font.lower() for font in fonts
    )
    assert {font.split(b"+", 1)[-1] for font in fonts} == {
        b"SquaresAtlasPrint-Bold",
        b"SquaresAtlasPrint-BoldItalic",
    }


def test_poster_packing_credits_name_every_retained_construction_author_and_source() -> None:
    register = build_bound_citations.load_register()
    manifest = json.loads((ATLAS / "manifest.json").read_text())
    expected_names: set[str] = set()
    expected_sources: set[str] = set()
    for entry in manifest["atlas"]["entries"]:
        if entry["source"]["kind"] == "exact-grid":
            continue
        reported = build_bound_citations.load_case(entry["n"])["reported_upper_bound"]
        expected_sources.add(reported["source_key"])
        # The print holds back the names `PRINT_CREDIT_HELD` names for the count until the
        # next infographics cut (think-tj4o); every other reader credits them.
        held = known_best_builder.PRINT_CREDIT_HELD.get(entry["n"], ())
        expected_names.update(
            register.names[name]
            for name in [
                *(reported.get("found_by") or []),
                *(reported.get("improved_by") or []),
            ]
            if name not in held
        )
    root = ET.Element("svg")
    append = known_best_builder._append_composite_information  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append(
        root,
        spec=RenderSpec(overlays=frozenset()),
        canvas=known_best_builder.resolved_composites()[1],
        identity=known_best_builder.retained_identity(_committed_poster_svg()),
    )
    information = root.find("svg:g[@data-feature='poster-information']", SVG)
    assert information is not None
    credit_block = information.find("svg:g[@data-feature='packing-credits']", SVG)
    assert credit_block is not None
    # The house adoption of 11 October 2026 credits Fang, Mishapolk, PingYou Ltd, Ostashev
    # and Barnett and draws no de Winter packing, from eight more sources; that of 12
    # October draws from SQUISH's and Couzo's 11 October releases (think-fvz4), and the
    # pass for issue 528 from Daniil Ostashev's 12 October release, and that for issue 552
    # from Evan Daniel's n = 154 packet (think-cq95). The pass of 15 October draws from
    # ten more, Mishapolk's of 12 and 14 October, Ostashev's of 12 and 13 October, Couzo's
    # of 12 and 13 October and PingYou Ltd's four refinements, and no longer from PingYou's
    # n = 153 and 207 certificates, Evan Daniel's n = 154 packet or Robert Barnett's
    # refinements: six sources more, and no new name. The adoption of 16 October
    # (think-z7wn) draws from Mishapolk's KKT refinements and Couzo's verified bounds of 14
    # October, Evan Daniel's n = 146 packet and Couzo's n = 237 packet, and no longer from
    # Couzo's 12 October certificates, Mishapolk's 14 October records, Ostashev's 12
    # October compositions and records and 13 October merged bands, or PingYou Ltd's
    # n = 146 refinement: two sources fewer, and no new name.
    # T-174's 37-count adoption consolidates ten source keys while retaining every
    # construction credit. T-195 adds one source at n = 29.
    # On 19 October 2026 the #673 correction made Evan Daniel 308's finder, as his
    # source asks; Kevin Fang's two-wedge construction, which no other count credits,
    # is named in that case's credit sentence and leaves this list. On 20 October 2026 the
    # adoption at 227 and 260 (T-196) drew the poster's first de Winter packings, and his
    # name joined it. On 24 October 2026 the adoption at 303 (T-239) drew the poster's first
    # Kristiansen packing, and his name joined it. On 25 October 2026 the adoption at 268 and
    # 303 (T-240) credits Kirill Tymchishin's and Vladislav Lavrentev's Kaggle notebook
    # packings as Francisco Couzo refined them, so both names join it, and Kristiansen's,
    # which held only 303, leaves. On 31 October 2026 the adoption at 232 and 307 (T-256)
    # credits Alex Chilton's and ntumlnoob's Kaggle notebook packings as Francisco Couzo
    # refined them, so both names join it. On 4 November 2026 the adoption at 204 and 299
    # (T-264, T-263) credits Doğa Özden as the improver of Evan Daniel's packings, and the
    # print holds his name back until the next infographics cut (think-tj4o), so no name
    # joins it yet. On 5 November 2026 the adoption at 260 (T-265) credits Kaelan Yim as
    # the improver of Evan Daniel's packing there, and the print holds his name back too.
    # The adoption of issue 914 (T-267 to T-273) draws 175, 204, 268, 293, 303 and 304 on
    # 5 November 2026 and 260 on 6 November 2026 from Evan Daniel's own packings and
    # credits him alone there, so Özden at 204 and Yim at 260 are credited no more, and
    # Lavrentev's and Tymchishin's names, which only 268, 303 and 304 credited, leave it.
    # The pass of 16 November 2026 (think-0y9m) draws 127, 204, 232, 264 and 305 from
    # JoeGun's packings of Tomáš Kodaj's, two new names the print holds back
    # (think-tj4o), and Chilton's name, which only 232 credited, leaves it.
    # The pass of 7 December 2026 (think-kfx0, T-347..T-354) replaces T-174 at 261 with
    # Evan Daniel's own packing (T-351), so Barnett's name, which only 261 credited,
    # leaves it.
    # At v0.8.0 PRINT_CREDIT_HELD is empty and the 1..324 poster draws from the
    # consolidated PosterCredits/v1 registry, resolving Mishapolk -> Polkovskyi via
    # packing/contributors/people/mykhailo-polkovskyi.md.
    # The adoption of 27 December 2026 (think-307l) draws 72 from Ender Bailey's issue 1467
    # packet (T-532), so his name joins it: 34. The adoption of 28 December 2026 (Wave 6
    # PR 4, #1443) draws 304 from Jeoffrey Dewever (Nevska)'s packet (T-575), so Dewever
    # joins it: 35.
    expected_canonical = {
        "Polkovskyi" if name == "Mishapolk" else name for name in expected_names
    }
    assert len(expected_canonical) == 35
    # The adoption of 19 October draws from five more, Evan Daniel's packets at 155, 183
    # (T-220, think-jh4w), 229, 236 and 271, with no new name, and every source it
    # re-housed still holds another count. The adoption of 20 October draws from three
    # more, his packets at 154 and 308 (T-222, T-221) and Francisco Couzo's issue 678
    # packet at 204 (T-223), with no new name: Mishapolk's KKT refinements and PingYou Ltd's
    # PR 574 certificates still hold other counts. The same day's adoption at 227 and 260
    # draws from one more, Joost de Winter's issue 668 packet (T-196), and the catalogue that
    # held both counts still holds others; at 260 Couzo's packet replaces de Winter's on 21
    # October, and de Winter's still holds 227. The adoption of 21 October draws from one
    # more, Evan Daniel's packet at 270 (T-224), with no new name:
    # PingYou Ltd's PR 574 certificates still hold other counts. The adoption of 22 October
    # draws 204, 227, 229 and 260 from one packet, Evan Daniel's regularized lists of 20
    # October (T-225), and no longer from Couzo's issue 678 packet, de Winter's issue 668
    # packet or Daniel's n229 update, which held nothing else: two sources fewer, and no new
    # name, since the credit at 227 keeps de Winter as the packing's finder. The adoption of
    # 23 October draws 105 and 204 from one more, Mykhailo Polkovskyi's issue 719 packet
    # (T-229), with no new name: PingYou Ltd's PR 574 certificates and Daniel's regularized
    # lists still hold other counts, and Polkovskyi's name is already on the poster. The
    # same pass draws 303 from one more, Evan Daniel's issue 728 packet (T-230), with no new
    # name: Mishapolk's KKT refinements still hold other counts. The adoption of the nine
    # algebraic houses the same day (think-ot5c) draws 102, 123, 258, 259, 295 and 302 from
    # one more, Evan Daniel's issue 639 packet (T-193), and 70, 153 and 207 from PingYou
    # Ltd's PR 574 certificates, already on the poster. It no longer draws from Mishapolk's
    # 12 October certificates (153, 207) or SQUISH's third request (259), which held nothing
    # else: one source fewer, and no new name. The adoption of 24 October draws 204 from one
    # more, Polkovskyi's n204 packet (T-231), with no new name: his issue 719 packet still
    # holds 105. The same pass draws 303 from Amund Kristiansen's issue 755 packet (T-239)
    # instead, and no longer from Daniel's issue 728 packet, which held nothing else, so
    # that move leaves the number of sources as it was. The adoption of 25 October draws 268
    # and 303 from Couzo's issue 763 packet (T-240), and no longer from Kristiansen's issue
    # 755 packet, which held nothing else; PingYou Ltd's PR 574 certificates still hold
    # other counts, so the number of sources stays. The same pass draws 304 from Evan
    # Daniel's Kaggle descents packet (T-242), one more source with no new name, and no
    # longer from Mishapolk's KKT refinements there, which still hold other counts. The same
    # pass draws 182 from Evan Daniel's issue 806 packet (T-243), one more source with no new
    # name, and no longer from PingYou Ltd's PR 574 certificates there, which still hold
    # other counts. The adoption of 31 October draws from four more, Couzo's issue 844
    # packet (232, 307), Evan Daniel's issue 845 and issue 824 update packets (172, 204, 260,
    # 293; 299) and Polkovskyi's issue 846 packet (130), and no longer from his n204 packet
    # (T-231), which held nothing else. The adoption of 4 November draws 204 and 299 from
    # Doğa Özden's two packets (T-264, T-263), and no longer from Evan Daniel's issue 824
    # update packet, which held only 299; his issue 845 packet still holds 172, 260 and 293.
    # The adoption of 5 November draws 260 from Kaelan Yim's packet (T-265); the issue 845
    # packet still holds 172 and 293. The adoption of issue 914 the same day draws 204, 268,
    # 293, 303 and 304 from his issue 914 packet and 175 and 260 from its two keys of their
    # own (T-267 to T-273), and no longer from Özden's n204 packet, Yim's packet, Couzo's
    # issue 763 packet or Daniel's Kaggle descents packet, which held nothing else: three
    # sources more and four fewer. The issue 845 packet still holds 172. The adoption of 9
    # November draws 232, 268, 299, 303 and 307 from Doğa Özden's five packets of that day
    # (T-275 to T-279), and no longer from Couzo's issue 844 packet or Özden's 3 November
    # s299 packet, which held nothing else: five sources more and two fewer. The issue 914
    # packet still holds 204, 293 and 304. The same day's last pass draws 199 from Özden's
    # issue 938 packet (T-284), one more source with no new name, and Gupta's rational
    # refinements still hold other counts. The adoption of 11 November draws 156, 180, 268
    # and 269 from Özden's four packets of that day (T-287 to T-290), and no longer from his
    # 9 November s268 packet, which held nothing else: four sources more and one fewer. The
    # same day's lane L100 draws 179 from Özden's issue 954 packet (T-291), one more source
    # with no new name; PingYou Ltd's PR 574 certificates still hold other counts. Lane L104
    # of the same day draws 132 and 157 from Joost de Winter's two issue 958 packets (T-292,
    # T-293), two more sources with no new name: de Winter is printed already, and 157 was
    # the grid. Lane L107 draws 179 from Özden's issue 959 packet (T-294) instead of his
    # issue 954 packet, which held nothing else: one source more and one fewer. Lane L120
    # of 12 November draws 269 from Özden's issue 962 packet (T-296), and no longer from his
    # issue 947 packet (T-290), which held nothing else: one source more and one fewer, with
    # no new name. Lane L132 draws 269 from Özden's issue 967 packet (T-297) instead of his
    # issue 962 packet, which held nothing else: one source more and one fewer, with no new
    # name. Lane L154 of 14 November draws 297 from Joost de Winter's issue 977 packet
    # (T-299), one more source with no new name; PingYou Ltd's PR 574 certificates still
    # hold other counts. Lane L160 of the same day draws 228 from Özden's issue 983 packet
    # (T-300), one more source with no new name, Özden held off the block; PingYou Ltd's PR
    # 574 certificates still hold other counts. Lane L164 draws 228 and 147 from Roberto Ono's
    # two packets (T-301, T-302), and no longer from Özden's issue 983 packet, which held
    # nothing else: two sources more and one fewer, Ono held off the block. Lane L170 of 15
    # November draws 90 from jazivxt's issue 989 packet (T-303), one more source, where the
    # grid was, jazivxt held off the block. The pass of 18 November 2026 (think-i38n) draws
    # its thirteen counts, 147 to 307, from Mykhailo Polkovskyi's issue 1009 packet, one
    # more source with no new name, and no longer from Ono's issue 985 packet, Evan
    # Daniel's issue 914 n260 packet and regularized lists of 10 October (T-146 at 292), or
    # Özden's s156, s180, s268, s270, s299 and s307 packets, which held nothing else: nine
    # fewer. PingYou Ltd's PR 574 certificates and Daniel's issue 639 forms keep others.
    # Its adoption at 127 (think-zqot) draws 127 from Joost de Winter's issue 1020 packet
    # (T-330), one more source with no new name; JoeGun's packet still holds 204, 232, 264
    # and 305. The same pass (think-78aj) draws 268, 270 and 299 from his three packets of
    # issues 1021, 1022 and 1031, three more sources with no new name; Polkovskyi's issue
    # 1009 packet keeps its other counts. T-335 adds Samanyu-dev's source at 109, with
    # the name on the current case and held for the next poster edition. T-337 adds
    # the issue 1040 attachment at 259. T-193 still holds other counts.
    # T-340 adds de Winter's issue-1062 packet at 232; JoeGun's packet keeps
    # other counts, so this is one additional source.
    # In the 23 November pass, T-341 and T-342 replaced the sources of 127 and 305.
    # T-343 adds Özden's source at 264, while JoeGun's packet still holds 204.
    # T-346 replaces it at 264 with Kaelan Yim's packet: one source for one.
    # T-344 adds the issue-1037 quadratic packet at 202 and 263. The earlier
    # sources retain other houses, so the poster adds one source and holds the
    # finder's name for the next poster edition.
    # T-370 draws 204, 210, 295 and 297 from that same issue-1037 source key,
    # retiring JoeGun's issue-1001 packet (which held only 204) and de Winter's
    # issue-977 packet (which held only 297): two sources fewer (49 -> 47).
    # T-369 (7 December 2026) consolidates 11 houses (105, 130, 156, 180, 182, 260,
    # 270, 272, 299, 304, 307) onto de Winter's issue-1063 supplementary enclosures,
    # replacing five single-source packets (net -4 sources: 47 -> 43).
    # Wave 2B (14 December 2026, T-398 to T-401) adds four keyed source entries (#1214
    # n = 210, #1218 n = 199, #1223 n = 261, #1223 n = 303) while retiring two
    # single-house sources (T-285 at 199 and T-278 at 303): net +2 sources (43 -> 45).
    # Wave 3 Stage 5A (15 December 2026, T-404 to T-409, #1243) adds one keyed source
    # entry ([Daniel issue 1243 2026-12-13]) while retiring two single-house sources
    # (T-197 at 155 and T-323 at 292): net -1 source (45 -> 44).
    # Wave 5A (23 December 2026, T-460, #1372 at n = 110) adds one keyed source entry
    # ([de Winter issue 1372 2026-12-22]) while T-174 retains other houses: net +1
    # source (44 -> 45).
    # The adoption of 27 December 2026 (T-532, #1467 at n = 72, think-307l) adds one keyed
    # source entry ([Bailey issue 1467 n72 2026-12-26]) where the grid had none: net +1
    # source (45 -> 46).
    # The adoption of 28 December 2026 (Wave 6 PR 4: T-574 #1449 at n = 295, T-575 #1443
    # at n = 304) adds two keyed source entries while T-370 and T-369 keep other houses:
    # net +2 sources (46 -> 48).
    assert len(expected_sources) == 48
    assert set(json.loads(credit_block.attrib["data-credited-names"])) == expected_canonical
    assert set(json.loads(credit_block.attrib["data-source-keys"])) == expected_sources
    assert credit_block.find("svg:text[@data-feature='packing-credits-heading']", SVG) is None
    lines = credit_block.findall("svg:text[@data-feature='packing-credit-line']", SVG)
    assert len(lines) == 4
    body = " ".join(line.text or "" for line in lines)
    assert body.startswith("Best packings due to Göbel, Trump, Wainwright,")
    assert all(any(name in (line.text or "") for line in lines) for name in expected_canonical)
    printed_names = body.removeprefix("Best packings due to ").removesuffix(".").split(", ")
    assert len(printed_names) == len(expected_canonical)
    assert set(printed_names) == expected_canonical
    assert printed_names == [
        "Göbel",
        "Trump",
        "Wainwright",
        "Hämäläinen",
        "Stenlund",
        "Friedman",
        "Bidwell",
        "Cantrell",
        "Morandi",
        "Ellsworth",
        "Hajba",
        "Schadt",
        "Chang",
        "Chaoweeraprasit",
        "Couzo",
        "Daniel",
        "de Winter",
        "Dewever",
        "Bailey",
        "Fernández Rubio",
        "Gupta",
        "jazivxt",
        "JoeGun",
        "Kodaj",
        "ntumlnoob",
        "Ono",
        "Ostashev",
        "PingYou Ltd",
        "Polkovskyi",
        "Rehwaldt",
        "Samanyu-dev",
        "Xu",
        "Özden",
        "DeVincentis",
        "hmbelvedere",
    ]
    assert all(body.count(name) == 1 for name in expected_canonical)
    assert "et al." not in body
    assert "…" not in body
    assert "evand" not in body
    assert "franciscouzo" not in body
    assert "[" not in body
    assert "]" not in body
    text_width = known_best_builder._text_width  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    widths = [text_width(line.text or "", "48") for line in lines]
    assert min(widths) >= max(widths) * Decimal("0.9")
    layout = known_best_builder._information_layout(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        known_best_builder.resolved_composites()[1],
        known_best_builder.retained_identity(_committed_poster_svg()),
    )
    assert not body.endswith(".")
    for node, baseline in zip(lines, layout.credit_baselines, strict=True):
        assert node.attrib["font-size"] == "48"
        assert node.attrib["text-anchor"] == "start"
        assert Decimal(node.attrib["x"]) == 204
        assert Decimal(node.attrib["y"]) == baseline
        assert Decimal(204) + text_width(node.text or "", "48") <= 2804
        assert baseline + Decimal("17.1") <= layout.bottom
    ending = list(information)[-5:]
    assert [line.attrib["data-feature"] for line in ending] == [
        "credit",
        "release-stamp",
        "citations",
        "repository",
        "website",
    ]
    assert [line.text for line in ending] == [
        "Diagram by Joshua Levy",
        known_best_builder.retained_identity(_committed_poster_svg()).poster_stamp,
        "The Squares Project",
        "github.com/jlevy/squares",
        "squaremath.org",
    ]
    identity = known_best_builder.retained_identity(_committed_poster_svg())
    stamp_text = ending[1].text
    assert isinstance(stamp_text, str)
    assert stamp_text == f"{identity.formatted_date} · {identity.stamp}"
    assert text_width(stamp_text, "48") <= 2600
    assert [line.attrib["font-size"] for line in ending] == ["48"] * 5
    assert [line.attrib["fill"] for line in ending[2:]] == ["#000000"] * 3
    for attribute in ("font-family", "font-size", "font-weight", "fill"):
        assert ending[-3].attrib[attribute] == ending[-2].attrib[attribute]
        assert ending[-2].attrib[attribute] == ending[-1].attrib[attribute]
    assert ending[-1].attrib["font-weight"] == "700"
    assert ending[-1].attrib["font-family"] == known_best_builder.POSTER_BODY_FONT
    assert information.find(".//svg:a", SVG) is None
    assert all(not key.endswith("href") for node in information.iter() for key in node.attrib)
    assert ending[-1].text == (ending[-1].text or "").strip()
    assert all(line.attrib["text-anchor"] == "start" for line in ending)
    assert all(Decimal(line.attrib["x"]) == 204 for line in ending)
    assert [Decimal(line.attrib["y"]) for line in ending] == [
        layout.diagram_baseline,
        layout.stamp_baseline,
        layout.project_baseline,
        layout.repository_baseline,
        layout.website_baseline,
    ]
    assert (
        sum(
            node.text == "github.com/jlevy/squares"
            for node in information.iter(f"{{{SVG['svg']}}}text")
        )
        == 1
    )
    assert (
        sum(node.text == "squaremath.org" for node in information.iter(f"{{{SVG['svg']}}}text"))
        == 1
    )
    assert known_best_builder.SUMMARY_CITATIONS not in "".join(information.itertext())
    proof_lines = information.findall(
        "svg:g/svg:text[@data-feature='optimality-credit-line']", SVG
    )
    regularization_lines = information.findall(
        "svg:g/svg:text[@data-feature='regularization-credit-line']", SVG
    )
    assert regularization_lines
    assert _print_text_ink_bounds(regularization_lines[0])[0] - _print_text_ink_bounds(
        proof_lines[-1]
    )[1] == pytest.approx(144, abs=1)
    assert _print_text_ink_bounds(ending[0])[0] - _print_text_ink_bounds(
        regularization_lines[-1]
    )[1] == pytest.approx(144, abs=1)
    assert _print_text_ink_bounds(ending[2])[0] - _print_text_ink_bounds(ending[1])[
        1
    ] == pytest.approx(144, abs=1)
    # Measure every actual text line against the right-aligned cards, rather than
    # treating empty information-block space as ink.
    canvas = known_best_builder.resolved_composites()[1]
    _assert_poster_text_clears_cards(information, canvas)


def test_print_credit_hold_preserves_the_edition_and_current_case_credits(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """think-tj4o: the case record and the bound citation credit Doğa Özden as the
    improver of Evan Daniel's packing at 299 (T-263). The posters' credit block holds
    exactly his name back until the next infographics cut. The hold held him at 204
    (T-264) and Kaelan Yim at 260 (T-265, think-hgpg, now moot) until Daniel's own packings
    took 204 on 5 November 2026 and 260 on 6 November 2026 (T-268, T-269), and the records
    there credit Daniel alone, so neither name is held or printed for them. The same
    adoption takes Vladislav Lavrentev's and Kirill Tymchishin's names off the block, so
    released now Özden's name changes the block's lines and keeps the drawn 1-100 canvas's
    height. The adoption of 9 November 2026 (think-463r) credits him as the improver at
    232, 268, 303 and 307 too, and at 299 again (T-275 to T-279), and the hold holds him at
    all five. Its later pass (think-he66) credits him at 172 and 270 (T-282, T-283), held
    the same way, and its last (think-1goz) at 199 (T-284), held alike. The adoption of 11
    November 2026 (think-xq4o) credits him as the finder at 156, 180, 268 and 269 (T-287 to
    T-290), held alike, and the same day's lane L100 (think-f65n) at 179 (T-291), its
    lane L107 (think-89i7) at 179 again for T-294, and its lane L110 (think-my76) at 237
    (T-295). Lane L120 of 12 November (think-s418) credits him as the finder at 269 again
    (T-296), held as before, and lane L132 (think-n73d) a third time there (T-297, in the
    pass of 13 November), held alike. Lane L160 of 14 November (think-14i2) credits him as
    the finder at 228 (T-300, in the pass of 14 November), held alike. Lane L164 (think-17ex)
    credits Roberto Ono, a new name, as the finder at 228 (T-301) in Özden's place and at 147
    (T-302), in the pass of 15 November, so the hold holds Ono at both and Özden no longer
    at 228; released, the block gains both names. Lane L170 (think-i8y9) credits jazivxt, a
    new name, as the finder at 90 (T-303) in the same pass, where the grid credited no one,
    held alike; released, the block gains that name too. Lane L181 (think-32cl) credits
    Joost de Winter as the improver at 90 (T-304, in the pass of 16 November), a name the
    block already prints, so the hold still holds jazivxt alone there. Lane L187
    (think-0y9m) credits Tomáš Kodaj as the finder and JoeGun as the improver at 127, 204,
    232, 264 and 305 (T-305 to T-309, in the same pass), two new names, held alike, and
    Özden no longer at 232; released, the block gains both. The pass of 18 November 2026
    (think-i38n) credits Mykhailo Polkovskyi (Mishapolk) as the improver at 147, 156, 180,
    260, 262, 268, 270, 292, 299 and 307 and as the finder at 210, 272 and 295 (T-314 to
    T-326), a name the block already prints, as is de Winter's at 262 and 292, so the hold
    is unchanged and holds Özden and Ono where they are still credited. Its adoption at 127
    (think-zqot) credits Joost de Winter alone there (T-330), a printed name, so the hold
    holds Kodaj and JoeGun at 204, 232, 264 and 305 only. The pass of 21 November 2026
    (think-91fu) adopts T-334 at 228 with its finder and order relative to T-301 unresolved
    pending evidence. Its prose names jazivxt's public notebook and Doğa Özden's certificate;
    the hold holds Özden alone as the certificate source author used by the poster's
    fallback. The same day T-335 adds Samanyu-dev's finder credit at 109. The full
    roster then exceeds the current poster edition's three-line credit block. T-336
    adds de Winter as the further improver at 305. His name already appears in the
    printed credit block. The cases for 127 and 305 credit Joshua Levy in prose for the
    regularization certificates, outside their construction credit fields.
    T-343 adds Özden's improvement credit at 264 and the print holds his name there too.
    T-346 briefly added Kaelan Yim's at 264, and T-355 replaces it with Joost de Winter's
    refinement (a name already printed), leaving Kodaj, JoeGun and Özden held at 264.
    T-368 replaces T-334 at 228 and credits Joost de Winter as improver, a name already
    printed, so 228 no longer falls back to Özden and leaves the hold.
    T-390 replaces T-355 at 264 and T-101 at 298 with new arrangements credited to Joost
    de Winter alone (already printed), so 264 leaves the hold and 298 needs none."""
    held = known_best_builder.PRINT_CREDIT_HELD
    assert held == {}
    record = json.loads((ATLAS / "bound-citations.json").read_text(encoding="utf-8"))
    citations = {entry["n"]: entry for entry in record["citations"]["entries"]}
    for n, found, improved in (
        (156, ["Doğa Özden"], ["Mishapolk"]),
        (172, ["Evan Daniel"], ["Doğa Özden", "Joost de Winter"]),
        (179, ["Doğa Özden"], []),
        (180, ["Doğa Özden"], ["Mishapolk"]),
        (199, ["Joost de Winter"], []),
        (90, ["jazivxt"], ["Joost de Winter"]),
        (109, ["Samanyu-dev"], []),
        (202, ["Sergio Fernández Rubio"], ["Joost de Winter"]),
        (204, ["Sergio Fernández Rubio"], ["Joost de Winter"]),
        (210, ["jazivxt", "Sergio Fernández Rubio"], ["Joost de Winter"]),
        (259, ["Sergio Fernández Rubio"], ["Joost de Winter"]),
        (263, ["Sergio Fernández Rubio"], ["Joost de Winter"]),
        (295, ["Joost de Winter"], []),
        (297, ["Sergio Fernández Rubio"], ["Joost de Winter"]),
        (304, ["Jeoffrey Dewever"], []),
        (147, ["Roberto Ono"], ["Mishapolk"]),
        (228, [], ["Joost de Winter"]),
        (127, ["Joost de Winter"], []),
        (232, ["Joost de Winter"], []),
        (264, ["Joost de Winter"], []),
        (298, ["Joost de Winter"], []),
        (305, ["Tomáš Kodaj"], ["JoeGun", "Joost de Winter"]),
        (237, ["Doğa Özden"], []),
        (268, ["Joost de Winter"], []),
        (269, ["Doğa Özden"], []),
        (270, ["Joost de Winter"], []),
        (299, ["Joost de Winter"], []),
        (303, ["Evan Daniel"], ["Doğa Özden", "Joost de Winter"]),
        (307, ["ntumlnoob"], ["Francisco Couzo", "Doğa Özden", "Mishapolk"]),
    ):
        reported = build_bound_citations.load_case(n)["reported_upper_bound"]
        assert (reported["found_by"], reported["improved_by"]) == (found, improved), n
    assert citations[299]["upper"]["text"] == "de Winter 2026, GitHub"
    assert citations[109]["upper"]["text"] == "Samanyu-dev 2026, GitHub"
    assert citations[109]["upper"]["confirmed_by"] == ["T-335"]
    assert citations[264]["upper"]["confirmed_by"] == ["T-390"]
    assert citations[298]["upper"]["confirmed_by"] == ["T-390"]
    for n in (260,):
        reported = build_bound_citations.load_case(n)["reported_upper_bound"]
        assert reported["found_by"] == ["Evan Daniel"]
        assert reported["improved_by"] == ["Mishapolk"]
        assert citations[n]["upper"]["text"] == "Daniel & Mishapolk, GitHub"
    corpus = known_best_builder.CORPUS
    read_credits = known_best_builder._poster_packing_credits  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    credit_lines = known_best_builder._print_credit_lines  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    attribution_lines = known_best_builder._print_attribution_lines  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001

    def printed_names() -> set[str]:
        read_credits.cache_clear()
        credit_lines.cache_clear()
        attribution_lines.cache_clear()
        packing_credits = read_credits(corpus.first_n, corpus.last_n)
        return {name for credit in packing_credits for name in credit.names}

    # With PRINT_CREDIT_HELD emptied at v0.8.0, all 33 contributors appear on 1..324.
    all_names = printed_names()
    lines = " ".join(credit_lines())
    for released_name in (
        "Özden",
        "Ono",
        "jazivxt",
        "Kodaj",
        "JoeGun",
        "Samanyu-dev",
        "Fernández Rubio",
    ):
        assert released_name in all_names
        assert released_name in lines
    assert "Yim" not in all_names
    # Verify the hold mechanism still filters names when monkeypatched for future cuts.
    try:
        with monkeypatch.context() as context:
            # Wave 2B (T-398) credits jazivxt at n = 210 as well as n = 90.
            context.setattr(
                known_best_builder,
                "PRINT_CREDIT_HELD",
                {90: ("jazivxt",), 210: ("jazivxt",)},
            )
            filtered = printed_names()
            assert "jazivxt" not in filtered
    finally:
        printed_names()
    height = known_best_builder.PRIMARY_COMPOSITE.height
    drawn = ET.fromstring((ATLAS / "known-best-1-100.svg").read_text(encoding="utf-8"))
    assert drawn.get("height") == str(height) == "3356"


def test_the_print_credit_hold_cannot_outlive_its_edition(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Review F2 of #897: the hold is set under one infographic edition, and while it
    stands a version bump, or a poster drawn for any other edition, fails here, so the
    cut that redraws the posters empties it (think-tj4o)."""
    problems = known_best_builder.print_credit_hold_problems
    drawn = [
        known_best_builder.retained_identity(
            (ATLAS / f"{canvas.spec.stem}.svg").read_text(encoding="utf-8")
        ).version
        for canvas in known_best_builder.COMPOSITES
    ]
    assert problems([*drawn, INFOGRAPHIC_VERSION]) == []
    assert problems([INFOGRAPHIC_VERSION]) == []
    # The rule itself, on a hold set for this edition, so the test survives the cut that
    # empties the live hold and re-arms with the next one.
    monkeypatch.setattr(known_best_builder, "PRINT_CREDIT_HELD", {204: ("Doğa Özden",)})
    monkeypatch.setattr(known_best_builder, "PRINT_CREDIT_HELD_FOR", INFOGRAPHIC_VERSION)
    assert problems([INFOGRAPHIC_VERSION]) == []
    [refused] = problems([INFOGRAPHIC_VERSION, "v9.9.9"])
    assert "v9.9.9" in refused
    assert "think-tj4o" in refused
    # think-hgpg is moot since 6 November 2026, when no current count credits Yim (#916).
    assert "think-hgpg" not in refused
    assert "overflows" not in refused
    monkeypatch.setattr(known_best_builder, "PRINT_CREDIT_HELD", {})
    assert problems(["v9.9.9"]) == []


def test_poster_packing_credit_wrap_refuses_an_overwide_name() -> None:
    wrap = known_best_builder._poster_credit_lines  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    credit = known_best_builder.PackingCredit(("W" * 100,), ("[source]",), "[source 2026]")
    with pytest.raises(ValueError, match="three-line information block"):
        wrap((credit,))


def _pdf_fill_colors(svg: ET.Element) -> set[tuple[float, float, float]]:
    atlas_print_font.register_print_fonts()
    pdf = cairosvg.svg2pdf(bytestring=ET.tostring(svg))
    assert isinstance(pdf, bytes)
    streams: list[bytes] = []
    for start in re.finditer(rb"stream\r?\n", pdf):
        end = pdf.find(b"endstream", start.end())
        try:
            streams.append(zlib.decompress(pdf[start.end() : end]))
        except zlib.error:
            continue
    return {
        (float(red), float(green), float(blue))
        for stream in streams
        for red, green, blue in re.findall(rb"([-0-9.]+) ([-0-9.]+) ([-0-9.]+) rg", stream)
    }


def test_poster_accents_recent_contributions_independently_in_svg_and_pdf() -> None:
    flags = recent_contributions_by_case()
    assert flags[11] == RecentContributions(upper=False, lower=True, optimal=True)
    assert flags[211] == RecentContributions(upper=True, lower=True, optimal=False)
    canvas = known_best_builder.resolved_composites()[1]
    root = ET.Element(f"{{{SVG['svg']}}}svg", {"width": "7497", "height": "5361"})
    append = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for case in known_best_builder.retained_cases((11, 211)):
        append(
            root,
            case,
            spec=RenderSpec(overlays=frozenset()),
            canvas=canvas,
            recent=flags[case.frontier.n],
        )
    cards = {int(card.attrib["data-n"]): card for card in root}
    optimal = cards[11].find("svg:rect[@data-evidence='proved optimal']", SVG)
    assert optimal is not None
    assert optimal.attrib["fill"] != FIRST_PARTY_ACCENT_COLOR
    for card in cards.values():
        label = card.find("svg:text[@data-feature='packing-label']", SVG)
        assert label is not None
        assert label.attrib["fill"] == known_best_builder.LABEL_MUTED_COLOR
    upper = cards[11].find("svg:text[@data-feature='side-bound']", SVG)
    assert upper is not None
    assert "".join(upper.itertext()) == "s(11) = 3.87708"
    assert all(span.attrib.get("fill") != FIRST_PARTY_ACCENT_COLOR for span in upper)
    assert cards[11].find("svg:text[@data-feature='lower-bound']", SVG) is None
    for feature in ("side-bound", "lower-bound"):
        line = cards[211].find(f"svg:text[@data-feature='{feature}']", SVG)
        assert line is not None
        assert "".join(line.itertext()) == (
            "s(211) ≤ 14.99327" if feature == "side-bound" else "s(211) ≥ 14.75396"
        )
        colored = [span for span in line if span.attrib.get("fill") == FIRST_PARTY_ACCENT_COLOR]
        assert len(colored) == 1
        assert re.fullmatch(r"[0-9.]+", colored[0].text or "")
    # Isolate the emblem and upper caption so a red case number cannot satisfy
    # the PDF accent assertion on behalf of an unaccented emblem.
    emblem_svg = ET.Element(f"{{{SVG['svg']}}}svg", root.attrib)
    emblem_svg.append(copy.deepcopy(optimal))
    caption_svg = ET.Element(f"{{{SVG['svg']}}}svg", root.attrib)
    caption_svg.append(copy.deepcopy(upper))
    accent = tuple(
        int(FIRST_PARTY_ACCENT_COLOR[index : index + 2], 16) / 255 for index in (1, 3, 5)
    )
    assert not any(
        all(
            abs(actual - expected) < 1e-6
            for actual, expected in zip(color, accent, strict=True)
        )
        for color in _pdf_fill_colors(emblem_svg)
    )
    assert not any(
        all(
            abs(actual - expected) < 1e-6
            for actual, expected in zip(color, accent, strict=True)
        )
        for color in _pdf_fill_colors(caption_svg)
    )


@pytest.mark.parametrize("upper_only", [False, True], ids=["actual-n11", "upper-only"])
def test_primary_composite_routes_contributions_to_cards_and_legend(
    monkeypatch: pytest.MonkeyPatch, *, upper_only: bool
) -> None:
    canvas = known_best_builder.PRIMARY_COMPOSITE
    actual = recent_contributions_by_case()
    contributions = {
        n: RecentContributions(upper=False, lower=False, optimal=False)
        if upper_only
        else actual[n]
        for n in canvas.spec.numbers
    }
    if upper_only:
        contributions[11] = RecentContributions(upper=True, lower=False, optimal=False)
    else:
        assert contributions[11] == RecentContributions(upper=False, lower=True, optimal=True)
    lookups: list[bool] = []

    def contribution_lookup() -> dict[int, RecentContributions]:
        lookups.append(True)
        return contributions

    monkeypatch.setattr(known_best_builder, "recent_contributions_by_case", contribution_lookup)
    record = copy.deepcopy(known_best_builder.load_figure_record())
    for composite in record["composites"]:
        composite["totals"]["lower_bound_recent_result"] = 0
    monkeypatch.setattr(known_best_builder, "load_figure_record", lambda: record)
    root = ET.fromstring(
        known_best_builder.render_known_best_summary_svg(
            known_best_builder.retained_cases(canvas.spec.numbers),
            canvas,
            known_best_builder.CompositeIdentity("1" * 40, "2026-09-28"),
        )
    )
    assert lookups == [True]
    assert (root.attrib["width"], root.attrib["height"], root.attrib["viewBox"]) == (
        "2150",
        "3356",
        "0 0 2150 3356",
    )
    entries = {entry["n"]: entry for entry in record["entries"]}
    assert [
        n for n in canvas.spec.numbers if entries[n]["exactness"]["state"] == "numeric-only"
    ] == [55, 71]
    degrees = {
        n: entries[n]["exactness"]["degree"]
        for n in canvas.spec.numbers
        if entries[n]["exactness"]["degree"] is not None
        and entries[n]["exactness"]["degree"] >= 2
    }
    displayed_degrees = {
        int(item.attrib["data-n"]): label.text
        for item in root.findall("svg:g[@data-feature='packing-card']", SVG)
        if (label := item.find("svg:text[@data-feature='algebraic-degree']", SVG)) is not None
    }
    assert sorted(degrees) == [
        5,
        10,
        11,
        17,
        18,
        19,
        26,
        27,
        28,
        37,
        38,
        39,
        40,
        41,
        51,
        52,
        53,
        54,
        65,
        66,
        67,
        69,
        # Degree 5 since the adoption of 23 October 2026 took 70 to PR #574's algebraic
        # certificate (T-174, think-ot5c).
        70,
        82,
        83,
        85,
        87,
        89,
    ]
    assert displayed_degrees == {n: f"deg {degree}" for n, degree in degrees.items()}
    assert entries[68]["exactness"]["degree"] == 1
    assert 68 not in displayed_degrees
    card = root.find("svg:g[@data-n='11']", SVG)
    assert card is not None
    optimal = card.find("svg:rect[@data-evidence='proved optimal']", SVG)
    assert optimal is not None
    assert optimal.attrib["fill"] != FIRST_PARTY_ACCENT_COLOR
    upper = card.find("svg:text[@data-feature='side-bound']", SVG)
    assert upper is not None
    assert "".join(upper.itertext()) == "s(11) = 3.877084"
    marked = [span for span in upper if span.attrib.get("fill") == FIRST_PARTY_ACCENT_COLOR]
    assert len(marked) == int(contributions[11].upper)
    if marked:
        assert marked[0].text == "3.877084"
    for node, expected_accent in (
        (optimal, False),
        (upper, contributions[11].upper),
    ):
        isolated = ET.Element(f"{{{SVG['svg']}}}svg", root.attrib)
        isolated.append(copy.deepcopy(node))
        accent = tuple(
            int(FIRST_PARTY_ACCENT_COLOR[index : index + 2], 16) / 255 for index in (1, 3, 5)
        )
        assert (
            any(
                all(
                    abs(actual - expected) < 1e-6
                    for actual, expected in zip(color, accent, strict=True)
                )
                for color in _pdf_fill_colors(isolated)
            )
            is expected_accent
        )
    starred = {
        int(item.attrib["data-n"])
        for item in root.findall("svg:g[@data-feature='packing-card']", SVG)
        if item.find("svg:polygon[@data-feature='legend-star']", SVG) is not None
    }
    assert starred == set()
    legend = root.find(".//svg:g[@data-feature='evidence-legend']", SVG)
    assert legend is not None
    assert "recent result (since August, 2026)" in [
        "".join(node.itertext())
        for node in legend.findall(".//svg:text[@data-feature='legend-label']", SVG)
    ]


def test_poster_single_dark_r_retains_verified_and_catalogue_metadata() -> None:
    canvas = known_best_builder.resolved_composites()[1]
    root = ET.Element("svg")
    append = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    entries = _figure_entries()
    for case in known_best_builder.retained_cases((11, 28, 52)):
        append(
            root,
            case,
            spec=RenderSpec(overlays=frozenset()),
            canvas=canvas,
            recent=RecentContributions(upper=True, lower=True, optimal=True),
        )
    cards = {int(card.attrib["data-n"]): card for card in root}
    for n, card in cards.items():
        assert json.loads(card.attrib["data-rigidity"]) == entries[n]["rigidity"]
        assert (
            card.attrib["data-known-rigid"]
            == str(entries[n]["rigidity"]["known_rigid"]).lower()
        )
        badges = card.findall("svg:rect[@data-evidence='known rigid']", SVG)
        assert len(badges) == (1 if n in {11, 28} else 0)
        for badge in badges:
            assert badge.attrib["fill"] == known_best_builder.PAPER_THEME.muted
            assert badge.attrib["fill"] != FIRST_PARTY_ACCENT_COLOR
    assert entries[11]["rigidity"]["state"] == "established"
    assert entries[28]["rigidity"]["state"] == "established"
    assert entries[28]["rigidity"]["basis"] == "first-party-argument"
    assert entries[52]["rigidity"]["known_rigid"] is False


def test_direct_card_helpers_do_not_resolve_canonical_contribution_flags(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unexpected_lookup() -> None:
        raise AssertionError("a direct card helper must not load the canonical corpus")

    monkeypatch.setattr(known_best_builder, "recent_contributions_by_case", unexpected_lookup)
    root = ET.Element("svg")
    append = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append(
        root,
        known_best_builder.retained_cases((11,))[0],
        spec=RenderSpec(overlays=frozenset()),
        canvas=known_best_builder.PRIMARY_COMPOSITE,
    )
    assert len(root) == 1


def test_print_legend_spells_counts_without_changing_web_fractions() -> None:
    descriptor = atlas_legend(AtlasLegendCounts(77, 292, 32, 22, 297, 324))
    counted = [item for item in descriptor.items if item.count is not None]
    assert [item.formatted_text(count_style="words") for item in counted] == [
        "proved optimal (77 of 324)",
        "exact value known (292 of 324)",
        "only known numerically (32 of 324)",
        "rigid (22 of 324)",
        "recent result, since August, 2026 (297 of 324)",
    ]
    assert descriptor.left[0].text == "proved optimal (77/324)"
    assert descriptor.right[-1].formatted_text(count_style="words") == descriptor.right[-1].text


def test_shared_atlas_legend_has_the_same_eight_items_in_four_and_four_rows() -> None:
    descriptor = atlas_legend(AtlasLegendCounts(77, 292, 32, 22, 297, 324))
    assert [item.marker for item in descriptor.left] == ["O", "=", "≈", "R"]
    assert [item.marker for item in descriptor.right] == [None, "angles", "shades", None]
    assert [item.text for item in descriptor.items] == [
        "proved optimal (77/324)",
        "exact value known (292/324)",
        "only known numerically (32/324)",
        "rigid (22/324)",
        "recent result, since August, 2026 (297/324)",
        "colors indicate distinct tilt angles",
        "shade indicates number of full-side contacts",
        "deg is the algebraic degree of that side length",
    ]
    assert [item.key for item in descriptor.right] == ["recent", "angles", "contacts", "degree"]
    assert descriptor.right[3].marker_values == ()
    assert descriptor.right[1].marker_values == (0, 1, 2, 3)
    assert descriptor.right[1].marker_labels == ("90°", "45°", "", "")
    assert descriptor.right[2].marker_values == (4, 3, 2, 1, 0)
    assert descriptor.right[2].marker_labels == ()


def test_poster_legend_columns_align_left_and_end_with_the_recent_result_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    canvas = known_best_builder.resolved_composites()[1]
    monkeypatch.setattr(
        known_best_builder,
        "load_figure_record",
        lambda: {
            "composites": [
                {
                    "stem": canvas.spec.stem,
                    "totals": {
                        "proved_optimal": 77,
                        "exact_value_known": 292,
                        "only_known_numerically": 32,
                        "rigidity_known": 22,
                        "lower_bound_recent_result": 0,
                    },
                }
            ]
        },
    )
    contributions = {
        n: RecentContributions(upper=False, lower=False, optimal=False)
        for n in canvas.spec.numbers
    }
    contributions[11] = RecentContributions(upper=True, lower=False, optimal=False)
    root = ET.Element("svg")
    append = known_best_builder._append_summary_legend  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append(
        root, spec=RenderSpec(overlays=frozenset()), canvas=canvas, contributions=contributions
    )
    columns = root.findall("svg:g/svg:g[@data-feature='legend-column']", SVG)
    assert [column.attrib["data-column"] for column in columns] == ["left", "right"]
    labels = [
        column.findall("svg:text[@data-feature='legend-label']", SVG) for column in columns
    ]
    assert [len(column) for column in labels] == [4, 4]
    assert ["".join(node.itertext()) for node in labels[1]] == [
        "colors indicate distinct tilt angles",
        "shade indicates number of full-side contacts",
        "deg is the algebraic degree of that side length",
        "recent result (since August, 2026)",
    ]
    assert labels[1][-1].text == "recent result"
    assert labels[1][-1].attrib["fill"] == known_best_builder.SUMMARY_SMALL_FILL
    assert labels[1][-1][0].text == " (since August, 2026)"
    assert labels[1][-1][0].attrib["fill"] == "#000000"
    assert not root.findall(".//svg:polygon[@data-feature='legend-star']", SVG)
    description = known_best_builder.SUMMARY_PROSE[canvas.spec.stem][1]
    assert (
        "Crimson marks the numeric value of a recent upper or lower bound since August 2026."
        in description
    )
    assert "Case numbers are gray" in description
    assert "Optimality badges keep their usual styling." in description
    assert "star" not in description.lower()
    assert "common right edge" in description
    assert "eighteen physical lines" in description
    assert "thirty-five-column envelope" in description
    assert "left-aligned information block" in description
    assert "upper-left corner" in description
    assert "Wrapped" not in description
    assert known_best_builder.POSTER_PROBLEM in description
    primary_description = known_best_builder.SUMMARY_PROSE["known-best-1-100"][1]
    assert (
        "Crimson marks the numeric value of a recent upper or lower bound since August 2026."
        in primary_description
    )
    assert "Case numbers are gray" in primary_description
    assert "Optimality badges keep their usual styling." in primary_description
    assert [Decimal(node.attrib["y"]) for node in labels[0]] == [
        canvas.legend_baseline + 72 * index for index in range(4)
    ]
    assert [Decimal(node.attrib["y"]) for node in labels[1]] == [
        canvas.legend_baseline + 72 * index for index in range(4)
    ]
    text_width = known_best_builder._text_width  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for column, nodes in zip(columns, labels, strict=True):
        start = Decimal(column.attrib["data-left"])
        right = start + Decimal(column.attrib["data-width"])
        assert 204 <= start < right <= 2804
        for node in nodes:
            assert node.attrib["text-anchor"] == "start"
            assert node.attrib["font-size"] == "48"
            x = Decimal(node.attrib["x"])
            assert start <= x
            assert (x == start) == (node in (nodes[-2], nodes[-1]) and column is columns[1])
            assert x + text_width("".join(node.itertext()), "48") <= right
    assert (
        Decimal(columns[1].attrib["data-left"])
        - Decimal(columns[0].attrib["data-left"])
        - Decimal(columns[0].attrib["data-width"])
        == 180
    )
    rigid = columns[0].find("svg:rect[@data-evidence='rigid']", SVG)
    assert rigid is not None
    assert rigid.attrib["fill"] == known_best_builder.PAPER_THEME.muted
    assert len(root.findall(".//svg:rect[@data-evidence='rigid']", SVG)) == 1


@pytest.mark.parametrize("index", [0, 1])
def test_both_pdf_legends_label_only_the_first_two_angle_swatches(index: int) -> None:
    canvas = known_best_builder.COMPOSITES[index]
    root = ET.Element("svg")
    append = known_best_builder._append_summary_legend  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append(root, spec=RenderSpec(overlays=frozenset()), canvas=canvas)
    labels = root.findall(".//svg:text[@data-swatch-label]", SVG)
    assert [node.text for node in labels] == ["90°", "45°", "4", "3", "2", "1", "0"]
    text_width = known_best_builder._text_width  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    expected_size = known_best_builder.format_svg_number(
        Decimal(
            known_best_builder.POSTER_BODY_SIZE
            if index
            else known_best_builder.SUMMARY_FOOTER_SIZE
        )
        * Decimal("0.6")
    )
    ink_bounds = known_best_builder._print_ink_bounds  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for parent in root.iter():
        children = list(parent)
        for position, label in enumerate(children):
            if label.attrib.get("data-swatch-label") is None:
                continue
            swatch = children[position - 1]
            assert swatch.attrib["data-feature"] == "legend-swatch"
            assert label.attrib["font-size"] == expected_size
            assert label.attrib["text-anchor"] == "middle"
            width = Decimal(swatch.attrib["width"])
            left = Decimal(swatch.attrib["x"])
            center = Decimal(label.attrib["x"])
            extent = text_width(label.text or "", expected_size)
            assert center == left + width / 2
            assert left < center - extent / 2 < center + extent / 2 < left + width
            top = Decimal(swatch.attrib["y"])
            baseline = Decimal(label.attrib["y"])
            ink_top, ink_bottom = ink_bounds(label.text or "", expected_size)
            assert top < baseline + ink_top < baseline + ink_bottom < top + width
            if label.text in {"90°", "45°"}:
                assert label.attrib["fill"] == "#000000"
            else:
                assert label.attrib["fill"] in {
                    known_best_builder.PAPER_THEME.background,
                    known_best_builder.PAPER_THEME.ink,
                }
            assert label.attrib["fill"] != swatch.attrib["fill"]
    swatches = root.findall(".//svg:rect[@data-feature='legend-swatch']", SVG)
    assert len(swatches) == 9
    assert all(node.attrib["width"] == node.attrib["height"] for node in swatches)
    angle_bottom = max(
        Decimal(node.attrib["y"])
        + Decimal(node.attrib["height"])
        + Decimal(node.attrib["stroke-width"]) / 2
        for node in swatches[:4]
    )
    shade_top = min(
        Decimal(node.attrib["y"]) - Decimal(node.attrib["stroke-width"]) / 2
        for node in swatches[4:]
    )
    assert shade_top > angle_bottom
    degree_labels = [
        node
        for node in root.iter(f"{{{SVG['svg']}}}text")
        if node.text == "deg is the algebraic degree of that side length"
    ]
    assert len(degree_labels) == 1
    for column in root.findall("svg:g/svg:g[@data-feature='legend-column']", SVG):
        for node in column.findall("svg:text[@data-feature='legend-label']", SVG):
            left = Decimal(node.attrib["x"])
            right = left + text_width("".join(node.itertext()), node.attrib["font-size"])
            assert 0 < left < right < canvas.width
    pitch = 72 if index else Decimal("28.5")
    assert Decimal(degree_labels[0].attrib["y"]) == canvas.legend_baseline + 2 * pitch

    recent = root.findall(".//svg:text[@data-feature='legend-label']", SVG)[-1]
    assert Decimal(recent.attrib["y"]) == canvas.legend_baseline + 3 * pitch
    assert "".join(recent.itertext()) == "recent result (since August, 2026)"
    assert recent.text == "recent result"
    assert recent.attrib["fill"] == known_best_builder.SUMMARY_SMALL_FILL
    assert recent[0].attrib["fill"] == "#000000"


def test_poster_documentation_refuses_overlapping_lines(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(known_best_builder, "POSTER_BODY_LINE_PITCH", Decimal(40))
    append = known_best_builder._append_composite_information  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    with pytest.raises(ValueError, match="documentation lines overlap"):
        append(
            ET.Element("svg"),
            spec=RenderSpec(overlays=frozenset()),
            canvas=known_best_builder.resolved_composites()[1],
            identity=known_best_builder.retained_identity(_committed_poster_svg()),
        )


def test_poster_closing_block_refuses_a_long_line_overlapping_cards(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    canvas = known_best_builder.resolved_composites()[1]
    layout = known_best_builder._information_layout(canvas)  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    size = Decimal(known_best_builder.POSTER_BODY_SIZE)
    baseline = canvas.card_position(canvas.spec.last_n).top + size
    # The line stays inside its information block and intersects the final card row.
    monkeypatch.setattr(
        known_best_builder,
        "_information_layout",
        lambda _canvas, _identity=None: replace(
            layout, diagram_baseline=baseline, bottom=baseline + size
        ),
    )
    append = known_best_builder._append_composite_information  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    with pytest.raises(ValueError, match="credit line overlaps a packing card"):
        append(
            ET.Element("svg"),
            spec=RenderSpec(overlays=frozenset()),
            canvas=known_best_builder.resolved_composites()[1],
            identity=known_best_builder.retained_identity(_committed_poster_svg()),
        )


def test_poster_information_is_complete_left_aligned_and_clear_of_cards() -> None:
    svg_text = _committed_poster_svg()
    root = ET.fromstring(svg_text)
    block = root.find('svg:g[@data-feature="poster-information"]', SVG)
    assert block is not None
    left, right, top, bottom = (
        Decimal(block.attrib[f"data-{edge}"]) for edge in ("left", "right", "top", "bottom")
    )
    identity = known_best_builder.retained_identity(svg_text)
    layout = known_best_builder._information_layout(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        known_best_builder.resolved_composites()[1],
        identity,
    )
    assert (left, right, top) == (204, 2804, 120)
    # A poster that trails the pin (`sqpack.release`, rule 3) retains the credit-block
    # height of the data it was drawn from until the next infographic edition redraws it.
    if identity.current or not COMPOSITES_MAY_TRAIL:
        assert bottom == Decimal(known_best_builder.format_svg_number(layout.bottom))
    cards = [card for card in root if card.attrib.get("data-feature") == "packing-card"]
    card_text = {node for card in cards for node in card.iter(f"{{{SVG['svg']}}}text")}
    information_text = set(block.iter(f"{{{SVG['svg']}}}text"))
    marker_text = {
        node
        for marker in root.findall("svg:g[@data-feature='grid-transition']", SVG)
        for node in marker.iter(f"{{{SVG['svg']}}}text")
    }
    assert set(root.iter(f"{{{SVG['svg']}}}text")) - card_text - marker_text == information_text
    features = {node.attrib.get("data-feature") for node in information_text}
    assert "poster-details" not in features
    assert "release" not in features
    assert "release-star" not in features
    assert "Including new results" not in "".join(block.itertext())
    assert "52,650 unit squares" not in "".join(block.itertext())
    assert {
        "poster-title",
        "repository",
        "website",
        "legend-label",
        "explainer",
        "problem-explainer",
        "citations",
        "credit",
        "release-stamp",
        "packing-credit-line",
    } <= features
    labels = [
        node for node in information_text if node.attrib.get("data-feature") == "legend-label"
    ]
    assert len(labels) == 8
    assert {
        "proved optimal",
        "exact value known",
        "only known numerically",
        "rigid",
        "recent result",
        "colors indicate distinct tilt angles",
        "shade indicates number of full-side contacts",
        "deg is the algebraic degree of that side length",
    } == {((node.text or "").rsplit(" (", 1)[0]) for node in labels}
    text_width = known_best_builder._text_width  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for node in information_text:
        x, y = Decimal(node.attrib["x"]), Decimal(node.attrib["y"])
        size = Decimal(node.attrib["font-size"])
        content = "".join(node.itertext())
        extent = text_width(content, str(size))
        extent += Decimal(node.attrib.get("letter-spacing", "0")) * max(len(content) - 1, 0)
        extent += sum((Decimal(child.attrib.get("dx", "0")) for child in node), Decimal(0))
        anchor = node.attrib.get("text-anchor", "start")
        text_left = (
            x - extent if anchor == "end" else x - extent / 2 if anchor == "middle" else x
        )
        text_right = text_left + extent
        assert left <= text_left <= text_right <= right
        assert top <= y - size
        assert _print_text_ink_bounds(node)[1] <= float(bottom) + 1
        if node.attrib.get("data-feature") in {
            "explainer",
            "problem-explainer",
        }:
            assert text_left == left
        elif node.attrib.get("data-feature") == "legend-label":
            assert anchor == "start"
        elif node.attrib.get("data-feature"):
            assert anchor == "start"
            assert text_left == left
            assert x == left
    _assert_poster_text_clears_cards(block, known_best_builder.resolved_composites()[1])


def test_poster_information_refuses_a_line_that_would_clip(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(known_best_builder, "POSTER_DIAGRAM_CREDIT", "W" * 300)
    append = known_best_builder._append_composite_information  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    with pytest.raises(ValueError, match="credit line exceeds"):
        append(
            ET.Element("svg"),
            spec=RenderSpec(overlays=frozenset()),
            canvas=known_best_builder.resolved_composites()[1],
            identity=known_best_builder.retained_identity(_committed_composite_svg()),
        )


def test_every_composite_footer_says_where_the_citations_are() -> None:
    for canvas in known_best_builder.COMPOSITES:
        root = ET.fromstring(canvas.svg_path.read_text(encoding="utf-8"))
        information = root.find("svg:g[@data-feature='poster-information']", SVG)
        assert information is not None
        stamp = information.find("svg:text[@data-feature='release-stamp']", SVG)
        assert stamp is not None
        assert (
            stamp.text
            == known_best_builder.retained_identity(canvas.svg_path.read_text()).poster_stamp
        )
        lines = [
            information.find(f"svg:text[@data-feature='{feature}']", SVG)
            for feature in ("citations", "repository", "website")
        ]
        assert all(line is not None for line in lines)
        assert [line.text for line in lines if line is not None] == [
            "The Squares Project",
            "github.com/jlevy/squares",
            "squaremath.org",
        ]
        if not canvas.information_in_corner:
            reference = root.find("svg:text[@data-feature='project-reference']", SVG)
            assert reference is not None
            assert (
                reference.text
                == "The Squares Project · github.com/jlevy/squares · squaremath.org"
            )
        assert not root.findall(".//svg:a", SVG)
        description = root.find("svg:desc", SVG)
        assert description is not None
        assert description.text is not None
        assert description.text.endswith(
            " The Squares Project: github.com/jlevy/squares · squaremath.org."
        )


def test_a_second_composite_is_a_specification_and_not_a_second_set_of_constants() -> None:
    """The same card metrics govern both arrangements and their canvas dimensions.

    The triangle widens by whole column pitches and its height follows its rows, with
    information in the corner. A row-major third figure still follows the original
    title-and-footer policy.
    """
    poster = known_best_builder.resolved_composites()[1]
    figure = known_best_builder.PRIMARY_COMPOSITE

    extra_columns = poster.physical_columns - figure.spec.columns
    widening = extra_columns * known_best_builder.SUMMARY_COLUMN_PITCH
    # The triangle adds 180 units of outside air and the 79-unit grid separator.
    # Row-major width reserves a full pitch after its final card origin; the triangle
    # ends at the 216-unit card edge, now 13 units beyond the tighter 203-unit pitch.
    trailing_card_overhang = 216 - 203
    assert poster.width == figure.width + widening + 79 + 180 + trailing_card_overhang
    assert poster.grid_bottom == poster.grid_top + poster.physical_rows * poster.row_pitch
    assert poster.height == (
        poster.grid_bottom
        - poster.row_pitch
        + known_best_builder.SUMMARY_CARD_HEIGHT
        + known_best_builder.POSTER_OUTER_MARGIN
    )

    # Unhydrated triangle helpers retain their ordinary layout without canonical I/O.
    plain_poster = known_best_builder.CompositeCanvas(poster.spec)
    assert (plain_poster.width, plain_poster.height, plain_poster.physical_rows) == (
        7497,
        5361,
        18,
    )

    # And a third would be a third specification: one declared here, never rendered,
    # measured while its cards do not exist.
    third = known_best_builder.CompositeCanvas(CompositeSpec(1, 400, 20, "known-best-1-400"))
    assert (third.spec.rows, third.spec.square_count) == (20, 80200)
    assert third.width == figure.width + 10 * known_best_builder.SUMMARY_COLUMN_PITCH
    # Ten more rows, and the regularization credits' lines for the cases it would draw
    # from regularized views, one line per generator that made one in its range.
    layout = known_best_builder._information_layout  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    paragraph = known_best_builder._regularization_lines  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    extra_lines = len(paragraph(third)) - len(paragraph(figure))
    assert layout(third).bottom - layout(figure).bottom == (
        10 * known_best_builder.SUMMARY_ROW_PITCH + extra_lines * layout(figure).line_pitch
    )
    assert third.height == math.ceil(
        layout(third).bottom + known_best_builder.SUMMARY_BOTTOM_MARGIN
    )
    assert third.spec.stem not in known_best_builder.SUMMARY_PROSE


def _committed_poster_svg() -> str:
    """The retained poster, read the way its drift checks compare it."""
    return (ATLAS / "known-best-1-324.svg").read_text(encoding="utf-8")


def test_the_poster_stays_inside_its_byte_budget() -> None:
    """The file a clone pays for, measured against the budget the encoding was chosen for.

    The house encoding spends 490 bytes on one of these squares, measured. At 52,650 of
    them that is a 24.6 MB file, not something to commit, so the poster drops three costs
    the figure keeps: the per-square `data-*` facts, the stroke repeated on every
    polygon, and coordinates carried to 28 significant digits. Each is asserted here from
    the drawing rather than from the specification, because what a reader downloads is
    the drawing. `build_known_best_atlas --report` prints the same numbers on demand.

    The budget is a ceiling, not a golden size: the corpus's geometry decides the exact
    figure and a witness gaining a digit may move it. What must not happen is the file
    quietly returning to an encoding nobody measured.
    """
    text = _committed_poster_svg()
    size = (ATLAS / "known-best-1-324.svg").stat().st_size
    composite = known_best_builder.resolved_composites()[1].spec

    assert size == len(text.encode("utf-8"))
    assert size < POSTER_SVG_BUDGET_BYTES
    assert size / composite.square_count < 200

    root = ET.fromstring(text)
    squares = known_best_builder.summary_square_polygons(root)
    assert len(squares) == composite.square_count == 52650
    # No per-square data attribute survives, and that is the first lever.
    assert not [
        name for square in squares for name in square.attrib if name.startswith("data-")
    ]
    assert {tuple(sorted(square.attrib)) for square in squares} == {("fill", "points")}
    # The second lever: the stroke is stated once per card, on the group, scaled
    # proportionally to unit-square size using the 8x8 reference grid ratio (capped at
    # SUMMARY_CONTAINER_STROKE so outer container boxes stay uniform).
    cards_by_n = {
        int(card.attrib["data-n"]): card
        for card in root.iter()
        if card.attrib.get("data-feature") == "packing-card"
    }
    groups = [node for node in root.iter() if node.attrib.get("data-feature") == "square-fills"]
    assert len(groups) == composite.count
    assert {group.attrib["stroke-linejoin"] for group in groups} == {"round"}
    stroke_by_n = {
        n: Decimal(
            next(
                node.attrib["stroke-width"]
                for node in card
                if node.attrib.get("data-feature") == "square-fills"
            )
        )
        for n, card in cards_by_n.items()
    }
    assert stroke_by_n[64] == Decimal("0.42")
    assert stroke_by_n[16] == Decimal("0.84")
    assert stroke_by_n[1] == known_best_builder.SUMMARY_CONTAINER_STROKE
    assert stroke_by_n[100] < stroke_by_n[64]
    assert stroke_by_n[324] == Decimal("0.1867")
    assert all(
        Decimal(0) < width <= known_best_builder.SUMMARY_CONTAINER_STROKE
        for width in stroke_by_n.values()
    )
    outlines = [
        node.attrib["stroke-width"]
        for node in root.iter()
        if node.attrib.get("data-feature") == "container-outline"
    ]
    assert len(outlines) == composite.count
    assert set(outlines) == {"1.15"}
    # The third: every coordinate is rounded to the declared number of decimals.
    decimals = composite.coordinate_decimals
    assert decimals == 3
    lengths = {
        len(number.partition(".")[2])
        for square in squares
        for pair in square.attrib["points"].split(" ")
        for number in pair.split(",")
    }
    assert max(lengths) <= decimals
    # And the drawing says all three in its own metadata, so a copy of the file that
    # travels alone still carries what was left out of it and why.
    metadata = {
        node.attrib["name"]: node.text or ""
        for node in root.iter()
        if node.tag.endswith("}value") and "name" in node.attrib
    }
    assert metadata["physical-columns"] == "35"
    assert metadata["physical-rows"] == "18"
    assert "grid-suffix-second-line-from-row" not in metadata
    assert metadata["grid-suffix-layout"] == "inline"
    assert metadata["physical-row-pitch"] == "287"
    assert metadata["physical-column-pitch"] == "203"
    assert metadata["grid-transition-label-layout"] == "single-line"
    assert metadata["grid-transition-marker-clearance-ratio"] == "0.9"
    assert metadata["grid-transition-marker-outline-gap"] == "39.465"
    assert metadata["square-coordinate-decimals"] == "3"
    assert "atlas/known-best/rendering/n-NNN.svg" in metadata["square-data-attributes"]
    assert "52650" in metadata["square-stroke"]
    # The published figure keeps every one of them, which is what makes the poster's
    # departure a budget decision rather than a change of house style.
    figure_root = ET.fromstring(_committed_composite_svg())
    figure_squares = known_best_builder.summary_square_polygons(figure_root)
    assert len(figure_squares) == 5050
    assert all("data-hue-index" in square.attrib for square in figure_squares)
    # And says nothing about an encoding, because it departs from none: the three keys
    # below appear only on a drawing that had to leave something out. `square-count` is
    # not one of them -- every composite states how many squares it draws.
    figure_metadata = {
        node.attrib["name"] for node in figure_root.iter() if "name" in node.attrib
    }
    assert "square-count" in figure_metadata
    assert figure_metadata.isdisjoint(
        {"square-data-attributes", "square-stroke", "square-coordinate-decimals"}
    )


def test_the_poster_exports_carry_the_source_receipt() -> None:
    """The poster's raster and PDF name the SVG they were drawn from, as the figure's do.

    One raster rather than three, and the same rule: a receipt that is the digest of the
    one drawing is what makes "the PNG matches the PDF" checkable rather than asserted.
    """
    svg_text = _committed_poster_svg()
    expected = hashlib.sha256(svg_text.encode("utf-8")).hexdigest()
    exports = known_best_builder.resolved_composites()[1].rasters

    assert [export.path.name for export in exports] == ["known-best-1-324.png"]
    assert known_best_builder.png_summary_receipt(exports[0].path.read_bytes()) == (
        7497,
        5361,
        expected,
    )
    assert (
        render_composite_pdf.pdf_receipt(
            (ATLAS / "square-packings-324-2026-12-14-7477d6.pdf").read_bytes()
        )
        == expected
    )


def test_the_poster_badges_every_perfect_square_and_counts_them_in_its_legend() -> None:
    """`k = 11..18` join the tiling argument, and the legend counts its own cases.

    The badge is derived, never read from the catalogue's flag: `k**2` unit squares
    exactly tile a `k` by `k` container, so nothing can move. The eight new perfect
    squares are the first cases above 100 to earn it, and they earn the solid glyph --
    the one that means this repository established the property -- while the catalogue's
    two annotations keep the muted one they have on the figure.
    """
    root = ET.fromstring(_committed_poster_svg())
    cards = {
        int(card.attrib["data-n"]): card for card in root.findall(".//svg:g[@data-n]", SVG)
    }

    assert sorted(cards) == list(range(1, 325))
    solid_rigid = sorted(
        n
        for n, card in cards.items()
        for badge in card.findall(".//svg:rect[@data-feature='evidence-badge']", SVG)
        if badge.attrib["data-evidence"] == "known rigid" and badge.attrib["fill"] != "none"
    )
    assert solid_rigid == sorted([k * k for k in range(1, 19)] + [5, 11, 28, 40])
    assert set(solid_rigid) >= {121, 144, 169, 196, 225, 256, 289, 324}

    # The poster was redrawn at v0.6.4 after the merge with main of 20 October 2026 (T-220
    # at 183, think-jh4w), from the current records: T-174's houses, T-195's at 29 and the
    # 19 October houses at 155, 183, 229, 236 and 271 are drawn as adopted.
    cases = {n: build_bound_citations.load_case(n) for n in cards}
    numeric_cases = {
        n
        for n, case in cases.items()
        if not any(
            case["reported_upper_bound"].get(field)
            for field in ("exact_form", "minimal_polynomial", "algebraic_degree")
        )
    }
    exact_cases = set(cards) - numeric_cases
    # 29 is exact since its house moved to PR #622's rational certificate on 17 October,
    # and nine more since T-174's rational houses were adopted the same day.
    assert (len(exact_cases), len(numeric_cases)) == (318, 6)
    for evidence, expected in (
        ("exact value known", exact_cases),
        ("only known numerically", numeric_cases),
    ):
        depicted = {
            n
            for n, card in cards.items()
            if card.find(f".//svg:rect[@data-evidence='{evidence}']", SVG) is not None
        }
        assert depicted == expected

    # The legend counts the poster's own 324 cases, not the corpus and not the figure's
    # hundred. Read the labels by their feature; the poster aligns them at the right
    # edge while the badge glyphs stay centred.
    legend = root.find(".//svg:g[@data-feature='evidence-legend']", SVG)
    assert legend is not None
    labels = [
        "".join(node.itertext())
        for node in legend.findall(".//svg:text[@data-feature='legend-label']", SVG)
    ]
    # The house adoption of 11 October 2026 gave nine cases known only numerically an
    # exact certificate, and its pass of 12 October three more, 181, 271 and 304, whose
    # reported lanes stated no exact form (think-fvz4); the adoption of 17 October gave
    # 29 one, PR #622's rational certificate (T-195), and nine more through T-174's
    # rational houses, drawn since the v0.6.4 redraw of 20 October.
    assert labels == [
        "proved optimal (82 of 324)",
        "exact value known (318 of 324)",
        "only known numerically (6 of 324)",
        "rigid (22 of 324)",
        "colors indicate distinct tilt angles",
        "shade indicates number of full-side contacts",
        "deg is the algebraic degree of that side length",
        "recent result (since August, 2026)",
    ]
    # The grid figure uses the same label construction and counts its own hundred cases.
    figure_legend = ET.fromstring(_committed_composite_svg()).find(
        ".//svg:g[@data-feature='evidence-legend']", SVG
    )
    assert figure_legend is not None
    assert [
        "".join(node.itertext())
        for node in figure_legend.findall(".//svg:text[@data-feature='legend-label']", SVG)
    ][:5] == [
        "proved optimal (50 of 100)",
        "exact value known (98 of 100)",
        "only known numerically (2 of 100)",
        "rigid (14 of 100)",
        "colors indicate distinct tilt angles",
    ]


def test_the_poster_left_the_published_figure_byte_for_byte_where_it_was() -> None:
    """The 1-100 family is not touched, and this is what says so inside pytest.

    The plan's acceptance criterion for the whole expansion is that the published
    figure is byte-identical after it, so the comparison is against the committed
    bytes rather than against a rebuild: a rebuild would agree with a builder that had
    changed the figure in the same way twice.

    Digests rather than the bytes, because the failure has to be readable: two 2.3 MB
    strings compared directly print a diff nobody can use, and what a reader needs to
    know is that the file moved, not where.
    """
    figure = ATLAS / "known-best-1-100.svg"
    committed = subprocess.run(
        ["git", "show", f"HEAD:packing/atlas/known-best/{figure.name}"],
        cwd=ROOT.parent,
        capture_output=True,
        check=False,
    )
    if committed.returncode != 0:  # pragma: no cover - only outside a git checkout
        pytest.skip("the published figure is not readable from git here")

    working = figure.read_bytes()
    assert (len(working), hashlib.sha256(working).hexdigest()) == (
        len(committed.stdout),
        hashlib.sha256(committed.stdout).hexdigest(),
    ), "the published 1-100 figure differs from the committed one"


@pytest.mark.parametrize("scale", [1, 2])
def test_known_best_composite_png_refuses_a_raster_of_the_wrong_size(
    scale: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The receipt names the canvas, so a raster drawn at another size cannot be written.

    The rasters and the PDF are drawn from the same SVG by the same rasteriser, and the
    only thing standing between a resized canvas and a stale export is this check. It
    runs for both scales because the guard compares against the export's own size, and
    a guard that only ever saw the 1x canvas would pass a 2x export that ignored it.
    """
    export = known_best_builder.RasterExport(
        path=tmp_path / f"summary-{scale}x.png",
        scale=scale,
        role="preview",
        manifest_key="png_preview",
        canvas_width=64,
        canvas_height=64,
    )
    wrong_size = cairosvg.svg2png(
        bytestring=b'<svg xmlns="http://www.w3.org/2000/svg" width="8" height="8"/>',
        output_width=8,
        output_height=8,
        background_color="white",
    )
    assert isinstance(wrong_size, bytes)
    monkeypatch.setattr(cairosvg, "svg2png", lambda **_kwargs: wrong_size)

    with pytest.raises(ValueError, match="PNG preview dimensions are 8x8"):
        known_best_builder._update_png_export(export, "<svg/>\n")  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert not export.path.exists()


def _test_png_with_source(image: Image.Image, source_sha256: str) -> bytes:
    metadata = PngImagePlugin.PngInfo()
    metadata.add_text("sqpack-source-svg-sha256", source_sha256)
    with io.BytesIO() as output:
        image.save(output, format="PNG", pnginfo=metadata)
        return output.getvalue()


def test_composite_png_crop_preserves_full_pixels_and_replaces_a_matching_stale_card(
    tmp_path: Path,
) -> None:
    """A matching receipt cannot justify retaining shortened-viewport pixels."""
    export = known_best_builder.RasterExport(
        path=tmp_path / "card.png",
        scale=2,
        role="link-preview",
        manifest_key="png_link_preview_card",
        canvas_width=2,
        canvas_height=3,
        crop_units=2,
    )
    svg_text = '<svg xmlns="http://www.w3.org/2000/svg" width="2" height="3"/>\n'
    digest = hashlib.sha256(svg_text.encode()).hexdigest()
    colors = (
        (255, 0, 0),
        (0, 255, 0),
        (0, 0, 255),
        (255, 255, 0),
        (255, 0, 255),
        (0, 255, 255),
    )
    full = Image.new("RGB", (4, 6))
    full.putdata([color for color in colors for _ in range(4)])
    full_png = _test_png_with_source(full, digest)
    cropped = known_best_builder.png_export_bytes(export, svg_text, full_png=full_png)
    assert known_best_builder.png_summary_receipt(cropped) == (4, 4, digest)
    with Image.open(io.BytesIO(cropped)) as card:
        assert card.convert("RGB").tobytes() == bytes(
            channel for color in colors[:4] for _ in range(4) for channel in color
        )
    stale = _test_png_with_source(Image.new("RGB", (4, 4), "white"), digest)
    export.path.write_bytes(stale)
    assert known_best_builder.png_summary_receipt(stale) == (4, 4, digest)
    update = known_best_builder._update_png_export  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    update(export, svg_text, full_png=full_png)
    assert export.path.read_bytes() == cropped
    # A fixed old timestamp makes rewriting identical bytes observable without a sleep.
    os.utime(export.path, ns=(0, 0))
    update(export, svg_text, full_png=full_png)
    assert export.path.read_bytes() == cropped
    assert export.path.stat().st_mtime_ns == 0


@pytest.mark.parametrize("mismatch", ["dimensions", "receipt"])
def test_composite_png_crop_refuses_a_mismatched_full_source(
    mismatch: str, tmp_path: Path
) -> None:
    export = known_best_builder.RasterExport(
        path=tmp_path / "card.png",
        scale=2,
        role="link-preview",
        manifest_key="png_link_preview_card",
        canvas_width=2,
        canvas_height=3,
        crop_units=2,
    )
    svg_text = "<svg/>\n"
    source = svg_text if mismatch == "dimensions" else "<svg id='another-source'/>\n"
    digest = hashlib.sha256(source.encode()).hexdigest()
    full = Image.new("RGB", (4, 5) if mismatch == "dimensions" else (4, 6))
    full_png = _test_png_with_source(full, digest)
    retained = b"previously retained card"
    export.path.write_bytes(retained)
    with pytest.raises(ValueError, match="crop source dimensions or SVG receipt"):
        known_best_builder._update_png_export(export, svg_text, full_png=full_png)  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert export.path.read_bytes() == retained


def test_known_best_atlas_check_reports_the_pdf_export_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One `--check` covers the whole composite family, the PDF included.

    `render_composite_pdf` owns the page and keeps its own check, but a reader who
    runs the atlas check should not be told three of four exports are current and
    left to discover the fourth by running a second command. The three states that
    matter are pinned here: absent, present with a receipt naming another SVG, and
    present with the right one.
    """
    svg_text = "<svg/>\n"
    digest = hashlib.sha256(svg_text.encode("utf-8")).hexdigest()
    canvas = known_best_builder.PRIMARY_COMPOSITE
    monkeypatch.setattr(render_composite_pdf, "ATLAS_ROOT", tmp_path)
    pdf = render_composite_pdf.composite_pdf(canvas.spec.stem)
    assert pdf == tmp_path / "square-packings-100-2026-12-14-7477d6.pdf"
    report = known_best_builder._composite_pdf_problems  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001

    def problems(text: str) -> list[str]:
        return report(canvas, text)

    assert problems(svg_text) == [
        "missing atlas/known-best/square-packings-100-2026-12-14-7477d6.pdf"
    ]

    pdf.write_bytes(
        b"%PDF-1.5\n%%EOF\n%" + render_composite_pdf.PDF_SOURCE_KEY + b": " + b"0" * 64 + b"\n"
    )
    assert problems(svg_text) == [
        (
            "missing or stale atlas/known-best/square-packings-100-2026-12-14-7477d6.pdf "
            "export receipt"
        )
    ]

    pdf.write_bytes(
        b"%PDF-1.5\n%%EOF\n%"
        + render_composite_pdf.PDF_SOURCE_KEY
        + b": "
        + digest.encode("ascii")
        + b"\n"
    )
    assert problems(svg_text) == []


def _figure_entries() -> dict[int, dict]:
    record = json.loads(
        (ROOT / "atlas/known-best/composite-figure.json").read_text(encoding="utf-8")
    )
    return {entry["n"]: entry for entry in record["figure"]["entries"]}


def _frontier_rigidity(n: int) -> dict | None:
    text = (ROOT / f"frontier/n-{n:03d}.md").read_text(encoding="utf-8")
    return yaml.safe_load(text.split("---", 2)[1])["packing"]["rigidity"]


def test_the_figure_never_claims_a_rigidity_its_record_does_not_carry() -> None:
    """`D-385`: the figure decided this from `n` and never opened the record.

    A module-level set of the four packings the catalogue annotates "Rigid." earned the
    same solid glyph as the ten derived from an exact tiling, so a source's word and a
    first-party argument rendered identically. This is `D-354`'s split failing to reach
    the figure lane, and the assertion below is the line that was missing.
    """
    for n, entry in _figure_entries().items():
        established = entry["rigidity"]["state"] == "established"
        block = _frontier_rigidity(n)
        carried = block is not None and block["property"] == "locally-rigid"
        assert established == carried, (
            f"n={n}: figure says {entry['rigidity']['state']} while the frontier record "
            f"says {None if block is None else block['property']}"
        )


def test_known_rigid_keeps_verified_and_catalogue_assurance_distinct_in_metadata() -> None:
    """The one dark R keeps the source assertion distinct from a verified proof.

    Existing established/catalogue totals remain separate assurance metadata while the
    printed known-rigid count includes both. An undetermined repository assessment is
    never restated as an independently verified local-rigidity proof.
    """
    record = json.loads(
        (ROOT / "atlas/known-best/composite-figure.json").read_text(encoding="utf-8")
    )
    entries = {entry["n"]: entry for entry in record["figure"]["entries"]}
    annotated = sorted(
        n for n, e in entries.items() if e["rigidity"]["basis"] == "catalogue-annotation"
    )

    assert annotated == [40]
    assert record["figure"]["totals"]["rigidity_catalogue_annotated"] == len(annotated)
    # The 1-100 figure's legend counts its own cases, whatever the corpus has grown to.
    composite = next(
        c for c in record["figure"]["composites"] if c["stem"] == "known-best-1-100"
    )
    assert composite["totals"]["rigidity_catalogue_annotated"] == len(annotated)
    assert composite["totals"]["rigidity_established"] == 13
    assert composite["totals"]["rigidity_known"] == 14
    assert record["figure"]["totals"]["rigidity_known"] == 22
    for n in annotated:
        entry = entries[n]
        assert entry["rigidity"]["state"] == "not-established"
        rigid_badges = [badge for badge in entry["badges"] if badge["glyph"] == "R"]
        assert entry["rigidity"]["known_rigid"] is True
        assert [badge["style"] for badge in rigid_badges] == ["solid"]
        assert [badge["meaning"] for badge in rigid_badges] == ["known rigid"]

    # n=11 is the case the old rule under-credited: its rigidity is ours, not Kingbird's.
    assert entries[11]["rigidity"]["basis"] == "first-party-argument"
    assert [b["style"] for b in entries[11]["badges"] if b["glyph"] == "R"] == ["solid"]


def test_only_the_bound_numeral_carries_the_new_result_accent() -> None:
    """Only the bound value takes the recent-result accent.

    Splitting the colored runs must preserve the separating space for text readers.
    """
    root = ET.fromstring(_committed_composite_svg())
    record = json.loads((ATLAS / "composite-figure.json").read_text(encoding="utf-8"))

    accented: list[str] = []
    plain: list[str] = []
    for node in root.findall(".//svg:text[@data-feature='lower-bound']", SVG):
        assert node.attrib["fill"] == known_best_builder.SUMMARY_SMALL_FILL
        marked = [
            span
            for span in node.findall("svg:tspan", SVG)
            if span.attrib.get("fill") == FIRST_PARTY_ACCENT_COLOR
        ]
        assert len(marked) <= 1
        line = "".join(node.itertext())
        assert re.fullmatch(r"s\(\d+\) \u2265 [0-9.]+", line), line
        if not marked:
            plain.append(line)
            continue
        accented.append(line)
        value = marked[0].text or ""
        assert re.fullmatch(r"[0-9.]+", value), value
        assert line.endswith(" " + value), line

    # Proved cases such as s(32) = 6 state equality and omit the lower-bound line.
    drawn = [
        entry
        for entry in record["figure"]["entries"]
        if entry["n"] <= 100 and entry["lower"]["shown"]
    ]
    expected_accented = [
        entry["lower"]["display"] for entry in drawn if entry["lower"]["recent_result"]
    ]
    expected_plain = [
        entry["lower"]["display"] for entry in drawn if not entry["lower"]["recent_result"]
    ]
    # The count is the current record's, so it is held while the figure shows the pinned
    # data. A figure that trails the pin shows the count of the data it was drawn from
    # (`sqpack.release`, rule 5), and `--check-composites` lists the cards that differ.
    identity = known_best_builder.retained_identity(_committed_composite_svg())
    if identity.current or not COMPOSITES_MAY_TRAIL:
        assert len(accented) == len(expected_accented)
        assert set(accented) == set(expected_accented)
        assert len(plain) == len(expected_plain)
        assert set(plain) == set(expected_plain)


def test_check_refuses_a_data_layer_that_would_write_a_composite(monkeypatch) -> None:
    """Negative control for check(): a composite among the data layer's outputs is refused."""
    canvas = known_best_builder.COMPOSITES[0]
    relative = known_best_builder._relative(canvas.svg_path)  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    manifest = {
        "atlas": {
            "range": known_best_builder.range_record(known_best_builder.CORPUS),
            "entries": [],
        }
    }
    monkeypatch.setattr(
        known_best_builder,
        "expected_outputs",
        lambda _workers=1: ({canvas.svg_path: "<svg/>"}, manifest),
    )
    monkeypatch.setattr(
        known_best_builder,
        "composite_findings",
        lambda *_args, **_kwargs: known_best_builder.CompositeFindings((), ()),
    )
    with pytest.raises(ValueError, match="known-best atlas drift") as refused:
        known_best_builder.check()
    assert f"the data layer would write the composite {relative}" in str(refused.value)


def test_fast_composite_check_rejects_a_stale_bound_label(monkeypatch) -> None:
    canvas = known_best_builder.CompositeCanvas(
        CompositeSpec(first_n=18, last_n=18, columns=1, stem="synthetic")
    )
    expected_lower = "s(18) ≥ 4.679"
    monkeypatch.setattr(
        known_best_builder,
        "_figure_entries",
        lambda: {
            18: {
                "side": {"display": "s(18) ≤ 4.822876"},
                "lower": {"display": expected_lower, "shown": True},
            }
        },
    )
    root = ET.fromstring(
        """<svg xmlns="http://www.w3.org/2000/svg">
        <g data-feature="packing-card" data-n="18">
          <text data-feature="packing-label">18</text>
          <text data-feature="side-bound">s(18) ≤ 4.822876</text>
          <text data-feature="lower-bound">s(18) ≥ 4.67</text>
        </g>
        </svg>"""
    )

    expected = (
        "atlas/known-best/synthetic.svg n=18 lower-bound is "
        "('s(18) ≥ 4.67',); expected ('s(18) ≥ 4.679',)"
    )
    problems = known_best_builder._composite_label_problems(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        canvas, root
    )
    assert problems == [expected]

    lower = next(
        node
        for node in root.iter("{http://www.w3.org/2000/svg}text")
        if node.attrib.get("data-feature") == "lower-bound"
    )
    lower.text = expected_lower
    assert not known_best_builder._composite_label_problems(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        canvas, root
    )


def test_fast_composite_check_rejects_a_stamp_that_is_not_the_composites_own() -> None:
    """A composite's footer and dateline are held to the record of what it was drawn from.

    They used to be held to the pin, which is why re-pinning the data revision meant
    redrawing the posters. The record is the drawing's own, so a re-pin leaves both
    right, and a footer naming any other data is still caught without a rebuild.
    """
    canvas = known_best_builder.CompositeCanvas(
        CompositeSpec(first_n=18, last_n=18, columns=1, stem="synthetic")
    )
    identity = known_best_builder.CompositeIdentity("1" * 40, "2026-09-28", INFOGRAPHIC_VERSION)
    assert identity.dateline == "Including new results (September 28, 2026)"
    assert identity.stamp == infographic_edition_at("1" * 40)
    assert not identity.current
    root = ET.fromstring(
        f"""<svg xmlns="http://www.w3.org/2000/svg">
        <text data-feature="release-stamp">{INFOGRAPHIC_VERSION}-000000</text>
        </svg>"""
    )

    problems = known_best_builder._composite_edition_problems(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        canvas, root, identity
    )
    expected = (
        f"atlas/known-best/synthetic.svg release-stamp is ('{INFOGRAPHIC_VERSION}-000000',); "
        f"expected ({identity.poster_stamp!r},)"
    )
    assert problems == [expected]

    footer = next(
        node
        for node in root.iter("{http://www.w3.org/2000/svg}text")
        if node.attrib.get("data-feature") == "release-stamp"
    )
    footer.text = identity.poster_stamp
    assert not known_best_builder._composite_edition_problems(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        canvas, root, identity
    )


@pytest.mark.parametrize("triangle", [False, True])
@pytest.mark.parametrize(
    ("data_date", "formatted_date"),
    [("2026-10-08", "October 8, 2026"), ("2026-09-28", "September 28, 2026")],
)
def test_composite_identity_checks_each_modes_visible_date_and_edition(
    *, triangle: bool, data_date: str, formatted_date: str
) -> None:
    placement = (
        known_best_builder.CompositePlacement.square_bound_triangle
        if triangle
        else known_best_builder.CompositePlacement.row_major
    )
    canvas = known_best_builder.CompositeCanvas(
        CompositeSpec(1, 1, 1, "synthetic", placement=placement)
    )
    identity = known_best_builder.CompositeIdentity("1" * 40, data_date, INFOGRAPHIC_VERSION)
    assert identity.formatted_date == formatted_date
    assert identity.poster_stamp == f"{formatted_date} · {identity.stamp}"
    root = ET.Element(f"{{{SVG['svg']}}}svg")
    footer = ET.SubElement(root, f"{{{SVG['svg']}}}text", {"data-feature": "release-stamp"})
    correct = identity.poster_stamp
    footer.text = correct
    check = known_best_builder._composite_edition_problems  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert check(canvas, root, identity) == []
    root.remove(footer)
    assert any("release-stamp is ()" in problem for problem in check(canvas, root, identity))
    root.append(footer)
    duplicate = ET.SubElement(root, f"{{{SVG['svg']}}}text", {"data-feature": "release-stamp"})
    duplicate.text = correct
    assert any("release-stamp" in problem for problem in check(canvas, root, identity))
    root.remove(duplicate)
    footer.text = (
        f"{identity.stamp} · January 1, 2000"
        if triangle
        else f"{identity.stamp} · {formatted_date}"
    )
    assert any("release-stamp" in problem for problem in check(canvas, root, identity))
    footer.text = correct
    ET.SubElement(
        root, f"{{{SVG['svg']}}}text", {"data-feature": "release"}
    ).text = identity.dateline
    assert len(check(canvas, root, identity)) == 1
    assert "expected ()" in check(canvas, root, identity)[0]


def test_the_version_leaves_out_the_stamped_composites_the_video_code_and_docs() -> None:
    """What `sqpack.release` does not count as data is what the stamp would chase.

    Each composite and every export drawn from it carries the version, so each must be
    outside the data or re-stamping it would be a data commit; anything else left out
    is data the version stops seeing. Two other kinds are left out, and neither is data:
    the video spikes, which are code, and the prose on how a record is written or drawn --
    the registers' own READMEs and the figure playbook. `e560571f2` edited
    `frontier/README.md` alone and moved the version every artifact prints (2026-09-22),
    and `6f6bc89ec` did the same with the playbook's legend counts; each would have
    re-stamped the atlas over a documentation change.
    """

    def tracked(*pathspec: str) -> set[str]:
        listed = subprocess.run(
            ("git", "-C", str(REPOSITORY), "ls-files", "--", *pathspec),
            capture_output=True,
            text=True,
            check=False,
        )
        if listed.returncode != 0:
            pytest.skip(listed.stderr.strip() or "git cannot list tracked files here")
        return set(listed.stdout.split())

    left_out = tracked(*DATA_PATHS) - tracked(*data_pathspec())
    family = set()
    for canvas in known_best_builder.COMPOSITES:
        stem = canvas.spec.stem
        family.add(canvas.svg_path)
        family.update(export.path for export in canvas.rasters)
        family.add(render_composite_pdf.composite_pdf(stem))
    stamped = {path.resolve().relative_to(REPOSITORY).as_posix() for path in family}
    video = "packing/atlas/known-best/video/"
    docs = {
        "packing/frontier/README.md",
        "packing/atlas/known-best/README.md",
        "packing/atlas/known-best/figure-playbook.md",
    }
    assert {path for path in left_out if not path.startswith(video) and path not in docs} == (
        stamped
    )
    assert any(path.startswith(video) for path in left_out)
    # The three are tracked, so leaving them out is a rule about them and not a typo.
    assert docs <= left_out


def _unitsquare_digests() -> dict[int, str]:
    release = json.loads(UNITSQUARE_RESULTS.read_text(encoding="utf-8"))
    return {int(record["n"]): str(record["svg_sha256"]) for record in release["results"]}


def _case(n: int, side: str, source_key: str) -> known_best_builder.FrontierCase:
    return known_best_builder.FrontierCase(
        n=n,
        side=side,
        path=ROOT / f"frontier/n-{n:03d}.md",
        text="",
        reported_source_key=source_key,
    )


def _plan_for(
    case: known_best_builder.FrontierCase,
    catalogue: dict[int, tuple[str, int, tuple[int, ...]]] | None = None,
) -> known_best_builder.SourcePlan:
    """The builder's own source selection, which is what these three cases are about."""
    select = (
        known_best_builder._source_plan  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    )
    return select(case, catalogue or {}, _unitsquare_digests())


def test_a_unitsquare_case_is_chosen_by_its_record_rather_than_by_its_number() -> None:
    # The selector used to be the literal set {68, 69}. It is now what the record says
    # its bound came from, so a case joins the UnitSquare layer by being sourced there.
    # n = 103 is one of the four the prospective collection already retains, and it has
    # to resolve to those retained bytes rather than to a copy under this collection.
    plans = {
        n: _plan_for(_case(n, side, "[UnitSquare 2026]"))
        for n, side in ((68, "8.8033830747161083"), (103, "10.4783914611164"))
    }

    assert {n: plan.kind for n, plan in plans.items()} == {
        68: "unitsquare-rendering",
        103: "unitsquare-rendering",
    }
    assert plans[68].path == ROOT / "resources/web/known-best-packings/unitsquare/n068.svg"
    assert plans[103].path == ROOT / "resources/web/prospective-packings/unitsquare/n103.svg"
    assert plans[103].upstream_declared_sha256 == _unitsquare_digests()[103]


def test_a_packet_case_is_drawn_from_the_packets_retained_facts() -> None:
    # n = 211 was the grid until Joost de Winter's packing; a record naming his packet's
    # key moves the case onto that packet's facts, and a count the packet does not hold
    # is refused rather than sent back to the catalogue.
    key = "[de Winter n211 2026-09-16]"
    plan = _plan_for(_case(211, "14.99796070496771500150", key))
    assert plan.kind == "packet-derived-facts"
    assert plan.path == (
        ROOT / "resources/web/de-winter-square-packing-211-2026-09-16/facts/n-211.yaml"
    )
    assert plan.url.endswith("/n211__record.json")
    with pytest.raises(ValueError, match="retains no facts"):
        _plan_for(_case(212, "14.99", key))


def test_a_record_naming_the_release_the_release_does_not_carry_is_refused() -> None:
    with pytest.raises(ValueError, match="omits its SVG digest"):
        _plan_for(_case(107, "10.84666719284348", "[UnitSquare 2026]"))


def test_a_catalogue_case_is_unaffected_by_the_unitsquare_selector() -> None:
    catalogue = {71: ("square-71.svg", 71, (71,))}

    plan = _plan_for(_case(71, "8.9440715575703155", "[Kingbird 2026]"), catalogue)

    assert plan.kind == "kingbird-derived-facts"
    assert plan.url == "https://kingbird.myphotos.cc/packing/square-71.svg"


@pytest.mark.parametrize("n", refinement_houses.NUMBERS)
def test_each_refinement_atlas_source_binds_full_private_custody(n: int) -> None:
    entry = next(
        row
        for row in json.loads(known_best_builder.MANIFEST.read_text())["atlas"]["entries"]
        if row["n"] == n
    )
    _assert_witness_agrees_with_entry(entry, {})


@pytest.mark.parametrize(
    "scenario",
    [
        "unselected-source",
        "unselected-figure",
        "missing-figure-entry",
        "duplicate-figure-entry",
        "selected-build",
        "serialization",
        "success",
    ],
)
def test_selected_refresh_publishes_only_after_all_preflight_checks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, scenario: str
) -> None:
    packing = tmp_path / "packing"
    witness_root = packing / "witnesses/known-best"
    render_root = packing / "atlas/known-best/rendering"
    manifest_path = packing / "atlas/known-best/manifest.json"
    source_path = packing / "atlas/known-best/sources.json"
    figure_path = packing / "atlas/known-best/composite-figure.json"
    plans = {
        n: known_best_builder.SourcePlan("exact-grid", packing / "grids", "", n, (n,))
        for n in range(1, 5)
    }
    cases: dict[int, known_best_builder.BuiltCase] = {}
    manifest_entries = []
    for case in known_best_builder.retained_cases(range(1, 5)):
        n = case.frontier.n
        frontier = known_best_builder.FrontierCase(
            n, case.frontier.side, packing / f"frontier/n-{n:03d}.md", case.frontier.text, ""
        )
        cases[n] = known_best_builder.BuiltCase(
            frontier, plans[n], case.witness, case.witness_text, case.rendering_text
        )
        manifest_entries.append(
            {
                "n": n,
                "reported_side": frontier.side,
                "source": {"kind": "exact-grid", "path": "grids"},
            }
        )
        for path, text in (
            (frontier.path, frontier.text),
            (witness_root / f"n-{n:03d}.yaml", case.witness_text),
            (render_root / f"n-{n:03d}.svg", case.rendering_text),
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    figure = {
        "figure": {
            "generated_by": "retained",
            "entries": [
                {"n": n, "side": {"display": cases[n].frontier.side}} for n in range(1, 5)
            ],
        }
    }
    manifest_path.write_text(json.dumps({"atlas": {"entries": manifest_entries}}))
    source_path.write_text('{"sources": "retained"}')
    figure_path.write_text(json.dumps(figure))
    before = {path: path.read_bytes() for path in packing.rglob("*") if path.is_file()}
    prospective = copy.deepcopy(figure)
    prospective["figure"]["generated_by"] = "refreshed-global-header"
    prospective["figure"]["entries"][0]["selected_update"] = True
    if scenario == "unselected-source":
        plans[2] = known_best_builder.SourcePlan(
            "packet-derived-facts", packing / "grids", "", 2, (2,)
        )
    if scenario == "unselected-figure":
        prospective["figure"]["entries"][1]["side"]["display"] = "1.999"
    if scenario == "missing-figure-entry":
        prospective["figure"]["entries"].pop()
    if scenario == "duplicate-figure-entry":
        prospective["figure"]["entries"][-1]["n"] = 3
    monkeypatch.setattr(known_best_builder, "CORPUS", CorpusRange(1, 4))
    monkeypatch.setattr(known_best_builder, "ROOT", packing)
    monkeypatch.setattr(known_best_builder, "REPOSITORY_ROOT", tmp_path)
    monkeypatch.setattr(known_best_builder, "MANIFEST", manifest_path)
    monkeypatch.setattr(known_best_builder, "SOURCE_MANIFEST", source_path)
    monkeypatch.setattr(known_best_builder, "WITNESS_ROOT", witness_root)
    monkeypatch.setattr(known_best_builder, "RENDER_ROOT", render_root)
    monkeypatch.setattr(known_best_builder, "clear_build_caches", lambda: None)
    monkeypatch.setattr(known_best_builder, "source_plans", lambda: plans)
    monkeypatch.setattr(known_best_builder, "_frontier_case", lambda n: cases[n].frontier)
    monkeypatch.setattr(known_best_builder, "resolved_composites", lambda _entries: ())
    monkeypatch.setattr(
        known_best_builder, "_source_index", lambda _plans: {"sources": "updated"}
    )
    monkeypatch.setattr(build_composite_figure_data, "RECORD", figure_path)
    monkeypatch.setattr(
        build_composite_figure_data, "build_record", lambda **_kwargs: prospective
    )

    def selected_build(
        numbers: Sequence[int], workers: int
    ) -> list[known_best_builder.BuiltCase]:
        assert list(numbers) == [1]
        assert workers == 1
        if scenario == "selected-build":
            raise ValueError("selected witness is invalid")
        original = cases[1]
        witness = copy.deepcopy(original.witness)
        witness["id"] = "selected-rebuilt"
        return [
            known_best_builder.BuiltCase(
                original.frontier,
                original.source,
                witness,
                original.witness_text + "\n# refreshed selected witness\n",
                original.rendering_text + "\n<!-- refreshed selected rendering -->\n",
            )
        ]

    monkeypatch.setattr(known_best_builder, "built_cases", selected_build)
    if scenario == "serialization":

        def reject_frontier(case: known_best_builder.FrontierCase, witness_id: str) -> str:
            assert case.n == 1
            assert witness_id == "selected-rebuilt"
            raise ValueError("selected frontier serialization failed")

        monkeypatch.setattr(known_best_builder, "_frontier_with_witness", reject_frontier)
    if scenario != "success":
        messages = {
            "unselected-source": "unselected n=2 changed",
            "unselected-figure": "unselected figure n=2 changed",
            "missing-figure-entry": "requires a complete derived figure corpus",
            "duplicate-figure-entry": "requires a complete derived figure corpus",
            "selected-build": "selected witness is invalid",
            "serialization": "selected frontier serialization failed",
        }
        with pytest.raises(ValueError, match=messages[scenario]):
            known_best_builder.update_selected([1])
        after = {path: path.read_bytes() for path in packing.rglob("*") if path.is_file()}
        assert after == before
    else:
        known_best_builder.update_selected([1])
        after = {path: path.read_bytes() for path in packing.rglob("*") if path.is_file()}
        changed = {path for path in after if after[path] != before[path]}
        assert changed == {
            figure_path,
            manifest_path,
            source_path,
            cases[1].frontier.path,
            witness_root / "n-001.yaml",
            render_root / "n-001.svg",
        }
        assert json.loads(figure_path.read_text()) == prospective
        entries = json.loads(manifest_path.read_text())["atlas"]["entries"]
        assert entries[1:] == manifest_entries[1:]
        assert entries[0]["witness"]["id"] == "selected-rebuilt"


def test_poster_credits_order_supported_author_dates_without_redating_inherited_finders(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sources = {
        "recent": build_bound_citations.Source(
            "recent", ("Recent",), 2026, "GitHub", dated=date(2026, 10, 7)
        ),
        "day": build_bound_citations.Source(
            "day", ("Day",), 2026, "GitHub", dated=date(2026, 1, 2)
        ),
        "year": build_bound_citations.Source("year", ("Year",), 2026, "Catalogue"),
        "other": build_bound_citations.Source(
            "other", ("Unrelated",), 2026, "GitHub", dated=date(2026, 10, 8)
        ),
        "fallback": build_bound_citations.Source(
            "fallback", ("Fallback",), 1995, "GitHub", dated=date(1995, 3, 1)
        ),
    }
    cases = {
        1: {
            "found_by": ["Old"],
            "found_year": 1979,
            "improved_by": ["Recent"],
            "source_key": "recent",
        },
        2: {"found_by": ["Day"], "found_year": 2026, "source_key": "day"},
        3: {"found_by": ["Year"], "found_year": 2026, "source_key": "year"},
        4: {"found_by": ["Unknown"], "source_key": "other"},
        5: {"source_key": "fallback"},
        6: {
            "found_by": ["Old"],
            "found_year": 1980,
            "source_key": "other",
            "retrieved": "2099-12-31",
        },
    }
    register = build_bound_citations.Register(
        evidence={},
        results=[],
        sources=sources,
        names={name: name for name in ("Old", "Recent", "Day", "Year", "Unknown")},
    )
    monkeypatch.setattr(build_bound_citations, "load_register", lambda: register)
    monkeypatch.setattr(
        build_bound_citations, "load_case", lambda n: {"reported_upper_bound": cases[n]}
    )
    monkeypatch.setattr(
        build_bound_citations,
        "upper_citation",
        lambda n, _case, _register: {
            "source_key": cases[n]["source_key"],
            "text": "retained citation",
        },
    )
    read_credits = known_best_builder._poster_packing_credits  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    wrap = known_best_builder._poster_credit_lines  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    read_credits.cache_clear()
    try:
        packing_credits = read_credits(1, 6)
        dates = {
            name: supported for credit in packing_credits for name, supported in credit.dates
        }
        assert {
            supported
            for credit in packing_credits
            for name, supported in credit.dates
            if name == "Old"
        } == {1979, 1980}
        assert dates["Recent"] == date(2026, 10, 7)
        assert dates["Day"] == 2026
        assert dates["Year"] == 2026
        assert dates["Fallback"] == date(1995, 3, 1)
        assert "Unknown" not in dates
        printed = (
            " ".join(wrap(packing_credits))
            .removeprefix("Best packings due to ")
            .removesuffix(".")
        )
        assert printed.split(", ") == ["Old", "Fallback", "Day", "Recent", "Year", "Unknown"]
    finally:
        read_credits.cache_clear()


@pytest.fixture
def prospective_atlas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """Copy three real grid cases; only the selected case's display spelling will change."""
    packing = tmp_path / "packing"
    corpus = CorpusRange(12, 14)
    retained_manifest = json.loads(known_best_builder.MANIFEST.read_text())
    retained_manifest["atlas"]["entries"] = [
        entry for entry in retained_manifest["atlas"]["entries"] if entry["n"] in corpus.numbers
    ]
    retained_figure = json.loads(build_composite_figure_data.RECORD.read_text())
    retained_figure["figure"]["entries"] = [
        entry for entry in retained_figure["figure"]["entries"] if entry["n"] in corpus.numbers
    ]
    copies = {
        packing / "atlas/known-best/manifest.json": json.dumps(retained_manifest),
        packing / "atlas/known-best/composite-figure.json": json.dumps(retained_figure),
        packing / "resources/web/known-best-packings/sources.json": (
            known_best_builder.SOURCE_MANIFEST.read_text()
        ),
    }
    for n in corpus.numbers:
        for relative in (
            f"frontier/n-{n:03d}.md",
            f"witnesses/known-best/n-{n:03d}.yaml",
            f"atlas/known-best/rendering/n-{n:03d}.svg",
        ):
            copies[packing / relative] = (known_best_builder.ROOT / relative).read_text()
    for path, text in copies.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    for module in (known_best_builder, build_composite_figure_data):
        monkeypatch.setattr(module, "CORPUS", corpus)
        monkeypatch.setattr(module, "COMPOSITES", ())
        monkeypatch.setattr(module, "ROOT", packing)
        monkeypatch.setattr(module, "FRONTIER", packing / "frontier")
    monkeypatch.setattr(known_best_builder, "REPOSITORY_ROOT", tmp_path)
    monkeypatch.setattr(
        known_best_builder, "MANIFEST", packing / "atlas/known-best/manifest.json"
    )
    monkeypatch.setattr(
        known_best_builder,
        "SOURCE_MANIFEST",
        packing / "resources/web/known-best-packings/sources.json",
    )
    monkeypatch.setattr(known_best_builder, "WITNESS_ROOT", packing / "witnesses/known-best")
    monkeypatch.setattr(
        known_best_builder, "RENDER_ROOT", packing / "atlas/known-best/rendering"
    )
    monkeypatch.setattr(
        build_composite_figure_data,
        "RECORD",
        packing / "atlas/known-best/composite-figure.json",
    )
    monkeypatch.setattr(rigidity_status, "MANIFEST", known_best_builder.MANIFEST)
    monkeypatch.setattr(
        known_best_builder,
        "composite_findings",
        lambda: known_best_builder.CompositeFindings((), ()),
    )
    rigidity_status.load_context.cache_clear()
    known_best_builder.clear_build_caches()
    try:
        yield packing
    finally:
        rigidity_status.load_context.cache_clear()
        known_best_builder.clear_build_caches()


@pytest.mark.parametrize("selected", [False, True], ids=["complete", "selected"])
@pytest.mark.parametrize("defect", [None, "geometry", "assessment", "catalogue"])
def test_refresh_uses_prospective_geometry_before_publishing_any_record(
    prospective_atlas: Path, *, selected: bool, defect: str | None
) -> None:
    packing = prospective_atlas
    retained_context = rigidity_status.load_context()
    assert retained_context.entries[13]["reported_side"] == "4.0"
    frontier = packing / "frontier/n-013.md"
    text = frontier.read_text()
    old = "  reported_upper_bound:\n    value: '4.0'"
    assert text.count(old) == 1
    text = text.replace(old, "  reported_upper_bound:\n    value: '4'")
    if defect == "geometry":
        text = text.replace(
            "  reported_upper_bound:\n    value: '4'",
            ("  reported_upper_bound:\n    value: '3.5'"),
        )
    elif defect == "assessment":
        text = text.replace("    property: not-rigid", "    property: locally-rigid")
        text = text.replace("    assurance: numerically-checked", "    assurance: verified")
        text = text.replace(
            "    method: numerical-multiprecision", "    method: exact-algebraic"
        )
    elif defect == "catalogue":
        text = text.replace("    catalogue_rigid: not-stated", "    catalogue_rigid: rigid")
    frontier.write_text(text)
    before = {path: path.read_bytes() for path in packing.rglob("*") if path.is_file()}

    refresh = (
        partial(known_best_builder.update_selected, [13])
        if selected
        else known_best_builder.update
    )
    if defect is not None:
        expected = {
            "geometry": "source side 4 disagrees with frontier 3.5",
            "assessment": "verified rigidity requires at least one verified evidence",
            "catalogue": "no source assertion matching the selected geometry",
        }
        with pytest.raises(ValueError, match=expected[defect]):
            refresh()
        assert {
            path: path.read_bytes() for path in packing.rglob("*") if path.is_file()
        } == before
        assert rigidity_status.load_context() is retained_context
        return

    refresh()
    manifest = json.loads(known_best_builder.MANIFEST.read_text())
    entries = {entry["n"]: entry for entry in manifest["atlas"]["entries"]}
    assert entries[13]["reported_side"] == "4"
    figure = json.loads(build_composite_figure_data.RECORD.read_text())["figure"]
    figures = {entry["n"]: entry for entry in figure["entries"]}
    assert figures[13]["side"]["value"] == "4"
    assert figures[13]["rigidity"]["assessed_geometry"]["reported_side"] == "4"
    old_figure = json.loads(before[build_composite_figure_data.RECORD])["figure"]
    old_figures = {entry["n"]: entry for entry in old_figure["entries"]}
    assert figures[13]["rigidity"]["assessments"] == old_figures[13]["rigidity"]["assessments"]
    assert not figures[13]["rigidity"]["known_rigid"]
    assert figures[13]["lower"] == old_figures[13]["lower"]
    assert figures[13]["exactness"] == old_figures[13]["exactness"]
    assert figures[13]["optimality"] == old_figures[13]["optimality"]
    for n in (12, 13, 14):
        for relative in (
            f"witnesses/known-best/n-{n:03d}.yaml",
            f"atlas/known-best/rendering/n-{n:03d}.svg",
        ):
            path = packing / relative
            assert path.read_bytes() == before[path]
        if n != 13:
            assert entries[n] == retained_context.entries[n]
            assert figures[n] == old_figures[n]
            path = packing / f"frontier/n-{n:03d}.md"
            assert path.read_bytes() == before[path]
    fresh_context = rigidity_status.load_context()
    assert fresh_context is not retained_context
    assert fresh_context.entries[13]["reported_side"] == "4"
    assert rigidity_status.rigidity_metadata(
        13, yaml.safe_load(frontier.read_text().split("---", 2)[1])["packing"]
    ) == {
        key: figures[13]["rigidity"][key]
        for key in ("known_rigid", "assessed_geometry", "assessments")
    }


def _print_text_ink_bounds(node: ET.Element) -> tuple[float, float]:
    atlas_print_font.register_print_fonts()
    atlas_print_font.verify_cairo_face()
    context = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None))
    options = cairo.FontOptions()
    options.set_hint_metrics(cairo.HINT_METRICS_OFF)
    context.set_font_options(options)
    context.select_font_face(
        node.attrib["font-family"].split(",")[0],
        cairo.FONT_SLANT_NORMAL,
        cairo.FONT_WEIGHT_BOLD,
    )
    context.set_font_size(float(node.attrib["font-size"]))
    _x, top, _width, height, _advance, _dy = context.text_extents("".join(node.itertext()))
    baseline = float(node.attrib["y"])
    return baseline + top, baseline + top + height


@pytest.fixture
def without_host_arial(monkeypatch: pytest.MonkeyPatch) -> None:
    """Simulate missing host Arial/Helvetica while retaining the real native renderer."""
    select = cairo.Context.select_font_face

    def unavailable_host_font(context, family, slant, weight):
        if family in {"Arial", "Helvetica"}:
            family = "Unprovisioned Atlas Host Font"
        return select(context, family, slant, weight)

    monkeypatch.setattr(cairo.Context, "select_font_face", unavailable_host_font)


@pytest.mark.parametrize("data_date", ["2026-10-08", "2026-08-08"])
@pytest.mark.usefixtures("without_host_arial")
def test_print_information_shares_content_style_and_measured_block_gaps(data_date: str) -> None:
    append = known_best_builder._append_composite_information  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for canvas in known_best_builder.resolved_composites():
        root = ET.Element("svg")
        append(
            root,
            spec=RenderSpec(overlays=frozenset()),
            canvas=canvas,
            identity=replace(
                known_best_builder.retained_identity(canvas.svg_path.read_text()),
                data_date=data_date,
            ),
        )
        block = root.find("svg:g[@data-feature='poster-information']", SVG)
        assert block is not None
        legend = block.find("svg:g[@data-feature='evidence-legend']", SVG)
        assert legend is not None
        assert len(legend.findall("svg:g[@data-feature='legend-column']", SVG)) == 2
        assert len(legend.findall(".//svg:text[@data-feature='legend-label']", SVG)) == 8
        closing = [
            block.find(f"svg:text[@data-feature='{feature}']", SVG)
            for feature in ("credit", "release-stamp")
        ]
        project = [
            block.find(f"svg:text[@data-feature='{feature}']", SVG)
            for feature in ("citations", "repository", "website")
        ]
        assert all(node is not None for node in closing)
        assert all(node is not None for node in project)
        assert [node.text for node in project if node is not None] == [
            "The Squares Project",
            "github.com/jlevy/squares",
            "squaremath.org",
        ]
        size = 48 if canvas.information_in_corner else 19
        body = [
            node
            for node in block.iter(f"{{{SVG['svg']}}}text")
            if node.attrib.get("data-feature")
            in {
                "legend-label",
                "packing-credit-line",
                "lower-bound-credit-line",
                "optimality-credit-line",
                "regularization-credit-line",
                "credit",
                "release-stamp",
                "citations",
                "repository",
                "website",
            }
        ]
        _assert_print_body_ink(body)
        assert all(
            node.attrib["font-family"] == known_best_builder.POSTER_BODY_FONT for node in body
        )
        assert all(float(node.attrib["font-size"]) == size for node in body)
        assert block.find(".//svg:a", SVG) is None
        rectangles = legend.findall(".//svg:rect", SVG)
        legend_nodes = list(legend.iter(f"{{{SVG['svg']}}}text"))
        legend_bounds = (
            min(
                *(_print_text_ink_bounds(node)[0] for node in legend_nodes),
                *(float(node.attrib["y"]) for node in rectangles),
            ),
            max(
                *(_print_text_ink_bounds(node)[1] for node in legend_nodes),
                *(
                    float(node.attrib["y"]) + float(node.attrib["height"])
                    for node in rectangles
                ),
            ),
        )
        if canvas.information_in_corner:
            problem = [
                block.find(f"svg:text[@data-feature='{feature}']", SVG)
                for feature in ("explainer", "problem-explainer")
            ]
            assert all(node is not None for node in problem)
            problem_nodes = [node for node in problem if node is not None]
            assert (
                " ".join("".join(node.itertext()) for node in problem_nodes)
                == known_best_builder.POSTER_PROBLEM
            )
            credit_block = block.find("svg:g[@data-feature='packing-credits']", SVG)
            assert credit_block is not None
            attribution_blocks = [
                block.find(f"svg:g[@data-feature='{key}-credits']", SVG)
                for key in ("lower-bound", "optimality")
            ]
            assert all(node is not None for node in attribution_blocks)
            regularization = block.find("svg:g[@data-feature='regularization-credits']", SVG)
            assert regularization is not None
            groups = [
                problem_nodes,
                legend_nodes,
                list(credit_block.iter(f"{{{SVG['svg']}}}text")),
                *(
                    list(node.iter(f"{{{SVG['svg']}}}text"))
                    for node in attribution_blocks
                    if node is not None
                ),
                list(regularization.iter(f"{{{SVG['svg']}}}text")),
                [node for node in closing if node is not None],
                [node for node in project if node is not None],
            ]
            bounds = [
                (
                    min(_print_text_ink_bounds(node)[0] for node in group),
                    max(_print_text_ink_bounds(node)[1] for node in group),
                )
                for group in groups
            ]
            bounds[1] = legend_bounds
            gaps = [below[0] - above[1] for above, below in pairwise(bounds)]
            assert gaps == pytest.approx([size * 3] * 7, abs=1.0)
            title = block.find("svg:text[@data-feature='poster-title']", SVG)
            assert title is not None
            assert title.attrib["fill"] == "#000000"
            assert _print_text_ink_bounds(problem_nodes[0])[0] - _print_text_ink_bounds(title)[
                1
            ] == pytest.approx(size * 3, abs=1.0)
            assert block.find("svg:text[@data-feature='release']", SVG) is None
            assert all(node.attrib["fill"] == "#000000" for node in problem_nodes)
            assert all(
                float(node.attrib["font-size"]) == pytest.approx(66) for node in problem_nodes
            )
            assert ["".join(node.itertext()) for node in problem_nodes] == [
                (
                    "The square packing problem asks for the side s(n) of the smallest "
                    "square that can"
                ),
                "hold n unit squares, where the squares are free to rotate but cannot overlap",
            ]
            packing_text = " ".join(
                node.text or ""
                for node in block.findall(
                    "svg:g/svg:text[@data-feature='packing-credit-line']", SVG
                )
            )
            # 35 names since Dewever joined at 304 on 28 December 2026 (T-575, #1443).
            assert (
                len(
                    packing_text.removeprefix("Best packings due to ")
                    .removesuffix(".")
                    .split(", ")
                )
                == 35
            )
        else:
            # Minimal 1..100 diagram drops problem statement and long credit paragraphs.
            for omitted in (
                "explainer",
                "problem-explainer",
                "packing-credits",
                "lower-bound-credits",
                "optimality-credits",
                "regularization-credits",
            ):
                assert block.find(f".//*[@data-feature='{omitted}']", SVG) is None
            assert legend_bounds[0] > float(
                canvas.card_position(100).top + known_best_builder.SUMMARY_CARD_HEIGHT
            )
            for col_group in (
                [node for node in closing if node is not None],
                [node for node in project if node is not None],
            ):
                col_top = min(_print_text_ink_bounds(node)[0] for node in col_group)
                assert col_top - legend_bounds[1] == pytest.approx(size * 3, abs=1.0)
            reference = root.find("svg:text[@data-feature='project-reference']", SVG)
            assert reference is not None
            assert (
                reference.text
                == "The Squares Project · github.com/jlevy/squares · squaremath.org"
            )
            assert reference.attrib["fill"] == "#000000"
            assert root.find("svg:text[@data-feature='release']", SVG) is None


@pytest.mark.usefixtures("without_host_arial")
def test_print_boxed_glyph_ink_is_centered_at_card_and_legend_scales() -> None:
    append = known_best_builder._append_badge  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for scale in (Decimal(1), known_best_builder.POSTER_LEGEND_TYPE_SCALE):
        for glyph in ("O", "=", "≈", "R"):
            root = ET.Element("svg")
            append(root, glyph, "solid", glyph, x=Decimal(0), top=Decimal(0), type_scale=scale)
            node = root.find("svg:text", SVG)
            box = root.find("svg:rect", SVG)
            assert node is not None
            assert box is not None
            top, bottom = _print_text_ink_bounds(node)
            context = cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None))
            options = cairo.FontOptions()
            options.set_hint_metrics(cairo.HINT_METRICS_OFF)
            context.set_font_options(options)
            context.select_font_face(
                node.attrib["font-family"].split(",")[0],
                cairo.FONT_SLANT_NORMAL,
                cairo.FONT_WEIGHT_BOLD,
            )
            context.set_font_size(float(node.attrib["font-size"]))
            bearing, _y, width, _height, advance, _dy = context.text_extents(glyph)
            left = (
                float(node.attrib["x"])
                + bearing
                - (advance / 2 if node.attrib.get("text-anchor") == "middle" else 0)
            )
            center = float(box.attrib["width"]) / 2
            assert (left + width / 2, (top + bottom) / 2) == pytest.approx(
                (center, center), abs=0.25
            )


def test_print_card_math_uses_the_retained_italic_face_in_native_pdf() -> None:
    canvas = known_best_builder.PRIMARY_COMPOSITE
    position = canvas.card_position(11)
    width, height = (
        known_best_builder.SUMMARY_CARD_WIDTH,
        known_best_builder.SUMMARY_CARD_HEIGHT,
    )
    root = element(
        "svg",
        {
            "width": str(width),
            "height": str(height),
            "viewBox": f"{position.left} {position.top} {width} {height}",
        },
    )
    append = known_best_builder._append_summary_card  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    append(
        root,
        known_best_builder.retained_cases((11,))[0],
        spec=RenderSpec(overlays=frozenset()),
        canvas=canvas,
    )
    caption = root.find("svg:g/svg:text[@data-feature='side-bound']", SVG)
    assert caption is not None
    assert "".join(caption.itertext()) == "s(11) = 3.877084"
    atlas_print_font.register_print_fonts()
    pdf = cairosvg.svg2pdf(bytestring=ET.tostring(root))
    assert isinstance(pdf, bytes)
    fonts = re.findall(rb"/FontName\s*/([^\s/>]+)", pdf)
    # Quartz can render FAMILY + font-style=italic upright. The PDF's actual
    # embedded face proves that the card caption selected the retained companion.
    assert {font.split(b"+", 1)[-1] for font in fonts} == {
        b"SquaresAtlasPrint-Bold",
        b"SquaresAtlasPrint-BoldItalic",
    }
    italic = caption.find("svg:tspan[@font-style='italic']", SVG)
    assert italic is not None
    assert italic.attrib["font-family"] == atlas_print_font.ITALIC_FAMILY


def test_print_font_embeds_the_retained_faces_and_their_full_license() -> None:
    css = atlas_print_font.embedded_css()
    embedded = re.findall(r"data:font/ttf;base64,([^\"]+)", css)
    assert len(embedded) == 2
    license_text = atlas_print_font.LICENSE_PATH.read_text()
    assert license_text in css
    for encoded, path in zip(embedded, atlas_print_font.FONT_PATHS, strict=True):
        content = base64.b64decode(encoded)
        assert content == path.read_bytes()
        with TTFont(io.BytesIO(content)) as font:
            assert font["name"].getDebugName(1) == atlas_print_font.FAMILY
            assert font["name"].getDebugName(5) == "Version 2.1.5"
            assert font["name"].getDebugName(13) == license_text
            assert font["OS/2"].usWeightClass == 700  # pyright: ignore[reportAttributeAccessIssue]


def test_native_print_font_refuses_fallback_and_provisions_a_fresh_process() -> None:
    command = [sys.executable, "-B", "-m", "devtools.atlas_print_font"]
    # The unique family is never installed on the host. In a fresh process, Cairo's
    # fallback must be rejected rather than passing an ink measurement accidentally.
    missing = subprocess.run(
        [*command, "--verify-only"], capture_output=True, text=True, check=False
    )
    assert missing.returncode != 0
    assert "Cairo substituted the retained atlas print face" in missing.stderr
    provisioned = subprocess.run(command, capture_output=True, text=True, check=False)
    assert provisioned.returncode == 0, provisioned.stderr
    assert (
        "Cairo resolved retained Squares Atlas Print 2.1.5 bold and bold italic"
        in provisioned.stdout
    )


def test_fontconfig_resolves_the_quartz_italic_name_as_the_retained_family() -> None:
    # Cairo is already imported above. Fontconfig must recognize the Quartz face
    # name as a family before generic native-font preferences can win its match.
    library = ctypes.util.find_library("fontconfig")
    assert library is not None
    config = ctypes.CDLL(library)
    config.FcNameParse.argtypes = [ctypes.c_char_p]
    config.FcNameParse.restype = ctypes.c_void_p
    config.FcConfigSubstitute.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
    config.FcConfigSubstitute.restype = ctypes.c_int
    config.FcDefaultSubstitute.argtypes = [ctypes.c_void_p]
    config.FcDefaultSubstitute.restype = None
    config.FcFontMatch.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_int),
    ]
    config.FcFontMatch.restype = ctypes.c_void_p
    config.FcPatternGetString.argtypes = [
        ctypes.c_void_p,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_char_p),
    ]
    config.FcPatternGetString.restype = ctypes.c_int
    config.FcPatternDestroy.argtypes = [ctypes.c_void_p]
    config.FcPatternDestroy.restype = None
    atlas_print_font._register_fontconfig()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    for italic, family in (
        (False, atlas_print_font.FAMILY),
        (True, atlas_print_font.ITALIC_FAMILY),
    ):
        escaped_family = family.replace("-", r"\-")
        request = f"{escaped_family}:slant={100 if italic else 0}:weight=200"
        pattern = config.FcNameParse(request.encode())
        assert pattern
        matched = None
        try:
            assert config.FcConfigSubstitute(None, pattern, 0)
            value = ctypes.c_char_p()
            assert config.FcPatternGetString(pattern, b"family", 0, ctypes.byref(value)) == 0
            assert value.value == atlas_print_font.FAMILY.encode()
            config.FcDefaultSubstitute(pattern)
            matched = config.FcFontMatch(None, pattern, ctypes.byref(ctypes.c_int()))
            assert matched
            assert config.FcPatternGetString(matched, b"file", 0, ctypes.byref(value)) == 0
            assert value.value is not None
            assert (
                Path(value.value.decode()).resolve()
                == atlas_print_font.FONT_PATHS[int(italic)].resolve()
            )
        finally:
            if matched:
                config.FcPatternDestroy(matched)
            config.FcPatternDestroy(pattern)


def test_print_font_css_requires_an_explicit_safe_serializer_path() -> None:
    root = element("svg")
    css = atlas_print_font.embedded_css()
    sub(root, "style", {"data-sqpack-style": PRINT_FONT_MARKER}).text = css
    with pytest.raises(ValueError, match="arbitrary CSS"):
        serialize_svg(root)
    serialized = serialize_svg(root, embedded_print_fonts=css)
    style = ET.fromstring(serialized).find("svg:style", SVG)
    assert style is not None
    assert style.text == css


@pytest.mark.parametrize(
    "unsafe_change",
    [
        lambda css: css.replace("data:font/ttf;base64,", "https://example.com/font.ttf#"),
        lambda css: css.replace("data:font/ttf;base64,", "data:image/svg+xml;base64,"),
        lambda css: css.replace("font-weight: 700", "font-weight: 400"),
        lambda css: css.replace('format("truetype")', 'format("opentype")'),
        lambda css: css.replace("font-style: italic", "font-style: normal"),
        lambda css: css.replace("Squares Atlas Print", "Host Arial"),
        lambda css: css + "\n@import url(https://example.com/style.css);",
        lambda css: css + "\ntext { fill: red; }",
        lambda css: css.split("*/", 1)[1],
        lambda css: re.sub(
            r"data:font/ttf;base64,[^\"]+", "data:font/ttf;base64,c2NyaXB0", css
        ),
        lambda css: re.sub(r"data:font/ttf;base64,[^\"]+", "data:font/ttf;base64,AAEAAA=", css),
    ],
)
def test_print_font_css_refuses_external_fonts_and_generic_css(unsafe_change) -> None:
    root = element("svg")
    css = unsafe_change(atlas_print_font.embedded_css())
    sub(root, "style", {"data-sqpack-style": PRINT_FONT_MARKER}).text = css
    with pytest.raises(ValueError, match="print font"):
        serialize_svg(root, embedded_print_fonts=css)


def test_print_credit_chronology_preserves_precision_and_unknown_priority() -> None:
    names = atlas_credit_attributions.chronological_names(
        {
            "Undated": None,
            "First": 1979,
            "Last": 2026,
            "DayLate": date(2002, 12, 1),
            "DayEarly": date(2002, 1, 1),
            "YearOnly": 2002,
            "TimestampLater": "2026-09-12T06:46:15-06:00",
            "TimestampEarlier": "2026-09-12T11:46:15Z",
        }
    )
    assert names[0] == "First"
    assert names[-1] == "Undated"
    assert names.index("DayEarly") < names.index("DayLate")
    assert names.index("DayLate") < names.index("TimestampEarlier")
    assert names.index("TimestampEarlier") < names.index("TimestampLater")
    # A year-only date can overlap either day: alphabetical ties express no priority.
    assert names.index("YearOnly") < names.index("TimestampEarlier")
    with pytest.raises(ValueError, match="timezone"):
        atlas_credit_attributions.chronological_names({"Unqualified": "2026-09-12T12:00:00"})


def test_shared_print_attributions_preserve_full_roles_sources_and_corpus_scope() -> None:
    expected_lower = [
        "Göbel",
        "Stromquist",
        "Kearney",
        "Shiu",
        "Bentz",
        "Daniel",
        "Vlasenko",
        "Guzhou0806",
        "Hosono",
        "Ahmed",
        "Karakuş",
        "Ryu",
    ]
    expected_optimal = [
        "Göbel",
        "Stromquist",
        "Friedman",
        "El Moumni",
        "Kearney",
        "Shiu",
        "Bentz",
        "Vlasenko",
        "Levy",
        "Daniel",
        "Hosono",
        "Ahmed",
        "Karakuş",
    ]
    attributions = known_best_builder._print_attributions()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    lower, optimal = attributions.paragraphs
    assert list(lower.names) == expected_lower
    assert list(optimal.clauses[0].names) == expected_optimal
    # Formalization and its verification infrastructure print as one clause (the owner,
    # 14 October 2026); the curated roles stay apart in the input and the metadata.
    assert len(optimal.clauses) == 2
    assert optimal.clauses[1].prefix == "formalization by"
    assert set(optimal.clauses[1].names) == {
        "Gurevitch",
        "Guzhou0806",
        "Lewis",
        "Julian-JJ",
        "EvolvingPrograms",
    }
    assert len(optimal.names) == len(set(optimal.names)) == 18
    assert "Nagamochi" not in optimal.names
    assert attributions.normalize_name("wand125") == "Hosono"
    assert attributions.normalize_name("chelokot") == "Vlasenko"
    assert attributions.normalize_name("unverified-handle") == "unverified-handle"
    canvas = known_best_builder.resolved_composites()[1]
    root = ET.Element("svg")
    known_best_builder._append_composite_information(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        root,
        spec=RenderSpec(overlays=frozenset()),
        canvas=canvas,
        identity=known_best_builder.retained_identity(canvas.svg_path.read_text()),
    )
    block = root.find("svg:g[@data-feature='poster-information']", SVG)
    assert block is not None
    assert block.attrib["data-credit-scope"] == known_best_builder.CORPUS.label
    assert block.attrib["data-depicted-range"] == canvas.spec.cases.label
    paragraphs = [
        block.find(f"svg:g[@data-feature='{key}-credits']", SVG)
        for key in ("packing", "lower-bound", "optimality")
    ]
    texts = []
    for paragraph in paragraphs:
        assert paragraph is not None
        assert paragraph.attrib["data-credit-scope"] == known_best_builder.CORPUS.label
        text = " ".join(node.text or "" for node in paragraph.findall("svg:text", SVG))
        assert not text.endswith(".")
        assert "[" not in text
        assert "]" not in text
        texts.append(text)
    node = block.find("svg:metadata[@data-feature='credit-attributions']", SVG)
    assert node is not None
    assert node.text is not None
    assert "/Volumes/" not in node.text
    assert "/Users/" not in node.text
    metadata = json.loads(node.text)
    assert len(metadata["lower_bounds"]["contributors"]) == 20
    assert sorted(
        n for group in metadata["lower_bounds"]["case_groups"] for n in group["cases"]
    ) == list(range(1, 325))
    assert len(metadata["optimality"]["sources"]) == 45
    assert len(metadata["optimality"]["cases"]) == 121
    assert sum(case["n"] <= 100 for case in metadata["optimality"]["cases"]) == 57
    assert [case["n"] for case in metadata["construction"]["cases"]] == list(range(1, 325))
    method = next(
        person
        for person in metadata["lower_bounds"]["contributors"]
        if person["name"] == "Friedman"
    )
    assert "explicit-method-or-prerequisite-acknowledgment" in method["roles"]
    proof_sources = {source["id"]: source for source in metadata["optimality"]["sources"]}
    for case in metadata["optimality"]["cases"]:
        assert all(
            "defect" not in proof_sources[key]["status"]
            for key in case["direct_accepted_proof_ids"]
        )
    assert all("primary_sources" in source for source in proof_sources.values())
    assert texts[1].startswith("Lower bounds due to Göbel, Stromquist,")
    # Formalization and verification infrastructure share one clause, each contributor once.
    assert "; formalizations (Lean, HOL Light) by " in texts[2]
    assert "formalization contributions by" not in texts[2]
    assert "verification infrastructure" not in texts[2]
    formalization = texts[2].split("; formalizations (Lean, HOL Light) by ", 1)[1].split(", ")
    assert len(formalization) == len(set(formalization))


def test_print_construction_credits_normalize_aliases_before_deduplicating() -> None:
    paragraph = known_best_builder._poster_credit_lines(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        (
            known_best_builder.PackingCredit(
                names=("wand125", "Hiroaki Hosono", "Hosono"),
                source_keys=("source",),
                citation="retained",
                dates=(("wand125", date(2026, 9, 28)), ("Hiroaki Hosono", date(2026, 9, 22))),
            ),
        )
    )
    assert paragraph == ("Best packings due to Hosono",)


def test_curated_print_credits_match_current_case_and_citation_associations() -> None:
    """A changed citation, proof case or source author requires re-auditing the input."""
    curated = json.loads((ATLAS / "credit-attributions.json").read_text())
    register = build_bound_citations.load_register()
    assert curated["credit_scope"] == [
        known_best_builder.CORPUS.first_n,
        known_best_builder.CORPUS.last_n,
    ]
    cases = {n: build_bound_citations.load_case(n) for n in known_best_builder.CORPUS.numbers}
    lower = {
        n: group for group in curated["lower_bounds"]["case_groups"] for n in group["cases"]
    }
    assert set(lower) == set(cases), "curated lower-bound credit coverage is stale"
    for n, case in cases.items():
        citation = build_bound_citations.lower_citation(n, case, register)
        expected = (
            {
                key: value
                for key, value in citation.items()
                if key not in {"value", "text", "note"}
            }
            if citation
            else None
        )
        assert lower[n]["citation_attribution"] == expected, (
            f"curated lower citation for n={n} is stale"
        )
        assert lower[n]["verified_evidence_ids"] == case["verified_lower_bound"].get(
            "evidence", []
        ), f"curated lower source associations for n={n} are stale"
        reported = case["reported_lower_bound"]
        assert lower[n]["reported_attribution"] == {
            "proved_by": reported.get("proved_by", []),
            "proved_year": reported.get("proved_year"),
            "source_key": reported.get("source_key"),
            "evidence": reported.get("evidence", []),
        }, f"curated reported lower credits for n={n} are stale"
    for source in curated["lower_bounds"]["sources"]:
        canonical = register.sources[source["source_key"]]
        assert source["authors_raw"] == list(canonical.authors), (
            f"curated lower authors for {canonical.key} are stale"
        )
        assert source["bibliography_record"] == {
            "key": canonical.key,
            "authors": list(canonical.authors),
            "year": canonical.year,
            "venue": canonical.venue,
            "credit": canonical.credit,
            "lineage": canonical.lineage,
            "dated": canonical.dated.isoformat() if canonical.dated else None,
        }, f"curated lower source citation for {canonical.key} is stale"
    optimal = {case["n"]: case for case in curated["optimality"]["cases"]}
    assert set(optimal) == {n for n, case in cases.items() if case["status"] == "proved"}, (
        "curated optimality case coverage is stale"
    )
    for n, attribution in optimal.items():
        assert attribution["canonical_status"] == cases[n]["status"]
        assert attribution["all_attached_evidence_ids"] == cases[n].get("evidence", []), (
            f"curated proof/source associations for n={n} are stale"
        )
    for citation in curated["optimality"]["canonical_citations"]:
        source = register.sources[citation["source_key"]]
        assert citation == {
            "source_key": source.key,
            "authors": list(source.authors),
            "year": source.year,
            "venue": source.venue,
            "credit": source.credit,
            "dated": source.dated.isoformat() if source.dated else None,
        }, f"curated optimality source credits for {source.key} are stale"
    proof_sources = curated["optimality"]["sources"]
    audit_only = set(curated["optimality"]["audit_only_citation_labels"])
    assert audit_only.isdisjoint(register.sources), (
        "historical audit citation gained a canonical row; refresh credit input"
    )
    assert {key for source in proof_sources for key in source["source_keys"]} == audit_only | {
        citation["source_key"] for citation in curated["optimality"]["canonical_citations"]
    }
    assert all(
        key in register.evidence for source in proof_sources for key in source["evidence_ids"]
    )
    assert all(
        key in {result["id"] for result in register.results}
        for source in proof_sources
        for key in source["result_ids"]
    )


def test_print_attribution_paragraphs_share_the_balanced_packing_measure() -> None:
    """Three complete credit paragraphs use one visual measure on the 1..324 poster."""
    packing = known_best_builder._print_credit_lines()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    paragraphs = tuple(
        p
        for p in known_best_builder.consolidated_credit_paragraphs(
            known_best_builder.CORPUS.last_n
        )
        if p.key != "packing"
    )
    attributed = known_best_builder._print_attribution_lines()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    width = known_best_builder._text_width  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    measure = max(width(line, known_best_builder.POSTER_BODY_SIZE) for line in packing)
    assert len(packing) == 4
    assert [len(lines) for lines in attributed] == [5, 11]
    for paragraph, lines in zip(paragraphs, attributed, strict=True):
        assert " ".join(lines) == " ".join(paragraph.atoms)
        assert (
            max(width(line, known_best_builder.POSTER_BODY_SIZE) for line in lines) <= measure
        )
        assert all(any(atom in line for line in lines) for atom in paragraph.atoms)
    canvas = known_best_builder.resolved_composites()[1]
    root = ET.Element("svg")
    known_best_builder._append_composite_information(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        root,
        spec=RenderSpec(overlays=frozenset()),
        canvas=canvas,
        identity=known_best_builder.retained_identity(canvas.svg_path.read_text()),
    )
    block = root.find("svg:g[@data-feature='poster-information']", SVG)
    assert block is not None
    for key, expected in zip(
        ("packing", "lower-bound", "optimality"), (packing, *attributed), strict=True
    ):
        actual = tuple(
            node.text or ""
            for node in block.findall(f"svg:g/svg:text[@data-feature='{key}-credit-line']", SVG)
        )
        assert actual == expected
    _assert_poster_text_clears_cards(block, canvas)


def test_print_attribution_wrap_refuses_an_atom_wider_than_the_shared_measure() -> None:
    """A long indivisible credited name cannot silently expand the shared paragraph width."""
    paragraph = known_best_builder.atlas_credit_attributions.CreditParagraph(
        "lower-bound",
        (
            known_best_builder.atlas_credit_attributions.CreditClause(
                "Lower bounds due to", ("W" * 100,)
            ),
        ),
    )
    with pytest.raises(ValueError, match="information block"):
        known_best_builder._balanced_credit_lines(  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
            paragraph, measure=Decimal(1000)
        )
