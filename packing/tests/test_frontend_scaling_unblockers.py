"""Regression tests for n <= 1024 frontend scaling unblockers (think-lueh)."""

from __future__ import annotations

import re

from devtools import overview_sections, render_overview


def _rule_body(css: str, selector: str) -> str:
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    for raw_selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", plain):
        parts = [" ".join(part.split()) for part in raw_selector.split(",")]
        if selector in parts:
            return body
    raise AssertionError(f"missing CSS rule for {selector!r}")


def test_atlas_emits_dynamic_widest_and_max_n_with_css_fallback_on_grid() -> None:
    """`.site-atlas-cells` owns dynamic `--site-atlas-widest` and `data-atlas-max-n`,
    while `.site-page .site-atlas-grid` retains the 35-tile fallback in `site.css`."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert re.findall(r"--site-atlas-widest: (\d+);", css) == ["35"]
    grid_rule = _rule_body(css, ".site-page .site-atlas-grid")
    assert "--site-atlas-widest: 35;" in grid_rule
    triangle_cells = _rule_body(
        css,
        'html[data-site-atlas-view="triangle"] .site-atlas-grid:where([data-atlas-grid]) '
        ".site-atlas-cells",
    )
    assert "--site-atlas-widest:" not in triangle_cells

    markup = overview_sections.atlas_grid()
    cells_open = re.search(r'<div class="site-atlas-cells"([^>]*)>', markup)
    assert cells_open is not None
    attrs = cells_open[1]
    assert 'data-atlas-max-n="324"' in attrs
    style_match = re.search(r'style="([^"]+)"', attrs)
    assert style_match is not None
    style = style_match[1]
    assert "--site-atlas-widest:35;" in style
    stroke = overview_sections.atlas_reference_stroke()
    assert f"--site-atlas-reference-stroke:{stroke}px;" in style


def test_atlas_reference_svg_hoists_shared_stroke_and_style_to_css() -> None:
    """Reference SVGs preserve `<svg class="site-atlas-reference"><rect .../></svg>`
    geometry while hoisting repeated stroke, fill, and inline style rules to CSS."""
    ref = overview_sections.atlas_reference_svg()
    assert ref.startswith("<svg ")
    assert 'class="site-atlas-reference"' in ref
    assert "<rect " in ref
    assert "style=" not in ref
    assert "stroke-width=" not in ref
    assert "fill=" not in ref
    assert "stroke=" not in ref
    # Trims 110 bytes per tile compared to the 243-byte inline-styled SVG (45% smaller).
    assert len(ref.encode("utf-8")) <= 140

    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    rect_rule = _rule_body(css, ".site-atlas-reference rect")
    assert "fill: none;" in rect_rule
    assert "stroke: currentColor;" in rect_rule
    assert "--site-atlas-reference-stroke" in rect_rule


def test_forward_script_reads_dynamic_atlas_max_n_ceiling() -> None:
    """`forward.js` derives its `#n-N` upper bound from DOM metadata with a 324 fallback."""
    script = render_overview.FORWARD_SCRIPT.read_text(encoding="utf-8")
    assert "siteAtlasMaxN" in script
    assert "data-atlas-max-n" in script
    assert "<= atlasMaxN" in script
    assert "<= 324" not in script


def test_atlas_grid_script_uses_bounded_viewport_prioritized_decoding() -> None:
    """`atlas-grid.js` schedules viewport-adjacent rows first under bounded concurrency
    without reintroducing forbidden legacy template/observer primitives."""
    script = render_overview.ATLAS_GRID_SCRIPT.read_text(encoding="utf-8")
    assert "atlasMaxN" in script
    assert "MAX_IN_FLIGHT" in script
    assert "eagerOffscreen" in script
    assert "rowBounds" in script
    assert "enqueueVisible" in script
    for forbidden in (
        "IntersectionObserver",
        "cloneNode",
        "hidden",
        "cells.append",
        "data-atlas-toggle",
        "data-atlas-rest",
    ):
        assert forbidden not in script, forbidden
