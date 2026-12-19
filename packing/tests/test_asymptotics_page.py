"""Tests for the Asymptotics and General Theorems page (`asymptotics.html`)."""

from __future__ import annotations

from devtools import render_asymptotics, render_overview, site_navigation


def test_asymptotics_page_renders_three_actors_four_svgs_and_tables() -> None:
    page = render_overview.asymptotics_page()
    assert page.name == "asymptotics.html"
    body = page.html
    assert "Asymptotics" in body
    assert 'id="fig-one-cycle"' in body
    assert 'id="fig-w-squeeze"' in body
    assert 'id="fig-cstar-crossover"' in body
    assert 'id="fig-row-anatomy"' in body
    assert body.count('class="site-asym-svg"') == 4
    # Key row anchors across all three registers
    for anchor in (
        "A-001",
        "A-013",
        "A-014",
        "A-024",
        "A-028",
        "A-032",
        "G-001",
        "E-001",
        "Q-001",
        "Q-025",
    ):
        assert f'id="{anchor}"' in body
    # Evan Daniel attribution and Lean Conjectures citation
    assert "evand.github.io/square-packing/problems.html" in body
    assert "Conjectures.lean" in body
    # Reuses hashed table.js asset with zero new JS assets
    assert "assets/js/table." in body
    assert "{{" not in body


def test_asymptotics_page_is_deterministic() -> None:
    first = render_overview.asymptotics_page().html
    second = render_overview.asymptotics_page().html
    assert first == second


def test_live_staircase_and_first_open_plateau_are_computed_from_frontier() -> None:
    cases = render_asymptotics.load_cases()
    staircase = render_asymptotics.compute_cstar_staircase(cases)
    by_k = {row["k"]: row for row in staircase}
    assert by_k[2]["proved_ge"] == 2
    assert by_k[3]["proved_ge"] == 3
    assert by_k[3]["packing_le"] == 3
    plateau = render_asymptotics.compute_first_open_plateau(cases)
    assert plateau["first_open_n"] is not None
    assert plateau["first_open_n"] >= 18
    assert plateau["corpus_max_n"] >= 324


def test_asymptotics_navigation_and_breadcrumbs() -> None:
    crumbs = site_navigation.breadcrumbs_html("asymptotics.html", "Asymptotics")
    assert "<span>Results</span>" in crumbs
    assert '<span aria-current="page">Asymptotics</span>' in crumbs


def test_plotted_deficiency_helpers_match_cases_asymptotic() -> None:
    """Figure 3 helpers stay pure-stdlib while matching cases.asymptotic exactly."""
    from cases.asymptotic import (  # noqa: PLC0415
        deficiency_family as def_family,
    )
    from cases.asymptotic import (  # noqa: PLC0415
        fang_excess_inventory as fang,
    )
    from cases.asymptotic import fang_theorem_a  # noqa: PLC0415

    for k, expected in render_asymptotics.FANG_THEOREM_TWO_SAMPLES.items():
        assert expected == fang.theorem_two(k)
    for k in (10, 40, 100, 1000, 10000, 145265, 10**6, 10**12):
        assert render_asymptotics.daniel_layers(k) == def_family.daniel_layers(k)
        assert render_asymptotics.fang_theorem_a(k) == fang_theorem_a.theorem_a(k)
        assert render_asymptotics.wand125_theorem_1(k) == def_family.wand125_theorem_1(k)
