"""Tests for single-source per-page max-n horizons, Range tabs, and atlas-canvas wiring."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from nodejs_wheel import node

from devtools import check_site_scripts, overview_sections, render_overview, site_horizons
from sqpack.known_best import KNOWN_BEST_CORPUS

PACKING_ROOT = Path(__file__).resolve().parents[1]
ATLAS_VIEW_NODE_TEST = PACKING_ROOT / "tests/node/overview_atlas_view/atlas-view.test.mjs"


def test_page_horizons_keep_324_defaults_across_all_surfaces_pending_owner_decision() -> None:
    expected_pages = {"homepage", "atlas", "frontier", "workbench"}
    assert set(site_horizons.PAGE_HORIZONS) == expected_pages
    for page in expected_pages:
        horizon = site_horizons.PAGE_HORIZONS[page]
        assert horizon.page == page
        assert horizon.default_max_n == 324
        assert horizon.available_max_n == 1024
        assert horizon.range_stops == (324, 1024)
        assert horizon.allow_toggle is True
        assert horizon.toggle_visible is True


def test_resolve_page_horizon_clamps_and_computes_toggle_visibility() -> None:
    for page in ("homepage", "atlas", "frontier", "workbench"):
        at_live = site_horizons.resolve_page_horizon(page)
        assert at_live.available_max_n == min(1024, KNOWN_BEST_CORPUS.last_n)
        assert at_live.default_max_n == min(324, at_live.available_max_n)

        at_324 = site_horizons.resolve_page_horizon(page, corpus_max_n=324)
        assert at_324.default_max_n == 324
        assert at_324.available_max_n == 324
        assert at_324.range_stops == (324,)
        assert at_324.toggle_visible is False

        at_1024 = site_horizons.resolve_page_horizon(page, corpus_max_n=1024)
        assert at_1024.default_max_n == 324
        assert at_1024.available_max_n == 1024
        assert at_1024.range_stops == (324, 1024)
        assert at_1024.toggle_visible is True

        overridden = site_horizons.resolve_page_horizon(
            page, corpus_max_n=324, available_override=1024
        )
        assert overridden.default_max_n == 324
        assert overridden.available_max_n == 1024
        assert overridden.range_stops == (324, 1024)
        assert overridden.toggle_visible is True

    below = site_horizons.resolve_page_horizon("atlas", corpus_max_n=100)
    assert below.default_max_n == 100
    assert below.available_max_n == 100
    assert below.range_stops == (100,)
    assert below.toggle_visible is False

    intermediate = site_horizons.resolve_page_horizon("atlas", corpus_max_n=600)
    assert intermediate.default_max_n == 324
    assert intermediate.available_max_n == 600
    assert intermediate.range_stops == (324, 600)
    assert intermediate.toggle_visible is True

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

    extended = overview_sections.atlas_grid(available_max_n=1024, pose_bundle="atlas-data/")
    assert "data-atlas-ranges" in extended
    assert 'data-atlas-range-tab="324"' in extended
    assert 'data-atlas-range-tab="1024"' in extended
    assert ">1\u2013324</button>" in extended
    assert ">1\u20131024</button>" in extended

    cells_match = re.search(r'<div class="site-atlas-cells"([^>]*)>', extended)
    assert cells_match is not None
    attrs = cells_match[1]
    assert 'data-atlas-max-n="324"' in attrs
    assert 'data-atlas-default-max-n="324"' in attrs
    assert 'data-atlas-available-max-n="1024"' in attrs
    assert 'data-atlas-pose-bundle="atlas-data/"' in attrs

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
