"""Unit and contract tests for the Results Activity stacked bar chart."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import timedelta
from itertools import pairwise

import pytest

from devtools import activity_chart, overview_data

SVG_NS = {"svg": "http://www.w3.org/2000/svg"}


def test_every_registered_result_kind_maps_to_a_type_group() -> None:
    overview = overview_data.load()
    seen = {str(r.record["kind"]) for r in overview.results}
    assert seen
    for kind in seen:
        group = activity_chart.type_group_for_kind(kind)
        assert group in activity_chart.TYPE_GROUPS


def test_weekly_and_daily_buckets_cover_every_result_on_a_continuous_calendar() -> None:
    overview = overview_data.load()
    weekly = activity_chart.bucket_results(overview.results, granularity="week")
    daily = activity_chart.bucket_results(overview.results, granularity="day")

    assert sum(b.total for b in weekly) == len(overview.results)
    assert sum(b.total for b in daily) == len(overview.results)

    # Continuous week axis with Monday anchors and no gaps.
    assert all(b.start.weekday() == 0 for b in weekly)
    for prev, curr in pairwise(weekly):
        assert curr.start == prev.start + timedelta(days=7)

    # Continuous daily calendar axis with no gaps.
    for prev, curr in pairwise(daily):
        assert curr.start == prev.start + timedelta(days=1)


def test_segments_stack_most_significant_at_bottom_to_lightest_at_top() -> None:
    overview = overview_data.load()
    markup = activity_chart.render_activity_chart(overview)
    assert "data-activity-chart" in markup
    assert 'data-activity-granularity="week"' in markup
    assert 'data-activity-granularity="day"' in markup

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
        assert total_segments_count == len(overview.results)
