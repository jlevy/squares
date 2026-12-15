"""Tests for `n = 325..1024` case record export, parallel HTML rendering, and popover flow.

Covers:
- Part A (`SquarePackingCase/v2` frontmatter + Markdown export & Draft 2020-12 schema
  validation across synthetic `n = 325, 356..360, 368, 605 (claim-only), 999 (regularized),
  1024 (perfect square)`, plus live validation of all 700 staged records when
  `packing/storage/local/staging/witnesses-325-1024/manifest.json` is present).
- Part B (fast parallel `cases/325..1024.html` rendering from compiled pose bundles with
  optional witness/regularization manifests and clean `meta.json`-only fallback, inline SVG
  figures, `324 <-> 325 <-> ... <-> 1024` steppers, `check_site_scripts.inventory`, and
  `check_published_site.local_head_checks`).
- Wiring into `render_overview.py` and `preview_site.py` (including extended-case allowlist
  in `preview_site` checks).
- Live headless Chromium (Playwright): open `atlas.html?max-n=1024`, click tiles above 324
  (`n = 325` and `n = 999`), confirm `case-popover.js` fetches `cases/N.html` cleanly with
  zero console/page errors, and confirm `ArrowLeft` / `ArrowRight` steps across `324 <-> 325`.
"""

from __future__ import annotations

import json
import re
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import yaml
from PIL import Image

from devtools import (
    assemble_n1024_lower_bounds as lower_bounds,
)
from devtools import (
    build_atlas_pose_bundle as bundle_builder,
)
from devtools import (
    check_published_site,
    check_site_scripts,
    overview_sections,
    preview_site,
    render_n1024_cases,
    render_overview,
)
from sqpack.probes import probe
from tests import site_browser

PACKING = Path(__file__).resolve().parents[1]
STAGED_WITNESS_MANIFEST = (
    PACKING / "storage" / "local" / "staging" / "witnesses-325-1024" / "manifest.json"
)
STAGED_REGULARIZED_DIR = PACKING / "storage" / "local" / "staging" / "regularized-325-1024"
PROBES = Path(__file__).resolve().parent / "probes"
ACTION = probe(PROBES, "atlas_canvas_renderer/action")
INSPECT = probe(PROBES, "atlas_canvas_renderer/inspect")
DESKTOP = {"width": 1280, "height": 900}


def _synthetic_witness_entries() -> list[dict[str, Any]]:
    """Synthetic manifest entries exercising every scalar kind, family, and claim-only path."""
    return [
        {
            "n": 325,
            "author": "PingYou Ltd (BuddenPing)",
            "claim_only_note": None,
            "delta_vs_evand": 0.0,
            "derived_by_deletion_from": None,
            "evand_credit": {
                "catalog": "evand/square-packing@06d9a459",
                "date": "2026-10-15",
                "src": "GitHub franciscouzo/square-packing",
                "url": "https://github.com/franciscouzo/square-packing/tree/58a7833",
                "who": "Francisco Couzo",
            },
            "evand_ref": 18.535533905932738,
            "kind": "rational",
            "pairs_tested": 606,
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route1_ok": True,
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "route2_ok": True,
            "sha256": "4ad2026258a9eb678c2edc4e5abfde11e0d31aa1c96bafba84281e5753556645",
            "side_exact": "18535533905932738/1000000000000000",
            "side_float": 18.535533905932738,
            "source_date": "2026-10-28",
            "source_name": "franciscouzo/square-packing (exact square tiling and L-border)",
            "source_tier": "franciscouzo_construction",
            "source_url": "https://github.com/franciscouzo/square-packing/tree/712c6a6e",
            "witness_file": "n-0325.yaml",
        },
        *[
            {
                "n": n,
                "author": "Canonical integer square grid",
                "claim_only_note": None,
                "delta_vs_evand": 0.0,
                "derived_by_deletion_from": None,
                "evand_credit": None,
                "evand_ref": 19.0,
                "kind": "rational",
                "pairs_tested": 680,
                "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
                "route1_ok": True,
                "route2_checker": (
                    "devtools.check_rational_witness_independent(exact-spatial-mpq)"
                ),
                "route2_ok": True,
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
            "delta_vs_evand": 0.0,
            "derived_by_deletion_from": None,
            "evand_credit": {
                "catalog": "evand/square-packing@06d9a459",
                "date": "2026-10-17",
                "src": "GitHub franciscouzo/square-packing",
                "url": "https://github.com/franciscouzo/square-packing/tree/af8cb79",
                "who": "lollipoll",
            },
            "evand_ref": 19.692388155425117,
            "kind": "algebraic-number-field",
            "pairs_tested": 698,
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-Q(sqrt(2)))",
            "route1_ok": True,
            "route2_checker": "devtools.check_algebraic_witness_independent.check_witness",
            "route2_ok": True,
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
            "delta_vs_evand": 0.0,
            "derived_by_deletion_from": None,
            "evand_credit": None,
            "evand_ref": 25.0,
            "kind": "rational",
            "pairs_tested": 1160,
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route1_ok": True,
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "route2_ok": True,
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
            "n": 999,
            "author": "areebbb",
            "claim_only_note": None,
            "delta_vs_evand": 0.0,
            "derived_by_deletion_from": None,
            "evand_credit": {
                "catalog": "evand/square-packing@06d9a459",
                "date": "2026-11-23",
                "src": "Kaggle competition notebook",
                "url": "https://www.kaggle.com/code/areebbb/sis-how-tight-can-1-000-packings-get",
                "who": "areebbb",
            },
            "evand_ref": 31.94567890123456,
            "kind": "rational",
            "pairs_tested": 1950,
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route1_ok": True,
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "route2_ok": True,
            "sha256": "c" * 64,
            "side_exact": "31945678901234561/1000000000000000",
            "side_float": 31.94567890123456,
            "source_date": "2026-11-23",
            "source_name": "Kaggle competition notebook",
            "source_tier": "evand_seed",
            "source_url": "https://www.kaggle.com/code/areebbb/sis-how-tight-can-1-000-packings-get",
            "witness_file": "n-0999.yaml",
        },
        {
            "n": 1024,
            "author": "Canonical integer square grid",
            "claim_only_note": None,
            "delta_vs_evand": 0.0,
            "derived_by_deletion_from": None,
            "evand_credit": None,
            "evand_ref": 32.0,
            "kind": "rational",
            "pairs_tested": 1984,
            "route1_checker": "sqpack.witness+sqpack.verify(exact-spatial-mpq)",
            "route1_ok": True,
            "route2_checker": "devtools.check_rational_witness_independent(exact-spatial-mpq)",
            "route2_ok": True,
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


def _synthetic_regularization_manifest() -> dict[str, Any]:
    return {
        "contract": "packing.squares:RegularizeBatchManifest/v1",
        "entries": [
            {
                "n": 325,
                "state": "decided-no-better",
                "drawn": "house",
                "canonical_grid": False,
                "generator": None,
                "view": None,
                "flip": {"rotate": 90, "flip": False, "decided_by": "quadrants"},
            },
            {
                "n": 999,
                "state": "regularized",
                "drawn": "view",
                "canonical_grid": False,
                "generator": "regularize_grid_slack/3",
                "view": "views/n-0999-regularized.yaml.gz",
                "flip": {"rotate": 270, "flip": True, "decided_by": "quadrants"},
            },
            {
                "n": 1024,
                "state": "regular-as-published",
                "drawn": "house",
                "canonical_grid": True,
                "generator": None,
                "view": None,
                "flip": {"rotate": 0, "flip": False, "decided_by": "identity"},
            },
        ],
    }


def _synthetic_extension_cases(first_n: int, max_n: int) -> list[bundle_builder.CaseGeometry]:
    """Deterministic `first_n..max_n` geometry (mixed non-grid, original variant, and grid)."""
    shades = bundle_builder.canonical_grid_shades()
    house = bundle_builder.house_palette_hexes()
    tilted_color = house[14] if len(house) > 14 else "#dd87b8"
    cases: list[bundle_builder.CaseGeometry] = []
    for n in range(first_n, max_n + 1):
        k = bundle_builder.grid_side_for_n(n)
        row_first = (k - 1) * (k - 1) + 1
        if n in {325, 368, 999} or n < row_first + max(1, k // 2):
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
            has_orig = n == 999
            cases.append(
                bundle_builder.CaseGeometry(
                    n=n,
                    side=side,
                    squares=squares,
                    credit=f"Verified test packing n={n}",
                    has_original=has_orig,
                    orig_side=side if has_orig else None,
                    orig_squares=squares if has_orig else None,
                    orig_credit=f"Original published packing n={n}" if has_orig else None,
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


def test_export_synthetic_square_packing_case_v2_records(tmp_path: Path) -> None:
    """Synthetic `325, 356..360, 368, 605, 999, 1024` records pass full v2 schema validation."""
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps({"entries": _synthetic_witness_entries()}), encoding="utf-8"
    )
    reg_path = tmp_path / "regularization-manifest.json"
    reg_path.write_text(json.dumps(_synthetic_regularization_manifest()), encoding="utf-8")
    out_dir = tmp_path / "frontier-out"

    report = render_n1024_cases.export_frontier_cases(
        manifest_path,
        out_dir,
        regularization_manifest_path=reg_path,
        n_min=325,
        n_max=1024,
        validate=True,
    )
    assert report["count"] == 10
    assert report["validation_errors"] == 0
    assert report["claim_only_count"] == 1
    assert report["regularized_count"] == 1
    # Proved: 358 (k^2-3), 359 (k^2-2), 360 (k^2-1), 1024 (k^2).
    assert report["by_status"] == {"open": 6, "proved": 4}
    # Reported proved adds 357 (k^2-4) and 356 (k^2-5).
    assert report["by_reported_status"] == {"open": 4, "proved": 6}

    # Re-parse every written `.md` file from disk and validate against schema.
    parsed: dict[int, dict[str, Any]] = {}
    for md_path in sorted(out_dir.glob("n-*.md")):
        raw_text = md_path.read_text(encoding="utf-8")
        assert render_n1024_cases.GCS_WITNESS_CUSTODY_URI in raw_text
        doc = yaml.safe_load(raw_text.split("---\n", 2)[1])
        assert doc["softschema"]["contract"] == "packing.squares:SquarePackingCase/v2"
        assert doc["softschema"]["status"] == "enforced"
        payload = doc["packing"]
        assert render_n1024_cases.validate_case_payload(payload) == []
        parsed[int(payload["n"])] = payload

    # n = 368: Friedman off-centre Q(sqrt(2)) exact algebraic form preserved.
    assert parsed[368]["verified_upper_bound"]["exact_form"] == "21/2 + 13/2*sqrt(2)"
    assert parsed[368]["reported_upper_bound"]["algebraic_degree"] == 2
    assert parsed[368]["reported_upper_bound"]["found_by"] == ["Erich Friedman"]

    # n = 605: Kaggle claim-only upper bound separated from verified grid ceiling + blocker.
    assert parsed[605]["reported_upper_bound"]["value"] == "24.99912593654495"
    assert parsed[605]["verified_upper_bound"]["value"] == "25"
    assert parsed[605]["verified_upper_bound"]["exact_form"] == "25"
    assert len(parsed[605]["blockers"]) == 1
    assert parsed[605]["blockers"][0]["kind"] == "source-evidence"

    # n = 999: admitted regularized view emitted cleanly under schema constraints.
    assert "regularization" in parsed[999]
    reg_999 = parsed[999]["regularization"]
    assert reg_999["items"][0]["generator"] == "regularize_grid_slack/3"
    assert reg_999["items"][0]["credit"].startswith(
        "Squares Project regularization, building on Evan Daniel's method "
        "(regularize_grid_slack/3, evand/square-packing, MIT)"
    )
    assert reg_999["note"].startswith(
        "Squares Project regularization, building on Evan Daniel's method "
        "(regularize_grid_slack/3)"
    )
    assert "regularization" not in parsed[325]
    assert "regularization" not in parsed[1024]

    # n = 1024: perfect square proved optimal.
    assert parsed[1024]["status"] == "proved"
    assert parsed[1024]["reported_status"] == "proved"
    assert parsed[1024]["verified_upper_bound"]["exact_form"] == "32"
    assert parsed[1024]["verified_lower_bound"]["exact_form"] == "32"


@pytest.mark.skipif(
    not STAGED_WITNESS_MANIFEST.is_file(),
    reason="staged witnesses-325-1024/manifest.json not present in CI checkout",
)
def test_live_700_staged_records_pass_square_packing_case_v2_schema(tmp_path: Path) -> None:
    """Validate all 700 live staged `n = 325..1024` records against `SquarePackingCase/v2`."""
    reg_arg = STAGED_REGULARIZED_DIR if STAGED_REGULARIZED_DIR.is_dir() else None
    out_dir = tmp_path / "live-frontier-700"
    report = render_n1024_cases.export_frontier_cases(
        STAGED_WITNESS_MANIFEST,
        out_dir,
        regularization_manifest_path=reg_arg,
        n_min=325,
        n_max=1024,
        validate=True,
    )
    assert report["count"] == 700
    assert report["n_min"] == 325
    assert report["n_max"] == 1024
    assert report["validation_errors"] == 0
    assert report["claim_only_count"] == 5
    assert len(list(out_dir.glob("n-*.md"))) == 700


def test_preview_site_extended_unregistered_allowlist() -> None:
    """`preview_site` allows only expected extended `cases/325..max_n.html` when requested."""
    allow = preview_site.is_allowed_preview_unregistered

    # Default mode (`extended_max_n=None`): no extended cases allowed.
    assert not allow(
        "site cases/325.html: unregistered file",
        allow_bundle=False,
        extended_max_n=None,
        corpus_last_n=324,
    )
    # Extended mode (`extended_max_n=1024`): allows 325..1024 and atlas-data/, rejects extras.
    assert allow(
        "site cases/325.html: unregistered file",
        allow_bundle=True,
        extended_max_n=1024,
        corpus_last_n=324,
    )
    assert allow(
        "site cases/1024.html: unregistered file",
        allow_bundle=True,
        extended_max_n=1024,
        corpus_last_n=324,
    )
    assert allow(
        "site atlas-data/poses-325-1024.bin: unregistered file",
        allow_bundle=True,
        extended_max_n=1024,
        corpus_last_n=324,
    )
    assert not allow(
        "site cases/1025.html: unregistered file",
        allow_bundle=True,
        extended_max_n=1024,
        corpus_last_n=324,
    )
    assert not allow(
        "site cases/324.html: unregistered file",
        allow_bundle=True,
        extended_max_n=1024,
        corpus_last_n=324,
    )
    assert not allow(
        "site stray.html: unregistered file",
        allow_bundle=True,
        extended_max_n=1024,
        corpus_last_n=324,
    )


def _synthetic_case_324_page() -> render_overview.Page:
    """Fast `cases/324.html` matching `render_case_pages` DOM without full corpus KPress."""
    left_arrow = overview_sections.arrow_icon("left")
    body = (
        '<article class="site-case" data-case="324" data-status="proved">'
        '<header class="site-case-head" data-kpress-prose-font="sans">'
        '<span class="site-card-label site-case-eyebrow">Case record</span>'
        '<div class="site-case-title-line">'
        '<h1 class="site-case-title" id="case-title"><var>n</var> = 324</h1>'
        '<nav class="site-case-steps" aria-label="Cases">'
        f'<a href="cases/323.html" rel="prev" data-case-step="323" '
        f'aria-label="Previous case, n = 323" title="n = 323">{left_arrow}</a>'
        "</nav></div>"
        '<p class="site-case-status"><span class="site-chip" data-case-status="proved">'
        "proved</span></p>"
        '<p class="site-case-interval"><var>s</var>(324) = 18</p></header></article>'
    )
    meta = render_overview.PageMeta(
        "324 Unit Squares in a Square: Bounds and Best Packing",
        (
            "Packing 324 unit squares: verified side bounds 18 to 18; "
            "best packing by grid. Case proved optimal."
        ),
        "cases/324.html",
        structured_data=(
            render_overview.breadcrumb_data(
                ("Home", "index.html"), ("Atlas", "atlas.html"), ("n = 324", "cases/324.html")
            ),
        ),
    )
    return render_overview.static_content_page(body, meta=meta, current="atlas")


@pytest.fixture(scope="module")
def rendered_extended_site(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    """Build a `1..1024` pose bundle, `atlas.html`, `cases/324.html`, and `325..1024`."""
    root = Path(tmp_path_factory.mktemp("render-n1024-cases-site"))
    bundle_dir = root / "bundle"
    site_dir = root / "site"
    manifest_path = root / "manifest.json"
    reg_path = root / "regularization-manifest.json"

    manifest_path.write_text(
        json.dumps({"entries": _synthetic_witness_entries()}), encoding="utf-8"
    )
    reg_path.write_text(json.dumps(_synthetic_regularization_manifest()), encoding="utf-8")

    corpus_cases = bundle_builder.load_corpus_cases(max_n=324, workers=1)
    ext_cases = _synthetic_extension_cases(325, 1024)
    built = bundle_builder.compile_cases_to_bundle(
        [*corpus_cases, *ext_cases],
        primary_shard_max_n=324,
    )
    bundle_builder.write_pose_bundle(built, bundle_dir)

    atlas = render_overview.atlas_page(
        available_max_n=1024,
        default_max_n=324,
        pose_bundle="atlas-data/",
    )
    case_324_raw = _synthetic_case_324_page()
    case_324 = render_n1024_cases.link_case_324_to_extended(case_324_raw, next_n=325)

    started = time.perf_counter()
    extended = render_n1024_cases.render_extended_case_pages(
        pose_bundle_files=built.files,
        witness_manifest_path=manifest_path,
        regularization_manifest_path=reg_path,
        n_min=325,
        n_max=1024,
        workers=8,
    )
    render_seconds = time.perf_counter() - started

    render_overview.write_site(
        site_dir,
        [atlas, case_324, *extended],
        pose_bundle_files=built.files,
    )
    # Write a valid 1200x630 PNG social card without requiring system libcairo.
    card_path = site_dir / render_overview.SOCIAL_CARD
    Image.new(
        "RGB",
        (render_overview.SOCIAL_CARD_WIDTH, render_overview.SOCIAL_CARD_HEIGHT),
        color=(255, 255, 255),
    ).save(card_path, format="PNG")

    return {
        "site_dir": site_dir,
        "bundle_dir": bundle_dir,
        "built": built,
        "case_324": case_324,
        "extended": extended,
        "render_seconds": render_seconds,
    }


def test_parallel_extended_case_pages_contract_and_checks(
    rendered_extended_site: dict[str, Any],
) -> None:
    """700 extended pages satisfy DOM, SVG, stepper, head, script, and determinism checks."""
    site_dir: Path = rendered_extended_site["site_dir"]
    built: bundle_builder.BuiltBundle = rendered_extended_site["built"]
    extended: list[render_overview.Page] = rendered_extended_site["extended"]
    case_324: render_overview.Page = rendered_extended_site["case_324"]

    assert len(extended) == 700
    assert extended[0].name == "cases/325.html"
    assert extended[-1].name == "cases/1024.html"

    # Case 324 links cleanly forward to 325 (and linking is idempotent).
    assert 'href="325.html" rel="next" data-case-step="325"' in case_324.html
    assert render_n1024_cases.link_case_324_to_extended(case_324, next_n=325) == case_324

    by_name = {page.name: page.html for page in extended}

    # Verify DOM contract on representative non-grid, claim-only, regularized, and grid pages.
    html_325 = by_name["cases/325.html"]
    assert '<article class="site-case" data-case="325" data-status="open">' in html_325
    assert 'href="324.html" rel="prev" data-case-step="324"' in html_325
    assert 'href="326.html" rel="next" data-case-step="326"' in html_325
    assert '<svg viewBox="-10 -10 1020 1020"' in html_325
    assert "<path fill=" in html_325
    assert "PingYou Ltd (BuddenPing)" in html_325
    assert "decided-no-better" in html_325

    html_605 = by_name["cases/605.html"]
    assert '<article class="site-case" data-case="605" data-status="open">' in html_605
    assert "24.99912593" in html_605
    assert "Cats and boxes" in html_605
    assert "Open questions" in html_605

    html_999 = by_name["cases/999.html"]
    assert '<article class="site-case" data-case="999" data-status="open">' in html_999
    assert (
        "Squares Project regularization, building on Evan Daniel\u2019s method "
        "(regularize_grid_slack/3)"
    ) in html_999
    assert '<details class="site-case-published"><summary>As published</summary>' in html_999

    html_1024 = by_name["cases/1024.html"]
    assert '<article class="site-case" data-case="1024" data-status="proved">' in html_1024
    assert 'href="1023.html" rel="prev" data-case-step="1023"' in html_1024
    assert 'rel="next"' not in html_1024

    # Fallback mode with pose-bundle ONLY (no witness manifest) produces valid pages.
    fallback = render_n1024_cases.render_extended_case_pages(
        pose_bundle_files=built.files,
        n_min=325,
        n_max=328,
        workers=1,
    )
    assert len(fallback) == 4
    assert '<article class="site-case" data-case="325"' in fallback[0].html
    assert "Verified test packing n=325" in fallback[0].html

    # Serial vs parallel determinism check on subset.
    serial_sub = render_n1024_cases.render_extended_case_pages(
        pose_bundle_files=built.files,
        n_min=325,
        n_max=360,
        workers=1,
    )
    parallel_sub = render_n1024_cases.render_extended_case_pages(
        pose_bundle_files=built.files,
        n_min=325,
        n_max=360,
        workers=4,
    )
    assert serial_sub == parallel_sub

    # Script inventory passes with ZERO failures across all 701 case pages + atlas.html.
    declarations, script_failures = check_site_scripts.inventory(site_dir)
    assert script_failures == []
    assert any("case-popover." in item.source for item in declarations)

    # Local head checks pass on all rendered extended case pages.
    head_results = check_published_site.local_head_checks(site_dir)
    head_failures = [line for passed, line in head_results if not passed]
    assert head_failures == []

    # Sanity check: extended case pages stay well under the 300 KB case HTML ceiling.
    max_bytes = max(len(page.html.encode("utf-8")) for page in extended)
    assert max_bytes < 250_000, f"largest extended case page was {max_bytes} bytes"


@pytest.fixture(scope="module")
def popover_browser() -> Iterator[Any]:
    """Shared headless Chromium browser via `SQPACK_CHROMIUM` discovery."""
    with site_browser.api().sync_playwright() as driver:
        browser = site_browser.launch(driver)
        try:
            yield browser
        finally:
            browser.close()


def test_live_chromium_atlas_n1024_popover_and_324_325_stepping(
    rendered_extended_site: dict[str, Any],
    popover_browser: Any,
) -> None:
    """Clicking tiles above 324 opens `cases/N.html` popover and steps across `324 <-> 325`."""
    site_dir: Path = rendered_extended_site["site_dir"]
    server = preview_site.serve(site_dir, 0)
    try:
        url = f"http://127.0.0.1:{server.server_port}/atlas.html?max-n=1024"
        page = popover_browser.new_page(viewport=DESKTOP)
        errors: list[str] = []
        case_requests: list[str] = []

        def on_console(msg: Any) -> None:
            if msg.type == "error":
                errors.append(f"console.error: {msg.text}")

        def on_pageerror(err: Any) -> None:
            errors.append(f"pageerror: {err}")

        def on_request(req: Any) -> None:
            req_url = str(req.url)
            match = re.search(r"/cases/(\d+)\.html$", req_url)
            if match is not None:
                case_requests.append(match.group(1))

        page.on("console", on_console)
        page.on("pageerror", on_pageerror)
        page.on("request", on_request)

        try:
            page.goto(url, wait_until="load")
            page.locator('[data-atlas-grid][data-atlas-canvas-ready="true"]').wait_for(
                state="attached", timeout=15_000
            )
            page.wait_for_timeout(150)

            info = page.evaluate(INSPECT)
            assert info is not None
            assert info["state"]["maxN"] == 1024

            # Scroll to tile n = 325 and click its center on the canvas.
            res_325 = page.evaluate(ACTION, {"kind": "scrollToCase", "n": 325})
            rect_325 = res_325["rect"]
            assert rect_325 is not None
            assert rect_325["width"] > 0
            page.mouse.click(
                rect_325["left"] + rect_325["width"] / 2,
                rect_325["top"] + rect_325["height"] / 2,
            )

            pop_article_325 = page.locator(
                '[data-case-popover] article.site-case[data-case="325"]'
            )
            pop_article_325.wait_for(state="visible", timeout=10_000)
            assert "325" in case_requests
            assert pop_article_325.locator("figure.site-case-figure svg path").count() > 0

            # Step left across boundary: 325 -> 324.
            page.keyboard.press("ArrowLeft")
            pop_article_324 = page.locator(
                '[data-case-popover] article.site-case[data-case="324"]'
            )
            pop_article_324.wait_for(state="visible", timeout=10_000)
            assert "324" in case_requests

            # Step right back across boundary: 324 -> 325 -> 326.
            page.keyboard.press("ArrowRight")
            pop_article_325.wait_for(state="visible", timeout=10_000)
            page.keyboard.press("ArrowRight")
            pop_article_326 = page.locator(
                '[data-case-popover] article.site-case[data-case="326"]'
            )
            pop_article_326.wait_for(state="visible", timeout=10_000)
            assert "326" in case_requests

            # Close popover, scroll to n = 999, click tile, verify regularized popover + SVG.
            page.keyboard.press("Escape")
            page.wait_for_timeout(100)
            res_999 = page.evaluate(ACTION, {"kind": "scrollToCase", "n": 999})
            rect_999 = res_999["rect"]
            assert rect_999 is not None
            assert rect_999["width"] > 0
            page.mouse.click(
                rect_999["left"] + rect_999["width"] / 2,
                rect_999["top"] + rect_999["height"] / 2,
            )
            pop_article_999 = page.locator(
                '[data-case-popover] article.site-case[data-case="999"]'
            )
            pop_article_999.wait_for(state="visible", timeout=10_000)
            assert "999" in case_requests
            assert pop_article_999.locator("figure.site-case-figure svg path").count() > 0

            # Ensure lower_bounds consistency on n = 999 is visible in popover text.
            lb_999 = lower_bounds.assemble_lower_bounds(n_min=999, n_max=999)["records"][0]
            assert lb_999["verified_lower_bound"]["value"][:6] in pop_article_999.inner_text()

            assert errors == [], f"browser reported errors: {errors}"
        finally:
            page.close()
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.parametrize(
    "case",
    [
        (
            "regularize_grid_slack/3",
            "project",
            (
                "Squares Project regularization, building on Evan Daniel's method "
                "(regularize_grid_slack/3)"
            ),
            "evand-derived",
        ),
        (
            "regularize_grid_blocks/1",
            "project",
            "Squares Project regularization (regularize_grid_blocks/1)",
            "first-party",
        ),
        (
            "regularize_grid_blocks/2",
            "project",
            "Squares Project regularization (regularize_grid_blocks/2)",
            "first-party",
        ),
        (
            "regularize_axis_components/2",
            "project",
            "Squares Project regularization (regularize_axis_components/2)",
            "first-party",
        ),
        (
            "regularize_local_stencil/1",
            "project",
            "Squares Project regularization (regularize_local_stencil/1)",
            "first-party",
        ),
        (
            "regularize_local_stencil/2",
            "project",
            "Squares Project regularization (regularize_local_stencil/2)",
            "first-party",
        ),
        (
            "evand-regularize",
            "project",
            "Evan Daniel's regularizer with Squares Project modifications (evand-regularize)",
            "evand-direct",
        ),
        (
            "evand-author-regularize/1",
            "[Daniel issue 914 2026-11-05]",
            "Regularized by Evan Daniel (evand/square-packing, MIT)",
            "evand-direct",
        ),
    ],
)
def test_layered_regularization_credit_across_all_generator_tiers(
    tmp_path: Path,
    rendered_extended_site: dict[str, Any],
    case: tuple[str, str, str, str],
) -> None:
    """Exported `SquarePackingCase/v2` records and rendered HTML apply Policy Section 7's
    three-tier regularization credit wording across every supported generator."""
    generator, expected_by, expected_phrase, credit_tier = case
    witness_entry = next(item for item in _synthetic_witness_entries() if item["n"] == 999)
    lower_entry = lower_bounds.assemble_lower_bounds(n_min=999, n_max=999)["records"][0]
    reg_entry = {
        "n": 999,
        "state": "regularized",
        "drawn": "view",
        "canonical_grid": False,
        "generator": generator,
        "view": "views/n-0999-regularized.yaml.gz",
        "flip": {"rotate": 0, "flip": False, "decided_by": "quadrants"},
    }

    payload = render_n1024_cases.build_case_frontmatter(
        999, witness_entry, lower_entry, reg_entry=reg_entry
    )
    assert render_n1024_cases.validate_case_payload(payload) == []
    reg = payload["regularization"]
    item = reg["items"][0]
    assert item["by"] == expected_by
    assert item["generator"] == generator
    assert reg["note"].startswith(expected_phrase)
    if credit_tier == "first-party":
        assert "Evan Daniel" not in item["credit"]
        assert item["credit"].startswith(expected_phrase)
    else:
        assert "evand/square-packing, MIT" in item["credit"]

    md_text = render_n1024_cases.render_case_markdown(
        999, payload, witness_entry, lower_entry, reg_entry=reg_entry
    )
    assert f"- **Credit:** {expected_phrase}." in md_text

    # Render one HTML case page via compiled pose bundle and verify caption + note.
    built: bundle_builder.BuiltBundle = rendered_extended_site["built"]
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps({"entries": [witness_entry]}), encoding="utf-8")
    reg_path = tmp_path / "regularization-manifest.json"
    reg_path.write_text(json.dumps({"entries": [reg_entry]}), encoding="utf-8")
    (page,) = render_n1024_cases.render_extended_case_pages(
        pose_bundle_files=built.files,
        witness_manifest_path=manifest_path,
        regularization_manifest_path=reg_path,
        n_min=999,
        n_max=999,
        workers=1,
    )
    expected_html_phrase = expected_phrase.replace("'", "\u2019")
    assert f'<span class="site-case-regularized">{expected_html_phrase}</span>' in page.html
    assert f"State: <code>regularized</code>: {expected_html_phrase}." in page.html
    if credit_tier == "first-party":
        assert "Evan Daniel" not in page.html
