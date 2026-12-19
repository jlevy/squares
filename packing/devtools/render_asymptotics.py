"""Render the Asymptotics and General Theorems page (`asymptotics.html`).

Reads strictly from:
- ``packing/frontier/asymptotic-waste-bounds.yaml``
- ``packing/frontier/general-theorems.yaml``
- ``packing/frontier/open-questions.yaml``
- ``packing/frontier/n-*.md`` (via ``devtools.render_research_tables.load_cases``)

Produces deterministic HTML and theme-aware inline ``<svg>`` figures using declared CSS
custom properties only, reusing ``table.js``, ``popover.js``, and ``rating-tooltips.js``
with zero new JavaScript. Exact integer deficiency upper-bound curves plotted in Figure 3
are evaluated directly without importing ``cases.asymptotic`` (preserving the change-scoped
import closure boundary) and cross-checked against ``cases.asymptotic.deficiency_family``
in ``tests/test_asymptotics_page.py``.
"""

from __future__ import annotations

import html
import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from devtools import overview_data, overview_sections
from devtools.render_research_tables import load_cases
from devtools.repo_links import repo_url
from sqpack.yamlio import safe_load

PACKING = Path(__file__).resolve().parents[1]
REPO = PACKING.parent
FRONTIER = PACKING / "frontier"
ASYMPTOTIC_YAML = FRONTIER / "asymptotic-waste-bounds.yaml"
GENERAL_YAML = FRONTIER / "general-theorems.yaml"
QUESTIONS_YAML = FRONTIER / "open-questions.yaml"

INPUTS: tuple[Path, ...] = (
    Path(__file__).resolve(),
    ASYMPTOTIC_YAML,
    GENERAL_YAML,
    QUESTIONS_YAML,
)

_EFFECTIVENESS_LABELS: dict[str, str] = {
    "explicit": "Explicit constant",
    "effective_in_principle": "Effective in principle",
    "ineffective": "Ineffective constant",
    "none": "No constant",
}

_STANDING_LABELS: dict[str, str] = {
    "current": "Current",
    "historical": "Historical",
    "erroneous": "Erroneous",
    "pending_intake": "Pending intake",
    "verified": "Verified",
    "reported": "Reported",
    "partial": "Partial",
    "open": "Open",
    "literature": "Literature",
    "adjacent": "Adjacent",
    "transient": "Transient",
}

_QUESTION_STATUS_LABELS: dict[str, str] = {
    "open_conjecture": "Open conjecture",
    "open_question": "Open question",
    "pending_review": "Pending review",
    "settled": "Settled",
    "disproved": "Disproved",
    "known_context": "Known context",
}

_SCOPE_LABELS: dict[str, str] = {
    "all_n": "all n",
    "large_n": "large n",
    "all_k": "all k",
    "finitely_many_k": "finitely many k",
    "one_n": "one n",
    "family": "family",
    "program_wide": "program-wide",
}

_ACTOR_LABELS: dict[str, str] = {
    "W": "W(x)",
    "c_star": "c*(k)",
    "s": "s(n)",
    "structural": "Structural",
    "adjacent": "Adjacent",
}

_ERRATUM_LABELS: dict[str, str] = {
    "refuted": "Refuted",
    "repaired": "Repaired",
    "phantom_constant": "Phantom constant",
    "gap_recorded": "Gap recorded",
}


def _esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def _math(tex: str, *, display: bool = False) -> str:
    return overview_data.math_html(tex, display=display)


def _load_registers() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    asym = safe_load(ASYMPTOTIC_YAML.read_text(encoding="utf-8"))
    gen = safe_load(GENERAL_YAML.read_text(encoding="utf-8"))
    questions = safe_load(QUESTIONS_YAML.read_text(encoding="utf-8"))
    assert isinstance(asym, dict)
    assert isinstance(gen, dict)
    assert isinstance(questions, dict)
    return asym, gen, questions


def _float_val(bound: Mapping[str, Any] | None) -> float | None:
    if not bound:
        return None
    raw = bound.get("value")
    if raw is None:
        return None
    try:
        return float(str(raw).replace("...", "").replace("\u2026", "").strip())
    except ValueError:
        return None


def _rungs_html(rungs: Mapping[str, Any] | None) -> str:
    if not rungs:
        return '<span class="site-cell-quiet">\u2014</span>'
    meanings = overview_sections.rung_meanings()
    parts: list[str] = []
    if "S" in rungs:
        parts.append(overview_sections.significance_mark(int(rungs["S"])))
    for letter in ("V", "C"):
        if letter in rungs:
            level = int(rungs[letter])
            label = f"{letter}{level}"
            meaning = meanings.get(label, label)
            parts.append(
                f'<span class="site-chip site-rung-fill" title="{_esc(meaning)}" '
                f'data-rung="{letter}" data-level="{level}">{_esc(label)}</span>'
            )
    return f'<span class="site-asym-rungs">{" ".join(parts)}</span>'


def _chip(label: str, *, kind: str = "neutral") -> str:
    return (
        f'<span class="site-chip site-asym-chip" '
        f'data-asym-tone="{_esc(kind)}">{_esc(label)}</span>'
    )


def _standing_tone(standing: str) -> str:
    if standing in ("current", "verified", "settled"):
        return "positive"
    if standing in ("erroneous", "disproved", "refuted"):
        return "alert"
    if standing in ("pending_intake", "pending_review", "partial", "reported"):
        return "caution"
    return "neutral"


def _eff_tone(eff: str) -> str:
    if eff == "explicit":
        return "positive"
    if eff == "effective_in_principle":
        return "accent"
    if eff == "ineffective":
        return "caution"
    return "neutral"


def _result_links(result_ids: Sequence[str] | None) -> str:
    if not result_ids:
        return ""
    links = [f'<a href="result/{rid.lower()}.html">{_esc(rid)}</a>' for rid in result_ids]
    return "Results: " + ", ".join(links)


def _repo_link(rel: str, label: str | None = None) -> str:
    text = label or Path(rel).name
    return f'<a href="{_esc(repo_url(rel, kind="blob"))}">{_esc(text)}</a>'


def _authors_year(authors: Sequence[str], year: int | None) -> str:
    names = ", ".join(authors)
    return f"{names} ({year})" if year else names


def _svg_line(
    cls: str,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    dash: str = "",
) -> str:
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'  <line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" '
        f'x2="{x2:.1f}" y2="{y2:.1f}"{extra}/>'
    )


def _svg_rect(cls: str, x: float, y: float, w: float, h: float) -> str:
    return f'  <rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>'


def _svg_circle(cls: str, cx: float, cy: float, r: float) -> str:
    return f'  <circle class="{cls}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/>'


def _svg_text(
    cls: str,
    x: float,
    y: float,
    text: str,
    *,
    anchor: str = "start",
) -> str:
    extra = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'  <text class="{cls}" x="{x:.1f}" y="{y:.1f}"{extra}>{_esc(text)}</text>'


def _svg_path(cls: str, d: str, *, dash: str = "") -> str:
    if not d:
        return ""
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return f'  <path class="{cls}" d="{d}"{extra}/>'


def _figure(
    fig_id: str,
    w: int,
    h: int,
    aria: str,
    *,
    elems: Sequence[str],
    caption: str,
) -> str:
    inner = "\n".join(e for e in elems if e)
    return (
        f'<figure class="site-asym-figure site-wide" id="{_esc(fig_id)}">\n'
        f'<svg class="site-asym-svg" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{_esc(aria)}">\n'
        f"{inner}\n"
        "</svg>\n"
        f"<figcaption>{caption}</figcaption>\n"
        "</figure>"
    )


# ---------------------------------------------------------------------------
# Live metrics computed directly from packing/frontier/n-*.md
# ---------------------------------------------------------------------------


def compute_cstar_staircase(cases: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Compute proved c*(k) lower bounds and best-packing upper bounds for k = 2..18."""
    by_n = {int(c["n"]): c for c in cases}
    max_k = math.isqrt(max(by_n))
    rows: list[dict[str, Any]] = []
    for k in range(2, max_k + 1):
        k2 = k * k
        proved_c = 0
        for c in range(1, 2 * k):
            case = by_n.get(k2 - c)
            if not case:
                break
            vl = _float_val(case.get("verified_lower_bound"))
            if vl is not None and vl >= k - 1e-12:
                proved_c = c
            else:
                break
        upper_c = 2 * k - 1
        for c in range(1, 2 * k):
            case = by_n.get(k2 - c)
            if not case:
                break
            ru = _float_val(case.get("reported_upper_bound"))
            vu = _float_val(case.get("verified_upper_bound"))
            vals = [v for v in (ru, vu) if v is not None]
            best_u = min(vals) if vals else None
            if best_u is not None and best_u < k - 1e-9:
                upper_c = c - 1
                break
        rows.append(
            {
                "k": k,
                "proved_ge": proved_c,
                "packing_le": upper_c,
                "exact": proved_c == upper_c,
                "boundary_n": k2 - upper_c - 1,
            }
        )
    return rows


def compute_first_open_plateau(cases: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Find smallest n where s(n) = s(n + 1) not in Z is not ruled out by verified bounds."""
    by_n = {int(c["n"]): c for c in cases}
    max_n = max(by_n)
    first_open: int | None = None
    record_candidates: list[int] = []
    for n in range(2, max_n):
        c_n = by_n.get(n)
        c_next = by_n.get(n + 1)
        if not c_n or not c_next:
            continue
        u_n = _float_val(c_n.get("verified_upper_bound")) or _float_val(
            c_n.get("reported_upper_bound")
        )
        l_next = _float_val(c_next.get("verified_lower_bound"))
        u_next = _float_val(c_next.get("verified_upper_bound")) or _float_val(
            c_next.get("reported_upper_bound")
        )
        if u_n is None or u_next is None:
            continue
        is_int_side = abs(u_n - round(u_n)) < 1e-9
        if not is_int_side and abs(u_n - u_next) < 1e-9:
            record_candidates.append(n)
        if first_open is None and not is_int_side and (l_next is None or l_next <= u_n + 1e-12):
            first_open = n
    return {
        "first_open_n": first_open,
        "record_candidates": record_candidates,
        "corpus_max_n": max_n,
    }


def _row_anatomy_points(
    cases: Sequence[Mapping[str, Any]], k: int = 17
) -> list[tuple[int, float, float | None]]:
    """Return (d, best_upper_minus_k, verified_lower_minus_k) for n = k^2 .. (k+1)^2."""
    by_n = {int(c["n"]): c for c in cases}
    points: list[tuple[int, float, float | None]] = []
    for d in range(2 * k + 2):
        case = by_n.get(k * k + d)
        if not case:
            continue
        ru = _float_val(case.get("reported_upper_bound"))
        vu = _float_val(case.get("verified_upper_bound"))
        vals = [v for v in (ru, vu) if v is not None]
        if not vals:
            continue
        vl = _float_val(case.get("verified_lower_bound"))
        points.append((d, min(vals) - k, (vl - k) if vl is not None else None))
    return points


# ---------------------------------------------------------------------------
# Four deterministic, theme-aware inline SVG figures (declared CSS tokens only)
# ---------------------------------------------------------------------------


def phase_diagram_svg() -> str:
    """Figure 1: One-Cycle Phase Diagram across x in [k, k + 1] linking W, c*, and s."""
    x0, x1 = 76.0, 712.0
    y0, y1 = 232.0, 42.0

    def sx(t: float) -> float:
        return x0 + t * (x1 - x0)

    def sy(val: float) -> float:
        return y0 - val * (y0 - y1)

    curve_pts: list[str] = []
    for i in range(81):
        t = i / 80
        if t <= 0.08:
            val = 0.02 + 1.4 * t
        elif t < 0.995:
            u = (t - 0.08) / 0.915
            arch = math.sin(math.pi * u) ** 0.82
            val = min(0.92, 0.13 + 0.75 * arch + 0.23 * u)
        else:
            val = 0.36
        curve_pts.append(f"{sx(t):.1f},{sy(val):.1f}")

    shelf_x = sx(0.08)
    half_x = sx(0.5)
    half_y = sy(0.88)
    jump_y = sy(0.36)

    elems = [
        _svg_rect("asym-zone-s", x0, y1, shelf_x - x0, y0 - y1),
        _svg_rect("asym-zone-cstar", sx(0.88), y1, x1 - sx(0.88), y0 - y1),
        _svg_line("asym-grid", half_x, y1, half_x, y0, dash="4 4"),
        _svg_line("asym-grid", x0, jump_y, x1, jump_y, dash="3 4"),
        _svg_line("asym-axis", x0, y0, x1, y0),
        _svg_line("asym-axis", x0, y1, x0, y0),
        _svg_path("asym-curve-accent", "M " + " L ".join(curve_pts)),
        _svg_line("asym-jump", x1, jump_y, x1, y0),
        _svg_circle("asym-dot-accent", x0, y0, 4.5),
        _svg_circle("asym-dot-accent", x1, y0, 4.5),
        _svg_circle("asym-dot-open", x1, jump_y, 4.5),
        _svg_circle("asym-dot-lower", half_x, half_y, 5.0),
        _svg_line("asym-brace", x0, y0 + 18, shelf_x, y0 + 18),
        _svg_text("asym-label", x0, y0 + 36, "x = k", anchor="middle"),
        _svg_text("asym-label", half_x, y0 + 36, "x = k + 1/2", anchor="middle"),
        _svg_text("asym-label", x1, y0 + 36, "x = k + 1", anchor="middle"),
        _svg_text("asym-label-muted", x0 - 12, y0 + 4, "0", anchor="end"),
        _svg_text("asym-label-muted", x0 - 12, y1 + 6, "W(x)", anchor="end"),
        _svg_text("asym-annot-s", shelf_x + 8, y0 - 22, "Actor 3: s(k\u00b2+1) \u2212 k"),
        _svg_text("asym-annot-muted", shelf_x + 8, y0 - 6, "Grid optimal on [k, k + \u03b4_k)"),
        _svg_text(
            "asym-annot-lower",
            half_x,
            half_y - 24,
            "Actor 1: W(k + 1/2) = \u0398(k^(3/5))",
            anchor="middle",
        ),
        _svg_text(
            "asym-annot-muted",
            half_x,
            half_y - 9,
            "Worst waste away from integers",
            anchor="middle",
        ),
        _svg_text(
            "asym-annot-upper",
            x1 - 12,
            jump_y - 22,
            "Actor 2: c*(k+1) + 1 = \u0398(k^(3/8))",
            anchor="end",
        ),
        _svg_text(
            "asym-annot-muted",
            x1 - 12,
            jump_y - 7,
            "Left-limit jump as x \u2192 (k+1)\u207b",
            anchor="end",
        ),
    ]
    caption = (
        f"<strong>Figure 1 \u2014 One integer cycle {_math('x \\in [k, k+1]')}.</strong> "
        "Uniform waste lower bounds vanish at both integer endpoints, producing three "
        f"distinct asymptotic regimes: the just-above-integer grid shelf "
        f"{_math('\\delta_k = s(k^2 + 1) - k')} (Actor 3), the interior peak "
        f"{_math('W(k + \\tfrac{1}{2}) = \\Theta(k^{3/5})')} (Actor 1), and the left-hand "
        f"jump {_math('\\lim_{x \\to (k+1)^-} W(x) = c^*(k+1) + 1 = \\Theta(k^{3/8})')} "
        "(Actor 2)."
    )
    return _figure(
        "fig-one-cycle",
        760,
        290,
        "One integer cycle phase diagram showing W(x), c*(k), and s(k^2+1)-k on [k, k+1]",
        elems=elems,
        caption=caption,
    )


def w_exponent_squeeze_svg(asym: Mapping[str, Any]) -> str:
    """Figure 2: 51-Year W(x) Exponent Squeeze (1975-2026) driven from YAML."""
    x0, x1 = 76.0, 710.0
    y0, y1 = 248.0, 34.0
    y_min, y_max = 0.48, 0.66
    year_min, year_max = 1974.0, 2027.0

    def sx(yr: float) -> float:
        return x0 + (yr - year_min) / (year_max - year_min) * (x1 - x0)

    def sy(exp: float) -> float:
        return y0 - (exp - y_min) / (y_max - y_min) * (y0 - y1)

    upper_points: list[tuple[float, float, bool]] = []
    for row in asym["upper_bounds"]:
        yr = float(row["year"]) if row.get("year") is not None else 1977.0
        exp = float(row["exponent"])
        erroneous = row.get("status") == "erroneous" or row.get("standing") == "erroneous"
        upper_points.append((yr, exp, erroneous))

    valid_up = sorted((yr, exp) for yr, exp, err in upper_points if not err)
    up_step_pts: list[str] = []
    for idx, (yr, exp) in enumerate(valid_up):
        if idx > 0:
            up_step_pts.append(f"{sx(yr):.1f},{sy(valid_up[idx - 1][1]):.1f}")
        up_step_pts.append(f"{sx(yr):.1f},{sy(exp):.1f}")

    low_step_pts = [
        f"{sx(1978.0):.1f},{sy(0.5):.1f}",
        f"{sx(2026.0):.1f},{sy(0.5):.1f}",
        f"{sx(2026.0):.1f},{sy(0.6):.1f}",
    ]

    elems: list[str] = []
    for exp_tick, lbl in (
        (0.50, "1/2 = 0.500"),
        (5 / 9, "5/9 = 0.556"),
        (0.60, "3/5 = 0.600"),
        (0.625, "5/8 = 0.625"),
        (7 / 11, "7/11 = 0.636"),
    ):
        yy = sy(exp_tick)
        elems.append(_svg_line("asym-grid", x0, yy, x1, yy))
        elems.append(_svg_text("asym-label-muted", x0 - 8, yy + 4, lbl, anchor="end"))

    elems.extend(
        [
            _svg_line("asym-axis", x0, y0, x1, y0),
            _svg_line("asym-axis", x0, y1, x0, y0),
        ]
    )
    for yr in (1975, 1985, 1995, 2005, 2015, 2026):
        xx = sx(float(yr))
        elems.append(_svg_line("asym-tick", xx, y0, xx, y0 + 5))
        elems.append(_svg_text("asym-label", xx, y0 + 20, str(yr), anchor="middle"))

    elems.append(_svg_path("asym-curve-upper", "M " + " L ".join(up_step_pts)))
    elems.append(_svg_path("asym-curve-lower", "M " + " L ".join(low_step_pts)))

    for yr, exp, err in upper_points:
        xx, yy = sx(yr), sy(exp)
        if err:
            elems.append(_svg_circle("asym-dot-err", xx, yy, 5.5))
            elems.append(
                _svg_text(
                    "asym-annot-err",
                    xx - 8,
                    yy + 18,
                    "Chung\u2013Graham 2020 (erroneous)",
                    anchor="end",
                )
            )
        else:
            elems.append(_svg_circle("asym-dot-upper", xx, yy, 4.5))

    elems.extend(
        [
            _svg_text(
                "asym-annot-upper",
                sx(1975) + 6,
                sy(7 / 11) - 8,
                "Erd\u0151s\u2013Graham (7/11)",
            ),
            _svg_text(
                "asym-annot-upper",
                sx(2009) - 4,
                sy(0.6306) - 10,
                "Chung\u2013Graham 2009",
                anchor="end",
            ),
            _svg_text(
                "asym-annot-upper",
                sx(2016) + 6,
                sy(0.625) - 8,
                "Wang\u2013Dong\u2013Li (5/8, explicit)",
            ),
            _svg_text(
                "asym-annot-upper",
                sx(2025) - 10,
                sy(0.60) - 10,
                "Bui 2025 / McClenagan 2026 (3/5)",
                anchor="end",
            ),
        ]
    )
    for yr, exp, label in (
        (1978.0, 0.50000, "Roth\u2013Vaughan (1/2)"),
        (2026.0, 5 / 9, "Bian (5/9)"),
        (2026.0, 0.60000, "Karaku\u015f (3/5)"),
    ):
        xx, yy = sx(yr), sy(exp)
        elems.append(_svg_circle("asym-dot-lower", xx, yy, 4.8))
        dx = 8.0 if yr < 2000 else -10.0
        anchor = "start" if yr < 2000 else "end"
        dy = -8.0 if exp < 0.59 else 16.0
        elems.append(_svg_text("asym-annot-lower", xx + dx, yy + dy, label, anchor=anchor))

    caption = (
        f"<strong>Figure 2 \u2014 51-year exponent squeeze on "
        f"{_math('W(k + \\tfrac{1}{2})')} (1975\u20132026).</strong> Upper bounds (green) "
        f"descend from {_math('7/11')} to {_math('3/5')} (hollow marker: Chung\u2013Graham "
        f"2020 {_math('W_5')} flaw) and meet lower bounds (scarlet) jumping from "
        f"Roth\u2013Vaughan\u2019s {_math('1/2')} through Bian\u2019s smooth-kernel "
        f"{_math('5/9')} to Karaku\u015f\u2019s Lean-verified {_math('3/5')}. The exponents "
        "match, while effective constants and peer review remain open."
    )
    return _figure(
        "fig-w-squeeze",
        760,
        310,
        "Fifty-one year history of upper and lower exponents for W(x) meeting at 3/5",
        elems=elems,
        caption=caption,
    )


#: Exact values of Kevin Fang's Theorem 2 deficiency upper bound ``k - 1 - F(k)`` at the
#: small-k crossover sample points (parity-checked against ``fang_excess_inventory.theorem_two``
#: in ``tests/test_asymptotics_page.py`` without pulling ``cases.asymptotic`` here).
FANG_THEOREM_TWO_SAMPLES: dict[int, int] = {
    15: 13,
    18: 16,
    22: 20,
    27: 25,
    33: 30,
    38: 34,
}


def _ceil_sqrt(n: int) -> int:
    root = math.isqrt(n)
    return root if root * root == n else root + 1


def daniel_layers(k: int) -> int:
    """Evan Daniel's c*(k) <= 4 ceil(sqrt(2k - 7)) - 1 for k >= 7."""
    return 4 * _ceil_sqrt(2 * k - 7) - 1


def fang_theorem_a(k: int) -> int:
    """Kevin Fang's Theorem A, c*(k) <= ceil(sqrt(32k)), for k >= 6."""
    return _ceil_sqrt(32 * k)


def wand125_theorem_1(k: int) -> int:
    """Hiroaki Hosono's uniform c*(k) <= ceil(25 k^{3/8}) - 2 for k >= 2."""
    target = (25**8) * (k**3)
    root = math.isqrt(math.isqrt(math.isqrt(target)))
    ceil_val = root if root**8 == target else root + 1
    return ceil_val - 2


def cstar_crossover_svg() -> str:
    """Figure 3: Log-Log Crossover Map of c*(k) over k = 10^1..10^27."""
    x0, x1 = 76.0, 712.0
    y0, y1 = 278.0, 32.0
    lx_min, lx_max = 1.0, 27.0
    ly_min, ly_max = 0.0, 12.0

    def sx(logk: float) -> float:
        return x0 + (logk - lx_min) / (lx_max - lx_min) * (x1 - x0)

    def sy(logc: float) -> float:
        return y0 - (logc - ly_min) / (ly_max - ly_min) * (y0 - y1)

    def _d(samples: Sequence[tuple[float, float]]) -> str:
        pts = [
            f"{sx(lk):.1f},{sy(lc):.1f}"
            for lk, lc in samples
            if lx_min <= lk <= lx_max and ly_min <= lc <= ly_max
        ]
        return "M " + " L ".join(pts) if pts else ""

    fang_pts = [
        (math.log10(k), math.log10(max(1, val))) for k, val in FANG_THEOREM_TWO_SAMPLES.items()
    ]
    df_ks = (1.6, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, math.log10(145265))
    daniel_fang_pts = [
        (
            lk,
            math.log10(
                min(
                    daniel_layers(round(10**lk)),
                    fang_theorem_a(round(10**lk)),
                )
            ),
        )
        for lk in df_ks
    ]
    hosono_pts = [
        (
            lk,
            math.log10(
                wand125_theorem_1(round(10**lk)) if lk <= 12 else 25.0 * (10 ** (0.375 * lk))
            ),
        )
        for lk in [math.log10(145265), *(float(e) for e in range(6, 28))]
    ]
    ryu_u_pts = [
        (lk, math.log10(41.5 * (10 ** (0.375 * lk))))
        for lk in (math.log10(2.48e12), 16.0, 20.0, 24.0, 27.0)
    ]
    ryu_log_pts = [
        (lk, math.log10(max(1.0, 0.0353 * math.log(10**lk))))
        for lk in (1.5, 3.0, 6.0, 9.0, 12.0, 15.0, 18.0, 21.0, 24.0, 27.0)
    ]
    ryu_q_pts = [
        (lk, math.log10(0.1 * (10 ** (0.25 * lk))))
        for lk in (math.log10(4.62e12), 14.0, 16.0, 18.0, 20.0, 24.0, 27.0)
    ]
    ryu_c_pts = [
        (lk, math.log10(0.06285 * (10 ** (lk / 3.0))))
        for lk in (math.log10(3.5e17), 19.0, 21.0, 24.0, 27.0)
    ]
    karakus_ray = [(lk, 1.8 + 0.375 * (lk - 10.0)) for lk in (10.0, 14.0, 18.0, 22.0, 27.0)]
    ryu_certs = (
        (5.0, math.log10(1583)),
        (6.0, math.log10(3972)),
        (7.0, math.log10(10039)),
        (math.log10(3.825e7), math.log10(16988)),
        (8.0, math.log10(24790)),
    )

    elems: list[str] = []
    for lc in (0, 3, 6, 9, 12):
        yy = sy(float(lc))
        elems.append(_svg_line("asym-grid", x0, yy, x1, yy))
        elems.append(_svg_text("asym-label-muted", x0 - 8, yy + 4, f"10^{lc}", anchor="end"))
    for lk in (1, 5, 10, 15, 20, 25):
        xx = sx(float(lk))
        elems.append(_svg_line("asym-grid", xx, y1, xx, y0))
        elems.append(_svg_text("asym-label", xx, y0 + 18, f"10^{lk}", anchor="middle"))

    cross_x = sx(math.log10(145265))
    elems.extend(
        [
            _svg_line("asym-grid", cross_x, y1, cross_x, y0, dash="4 4"),
            _svg_line("asym-axis", x0, y0, x1, y0),
            _svg_line("asym-axis", x0, y1, x0, y0),
            _svg_path("asym-curve-muted", _d(ryu_u_pts), dash="5 4"),
            _svg_path("asym-curve-upper", _d(fang_pts)),
            _svg_path("asym-curve-upper", _d(daniel_fang_pts)),
            _svg_path("asym-curve-upper", _d(hosono_pts)),
            _svg_path("asym-curve-lower", _d(ryu_log_pts)),
            _svg_path("asym-curve-lower", _d(ryu_q_pts)),
            _svg_path("asym-curve-lower", _d(ryu_c_pts)),
            _svg_path("asym-curve-lower", _d(karakus_ray), dash="6 4"),
        ]
    )
    elems.extend(_svg_circle("asym-dot-accent", sx(lk), sy(lc), 3.5) for lk, lc in ryu_certs)
    elems.extend(
        [
            _svg_text(
                "asym-annot-upper", sx(2.2), sy(2.4), "Daniel / Fang Thm A (4\u221a2 \u221ak)"
            ),
            _svg_text(
                "asym-annot-upper",
                sx(15.5),
                sy(8.1),
                "Hosono #1249: \u230825 K^(3/8)\u2309 \u2212 2",
            ),
            _svg_text("asym-annot-muted", sx(18.0), sy(9.0), "Ryu v1.1 (~40.6 k^(3/8))"),
            _svg_text("asym-annot-muted", cross_x + 5, y1 + 14, "K = 145,265 crossover"),
            _svg_text(
                "asym-annot-lower",
                sx(18.0),
                sy(4.6),
                "Karaku\u015f \u03a9(k^(3/8)) slope (ineffective c)",
            ),
            _svg_text(
                "asym-annot-lower",
                sx(19.5),
                sy(6.2),
                "Ryu 0.06285 k^(1/3) (best effective)",
            ),
            _svg_text("asym-annot-muted", sx(7.0), sy(0.75), "Ryu 0.0353 log k"),
            _svg_text(
                "asym-label-muted",
                (x0 + x1) / 2,
                y0 + 38,
                "Grid side k (log scale)",
                anchor="middle",
            ),
        ]
    )
    caption = (
        f"<strong>Figure 3 \u2014 Log-log crossover map of {_math('c^*(k)')} for "
        f"{_math('k = 10^1 \\ldots 10^{27}')}.</strong> Upper envelope (green, exact "
        "integers from <code>deficiency_family.py</code>): Fang "
        f"{_math('T\\text{-}163')} ({_math('k \\le 38')}), Evan Daniel / Kevin Fang Thm A "
        f"({_math('40 \\le k \\le 143{,}651')}), and Hiroaki Hosono\u2019s uniform "
        f"{_math('\\lceil 25 K^{3/8}\\rceil - 2')} ({_math('K \\ge 145{,}265')}, with teal "
        "dots for Ryu\u2019s 5 isolated Theorem 1.6 certificates). Lower curves (scarlet): "
        f"Ryu\u2019s explicit {_math('\\log k')}, {_math('k^{1/4}')}, and {_math('k^{1/3}')} "
        f"bounds against Karaku\u015f\u2019s dashed {_math('\\Omega(k^{3/8})')} slope ray "
        "whose constant is ineffective."
    )
    return _figure(
        "fig-cstar-crossover",
        760,
        340,
        "Log-log crossover map of upper and lower bounds on deficiency c*(k) from 10 to 10^27",
        elems=elems,
        caption=caption,
    )


def row_anatomy_svg(cases: Sequence[Mapping[str, Any]], k: int = 17) -> str:
    """Figure 4: Row Anatomy s(k^2 + d) - k across a full row (k = 17, n = 289..324)."""
    pts = _row_anatomy_points(cases, k=k)
    x0, x1 = 76.0, 712.0
    y0, y1 = 240.0, 34.0
    max_d = 2 * k + 1

    def sx(d: float) -> float:
        return x0 + (d / max_d) * (x1 - x0)

    def sy(val: float) -> float:
        return y0 - val * (y0 - y1)

    asym_pts = [f"{sx(float(d)):.1f},{sy(min(1.0, d / (2 * k))):.1f}" for d in range(max_d + 1)]
    upper_pts = [f"{sx(float(d)):.1f},{sy(min(1.0, u)):.1f}" for d, u, _ in pts]
    lower_pts = [
        f"{sx(float(d)):.1f},{sy(min(1.0, lo)):.1f}" for d, _, lo in pts if lo is not None
    ]

    elems: list[str] = []
    for v in (0.0, 0.25, 0.50, 0.75, 1.0):
        yy = sy(v)
        elems.append(_svg_line("asym-grid", x0, yy, x1, yy))
        elems.append(_svg_text("asym-label-muted", x0 - 8, yy + 4, f"{v:.2f}", anchor="end"))

    gobel_y = sy(5 / math.sqrt(2) - 3)
    elems.extend(
        [
            _svg_line("asym-grid", x0, gobel_y, sx(8.0), gobel_y, dash="3 3"),
            _svg_line("asym-axis", x0, y0, x1, y0),
            _svg_line("asym-axis", x0, y1, x0, y0),
        ]
    )
    for d in (0, 5, 10, 17, 25, 30, 35):
        xx = sx(float(d))
        elems.append(_svg_line("asym-tick", xx, y0, xx, y0 + 5))
        elems.append(_svg_text("asym-label", xx, y0 + 20, str(k * k + d), anchor="middle"))

    elems.extend(
        [
            _svg_path("asym-curve-accent", "M " + " L ".join(asym_pts), dash="5 4"),
            _svg_path("asym-curve-upper", "M " + " L ".join(upper_pts)),
            _svg_path("asym-curve-lower", "M " + " L ".join(lower_pts)),
            _svg_text(
                "asym-annot-upper",
                sx(11.0),
                sy(0.76),
                f"Best known s(n) \u2212 {k} (finite atlas)",
            ),
            _svg_text(
                "asym-annot-lower", sx(14.0), sy(0.32), f"Verified lower bound \u2212 {k}"
            ),
            _svg_text("asym-annot-s", sx(21.0), sy(0.55), "Asymptotic limit d / (2k)"),
            _svg_text("asym-annot-muted", sx(1.5), gobel_y - 6, "k\u00b2 + 1 plateau (~0.536)"),
            _svg_text(
                "asym-label-muted",
                (x0 + x1) / 2,
                y0 + 40,
                f"Count n = {k}\u00b2 + d (n = {k * k} to {(k + 1) ** 2})",
                anchor="middle",
            ),
        ]
    )
    caption = (
        f"<strong>Figure 4 \u2014 Anatomy of a single row ({_math(f'k = {k}')}, "
        f"{_math(f'n = {k * k}\\ldots{(k + 1) ** 2}')}).</strong> Comparing finite-atlas "
        "best packings (green) and verified lower bounds (scarlet) against the proved "
        f"large-{_math('k')} limit {_math('d / (2k)')} (dashed teal, "
        f"{_math('X\\text{-}049')}) shows how finite fixed-angle plateaus sit far above "
        f"the eventual asymptotic slope and collapse into the integer-grid run near "
        f"{_math('(k+1)^2')}."
    )
    return _figure(
        "fig-row-anatomy",
        760,
        300,
        f"Row anatomy of s(n) minus {k} for n = {k * k}..{(k + 1) ** 2} vs d/(2k)",
        elems=elems,
        caption=caption,
    )


# ---------------------------------------------------------------------------
# HTML section builders
# ---------------------------------------------------------------------------


def executive_frontier_cards() -> str:
    """Three-card summary strip for W(x), c*(k), and s(n)."""
    cards = (
        (
            "Actor 1 \u00b7 Wasted Space",
            _math("W(k + \\tfrac{1}{2}) = \\Theta(k^{3/5})"),
            (
                "Lower bound Lean-verified (V3/C3, ineffective c); upper O(x^{3/5}) "
                "unformalized and unrefereed. Best explicit upper: (16\u221a2 + 38)x^{5/8}."
            ),
            "#wasted-space",
        ),
        (
            "Actor 2 \u00b7 Deficiency",
            _math("c^*(k) = \\Theta(k^{3/8})"),
            (
                "Lower bound Lean-verified (V3/C3, ineffective c); best effective lower: "
                "0.06285 k^{1/3}. Uniform upper: \u230825 K^{3/8}\u2309 \u2212 2 (K \u2265 2)."
            ),
            "#deficiency",
        ),
        (
            "Actor 3 \u00b7 Row Behavior of s(n)",
            _math("\\Omega(k^{-1/2}) \\le \\delta_k \\le O(k^{-2/5})"),
            (
                "Global s(n) \u2212 \u221an = O(n^{\u22121/5}), mid-row \u0398(k^{\u22122/5}), "
                "proved 7 \u2264 n_2 \u2264 43. Karaku\u015f #1245 comment awaits review."
            ),
            "#behavior-of-sn",
        ),
    )
    items = "".join(
        f'<a class="site-card" href="{href}" data-go="page" data-card-size="medium">'
        f'<span class="site-card-label">{_esc(label)}</span>'
        f'<span class="site-card-value">{value}</span>'
        f'<span class="site-card-note">{_esc(note)}</span>'
        "</a>"
        for label, value, note, href in cards
    )
    return (
        '<div class="site-cards-frame site-wide">'
        f'<div class="site-cards" data-cards-most="3">{items}</div>'
        "</div>"
    )


def _details_block(summary: str, paragraphs: Sequence[str]) -> str:
    if not paragraphs:
        return ""
    body = "".join(paragraphs)
    return (
        f'<details class="site-asym-details"><summary>{_esc(summary)}</summary>{body}</details>'
    )


def waste_bounds_table(asym: Mapping[str, Any]) -> str:
    """Section 1 sortable/filterable table for Actor 1: W(x) bounds."""
    entries: list[tuple[str, Mapping[str, Any]]] = [
        ("upper", row) for row in asym["upper_bounds"]
    ]
    entries.extend(("lower", row) for row in asym["lower_bounds"] if row.get("actor") == "W")
    entries.extend(
        ("structural", row)
        for row in asym.get("related_results", [])
        if row.get("actor") == "W"
    )

    rows_html: list[str] = []
    for direction, row in entries:
        rid = str(row.get("id", ""))
        standing = str(row.get("standing", "historical"))
        eff = str(row.get("effectiveness", "none"))
        exp = row.get("exponent")
        exp_display = f"{float(exp):.5f}" if isinstance(exp, (int, float)) else "\u2014"
        exp_sort = f"{float(exp):.5f}" if isinstance(exp, (int, float)) else ""
        disp = row.get("display_bound")
        bound_cell = (
            _math(str(disp)) if disp else _esc(str(row.get("bound") or row.get("result") or ""))
        )
        regime = str(row.get("regime") or row.get("side_condition") or "Good-squares reduction")
        authors_str = _authors_year(row["authors"], row.get("year"))
        details_parts: list[str] = []
        if row.get("constant"):
            details_parts.append(f"<p><strong>Constant:</strong> {_esc(row['constant'])}</p>")
        if row.get("note"):
            details_parts.append(f"<p>{_esc(row['note'])}</p>")
        elif row.get("result"):
            details_parts.append(f"<p>{_esc(row['result'])}</p>")
        links: list[str] = []
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if links:
            details_parts.append(f"<p>{' \u00b7 '.join(links)}</p>")
        dir_label = {"upper": "Upper", "lower": "Lower", "structural": "Structural"}[direction]
        dir_tone = {"upper": "positive", "lower": "alert", "structural": "accent"}[direction]
        rows_html.append(
            f'<tr id="{_esc(rid)}" data-direction="{_esc(direction)}" '
            f'data-standing="{_esc(standing)}" data-effectiveness="{_esc(eff)}">'
            f"<td>{_chip(dir_label, kind=dir_tone)}</td>"
            f'<td><div class="site-asym-formula">{bound_cell}</div>'
            f'<div class="site-cell-quiet">{_esc(regime)}</div>'
            f"{_details_block('Notes', details_parts)}</td>"
            f'<td class="num" data-value="{_esc(exp_sort)}">{_esc(exp_display)}</td>'
            f"<td>{_chip(_EFFECTIVENESS_LABELS[eff], kind=_eff_tone(eff))}</td>"
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
            f"<td>{_esc(authors_str)}</td>"
            f"<td>{_chip(_STANDING_LABELS[standing], kind=_standing_tone(standing))}</td>"
            "</tr>"
        )

    count = len(rows_html)
    body = "".join(rows_html)
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-tools" hidden>\n'
        '  <label>Direction <select data-filter="direction">'
        '<option value="">All</option>'
        '<option value="upper">Upper</option>'
        '<option value="lower">Lower</option>'
        '<option value="structural">Structural</option>'
        "</select></label>\n"
        '  <label>Standing <select data-filter="standing">'
        '<option value="">All</option>'
        '<option value="current">Current</option>'
        '<option value="historical">Historical</option>'
        '<option value="erroneous">Erroneous</option>'
        "</select></label>\n"
        '  <label>Constant <select data-filter="effectiveness">'
        '<option value="">All</option>'
        '<option value="explicit">Explicit constant</option>'
        '<option value="effective_in_principle">Effective in principle</option>'
        '<option value="ineffective">Ineffective constant</option>'
        '<option value="none">No constant</option>'
        "</select></label>\n"
        f'  <span class="site-count" aria-live="polite" data-noun="bounds">'
        f"{count} bounds</span>\n"
        '  <button type="button" class="site-reset" hidden>Reset</button>\n'
        "</div>\n"
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table">\n'
        "<thead><tr>"
        '<th scope="col" data-sort="text">Direction</th>'
        '<th scope="col" data-sort="text">Bound and regime</th>'
        '<th scope="col" class="num" data-sort="num" data-sort-empty="last">Exponent</th>'
        '<th scope="col" data-sort="text">Constant</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col" data-sort="text">Authors</th>'
        '<th scope="col" data-sort="text">Standing</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n"
        "</table>\n</div>\n</div>"
    )


def deficiency_bounds_table(asym: Mapping[str, Any]) -> str:
    """Section 2a sortable/filterable table for asymptotic and uniform c*(k) bounds."""
    entries: list[tuple[str, Mapping[str, Any]]] = [
        ("lower", row) for row in asym["lower_bounds"] if row.get("actor") == "c_star"
    ]
    entries.extend(("upper", row) for row in asym["deficiency_upper_bounds"])

    rows_html: list[str] = []
    for direction, row in entries:
        rid = str(row.get("id", ""))
        standing = str(row.get("standing", "historical"))
        eff = str(row.get("effectiveness", "explicit"))
        exp = row.get("exponent")
        exp_display = f"{float(exp):.5f}" if isinstance(exp, (int, float)) else "log k"
        exp_sort = f"{float(exp):.5f}" if isinstance(exp, (int, float)) else "0"
        disp = row.get("display_bound")
        bound_cell = _math(str(disp)) if disp else _esc(str(row["bound"]))
        regime = str(row.get("regime") or row.get("side_condition") or "")
        authors_str = _authors_year(row["authors"], row.get("year"))
        details_parts = [f"<p><strong>Full statement:</strong> {_esc(row['bound'])}</p>"]
        if row.get("constant"):
            details_parts.append(f"<p><strong>Constant:</strong> {_esc(row['constant'])}</p>")
        if row.get("note"):
            details_parts.append(f"<p>{_esc(row['note'])}</p>")
        links: list[str] = []
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if links:
            details_parts.append(f"<p>{' \u00b7 '.join(links)}</p>")
        dir_label = "Upper" if direction == "upper" else "Lower"
        dir_tone = "positive" if direction == "upper" else "alert"
        rows_html.append(
            f'<tr id="{_esc(rid)}" data-direction="{_esc(direction)}" '
            f'data-standing="{_esc(standing)}" data-effectiveness="{_esc(eff)}">'
            f"<td>{_chip(dir_label, kind=dir_tone)}</td>"
            f'<td><div class="site-asym-formula">{bound_cell}</div>'
            f'<div class="site-cell-quiet">{_esc(regime)}</div>'
            f"{_details_block('Notes', details_parts)}</td>"
            f'<td class="num" data-value="{_esc(exp_sort)}">{_esc(exp_display)}</td>'
            f"<td>{_chip(_EFFECTIVENESS_LABELS[eff], kind=_eff_tone(eff))}</td>"
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
            f"<td>{_esc(authors_str)}</td>"
            f"<td>{_chip(_STANDING_LABELS[standing], kind=_standing_tone(standing))}</td>"
            "</tr>"
        )

    count = len(rows_html)
    body = "".join(rows_html)
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-tools" hidden>\n'
        '  <label>Direction <select data-filter="direction">'
        '<option value="">All</option>'
        '<option value="upper">Upper</option>'
        '<option value="lower">Lower</option>'
        "</select></label>\n"
        '  <label>Standing <select data-filter="standing">'
        '<option value="">All</option>'
        '<option value="current">Current</option>'
        '<option value="historical">Historical</option>'
        "</select></label>\n"
        '  <label>Constant <select data-filter="effectiveness">'
        '<option value="">All</option>'
        '<option value="explicit">Explicit constant</option>'
        '<option value="ineffective">Ineffective constant</option>'
        "</select></label>\n"
        f'  <span class="site-count" aria-live="polite" data-noun="bounds">'
        f"{count} bounds</span>\n"
        '  <button type="button" class="site-reset" hidden>Reset</button>\n'
        "</div>\n"
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table">\n'
        "<thead><tr>"
        '<th scope="col" data-sort="text">Direction</th>'
        '<th scope="col" data-sort="text">Bound and range</th>'
        '<th scope="col" class="num" data-sort="num">Exponent</th>'
        '<th scope="col" data-sort="text">Constant</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col" data-sort="text">Authors</th>'
        '<th scope="col" data-sort="text">Standing</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n"
        "</table>\n</div>\n</div>"
    )


def cstar_staircase_table(cases: Sequence[Mapping[str, Any]]) -> str:
    """Section 2b live compact table of small-k c*(k) computed directly from frontier/."""
    staircase = compute_cstar_staircase(cases)
    ks = "".join(f'<th scope="col" class="num">{r["k"]}</th>' for r in staircase)
    proved = "".join(f'<td class="num">{r["proved_ge"]}</td>' for r in staircase)
    packings = "".join(
        f'<td class="num"><a href="cases/{r["boundary_n"]}.html">{r["packing_le"]}</a></td>'
        for r in staircase
    )
    note = (
        "Computed directly from verified and best-known case records in "
        "<code>packing/frontier/</code> (layout adapted from Evan Daniel\u2019s "
        '<a href="https://evand.github.io/square-packing/problems.html">Open Problems</a> '
        "staircase table). Clicking any upper-row number opens the first packing count "
        f"{_math('n = k^2 - c - 1')} beating side {_math('k')}."
    )
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table">\n'
        f'<thead><tr><th scope="col">Grid side {_math("k")}</th>{ks}</tr></thead>\n'
        "<tbody>\n"
        f'  <tr><th scope="row">{_math("c^*(k) \\ge")} (verified)</th>{proved}</tr>\n'
        f'  <tr><th scope="row">{_math("c^*(k) \\le")} (best packing)</th>{packings}</tr>\n'
        "</tbody>\n</table>\n</div>\n"
        f'<p class="site-cell-quiet">{note}</p>\n</div>'
    )


def fixed_deficit_table(asym: Mapping[str, Any]) -> str:
    """Section 2c fixed-deficit exact families s(k^2 - c) = k."""
    rows_html: list[str] = []
    for row in asym.get("fixed_deficit_families", []):
        rid = str(row["id"])
        standing = str(row["standing"])
        links: list[str] = []
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        links.extend(_repo_link(str(rev)) for rev in row.get("review_artifacts", []))
        link_html = (
            f'<div class="site-cell-quiet">{" \u00b7 ".join(links)}</div>' if links else ""
        )
        deficit = int(row["deficit"])
        rows_html.append(
            f'<tr id="{_esc(rid)}">'
            f'<td class="num" data-value="{deficit}">{_math(f"c = {deficit}")}</td>'
            f"<td>{_esc(row['theorem_range'])}</td>"
            f"<td>{_esc(row['small_k_status'])}</td>"
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
            f"<td>{_esc(row['proof_route'])}{link_html}</td>"
            f"<td>{_chip(_STANDING_LABELS[standing], kind=_standing_tone(standing))}</td>"
            "</tr>"
        )
    body = "".join(rows_html)
    return (
        '<div class="site-wide">\n<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table">\n'
        "<thead><tr>"
        '<th scope="col" class="num" data-sort="num">Deficit</th>'
        '<th scope="col">Theorem-wide range</th>'
        f'<th scope="col">Small-{_math("k")} status</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col">Proof route and links</th>'
        '<th scope="col">Standing</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>"
    )


def above_integer_table(asym: Mapping[str, Any]) -> str:
    """Section 3a table for bounds just above integer squares: delta_k and s(k^2 + m) - k."""
    rows_html: list[str] = []
    for row in asym.get("above_integer_bounds", []):
        rid = str(row["id"])
        direction = str(row["direction"])
        standing = str(row["standing"])
        eff = str(row["effectiveness"])
        dir_label = "Upper" if direction == "upper" else "Lower"
        dir_tone = "positive" if direction == "upper" else "alert"
        links: list[str] = []
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        parts = [f"<p>{_esc(row['note'])}</p>"]
        if links:
            parts.append(f"<p>{' \u00b7 '.join(links)}</p>")
        rows_html.append(
            f'<tr id="{_esc(rid)}">'
            f"<td>{_chip(dir_label, kind=dir_tone)}</td>"
            f'<td><div class="site-asym-formula">{_math(str(row["display_bound"]))}</div>'
            f'<div class="site-cell-quiet">{_esc(row["regime"])}</div>'
            f"{_details_block('Notes', parts)}</td>"
            f"<td>{_chip(_EFFECTIVENESS_LABELS[eff], kind=_eff_tone(eff))}</td>"
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
            f"<td>{_esc(_authors_year(row['authors'], row.get('year')))}</td>"
            f"<td>{_chip(_STANDING_LABELS[standing], kind=_standing_tone(standing))}</td>"
            "</tr>"
        )
    body = "".join(rows_html)
    return (
        '<div class="site-wide">\n<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table">\n'
        "<thead><tr>"
        '<th scope="col">Direction</th>'
        '<th scope="col">Bound and regime</th>'
        '<th scope="col">Constant</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col">Authors</th>'
        '<th scope="col">Standing</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>"
    )


def pending_intake_block(asym: Mapping[str, Any]) -> str:
    """Callout list of unregistered external claims tracked in intake watches or comments."""
    items = asym.get("pending_intake", [])
    if not items:
        return ""
    lis: list[str] = []
    for row in items:
        rid = str(row["id"])
        actor = _ACTOR_LABELS.get(str(row["actor"]), str(row["actor"]))
        meta = (
            f"{', '.join(row['authors'])} ({row['date']}) \u00b7 "
            f"<code>{_esc(row['source_ref'])}</code>"
        )
        if row.get("bead"):
            meta += f" \u00b7 bead <code>{_esc(row['bead'])}</code>"
        lis.append(
            f'<li id="{_esc(rid)}">{_chip("Pending intake", kind="caution")} '
            f"{_chip(actor, kind='neutral')} <strong>{_esc(row['claim'])}</strong><br>"
            f'<span class="site-cell-quiet">{meta}. {_esc(row["status_note"])}</span></li>'
        )
    items_html = "".join(lis)
    return (
        '<div class="site-asym-callout">'
        "<h3>Pending Intake (Unreviewed Claims)</h3>"
        f"<ul>{items_html}</ul></div>"
    )


def _render_theorems_table(
    rows: Sequence[Mapping[str, Any]],
    theme_labels: Mapping[str, str],
    *,
    filterable: bool,
) -> str:
    rows_html: list[str] = []
    for row in rows:
        rid = str(row["id"])
        theme = str(row["theme"])
        status = str(row["status"])
        links: list[str] = []
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        links.extend(_repo_link(str(ref)) for ref in row.get("repo_refs", []))
        if row.get("external_url"):
            links.append(f'<a href="{_esc(row["external_url"])}">External source</a>')
        parts = [f"<p>{_esc(row['note'])}</p>"]
        if links:
            parts.append(f"<p>{' \u00b7 '.join(links)}</p>")
        rows_html.append(
            f'<tr id="{_esc(rid)}" data-theme="{_esc(theme)}" data-status="{_esc(status)}">'
            f"<td>{_chip(theme_labels[theme], kind='neutral')}</td>"
            f"<td><strong>{_esc(row['title'])}</strong>"
            f'<div class="site-asym-formula">{_math(str(row["statement"]))}</div>'
            f'<div class="site-cell-quiet">{_esc(row["scope"])}</div>'
            f"{_details_block('Notes and sources', parts)}</td>"
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
            f"<td>{_esc(_authors_year(row['authors'], row.get('year')))}</td>"
            f"<td>{_chip(_STANDING_LABELS[status], kind=_standing_tone(status))}</td>"
            "</tr>"
        )

    tools = ""
    if filterable:
        options = "".join(
            f'<option value="{_esc(k)}">{_esc(v)}</option>'
            for k, v in theme_labels.items()
            if any(r["theme"] == k for r in rows)
        )
        tools = (
            '<div class="site-table-tools" hidden>\n'
            f'  <label>Theme <select data-filter="theme">'
            f'<option value="">All themes</option>{options}</select></label>\n'
            '  <label>Status <select data-filter="status">'
            '<option value="">All</option>'
            '<option value="verified">Verified</option>'
            '<option value="reported">Reported</option>'
            '<option value="literature">Literature</option>'
            '<option value="adjacent">Adjacent</option>'
            "</select></label>\n"
            f'  <span class="site-count" aria-live="polite" data-noun="theorems">'
            f"{len(rows_html)} theorems</span>\n"
            '  <button type="button" class="site-reset" hidden>Reset</button>\n'
            "</div>\n"
        )

    body = "".join(rows_html)
    return (
        f'<div class="site-wide">\n{tools}'
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table">\n'
        "<thead><tr>"
        '<th scope="col" data-sort="text">Theme</th>'
        '<th scope="col" data-sort="text">Theorem and scope</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col" data-sort="text">Authors</th>'
        '<th scope="col" data-sort="text">Status</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>"
    )


def sn_theorems_table(gen: Mapping[str, Any]) -> str:
    """Section 3b universal s(n) lower bounds, transfer laws, and transient families."""
    labels = {t["key"]: t["label"] for t in gen["themes"]}
    themes = {"universal_bounds", "transfer_laws", "construction_families"}
    rows = [row for row in gen["theorems"] if row["theme"] in themes]
    return _render_theorems_table(rows, labels, filterable=False)


def general_theorems_table(gen: Mapping[str, Any]) -> str:
    """Section 4 filterable table for structural, algebraic, moduli, duality, and adjacent."""
    labels = {t["key"]: t["label"] for t in gen["themes"]}
    themes = {
        "algebraicity_and_compactness",
        "rigidity_and_moduli",
        "duality_and_obstructions",
        "adjacent_problems",
    }
    rows = [row for row in gen["theorems"] if row["theme"] in themes]
    return _render_theorems_table(rows, labels, filterable=True)


def open_questions_table(
    questions_doc: Mapping[str, Any], cases: Sequence[Mapping[str, Any]]
) -> str:
    """Section 5a sortable/filterable Open Problems register with live frontier metrics."""
    plateau = compute_first_open_plateau(cases)
    rows_html: list[str] = []
    for row in questions_doc["questions"]:
        qid = str(row["id"])
        actor = str(row["actor"])
        status = str(row["status"])
        scope = str(row["scope"])
        state_text = str(row["current_state"])
        if row.get("dynamic_metric") == "first_open_plateau" and plateau["first_open_n"]:
            cands = ", ".join(str(n) for n in plateau["record_candidates"])
            first_n = plateau["first_open_n"]
            state_text += (
                f" Live corpus metric (n \u2264 {plateau['corpus_max_n']}): verified bounds "
                f"rule out non-integer plateaus for every n < {first_n}; first open case is "
                f"s({first_n}) = s({first_n + 1})"
                + (f"; record-table candidates: n = {cands}." if cands else ".")
            )
        meta_bits: list[str] = [f"Stated by: {_esc(row['attributed_to'])}"]
        if row.get("prize"):
            prize = str(row["prize"]).replace(r"\$", "$")
            meta_bits.append(f"Prize: {_esc(prize)}")
        if row.get("lean_conjecture"):
            lc = row["lean_conjecture"]
            meta_bits.append(
                f'Lean: <a href="{_esc(lc["url"])}"><code>{_esc(lc["symbol"])}</code></a>'
            )
        if row.get("external_url"):
            meta_bits.append(f'<a href="{_esc(row["external_url"])}">Primary tracker</a>')
        meta_bits.extend(_repo_link(str(rev)) for rev in row.get("review_artifacts", []))

        related_links = [
            f'<a href="result/{ref.lower()}.html">{_esc(ref)}</a>'
            if ref.startswith("T-")
            else f'<a href="#{_esc(ref)}">{_esc(ref)}</a>'
            for ref in row.get("related_ids", [])
        ]
        if related_links:
            meta_bits.append("See: " + ", ".join(related_links))

        rows_html.append(
            f'<tr id="{_esc(qid)}" data-actor="{_esc(actor)}" data-status="{_esc(status)}" '
            f'data-scope="{_esc(scope)}">'
            f"<td>{_chip(_ACTOR_LABELS[actor], kind='neutral')}</td>"
            f"<td>{_chip(_QUESTION_STATUS_LABELS[status], kind=_standing_tone(status))} "
            f"{_chip(_SCOPE_LABELS[scope], kind='neutral')}</td>"
            f"<td><strong>{_esc(row['title'])}</strong>"
            f'<div class="site-asym-formula">{_math(str(row["statement"]))}</div>'
            f'<p class="site-asym-state">{_esc(state_text)}</p>'
            f'<div class="site-cell-quiet">{" \u00b7 ".join(meta_bits)}</div></td>'
            "</tr>"
        )

    body = "".join(rows_html)
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-tools" hidden>\n'
        '  <label>Actor <select data-filter="actor">'
        '<option value="">All actors</option>'
        '<option value="W">W(x)</option>'
        '<option value="c_star">c*(k)</option>'
        '<option value="s">s(n)</option>'
        '<option value="structural">Structural</option>'
        '<option value="adjacent">Adjacent</option>'
        "</select></label>\n"
        '  <label>Status <select data-filter="status">'
        '<option value="">All statuses</option>'
        '<option value="open_conjecture">Open conjecture</option>'
        '<option value="open_question">Open question</option>'
        '<option value="pending_review">Pending review</option>'
        '<option value="settled">Settled</option>'
        '<option value="disproved">Disproved</option>'
        "</select></label>\n"
        f'  <span class="site-count" aria-live="polite" data-noun="questions">'
        f"{len(rows_html)} questions</span>\n"
        '  <button type="button" class="site-reset" hidden>Reset</button>\n'
        "</div>\n"
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table">\n'
        "<thead><tr>"
        '<th scope="col" data-sort="text">Actor</th>'
        '<th scope="col" data-sort="text">Status and scope</th>'
        '<th scope="col" data-sort="text">Problem statement and current state</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>"
    )


def errata_table(gen: Mapping[str, Any]) -> str:
    """Section 5c Retracted Proofs and Historical Errata table."""
    rows_html: list[str] = []
    for row in gen["errata"]:
        eid = str(row["id"])
        status = str(row["status"])
        refs: list[str] = []
        if row.get("defect_ids"):
            refs.append(", ".join(f"<code>{_esc(d)}</code>" for d in row["defect_ids"]))
        if row.get("result_ids"):
            refs.append(_result_links(row["result_ids"]))
        if row.get("review_artifact"):
            refs.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        refs.extend(_repo_link(str(ref)) for ref in row.get("repo_refs", []))
        ref_html = f'<div class="site-cell-quiet">{" \u00b7 ".join(refs)}</div>' if refs else ""
        rows_html.append(
            f'<tr id="{_esc(eid)}">'
            f"<td>{_chip(_ERRATUM_LABELS[status], kind=_standing_tone(status))}</td>"
            f"<td><strong>{_esc(row['subject'])}</strong>"
            f'<div class="site-cell-quiet">{_esc(row["claim"])}</div></td>'
            f"<td>{_esc(row['finding'])}{ref_html}</td>"
            f"<td>{_esc(_authors_year(row['corrected_by'], row.get('year')))}</td>"
            "</tr>"
        )
    body = "".join(rows_html)
    return (
        '<div class="site-wide">\n<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table">\n'
        "<thead><tr>"
        '<th scope="col">Status</th>'
        '<th scope="col">Published claim or folklore</th>'
        '<th scope="col">Recorded finding</th>'
        '<th scope="col">Correction</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>"
    )


def template_values() -> dict[str, str]:
    """Assemble every {{PLACEHOLDER}} for `templates/asymptotics-article.md`."""
    asym, gen, questions_doc = _load_registers()
    cases = load_cases()
    return {
        "FRONTIER_CARDS": executive_frontier_cards(),
        "PHASE_DIAGRAM": phase_diagram_svg(),
        "W_SQUEEZE_PLOT": w_exponent_squeeze_svg(asym),
        "W_TABLE": waste_bounds_table(asym),
        "CSTAR_CROSSOVER_PLOT": cstar_crossover_svg(),
        "CSTAR_STAIRCASE": cstar_staircase_table(cases),
        "CSTAR_TABLE": deficiency_bounds_table(asym),
        "FIXED_DEFICIT_TABLE": fixed_deficit_table(asym),
        "ROW_ANATOMY_PLOT": row_anatomy_svg(cases, k=17),
        "ABOVE_INTEGER_TABLE": above_integer_table(asym),
        "SN_THEOREMS_TABLE": sn_theorems_table(gen),
        "PENDING_INTAKE": pending_intake_block(asym),
        "GENERAL_THEOREMS_TABLE": general_theorems_table(gen),
        "OPEN_QUESTIONS_TABLE": open_questions_table(questions_doc, cases),
        "ERRATA_TABLE": errata_table(gen),
        "ARROW_RIGHT": overview_sections.arrow_icon("right"),
    }
