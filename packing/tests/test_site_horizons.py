"""Tests for single-source per-page max-n horizons, Range tabs, and atlas-canvas wiring."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from nodejs_wheel import node

from devtools import (
    check_published_site,
    check_site_scripts,
    overview_sections,
    render_overview,
    site_horizons,
)
from sqpack.known_best import KNOWN_BEST_CORPUS

PACKING_ROOT = Path(__file__).resolve().parents[1]
ATLAS_VIEW_NODE_TEST = PACKING_ROOT / "tests/node/overview_atlas_view/atlas-view.test.mjs"


def test_page_horizons_default_site_surfaces_to_1024_and_workbench_to_324() -> None:
    expected_defaults = {
        "homepage": 1024,
        "atlas": 1024,
        "frontier": 1024,
        "workbench": 324,
    }
    assert set(site_horizons.PAGE_HORIZONS) == set(expected_defaults)
    for page, expected_default in expected_defaults.items():
        horizon = site_horizons.PAGE_HORIZONS[page]
        assert horizon.page == page
        assert horizon.default_max_n == expected_default
        assert horizon.available_max_n == 1024
        assert horizon.range_stops == (324, 1024)
        assert horizon.allow_toggle is True
        assert horizon.toggle_visible is True


def test_resolve_page_horizon_clamps_and_computes_toggle_visibility() -> None:
    expected_defaults = {
        "homepage": 1024,
        "atlas": 1024,
        "frontier": 1024,
        "workbench": 324,
    }
    for page, config_default in expected_defaults.items():
        at_live = site_horizons.resolve_page_horizon(page)
        assert at_live.available_max_n == min(1024, KNOWN_BEST_CORPUS.last_n)
        assert at_live.default_max_n == min(config_default, at_live.available_max_n)

        # Corpus = 324 always clamps cleanly to 324 with no toggle, preserving 1..324 builds.
        at_324 = site_horizons.resolve_page_horizon(page, corpus_max_n=324)
        assert at_324.default_max_n == 324
        assert at_324.available_max_n == 324
        assert at_324.range_stops == (324,)
        assert at_324.toggle_visible is False

        # Corpus = 1024 honors each surface's declared default while keeping both stops.
        at_1024 = site_horizons.resolve_page_horizon(page, corpus_max_n=1024)
        assert at_1024.default_max_n == config_default
        assert at_1024.available_max_n == 1024
        assert at_1024.range_stops == (324, 1024)
        assert at_1024.toggle_visible is True

        # Explicit available_override = 1024 unlocks 1..1024 defaults on homepage and atlas.
        overridden = site_horizons.resolve_page_horizon(
            page, corpus_max_n=324, available_override=1024
        )
        assert overridden.default_max_n == config_default
        assert overridden.available_max_n == 1024
        assert overridden.range_stops == (324, 1024)
        assert overridden.toggle_visible is True

    below = site_horizons.resolve_page_horizon("atlas", corpus_max_n=100)
    assert below.default_max_n == 100
    assert below.available_max_n == 100
    assert below.range_stops == (100,)
    assert below.toggle_visible is False

    intermediate_atlas = site_horizons.resolve_page_horizon("atlas", corpus_max_n=600)
    assert intermediate_atlas.default_max_n == 600
    assert intermediate_atlas.available_max_n == 600
    assert intermediate_atlas.range_stops == (324, 600)
    assert intermediate_atlas.toggle_visible is True

    intermediate_frontier = site_horizons.resolve_page_horizon("frontier", corpus_max_n=600)
    assert intermediate_frontier.default_max_n == 600
    assert intermediate_frontier.available_max_n == 600
    assert intermediate_frontier.range_stops == (324, 600)
    assert intermediate_frontier.toggle_visible is True

    intermediate_workbench = site_horizons.resolve_page_horizon("workbench", corpus_max_n=600)
    assert intermediate_workbench.default_max_n == 324
    assert intermediate_workbench.available_max_n == 600
    assert intermediate_workbench.range_stops == (324, 600)
    assert intermediate_workbench.toggle_visible is True

    with pytest.raises(KeyError):
        site_horizons.resolve_page_horizon("unknown-page")
    with pytest.raises(ValueError, match="corpus_max_n"):
        site_horizons.resolve_page_horizon("atlas", corpus_max_n=0)
    with pytest.raises(ValueError, match="available_override"):
        site_horizons.resolve_page_horizon("atlas", available_override=0)


def test_atlas_range_tabs_omits_single_stop_and_renders_en_dash_tablist() -> None:
    assert (
        overview_sections.atlas_range_tabs(
            "atlas-cells", default_max_n=324, available_max_n=324, stops=(324, 1024)
        )
        == ""
    )

    tabs = overview_sections.atlas_range_tabs(
        "atlas-cells", default_max_n=324, available_max_n=1024, stops=(324, 1024)
    )
    assert tabs == (
        '<div class="site-tabs site-chooser-small site-atlas-ranges" role="tablist" '
        'aria-label="Atlas range" data-atlas-ranges data-atlas-panel="atlas-cells">'
        '<span class="site-atlas-control-label" aria-hidden="true">Range</span>'
        '<button type="button" role="tab" id="atlas-range-324" data-atlas-range-tab="324" '
        'aria-selected="true" aria-controls="atlas-cells">1\u2013324</button>'
        '<button type="button" role="tab" id="atlas-range-1024" data-atlas-range-tab="1024" '
        'aria-selected="false" aria-controls="atlas-cells" tabindex="-1">1\u20131024</button>'
        "</div>"
    )

    flipped = overview_sections.atlas_range_tabs(
        "atlas-cells", default_max_n=1024, available_max_n=1024, stops=(324, 1024)
    )
    assert 'data-atlas-range-tab="324" aria-selected="false"' in flipped
    assert 'data-atlas-range-tab="1024" aria-selected="true"' in flipped


def test_atlas_grid_preserves_324_markup_and_emits_range_controls_when_extended() -> None:
    baseline = overview_sections.atlas_grid()
    assert "data-atlas-ranges" not in baseline
    assert "data-atlas-default-max-n" not in baseline
    assert "data-atlas-available-max-n" not in baseline
    assert "data-atlas-pose-bundle" not in baseline
    assert 'data-atlas-max-n="324"' in baseline

    for homepage_flag in (False, True):
        extended = overview_sections.atlas_grid(
            homepage=homepage_flag, available_max_n=1024, pose_bundle="atlas-data/"
        )
        assert "data-atlas-ranges" in extended
        assert 'data-atlas-range-tab="324"' in extended
        assert 'data-atlas-range-tab="1024"' in extended
        assert ">1\u2013324</button>" in extended
        assert ">1\u20131024</button>" in extended

        cells_match = re.search(r'<div class="site-atlas-cells"([^>]*)>', extended)
        assert cells_match is not None
        attrs = cells_match[1]
        assert 'data-atlas-max-n="1024"' in attrs
        assert 'data-atlas-default-max-n="1024"' in attrs
        assert 'data-atlas-available-max-n="1024"' in attrs
        assert 'data-atlas-pose-bundle="atlas-data/"' in attrs

    explicit_324 = overview_sections.atlas_grid(
        default_max_n=324, available_max_n=1024, pose_bundle="atlas-data/"
    )
    assert 'data-atlas-max-n="324"' in explicit_324
    assert 'data-atlas-default-max-n="324"' in explicit_324
    assert 'data-atlas-available-max-n="1024"' in explicit_324

    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    for selector in (
        ".site-atlas-grid .site-atlas-ranges",
        ".site-atlas-grid .site-atlas-ranges[hidden]",
        ".site-atlas-canvas-stage",
        "[data-atlas-canvas-active]",
    ):
        assert selector in css, selector


def test_check_site_scripts_accepts_atlas_canvas_family() -> None:
    canvas_source = (render_overview.BROWSER / "atlas-canvas.js").read_text(encoding="utf-8")
    direct = check_site_scripts.classify("atlas-canvas.js", canvas_source)
    assert direct.category == "input-response"
    assert direct.bytes == len(canvas_source.encode("utf-8"))

    hashed = check_site_scripts.classify(
        "assets/atlas-canvas.0123456789abcdef.js", canvas_source
    )
    assert hashed.category == "input-response"


def test_embed_bootstrap_stays_under_ceiling_and_handles_max_n_queries() -> None:
    embed_text = render_overview.EMBED_SCRIPT.read_text(encoding="utf-8")
    embed_bytes = len(embed_text.encode("utf-8"))
    assert embed_bytes < 4096
    classified = check_site_scripts.classify("atlas.html#script-1", embed_text, inline=True)
    assert classified.category == "pre-paint"
    assert classified.bytes == embed_bytes

    completed = node(
        ["--test", str(ATLAS_VIEW_NODE_TEST)],
        return_completed_process=True,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, f"{completed.stdout}{completed.stderr}"


def test_atlas_frontier_posters_and_forwarders_reflect_1024_horizon() -> None:
    """Extended `1,024` horizon updates prose, `<meta>` descriptions, and forwarder parity."""
    # Metadata helpers keep single-line descriptions within DESCRIPTION_LIMIT and preserve 324.
    assert render_overview.atlas_meta() == render_overview.ATLAS_META
    assert render_overview.atlas_meta(324) == render_overview.ATLAS_META
    assert render_overview.frontier_meta() == render_overview.FRONTIER_META
    assert render_overview.frontier_meta(324) == render_overview.FRONTIER_META

    atlas_1024_meta = render_overview.atlas_meta(1024)
    frontier_1024_meta = render_overview.frontier_meta(1024)
    for meta in (atlas_1024_meta, frontier_1024_meta):
        assert "\n" not in meta.description
        assert len(meta.description) <= render_overview.DESCRIPTION_LIMIT
    assert "for 1 to 1,024 unit squares" in atlas_1024_meta.description
    assert "n = 1 to 1,024" in frontier_1024_meta.description
    assert (
        frontier_1024_meta.structured_data[0]["description"] == frontier_1024_meta.description
    )

    # Atlas page: 1,024 prose + description vs preserved 324 build.
    atlas_default = render_overview.atlas_page()
    atlas_324 = render_overview.atlas_page(available_max_n=324)
    assert atlas_default.html == atlas_324.html
    assert "all 324 cases" in atlas_324.html
    assert check_published_site.read_head(atlas_324.html).meta("description") == [
        render_overview.ATLAS_DESCRIPTION
    ]

    atlas_1024 = render_overview.atlas_page(available_max_n=1024)
    assert "all 1,024 cases" in atlas_1024.html
    assert "all 324 cases" not in atlas_1024.html
    assert check_published_site.read_head(atlas_1024.html).meta("description") == [
        atlas_1024_meta.description
    ]

    # Frontier page: 1,024 description in `<meta name="description">`.
    frontier_1024 = render_overview.frontier_page(available_max_n=1024)
    assert check_published_site.read_head(frontier_1024.html).meta("description") == [
        frontier_1024_meta.description
    ]

    # Posters page: intro prose includes 1,024 when include_1024=True, keeps 324 otherwise.
    posters_324 = render_overview.posters_page(include_1024=False)
    assert "complete 324-case Atlas" in posters_324.html
    posters_1024 = render_overview.posters_page(include_1024=True)
    assert (
        "Download the first 100, 324, or 1,024 best-known packings as a printable PDF."
        in posters_1024.html
    )
    assert "complete 324-case Atlas" not in posters_1024.html

    # Forwarder parity at both 324 and 1024: status.html, cases.html, cases/index.html.
    forwarders_1024 = {
        page.name: page.html for page in render_overview.forwarder_pages(available_max_n=1024)
    }
    atlas_canonical = render_overview.canonical_url("atlas.html")
    for name in ("status.html", "cases.html", "cases/index.html"):
        problems = check_published_site.forwarder_problems(
            forwarders_1024[name],
            atlas_canonical,
            atlas_1024.html,
            page_url=render_overview.SITE_URL + name,
        )
        assert problems == [], (name, problems)
        assert check_published_site.read_head(forwarders_1024[name]).meta("og:description") == [
            atlas_1024_meta.description
        ]
    for name in ("cases.html", "cases/index.html"):
        match = re.search(r'data-case-numbers="([^"]+)"', forwarders_1024[name])
        assert match is not None
        nums = [int(part) for part in match.group(1).split(",")]
        assert nums == list(range(1, 1025))

    # Overview Finite Frontier card names n = 1 to 1,024.
    assert overview_sections.PAGES[0][2] == "Every Case from n = 1 to 1,024"
