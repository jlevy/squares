"""Unit and contract tests for the Results Activity stacked bar chart."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import timedelta
from itertools import pairwise

import pytest

from devtools import activity_chart, check_colour_tokens, overview_data, render_overview

SVG_NS = {"svg": "http://www.w3.org/2000/svg"}


def test_every_registered_result_kind_maps_to_a_type_group() -> None:
    overview = overview_data.load()
    seen = {str(r.record["kind"]) for r in overview.results}
    assert seen
    for kind in seen:
        group = activity_chart.type_group_for_kind(kind)
        assert group in activity_chart.TYPE_GROUPS


def test_publication_dates_partition_classical_and_modern_series() -> None:
    overview = overview_data.load()
    modern, earlier = activity_chart.partition_by_era(overview.results)
    assert len(modern) + len(earlier) == len(overview.results)
    assert modern
    # Classical literature results (e.g. 1979/2010) use official publication dates, not
    # 2026 repository import dates, so they partition cleanly into `earlier`.
    assert earlier
    assert all(activity_chart.publication_day(r) < activity_chart.SERIES_START for r in earlier)
    assert all(activity_chart.publication_day(r) >= activity_chart.SERIES_START for r in modern)

    weekly = activity_chart.bucket_results(modern, granularity="week")
    daily = activity_chart.bucket_results(modern, granularity="day")
    assert sum(b.total for b in weekly) == len(modern)
    assert sum(b.total for b in daily) == len(modern)

    # Continuous week axis with Monday anchors and no gaps.
    assert all(b.start.weekday() == 0 for b in weekly)
    for prev, curr in pairwise(weekly):
        assert curr.start == prev.start + timedelta(days=7)

    # Continuous daily calendar axis with no gaps.
    for prev, curr in pairwise(daily):
        assert curr.start == prev.start + timedelta(days=1)


def test_segments_stack_most_significant_at_bottom_to_lightest_at_top() -> None:
    overview = overview_data.load()
    modern, earlier = activity_chart.partition_by_era(overview.results)
    markup = activity_chart.render_activity_chart(overview)
    assert "data-activity-chart" in markup
    assert 'data-activity-granularity="week"' in markup
    assert 'data-activity-granularity="day"' in markup
    assert 'data-activity-mode="type"' in markup
    assert 'data-activity-mode="significance"' in markup
    assert 'data-activity-key="type"' in markup
    assert 'data-activity-key="significance"' in markup
    for sig in activity_chart.SIGNIFICANCE_ORDER:
        assert f'data-activity-sig="{sig}"' in markup
    assert f"+ {len(earlier)} earlier" in markup

    # Parse both inline SVGs and confirm S5 sits lower (larger y) than S4..S1 in every bar.
    for granularity in ("week", "day"):
        marker = f'data-activity-panel="{granularity}"'
        start = markup.index(marker)
        svg_start = markup.index("<svg ", start)
        svg_end = markup.index("</svg>", svg_start) + len("</svg>")
        root = ET.fromstring(markup[svg_start:svg_end])

        total_segments_count = 0
        for col in root.findall(".//svg:g[@data-activity-col]", SVG_NS):
            rects = col.findall("./svg:rect[@data-s]", SVG_NS)
            prev_s = 6
            prev_y_top = float(activity_chart.PLOT_BOTTOM)
            for rect in rects:
                s = int(rect.attrib["data-s"])
                count = int(rect.attrib["data-count"])
                y_top = float(rect.attrib["y"])
                height = float(rect.attrib["height"])
                assert s <= prev_s, "segments must stack S5 -> S1 from bottom to top"
                assert y_top + height == pytest.approx(prev_y_top, abs=0.05)
                assert height > 0
                prev_s = s
                prev_y_top = y_top
                total_segments_count += count
        assert total_segments_count == len(modern)


def test_activity_chart_stylesheet_uses_colour_tokens_only() -> None:
    css = render_overview.ACTIVITY_CHART_CSS.read_text(encoding="utf-8")
    findings = check_colour_tokens.stylesheet_findings(css, render_overview.ACTIVITY_CHART_CSS)
    assert findings == []


def test_activity_chart_appears_on_news_and_homepage_but_not_results() -> None:
    news_html = render_overview.news_page().html
    home_html = render_overview.overview_page().html
    results_html = render_overview.results_page().html

    assert "data-activity-chart" in news_html
    assert "data-activity-chart" in home_html
    assert "data-activity-chart" not in results_html
