"""Tests for the Asymptotics and General Theorems page (`asymptotics.html`)."""

from __future__ import annotations

import itertools
import re

import pytest

from devtools import render_asymptotics, render_overview, site_navigation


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
    assert syn_row["packing_le"] == 1
    assert syn_row["boundary_n"] == 2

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

    # C2: v4_c4_gap buckets are mutually exclusive, sum to total, and require V>=4 and C>=4.
    gap = render_asymptotics.compute_v4_c4_gap(asym, gen)
    assert gap["v4_c4"] == 0
    assert (
        gap["v4_c4"]
        + gap["v3_c3"]
        + gap["v3_c2"]
        + gap["v3_c1_analytic"]
        + gap["replay_pending"]
        + gap["unrated"]
        == gap["total"]
    )
    synthetic_asym = {
        "upper_bounds": [
            {"id": "A-901", "year": 2026, "rungs": {"V": 4, "C": 3}},
            {"id": "A-902", "year": 2026, "rungs": {"V": 4, "C": 4}},
            {"id": "A-903", "year": 2026, "rungs": {"V": 0, "C": 1}},
        ]
    }
    syn_gap = render_asymptotics.compute_v4_c4_gap(synthetic_asym, None)
    assert syn_gap["v4_c4"] == 1
    assert syn_gap["v3_c3"] == 1
    assert syn_gap["replay_pending"] == 1
    assert syn_gap["total"] == 3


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
    assert '<span class="site-chip site-asym-chip">Explicit constant</span>' in body

    # think-chsy: Figure 3 carries stroke legend, leader lines, anchor dots, and A-010 label.
    fig3 = render_asymptotics.cstar_crossover_svg()
    assert "Best upper envelope" in fig3
    assert "Dominated upper/lower (Ryu)" in fig3
    assert "Ryu A-010: 0.1 k^(1/4)" in fig3
    assert "asym-leader-upper" in fig3
    assert "asym-leader-lower" in fig3
    assert "asym-leader-accent" in fig3
