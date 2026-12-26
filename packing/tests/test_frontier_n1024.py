"""Tests and live Chromium Web Vitals for extended `n = 325..1024` Frontier Survey.

Covers:
- Default `1..324` `frontier.html` remains byte-identical with zero extra JSON and zero Range
  toggle when `available_max_n <= 324`.
- Extended `available_max_n = 1024` `frontier.html` keeps static HTML rows to `1..324` (well
  below `site_urls.HARD_HTML_LIMIT = 2 MB`), stamps `data-frontier-extra` / `data-default-max-n`
  / `data-available-max-n` + `Range: 1-324 | 1-1024` tabs, and emits deterministic
  `atlas-data/frontier-cases-325-1024.json` (`700` entries `325..1024`, zero HTML markup).
- Live headless Chromium (Playwright) verifies:
  - `frontier.html` initial load (`324` visible rows, `CLS <= 0.1`, `LCP <= 4000 ms`, 0 errors).
  - Clicking `1-1024` lazily fetches `atlas-data/frontier-cases-325-1024.json` once, renders
    `1,024` rows, updates `.site-count` to `1024 cases`, updates `n` min/max bounds to `1024`,
    and supports status (`proved`/`open`) + `n` range (`800..900`) filtering across all rows.
  - Clicking dynamically appended rows (`n = 843` and `n = 999`) opens `cases/N.html` via
    `case-popover.js` with zero console/page errors.
  - Toggling back to `1-324` hides extended rows immediately and resets `.site-count` to
    `324 cases`; re-expanding to `1-1024` reuses the in-memory cache without re-fetching.
  - Opening `frontier.html?max-n=1024` honors the URL parameter on load.
  - Opening `atlas.html?max-n=1024` meets Web Vitals budgets (`CLS <= 0.1`, `LCP <= 4000 ms`,
    `longestTaskMs <= 300 ms`) with zero console/page errors.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from devtools import (
    assemble_n1024_lower_bounds,
    check_site_scripts,
    preview_site,
    render_frontier_page,
    render_n1024_cases,
    render_overview,
    site_urls,
)
from devtools import build_atlas_pose_bundle as bundle_builder
from sqpack.probes import applied, probe
from sqpack.yamlio import load_yaml
from tests import site_browser

PACKING = Path(__file__).resolve().parents[1]
STAGED_WITNESS_MANIFEST = (
    PACKING / "storage" / "local" / "staging" / "witnesses-325-1024" / "manifest.json"
)
PROBES = Path(__file__).resolve().parent / "probes"
VITALS_INIT = applied(probe(PROBES, "frontier_n1024/vitals_init"))
VITALS_READ = probe(PROBES, "frontier_n1024/vitals_read")
TABLE_STATE = probe(PROBES, "frontier_n1024/table_state")
ATLAS_INSPECT = probe(PROBES, "atlas_canvas_renderer/inspect")
DESKTOP = {"width": 1280, "height": 900}

EXPECTED_CASE_KEYS: frozenset[str] = frozenset(
    {
        "n",
        "status",
        "reportedStatus",
        "recent",
        "upper",
        "upperApprox",
        "upperCredit",
        "verifiedUpper",
        "verifiedUpperSame",
        "lower",
        "lowerCredit",
        "verifiedLower",
        "verifiedLowerSame",
        "gap",
        "gapVal",
        "claimOnly",
        "isGrid",
        "caseHref",
        "recordLabel",
    }
)


def _synthetic_witness_entries() -> list[dict[str, Any]]:
    """Representative witness entries spanning non-grid, algebraic, claim-only, and grid."""
    return [
        {
            "n": 325,
            "author": "PingYou Ltd (BuddenPing)",
            "claim_only_note": None,
            "kind": "rational",
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "sha256": "4ad2026258a9eb678c2edc4e5abfde11e0d31aa1c96bafba84281e5753556645",
            "side_exact": "18535533905932738/1000000000000000",
            "side_float": 18.535533905932738,
            "source_date": "2026-10-28",
            "source_name": "franciscouzo/square-packing",
            "source_tier": "franciscouzo_construction",
            "source_url": "https://github.com/franciscouzo/square-packing/tree/712c6a6e",
            "witness_file": "n-0325.yaml",
        },
        *[
            {
                "n": n,
                "author": "Canonical integer square grid",
                "claim_only_note": None,
                "kind": "rational",
                "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
                "route2_checker": (
                    "devtools.check_rational_witness_independent(exact-spatial-mpq)"
                ),
                "sha256": f"{n:064x}",
                "side_exact": "19",
                "side_float": 19.0,
                "source_date": None,
                "source_name": "Integer square grid (row-major-y-up)",
                "source_tier": "grid",
                "source_url": None,
                "witness_file": f"n-{n:04d}.yaml",
            }
            for n in (356, 357, 358, 359, 360)
        ],
        {
            "n": 368,
            "author": "Erich Friedman",
            "claim_only_note": None,
            "kind": "algebraic-number-field",
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-Q(sqrt(2)))",
            "route2_checker": "devtools.check_algebraic_witness_independent.check_witness",
            "sha256": "a" * 64,
            "side_exact": "21/2 + 13/2*sqrt(2)",
            "side_float": 19.692388155425117,
            "source_date": "1998",
            "source_name": "Friedman off-centre Q(sqrt(2)) family",
            "source_tier": "friedman_offcentre",
            "source_url": "https://erich-friedman.github.io/packing/squinsqu/",
            "witness_file": "n-0368.yaml",
        },
        {
            "n": 605,
            "author": "Canonical integer square grid",
            "claim_only_note": (
                "Kaggle claim-only bound reported without public coordinates: "
                "s = 24.99912593654495 by Cats and boxes \U0001f63c (2026-10-29); "
                "exact verified witness holds canonical integer grid s = 25."
            ),
            "kind": "rational",
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "sha256": "b" * 64,
            "side_exact": "25",
            "side_float": 25.0,
            "source_date": None,
            "source_name": "Integer square grid (row-major-y-up)",
            "source_tier": "grid",
            "source_url": None,
            "witness_file": "n-0605.yaml",
        },
        {
            "n": 843,
            "author": "avazaku",
            "claim_only_note": None,
            "kind": "rational",
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "sha256": "e" * 64,
            "side_exact": "295196237088858837/10000000000000000",
            "side_float": 29.519623708885884,
            "source_date": "2026-12-01",
            "source_name": "Kaggle competition notebook",
            "source_tier": "evand_seed",
            "source_url": "https://www.kaggle.com/code/avazaku/squares-in-squares",
            "witness_file": "n-0843.yaml",
        },
        {
            "n": 999,
            "author": "malyshevdanil",
            "claim_only_note": None,
            "kind": "rational",
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "sha256": "c" * 64,
            "side_exact": "319950431627126191/10000000000000000",
            "side_float": 31.99504316271262,
            "source_date": "2026-11-24",
            "source_name": "Kaggle competition notebook",
            "source_tier": "evand_seed",
            "source_url": "https://www.kaggle.com/code/malyshevdanil/squares-in-squares",
            "witness_file": "n-0999.yaml",
        },
        {
            "n": 1024,
            "author": "Canonical integer square grid",
            "claim_only_note": None,
            "kind": "rational",
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "sha256": "d" * 64,
            "side_exact": "32",
            "side_float": 32.0,
            "source_date": None,
            "source_name": "Integer square grid (row-major-y-up)",
            "source_tier": "grid",
            "source_url": None,
            "witness_file": "n-1024.yaml",
        },
    ]


def _synthetic_extension_cases(first_n: int, max_n: int) -> list[bundle_builder.CaseGeometry]:
    """Deterministic `first_n..max_n` cases (mixed non-grid + canonical grid)."""
    shades = bundle_builder.canonical_grid_shades()
    house = bundle_builder.house_palette_hexes()
    tilted_color = house[14] if len(house) > 14 else "#dd87b8"
    cases: list[bundle_builder.CaseGeometry] = []
    for n in range(first_n, max_n + 1):
        k = bundle_builder.grid_side_for_n(n)
        row_first = (k - 1) * (k - 1) + 1
        if n in {325, 368, 843, 999} or n < row_first + max(1, k // 2):
            side = k - 0.14
            squares = tuple(
                bundle_builder.SquarePoseFill(
                    cx=((i % k) + 0.5) * (side / k),
                    cy=((i // k) + 0.5) * (side / k),
                    theta_rad=(0.28 if i % 5 == 0 else 0.0),
                    fill=(tilted_color if i % 5 == 0 else shades[2]),
                )
                for i in range(n)
            )
            cases.append(
                bundle_builder.CaseGeometry(
                    n=n,
                    side=side,
                    squares=squares,
                    credit=f"Verified test packing n={n}",
                    has_original=False,
                    provisional=False,
                )
            )
        else:
            cases.append(
                bundle_builder.CaseGeometry(
                    n=n,
                    side=float(k),
                    squares=tuple(bundle_builder.canonical_grid_squares(n, shades=shades)),
                    credit=f"Grid packing n={n}",
                    has_original=False,
                    provisional=False,
                )
            )
    return cases


@pytest.fixture(scope="module")
def rendered_frontier_n1024_site(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    """Build `frontier.html`, `atlas.html`, `cases/325..1024.html`, bundle, and extra JSON."""
    root = Path(tmp_path_factory.mktemp("frontier-n1024-site"))
    bundle_dir = root / "bundle"
    site_dir = root / "site"
    manifest_path = root / "manifest.json"
    manifest_path.write_text(
        json.dumps({"entries": _synthetic_witness_entries()}), encoding="utf-8"
    )

    corpus_cases = bundle_builder.load_corpus_cases(max_n=324, workers=1)
    ext_cases = _synthetic_extension_cases(325, 1024)
    built = bundle_builder.compile_cases_to_bundle(
        [*corpus_cases, *ext_cases],
        primary_shard_max_n=324,
    )
    bundle_builder.write_pose_bundle(built, bundle_dir)

    frontier = render_overview.frontier_page(available_max_n=1024)
    atlas = render_overview.atlas_page(
        available_max_n=1024,
        default_max_n=324,
        pose_bundle="atlas-data/",
    )
    extended_cases = render_n1024_cases.render_extended_case_pages(
        pose_bundle_files=built.files,
        witness_manifest_path=manifest_path,
        n_min=325,
        n_max=1024,
        workers=8,
    )
    extra_frontier = render_overview.frontier_extra_files(
        available_max_n=1024,
        pose_bundle_files=built.files,
        witness_manifest=manifest_path,
    )
    render_overview.write_site(
        site_dir,
        [frontier, atlas, *extended_cases],
        pose_bundle_files=built.files,
        atlas_extra_files=extra_frontier,
    )

    return {
        "site_dir": site_dir,
        "bundle_dir": bundle_dir,
        "manifest_path": manifest_path,
        "built": built,
        "frontier_html": (site_dir / "frontier.html").read_text(encoding="utf-8"),
        "extra_json_bytes": (
            site_dir / "atlas-data" / "frontier-cases-325-1024.json"
        ).read_bytes(),
    }


@pytest.fixture(scope="module")
def frontier_browser() -> Iterator[Any]:
    """Shared headless Chromium browser via `SQPACK_CHROMIUM` discovery."""
    with site_browser.api().sync_playwright() as driver:
        browser = site_browser.launch(driver)
        try:
            yield browser
        finally:
            browser.close()


def test_default_frontier_page_unchanged_and_no_extra_json() -> None:
    """Default `1..324` build emits zero extra JSON and byte-identical `frontier.html`."""
    baseline = render_overview.frontier_page()
    at_324 = render_overview.frontier_page(available_max_n=324)
    assert baseline.html == at_324.html
    assert "data-frontier-extra" not in baseline.html
    assert "data-frontier-ranges" not in baseline.html
    assert "data-frontier-range=" not in baseline.html
    assert 'class="site-table-tools" data-table="frontier" hidden' in baseline.html
    assert render_overview.frontier_extra_files() == {}
    assert render_overview.frontier_extra_files(available_max_n=324, pose_bundle_files={}) == {}


def test_extended_frontier_html_budget_and_json_schema(
    rendered_frontier_n1024_site: dict[str, Any],
) -> None:
    """`frontier.html` stays under 2 MB and `frontier-cases-325-1024.json` matches schema."""
    site_dir: Path = rendered_frontier_n1024_site["site_dir"]
    frontier_html: str = rendered_frontier_n1024_site["frontier_html"]
    raw_json: bytes = rendered_frontier_n1024_site["extra_json_bytes"]
    built: bundle_builder.BuiltBundle = rendered_frontier_n1024_site["built"]
    manifest_path: Path = rendered_frontier_n1024_site["manifest_path"]

    # 1. HTML stays well under HARD_HTML_LIMIT (2 MB) and keeps static rows to 1..324.
    html_bytes = len(frontier_html.encode("utf-8"))
    assert html_bytes < site_urls.HARD_HTML_LIMIT, (
        f"frontier.html is {html_bytes:,} bytes (limit {site_urls.HARD_HTML_LIMIT:,})"
    )
    assert html_bytes < 1_200_000, f"frontier.html unexpectedly large: {html_bytes:,} bytes"
    tbody = frontier_html[frontier_html.index("<tbody>") : frontier_html.index("</tbody>")]
    static_row_ids = re.findall(r'<tr id="n-(\d+)"', tbody)
    assert len(static_row_ids) == 324
    assert static_row_ids[0] == "1"
    assert static_row_ids[-1] == "324"

    # 2. Range tabs and data attributes are stamped onto the frontier tools bar.
    assert 'data-frontier-extra="atlas-data/frontier-cases-325-1024.json"' in frontier_html
    assert 'data-default-max-n="1024"' in frontier_html
    assert 'data-available-max-n="1024"' in frontier_html
    assert "data-frontier-ranges" in frontier_html
    assert 'data-frontier-range="324" aria-selected="false"' in frontier_html
    assert 'data-frontier-range="1024" aria-selected="true"' in frontier_html
    assert ">1\u2013324</button>" in frontier_html
    assert ">1\u20131024</button>" in frontier_html

    # 3. Extended JSON is deterministic, compact, free of HTML tags, and covers 325..1024.
    regenerated = render_frontier_page.frontier_extra_json_bytes(
        available_max_n=1024,
        pose_bundle_files=built.files,
        witness_manifest_path=manifest_path,
    )
    assert raw_json == regenerated
    assert b"<" not in raw_json
    assert 50_000 < len(raw_json) < 350_000, f"unexpected JSON size: {len(raw_json):,} bytes"

    parsed = json.loads(raw_json.decode("utf-8"))
    assert parsed["defaultMaxN"] == 1024
    assert parsed["availableMaxN"] == 1024
    cases = parsed["cases"]
    assert len(cases) == 700
    assert [entry["n"] for entry in cases] == list(range(325, 1025))
    for entry in cases:
        assert set(entry) == EXPECTED_CASE_KEYS
        assert entry["status"] in {"open", "proved"}
        assert entry["reportedStatus"] in {"open", "proved"}
        assert isinstance(entry["recent"], bool)
        assert entry["caseHref"] == f"cases/{entry['n']}.html"
        assert entry["recordLabel"] == f"case {entry['n']}"

    by_n = {entry["n"]: entry for entry in cases}
    assert by_n[325]["status"] == "open"
    assert by_n[325]["recent"] is True
    assert by_n[325]["upperCredit"] == "PingYou Ltd (BuddenPing) 2026"
    assert by_n[356]["status"] == "proved"
    assert by_n[356]["reportedStatus"] == "proved"
    assert by_n[358]["status"] == "proved"
    assert by_n[358]["gap"] == "0"
    assert by_n[358]["gapVal"] == "0"
    assert by_n[368]["upper"] == "21/2 + 13/2\u221a2"
    assert by_n[368]["upperApprox"].startswith("\u2248 19.69238815")
    assert by_n[605]["claimOnly"] is True
    assert by_n[605]["verifiedUpperSame"] is False
    assert by_n[605]["verifiedUpper"] == "25"
    assert by_n[843]["upperCredit"] == "avazaku 2026"
    assert by_n[999]["upperCredit"] == "malyshevdanil 2026"
    assert by_n[1024]["status"] == "proved"
    assert by_n[1024]["recent"] is False
    assert by_n[1024]["isGrid"] is True

    # Pose-bundle fallback without witness manifest also emits compact credits.
    fallback_payload = render_frontier_page.build_extended_frontier_payload(
        available_max_n=1024,
        pose_bundle_files=built.files,
    )
    fallback_325 = next(row for row in fallback_payload["cases"] if row["n"] == 325)
    assert len(fallback_325["upperCredit"]) <= 64
    assert "Regularized drawing" not in fallback_325["upperCredit"]

    # 4. Script inventory and preview allowlist accept the extended build cleanly.
    _, failures = check_site_scripts.inventory(site_dir)
    assert failures == []
    assert preview_site.is_allowed_preview_unregistered(
        "site atlas-data/frontier-cases-325-1024.json: unregistered file",
        allow_bundle=True,
        extended_max_n=1024,
        corpus_last_n=324,
    )

    # 5. Extended case pages emit matching Results > Visual Atlas breadcrumbs and footer links.
    case_325_html = (site_dir / "cases" / "325.html").read_text(encoding="utf-8")
    assert (
        '<nav class="site-breadcrumbs" aria-label="Breadcrumb"><ol>'
        "<li><span>Results</span></li>"
        '<li><a href="../atlas.html">Visual Atlas</a></li>'
        '<li><span aria-current="page">'
        "325 Unit Squares in a Square: Bounds and Best Packing</span></li></ol></nav>"
    ) in case_325_html
    assert '<a href="../atlas.html#atlas-n-325">In the Visual Atlas</a>' in case_325_html
    assert '<a href="../frontier.html#n-325">In the Finite Frontier</a>' in case_325_html


@pytest.mark.skipif(
    not STAGED_WITNESS_MANIFEST.is_file(),
    reason="staged witnesses-325-1024/manifest.json not present in CI checkout",
)
def test_live_700_staged_frontier_json_payload() -> None:
    """Validate `frontier-cases-325-1024.json` generated from all 700 staged witnesses."""
    raw = render_frontier_page.frontier_extra_json_bytes(
        available_max_n=1024,
        witness_manifest_path=STAGED_WITNESS_MANIFEST,
    )
    again = render_frontier_page.frontier_extra_json_bytes(
        available_max_n=1024,
        witness_manifest_path=STAGED_WITNESS_MANIFEST,
    )
    assert raw == again
    assert b"<" not in raw
    assert 100_000 <= len(raw) <= 350_000, f"live JSON size: {len(raw):,} bytes"
    parsed = json.loads(raw.decode("utf-8"))
    assert parsed["defaultMaxN"] == 1024
    assert parsed["availableMaxN"] == 1024
    cases = parsed["cases"]
    assert len(cases) == 700
    assert [entry["n"] for entry in cases] == list(range(325, 1025))
    assert sum(1 for entry in cases if entry["claimOnly"]) == 5
    by_n = {entry["n"]: entry for entry in cases}
    assert by_n[368]["upperApprox"].startswith("\u2248 19.69238815")
    assert by_n[843]["upperCredit"] == "avazaku 2026"
    assert by_n[999]["upperCredit"] == "malyshevdanil 2026"
    assert by_n[1024]["status"] == "proved"


def test_live_chromium_frontier_n1024_toggle_filter_popover_and_vitals(
    rendered_frontier_n1024_site: dict[str, Any],
    frontier_browser: Any,
) -> None:
    """Headless Chromium verifies Web Vitals, lazy load, filters, popover, and range toggle."""
    site_dir: Path = rendered_frontier_n1024_site["site_dir"]
    server = preview_site.serve(site_dir, 0)
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        context = frontier_browser.new_context(viewport=DESKTOP)
        context.add_init_script(VITALS_INIT)
        page = context.new_page()
        errors: list[str] = []
        json_requests: list[str] = []
        case_requests: list[str] = []

        def on_console(msg: Any) -> None:
            if msg.type == "error":
                errors.append(f"console.error: {msg.text}")

        def on_pageerror(err: Any) -> None:
            errors.append(f"pageerror: {err}")

        def on_request(req: Any) -> None:
            req_url = str(req.url)
            if req_url.endswith("/atlas-data/frontier-cases-325-1024.json"):
                json_requests.append(req_url)
            match = re.search(r"/cases/(\d+)\.html$", req_url)
            if match is not None:
                case_requests.append(match.group(1))

        page.on("console", on_console)
        page.on("pageerror", on_pageerror)
        page.on("request", on_request)

        try:
            # 1. Initial load: defaults to 1..1024, fetches JSON once, Web Vitals within budget.
            page.goto(f"{base}/frontier.html", wait_until="load")
            page.locator("tr#n-1024").wait_for(state="attached", timeout=10_000)
            page.locator('.site-table-tools[data-frontier-max-n="1024"]').wait_for(
                state="attached", timeout=10_000
            )
            page.wait_for_timeout(200)
            vitals = page.evaluate(VITALS_READ)
            assert vitals is not None
            assert vitals["supported"] is True
            assert vitals["cls"] <= 0.1, f"frontier.html CLS {vitals['cls']:.4f} > 0.1"
            assert vitals["lcpMs"] <= 4000, f"frontier.html LCP {vitals['lcpMs']:.1f}ms > 4000"
            print(
                f"\n[Web Vitals frontier.html] CLS={vitals['cls']:.4f} "
                f"LCP={vitals['lcpMs']:.1f}ms longestTaskMs={vitals['longestTaskMs']:.1f}ms "
                f"blockingMs={vitals['blockingMs']:.1f}ms"
            )

            tab_1024 = page.locator('button[data-frontier-range="1024"]')
            tab_324 = page.locator('button[data-frontier-range="324"]')

            state_1024 = page.evaluate(TABLE_STATE)
            assert len(json_requests) == 1
            assert state_1024["visibleRows"] == 1024
            assert state_1024["totalRows"] == 1024
            assert state_1024["extendedRows"] == 700
            assert state_1024["visibleExtendedRows"] == 700
            assert state_1024["countText"] == "1024 cases"
            assert state_1024["selectedRange"] == "1024"
            assert state_1024["nMinMaxAttr"] == "1024"
            assert state_1024["nMaxMaxAttr"] == "1024"
            assert state_1024["nMaxPlaceholder"] == "1024"
            assert "max-n" not in state_1024["urlSearch"]

            # 3. Status filter (`proved` / `open`) works across extended rows.
            status_select = page.locator('.site-table-tools select[data-filter="status"]')
            status_select.select_option("proved")
            proved_state = page.evaluate(TABLE_STATE)
            proved_count = proved_state["visibleRows"]
            assert proved_count > 50
            assert proved_state["countText"] == f"{proved_count} of 1024 cases"
            assert page.locator("tr#n-358").is_visible()
            assert page.locator("tr#n-1024").is_visible()
            assert not page.locator("tr#n-843").is_visible()

            status_select.select_option("open")
            open_state = page.evaluate(TABLE_STATE)
            open_count = open_state["visibleRows"]
            assert open_count + proved_count == 1024
            assert open_state["countText"] == f"{open_count} of 1024 cases"
            assert page.locator("tr#n-843").is_visible()
            assert page.locator("tr#n-999").is_visible()
            assert not page.locator("tr#n-1024").is_visible()
            status_select.select_option("")

            # 4. `n` range filter (`from 800 to 900`) filters cleanly across extended rows.
            min_input = page.locator(
                '.site-table-tools input[data-filter="n"][data-bound="min"]'
            )
            max_input = page.locator(
                '.site-table-tools input[data-filter="n"][data-bound="max"]'
            )
            min_input.fill("800")
            max_input.fill("900")
            range_state = page.evaluate(TABLE_STATE)
            assert range_state["visibleRows"] == 101
            assert range_state["countText"] == "101 of 1024 cases"
            assert range_state["firstVisibleN"] == "800"
            assert range_state["lastVisibleN"] == "900"

            # 5. Click extended row `n = 843` (non-link cell) -> opens case popover cleanly.
            row_843_cell = page.locator("tr#n-843 td:nth-child(4)")
            row_843_cell.scroll_into_view_if_needed()
            row_843_cell.click()
            pop_843 = page.locator('[data-case-popover] article.site-case[data-case="843"]')
            pop_843.wait_for(state="visible", timeout=10_000)
            assert "843" in case_requests
            assert pop_843.locator("figure.site-case-figure svg path").count() > 0
            assert page.locator("tr#n-843").get_attribute("aria-expanded") == "true"
            page.keyboard.press("Escape")
            page.wait_for_timeout(100)

            # Clear range filter, click extended row `n = 999` -> opens case popover cleanly.
            min_input.fill("")
            max_input.fill("")
            row_999_cell = page.locator("tr#n-999 td:nth-child(4)")
            row_999_cell.scroll_into_view_if_needed()
            row_999_cell.click()
            pop_999 = page.locator('[data-case-popover] article.site-case[data-case="999"]')
            pop_999.wait_for(state="visible", timeout=10_000)
            assert "999" in case_requests
            assert pop_999.locator("figure.site-case-figure svg path").count() > 0
            page.keyboard.press("Escape")
            page.wait_for_timeout(100)

            # 6. Toggle down to `1-324` -> hides extended rows immediately & sets ?max-n=324.
            tab_324.click()
            page.wait_for_timeout(100)
            state_back = page.evaluate(TABLE_STATE)
            assert state_back["visibleRows"] == 324
            assert state_back["visibleExtendedRows"] == 0
            assert state_back["countText"] == "324 cases"
            assert state_back["selectedRange"] == "324"
            assert state_back["nMaxMaxAttr"] == "324"
            assert state_back["nMaxPlaceholder"] == "324"
            assert "max-n=324" in state_back["urlSearch"]

            # 7. Re-expanding to `1-1024` uses memory cache without re-fetching JSON.
            tab_1024.click()
            page.wait_for_timeout(100)
            state_cached = page.evaluate(TABLE_STATE)
            assert state_cached["visibleRows"] == 1024
            assert state_cached["countText"] == "1024 cases"
            assert "max-n" not in state_cached["urlSearch"]
            assert len(json_requests) == 1

            # 8. Direct `?max-n=324` navigation opens at 324 without fetching extended JSON.
            direct_json_requests: list[str] = []
            direct_page = context.new_page()
            direct_page.on("console", on_console)
            direct_page.on("pageerror", on_pageerror)
            direct_page.on(
                "request",
                lambda req: (
                    direct_json_requests.append(req.url)
                    if "frontier-cases-325-1024.json" in req.url
                    else None
                ),
            )
            try:
                direct_page.goto(f"{base}/frontier.html?max-n=324", wait_until="load")
                direct_page.wait_for_timeout(150)
                direct_state = direct_page.evaluate(TABLE_STATE)
                assert direct_state["visibleRows"] == 324
                assert direct_state["countText"] == "324 cases"
                assert direct_state["selectedRange"] == "324"
                assert direct_json_requests == []
            finally:
                direct_page.close()

            assert errors == [], f"frontier.html reported browser errors: {errors}"
        finally:
            context.close()
    finally:
        server.shutdown()
        server.server_close()


def test_live_chromium_atlas_n1024_web_vitals(
    rendered_frontier_n1024_site: dict[str, Any],
    frontier_browser: Any,
) -> None:
    """`atlas.html?max-n=1024` satisfies Web Vitals budgets with zero console/page errors."""
    site_dir: Path = rendered_frontier_n1024_site["site_dir"]
    server = preview_site.serve(site_dir, 0)
    try:
        url = f"http://127.0.0.1:{server.server_port}/atlas.html?max-n=1024"
        context = frontier_browser.new_context(viewport=DESKTOP)
        context.add_init_script(VITALS_INIT)
        page = context.new_page()
        errors: list[str] = []

        def on_console(msg: Any) -> None:
            if msg.type == "error":
                errors.append(f"console.error: {msg.text}")

        def on_pageerror(err: Any) -> None:
            errors.append(f"pageerror: {err}")

        page.on("console", on_console)
        page.on("pageerror", on_pageerror)

        try:
            page.goto(url, wait_until="load")
            page.locator('[data-atlas-grid][data-atlas-canvas-ready="true"]').wait_for(
                state="attached", timeout=15_000
            )
            page.wait_for_timeout(250)

            vitals = page.evaluate(VITALS_READ)
            assert vitals is not None
            assert vitals["supported"] is True
            print(
                f"\n[Web Vitals atlas.html?max-n=1024] CLS={vitals['cls']:.4f} "
                f"LCP={vitals['lcpMs']:.1f}ms longestTaskMs={vitals['longestTaskMs']:.1f}ms "
                f"blockingMs={vitals['blockingMs']:.1f}ms longTasks={vitals['longTaskCount']}"
            )
            assert vitals["cls"] <= 0.1, f"atlas.html?max-n=1024 CLS {vitals['cls']:.4f} > 0.1"
            assert vitals["lcpMs"] <= 4000, (
                f"atlas.html?max-n=1024 LCP {vitals['lcpMs']:.1f}ms > 4000"
            )
            assert vitals["longestTaskMs"] <= 300, (
                f"atlas.html?max-n=1024 longestTaskMs {vitals['longestTaskMs']:.1f}ms > 300"
            )

            info = page.evaluate(ATLAS_INSPECT)
            assert info is not None
            assert info["state"]["maxN"] == 1024
            assert info["state"]["loadedShards"] == [0, 1]
            assert info["nonBlankPixels"] > 0
            assert errors == [], f"atlas.html?max-n=1024 reported browser errors: {errors}"
        finally:
            context.close()
    finally:
        server.shutdown()
        server.server_close()


def test_extended_page_names_the_registered_lower_bounds_it_leaves_out() -> None:
    """The assembler for n = 325..1024 does not use every registered lower bound.

    The page names each one it leaves out (Review E of #1336, E2). The list is read from
    the register: a confirmed lower bound, not used by the assembler, that lists a count
    above 324 or is stated for every k. It goes when `think-6k5p` folds them in."""
    source = Path(assemble_n1024_lower_bounds.__file__).read_text(encoding="utf-8")
    register = load_yaml((PACKING / "frontier/results.yaml").read_text(encoding="utf-8"))
    every_k = re.compile(r"\b(?:all|every)(?: integers?)? `?k`?\b")
    left_out = []
    for record in register["results"]:
        if record["kind"] not in {"lower-bound", "optimality"} or record["id"] in source:
            continue
        if record["verification"] < "V3" or record["confirmation"] < "C2":
            continue
        scope = record["scope"]
        counts = scope.get("n_values") or ()
        n_max = int(scope.get("n_max") or 0)
        if any(n > 324 for n in counts) or n_max > 324 or every_k.search(record["claim"]):
            left_out.append(record["id"])
    # T-395 proves s(k^2 + k - 5) > k + 1/2 for every k >= 6; the table shows less.
    assert "T-395" in left_out
    shown = assemble_n1024_lower_bounds.assemble_lower_bounds(n_min=457, n_max=457)
    assert float(shown["records"][0]["verified_lower_bound"]["value"]) < 21.5

    page = render_overview.frontier_page(available_max_n=1024).html
    lead = page[: page.index('id="frontier-table"')]
    note = " ".join(lead.split()).split("the lower bounds leave out", 1)[1]
    note = note.split("so the gaps shown", 1)[0]
    assert re.findall(r'href="result/(t-\d+)\.html"', note) == [r.lower() for r in left_out]
    words = {4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}
    count_word = words.get(len(left_out), str(len(left_out)))
    assert note.strip().startswith(f"{count_word} registered theorems")
