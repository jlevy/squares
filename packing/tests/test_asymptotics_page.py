"""Tests for the Asymptotics and General Theorems page (`asymptotics.html`)."""

from __future__ import annotations

import itertools
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from devtools import render_asymptotics, render_overview, site_navigation, tex_plain


def test_asymptotics_page_renders_three_actors_four_svgs_and_all_canonical_anchors() -> None:
    page = render_overview.asymptotics_page()
    assert page.name == "asymptotics.html"
    body = page.html
    assert "Asymptotic Frontier" in body
    assert 'id="fig-one-cycle"' in body
    assert 'id="fig-w-squeeze"' in body
    assert 'id="fig-cstar-crossover"' in body
    assert 'id="fig-row-anatomy"' in body
    assert body.count('class="site-asym-svg"') == 4

    # Every canonical YAML register entry renders a live DOM anchor, and every internal
    # href="#..." on the page resolves to a unique id (A3 / #1338 A2).
    ids = re.findall(r'\bid="([^"]+)"', body)
    assert len(ids) == len(set(ids)), "duplicate DOM id on asymptotics.html"
    id_set = set(ids)
    asym, gen, questions_doc = render_asymptotics.load_registers()
    expected_ids = render_asymptotics.anchored_register_ids(asym, gen, questions_doc)
    missing = sorted(expected_ids - id_set)
    assert missing == [], f"unrendered canonical register rows: {missing}"

    fragments = re.findall(r'<a\b[^>]*\bhref="#([^"]+)"', body)
    assert fragments
    broken = sorted({frag for frag in fragments if frag not in id_set})
    assert broken == [], f"broken in-page fragment links: {broken}"

    # No raw TeX braces/underscores in hero cards, and fragment cards use data-go="scroll" (A7).
    cards_html = render_asymptotics.executive_frontier_cards()
    assert "x^{3/5}" not in cards_html
    assert "K^{3/8}" not in cards_html
    assert "n_2" not in cards_html
    assert 'data-go="scroll"' in cards_html
    assert 'data-go="page"' not in cards_html

    # All four declared dynamic_metric hooks render live corpus/register prose (B4).
    assert body.count("Live corpus metric") == 3
    assert body.count("Live register metric") == 1

    # No dead .site-reset buttons; every <select data-filter="k"> matches data-k rows (A5).
    assert "site-reset" not in body
    filter_keys = re.findall(r'<select data-filter="([^"]+)"', body)
    assert filter_keys
    assert len(filter_keys) == len(set(filter_keys)), "filter keys collide across tables"
    for key in filter_keys:
        assert f'data-{key}="' in body

    # Evan Daniel attribution, Lean Conjectures citation, and table.js asset reuse.
    assert "evand.github.io/square-packing/problems.html" in body
    assert "Conjectures.lean" in body
    assert "assets/js/table." in body
    assert "{{" not in body


def test_asymptotics_page_is_deterministic() -> None:
    first = render_overview.asymptotics_page().html
    second = render_overview.asymptotics_page().html
    assert first == second


def test_live_staircase_respects_monotonicity_exact_decimal_and_empty_input() -> None:
    cases = render_asymptotics.load_cases()
    staircase = render_asymptotics.compute_cstar_staircase(cases)
    by_k = {row["k"]: row for row in staircase}
    assert by_k[2]["proved_ge"] == 2
    assert by_k[3]["proved_ge"] == 3
    assert by_k[3]["packing_le"] == 3
    assert by_k[5]["proved_ge"] == 5
    assert by_k[5]["exact"] is True
    assert by_k[10]["packing_le"] <= 9
    # A1: T-424..T-427 + T-421 prove c*(k) >= 6 for k = 9..18; Wave 2B (T-437, T-439)
    # lifts k = 11..18 to c*(k) >= 7 in the live corpus.
    for k in range(9, 19):
        assert by_k[k]["proved_ge"] >= 6
    for k in range(11, 19):
        assert by_k[k]["proved_ge"] >= 7

    # B3: Empty corpus returns [] without crashing.
    assert render_asymptotics.compute_cstar_staircase([]) == []

    # B3: Exact Decimal rejects sub-integer rounded lower bounds and honors tight packings.
    synthetic = [
        {
            "n": 1,
            "verified_lower_bound": {"value": "1"},
            "verified_upper_bound": {"value": "1"},
        },
        {
            "n": 2,
            "verified_lower_bound": {"value": "1.9999999999999996"},
            "verified_upper_bound": {"value": "1.9999999995"},
        },
        {
            "n": 3,
            "verified_lower_bound": {"value": "1.9999999999995"},
            "verified_upper_bound": {"value": "2"},
        },
        {
            "n": 4,
            "verified_lower_bound": {"value": "2"},
            "verified_upper_bound": {"value": "2"},
        },
    ]
    syn_row = render_asymptotics.compute_cstar_staircase(synthetic)[0]
    assert syn_row["k"] == 2
    assert syn_row["proved_ge"] == 0
    assert syn_row["verified_le"] == 1
    assert syn_row["packing_le"] == 1
    assert syn_row["exact"] is False
    assert syn_row["boundary_n"] == 2

    # think-4fqk: Reported-only packing at n = 43 (s(43) < 7) may narrow packing_le for
    # k = 7 from 7 to 5, but MUST NOT promote c*(7) to verified exactness (verified_le
    # remains 7 and exact stays False).
    patched = [dict(c) for c in cases]
    for c in patched:
        if int(c["n"]) == 43:
            c["reported_upper_bound"] = {"value": "6.99999999999999"}
            break
    patched_by_k = {r["k"]: r for r in render_asymptotics.compute_cstar_staircase(patched)}
    assert patched_by_k[7]["proved_ge"] == 5
    assert patched_by_k[7]["packing_le"] == 5
    assert patched_by_k[7]["verified_le"] == 7
    assert patched_by_k[7]["exact"] is False
    assert patched_by_k[2]["exact"] is True
    assert patched_by_k[3]["exact"] is True
    assert patched_by_k[5]["exact"] is True
    q_doc_stair = {
        "questions": [
            {
                "id": "Q-011",
                "actor": "c_star",
                "title": "Monotonicity",
                "statement": "c*(k+1)>=c*(k)",
                "status": "open_conjecture",
                "scope": "all_k",
                "attributed_to": "Friedman",
                "current_state": "Base.",
                "dynamic_metric": "c_star_staircase",
            }
        ]
    }
    stair_html = render_asymptotics.open_questions_table(q_doc_stair, patched)
    assert "exact c*(k) verified at k = 2, 3, 5;" in stair_html
    assert "exact c*(k) verified at k = 2, 3, 5, 7" not in stair_html

    # Missing cases never emit broken cases/0.html links.
    minimal = [{"n": 4, "verified_lower_bound": {"value": "2"}}]
    min_row = render_asymptotics.compute_cstar_staircase(minimal)[0]
    assert min_row["packing_le"] == 2
    assert min_row["boundary_n"] == 1
    assert min_row["boundary_in_corpus"] is False
    assert "cases/0.html" not in render_asymptotics.cstar_staircase_table(minimal)
    assert "cases/1.html" not in render_asymptotics.cstar_staircase_table(minimal)


def test_compute_first_open_plateau_enforces_verified_ceiling_contract() -> None:
    cases = render_asymptotics.load_cases()
    plateau = render_asymptotics.compute_first_open_plateau(cases)
    assert plateau["first_open_n"] is not None
    assert plateau["first_open_n"] >= 18
    assert plateau["corpus_max_n"] >= 324
    assert plateau["record_candidates"] == [290]

    # Empty corpus guard (B3).
    empty = render_asymptotics.compute_first_open_plateau([])
    assert empty == {"first_open_n": None, "record_candidates": [], "corpus_max_n": 0}

    # A2: Integer verified_upper_bound ceiling (vu = 6) with vl_next < 6 MUST stay open!
    ceiling_open = [
        {
            "n": 2,
            "verified_lower_bound": {"value": "5.89525"},
            "verified_upper_bound": {"value": "6"},
        },
        {
            "n": 3,
            "verified_lower_bound": {"value": "5.9782405"},
            "verified_upper_bound": {"value": "6"},
        },
    ]
    assert render_asymptotics.compute_first_open_plateau(ceiling_open)["first_open_n"] == 2

    # A2: Unverified reported_upper_bound must NOT rule out a verified plateau.
    reported_only = [
        {"n": 2, "reported_upper_bound": {"value": "2.1"}},
        {
            "n": 3,
            "verified_lower_bound": {"value": "2.5"},
            "reported_upper_bound": {"value": "2.5"},
        },
    ]
    assert render_asymptotics.compute_first_open_plateau(reported_only)["first_open_n"] == 2

    # A2: Exact integer equality vu_n == vl_next == k rules out a *non-integer* plateau.
    all_ruled_out = [
        {"n": 2, "verified_upper_bound": {"value": "2"}},
        {
            "n": 3,
            "verified_lower_bound": {"value": "2"},
            "verified_upper_bound": {"value": "2"},
        },
    ]
    ruled = render_asymptotics.compute_first_open_plateau(all_ruled_out)
    assert ruled["first_open_n"] is None
    # B4: first_open_n is None still emits a live metric summary sentence.
    q_doc = {
        "questions": [
            {
                "id": "Q-017",
                "actor": "s",
                "title": "Plateaus",
                "statement": "s(n)=s(n+1)",
                "status": "open_question",
                "scope": "one_n",
                "attributed_to": "Test",
                "current_state": "Base.",
                "dynamic_metric": "first_open_plateau",
            }
        ]
    }
    html_out = render_asymptotics.open_questions_table(q_doc, all_ruled_out)
    assert "rule out non-integer plateaus for every pair n &lt; 3" in html_out


def test_html_escaping_and_external_url_scheme_validation() -> None:
    bad_intake = {
        "pending_intake": [
            {
                "id": "A-999",
                "actor": "s",
                "authors": ['A <em> & "B"'],
                "date": "2026-12-19 <tag>",
                "source_ref": "ref&1",
                "claim": "x < y",
                "status_note": "ok",
            }
        ]
    }
    out = render_asymptotics.pending_intake_block(bad_intake)
    assert "<em>" not in out
    assert "&lt;em&gt; &amp; &quot;B&quot;" in out
    assert "&lt;tag&gt;" in out

    bad_q = {
        "questions": [
            {
                "id": "Q-999",
                "actor": "W",
                "title": "Bad URL",
                "statement": "x",
                "status": "open_question",
                "scope": "all_n",
                "attributed_to": "Test",
                "current_state": "Test.",
                "external_url": "javascript:alert(1)",
            }
        ]
    }
    with pytest.raises(ValueError, match="Unsupported external URL scheme"):
        render_asymptotics.open_questions_table(bad_q, [])


def test_asymptotics_navigation_and_breadcrumbs() -> None:
    crumbs = site_navigation.breadcrumbs_html("asymptotics.html", "Asymptotic Frontier")
    assert "<span>Results</span>" in crumbs
    assert '<span aria-current="page">Asymptotic Frontier</span>' in crumbs


def test_plotted_deficiency_helpers_match_cases_asymptotic_and_guard_domains() -> None:
    """Figure 3 helpers stay pure-stdlib, match cases.asymptotic, and guard domains."""
    from cases.asymptotic import (  # noqa: PLC0415
        deficiency_family as def_family,
    )
    from cases.asymptotic import (  # noqa: PLC0415
        fang_excess_inventory as fang,
    )
    from cases.asymptotic import fang_theorem_a  # noqa: PLC0415

    for k, expected in render_asymptotics.FANG_THEOREM_TWO_SAMPLES.items():
        assert expected == fang.theorem_two(k)
    for k in (10, 40, 100, 1000, 10_000, 145_265, 10**6, 10**12, 10**27):
        assert render_asymptotics.daniel_layers(k) == def_family.daniel_layers(k)
        assert render_asymptotics.fang_theorem_a(k) == fang_theorem_a.theorem_a(k)
        assert render_asymptotics.wand125_theorem_1(k) == def_family.wand125_theorem_1(k)

    with pytest.raises(ValueError, match="k >= 7"):
        render_asymptotics.daniel_layers(6)
    with pytest.raises(ValueError, match="k >= 6"):
        render_asymptotics.fang_theorem_a(5)
    with pytest.raises(ValueError, match="k >= 2"):
        render_asymptotics.wand125_theorem_1(1)


def test_row_anatomy_svg_handles_non_default_k_within_viewbox() -> None:
    cases = render_asymptotics.load_cases()
    for k in (10, 17, 18):
        svg = render_asymptotics.row_anatomy_svg(cases, k=k)
        xs = [
            float(x) for m in re.findall(r'\bx1="([^"]+)"|\bx="([^"]+)"', svg) for x in m if x
        ]
        assert all(0.0 <= val <= 760.0 for val in xs)
        # C3: x-axis tick labels stay well separated (>= 40 px apart).
        tick_xs = sorted(
            float(x) for x in re.findall(r'<line class="asym-tick" x1="([^"]+)"', svg)
        )
        assert len(tick_xs) >= 5
        assert all(b - a >= 40.0 for a, b in itertools.pairwise(tick_xs))


def test_headings_sidebar_toc_pending_intake_and_v4_c4_accounting() -> None:
    """Guard C1 (headings/TOC), C2 (V4/C4 accounting), and C4/B3 (pending intake)."""
    body = render_overview.asymptotics_page().html

    # C1: Zero literal '$' in <h1>/<h2>/<h3> or sidebar TOC, and all 5 sections indexed.
    headings = re.findall(r"<h[123]\b[^>]*>.*?</h[123]>", body, flags=re.DOTALL)
    assert headings
    assert all("$" not in h for h in headings), f"raw '$' in heading: {headings}"
    toc_match = re.search(r'<nav class="kpress-toc\b[^>]*>.*?</nav>', body, flags=re.DOTALL)
    assert toc_match is not None
    toc_html = toc_match.group(0)
    assert "$" not in toc_html
    assert "  " not in re.sub(r"<[^>]+>", "", toc_html)
    for section_title in (
        "1. Wasted Space",
        "2. Deficiency Just Below Integers",
        "3. Row Behavior Across Squares",
        "4. Other General Theorems",
        "5. Open Problems, Verification Gaps, and Historical Errata",
    ):
        assert section_title in toc_html

    # C4 & #1338 B3: Dedicated #pending-intake anchor and zero raw ASCII TeX braces in callout.
    assert 'id="pending-intake"' in body
    assert 'href="#pending-intake"' in body
    asym, gen, _ = render_asymptotics.load_registers()
    pending_html = render_asymptotics.pending_intake_block(asym)
    assert "^{" not in pending_html
    assert "_{" not in pending_html
    assert "<sup>" in pending_html

    # C2 / R5: v4_c4_gap buckets are mutually exclusive, sum to total, derive rungs strictly
    # from result_ids, separate analytic/elementary/literature from unreviewed reports,
    # include 2025 related_results (A-025), and require V>=4 and C>=4 for V4/C4 oversight.
    gap = render_asymptotics.compute_v4_c4_gap(asym, gen)
    assert gap["v4_c4"] == 0
    assert gap["non_rung_proven"] >= 4
    assert (
        gap["v4_c4"]
        + gap["v3_c3"]
        + gap["v3_c2"]
        + gap["v3_c1_analytic"]
        + gap["v3_c0"]
        + gap["replay_pending"]
        + gap["reviewed_unregistered"]
        + gap["non_rung_proven"]
        + gap["unrated"]
        == gap["total"]
    )
    synthetic_results = {
        "T-901": {"verification": "V4", "confirmation": "C3"},
        "T-902": {"verification": "V4", "confirmation": "C4"},
        "T-903": {"verification": "V0", "confirmation": "C1"},
        "T-904": {"verification": "V3", "confirmation": "C0"},
    }
    synthetic_asym = {
        "upper_bounds": [
            {"id": "A-901", "year": 2026, "result_ids": ["T-901"]},
            {"id": "A-902", "year": 2026, "result_ids": ["T-902"]},
            {"id": "A-903", "year": 2026, "result_ids": ["T-903"]},
            {"id": "A-904", "year": 2026, "result_ids": ["T-904"]},
            {"id": "A-905", "year": 2026, "evidence_class": "review_audited"},
        ],
        "related_results": [
            {"id": "A-906", "year": 2025, "evidence_class": "analytic"},
            {"id": "A-907", "year": 2026, "evidence_class": "unreviewed_report"},
        ],
    }
    syn_gap = render_asymptotics.compute_v4_c4_gap(
        synthetic_asym, None, results_by_id=synthetic_results
    )
    assert syn_gap["v4_c4"] == 1
    assert syn_gap["v3_c3"] == 1
    assert syn_gap["v3_c0"] == 1
    assert syn_gap["replay_pending"] == 1
    assert syn_gap["reviewed_unregistered"] == 1
    assert syn_gap["non_rung_proven"] == 1
    assert syn_gap["unrated"] == 1
    assert syn_gap["total"] == 7


def test_tex_plain_operators_braces_roots_and_url_safety() -> None:
    """Direct unit tests for devtools.tex_plain and URL-safe plain-script formatting."""
    g005 = r"\lim_{k \to \infty} [s(k^2 + \lceil c k\rceil) - k] = \tfrac{c}{2} \ (0 < c < 2)"
    joined = r"a \le b\quad\text{and}\quad c \ge d"
    assert tex_plain.plain_formula(joined) == "a \u2264 b and c \u2265 d"
    aligned = r"\begin{aligned} a &= b \\ c &= d\end{aligned}"
    assert tex_plain.plain_formula(aligned) == "a = b; c = d"
    comma = r"\begin{aligned} a&\le b, \\ c &= d,\quad\\ e &> f\end{aligned}"
    assert tex_plain.plain_formula(comma) == "a \u2264 b; c = d; e > f"
    cases = r"\begin{cases} 1 & x \ge 0 \\ 0 & x < 0 \end{cases}"
    assert tex_plain.plain_formula(cases) == "1 x \u2265 0; 0 x < 0"

    rendered = tex_plain.plain_formula(g005)
    assert "\\" not in rendered
    assert rendered.startswith("lim_(k to \u221e) [s(k^2 + \u2308c k\u2309) - k] = c/2")

    for tex, expected in (
        (r"\log_2 k", "log_2 k"),
        (r"\sup_{\delta \in (0, 1]} S^*(\delta)", "sup_(\u03b4 \u2208 (0, 1]) S*(\u03b4)"),
        (r"\inf_{x > 0} W(x)", "inf_(x > 0) W(x)"),
        (r"\max_{i} \alpha_i", "max_i \u03b1_i"),
        (r"\liminf_{k \to \infty} c^*(k)/k^{3/8}", "liminf_(k to \u221e) c*(k)/k^(3/8)"),
        (r"\limsup_{d \to \infty} K(d)/d^{8/3}", "limsup_(d to \u221e) K(d)/d^(8/3)"),
        (r"\deg_{\mathbb{Q}}(s(n))", "deg_\u211a(s(n))"),
    ):
        out = tex_plain.plain_formula(tex)
        assert "\\" not in out
        assert out == expected

    set_out = tex_plain.plain_formula(
        r"\mathcal{M}_{11} / (D_4 \times S_{11}) \cong \{\mathrm{pt}\}"
    )
    assert "{pt}" in set_out
    assert "\\" not in set_out

    assert tex_plain.plain_formula(r"\sqrt[3]{k}") == "k^(1/3)"
    assert tex_plain.plain_formula(r"\sqrt[3]{k + 1}") == "(k + 1)^(1/3)"
    sym = tex_plain.plain_formula(
        r"\rho \phi \psi \ell \ldots A \setminus (B \cup C) \cap \mathbf{R}"
    )
    assert "\\" not in sym
    for ch in (
        "\u03c1",
        "\u03c6",
        "\u03c8",
        "\u2113",
        "\u2026",
        "\u2216",
        "\u222a",
        "\u2229",
        "R",
    ):
        assert ch in sym

    sample = (
        "For k >= 2, delta <= 5/sqrt(2) - 3 ~= 0.53553 "
        "(see https://example.com/v_2?a<=b&x^2=1#1245)."
    )
    out_norm = tex_plain.normalize_ascii_math_prose(sample)
    assert "k \u2265 2" in out_norm
    assert "delta \u2264 5/\u221a2 - 3 \u2248 0.53553" in out_norm
    assert "https://example.com/v_2?a<=b&x^2=1#1245" in out_norm

    cards_html = render_asymptotics.executive_frontier_cards()
    assert "Lean-verified (V3/C3" not in cards_html
    assert "Review-audited Lean lower bound (unregistered" in cards_html


def test_asymptotics_notes_render_as_native_row_popovers() -> None:
    """Notes render as full-measure native row popovers outside tables, never <details>."""
    body = render_overview.asymptotics_page().html
    assert "site-asym-details" not in body
    row_targets = re.findall(r'<tr\b[^>]*data-row-popover="([^"]+)"', body)
    assert len(row_targets) >= 85
    assert len(row_targets) == len(set(row_targets))
    for expected in (
        "pop-asym-a-013",
        "pop-asym-a-025",
        "pop-asym-a-041",
        "pop-asym-g-010",
        "pop-asym-q-011",
    ):
        assert expected in row_targets
    for target in row_targets:
        assert f'popovertarget="{target}"' in body
        assert (
            f'<div class="site-popover site-row-pop" id="{target}" popover '
            f'role="dialog" aria-labelledby="{target}-title">'
        ) in body
        assert f'id="{target}-title"' in body
    # Popovers sit outside <tbody> so sorting/filtering never detaches them.
    for tbody in re.findall(r"<tbody\b[^>]*>.*?</tbody>", body, flags=re.DOTALL):
        assert 'class="site-popover site-row-pop"' not in tbody
    # popover.js (in-popover anchor closing) and row-popover.js are both wired in.
    assert "assets/js/popover." in body
    assert "assets/js/row-popover." in body
    assert "site-asym-staircase" in body
    assert "site-asym-authors" in body


def test_inline_table_math_parenthesization_and_page_typography_invariants() -> None:
    """Table cells use inline solidus math (0 .mfrac); display math lives in popovers."""
    # All five precedence and parenthesization rules of inline_table_math:
    assert (
        render_asymptotics.inline_table_math(r"W(k + \tfrac{1}{2}) \ge \tfrac{25}{4}")
        == r"W(k + 1/2) \ge 25/4"
    )
    assert (
        render_asymptotics.inline_table_math(r"\frac{3 - \sqrt{3}}{2}") == r"(3 - \sqrt{3})/2"
    )
    assert (
        render_asymptotics.inline_table_math(r"\delta_k \ge \frac{1}{2k - 1} - O(k^{-3})")
        == r"\delta_k \ge 1/(2k - 1) - O(k^{-3})"
    )
    assert (
        render_asymptotics.inline_table_math(r"\frac{m}{2k} + O(k^{-2/5})")
        == r"m/(2k) + O(k^{-2/5})"
    )
    assert (
        render_asymptotics.inline_table_math(r"\frac{3}{(2k)^{1/3}} + \frac{3}{(2k)^{2/3}}")
        == r"3/(2k)^{1/3} + 3/(2k)^{2/3}"
    )
    assert (
        render_asymptotics.inline_table_math(r"\frac{n}{\lfloor\sqrt{n}\rfloor}")
        == r"n/\lfloor\sqrt{n}\rfloor"
    )
    assert render_asymptotics.inline_table_math(r"\tfrac{19}{21}k") == r"(19/21)k"
    assert (
        render_asymptotics.inline_table_math(r"2 + \tfrac{4}{3}\sqrt{2}")
        == r"2 + (4/3)\sqrt{2}"
    )
    assert (
        render_asymptotics.inline_table_math(r"\tfrac{2}{\sqrt{3}} n^2") == r"(2/\sqrt{3}) n^2"
    )
    assert render_asymptotics.inline_table_math(r"\frac{1}{2}^3") == r"(1/2)^3"
    assert render_asymptotics.inline_table_math(r"\frac{a}{\frac{b}{c} + d}") == r"a/(b/c + d)"

    body = render_overview.asymptotics_page().html
    mfrac_re = re.compile(r'class=["\']?[^"\'>]*\bmfrac\b')
    for tbody in re.findall(r"<tbody\b[^>]*>.*?</tbody>", body, flags=re.DOTALL):
        assert not mfrac_re.search(tbody), "half-size stacked fraction leaked into <tbody>"
    for card in re.findall(
        r'<a\b[^>]*class=["\']?[^"\'>]*site-card[^>]*>.*?</a>', body, flags=re.DOTALL
    ):
        assert not mfrac_re.search(card), "stacked fraction leaked into executive card"
    for figcap in re.findall(r"<figcaption\b[^>]*>.*?</figcaption>", body, flags=re.DOTALL):
        assert not mfrac_re.search(figcap), "stacked fraction leaked into figure caption"

    # Full-size display equations live inside popovers with zero \tfrac remaining.
    assert body.count("kpress-math-display") >= 20
    assert len(mfrac_re.findall(body)) >= 25
    assert r"\tfrac" not in body
    assert "katex-error" not in body

    # Zero raw ASCII TeX scripts or leaked backslashes outside annotations / SVG / scripts.
    no_annot = re.sub(r"<annotation\b[^>]*>.*?</annotation>", "", body, flags=re.DOTALL)
    assert "^{" not in no_annot
    assert "_{" not in no_annot
    visible = re.sub(
        r"<(?:svg|script|style)\b[^>]*>.*?</(?:svg|script|style)>",
        "",
        no_annot,
        flags=re.DOTALL,
    )
    assert "\\" not in visible

    # A-025 renders concise W(x) = Theta(W*(x)) in the table, keeping full prose in its popover.
    a025_row = re.search(r'<tr id="A-025"[^>]*>.*?</tr>', body, flags=re.DOTALL)
    assert a025_row is not None
    assert "In computing the asymptotic growth" not in a025_row.group(0)
    assert "In computing the asymptotic growth" in body


def test_asymptotics_result_links_editorial_prose_chips_and_figure3_clarity() -> None:
    """Guard think-ng9l, think-6gbx, think-k494, and think-chsy on asymptotics.html."""
    body = render_overview.asymptotics_page().html

    # think-6gbx: Every registered T-NNN mention is linked to result/t-NNN.html.
    no_links = re.sub(r"<a\b[^>]*>.*?</a>", "", body, flags=re.DOTALL)
    unlinked_t = sorted(set(re.findall(r"\bT-\d{3}\b", no_links)))
    assert unlinked_t == [], f"unlinked T-NNN references on asymptotics.html: {unlinked_t}"
    expected_results = (
        "t-421",
        "t-424",
        "t-427",
        "t-382",
        "t-459",
        "t-458",
        "t-462",
        "t-083",
        "t-180",
    )
    for rid in expected_results:
        assert f'href="result/{rid}.html"' in body

    # think-ng9l: No minor Lean toolchain versions in visible prose, captions, or table cells.
    for block in re.findall(
        r"<(?:p|tbody|figcaption|ul)\b[^>]*>.*?</(?:p|tbody|figcaption|ul)>",
        body,
        flags=re.DOTALL,
    ):
        assert not re.search(r"Lean 4\.\d+", block), (
            f"minor Lean version in visible block: {block[:120]}"
        )
    assert 'href="#A-013"' in body
    assert 'href="#A-014"' in body
    assert 'href="#A-024"' in body

    # think-k494 & think-ynwt: Themes are regular text; only long chips carry
    # site-asym-chip-wrap; zero ad-hoc data-asym-tone palettes (strict shared site chips).
    assert "data-asym-tone" not in body
    assert '<td class="site-asym-theme">Universal Closed-Form Bounds</td>' in body
    assert '<span class="site-chip site-asym-chip" data-kind="upper-bound">Upper</span>' in body
    assert '<span class="site-chip site-asym-chip" data-kind="lower-bound">Lower</span>' in body
    assert (
        '<span class="site-chip site-asym-chip" data-kind="structural">Structural</span>'
        in body
    )
    assert (
        '<span class="site-chip site-asym-chip" data-status="confirmed">Verified</span>' in body
    )
    assert (
        '<span class="site-chip site-asym-chip" data-case-status="proved">Settled</span>'
        in body
    )
    assert (
        '<span class="site-chip site-asym-chip" data-case-status="open">Open question</span>'
        in body
    )
    assert (
        '<span class="site-chip site-asym-chip" data-status="recorded">Pending intake</span>'
        in body
    )
    assert (
        '<span class="site-chip site-asym-chip" data-status="incomplete">Erroneous</span>'
        in body
    )
    assert (
        '<span class="site-chip site-asym-chip site-asym-chip-wrap">'
        "Effective in principle</span>"
    ) in body
    assert '<span class="site-chip site-asym-chip">Adjacent</span>' in body
    assert '<span class="site-chip site-asym-chip">Explicit</span>' in body

    # think-chsy / think-3orh / think-bsi8 / think-2erc: Figure 3 carries stroke legend,
    # A-042 fixed-deficit floor, verified finite atlas winners, leader lines, anchor dots,
    # and formatted A-010 label.
    fig3 = render_asymptotics.cstar_crossover_svg()
    assert "Best upper envelope" in fig3
    assert "Best effective lower envelope" in fig3
    assert "Dominated upper/lower (Ryu)" in fig3
    assert "A-042:" in fig3
    assert "143{,}917" in fig3
    assert "144{,}454" in fig3
    assert "145{,}265" in fig3
    assert "c^* = 1" not in fig3
    assert "c^* = 3" not in fig3
    assert (
        'Ryu A-010: <tspan class="asym-sym">\u2308</tspan>0.1\u2009'
        '<tspan class="asym-var">k</tspan>'
        '<tspan class="asym-sup" dx="0.5" dy="-3.8">1/4</tspan>'
        '<tspan class="asym-sym" dy="3.8">\u2309</tspan> \u2212 1'
    ) in fig3
    assert "asym-leader-upper" in fig3
    assert "asym-leader-lower" in fig3
    assert "asym-leader-accent" in fig3


def test_ryu_a011_and_a010_exact_integer_projections_and_boundaries() -> None:
    """Guard exact integer boundaries for Ryu A-011 (strict >) and A-010 (non-strict >=)."""
    with pytest.raises(ValueError, match="10\\*\\*8"):
        render_asymptotics.ryu_a011_cstar(10**8 - 1)
    with pytest.raises(ValueError, match="462 \\* 10\\*\\*10"):
        render_asymptotics.ryu_a010_cstar(462 * 10**10 - 1)

    a011_cases = (
        (10**8, 1),
        (4 * 10**8 - 1, 1),
        (4 * 10**8, 2),
        (9 * 10**8 - 1, 2),
        (9 * 10**8, 3),
        (10**10 - 1, 9),
        (10**10, 10),
        (10**12, 100),
        (25 * 10**14, 5_000),
        (25 * 10**14 + 1, 3_500),
        (35 * 10**16 - 1, 41_412),
        (35 * 10**16, 42_283),
        (10**21 - 1, 599_999),
        (10**21, 625_000),
        (10**24 - 1, 6_249_999),
        (10**24, 6_285_000),
        (10**25, 13_540_622),
        (10**27, 62_850_000),
    )
    for k, expected in a011_cases:
        val = render_asymptotics.ryu_a011_cstar(k)
        assert val == expected, (k, val, expected)
        if k <= 25 * 10**14:
            assert (val * 10_000) ** 2 <= k < ((val + 1) * 10_000) ** 2
        elif k < 35 * 10**16:
            assert (val * 100_000) ** 2 <= 49 * k < ((val + 1) * 100_000) ** 2
        elif k < 10**21:
            assert (val * 100) ** 3 <= 216 * k < ((val + 1) * 100) ** 3
        elif k < 10**24:
            assert (val * 16) ** 3 <= k < ((val + 1) * 16) ** 3
        else:
            assert (val * 100_000) ** 3 <= (6285**3) * k < ((val + 1) * 100_000) ** 3

    a010_cases = (
        (462 * 10**10, 146),
        (147**4 * 10**4, 146),
        (147**4 * 10**4 + 1, 147),
        (10**19, 5_623),
        (10**20, 9_999),
        (10**20 + 1, 10_000),
        (10**27, 562_341),
    )
    for k, expected in a010_cases:
        val = render_asymptotics.ryu_a010_cstar(k)
        assert val == expected, (k, val, expected)
        assert 10_000 * (val**4) < k <= 10_000 * ((val + 1) ** 4)


def _extract_svg_root(figure_html: str) -> ET.Element:
    match = re.search(r"<svg\b.*?</svg>", figure_html, flags=re.DOTALL)
    assert match is not None
    return ET.fromstring(match.group(0))


def _parse_svg_polyline(d: str) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for token in d.replace("M", " ").replace("L", " ").split():
        x_s, y_s = token.split(",")
        pts.append((float(x_s), float(y_s)))
    return pts


def _point_to_segment_distance(
    p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]
) -> float:
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    len_sq = dx * dx + dy * dy
    if len_sq == 0.0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / len_sq))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _segment_intersection_params(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> tuple[float, float] | None:
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-12:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
    return t, u


def _segments_intersect_strict(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> bool:
    params = _segment_intersection_params(p1, p2, p3, p4)
    if params is None:
        return False
    t, u = params
    return 1e-4 < t < 1.0 - 1e-4 and -1e-4 <= u <= 1.0 + 1e-4


def _segment_hits_box(
    p1: tuple[float, float],
    p2: tuple[float, float],
    box: tuple[float, float, float, float],
) -> bool:
    lx, ty, rx, by = box
    if (lx <= p1[0] <= rx and ty <= p1[1] <= by) or (lx <= p2[0] <= rx and ty <= p2[1] <= by):
        return True
    edges = (
        ((lx, ty), (rx, ty)),
        ((rx, ty), (rx, by)),
        ((rx, by), (lx, by)),
        ((lx, by), (lx, ty)),
    )
    for e1, e2 in edges:
        params = _segment_intersection_params(p1, p2, e1, e2)
        if params is not None:
            t, u = params
            if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0:
                return True
    return False


def _estimate_svg_text_box(text_el: ET.Element) -> tuple[float, float, float, float]:
    width = 0.0
    if text_el.text:
        width += len(text_el.text) * 5.8
    for child in text_el:
        classes = set(child.attrib.get("class", "").split())
        char_w = 4.2 if ("asym-sup" in classes or "asym-sub" in classes) else 5.8
        if child.text:
            width += len(child.text) * char_w
        if child.tail:
            width += len(child.tail) * 5.8
    x = float(text_el.attrib["x"])
    y = float(text_el.attrib["y"])
    anchor = text_el.attrib.get("text-anchor", "start")
    if anchor == "end":
        lx = x - width
    elif anchor == "middle":
        lx = x - width / 2.0
    else:
        lx = x
    return (lx, y - 10.5, lx + width, y + 2.5)


def test_figure3_callout_geometry_and_clearances() -> None:
    """Guard Figure 3 curve counts, exact on-curve anchor dots, and callout clearances."""
    svg = _extract_svg_root(render_asymptotics.cstar_crossover_svg())

    solid_upper: list[ET.Element] = []
    solid_lower: list[ET.Element] = []
    dashed_lower: list[ET.Element] = []
    muted_paths: list[ET.Element] = []
    curves: list[tuple[bool, list[tuple[float, float]]]] = []

    for elem in svg.findall("path"):
        cls = elem.attrib.get("class", "")
        dash = elem.attrib.get("stroke-dasharray", "")
        pts = _parse_svg_polyline(elem.attrib["d"])
        if cls == "asym-curve-upper" and not dash:
            solid_upper.append(elem)
            curves.append((False, pts))
        elif cls == "asym-curve-lower" and not dash:
            solid_lower.append(elem)
            curves.append((False, pts))
        elif cls == "asym-curve-lower" and dash:
            dashed_lower.append(elem)
            curves.append((False, pts))
        elif cls == "asym-curve-muted":
            muted_paths.append(elem)
            curves.append((True, pts))

    assert len(solid_upper) == 1
    assert len(solid_lower) == 1
    assert solid_lower[0].attrib["d"].startswith("M 76.0,288.3 ")
    assert len(dashed_lower) == 1
    assert len(muted_paths) == 4

    certs = [
        (float(c.attrib["cx"]), float(c.attrib["cy"]))
        for c in svg.findall("circle")
        if c.attrib.get("class") == "asym-dot-accent"
        and c.attrib.get("r") == "3.5"
        and float(c.attrib["cx"]) >= 76.0
        and float(c.attrib["cy"]) >= 62.0
    ]
    assert len(certs) == 5

    anchors = [
        (float(c.attrib["cx"]), float(c.attrib["cy"]))
        for c in svg.findall("circle")
        if c.attrib.get("r") == "2.6"
    ]
    assert len(anchors) == 10
    for dot in anchors:
        curve_dist = min(
            _point_to_segment_distance(dot, a, b)
            for _, pts in curves
            for a, b in itertools.pairwise(pts)
        )
        cert_dist = min(math.hypot(dot[0] - cx, dot[1] - cy) for cx, cy in certs)
        assert min(curve_dist, cert_dist) <= 0.05, (dot, curve_dist, cert_dist)

    annot_boxes: list[tuple[str, tuple[float, float, float, float]]] = []
    for text_el in svg.findall("text"):
        cls = text_el.attrib.get("class", "")
        if cls.startswith("asym-annot"):
            label_text = "".join(text_el.itertext())
            box = _estimate_svg_text_box(text_el)
            lx, ty, rx, by = box
            assert lx >= 76.0, (label_text, box)
            assert rx <= 712.0, (label_text, box)
            assert ty >= 62.0, (label_text, box)
            assert by <= 304.0, (label_text, box)
            annot_boxes.append((label_text, box))
    assert len(annot_boxes) == 11

    for (n1, b1), (n2, b2) in itertools.combinations(annot_boxes, 2):
        l1, t1, r1, bot1 = b1
        l2, t2, r2, bot2 = b2
        overlaps = not (r1 < l2 or r2 < l1 or bot1 < t2 or bot2 < t1)
        assert not overlaps, f"label overlap: {n1!r} vs {n2!r}"

    for name, box in annot_boxes:
        lx, ty, rx, by = box
        for _, pts in curves:
            for a, b in itertools.pairwise(pts):
                assert not _segment_hits_box(a, b, box), f"label-curve hit: {name!r}"
        for cx, cy in certs:
            assert not (lx - 3.5 <= cx <= rx + 3.5 and ty - 3.5 <= cy <= by + 3.5), (
                f"label-cert hit: {name!r} at {(cx, cy)}"
            )

    leaders = [
        (
            (float(line.attrib["x1"]), float(line.attrib["y1"])),
            (float(line.attrib["x2"]), float(line.attrib["y2"])),
        )
        for line in svg.findall("line")
        if line.attrib.get("class", "").startswith("asym-leader")
    ]
    assert len(leaders) == 10

    for (a1, a2), (b1, b2) in itertools.combinations(leaders, 2):
        assert not _segments_intersect_strict(a1, a2, b1, b2)

    for p1, p2 in leaders:
        for name, box in annot_boxes:
            assert not _segment_hits_box(p1, p2, box), f"leader-label hit: {name!r}"

    total_crossings = 0
    non_muted_crossings = 0
    for p1, p2 in leaders:
        for is_muted, pts in curves:
            for a, b in itertools.pairwise(pts):
                if _segments_intersect_strict(p1, p2, a, b):
                    total_crossings += 1
                    if not is_muted:
                        non_muted_crossings += 1
    assert total_crossings <= 1
    assert non_muted_crossings == 0


def test_svg_figures_use_formatted_math_tspans() -> None:
    """Guard pure-SVG <tspan> math formatting and shipped glyph classes across Figures 1-4."""
    asym, _, _ = render_asymptotics.load_registers()
    cases = render_asymptotics.load_cases()
    fig1 = render_asymptotics.phase_diagram_svg()
    fig2 = render_asymptotics.w_exponent_squeeze_svg(asym)
    fig3 = render_asymptotics.cstar_crossover_svg()
    fig4 = render_asymptotics.row_anatomy_svg(cases, k=17)

    sym_chars = set("\u0398\u03a9\u2308\u2309")
    greek_chars = {"\u03b4"}

    for name, html_fig in (
        ("fig1", fig1),
        ("fig2", fig2),
        ("fig3", fig3),
        ("fig4", fig4),
    ):
        assert "\u207b" not in html_fig, f"unshipped U+207B in {name}"
        svg = _extract_svg_root(html_fig)
        for text_el in svg.findall("text"):
            full_text = "".join(text_el.itertext())
            assert "^" not in full_text, (name, full_text)
            assert "_" not in full_text, (name, full_text)
            if text_el.text:
                assert not (sym_chars & set(text_el.text)), (name, text_el.text)
                assert not (greek_chars & set(text_el.text)), (name, text_el.text)
            for tspan in text_el.findall("tspan"):
                body = tspan.text or ""
                assert body != "", f"empty <tspan> in {name}: {full_text!r}"
                classes = set(tspan.attrib.get("class", "").split())
                if sym_chars & set(body):
                    assert "asym-sym" in classes, (name, body, classes)
                if greek_chars & set(body):
                    assert "asym-greek" in classes, (name, body, classes)
                if tspan.tail:
                    assert not (sym_chars & set(tspan.tail)), (name, tspan.tail)
                    assert not (greek_chars & set(tspan.tail)), (name, tspan.tail)

    assert "10<tspan" in fig3
    assert "5/9 \u2248 0.556" in fig2
    assert "7/11 \u2248 0.636" in fig2
    assert "Montgomery (\u2264 1978)" in fig2
    assert '17<tspan class="asym-sup" dy="-3.8">2</tspan>' in fig4
    assert '<tspan class="asym-var">n</tspan>' in fig4
    assert '<tspan class="asym-var">d</tspan>' in fig4


def test_regime_terminology_and_figure1_figure2_timelines_and_clearances() -> None:
    """Guard think-23ec (Regime terminology + multi-k Figure 1) and think-s9c3 (Figure 2)."""
    body = render_overview.asymptotics_page().html
    for forbidden in ("Actor 1", "Actor 2", "Actor 3", ">Actor<", "All actors"):
        assert forbidden not in body, f"stale terminology {forbidden!r} on asymptotics.html"
    assert "Regime 1 \u00b7 Wasted Space" in body
    assert "Regime 2 \u00b7 Deficiency" in body
    assert "Regime 3 \u00b7 Side Length" in body
    assert "Regime 3 \u00b7 Side Length s(n)" not in body
    assert ">Regime<" in body
    assert "All regimes" in body

    # Figure 1 (think-23ec): three consecutive intervals [k, k+3], narrowing shelves,
    # rising peak and cliff envelopes, Regime 1/2/3 labels, and zero overlaps/curve hits.
    fig1_html = render_asymptotics.phase_diagram_svg()
    svg1 = _extract_svg_root(fig1_html)
    fig1_texts = ["".join(t.itertext()) for t in svg1.findall("text")]
    for expected in ("Regime 1:", "Regime 2:", "Regime 3:", "k + 1", "k + 2", "k + 3"):
        assert any(expected in txt for txt in fig1_texts), (expected, fig1_texts)
    assert all("Actor" not in txt for txt in fig1_texts)

    arches = [p for p in svg1.findall("path") if p.attrib.get("class") == "asym-curve-accent"]
    assert len(arches) == 3
    peak_envelopes = [
        p
        for p in svg1.findall("path")
        if p.attrib.get("class") == "asym-curve-lower" and p.attrib.get("stroke-dasharray")
    ]
    jump_envelopes = [
        p
        for p in svg1.findall("path")
        if p.attrib.get("class") == "asym-curve-upper" and p.attrib.get("stroke-dasharray")
    ]
    assert len(peak_envelopes) == 1
    assert len(jump_envelopes) == 1
    braces = [
        float(line.attrib["x2"]) - float(line.attrib["x1"])
        for line in svg1.findall("line")
        if line.attrib.get("class") == "asym-brace"
    ]
    assert len(braces) == 3
    assert braces[0] > braces[1] > braces[2]

    fig1_boxes = [
        ("".join(t.itertext()), _estimate_svg_text_box(t), t.attrib.get("class", ""))
        for t in svg1.findall("text")
    ]
    for label_text, box, _ in fig1_boxes:
        lx, ty, rx, by = box
        assert lx >= 0.0, (label_text, box)
        assert rx <= 760.0, (label_text, box)
        assert ty >= 0.0, (label_text, box)
        assert by <= 310.0, (label_text, box)
    for (n1, b1, _), (n2, b2, _) in itertools.combinations(fig1_boxes, 2):
        overlaps = not (b1[2] < b2[0] or b2[2] < b1[0] or b1[3] < b2[1] or b2[3] < b1[1])
        assert not overlaps, f"Figure 1 label overlap: {n1!r} vs {n2!r}"

    fig1_curves = [_parse_svg_polyline(p.attrib["d"]) for p in svg1.findall("path")]
    for label_text, box, cls in fig1_boxes:
        if not cls.startswith("asym-annot"):
            continue
        for pts in fig1_curves:
            for a, b in itertools.pairwise(pts):
                assert not _segment_hits_box(a, b, box), f"Figure 1 curve hit: {label_text!r}"

    # Figure 2 (think-s9c3): two-panel broken axis with >= 18 monthly ticks, labeled months,
    # standing-bound bridges, and zero label overlaps or curve/dot collisions.
    asym, _, _ = render_asymptotics.load_registers()
    fig2_html = render_asymptotics.w_exponent_squeeze_svg(asym)
    svg2 = _extract_svg_root(fig2_html)
    fig2_texts = ["".join(t.itertext()) for t in svg2.findall("text")]
    for expected in (
        "1975\u20132024 (classical)",
        "Jul 2025 \u2013 Dec 2026 (monthly)",
        "Aug '25",
        "Feb '26",
        "Nov '26",
        "Bui (Aug '25, 3/5)",
        "McClenagan (Feb '26, 3/5)",
        "Bian (Nov '26, 5/9)",
        "Karaku\u015f (Nov '26, 3/5)",
    ):
        assert expected in fig2_texts, (expected, fig2_texts)

    monthly_ticks = [
        line
        for line in svg2.findall("line")
        if line.attrib.get("class") == "asym-tick" and float(line.attrib["x1"]) >= 454.0
    ]
    assert len(monthly_ticks) >= 18

    fig2_boxes = [
        ("".join(t.itertext()), _estimate_svg_text_box(t), t.attrib.get("class", ""))
        for t in svg2.findall("text")
    ]
    for label_text, box, _ in fig2_boxes:
        lx, ty, rx, by = box
        assert lx >= 0.0, (label_text, box)
        assert rx <= 760.0, (label_text, box)
        assert ty >= 0.0, (label_text, box)
        assert by <= 320.0, (label_text, box)
    for (n1, b1, _), (n2, b2, _) in itertools.combinations(fig2_boxes, 2):
        overlaps = not (b1[2] < b2[0] or b2[2] < b1[0] or b1[3] < b2[1] or b2[3] < b1[1])
        assert not overlaps, f"Figure 2 label overlap: {n1!r} vs {n2!r}"

    fig2_curves = [_parse_svg_polyline(p.attrib["d"]) for p in svg2.findall("path")]
    fig2_dots = [
        (float(c.attrib["cx"]), float(c.attrib["cy"]), float(c.attrib["r"]))
        for c in svg2.findall("circle")
    ]
    for label_text, box, cls in fig2_boxes:
        if not cls.startswith("asym-annot"):
            continue
        lx, ty, rx, by = box
        for pts in fig2_curves:
            for a, b in itertools.pairwise(pts):
                assert not _segment_hits_box(a, b, box), f"Figure 2 curve hit: {label_text!r}"
        for cx, cy, r in fig2_dots:
            assert not (lx - r <= cx <= rx + r and ty - r <= cy <= by + r), (
                f"Figure 2 dot hit: {label_text!r} at {(cx, cy)}"
            )


def test_toc_wide_bleed_uses_shared_grid_tokens_without_right_only_anchor() -> None:
    """TOC-bearing pages at >=75rem derive wide-block left/right bleed from the same
    geometry tokens that build the three-column TOC grid (`think-elyj`), never hardcoding
    a right-only `100cqw - 23rem` bleed that leaves an unused left band and overflows on
    wide screens."""
    css = render_overview.SITE_CSS.read_text(encoding="utf-8")
    assert "100cqw - 23rem" not in css
    for token in (
        "--site-toc-doc-gutter:",
        "--site-toc-rail: 15rem;",
        "--site-toc-gap: 3rem;",
        "--site-toc-col2:",
        "--site-toc-left-track:",
        "--site-toc-bleed-left-max:",
        "--site-toc-safe-room:",
        "--site-toc-bleed-left:",
    ):
        assert token in css, f"missing shared TOC-bleed token {token!r} in site.css"
    assert (
        "grid-template-columns: minmax(var(--site-toc-rail), 1fr) var(--site-toc-col2) "
        "minmax(0, 1fr);"
    ) in css
    assert "inline-size: var(--site-toc-rail);" in css
    assert '.kpress-table-wrap[data-kpress-table-scale="wide"]' in css
    assert ".site-table-wrap .kpress-table-wrap" in css


def test_figure3_and_figure4_golden_series_and_deficiency_family_parity() -> None:
    """Mutation-killing E9 tests for Figure 3 envelopes, Figure 4 bounds, and leader parity."""
    from cases.asymptotic import deficiency_family  # noqa: PLC0415

    cases = render_asymptotics.load_cases()
    series3 = render_asymptotics.figure3_series(cases)

    # Golden upper-envelope sample values across k = 10..10^25 (swapping min/max fails here).
    upper_map = {round(lk, 6): lc for lk, lc in series3["upper_envelope"]}
    expected_upper = {
        10: 9,
        11: 10,
        18: 15,
        100: min(render_asymptotics.daniel_layers(100), render_asymptotics.fang_theorem_a(100)),
        100_000: min(
            render_asymptotics.daniel_layers(100_000),
            render_asymptotics.fang_theorem_a(100_000),
        ),
        145_265: render_asymptotics.wand125_theorem_1(145_265),
        10**12: render_asymptotics.wand125_theorem_1(10**12),
        10**25: render_asymptotics.wand125_theorem_1(10**25),
    }
    for k, val in expected_upper.items():
        lk_key = round(math.log10(k), 6)
        assert lk_key in upper_map, f"missing upper sample k={k}"
        assert math.isclose(upper_map[lk_key], math.log10(val), abs_tol=1e-9), (k, val)

    # Check rendered SVG polyline actually plots the exact upper-envelope coordinates.
    svg3 = _extract_svg_root(render_asymptotics.cstar_crossover_svg(cases))
    upper_paths = [
        _parse_svg_polyline(p.attrib["d"])
        for p in svg3.findall("path")
        if p.attrib.get("class") == "asym-curve-upper" and not p.attrib.get("stroke-dasharray")
    ]
    assert len(upper_paths) == 1
    upper_svg_pts = upper_paths[0]

    def _sx3(logk: float) -> float:
        return 76.0 + (logk - 1.0) / 26.0 * (712.0 - 76.0)

    def _sy3(logc: float) -> float:
        return 304.0 - (logc / 12.0) * (304.0 - 62.0)

    svg_check_points = (
        (10, 9),
        (100, expected_upper[100]),
        (145_265, 2149),
        (10**12, expected_upper[10**12]),
    )
    for k, val in svg_check_points:
        tx = round(_sx3(math.log10(k)), 1)
        ty = round(_sy3(math.log10(val)), 1)
        assert any(abs(px - tx) <= 0.15 and abs(py - ty) <= 0.15 for px, py in upper_svg_pts), (
            f"Figure 3 SVG upper curve missed golden point k={k}, c={val}: expected {(tx, ty)}"
        )

    # Golden lower-envelope sample values.
    lower_pts = series3["lower_envelope"]
    for k, expected_c in ((10, 6), (11, 7), (10**12, 100), (10**25, 13_540_622)):
        lk = math.log10(k)
        lc = math.log10(expected_c)
        assert any(abs(x - lk) <= 1e-6 and abs(y - lc) <= 1e-9 for x, y in lower_pts), (
            f"Figure 3 lower envelope missed k={k}, c={expected_c}"
        )

    # Figure 4 isolation: verified lower curve MUST plot verified_lower_bound, NEVER
    # reported_upper_bound (feeding reported upper bounds into the lower curve fails here).
    series4 = render_asymptotics.figure4_series(cases, k=17)
    pts4 = {d: (u, lo) for d, u, lo in series4["points"]}
    for d in (0, 1, 10, 35):
        assert d in pts4
    assert pts4[0] == (0.0, 0.0)
    assert pts4[35] == (1.0, 1.0)
    # Open interior counts must keep verified_lower strictly below best_upper.
    for d in (1, 10, 17):
        u, lo = pts4[d]
        assert lo is not None, (d, u, lo)
        assert lo < u - 0.05, (d, u, lo)
    svg4 = _extract_svg_root(render_asymptotics.row_anatomy_svg(cases, k=17))
    low4_paths = [
        _parse_svg_polyline(p.attrib["d"])
        for p in svg4.findall("path")
        if p.attrib.get("class") == "asym-curve-lower"
    ]
    up4_paths = [
        _parse_svg_polyline(p.attrib["d"])
        for p in svg4.findall("path")
        if p.attrib.get("class") == "asym-curve-upper"
    ]
    assert len(low4_paths) == 1
    assert len(up4_paths) == 1
    assert low4_paths[0] != up4_paths[0]
    u1, lo1 = pts4[1]
    assert lo1 is not None
    expected_y_lo1 = round(240.0 - min(1.0, lo1) * (240.0 - 34.0), 1)
    expected_y_u1 = round(240.0 - min(1.0, u1) * (240.0 - 34.0), 1)
    assert abs(low4_paths[0][1][1] - expected_y_lo1) <= 0.15
    assert abs(up4_paths[0][1][1] - expected_y_u1) <= 0.15
    assert abs(low4_paths[0][1][1] - up4_paths[0][1][1]) >= 10.0

    # Parity between deficiency_family.leader_summary(), Figure 3 caption, and rendered A-024.
    summary = deficiency_family.leader_summary()
    fig3_html = render_asymptotics.cstar_crossover_svg(cases)
    for key in (
        "hosono_first_beats_daniel",
        "hosono_first_global_tie",
        "hosono_first_strict_global_lead",
        "hosono_permanent_strict_lead_from",
    ):
        num = int(summary[key])
        formatted = f"{num:,}".replace(",", "{,}")
        assert formatted in fig3_html, f"Figure 3 caption missing {key}={num}"

    body = render_overview.asymptotics_page().html
    a024_row = re.search(r'<tr id="A-024"[^>]*>.*?</tr>', body, flags=re.DOTALL)
    assert a024_row is not None
    # The bound's own cell, not the popover beside it, states Hosono's bound as
    # deficiency_family computes it (Review E of #1336, E3).
    asym, _gen, _questions = render_asymptotics.load_registers()
    a024 = next(r for r in asym["deficiency_upper_bounds"] if r["id"] == "A-024")
    stated = r"\lceil 25 K^{3/8}\rceil - 2"
    for field in ("table_bound", "display_bound", "short_title"):
        assert stated in a024[field], field
    cell = re.search(
        r'<div class="site-asym-formula">(.*?)</div>', a024_row.group(0), flags=re.DOTALL
    )
    assert cell is not None
    assert "\u230825K3/8\u2309\u22122" in re.sub(r"<[^>]+>|\s|\u200b", "", cell.group(1))
    for k in (2, 100, 145_265, 10**12):
        target = 25**8 * k**3
        value = deficiency_family.wand125_theorem_1(k) + 2
        assert (value - 1) ** 8 < target <= value**8
    lead_from = str(summary["hosono_permanent_strict_lead_from"])
    assert lead_from in a024_row.group(0).replace(",", "")


def test_figure2_steps_and_figure3_caption_numbers_are_pinned() -> None:
    """Figure 2 steps down through the valid upper exponents and up through the lower."""
    asym, _gen, _questions = render_asymptotics.load_registers()
    svg = _extract_svg_root(render_asymptotics.w_exponent_squeeze_svg(asym))

    def levels(cls: str) -> list[list[float]]:
        """The distinct exponents each solid curve of a class visits, in drawing order."""
        found = []
        for path in svg.findall("path"):
            if path.attrib.get("class") != cls or path.attrib.get("stroke-dasharray"):
                continue
            exps = [
                round(0.48 + (276.0 - y) / (276.0 - 42.0) * 0.18, 3)
                for _x, y in _parse_svg_polyline(path.attrib["d"])
            ]
            found.append([e for e, _run in itertools.groupby(exps)])
        return found

    assert levels("asym-curve-upper") == [[0.636, 0.634, 0.631, 0.625], [0.625, 0.6]]
    assert levels("asym-curve-lower") == [[0.5], [0.5, 0.556, 0.6]]

    caption = render_asymptotics.cstar_crossover_svg(render_asymptotics.load_cases())
    words = re.sub(r"<[^>]+>|\s", "", caption)
    for shown in ("5{,}000", "3{,}500", "62{,}850{,}000"):
        assert shown in words or shown.replace("{,}", ",") in words, shown


def test_exponents_read_as_fractions_and_kickers_carry_no_mathematics() -> None:
    label = render_asymptotics.exponent_label
    assert [label(e) for e in (0.625, 0.63636, 0.33333, -0.5, 1)] == [
        "5/8",
        "7/11",
        "1/3",
        "\u22121/2",
        "1",
    ]
    # Montgomery's (3 - sqrt(3))/2 is not 7/11, though the two are close.
    assert [label(e) for e in (0.6306, 0.63397)] == ["0.6306", "0.6340"]
    body = render_overview.asymptotics_page().html
    kickers = re.findall(
        r'<(?:p|span|div) class="site-card-label"[^>]*>([^<]*[AGQ]-0[^<]*)<', body
    )
    assert {k.split("-0")[0].strip()[-1] for k in kickers} == {"A", "G", "Q"}
    # The kicker is set in capitals, where W(x) and c*(k) would read as W(X) and C*(K).
    assert not [k for k in kickers if "(x)" in k or "(k)" in k]
    # Table heads are capitals too, but keep the case of their mathematics; and on a phone
    # a figure scrolls at the width its labels need.
    css = (Path(render_overview.__file__).parent / "templates/site.css").read_text(
        encoding="utf-8"
    )
    assert re.search(
        r":where\(h1, h2, h3, h4, th\) \.kpress-math \{[^}]*text-transform: none;", css
    )
    assert re.search(r"\.site-asym-scroll \{\s*overflow-x: auto;", css)
    assert re.search(r"\.site-asym-svg \{[^}]*min-width: 40rem;", css)
    assert body.count('<div class="site-asym-scroll">') == 4
    # The unreviewed list is for readers: no tracker ids, watch files or review stages.
    start = body.index('<div id="pending-intake"')
    pending = body[start : body.index("</ul></div>", start)]
    assert not re.search(r"think-[a-z0-9]{4}|intake-watch|Stage 4", pending)
    # Visible article paragraphs and figure captions stay free of internal audit mechanics.
    from html.parser import HTMLParser  # noqa: PLC0415

    class _VisibleProse(HTMLParser):
        def __init__(self) -> None:
            super().__init__()
            self.popover_depth = 0
            self.capture_depth = 0
            self.chunks: list[str] = []

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            classes = dict(attrs).get("class") or ""
            if tag == "div" and (self.popover_depth > 0 or "site-popover" in classes.split()):
                self.popover_depth += 1
            elif self.popover_depth == 0 and tag in ("p", "figcaption"):
                self.capture_depth += 1

        def handle_endtag(self, tag: str) -> None:
            if tag == "div" and self.popover_depth > 0:
                self.popover_depth -= 1
            elif tag in ("p", "figcaption") and self.capture_depth > 0:
                self.capture_depth -= 1

        def handle_data(self, data: str) -> None:
            if self.popover_depth == 0 and self.capture_depth > 0:
                self.chunks.append(data)

    prose_parser = _VisibleProse()
    prose_parser.feed(body)
    visible_prose = " ".join(prose_parser.chunks)
    assert "Wasted Space" in body
    assert len(visible_prose) > 1000
    assert not re.search(r"think-[a-z0-9]{4}|intake-watch|Stage 4|\bblind\b", visible_prose)
    # Figure 2 plots exponent milestones only (no Dec 2026 stacked dots at cx="718.4").
    fig2_start = body.index('id="fig-w-squeeze"')
    fig2_block = body[fig2_start : body.index("</figure>", fig2_start)]
    assert 'cx="718.4"' not in fig2_block
    # Two-sided/exact rows render Two-sided direction chips instead of Lower.
    for two_sided_id in ("A-047", "A-050", "A-051", "A-032"):
        row_match = re.search(rf'<tr id="{two_sided_id}"[^>]*>.*?</tr>', body, re.DOTALL)
        assert row_match is not None, f"missing row {two_sided_id}"
        assert ">Two-sided<" in row_match.group(0), two_sided_id


def test_derived_rungs_single_source_of_truth_and_clean_popover_prose() -> None:
    """Guard E1, E2, E5, E8, E26, E27, E29, E33, and zero raw ASCII math in popovers."""
    from devtools import validate_schemas  # noqa: PLC0415

    # E27: Zero hand-typed override tables remain in render_asymptotics.
    for stale_attr in (
        "_TABLE_FORMULA_OVERRIDES",
        "_POPOVER_DISPLAY_OVERRIDES",
        "_POPOVER_BOUND_TITLES",
        "_POPOVER_PROSE_OVERRIDES",
    ):
        assert not hasattr(render_asymptotics, stale_attr), f"stale dict {stale_attr} remains"

    # E8: derive_row_rungs agrees 100% with validate_schemas across every canonical row.
    asym, gen, _ = render_asymptotics.load_registers()
    res_by_id = render_asymptotics.load_results_by_id()
    all_rows = [
        row
        for section in render_asymptotics.ASYMPTOTIC_SECTIONS
        for row in render_asymptotics.canonical_asymptotic_rows(asym, section)
    ] + list(gen["theorems"])
    for row in all_rows:
        assert render_asymptotics.derive_row_rungs(
            row, res_by_id
        ) == validate_schemas.derive_row_rungs(row, res_by_id), row["id"]

    body = render_overview.asymptotics_page().html

    # E8: Unregistered rows render non-rung evidence labels (never V/C chips); A-006/A-007
    # render derived V3/C1 and A-038 renders derived V3/C0 (minimum over T-064/T-469/T-471).
    for unreg_id in ("G-006", "G-008", "G-018", "G-019", "A-013", "A-014", "A-035"):
        m = re.search(rf'<tr id="{unreg_id}"[^>]*>.*?</tr>', body, flags=re.DOTALL)
        assert m is not None, f"missing row {unreg_id}"
        assert "data-rung=" not in m.group(0), f"unregistered row {unreg_id} rendered V/C rung"
    for v3c1_id in ("A-006", "A-007"):
        m = re.search(rf'<tr id="{v3c1_id}"[^>]*>.*?</tr>', body, flags=re.DOTALL)
        assert m is not None
        assert 'data-rung="V" data-level="3"' in m.group(0)
        assert 'data-rung="C" data-level="1"' in m.group(0)
    a038 = re.search(r'<tr id="A-038"[^>]*>.*?</tr>', body, flags=re.DOTALL)
    assert a038 is not None
    assert 'data-rung="V" data-level="3"' in a038.group(0)
    assert 'data-rung="C" data-level="0"' in a038.group(0)

    # E1, E2, E5, E26, E29, E33: Corrected row claims, cards, keys, and neutral pending labels.
    assert "Reading the evidence labels." in body
    assert "Symbol key." in body
    g015 = re.search(r'<tr id="G-015"[^>]*>.*?</tr>', body, flags=re.DOTALL)
    assert g015 is not None
    assert "rigidity undetermined" in g015.group(0)
    assert "Second-order rigidity at n = 5, 40" not in body
    g017 = re.search(r'<tr id="G-017"[^>]*>.*?</tr>', body, flags=re.DOTALL)
    assert g017 is not None
    assert "can reach" in g017.group(0)
    g022 = re.search(r'<tr id="G-022"[^>]*>.*?</tr>', body, flags=re.DOTALL)
    assert g022 is not None
    assert "(unit)" in g022.group(0)
    assert "(equal)" in g022.group(0)
    assert 'id="G-026"' in body
    cards_html = render_asymptotics.executive_frontier_cards()
    assert "Refereed 4 \u2264 <em>n</em><sub>2</sub> \u2264 43" in cards_html
    assert "Hajba, Ellsworth and Couzo" in cards_html
    assert "2000<sup>5</sup>" in cards_html

    # Popover prose has zero raw ASCII <=, >=, sqrt(, or ~= outside annotations/SVG/scripts.
    no_annot = re.sub(r"<annotation\b[^>]*>.*?</annotation>", "", body, flags=re.DOTALL)
    visible = re.sub(
        r"<(?:svg|script|style)\b[^>]*>.*?</(?:svg|script|style)>",
        "",
        no_annot,
        flags=re.DOTALL,
    )
    plain_vis = re.sub(r"<[^>]+>", " ", visible)
    assert "<=" not in plain_vis
    assert ">=" not in plain_vis
    assert "sqrt(" not in plain_vis
    assert "~=" not in plain_vis
