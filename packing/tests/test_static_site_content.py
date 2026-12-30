"""Static records retain their direct addresses and crawlable metadata."""

import json
import re

from devtools import overview_data, overview_sections, render_overview


def test_head_metadata_contains_breadcrumb_json_and_preview_permission() -> None:
    breadcrumb = render_overview.breadcrumb_data(
        ("Home", "index.html"), ("Cases", "cases/index.html"), ("11 squares", "cases/11.html")
    )
    meta = render_overview.PageMeta(
        "11 squares",
        "Bounds for packing eleven unit squares.",
        "cases/11.html",
        structured_data=(breadcrumb,),
    )
    head = render_overview.head_tags(meta)
    assert 'name="robots" content="max-image-preview:large"' in head
    match = re.search(r'<script type="application/ld\+json">(.*?)</script>', head)
    assert match is not None
    data = json.loads(match[1])
    assert data["@type"] == "BreadcrumbList"
    assert data["itemListElement"][-1]["item"] == render_overview.canonical_url("cases/11.html")


def test_recent_overview_contains_only_the_advertised_subset() -> None:
    overview = overview_data.load()
    table = overview_sections.recent_table(overview)
    reference = overview_sections.reference_date(overview)
    included = [
        result
        for result in overview_sections.recent_results(overview)
        if overview_sections.shown_by_default(
            result, overview_sections.RECENT_DEFAULTS, reference
        )
    ][: overview_sections.RECENT_LIMIT]
    assert table.count("<tr data-result=") == len(included) < len(overview.results)
    assert "data-filter=" not in table
    assert "data-all-results" not in table
    attributes = overview_sections.all_results_link_attributes(overview)
    assert attributes.startswith("data-all-results ")
    assert "data-result-ids=" in attributes
    for result in included:
        assert f'href="result/{result.id.lower()}.html"' in table
