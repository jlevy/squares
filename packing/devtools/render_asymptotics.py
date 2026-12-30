"""Render the Asymptotic Frontier page (`asymptotics.html`).

Reads strictly from:
- ``packing/frontier/asymptotic-waste-bounds.yaml``
- ``packing/frontier/general-theorems.yaml``
- ``packing/frontier/open-questions.yaml``
- ``packing/frontier/n-*.md`` (via ``devtools.render_research_tables.load_cases``)

Produces deterministic HTML and theme-aware inline ``<svg>`` figures using declared CSS
custom properties only, reusing ``table.js``, ``popover.js``, and ``row-popover.js``
with zero new JavaScript. Exact integer deficiency upper-bound curves plotted in Figure 3
are evaluated directly without importing ``cases.asymptotic`` (preserving the change-scoped
import closure boundary) and cross-checked against ``cases.asymptotic.deficiency_family``
in ``tests/test_asymptotics_page.py``.
"""

from __future__ import annotations

import html
import itertools
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from devtools import overview_data, overview_sections, tex_plain
from devtools.render_research_tables import load_cases
from devtools.repo_links import repo_url
from sqpack.yamlio import safe_load

PACKING = Path(__file__).resolve().parents[1]
FRONTIER = PACKING / "frontier"
ASYMPTOTIC_YAML = FRONTIER / "asymptotic-waste-bounds.yaml"
GENERAL_YAML = FRONTIER / "general-theorems.yaml"
QUESTIONS_YAML = FRONTIER / "open-questions.yaml"
RESULTS_YAML = overview_data.RESULTS

ASYMPTOTIC_SECTIONS: tuple[str, ...] = (
    "upper_bounds",
    "lower_bounds",
    "deficiency_upper_bounds",
    "above_integer_bounds",
    "fixed_deficit_families",
    "pending_intake",
    "related_results",
)

#: Explicit plot-year placement for unpublished/undated register milestones.
_UNDATED_PLOT_YEARS: dict[str, float] = {
    "A-002": 1977.0,
}

#: Verified (year, month) dates for 2025-2026 exponent-squeeze W(x) milestones in Figure 2.
_MONTHLY_PLOT_DATES: dict[str, tuple[int, int]] = {
    "A-006": (2025, 8),  # Bui (arXiv:2508.04603)
    "A-007": (2026, 2),  # McClenagan (arXiv:2602.01484)
    "A-015": (2026, 11),  # Bian (2026-11-29)
    "A-013": (2026, 11),  # Karakuş (2026-11-29)
}

#: Certified Ryu v1.1 (A-023) Theorem 1.1 upper-envelope tiers: (k_min, C_i, a_i).
_RYU_V11_ENVELOPE_TIERS: tuple[tuple[float, float, float], ...] = (
    (2.48e12, 42.09, 0.05),
    (2.95e12, 41.78, 0.047),
    (5.22e12, 41.19, 0.04),
    (3.4e26, 40.62, 1.4e-5),
)

_EFFECTIVENESS_LABELS: dict[str, str] = {
    "explicit": "Explicit",
    "effective_in_principle": "Effective in principle",
    "ineffective": "Ineffective",
    "none": "None",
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
    "elementary": "Elementary",
    "analytic": "Analytic",
    "literature": "Literature",
    "adjacent": "Adjacent",
    "transient": "Transient",
}

_EVIDENCE_CLASS_LABELS: dict[str, tuple[str, str]] = {
    "elementary": (
        "Elementary",
        "Elementary proof from first principles; no registered numerical replay rung",
    ),
    "analytic": (
        "Analytic",
        "Analytical proof audited in-repo; no registered numerical replay rung",
    ),
    "literature": (
        "Literature",
        "Published literature theorem not independently replayed in this repository",
    ),
    "review_audited": (
        "Reviewed (unreg.)",
        "Independently audited in a retained review; not yet registered in results.yaml",
    ),
    "unreviewed_report": (
        "Reported (unreg.)",
        "External report tracked in the register; not yet reviewed or registered",
    ),
}

_QUESTION_STATUS_LABELS: dict[str, str] = {
    "open_conjecture": "Open conjecture",
    "open_question": "Open question",
    "partially_resolved": "Partially resolved",
    "pending_review": "Pending review",
    "settled": "Settled",
    "disproved": "Disproved",
    "reported_disproved": "Reported disproved",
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

#: The same subjects in words, for a popover's kicker, which is set in capitals: `W(x)`
#: and `c*(k)` would read as `W(X)` and `C*(K)` there.
_ACTOR_KICKERS: dict[str, str] = {
    "W": "Wasted space",
    "c_star": "Deficiency",
    "s": "Side length",
    "structural": "Structural",
    "adjacent": "Adjacent",
}

_ERRATUM_LABELS: dict[str, str] = {
    "refuted": "Refuted",
    "proof_flawed": "Proof flawed",
    "unproved": "Unproved",
    "repaired": "Repaired",
    "phantom_constant": "Phantom constant",
    "gap_recorded": "Gap recorded",
}


def _esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def _safe_external_url(url: object) -> str:
    """Validate and escape an external HTTP(S) URL supplied by a YAML register."""
    raw = str(url).strip()
    if not raw.startswith(("https://", "http://")):
        raise ValueError(f"Unsupported external URL scheme: {raw!r}")
    return _esc(raw)


def _math(tex: str, *, display: bool = False) -> str:
    return overview_data.math_html(tex, display=display)


_BRACED_SUP_RE = re.compile(r"\^\{([^{}]+)\}")
_BRACED_SUB_RE = re.compile(r"_\{([^{}]+)\}")
_SIMPLE_EXP_RE = re.compile(r"([A-Za-z0-9)\]])\^(-?[0-9]+)\b")
_SIMPLE_SUB_RE = re.compile(r"\b([A-Za-z])_([0-9]+)\b")
_DEG_Q_RE = re.compile(r"\bdeg_Q\b")
_CMD_RE = re.compile(r"\\([A-Za-z]+)")
_EDGE_SPACE_PREFIX_RE = re.compile(r"^(?:\s|\\[,:;! ]|\\q?quad\b)+")
_EDGE_SPACE_SUFFIX_RE = re.compile(r"(?:\s|\\[,:;! ]|\\q?quad\b)+$")
inline_table_math = tex_plain.inline_table_math
_read_braced = tex_plain.read_braced
_SEMANTIC_TOKENS: dict[str, str] = {
    "le": "\u2264",
    "leq": "\u2264",
    "ge": "\u2265",
    "geq": "\u2265",
    "ne": "\u2260",
    "neq": "\u2260",
    "approx": "\u2248",
    "sim": "\u223c",
    "lesssim": "\u2272",
    "ll": "\u226a",
    "gg": "\u226b",
    "in": "\u2208",
    "notin": "\u2209",
    "exists": "\u2203",
    "forall": "\u2200",
    "times": "\u00d7",
    "cdot": "\u00b7",
    "pm": "\u00b1",
    "infty": "\u221e",
    "alpha": "\u03b1",
    "beta": "\u03b2",
    "gamma": "\u03b3",
    "delta": "\u03b4",
    "epsilon": "\u03b5",
    "varepsilon": "\u03b5",
    "theta": "\u03b8",
    "kappa": "\u03ba",
    "lambda": "\u03bb",
    "mu": "\u03bc",
    "nu": "\u03bd",
    "pi": "\u03c0",
    "rho": "\u03c1",
    "sigma": "\u03c3",
    "tau": "\u03c4",
    "phi": "\u03c6",
    "chi": "\u03c7",
    "psi": "\u03c8",
    "omega": "\u03c9",
    "Delta": "\u0394",
    "Theta": "\u0398",
    "Omega": "\u03a9",
    "Sigma": "\u03a3",
    "Pi": "\u03a0",
    "cong": "\u2245",
    "circ": "\u2218",
    "lfloor": "\u230a",
    "rfloor": "\u230b",
    "lceil": "\u2308",
    "rceil": "\u2309",
    "min": "min",
    "max": "max",
    "sup": "sup",
    "inf": "inf",
    "deg": "deg",
    "liminf": "lim inf",
    "limsup": "lim sup",
    "lim": "lim",
    "log": "log",
    "ln": "ln",
}
_EXTENDED_SEMANTIC_ONLY: frozenset[str] = frozenset(
    {
        "cong",
        "circ",
        "lfloor",
        "rfloor",
        "lceil",
        "rceil",
        "min",
        "max",
        "sup",
        "inf",
        "deg",
        "liminf",
        "limsup",
        "lim",
        "log",
        "ln",
    }
)
_CALLIGRAPHIC_LETTERS: dict[str, str] = {
    "M": "\u2133",
}
_BLACKBOARD_LETTERS: dict[str, str] = {
    "N": "\u2115",
    "Q": "\u211a",
    "R": "\u211d",
    "Z": "\u2124",
}


def _plain_aria_text(text: str) -> str:
    """Strip TeX braces from plain-text ARIA labels so screen readers hear clean notation."""
    cleaned = _BRACED_SUP_RE.sub(r"^(\1)", text)
    return _BRACED_SUB_RE.sub(r"_\1", cleaned)


_SHORT_SEMANTIC_ESCAPES: dict[str, str] = {
    ",": "\u2009",
    ";": "\u2009",
    ":": "\u2009",
    " ": " ",
    "!": "",
    "{": "{",
    "}": "}",
}


def _consume_semantic_command(
    tex: str, pos: int, *, italic_vars: bool, extended: bool
) -> tuple[str, int] | None:
    """Parse one TeX backslash command starting at ``pos`` into semantic HTML, or None."""
    if pos + 1 >= len(tex):
        return None
    if (short := _SHORT_SEMANTIC_ESCAPES.get(tex[pos + 1])) is not None:
        return short, pos + 2
    m = _CMD_RE.match(tex, pos)
    if m is None:
        return None
    cmd = m.group(1)
    if cmd in _SEMANTIC_TOKENS and (extended or cmd not in _EXTENDED_SEMANTIC_ONLY):
        return _SEMANTIC_TOKENS[cmd], m.end()
    if cmd in ("quad", "qquad") and extended:
        return "\u2003", m.end()
    return _consume_semantic_braced_command(
        tex, cmd, m.end(), italic_vars=italic_vars, extended=extended
    )


def _consume_semantic_braced_command(
    tex: str, cmd: str, pos: int, *, italic_vars: bool, extended: bool
) -> tuple[str, int] | None:
    """Parse one braced TeX command (``\\mathbb``, ``\\mathrm``, ``\\sqrt``, etc.), or None."""
    br = _read_braced(tex, pos)
    if br is None:
        return None
    arg, end = br
    result: str | None = None
    if cmd == "mathbb":
        result = _BLACKBOARD_LETTERS.get(arg.strip())
    elif cmd == "mathrm" or (extended and cmd == "operatorname"):
        result = _esc(arg)
    elif extended and cmd == "mathcal":
        result = _CALLIGRAPHIC_LETTERS.get(arg.strip())
    elif extended and cmd in ("overline", "sqrt"):
        inner = _try_semantic_math_html(arg, italic_vars=italic_vars, extended=True)
        if inner is not None:
            if cmd == "overline":
                result = f'<span class="site-asym-overline">{inner}</span>'
            else:
                raw_inner = arg.strip()
                simple = len(raw_inner) == 1 and raw_inner.isalnum()
                result = f"\u221a{inner}" if simple else f"\u221a({inner})"
    return (result, end) if result is not None else None


def _consume_semantic_script(
    tex: str, pos: int, *, italic_vars: bool, extended: bool
) -> tuple[str, int] | None:
    """Parse one ``^`` or ``_`` script starting at ``pos`` into ``<sup>``/``<sub>`` HTML."""
    tag = "sup" if tex[pos] == "^" else "sub"
    arg_pos = pos + 1
    if arg_pos >= len(tex):
        return None
    if tex[arg_pos] == "{":
        br = _read_braced(tex, arg_pos)
        if br is None:
            return None
        raw_arg, end = br
    else:
        raw_arg, end = tex[arg_pos], arg_pos + 1
    inner = _try_semantic_math_html(raw_arg, italic_vars=italic_vars, extended=extended)
    if inner is None:
        return None
    return f"<{tag}>{inner}</{tag}>", end


def _try_semantic_math_html(
    tex: str, *, italic_vars: bool = True, extended: bool = False
) -> str | None:
    """Render a simple inline math fragment as compact semantic HTML, or None to use KaTeX.

    Returns ``None`` whenever ``tex`` contains structural TeX (fractions, alignments, etc.,
    or roots/floors/operators when ``extended=False``) so KaTeX owns complex table math and
    all display equations while prose-embedded math and non-fraction popover restatements
    stay lightweight and wrap naturally.
    """
    out: list[str] = []
    i = 0
    n = len(tex)
    while i < n:
        ch = tex[i]
        if ch == "\\":
            parsed = _consume_semantic_command(
                tex, i, italic_vars=italic_vars, extended=extended
            )
            if parsed is None:
                return None
            out.append(parsed[0])
            i = parsed[1]
            continue
        if ch in "^_":
            parsed = _consume_semantic_script(
                tex, i, italic_vars=italic_vars, extended=extended
            )
            if parsed is None:
                return None
            out.append(parsed[0])
            i = parsed[1]
            continue
        if ch in "{}":
            return None
        if ch == "-":
            out.append("\u2212")
            i += 1
            continue
        if ch.isalpha():
            # Multi-letter runs (e.g. "min", "log") stay upright; single letters italicize.
            j = i + 1
            while j < n and tex[j].isalpha():
                j += 1
            word = tex[i:j]
            out.append(f"<em>{word}</em>" if italic_vars and len(word) == 1 else _esc(word))
            i = j
            continue
        out.append(_esc(ch))
        i += 1
    return "".join(out)


_GITHUB_ISSUES_BASE = "https://github.com/jlevy/squares/issues/"
_CHIP_WRAP_MIN_CHARS = 18
_HTML_TAG_SPLIT_RE = re.compile(r"(<[^>]+>)")
_PROSE_REF_RE = re.compile(
    r"(?P<result>\bT-\d{3,}\b)"
    r"|(?P<reg>\b[AGEQ]-\d{3,}\b)"
    r"|(?P<case>\bn-0*(?P<case_n>[1-9]\d{0,3})\.md\b)"
    r"|(?P<issue>(?<!\w)#(?P<issue_n>\d{3,4})\b)"
)


@lru_cache(maxsize=1)
def load_results_by_id() -> dict[str, Mapping[str, Any]]:
    """Return every registered ``T-NNN`` record in ``packing/frontier/results.yaml``."""
    data = safe_load(RESULTS_YAML.read_text(encoding="utf-8"))
    if not isinstance(data, Mapping):
        return {}
    rows = data.get("results", ())
    return {str(row["id"]): row for row in rows if isinstance(row, Mapping) and row.get("id")}


_results_by_id = load_results_by_id


def _registered_result_ids() -> frozenset[str]:
    """Return every registered ``T-NNN`` ID in ``packing/frontier/results.yaml``."""
    return frozenset(_results_by_id())


def _rung_int(value: Any) -> int | None:
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if isinstance(value, str) and len(value) >= 2 and value[1:].isdigit():
        return int(value[1:])
    return None


def derive_row_rungs(
    row: Mapping[str, Any],
    results_by_id: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, int] | None:
    """Derive ``{V, C, S}`` rungs strictly from a row's load-bearing ``result_ids``.

    Takes the minimum ``V`` and minimum ``C`` across all load-bearing ``result_ids`` (and
    the maximum significance ``S`` when present), matching ``validate_schemas``.
    Returns ``None`` when the row cites no load-bearing results.
    """
    result_ids = row.get("result_ids") or ()
    if not result_ids:
        return None
    lookup = _results_by_id() if results_by_id is None else results_by_id
    v_vals: list[int] = []
    c_vals: list[int] = []
    s_vals: list[int] = []
    for rid in result_ids:
        record = lookup.get(str(rid))
        if record is None:
            return None
        v_num = _rung_int(record.get("verification"))
        c_num = _rung_int(record.get("confirmation"))
        if v_num is None or c_num is None:
            return None
        v_vals.append(v_num)
        c_vals.append(c_num)
        sig = record.get("significance")
        score = sig.get("score") if isinstance(sig, Mapping) else sig
        if isinstance(score, int):
            s_vals.append(score)
    out: dict[str, int] = {"V": min(v_vals), "C": min(c_vals)}
    if s_vals:
        out["S"] = max(s_vals)
    return out


@lru_cache(maxsize=1)
def _canonical_anchor_ids() -> frozenset[str]:
    """Return every canonical ``A-/G-/E-/Q-NNN`` anchor rendered on ``asymptotics.html``."""
    asym, gen, questions_doc = load_registers()
    return frozenset(anchored_register_ids(asym, gen, questions_doc))


def _link_prose_refs(fragment: str, *, self_id: str | None = None) -> str:
    """Link ``T-NNN``, canonical ``A-/G-/E-/Q-NNN``, ``n-NNN.md``, and ``#NNNN`` refs."""
    registered = _registered_result_ids()
    anchors = _canonical_anchor_ids()
    parts = _HTML_TAG_SPLIT_RE.split(fragment)
    in_anchor = 0
    in_code = 0
    out: list[str] = []
    for part in parts:
        if not part:
            continue
        if part.startswith("<"):
            lower = part.lower()
            if lower.startswith("<a ") or lower == "<a>":
                in_anchor += 1
            elif lower.startswith("</a"):
                in_anchor = max(0, in_anchor - 1)
            elif lower.startswith("<code ") or lower == "<code>":
                in_code += 1
            elif lower.startswith("</code"):
                in_code = max(0, in_code - 1)
            out.append(part)
            continue
        if in_anchor or in_code:
            out.append(part)
            continue

        def _replace(match: re.Match[str], text: str = part) -> str:
            out_token = match.group(0)
            res = match.group("result")
            reg = match.group("reg")
            case = match.group("case")
            issue = match.group("issue")
            if res is not None and res in registered:
                out_token = f'<a href="result/{res.lower()}.html">{res}</a>'
            elif reg is not None and reg != self_id and reg in anchors:
                out_token = f'<a href="#{reg}">{reg}</a>'
            elif case is not None:
                n_val = int(match.group("case_n"))
                if 1 <= n_val <= 1024:
                    out_token = f'<a href="cases/{n_val}.html">{case}</a>'
            elif issue is not None:
                num = int(match.group("issue_n"))
                prefix = text[max(0, match.start() - 16) : match.start()]
                if num >= 200 and not re.search(r"(?:Erd\u0151s|Problem)\s*$", prefix):
                    out_token = f'<a href="{_GITHUB_ISSUES_BASE}{num}">{issue}</a>'
            return out_token

        out.append(_PROSE_REF_RE.sub(_replace, part))
    return "".join(out)


def _format_plain_scripts(
    text: str, *, link_refs: bool = True, self_id: str | None = None
) -> str:
    """HTML-escape plain prose, normalize ASCII math/scripts, and auto-link references."""
    normalized = tex_plain.normalize_ascii_math_prose(text)
    pieces = tex_plain.URL_SPLIT_RE.split(normalized)
    rendered: list[str] = []
    for idx, piece in enumerate(pieces):
        if idx % 2 == 1:
            rendered.append(_esc(piece))
            continue
        escaped = _esc(piece)
        escaped = _BRACED_SUP_RE.sub(r"<sup>\1</sup>", escaped)
        escaped = _BRACED_SUB_RE.sub(r"<sub>\1</sub>", escaped)
        escaped = _SIMPLE_EXP_RE.sub(r"\1<sup>\2</sup>", escaped)
        escaped = _SIMPLE_SUB_RE.sub(r"\1<sub>\2</sub>", escaped)
        formatted = _DEG_Q_RE.sub("deg<sub>\u211a</sub>", escaped)
        rendered.append(
            _link_prose_refs(formatted, self_id=self_id) if link_refs else formatted
        )
    return "".join(rendered)


def _split_text_math_html(
    tex: str, *, inline_fracs: bool = True, extended_semantic: bool = False
) -> str:
    """Split top-level ``\\text{...}`` prose into HTML text and render math runs cleanly."""
    chunks: list[tuple[str, str]] = []
    buf: list[str] = []
    depth = 0
    i = 0
    n = len(tex)
    has_text = False
    while i < n:
        ch = tex[i]
        if ch == "\\" and i + 1 < n and tex[i + 1] in "{}\\":
            buf.append(tex[i : i + 2])
            i += 2
            continue
        if depth == 0 and ch == "\\":
            m = _CMD_RE.match(tex, i)
            if m and m.group(1) == "text":
                braced = _read_braced(tex, m.end())
                if braced is not None:
                    if buf:
                        chunks.append(("math", "".join(buf)))
                        buf.clear()
                    chunks.append(("text", braced[0]))
                    has_text = True
                    i = braced[1]
                    continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth = max(0, depth - 1)
        buf.append(ch)
        i += 1
    if buf:
        chunks.append(("math", "".join(buf)))

    if not has_text:
        cleaned = inline_table_math(tex) if inline_fracs else tex.replace(r"\tfrac", r"\frac")
        if extended_semantic:
            sem = _try_semantic_math_html(cleaned, extended=True)
            if sem is not None:
                return sem
        return _math(cleaned)

    parts: list[str] = []
    for idx, (kind, content) in enumerate(chunks):
        if kind == "text":
            parts.append(_format_plain_scripts(content))
            continue
        # Preserve spacing/punctuation adjacent to prose outside KaTeX so lines wrap cleanly.
        lead_space = ""
        trail_space = ""
        seg = content
        lead_m = _EDGE_SPACE_PREFIX_RE.match(seg)
        if lead_m:
            prev_ends_space = bool(parts and parts[-1] and parts[-1][-1].isspace())
            lead_space = " " if idx > 0 and not prev_ends_space else ""
            seg = seg[lead_m.end() :]
        trail_m = _EDGE_SPACE_SUFFIX_RE.search(seg)
        if trail_m:
            next_starts_space = (
                idx + 1 < len(chunks)
                and chunks[idx + 1][0] == "text"
                and bool(chunks[idx + 1][1])
                and chunks[idx + 1][1][0].isspace()
            )
            trail_space = " " if idx + 1 < len(chunks) and not next_starts_space else ""
            seg = seg[: trail_m.start()]
        trail_punct = ""
        while seg and seg[-1] in ",;.?:" and not seg.endswith(r"\."):
            trail_punct = seg[-1] + trail_punct
            seg = seg[:-1].rstrip()
        if not seg:
            if trail_punct:
                parts.append(f"{lead_space}{_esc(trail_punct)}{trail_space}")
            elif lead_space or trail_space:
                parts.append(" ")
            continue
        math_tex = inline_table_math(seg) if inline_fracs else seg.replace(r"\tfrac", r"\frac")
        sem = _try_semantic_math_html(math_tex, extended=extended_semantic)
        rendered = sem if sem is not None else _math(math_tex)
        parts.append(f"{lead_space}{rendered}{_esc(trail_punct)}{trail_space}")
    return "".join(parts)


def _display_popover_math(tex: str) -> str:
    """Render full-size ``\\displaystyle`` math inside a popover, promoting ``\\tfrac``."""
    return _math(tex.replace(r"\tfrac", r"\frac"), display=True)


def _table_formula_html(row: Mapping[str, Any], raw_tex: str) -> str:
    """Render a compact inline-slash formula (or prose + inline math) for a table cell."""
    tex = str(row.get("table_bound") or raw_tex)
    return _split_text_math_html(tex, inline_fracs=True)


def _popover_statement_html(row: Mapping[str, Any], raw_tex: str) -> str:
    """Render a full statement inside a popover from the YAML row's own fields."""
    rid = str(row.get("id", "")) or None
    if isinstance(row.get("popover_prose"), str) and row["popover_prose"].strip():
        return _format_plain_scripts(row["popover_prose"].strip(), self_id=rid)
    eq = row.get("display_equation")
    if isinstance(eq, Mapping):
        bits: list[str] = []
        prefix = str(eq.get("prefix") or "").strip()
        display_tex = str(eq.get("display") or "").strip()
        suffix = str(eq.get("suffix") or "").strip()
        if prefix:
            pre_html = _split_text_math_html(prefix, inline_fracs=True, extended_semantic=True)
            bits.append(f"<p>{pre_html}</p>")
        if display_tex:
            bits.append(_display_popover_math(display_tex))
        if suffix:
            suf_html = _split_text_math_html(suffix, inline_fracs=True, extended_semantic=True)
            bits.append(f"<p>{suf_html}</p>")
        return "".join(bits)
    if (
        r"\frac" in raw_tex or r"\tfrac" in raw_tex or r"\dfrac" in raw_tex
    ) and r"\text" not in raw_tex:
        return _display_popover_math(raw_tex)
    return _split_text_math_html(raw_tex, inline_fracs=True, extended_semantic=True)


def _short_bound_title(row: Mapping[str, Any], raw_bound: str) -> str:
    """Return a clean one-line HTML headline for an A-row popover from YAML ``short_title``."""
    short_title = row.get("short_title")
    if isinstance(short_title, str) and short_title.strip():
        return _split_text_math_html(
            short_title.strip(), inline_fracs=True, extended_semantic=True
        )
    return _format_plain_scripts(raw_bound, link_refs=False)


def _short_lead_clause(text: str, *, limit: int = 58) -> str:
    """Return the concise lead clause before a long parenthetical for compact table cells."""
    stripped = text.strip()
    if len(stripped) <= limit:
        return stripped
    paren = stripped.find(" (")
    if 0 < paren <= limit + 12:
        return stripped[:paren]
    return stripped


def load_registers() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    asym = safe_load(ASYMPTOTIC_YAML.read_text(encoding="utf-8"))
    gen = safe_load(GENERAL_YAML.read_text(encoding="utf-8"))
    questions = safe_load(QUESTIONS_YAML.read_text(encoding="utf-8"))
    assert isinstance(asym, dict)
    assert isinstance(gen, dict)
    assert isinstance(questions, dict)
    return asym, gen, questions


def canonical_asymptotic_rows(asym: Mapping[str, Any], section: str) -> list[Mapping[str, Any]]:
    """Return canonical (non-aliased) rows for one section of ``asymptotic-waste-bounds.yaml``.

    Rows carrying ``canonical_id`` are legacy aliases of another canonical ``A-NNN`` row
    and produce neither a duplicate DOM anchor on ``asymptotics.html`` nor a duplicate
    credit on Contributor Profiles.
    """
    return [
        row
        for row in (asym.get(section) or [])
        if isinstance(row, Mapping) and not row.get("canonical_id")
    ]


def anchored_register_ids(
    asym: Mapping[str, Any],
    gen: Mapping[str, Any],
    questions_doc: Mapping[str, Any] | None = None,
) -> set[str]:
    """Return every canonical row ID that renders a live DOM anchor on ``asymptotics.html``."""
    ids: set[str] = set()
    for section in ASYMPTOTIC_SECTIONS:
        for row in canonical_asymptotic_rows(asym, section):
            rid = row.get("id")
            if isinstance(rid, str) and rid:
                ids.add(rid)
    for section in ("theorems", "errata"):
        for row in gen.get(section) or []:
            if isinstance(row, Mapping) and isinstance(row.get("id"), str) and row["id"]:
                ids.add(row["id"])
    if questions_doc is not None:
        for row in questions_doc.get("questions") or []:
            if isinstance(row, Mapping) and isinstance(row.get("id"), str) and row["id"]:
                ids.add(row["id"])
    return ids


def _decimal_val(bound: Mapping[str, Any] | None) -> Decimal | None:
    """Parse a bound's decimal value exactly (no binary64 rounding) for decision predicates."""
    if not bound:
        return None
    raw = bound.get("value")
    if raw is None:
        return None
    cleaned = str(raw).replace("...", "").replace("\u2026", "").strip()
    if not cleaned:
        return None
    try:
        val = Decimal(cleaned)
    except InvalidOperation:
        return None
    return val if val.is_finite() else None


def _float_val(bound: Mapping[str, Any] | None) -> float | None:
    """Parse a bound's value as float strictly for SVG coordinate plotting."""
    val = _decimal_val(bound)
    return float(val) if val is not None else None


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


def _row_ratings_html(
    row: Mapping[str, Any],
    results_by_id: Mapping[str, Mapping[str, Any]] | None = None,
) -> str:
    """Render derived ``V/C/S`` rungs from ``result_ids``, or a non-rung evidence label."""
    derived = derive_row_rungs(row, results_by_id)
    if derived is not None:
        return _rungs_html(derived)
    ev = row.get("evidence_class")
    if isinstance(ev, str) and ev in _EVIDENCE_CLASS_LABELS:
        label, title = _EVIDENCE_CLASS_LABELS[ev]
        wrap = _chip_wrap_class(label)
        return (
            f'<span class="site-chip site-asym-chip{wrap}" title="{_esc(title)}">'
            f"{_esc(label)}</span>"
        )
    return '<span class="site-cell-quiet">\u2014</span>'


def _chip_wrap_class(label: str) -> str:
    return " site-asym-chip-wrap" if len(label) >= _CHIP_WRAP_MIN_CHARS else ""


def _chip(label: str) -> str:
    """Plain neutral site chip (`.site-chip`), wrapping only for long multi-word labels."""
    wrap = _chip_wrap_class(label)
    return f'<span class="site-chip site-asym-chip{wrap}">{_esc(label)}</span>'


def _direction_chip(direction: str) -> str:
    """Bound direction chip reusing the site's shared `data-kind` topic tokens (`site.css`)."""
    label, kind = {
        "upper": ("Upper", "upper-bound"),
        "lower": ("Lower", "lower-bound"),
        "two_sided": ("Two-sided", "optimality"),
        "structural": ("Structural", "structural"),
    }[direction]
    return f'<span class="site-chip site-asym-chip" data-kind="{kind}">{_esc(label)}</span>'


def _status_chip(status: str, label: str) -> str:
    """Standing/status chip reusing only the site's shared `data-status` and
    `data-case-status` tokens (`site.css`, `paper-design.md`)."""
    wrap = _chip_wrap_class(label)
    if status == "verified":
        attr = ' data-status="confirmed"'
    elif status == "settled":
        attr = ' data-case-status="proved"'
    elif status in ("open_question", "open_conjecture"):
        attr = ' data-case-status="open"'
    elif status in (
        "pending_intake",
        "pending_review",
        "partial",
        "partially_resolved",
        "reported",
        "reported_disproved",
        "unproved",
    ):
        attr = ' data-status="recorded"'
    elif status in ("erroneous", "disproved", "refuted", "proof_flawed"):
        attr = ' data-status="incomplete"'
    else:
        attr = ""
    return f'<span class="site-chip site-asym-chip{wrap}"{attr}>{_esc(label)}</span>'


def _result_links(result_ids: Sequence[str] | None, *, prefix: str = "Results: ") -> str:
    if not result_ids:
        return ""
    links = [f'<a href="result/{_esc(rid.lower())}.html">{_esc(rid)}</a>' for rid in result_ids]
    return prefix + ", ".join(links)


def _inline_result_links(result_ids: Sequence[str] | None, *, limit: int = 4) -> str:
    """Compact linked ``T-NNN`` badges shown beside a table row's ``Notes`` trigger."""
    if not result_ids:
        return ""
    shown = list(result_ids[:limit])
    links = [f'<a href="result/{_esc(rid.lower())}.html">{_esc(rid)}</a>' for rid in shown]
    extra = len(result_ids) - len(shown)
    suffix = f" (+{extra} in notes)" if extra > 0 else ""
    return f'<span class="site-asym-row-links">{", ".join(links)}{suffix}</span>'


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


_SUP_DY = -3.8
_SUB_DY = 2.6
_SVG_SYM_CHARS: frozenset[str] = frozenset("\u0398\u03a9\u2308\u2309")
_SVG_GREEK_CHARS: frozenset[str] = frozenset("\u03b4")
_CLOSING_DELIMS: frozenset[str] = frozenset(")]\u2309")


@dataclass(frozen=True)
class _SvgRun:
    text: str
    italic: bool = False
    script: Literal["normal", "sup", "sub"] = "normal"


def _var(text: str) -> _SvgRun:
    return _SvgRun(text, italic=True)


def _sup(text: str, *, italic: bool = False) -> _SvgRun:
    return _SvgRun(text, italic=italic, script="sup")


def _sub(text: str, *, italic: bool = False) -> _SvgRun:
    return _SvgRun(text, italic=italic, script="sub")


def _pow10(exp: int) -> tuple[str, _SvgRun]:
    label = f"\u2212{-exp}" if exp < 0 else str(exp)
    return ("10", _sup(label))


def _split_svg_glyphs(text: str) -> list[tuple[Literal["plain", "sym", "greek"], str]]:
    """Split text into contiguous runs separating shipped-math symbols and Greek glyphs."""
    if not text:
        return []
    out: list[tuple[Literal["plain", "sym", "greek"], str]] = []
    cur_kind: Literal["plain", "sym", "greek"] | None = None
    start = 0
    for idx, ch in enumerate(text):
        kind: Literal["plain", "sym", "greek"] = (
            "sym" if ch in _SVG_SYM_CHARS else "greek" if ch in _SVG_GREEK_CHARS else "plain"
        )
        if kind != cur_kind:
            if cur_kind is not None:
                out.append((cur_kind, text[start:idx]))
            cur_kind = kind
            start = idx
    if cur_kind is not None:
        out.append((cur_kind, text[start:]))
    return out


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


def _svg_rich_text(
    cls: str,
    x: float,
    y: float,
    runs: Sequence[str | _SvgRun],
    *,
    anchor: str = "start",
) -> str:
    """Emit a pure-SVG ``<text>`` with ``<tspan>`` math runs and exact ``dy`` baseline reset."""
    parts: list[str] = []
    offset = 0.0
    prev_italic = False
    prev_script: Literal["normal", "sup", "sub"] = "normal"

    for item in runs:
        run = item if isinstance(item, _SvgRun) else _SvgRun(item)
        if not run.text:
            continue
        target_offset = (
            _SUP_DY if run.script == "sup" else _SUB_DY if run.script == "sub" else 0.0
        )
        for kind, seg in _split_svg_glyphs(run.text):
            if not seg:
                continue
            classes: list[str] = []
            if kind == "sym":
                classes.append("asym-sym")
            elif kind == "greek":
                classes.append("asym-greek")
            elif run.italic:
                classes.append("asym-var")
            if run.script == "sup":
                classes.append("asym-sup")
            elif run.script == "sub":
                classes.append("asym-sub")

            seg_italic = kind == "greek" or (kind == "plain" and run.italic)
            needs_dx = prev_italic and (
                (not seg_italic and seg[0] in _CLOSING_DELIMS)
                or (run.script == "sup" and prev_script != "sup")
            )
            step = target_offset - offset
            offset = target_offset

            attrs: list[str] = []
            if classes:
                attrs.append(f'class="{" ".join(classes)}"')
            if needs_dx:
                attrs.append('dx="0.5"')
            if abs(step) > 1e-9:
                attrs.append(f'dy="{step:.1f}"')

            escaped = _esc(seg)
            if attrs:
                parts.append(f"<tspan {' '.join(attrs)}>{escaped}</tspan>")
            else:
                parts.append(escaped)

            prev_italic = seg_italic
            prev_script = run.script

    extra = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'  <text class="{cls}" x="{x:.1f}" y="{y:.1f}"{extra}>{"".join(parts)}</text>'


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
        '<div class="site-asym-scroll">'
        f'<svg class="site-asym-svg" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{_esc(aria)}">\n'
        f"{inner}\n"
        "</svg></div>\n"
        f"<figcaption>{caption}</figcaption>\n"
        "</figure>"
    )


# ---------------------------------------------------------------------------
# Live metrics computed directly from packing/frontier/n-*.md (exact Decimal)
# ---------------------------------------------------------------------------


def compute_cstar_staircase(cases: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Compute proved c*(k) lower bounds and best-packing upper bounds for k = 2..max_k.

    Uses exact ``Decimal`` comparisons against integer ``k`` (no float tolerance or
    binary64 rounding) and scans every deficit ``c`` in ``1 .. 2*k - 1`` so monotone
    lower bounds (such as ``s(190) = 14`` proving ``c*(14) >= 6``) are never masked by
    un-propagated intermediate deficits.
    """
    by_n = {int(c["n"]): c for c in cases}
    if not by_n:
        return []
    max_k = math.isqrt(max(by_n))
    rows: list[dict[str, Any]] = []
    for k in range(2, max_k + 1):
        k2 = k * k
        k_dec = Decimal(k)
        proved_c = 0
        for c in range(1, 2 * k):
            case = by_n.get(k2 - c)
            if not case:
                continue
            vl = _decimal_val(case.get("verified_lower_bound"))
            if vl is not None and vl >= k_dec:
                proved_c = c
        # s((k - 1)^2) = k - 1 < k holds unconditionally, so c*(k) <= 2k - 2 always.
        # Keep the verified-only ceiling (decides exactness) separate from the combined
        # best-known (reported + verified) packing ceiling so a reported-only witness
        # never falsely promotes an open case to verified exactness (think-4fqk).
        verified_upper_c = 2 * k - 2
        verified_boundary_n = (k - 1) ** 2
        for c in range(1, 2 * k):
            case = by_n.get(k2 - c)
            if not case:
                continue
            vu = _decimal_val(case.get("verified_upper_bound"))
            if vu is not None and vu < k_dec:
                verified_upper_c = c - 1
                verified_boundary_n = k2 - c
                break
        upper_c = 2 * k - 2
        for c in range(1, 2 * k):
            case = by_n.get(k2 - c)
            if not case:
                continue
            ru = _decimal_val(case.get("reported_upper_bound"))
            vu = _decimal_val(case.get("verified_upper_bound"))
            vals = [v for v in (ru, vu) if v is not None]
            best_u = min(vals) if vals else None
            if best_u is not None and best_u < k_dec:
                upper_c = c - 1
                break
        boundary_n = k2 - upper_c - 1
        rows.append(
            {
                "k": k,
                "proved_ge": proved_c,
                "verified_le": verified_upper_c,
                "packing_le": upper_c,
                "exact": proved_c == verified_upper_c,
                "boundary_n": boundary_n,
                "verified_boundary_n": verified_boundary_n,
                "boundary_in_corpus": boundary_n in by_n,
            }
        )
    return rows


def _is_exact_integer(val: Decimal) -> bool:
    return val == val.to_integral_value()


def compute_first_open_plateau(cases: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Find smallest n where s(n) = s(n + 1) not in Z is not ruled out by verified bounds.

    Decouples the verified exclusion check (strictly using ``verified_upper_bound`` as a
    ceiling on ``s(n)`` and ``verified_lower_bound`` as a floor on ``s(n + 1)``, without
    ever equating an integer ceiling with ``s(n) in Z`` or falling back to unverified
    records) from the record-table tie scan (which uses the sharpest known upper bound).
    """
    by_n = {int(c["n"]): c for c in cases}
    if not by_n:
        return {"first_open_n": None, "record_candidates": [], "corpus_max_n": 0}
    max_n = max(by_n)
    first_open: int | None = None
    record_candidates: list[int] = []
    tie_tol = Decimal("1e-9")
    for n in range(2, max_n):
        c_n = by_n.get(n)
        c_next = by_n.get(n + 1)

        if first_open is None:
            vu_n = _decimal_val(c_n.get("verified_upper_bound")) if c_n else None
            vl_next = _decimal_val(c_next.get("verified_lower_bound")) if c_next else None
            ruled_out = (
                vu_n is not None
                and vl_next is not None
                and (vu_n < vl_next or (vu_n == vl_next and _is_exact_integer(vu_n)))
            )
            if not ruled_out:
                first_open = n

        if c_n and c_next:
            vals_n = [
                v
                for v in (
                    _decimal_val(c_n.get("reported_upper_bound")),
                    _decimal_val(c_n.get("verified_upper_bound")),
                )
                if v is not None
            ]
            vals_next = [
                v
                for v in (
                    _decimal_val(c_next.get("reported_upper_bound")),
                    _decimal_val(c_next.get("verified_upper_bound")),
                )
                if v is not None
            ]
            if vals_n and vals_next:
                best_n = min(vals_n)
                best_next = min(vals_next)
                if not _is_exact_integer(best_n) and abs(best_n - best_next) < tie_tol:
                    record_candidates.append(n)
    return {
        "first_open_n": first_open,
        "record_candidates": record_candidates,
        "corpus_max_n": max_n,
    }


def compute_n2_live_bracket(cases: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Compute live verified lower bound on ``n_2 = min{k : s(k^2 + 1) <= k + 1/2}``.

    By G-007 (Kearney--Shiu 2002 Lemma 1), ``delta_k = s(k^2 + 1) - k`` is non-increasing
    in ``k``, so any single verified lower bound ``s(k^2 + 1) > k + 1/2`` implies
    ``s(j^2 + 1) > j + 1/2`` for every ``1 <= j <= k`` and hence ``n_2 >= k + 1``.
    """
    by_n = {int(c["n"]): c for c in cases}
    if not by_n:
        return {"verified_ge": 1, "first_atlas_le": None, "max_k_checked": 0}
    max_n = max(by_n)
    max_k = 0
    verified_ge = 1
    first_atlas_le: int | None = None
    half = Decimal("0.5")
    k = 1
    while k * k + 1 <= max_n:
        max_k = k
        case = by_n.get(k * k + 1)
        if case:
            vl = _decimal_val(case.get("verified_lower_bound"))
            if vl is not None and vl > Decimal(k) + half:
                verified_ge = max(verified_ge, k + 1)
            u_vals = [
                v
                for v in (
                    _decimal_val(case.get("reported_upper_bound")),
                    _decimal_val(case.get("verified_upper_bound")),
                )
                if v is not None
            ]
            if first_atlas_le is None and u_vals and min(u_vals) <= Decimal(k) + half:
                first_atlas_le = k
        k += 1
    return {
        "verified_ge": verified_ge,
        "first_atlas_le": first_atlas_le,
        "max_k_checked": max_k,
    }


def compute_v4_c4_gap(
    asym: Mapping[str, Any] | None,
    gen: Mapping[str, Any] | None,
    results_by_id: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, int]:
    """Count 2025-2026 square-packing wave entries across mutually exclusive derived buckets."""
    lookup = _results_by_id() if results_by_id is None else results_by_id
    total = 0
    v4_c4 = 0
    v3_c3 = 0
    v3_c2 = 0
    v3_c1_analytic = 0
    v3_c0 = 0
    replay_pending = 0
    reviewed_unregistered = 0
    non_rung_proven = 0
    unrated = 0
    rows: list[Mapping[str, Any]] = []
    if asym:
        for section in (
            "upper_bounds",
            "lower_bounds",
            "deficiency_upper_bounds",
            "above_integer_bounds",
            "related_results",
            "fixed_deficit_families",
        ):
            rows.extend(canonical_asymptotic_rows(asym, section))
    if gen:
        rows.extend(
            row
            for row in (gen.get("theorems") or [])
            if isinstance(row, Mapping) and row.get("status") != "adjacent"
        )
    for row in rows:
        year = row.get("year")
        is_wave = (isinstance(year, int) and year >= 2025) or (
            year is None and int(row.get("deficit", 0)) >= 4
        )
        if not is_wave:
            continue
        total += 1
        derived = derive_row_rungs(row, lookup)
        if derived is not None:
            v = derived["V"]
            c = derived["C"]
            if v >= 4 and c >= 4:
                v4_c4 += 1
            elif v >= 3 and c >= 3:
                v3_c3 += 1
            elif v >= 3 and c == 2:
                v3_c2 += 1
            elif v >= 3 and c == 1:
                v3_c1_analytic += 1
            elif v >= 3 and c == 0:
                v3_c0 += 1
            else:
                replay_pending += 1
        elif row.get("evidence_class") == "review_audited":
            reviewed_unregistered += 1
        elif row.get("evidence_class") in ("elementary", "analytic", "literature"):
            non_rung_proven += 1
        else:
            unrated += 1
    return {
        "total": total,
        "v4_c4": v4_c4,
        "v3_c3": v3_c3,
        "v3_c2": v3_c2,
        "v3_c1_analytic": v3_c1_analytic,
        "v3_c0": v3_c0,
        "replay_pending": replay_pending,
        "reviewed_unregistered": reviewed_unregistered,
        "non_rung_proven": non_rung_proven,
        "unrated": unrated,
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
    """Figure 1: Multi-k Phase Diagram across x in [k, k + 3] linking Regimes 1, 2, and 3."""
    x0, x1 = 76.0, 712.0
    y0, y1 = 248.0, 36.0

    def sx(t: float) -> float:
        return x0 + (t / 3.0) * (x1 - x0)

    def sy(val: float) -> float:
        return y0 - val * (y0 - y1)

    # Schematic evolution across three consecutive cycles [k, k+1], [k+1, k+2], [k+2, k+3]:
    # Regime 3 grid shelves narrow; Regime 1 interior peaks rise fastest (k^{3/5});
    # Regime 2 left-limit cliffs rise more gently (k^{3/8}) and reset to 0 at every integer.
    deltas = (0.16, 0.11, 0.07)
    shelf_heights = (0.15, 0.13, 0.11)
    peaks = (0.56, 0.73, 0.89)
    jumps = (0.28, 0.35, 0.41)

    def _arch_val(idx: int, u: float) -> float:
        d = deltas[idx]
        sh = shelf_heights[idx]
        pk = peaks[idx]
        jp = jumps[idx]
        if u <= d:
            return sh * (u / d)
        if u <= 0.5:
            s = (u - d) / (0.5 - d)
            return sh + (pk - sh) * (math.sin(0.5 * math.pi * s) ** 0.85)
        s = (u - 0.5) / 0.5
        return jp + (pk - jp) * (0.5 * (1.0 + math.cos(math.pi * s)))

    elems: list[str] = []

    # Subtle shaded zones for Regime 3 (narrowing shelves) and Regime 2 (left-limit cliffs).
    for idx in range(3):
        shelf_x0 = sx(float(idx))
        shelf_x1 = sx(idx + deltas[idx])
        cstar_x0 = sx(idx + 0.89)
        cstar_x1 = sx(float(idx + 1))
        elems.append(_svg_rect("asym-zone-s", shelf_x0, y1, shelf_x1 - shelf_x0, y0 - y1))
        elems.append(_svg_rect("asym-zone-cstar", cstar_x0, y1, cstar_x1 - cstar_x0, y0 - y1))

    # Half-integer vertical guides and integer axes.
    for idx in range(3):
        hx = sx(idx + 0.5)
        elems.append(_svg_line("asym-grid", hx, y1, hx, y0, dash="4 4"))
    elems.extend(
        [
            _svg_line("asym-axis", x0, y0, x1, y0),
            _svg_line("asym-axis", x0, y1, x0, y0),
        ]
    )

    # Dashed growth envelopes: Regime 1 peaks (scarlet) and Regime 2 left-limit cliffs (green).
    peak_env_d = "M " + " L ".join(
        f"{sx(idx + 0.5):.1f},{sy(peaks[idx]):.1f}" for idx in range(3)
    )
    jump_env_d = "M " + " L ".join(
        f"{sx(float(idx + 1)):.1f},{sy(jumps[idx]):.1f}" for idx in range(3)
    )
    elems.append(_svg_path("asym-curve-lower", peak_env_d, dash="5 4"))
    elems.append(_svg_path("asym-curve-upper", jump_env_d, dash="5 4"))

    # Three consecutive waste arches, vertical left-limit jumps, markers, and shrinking braces.
    for idx in range(3):
        arch_pts = [
            f"{sx(idx + step / 40):.1f},{sy(_arch_val(idx, step / 40)):.1f}"
            for step in range(41)
        ]
        elems.append(_svg_path("asym-curve-accent", "M " + " L ".join(arch_pts)))
        jx = sx(float(idx + 1))
        jy = sy(jumps[idx])
        elems.append(_svg_line("asym-jump", jx, jy, jx, y0))
        elems.append(_svg_circle("asym-dot-open", jx, jy, 4.0))
        elems.append(_svg_circle("asym-dot-lower", sx(idx + 0.5), sy(peaks[idx]), 4.2))
        elems.append(
            _svg_line("asym-brace", sx(float(idx)), y0 + 10.0, sx(idx + deltas[idx]), y0 + 10.0)
        )

    elems.extend(_svg_circle("asym-dot-accent", sx(float(idx)), y0, 4.2) for idx in range(4))

    # Leader targets on the three regimes.
    r1_tx, r1_ty = sx(1.0), (sy(peaks[0]) + sy(peaks[1])) / 2.0
    r2_tx = 640.0
    r2_frac = (r2_tx - sx(2.0)) / (sx(3.0) - sx(2.0))
    r2_ty = sy(jumps[1] + r2_frac * (jumps[2] - jumps[1]))
    r3_tx, r3_ty = sx(deltas[0]), sy(shelf_heights[0])

    elems.extend(
        [
            # Axis labels and consecutive integer ticks k, k + 1/2, k + 1, k + 2, k + 3.
            _svg_rich_text(
                "asym-label", sx(0.0), y0 + 28, (_var("x"), " = ", _var("k")), anchor="middle"
            ),
            _svg_rich_text(
                "asym-label-muted",
                sx(0.5),
                y0 + 28,
                (_var("k"), " + 1/2"),
                anchor="middle",
            ),
            _svg_rich_text(
                "asym-label", sx(1.0), y0 + 28, (_var("k"), " + 1"), anchor="middle"
            ),
            _svg_rich_text(
                "asym-label", sx(2.0), y0 + 28, (_var("k"), " + 2"), anchor="middle"
            ),
            _svg_rich_text(
                "asym-label", sx(3.0), y0 + 28, (_var("k"), " + 3"), anchor="middle"
            ),
            _svg_text("asym-label-muted", x0 - 12, y0 + 4, "0", anchor="end"),
            _svg_rich_text(
                "asym-label-muted",
                x0 - 12,
                y1 + 6,
                (_var("W"), "(", _var("x"), ")"),
                anchor="end",
            ),
            _svg_rich_text(
                "asym-label-muted",
                (x0 + x1) / 2,
                y0 + 48,
                (
                    "Side length ",
                    _var("x"),
                    " across three consecutive integer cycles (schematic)",
                ),
                anchor="middle",
            ),
            # Regime 1 callout pointing to the rising scarlet peak envelope.
            _svg_line("asym-leader-lower", 240.0, 77.0, r1_tx, r1_ty),
            _svg_circle("asym-dot-lower", r1_tx, r1_ty, 2.6),
            _svg_rich_text(
                "asym-annot-lower",
                90.0,
                56.0,
                (
                    "Regime 1: ",
                    _var("W"),
                    "(",
                    _var("k"),
                    " + 1/2) = \u0398(",
                    _var("k"),
                    _sup("3/5"),
                    ")",
                ),
            ),
            _svg_text("asym-annot-muted", 90.0, 71.0, "Half-integer samples rise fastest"),
            # Regime 3 callout pointing to the narrowing teal grid shelf.
            _svg_line("asym-leader-accent", 128.0, 214.0, r3_tx, r3_ty),
            _svg_circle("asym-dot-accent", r3_tx, r3_ty, 2.6),
            _svg_rich_text(
                "asym-annot-s",
                132.0,
                217.0,
                (
                    "Regime 3: ",
                    _var("s"),
                    "(",
                    _var("k"),
                    _sup("2"),
                    " + 1) \u2212 ",
                    _var("k"),
                ),
            ),
            _svg_rich_text(
                "asym-annot-muted",
                132.0,
                232.0,
                (
                    "Shelf [",
                    _var("k"),
                    ", ",
                    _var("k"),
                    " + \u03b4",
                    _sub("k", italic=True),
                    ") narrows",
                ),
            ),
            # Regime 2 callout pointing to the gentler rising green left-limit envelope.
            _svg_line("asym-leader-upper", r2_tx, 198.0, r2_tx, r2_ty),
            _svg_circle("asym-dot-upper", r2_tx, r2_ty, 2.6),
            _svg_rich_text(
                "asym-annot-upper",
                704.0,
                212.0,
                ("Regime 2: ", _var("c"), _sup("*"), "(", _var("k"), " + 1) + 1"),
                anchor="end",
            ),
            _svg_rich_text(
                "asym-annot-muted",
                704.0,
                227.0,
                (
                    "= \u0398(",
                    _var("k"),
                    _sup("3/8"),
                    ") as ",
                    _var("x"),
                    " \u2192 (",
                    _var("k"),
                    " + 1)",
                    _sup("\u2212"),
                ),
                anchor="end",
            ),
        ]
    )
    caption = (
        f"<strong>Figure 1 \u2014 Schematic phase diagram across three consecutive "
        f"integer cycles {_math('x \\in [k, k+3]')} "
        f"({_math('k \\to k+1 \\to k+2 \\to k+3')}).</strong> "
        f"The smooth arches are schematic: the true {_math('W(x)')} rises between "
        "packing thresholds and drops by a whole number at each one, and the arches do not "
        "say where in a cycle it peaks. Waste resets to zero at every "
        f"integer, exposing three distinct asymptotic regimes as {_math('k')} grows: "
        f"the just-above-integer grid shelf {_math('[k, k + \\delta_k)')} "
        f"({_math('\\delta_k = s(k^2 + 1) - k')}, <strong>Regime 3</strong>, teal) "
        "narrows; half-integer samples attaining the worst-case order "
        f"{_math('W(k + 1/2) = \\Theta(k^{3/5})')} (which holds at every fixed "
        f"{_math('k + r')} with {_math('0 < r < 1')}, constants depending on "
        f"{_math('r')}; <strong>Regime 1</strong>, dashed scarlet envelope) rise "
        "fastest; and left-limit cliffs "
        f"{_math('\\lim_{x \\to (k+1)^-} W(x) = c^*(k+1) + 1 = \\Theta(k^{3/8})')} "
        "(<strong>Regime 2</strong>, dashed green envelope) rise more gently."
    )
    return _figure(
        "fig-one-cycle",
        760,
        310,
        (
            "Three-cycle schematic phase diagram across [k, k+3] showing Regime 1 "
            "half-integer samples attaining the worst-case order, Regime 2 left-limit "
            "cliffs, and narrowing Regime 3 grid shelves"
        ),
        elems=elems,
        caption=caption,
    )


def w_exponent_squeeze_svg(asym: Mapping[str, Any]) -> str:
    """Figure 2: Two-Panel Broken-Axis W(x) Exponent Squeeze (1975-2024 + Jul 2025-Dec 2026)."""
    lx0, lx1 = 90.0, 430.0
    rx0, rx1 = 454.0, 726.0
    y0, y1 = 276.0, 42.0
    y_min, y_max = 0.48, 0.66
    yr_min, yr_max = 1974.0, 2024.5

    def sx_l(yr: float) -> float:
        return lx0 + (yr - yr_min) / (yr_max - yr_min) * (lx1 - lx0)

    def sx_r(month_idx: float) -> float:
        return rx0 + (month_idx + 0.5) / 18.0 * (rx1 - rx0)

    def sy(exp: float) -> float:
        return y0 - (exp - y_min) / (y_max - y_min) * (y0 - y1)

    def _month_index(ym: tuple[int, int]) -> float:
        return float((ym[0] - 2025) * 12 + (ym[1] - 7))

    def _dedup_pts(pts: list[str]) -> list[str]:
        out: list[str] = []
        for pt in pts:
            if not out or out[-1] != pt:
                out.append(pt)
        return out

    # Split YAML upper bounds into classical (left panel) and 2025-2026 monthly (right panel).
    # Post-2024 constant refinements omitted from _MONTHLY_PLOT_DATES do not fall into the
    # 1975-2024 classical panel (exponent already closed at 3/5 in Nov 2026).
    left_up: list[tuple[str, float, float, bool]] = []
    right_up: list[tuple[str, float, float, bool]] = []
    for row in canonical_asymptotic_rows(asym, "upper_bounds"):
        rid = str(row["id"])
        exp = float(row["exponent"])
        erroneous = row.get("status") == "erroneous" or row.get("standing") == "erroneous"
        if rid in _MONTHLY_PLOT_DATES:
            right_up.append((rid, _month_index(_MONTHLY_PLOT_DATES[rid]), exp, erroneous))
            continue
        raw_yr = row.get("year")
        if raw_yr is not None:
            yr = float(raw_yr)
        elif rid in _UNDATED_PLOT_YEARS:
            yr = _UNDATED_PLOT_YEARS[rid]
        else:
            continue
        if yr >= 2025.0:
            continue
        left_up.append((rid, yr, exp, erroneous))

    # Separate YAML lower bounds (actor == "W") into classical and monthly zoom panels.
    left_low: list[tuple[str, float, float]] = []
    right_low: list[tuple[str, float, float]] = []
    for row in canonical_asymptotic_rows(asym, "lower_bounds"):
        if row.get("actor") != "W":
            continue
        rid = str(row["id"])
        raw_exp = row.get("exponent")
        if not isinstance(raw_exp, (int, float)):
            continue
        exp = float(raw_exp)
        if rid in _MONTHLY_PLOT_DATES:
            right_low.append((rid, _month_index(_MONTHLY_PLOT_DATES[rid]), exp))
            continue
        raw_yr = row.get("year")
        if raw_yr is not None:
            yr = float(raw_yr)
            if yr >= 2025.0:
                continue
            left_low.append((rid, yr, exp))

    # Left panel running-minimum upper envelope extending to break edge lx1.
    valid_left_up = sorted(
        ((yr, exp) for _, yr, exp, err in left_up if not err),
        key=lambda item: (item[0], -item[1]),
    )
    up_left_pts: list[str] = []
    best_up: float | None = None
    for yr, exp in valid_left_up:
        if best_up is None:
            best_up = exp
            up_left_pts.append(f"{sx_l(yr):.1f},{sy(best_up):.1f}")
        else:
            new_best = min(best_up, exp)
            up_left_pts.append(f"{sx_l(yr):.1f},{sy(best_up):.1f}")
            if new_best < best_up:
                best_up = new_best
                up_left_pts.append(f"{sx_l(yr):.1f},{sy(best_up):.1f}")
    assert best_up is not None
    standing_up = best_up
    up_left_pts.append(f"{lx1:.1f},{sy(standing_up):.1f}")

    # Left panel running-maximum lower envelope extending to break edge lx1.
    left_low.sort(key=lambda item: (item[1], item[2]))
    low_left_pts: list[str] = []
    best_low: float | None = None
    for _, yr, exp in left_low:
        if best_low is None:
            best_low = exp
            low_left_pts.append(f"{sx_l(yr):.1f},{sy(best_low):.1f}")
        else:
            new_best = max(best_low, exp)
            low_left_pts.append(f"{sx_l(yr):.1f},{sy(best_low):.1f}")
            if new_best > best_low:
                best_low = new_best
                low_left_pts.append(f"{sx_l(yr):.1f},{sy(best_low):.1f}")
    assert best_low is not None
    standing_low = best_low
    low_left_pts.append(f"{lx1:.1f},{sy(standing_low):.1f}")

    # Right monthly panel step curves continuing from standing bounds across the break.
    right_low.sort(key=lambda item: (item[1], item[2]))
    squeeze_m = max(
        [m for _, m, _, err in right_up if not err] + [m for _, m, _ in right_low],
        default=16.0,
    )
    up_right_pts: list[str] = [f"{rx0:.1f},{sy(standing_up):.1f}"]
    cur_up = standing_up
    for _, m_idx, exp, err in sorted(right_up, key=lambda item: (item[1], -item[2])):
        if err:
            continue
        new_up = min(cur_up, exp)
        up_right_pts.append(f"{sx_r(m_idx):.1f},{sy(cur_up):.1f}")
        if new_up < cur_up:
            cur_up = new_up
            up_right_pts.append(f"{sx_r(m_idx):.1f},{sy(cur_up):.1f}")
    up_right_pts.append(f"{sx_r(squeeze_m):.1f},{sy(cur_up):.1f}")

    low_right_pts: list[str] = [f"{rx0:.1f},{sy(standing_low):.1f}"]
    cur_low = standing_low
    for _, m_idx, exp in right_low:
        new_low = max(cur_low, exp)
        low_right_pts.append(f"{sx_r(m_idx):.1f},{sy(cur_low):.1f}")
        if new_low > cur_low:
            cur_low = new_low
            low_right_pts.append(f"{sx_r(m_idx):.1f},{sy(cur_low):.1f}")

    elems: list[str] = [
        _svg_text(
            "asym-label-muted",
            (lx0 + lx1) / 2,
            24.0,
            "1975\u20132024 (classical)",
            anchor="middle",
        ),
        _svg_text(
            "asym-label-muted",
            (rx0 + rx1) / 2,
            24.0,
            "Jul 2025 \u2013 Dec 2026 (monthly)",
            anchor="middle",
        ),
    ]

    # Horizontal grid lines across both panels, interrupted cleanly at the axis break.
    for exp_tick, lbl, label_dy in (
        (0.50, "1/2 = 0.500", 0.0),
        (5 / 9, "5/9 \u2248 0.556", 0.0),
        (0.60, "3/5 = 0.600", 0.0),
        (0.625, "5/8 = 0.625", 3.0),
        (7 / 11, "7/11 \u2248 0.636", -3.0),
    ):
        yy = sy(exp_tick)
        elems.append(_svg_line("asym-grid", lx0, yy, lx1, yy))
        elems.append(_svg_line("asym-grid", rx0, yy, rx1, yy))
        elems.append(
            _svg_text("asym-label-muted", lx0 - 8, yy + 4 + label_dy, lbl, anchor="end")
        )

    # Panel axes and diagonal axis-break slashes (//).
    elems.extend(
        [
            _svg_line("asym-axis", lx0, y0, lx1, y0),
            _svg_line("asym-axis", lx0, y1, lx0, y0),
            _svg_line("asym-axis", rx0, y0, rx1, y0),
            _svg_line("asym-axis", 438.0, y0 + 5.0, 444.0, y0 - 5.0),
            _svg_line("asym-axis", 444.0, y0 + 5.0, 450.0, y0 - 5.0),
        ]
    )

    # Left panel ticks: minor every 5 years + 2024; labeled majors at 1975, 1985..2015, 2024.
    major_years = {1975, 1985, 1995, 2005, 2015, 2024}
    for yr in (1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024):
        xx = sx_l(float(yr))
        tick_h = 6.5 if yr in major_years else 3.5
        elems.append(_svg_line("asym-tick", xx, y0, xx, y0 + tick_h))
        if yr in major_years:
            elems.append(_svg_text("asym-label", xx, y0 + 21, str(yr), anchor="middle"))

    # Right panel ticks: all 18 months (Jul 2025..Dec 2026) with taller labeled/Jan ticks.
    labeled_months: dict[int, str] = {
        1: "Aug '25",
        4: "Nov '25",
        7: "Feb '26",
        10: "May '26",
        13: "Aug '26",
        16: "Nov '26",
    }
    for m in range(18):
        xx = sx_r(float(m))
        tick_h = 6.5 if (m in labeled_months or m == 6) else 3.5
        elems.append(_svg_line("asym-tick", xx, y0, xx, y0 + tick_h))
        if m in labeled_months:
            elems.append(
                _svg_text("asym-label", xx, y0 + 21, labeled_months[m], anchor="middle")
            )

    # Step curves across both panels plus dotted standing-bound bridges across the break.
    elems.extend(
        [
            _svg_path("asym-curve-upper", "M " + " L ".join(_dedup_pts(up_left_pts))),
            _svg_path("asym-curve-lower", "M " + " L ".join(_dedup_pts(low_left_pts))),
            _svg_line(
                "asym-curve-upper", lx1, sy(standing_up), rx0, sy(standing_up), dash="3 3"
            ),
            _svg_line(
                "asym-curve-lower", lx1, sy(standing_low), rx0, sy(standing_low), dash="3 3"
            ),
            _svg_path("asym-curve-upper", "M " + " L ".join(_dedup_pts(up_right_pts))),
            _svg_path("asym-curve-lower", "M " + " L ".join(_dedup_pts(low_right_pts))),
        ]
    )

    # Plot markers from YAML rows in both panels.
    coords: dict[str, tuple[float, float]] = {}
    for rid, yr, exp, err in left_up:
        xx, yy = sx_l(yr), sy(exp)
        coords[rid] = (xx, yy)
        if err:
            elems.append(_svg_circle("asym-dot-err", xx, yy, 5.5))
        else:
            elems.append(_svg_circle("asym-dot-upper", xx, yy, 4.5))
    for rid, yr, exp in left_low:
        xx, yy = sx_l(yr), sy(exp)
        coords[rid] = (xx, yy)
        elems.append(_svg_circle("asym-dot-lower", xx, yy, 4.8))
    for rid, m_idx, exp, err in right_up:
        xx, yy = sx_r(m_idx), sy(exp)
        coords[rid] = (xx, yy)
        elems.append(_svg_circle("asym-dot-err" if err else "asym-dot-upper", xx, yy, 4.5))
    for rid, m_idx, exp in right_low:
        xx, yy = sx_r(m_idx), sy(exp)
        coords[rid] = (xx, yy)
        elems.append(_svg_circle("asym-dot-lower", xx, yy, 4.8))

    # Leader-linked milestone annotations verified for zero overlaps and zero curve hits.
    eg_x, eg_y = coords["A-001"]
    mont_x, mont_y = coords["A-002"]
    cg09_x, cg09_y = coords["A-003"]
    wdl_x, wdl_y = coords["A-004"]
    cg20_x, cg20_y = coords["A-005"]
    bui_x, bui_y = coords["A-006"]
    mcc_x, mcc_y = coords["A-007"]
    rv_x, rv_y = coords["A-008"]
    kar_x, kar_y = coords["A-013"]
    bian_x, bian_y = coords["A-015"]

    elems.extend(
        [
            # Left classical panel annotations.
            _svg_line("asym-leader-upper", 100.0, 60.0, eg_x, eg_y),
            _svg_text("asym-annot-upper", eg_x, 56.0, "Erd\u0151s\u2013Graham (7/11)"),
            _svg_line("asym-leader", 118.0, 95.0, mont_x, mont_y),
            _svg_text("asym-annot-muted", 118.0, 108.0, "Montgomery (\u2264 1978)"),
            _svg_text("asym-annot-lower", rv_x + 9.0, rv_y - 14.0, "Roth\u2013Vaughan (1/2)"),
            _svg_line("asym-leader-upper", cg09_x, 105.0, cg09_x, cg09_y),
            _svg_text("asym-annot-upper", 338.0, 118.0, "Chung\u2013Graham 2009", anchor="end"),
            _svg_line("asym-leader-upper", wdl_x, 60.0, wdl_x, wdl_y),
            _svg_text(
                "asym-annot-upper",
                428.0,
                56.0,
                "Wang\u2013Dong\u2013Li (5/8, explicit)",
                anchor="end",
            ),
            _svg_line("asym-leader", cg20_x, 139.0, cg20_x, cg20_y + 5.5),
            _svg_text(
                "asym-annot-err",
                424.0,
                152.0,
                "Chung\u2013Graham 2020 (erroneous)",
                anchor="end",
            ),
            # Right monthly zoom panel annotations.
            _svg_line("asym-leader-upper", bui_x, 141.0, bui_x, bui_y),
            _svg_text("asym-annot-upper", 472.0, 154.0, "Bui (Aug '25, 3/5)"),
            _svg_line("asym-leader-upper", mcc_x, 72.0, mcc_x, mcc_y),
            _svg_text(
                "asym-annot-upper",
                mcc_x,
                68.0,
                "McClenagan (Feb '26, 3/5)",
                anchor="middle",
            ),
            _svg_line("asym-leader-lower", kar_x, 100.0, kar_x, kar_y),
            _svg_text(
                "asym-annot-lower",
                718.0,
                96.0,
                "Karaku\u015f (Nov '26, 3/5)",
                anchor="end",
            ),
            _svg_line("asym-leader-lower", 690.0, 190.0, bian_x, bian_y),
            _svg_text(
                "asym-annot-lower",
                688.0,
                196.0,
                "Bian (Nov '26, 5/9)",
                anchor="end",
            ),
        ]
    )

    caption = (
        f"<strong>Figure 2 \u2014 51-year exponent squeeze on "
        f"{_math('W(k + 1/2)')} (1975\u20132026), two-panel timeline.</strong> "
        "Left panel (1975\u20132024): classical upper bounds (green) descend from "
        f"Erd\u0151s\u2013Graham ({_math('7/11')}) through Montgomery\u2019s unpublished "
        f"{_math('(3-\\sqrt{3})/2 + \\varepsilon')} ({_math('\\le 1978')}) and "
        f"Chung\u2013Graham 2009 to Wang\u2013Dong\u2013Li\u2019s explicit {_math('5/8')} "
        "(hollow marker: Chung\u2013Graham 2020 "
        f"{_math('W_5')} flaw), while Roth\u2013Vaughan\u2019s {_math('1/2')} lower bound "
        "(scarlet) stands unchanged. Dotted bridges carry standing bounds "
        f"({_math('5/8')} and {_math('1/2')}) across the axis break into the monthly zoom "
        "panel (Jul 2025\u2013Dec 2026, plotted by public arXiv/release date): Bui "
        "(Aug 2025) and McClenagan (Feb 2026 arXiv preprint from his 2024 thesis) reach "
        f"{_math('3/5')} from above, then Bian ({_math('5/9')}) and Karaku\u015f "
        f"(Lean-verified {_math('3/5')}, both Nov 2026) close the exponent squeeze. "
        "December 2026 independent mathematical and static Lean reviews add "
        f"Karaku\u015f\u2019s sharp leading constant "
        f"({_math('A = 10/3^{3/5} \\approx 5.1728')}, "
        '<a href="#A-047">A-047</a>) and explicit upper bound '
        f"{_math('1800 L^{3/5}')} ({_math('L \\ge 2000^5')}, "
        '<a href="#A-048">A-048</a>) alongside Li\u2019s explicit lower and upper bounds '
        '(<a href="#A-052">A-052</a>, <a href="#A-053">A-053</a>) at the already-closed '
        "exponent 3/5; local Lean builds for those December proofs and V4/C4 oversight "
        "remain open."
    )
    return _figure(
        "fig-w-squeeze",
        760,
        320,
        (
            "Two-panel broken-axis history of upper and lower exponents for W(x): "
            "classical 1975-2024 panel and monthly Jul 2025-Dec 2026 zoom panel meeting at 3/5"
        ),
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
    34: 31,
    35: 32,
    36: 32,
    38: 34,
    39: 35,
}


def exponent_label(exp: float) -> str:
    """A rational exponent as its fraction (``5/8``), any other to four decimals.

    The register holds five decimals, so a fraction counts only when it rounds to them."""
    near = Fraction(exp).limit_denominator(12)
    label = str(near) if abs(float(near) - exp) < 5e-6 else f"{exp:.4f}"
    return label.replace("-", "\u2212")


def tex_int(n: int) -> str:
    """An integer with TeX thousands separators."""
    return f"{n:,}".replace(",", "{,}")


def _ceil_sqrt(n: int) -> int:
    root = math.isqrt(n)
    return root if root * root == n else root + 1


def _icbrt(n: int) -> int:
    """Exact integer floor cube root floor(n^(1/3)) for n >= 0."""
    if n < 0:
        raise ValueError(f"_icbrt requires n >= 0, got {n}")
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 2) // 3)
    while True:
        nxt = (2 * x + n // (x * x)) // 3
        if nxt >= x:
            break
        x = nxt
    while (x + 1) ** 3 <= n:
        x += 1
    while x**3 > n:
        x -= 1
    return x


def ryu_a011_cstar(k: int) -> int:
    """Exact integer projection of Ryu A-011 strict lower bound ``k^2 - M(k) > f(k)``.

    Because ``k^2 - M(k)`` is an integer, ``k^2 - M(k) > f(k)`` is equivalent to
    ``c*(k) = k^2 - M(k) - 1 >= floor(f(k))``.
    """
    if k < 10**8:
        raise ValueError(f"ryu_a011_cstar requires k >= 10**8, got {k}")
    if k <= 25 * 10**14:
        return math.isqrt(k) // 10_000
    if k < 35 * 10**16:
        return math.isqrt(49 * k) // 100_000
    if k < 10**21:
        return _icbrt(216 * k) // 100
    if k < 10**24:
        return _icbrt(k) // 16
    return _icbrt((6285**3) * k) // 100_000


def ryu_a010_cstar(k: int) -> int:
    """Exact integer projection of Ryu A-010 ``k^2 - M(k) >= 0.1 k^(1/4)`` (k >= 4.62e12)."""
    if k < 462 * 10**10:
        raise ValueError(f"ryu_a010_cstar requires k >= 462 * 10**10, got {k}")
    t = (k + 9_999) // 10_000
    r = math.isqrt(math.isqrt(t))
    ceil_val = r if r**4 == t else r + 1
    return ceil_val - 1


def daniel_layers(k: int) -> int:
    """Evan Daniel's c*(k) <= 4 ceil(sqrt(2k - 7)) - 1 for k >= 7."""
    if k < 7:
        raise ValueError(f"daniel_layers requires k >= 7, got {k}")
    return 4 * _ceil_sqrt(2 * k - 7) - 1


def fang_theorem_a(k: int) -> int:
    """Kevin Fang's Theorem A, c*(k) <= ceil(sqrt(32k)), for k >= 6."""
    if k < 6:
        raise ValueError(f"fang_theorem_a requires k >= 6, got {k}")
    return _ceil_sqrt(32 * k)


def wand125_theorem_1(k: int) -> int:
    """Hiroaki Hosono's uniform c*(k) <= ceil(25 k^{3/8}) - 2 for k >= 2."""
    if k < 2:
        raise ValueError(f"wand125_theorem_1 requires k >= 2, got {k}")
    target = (25**8) * (k**3)
    root = math.isqrt(math.isqrt(math.isqrt(target)))
    ceil_val = root if root**8 == target else root + 1
    return ceil_val - 2


def ryu_v11_upper(k_float: float) -> float:
    """Best active Ryu v1.1 (A-023) Theorem 1.1 upper bound on c*(k) for k >= 2.48e12."""
    active = [
        c_i * (k_float**0.375) + a_i
        for k_min, c_i, a_i in _RYU_V11_ENVELOPE_TIERS
        if k_float >= k_min
    ]
    if not active:
        raise ValueError(f"ryu_v11_upper requires k >= 2.48e12, got {k_float}")
    return min(active)


def figure3_series(cases: Sequence[Mapping[str, Any]] | None = None) -> dict[str, Any]:
    """Compute exact log10 plotted series for Figure 3 (``c*(k)`` crossover map).

    Exposed as a pure data builder so tests can verify exact envelope values and
    crossover geometry directly against ``cases.asymptotic.deficiency_family``.
    """
    staircase_rows = compute_cstar_staircase(load_cases() if cases is None else cases)
    verified_by_k = {int(r["k"]): int(r["verified_le"]) for r in staircase_rows}
    finite_upper_pts: list[tuple[float, float]] = []
    for k in range(10, 19):
        thm_val = min(
            k - 1 if k >= 12 else 999,
            FANG_THEOREM_TWO_SAMPLES.get(k, 999),
            daniel_layers(k),
            fang_theorem_a(k),
        )
        best_val = min(verified_by_k.get(k, thm_val), thm_val)
        finite_upper_pts.append((math.log10(k), math.log10(max(1, best_val))))
    fang_pts = [
        (math.log10(k), math.log10(max(1, min(val, daniel_layers(k)))))
        for k, val in FANG_THEOREM_TWO_SAMPLES.items()
        if k > 18
    ]
    df_ks = (40, 100, 316, 1000, 3162, 10_000, 31_623, 100_000, 145_264)
    daniel_fang_pts = [
        (math.log10(k), math.log10(min(daniel_layers(k), fang_theorem_a(k)))) for k in df_ks
    ]
    hosono_pts = [
        (math.log10(k), math.log10(wand125_theorem_1(k)))
        for k in (145_265, *(10**e for e in range(6, 28)))
    ]
    upper_envelope_pts = finite_upper_pts + fang_pts + daniel_fang_pts + hosono_pts

    ryu_u_pts = [
        (math.log10(2.48e12), math.log10(ryu_v11_upper(2.48e12))),
        (math.log10(2.95e12), math.log10(42.09 * (2.95e12**0.375) + 0.05)),
        (math.log10(2.95e12), math.log10(ryu_v11_upper(2.95e12))),
        (math.log10(5.22e12), math.log10(41.78 * (5.22e12**0.375) + 0.047)),
        (math.log10(5.22e12), math.log10(ryu_v11_upper(5.22e12))),
        (16.0, math.log10(ryu_v11_upper(1e16))),
        (20.0, math.log10(ryu_v11_upper(1e20))),
        (24.0, math.log10(ryu_v11_upper(1e24))),
        (math.log10(3.4e26), math.log10(41.19 * (3.4e26**0.375) + 0.04)),
        (math.log10(3.4e26), math.log10(ryu_v11_upper(3.4e26))),
        (27.0, math.log10(ryu_v11_upper(1e27))),
    ]

    ryu_a011_sub7_pts: list[tuple[float, float]] = []
    for m in range(1, 8):
        k_lo = (m * 10_000) ** 2
        k_hi = ((m + 1) * 10_000) ** 2
        ryu_a011_sub7_pts.append((math.log10(k_lo), math.log10(m)))
        ryu_a011_sub7_pts.append((math.log10(k_hi), math.log10(m)))

    lower_envelope_pts: list[tuple[float, float]] = [
        (1.0, math.log10(6.0)),
        (math.log10(11.0), math.log10(6.0)),
        (math.log10(11.0), math.log10(7.0)),
        (math.log10(64 * 10**8), math.log10(7.0)),
    ]
    for m in (8, 9):
        k_lo = (m * 10_000) ** 2
        k_hi = ((m + 1) * 10_000) ** 2
        lower_envelope_pts.append((math.log10(k_lo), math.log10(m)))
        lower_envelope_pts.append((math.log10(k_hi), math.log10(m)))
    lower_envelope_pts.extend(
        [
            (10.0, math.log10(ryu_a011_cstar(10**10))),
            (12.0, math.log10(ryu_a011_cstar(10**12))),
            (14.0, math.log10(ryu_a011_cstar(10**14))),
            (math.log10(25 * 10**14), math.log10(ryu_a011_cstar(25 * 10**14))),
            (math.log10(25 * 10**14), math.log10(ryu_a011_cstar(25 * 10**14 + 1))),
            (16.0, math.log10(ryu_a011_cstar(10**16))),
            (17.0, math.log10(ryu_a011_cstar(10**17))),
            (math.log10(35 * 10**16), math.log10(ryu_a011_cstar(35 * 10**16 - 1))),
            (math.log10(35 * 10**16), math.log10(ryu_a011_cstar(35 * 10**16))),
            (19.0, math.log10(ryu_a011_cstar(10**19))),
            (21.0, math.log10(600_000)),
            (21.0, math.log10(ryu_a011_cstar(10**21))),
            (24.0, math.log10(6_250_000)),
            (24.0, math.log10(ryu_a011_cstar(10**24))),
            (25.0, math.log10(ryu_a011_cstar(10**25))),
            (27.0, math.log10(ryu_a011_cstar(10**27))),
        ]
    )

    ryu_q_pts = [
        (math.log10(k), math.log10(ryu_a010_cstar(k)))
        for k in (
            462 * 10**10,
            10**14,
            10**16,
            10**18,
            10**19,
            10**20,
            10**22,
            10**24,
            10**27,
        )
    ]
    lk_log1 = math.log10(math.exp(1.0 / 0.0353))
    lk_log2 = math.log10(math.exp(2.0 / 0.0353))
    ryu_log_pts = [
        (lk_log1, 0.0),
        (lk_log2, 0.0),
        (lk_log2, math.log10(2.0)),
        (27.0, math.log10(2.0)),
    ]
    karakus_ray = [
        (lk, 3.0 + 0.375 * (lk - 10.0)) for lk in (10.0, 12.0, 14.0, 18.0, 22.0, 27.0)
    ]
    ryu_certs = (
        (5.0, math.log10(1583)),
        (6.0, math.log10(3972)),
        (7.0, math.log10(10039)),
        (math.log10(3.825e7), math.log10(16988)),
        (8.0, math.log10(24790)),
    )
    return {
        "upper_envelope": upper_envelope_pts,
        "lower_envelope": lower_envelope_pts,
        "ryu_v11": ryu_u_pts,
        "ryu_a011_sub7": ryu_a011_sub7_pts,
        "ryu_a010": ryu_q_pts,
        "ryu_a012": ryu_log_pts,
        "karakus_ray": karakus_ray,
        "ryu_certs": ryu_certs,
        "crossover_k": 145_265,
    }


def cstar_crossover_svg(cases: Sequence[Mapping[str, Any]] | None = None) -> str:
    """Figure 3: Log-Log Crossover Map of c*(k) over k = 10^1..10^27."""
    x0, x1 = 76.0, 712.0
    y0, y1 = 304.0, 62.0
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

    def _callout(
        *,
        leader_cls: str,
        dot_cls: str,
        annot_cls: str,
        target: tuple[float, float],
        label_pos: tuple[float, float],
        runs: Sequence[str | _SvgRun],
        anchor: str = "start",
        leader_start: tuple[float, float] | None = None,
    ) -> list[str]:
        tx, ty = sx(target[0]), sy(target[1])
        label_x, label_y = label_pos
        lx, ly = label_pos if leader_start is None else leader_start
        return [
            _svg_line(leader_cls, lx, ly, tx, ty),
            _svg_circle(dot_cls, tx, ty, 2.6),
            _svg_rich_text(annot_cls, label_x, label_y, runs, anchor=anchor),
        ]

    series = figure3_series(cases)
    upper_envelope_pts = series["upper_envelope"]
    lower_envelope_pts = series["lower_envelope"]
    ryu_u_pts = series["ryu_v11"]
    ryu_a011_sub7_pts = series["ryu_a011_sub7"]
    ryu_q_pts = series["ryu_a010"]
    ryu_log_pts = series["ryu_a012"]
    karakus_ray = series["karakus_ray"]
    ryu_certs = series["ryu_certs"]

    elems: list[str] = [
        # Two-row compact legend above the plot frame clarifying every stroke style.
        _svg_line("asym-curve-upper", 76.0, 18.0, 98.0, 18.0),
        _svg_text("asym-label", 104.0, 22.0, "Best upper envelope"),
        _svg_line("asym-curve-muted", 232.0, 18.0, 254.0, 18.0, dash="5 4"),
        _svg_text("asym-label-muted", 260.0, 22.0, "Dominated upper/lower (Ryu)"),
        _svg_circle("asym-dot-accent", 442.0, 18.0, 3.5),
        _svg_text("asym-label", 451.0, 22.0, "Ryu Thm 1.6 certs (5)"),
        _svg_line("asym-grid", 590.0, 18.0, 610.0, 18.0, dash="3 3"),
        _svg_rich_text("asym-label-muted", 616.0, 22.0, (_var("K"), " = 145,265 crossover")),
        _svg_line("asym-curve-lower", 76.0, 38.0, 98.0, 38.0),
        _svg_text("asym-label", 104.0, 42.0, "Best effective lower envelope"),
        _svg_line("asym-curve-lower", 290.0, 38.0, 312.0, 38.0, dash="6 4"),
        _svg_rich_text(
            "asym-label",
            318.0,
            42.0,
            (
                "Karaku\u015f \u03a9(",
                _var("k"),
                _sup("3/8"),
                ") slope ray (constant ineffective; height illustrative)",
            ),
        ),
    ]
    for lc in (0, 3, 6, 9, 12):
        yy = sy(float(lc))
        elems.append(_svg_line("asym-grid", x0, yy, x1, yy))
        elems.append(
            _svg_rich_text("asym-label-muted", x0 - 8, yy + 4, _pow10(lc), anchor="end")
        )
    for lk in (1, 5, 10, 15, 20, 25):
        xx = sx(float(lk))
        elems.append(_svg_line("asym-grid", xx, y1, xx, y0))
        elems.append(_svg_rich_text("asym-label", xx, y0 + 18, _pow10(lk), anchor="middle"))

    cross_x = sx(math.log10(145_265))
    cross_y = sy(math.log10(wand125_theorem_1(145_265)))
    elems.extend(
        [
            _svg_line("asym-grid", cross_x, y1, cross_x, cross_y, dash="3 3"),
            _svg_line("asym-axis", x0, y0, x1, y0),
            _svg_line("asym-axis", x0, y1, x0, y0),
            _svg_path("asym-curve-muted", _d(ryu_u_pts), dash="5 4"),
            _svg_path("asym-curve-muted", _d(ryu_a011_sub7_pts), dash="3 4"),
            _svg_path("asym-curve-muted", _d(ryu_q_pts), dash="3 4"),
            _svg_path("asym-curve-muted", _d(ryu_log_pts), dash="3 4"),
            _svg_path("asym-curve-upper", _d(upper_envelope_pts)),
            _svg_path("asym-curve-lower", _d(lower_envelope_pts)),
            _svg_path("asym-curve-lower", _d(karakus_ray), dash="6 4"),
            _svg_circle("asym-dot-open", cross_x, cross_y, 3.2),
        ]
    )
    elems.extend(_svg_circle("asym-dot-accent", sx(lk), sy(lc), 3.5) for lk, lc in ryu_certs)

    # Direct leader-linked callouts with exact on-curve anchors and verified clearances.
    elems.extend(
        _callout(
            leader_cls="asym-leader-upper",
            dot_cls="asym-dot-upper",
            annot_cls="asym-annot-upper",
            target=(3.0, math.log10(min(daniel_layers(1000), fang_theorem_a(1000)))),
            label_pos=(82.0, 174.0),
            runs=("Daniel / Fang (4\u221a2\u2009\u221a", _var("k"), ")"),
            leader_start=(124.9, 179.0),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-accent",
            dot_cls="asym-dot-accent",
            annot_cls="asym-annot-s",
            target=(5.0, math.log10(1583)),
            label_pos=(144.0, 276.0),
            runs=("Ryu Thm 1.6 certs",),
            leader_start=(173.8, 264.5),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-lower",
            dot_cls="asym-dot-lower",
            annot_cls="asym-annot-lower",
            target=(3.5, math.log10(7.0)),
            label_pos=(102.0, 300.5),
            runs=(
                "A-042: ",
                _var("c"),
                _sup("*"),
                "(",
                _var("k"),
                ") \u2265 7 (",
                _var("k"),
                " \u2265 11)",
            ),
            leader_start=(137.2, 289.5),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-upper",
            dot_cls="asym-dot-upper",
            annot_cls="asym-annot-upper",
            target=(12.0, math.log10(wand125_theorem_1(10**12))),
            label_pos=(345.1, 124.0),
            runs=("Hosono: \u230825\u2009", _var("K"), _sup("3/8"), "\u2309 \u2212 2"),
            anchor="end",
            leader_start=(345.1, 129.0),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader",
            dot_cls="asym-dot-muted",
            annot_cls="asym-annot-muted",
            target=(20.0, math.log10(ryu_v11_upper(1e20))),
            label_pos=(540.8, 77.0),
            runs=("Ryu v1.1 (42.09 to 40.62\u2009", _var("k"), _sup("3/8"), ")"),
            anchor="end",
            leader_start=(540.8, 82.0),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-lower",
            dot_cls="asym-dot-lower",
            annot_cls="asym-annot-lower",
            target=(12.0, 3.75),
            label_pos=(314.0, 260.0),
            runs=("Karaku\u015f \u03a9(", _var("k"), _sup("3/8"), ")"),
            anchor="end",
            leader_start=(317.0, 254.0),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-lower",
            dot_cls="asym-dot-lower",
            annot_cls="asym-annot-lower",
            target=(12.0, math.log10(ryu_a011_cstar(10**12))),
            label_pos=(338.0, 293.0),
            runs=(
                "Ryu A-011: 10",
                _sup("\u22124"),
                " to 7\u00d710",
                _sup("\u22125"),
                "\u2009\u221a",
                _var("k"),
            ),
            leader_start=(345.1, 281.0),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-lower",
            dot_cls="asym-dot-lower",
            annot_cls="asym-annot-lower",
            target=(25.0, math.log10(ryu_a011_cstar(10**25))),
            label_pos=(706.0, 237.0),
            runs=("Ryu A-011: 0.06285\u2009", _var("k"), _sup("1/3")),
            anchor="end",
            leader_start=(663.1, 224.0),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader",
            dot_cls="asym-dot-muted",
            annot_cls="asym-annot-muted",
            target=(19.0, math.log10(ryu_a010_cstar(10**19))),
            label_pos=(492.0, 262.0),
            runs=("Ryu A-010: \u23080.1\u2009", _var("k"), _sup("1/4"), "\u2309 \u2212 1"),
            leader_start=(516.3, 249.0),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader",
            dot_cls="asym-dot-muted",
            annot_cls="asym-annot-muted",
            target=(25.8, math.log10(2.0)),
            label_pos=(706.0, 285.0),
            runs=("Ryu A-012: \u23080.0353 ln\u2009", _var("k"), "\u2309 \u2212 1"),
            anchor="end",
            leader_start=(682.6, 290.0),
        )
    )
    elems.extend(
        [
            _svg_rich_text("asym-annot-muted", cross_x + 5, y1 + 13, (_var("K"), " = 145,265")),
            _svg_rich_text(
                "asym-label-muted",
                (x0 + x1) / 2,
                y0 + 38,
                ("Grid side ", _var("k"), " (log scale)"),
                anchor="middle",
            ),
        ]
    )
    caption = (
        f"<strong>Figure 3 \u2014 Log-log crossover map of {_math('c^*(k)')} for "
        f"{_math('k = 10^1 \\ldots 10^{27}')}.</strong> Curves connect exact integer "
        "sample points with straight log-log segments between samples. Solid green upper "
        f"envelope: verified finite atlas ceilings for {_math('10 \\le k \\le 18')} "
        f"(including {_math('9, 10, 15')} at {_math('k = 10, 11, 18')} from "
        f"{_math('n = 90, 110, 308')}), followed by theorem-wide winners matching "
        '<code>deficiency_family.py</code>: Fang <a href="result/t-163.html">T-163</a> '
        f"({_math('19 \\le k \\le 39')}, tied with Daniel at "
        f"{_math('34, 39')}; Daniel leads at {_math('35')}), Evan Daniel / Kevin Fang Thm A "
        f"({_math('40 \\le k \\le 145{,}264')}; Hosono first undercuts Daniel alone at "
        f"{_math('143{,}652')}, first ties the global minimum at {_math('143{,}917')}, and "
        f"first strictly leads globally at {_math('144{,}454')}), and Hiroaki Hosono\u2019s "
        f"uniform {_math('\\lceil 25 K^{3/8}\\rceil - 2')} (permanently strictly leading "
        f"for all {_math('K \\ge 145{,}265')}; dashed grey: Ryu v1.1 piecewise tiers "
        f"{_math('42.09 \\to 40.62\\,k^{3/8}')}; teal dots: Ryu\u2019s 5 isolated Theorem 1.6 "
        "certificates). Solid scarlet best effective lower envelope: fixed-deficit floor "
        f'<a href="#A-041">A-041</a> ({_math("c^*(10) \\ge 6")}) and '
        f'<a href="#A-042">A-042</a> ({_math("c^*(k) \\ge 7")} for all '
        f"{_math('k \\ge 11')}, holding the lead until {_math('k = 6.4\\times 10^9')}), "
        f'then Ryu\u2019s <a href="#A-011">A-011</a> projected integer lower bound '
        f"{_math('\\lfloor f(k)\\rfloor')} (climbing along {_math('10^{-4}\\sqrt{k}')} to "
        f"projected bound {_math(tex_int(ryu_a011_cstar(25 * 10**14)))} at "
        f"{_math('2.5\\times 10^{15}')}, stepping down "
        f"to {_math(tex_int(ryu_a011_cstar(25 * 10**14 + 1)))} at the Proposition 5.1 "
        f"{_math('\\tau_1')} bucket switch "
        f"({_math('7\\times 10^{-5}\\sqrt{k}')}), and switching to "
        f"{_math('0.06 / 0.0625 / 0.06285\\,k^{1/3}')} for "
        f"{_math('k \\ge 3.5\\times 10^{17}')}, reaching projected lower bound "
        f"{_math(tex_int(ryu_a011_cstar(10**27)))} at {_math('10^{27}')}). "
        "Dotted grey: dominated lower "
        f'bounds \u2014 <a href="#A-011">A-011</a> on {_math("[10^8, 6.4\\times 10^9)")} '
        f"(projected values {_math('1 \\ldots 7')}, below A-042\u2019s floor {_math('7')}), "
        f'<a href="#A-010">A-010</a> {_math("\\lceil 0.1\\,k^{1/4}\\rceil - 1")} '
        f"({_math('k \\ge 4.62\\times 10^{12}')}), and "
        f'<a href="#A-012">A-012</a> {_math("\\lceil 0.0353\\ln k\\rceil - 1")} '
        "(whose sharper affine branch reaches only projected lower bound "
        f"{_math('3')} by {_math('10^{27}')}, dominated everywhere by A-042 and A-011). "
        f'Dashed scarlet: Karaku\u015f\u2019s <a href="#A-014">A-014</a> '
        f"{_math('\\Omega(k^{3/8})')} slope ray (constant ineffective; vertical placement "
        "illustrative)."
    )
    return _figure(
        "fig-cstar-crossover",
        760,
        364,
        "Log-log crossover map of upper and lower bounds on deficiency c*(k) from 10 to 10^27",
        elems=elems,
        caption=caption,
    )


def figure4_series(cases: Sequence[Mapping[str, Any]], k: int = 17) -> dict[str, Any]:
    """Compute exact plotted series for Figure 4 (row anatomy ``s(k^2 + d) - k``)."""
    return {"k": k, "points": _row_anatomy_points(cases, k=k)}


def row_anatomy_svg(cases: Sequence[Mapping[str, Any]], k: int = 17) -> str:
    """Figure 4: Row Anatomy s(k^2 + d) - k across a full row (default k = 17)."""
    pts = figure4_series(cases, k=k)["points"]
    x0, x1 = 76.0, 712.0
    y0, y1 = 240.0, 34.0
    max_d = 2 * k + 1

    def sx(d: float) -> float:
        return x0 + (d / max_d) * (x1 - x0)

    def sy(val: float) -> float:
        return y0 - val * (y0 - y1)

    # Interior asymptotic limit d / (2k) lives on 0 <= d <= 2k (no artificial clamp shelf).
    asym_pts = [f"{sx(float(d)):.1f},{sy(d / (2 * k)):.1f}" for d in range(2 * k + 1)]
    upper_pts = [f"{sx(float(d)):.1f},{sy(min(1.0, u)):.1f}" for d, u, _ in pts]
    lower_pts = [
        f"{sx(float(d)):.1f},{sy(min(1.0, lo)):.1f}" for d, _, lo in pts if lo is not None
    ]

    elems: list[str] = []
    for v in (0.0, 0.25, 0.50, 0.75, 1.0):
        yy = sy(v)
        elems.append(_svg_line("asym-grid", x0, yy, x1, yy))
        elems.append(_svg_text("asym-label-muted", x0 - 8, yy + 4, f"{v:.2f}", anchor="end"))

    u1_val = next((u for d, u, _ in pts if d == 1), 5 / math.sqrt(2) - 3)
    plateau_y = sy(min(1.0, u1_val))
    plateau_runs: tuple[str | _SvgRun, ...] = (
        (_var("k"), _sup("2"), f" + 1 G\u00f6bel plateau (\u2248 {u1_val:.3f})")
        if 8 <= k <= 24
        else (_var("k"), _sup("2"), f" + 1 side (\u2248 {u1_val:.3f})")
    )
    elems.extend(
        [
            _svg_line(
                "asym-grid", x0, plateau_y, sx(min(8.0, 0.25 * max_d)), plateau_y, dash="3 3"
            ),
            _svg_line("asym-axis", x0, y0, x1, y0),
            _svg_line("asym-axis", x0, y1, x0, y0),
        ]
    )
    # Keep 0, k (row midpoint), and max_d, adding interior ticks only when well separated.
    min_gap = max(2, round(0.11 * max_d))
    kept = [0, k, max_d]
    for i in range(1, 6):
        cand = round(max_d * i / 6)
        if all(abs(cand - existing) >= min_gap for existing in kept):
            kept.append(cand)
    tick_ds = sorted(kept)
    for d in tick_ds:
        xx = sx(float(d))
        elems.append(_svg_line("asym-tick", xx, y0, xx, y0 + 5))
        elems.append(_svg_text("asym-label", xx, y0 + 20, str(k * k + d), anchor="middle"))

    elems.extend(
        [
            _svg_path("asym-curve-accent", "M " + " L ".join(asym_pts), dash="5 4"),
            _svg_path("asym-curve-upper", "M " + " L ".join(upper_pts)),
            _svg_path("asym-curve-lower", "M " + " L ".join(lower_pts)),
            _svg_rich_text(
                "asym-annot-upper",
                sx(0.04 * max_d),
                sy(0.95),
                ("Best known ", _var("s"), "(", _var("n"), f") \u2212 {k} (finite atlas)"),
            ),
            _svg_text(
                "asym-annot-lower",
                sx(0.32 * max_d),
                sy(0.72),
                f"Verified lower bound \u2212 {k}",
            ),
            _svg_rich_text(
                "asym-annot-s",
                sx(0.96 * max_d),
                sy(0.54),
                ("Asymptotic limit ", _var("d"), " / (2", _var("k"), ")"),
                anchor="end",
            ),
            _svg_rich_text("asym-annot-muted", sx(0.04 * max_d), plateau_y + 13, plateau_runs),
            _svg_rich_text(
                "asym-label-muted",
                (x0 + x1) / 2,
                y0 + 40,
                (
                    "Count ",
                    _var("n"),
                    f" = {k}",
                    _sup("2"),
                    " + ",
                    _var("d"),
                    " (",
                    _var("n"),
                    f" = {k * k} to {(k + 1) ** 2})",
                ),
                anchor="middle",
            ),
        ]
    )
    caption = (
        f"<strong>Figure 4 \u2014 Anatomy of a single row ({_math(f'k = {k}')}, "
        f"{_math(f'n = {k * k}\\ldots{(k + 1) ** 2}')}).</strong> Comparing finite-atlas "
        "best packings (green) and verified lower bounds (scarlet) against the proved "
        f"large-{_math('k')} interior limit {_math('d / (2k)')} for "
        f"{_math('0 \\le d \\le 2k')} (dashed teal, {_math('X\\text{-}049')}) shows how "
        "finite fixed-angle plateaus sit far above the eventual asymptotic slope and "
        f"collapse into the integer-grid run near {_math('(k+1)^2')}."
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
            "Regime 1 \u00b7 Wasted Space",
            _math("W(k + r) \\sim 2A(1 - r)^{2/5}k^{3/5} \\ (0 < r < 1)"),
            (
                "Review-audited Lean lower bound (unregistered, locally built A-013); "
                "Dec 2026 statically audited Lean 4 proofs (local builds pending) give "
                "sharp <em>A</em> = 10/3<sup>3/5</sup> \u2248 5.1728 for fixed "
                "0 < <em>r</em> < 1 (<em>W</em>(<em>k</em> + 1/2) \u223c 7.8405\u2009"
                "<em>k</em><sup>3/5</sup>, A-047), explicit upper 1800\u2009<em>L</em>"
                "<sup>3/5</sup> (<em>L</em> \u2265 2000<sup>5</sup>, A-048), and "
                "Li\u2019s explicit lower constant (A-052)."
            ),
            "#wasted-space",
        ),
        (
            "Regime 2 \u00b7 Deficiency",
            _math("c^*(k) / k^{3/8} \\to 64 / 18^{3/8} \\ (\\text{given A-024})"),
            (
                "Review-audited Lean lower bound (unregistered, locally built A-014) and "
                "unformalized uniform upper \u230825\u2009<em>K</em><sup>3/8</sup>\u2309 "
                "\u2212 2 (<em>K</em> \u2265 2, A-024). Dec 2026 statically audited Lean 4 "
                "proofs (local builds pending) give unconditional liminf \u2265 "
                "64/18<sup>3/8</sup> \u2248 21.6497 (A-049, matching A-024\u2019s upper "
                "coefficient to give conditional limit A-050) and Li\u2019s explicit "
                "<em>k</em><sup>3/8</sup> floor (A-054)."
            ),
            "#deficiency",
        ),
        (
            "Regime 3 \u00b7 Side Length",
            _math("\\delta_k \\sim (10/3^{3/5})\\,k^{-2/5}"),
            (
                "Statically audited Lean 4 proof (A-032, building on Daniel #1245; local "
                "build pending) closes the exponent to \u0398(<em>k</em><sup>\u22122/5</sup>) "
                "with sharp constant <em>A</em> \u2248 5.1728 (A-047, local build pending). "
                "Refereed 4 \u2264 <em>n</em><sub>2</sub> \u2264 43; T-395 (V3/C3) gives "
                "\u2265 7; Hajba, Ellsworth and Couzo\u2019s <em>n</em> = 1765 gives "
                "\u2264 42."
            ),
            "#behavior-of-sn",
        ),
    )
    items = "".join(
        f'<a class="site-card" href="{href}" data-go="scroll" data-card-size="small">'
        f'<span class="site-card-label">{_esc(label)}</span>'
        f'<span class="site-card-value">{value}</span>'
        f'<span class="site-card-note">{note_html}</span>'
        "</a>"
        for label, value, note_html, href in cards
    )
    return (
        f'<div class="site-cards-frame site-wide"><div class="site-cards">{items}</div></div>'
    )


def _row_note_detail(
    rid: str,
    *,
    trigger_label: str,
    kicker: str,
    title_html: str,
    aria_name: str,
    detail_rows: Sequence[tuple[str, str]],
) -> overview_sections.RowDetail | None:
    """Build a native site row popover matching ``results.html`` so notes read at full width."""
    if not rid or not detail_rows:
        return None
    target = f"pop-asym-{rid.lower()}"
    dl_body = "".join(f"<dt>{_esc(dt)}</dt><dd>{dd}</dd>" for dt, dd in detail_rows)
    # Inline the Lucide close glyph (sprite=False) so strict_anchors=True never flags
    # `#kpress-icon-x` before KPress injects its outer page icon sprite.
    return overview_sections.row_detail(
        target,
        name=_plain_aria_text(aria_name),
        trigger=f'<span class="site-asym-notes-trigger">{_esc(trigger_label)}</span>',
        label=kicker,
        title=title_html,
        body=f'<dl class="site-detail">{dl_body}</dl>',
        sprite=False,
    )


def _needs_popover_formula(row: Mapping[str, Any], tex: str) -> bool:
    """Return True iff the row's full formula merits a display-math row inside its popover."""
    return (
        bool(row.get("display_equation"))
        or bool(row.get("popover_prose"))
        or r"\frac" in tex
        or r"\tfrac" in tex
        or r"\dfrac" in tex
    )


def waste_bounds_table(asym: Mapping[str, Any]) -> str:
    """Section 1 sortable/filterable table for Regime 1: W(x) bounds."""
    entries: list[tuple[str, Mapping[str, Any]]] = [
        ("upper", row) for row in canonical_asymptotic_rows(asym, "upper_bounds")
    ]
    entries.extend(
        (str(row.get("direction") or "lower"), row)
        for row in canonical_asymptotic_rows(asym, "lower_bounds")
        if row.get("actor") == "W"
    )
    entries.extend(
        ("structural", row)
        for row in canonical_asymptotic_rows(asym, "related_results")
        if row.get("actor") == "W"
    )

    rows_html: list[str] = []
    popovers_html: list[str] = []
    for direction, row in entries:
        rid = str(row.get("id", ""))
        standing = str(row.get("standing", "historical"))
        eff = str(row.get("effectiveness", "none"))
        exp = row.get("exponent")
        exp_display = exponent_label(exp) if isinstance(exp, (int, float)) else "\u2014"
        exp_sort = f"{float(exp):.5f}" if isinstance(exp, (int, float)) else ""
        disp = row.get("display_bound")
        if disp or row.get("table_bound"):
            bound_cell = _table_formula_html(row, str(disp or ""))
        else:
            bound_cell = _format_plain_scripts(str(row.get("bound") or row.get("result") or ""))
        regime = str(row.get("regime") or row.get("side_condition") or "Good-squares reduction")
        authors_str = _authors_year(row["authors"], row.get("year"))
        dir_label = {
            "upper": "Upper",
            "lower": "Lower",
            "two_sided": "Two-sided",
            "structural": "Structural",
        }[direction]
        raw_bound = str(row.get("bound") or row.get("result") or rid).strip()
        detail_rows: list[tuple[str, str]] = []
        if disp and _needs_popover_formula(row, str(disp)):
            detail_rows.append(("Full formula", _popover_statement_html(row, str(disp))))
        if row.get("short_title") and row.get("bound"):
            detail_rows.append(
                ("Full statement", _format_plain_scripts(str(row["bound"]), self_id=rid))
            )
        detail_rows.append(("Regime", _format_plain_scripts(regime, self_id=rid)))
        if row.get("constant"):
            detail_rows.append(
                ("Constant", _format_plain_scripts(str(row["constant"]), self_id=rid))
            )
        if row.get("note"):
            detail_rows.append(("Notes", _format_plain_scripts(str(row["note"]), self_id=rid)))
        elif row.get("result"):
            detail_rows.append(
                ("Notes", _format_plain_scripts(str(row["result"]), self_id=rid))
            )
        links: list[str] = []
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if row.get("alternate_result_ids"):
            links.append(
                _result_links(row["alternate_result_ids"], prefix="Alternate routes: ")
            )
        if links:
            detail_rows.append(("Sources", " \u00b7 ".join(links)))
        detail = _row_note_detail(
            rid,
            trigger_label="Notes",
            kicker=f"{rid} \u00b7 Waste, {dir_label.lower()} \u00b7 {authors_str}",
            title_html=_short_bound_title(row, raw_bound),
            aria_name=f"{rid}: W(x) {dir_label.lower()} bound, {authors_str}",
            detail_rows=detail_rows,
        )
        row_pop_attr = f" {detail.attributes}" if detail else ""
        row_links_html = _inline_result_links(row.get("result_ids"))
        trigger_parts = [p for p in (detail.trigger if detail else "", row_links_html) if p]
        trigger_html = (
            f'<div class="site-asym-notes-row">{" ".join(trigger_parts)}</div>'
            if trigger_parts
            else ""
        )
        if detail:
            popovers_html.append(detail.popover)
        rows_html.append(
            f'<tr id="{_esc(rid)}" data-wdirection="{_esc(direction)}" '
            f'data-wstanding="{_esc(standing)}" data-weffectiveness="{_esc(eff)}"'
            f"{row_pop_attr}>"
            f"<td>{_direction_chip(direction)}</td>"
            f'<td><div class="site-asym-formula">{bound_cell}</div>'
            f'<div class="site-cell-quiet">{_format_plain_scripts(regime)}</div>'
            f"{trigger_html}</td>"
            f'<td class="num" data-value="{_esc(exp_sort)}">{_esc(exp_display)}</td>'
            f"<td>{_chip(_EFFECTIVENESS_LABELS[eff])}</td>"
            f"<td>{_row_ratings_html(row)}</td>"
            f'<td class="site-asym-authors">{_esc(authors_str)}</td>'
            f"<td>{_status_chip(standing, _STANDING_LABELS[standing])}</td>"
            "</tr>"
        )

    count = len(rows_html)
    body = "".join(rows_html)
    pops = "\n".join(popovers_html)
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-tools" hidden>\n'
        '  <label>Direction <select data-filter="wdirection">'
        '<option value="">All</option>'
        '<option value="upper">Upper</option>'
        '<option value="lower">Lower</option>'
        '<option value="two_sided">Two-sided</option>'
        '<option value="structural">Structural</option>'
        "</select></label>\n"
        '  <label>Standing <select data-filter="wstanding">'
        '<option value="">All</option>'
        '<option value="current">Current</option>'
        '<option value="historical">Historical</option>'
        '<option value="erroneous">Erroneous</option>'
        "</select></label>\n"
        '  <label>Constant <select data-filter="weffectiveness">'
        '<option value="">All</option>'
        '<option value="explicit">Explicit</option>'
        '<option value="effective_in_principle">Effective in principle</option>'
        '<option value="ineffective">Ineffective</option>'
        '<option value="none">None</option>'
        "</select></label>\n"
        f'  <span class="site-count" aria-live="polite" data-noun="bounds">'
        f"{count} bounds</span>\n"
        "</div>\n"
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-table">\n'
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
        "</table>\n</div>\n</div>\n"
        f"{pops}"
    )


def deficiency_bounds_table(asym: Mapping[str, Any]) -> str:
    """Section 2a sortable/filterable table for asymptotic and uniform c*(k) bounds."""
    entries: list[tuple[str, Mapping[str, Any]]] = [
        (str(row.get("direction") or "lower"), row)
        for row in canonical_asymptotic_rows(asym, "lower_bounds")
        if row.get("actor") == "c_star"
    ]
    entries.extend(
        ("upper", row) for row in canonical_asymptotic_rows(asym, "deficiency_upper_bounds")
    )

    rows_html: list[str] = []
    popovers_html: list[str] = []
    for direction, row in entries:
        rid = str(row.get("id", ""))
        standing = str(row.get("standing", "historical"))
        eff = str(row.get("effectiveness", "explicit"))
        exp = row.get("exponent")
        if isinstance(exp, (int, float)):
            exp_display = exponent_label(exp)
            exp_sort = f"{float(exp):.5f}"
        elif (
            "log" in str(row.get("kernel", "")).lower()
            or "log" in str(row.get("display_bound", "")).lower()
        ):
            exp_display = "log k"
            exp_sort = "0"
        else:
            exp_display = "\u2014"
            exp_sort = ""
        disp = row.get("display_bound")
        bound_cell = (
            _table_formula_html(row, str(disp or ""))
            if (disp or row.get("table_bound"))
            else _format_plain_scripts(str(row["bound"]))
        )
        regime = str(row.get("regime") or row.get("side_condition") or "")
        authors_str = _authors_year(row["authors"], row.get("year"))
        dir_label = {"upper": "Upper", "lower": "Lower", "two_sided": "Two-sided"}[direction]
        raw_bound = str(row["bound"]).strip()
        detail_rows: list[tuple[str, str]] = []
        if disp and _needs_popover_formula(row, str(disp)):
            detail_rows.append(("Full formula", _popover_statement_html(row, str(disp))))
        detail_rows.append(("Full statement", _format_plain_scripts(raw_bound, self_id=rid)))
        if regime:
            detail_rows.append(("Range", _format_plain_scripts(regime, self_id=rid)))
        if row.get("constant"):
            detail_rows.append(
                ("Constant", _format_plain_scripts(str(row["constant"]), self_id=rid))
            )
        if row.get("note"):
            detail_rows.append(("Notes", _format_plain_scripts(str(row["note"]), self_id=rid)))
        links: list[str] = []
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if row.get("alternate_result_ids"):
            links.append(
                _result_links(row["alternate_result_ids"], prefix="Alternate routes: ")
            )
        if links:
            detail_rows.append(("Sources", " \u00b7 ".join(links)))
        detail = _row_note_detail(
            rid,
            trigger_label="Notes",
            kicker=f"{rid} \u00b7 Deficiency, {dir_label.lower()} \u00b7 {authors_str}",
            title_html=_short_bound_title(row, raw_bound),
            aria_name=f"{rid}: c*(k) {dir_label.lower()} bound, {authors_str}",
            detail_rows=detail_rows,
        )
        row_pop_attr = f" {detail.attributes}" if detail else ""
        row_links_html = _inline_result_links(row.get("result_ids"))
        trigger_parts = [p for p in (detail.trigger if detail else "", row_links_html) if p]
        trigger_html = (
            f'<div class="site-asym-notes-row">{" ".join(trigger_parts)}</div>'
            if trigger_parts
            else ""
        )
        if detail:
            popovers_html.append(detail.popover)
        rows_html.append(
            f'<tr id="{_esc(rid)}" data-cdirection="{_esc(direction)}" '
            f'data-cstanding="{_esc(standing)}" data-ceffectiveness="{_esc(eff)}"'
            f"{row_pop_attr}>"
            f"<td>{_direction_chip(direction)}</td>"
            f'<td><div class="site-asym-formula">{bound_cell}</div>'
            f'<div class="site-cell-quiet">{_format_plain_scripts(regime)}</div>'
            f"{trigger_html}</td>"
            f'<td class="num" data-value="{_esc(exp_sort)}">{_esc(exp_display)}</td>'
            f"<td>{_chip(_EFFECTIVENESS_LABELS[eff])}</td>"
            f"<td>{_row_ratings_html(row)}</td>"
            f'<td class="site-asym-authors">{_esc(authors_str)}</td>'
            f"<td>{_status_chip(standing, _STANDING_LABELS[standing])}</td>"
            "</tr>"
        )

    count = len(rows_html)
    body = "".join(rows_html)
    pops = "\n".join(popovers_html)
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-tools" hidden>\n'
        '  <label>Direction <select data-filter="cdirection">'
        '<option value="">All</option>'
        '<option value="upper">Upper</option>'
        '<option value="lower">Lower</option>'
        '<option value="two_sided">Two-sided</option>'
        "</select></label>\n"
        '  <label>Standing <select data-filter="cstanding">'
        '<option value="">All</option>'
        '<option value="current">Current</option>'
        '<option value="historical">Historical</option>'
        "</select></label>\n"
        '  <label>Constant <select data-filter="ceffectiveness">'
        '<option value="">All</option>'
        '<option value="explicit">Explicit</option>'
        '<option value="ineffective">Ineffective</option>'
        "</select></label>\n"
        f'  <span class="site-count" aria-live="polite" data-noun="bounds">'
        f"{count} bounds</span>\n"
        "</div>\n"
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-table">\n'
        "<thead><tr>"
        '<th scope="col" data-sort="text">Direction</th>'
        '<th scope="col" data-sort="text">Bound and range</th>'
        '<th scope="col" class="num" data-sort="num" data-sort-empty="last">Exponent</th>'
        '<th scope="col" data-sort="text">Constant</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col" data-sort="text">Authors</th>'
        '<th scope="col" data-sort="text">Standing</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n"
        "</table>\n</div>\n</div>\n"
        f"{pops}"
    )


def cstar_staircase_table(cases: Sequence[Mapping[str, Any]]) -> str:
    """Section 2b live compact table of small-k c*(k) computed directly from frontier/."""
    staircase = compute_cstar_staircase(cases)
    ks = "".join(f'<th scope="col" class="num">{r["k"]}</th>' for r in staircase)
    proved = "".join(f'<td class="num">{r["proved_ge"]}</td>' for r in staircase)
    packings = "".join(
        (
            f'<td class="num"><a href="cases/{r["boundary_n"]}.html">{r["packing_le"]}</a></td>'
            if r["boundary_in_corpus"]
            else f'<td class="num">{r["packing_le"]}</td>'
        )
        for r in staircase
    )
    note = (
        "Computed directly from verified and best-known case records in "
        "<code>packing/frontier/</code> (layout adapted from Evan Daniel\u2019s "
        '<a href="https://evand.github.io/square-packing/problems.html">Open Problems</a> '
        "staircase table). Each linked number in the best-packing row opens the first packing "
        f"count {_math('n = k^2 - c - 1')} beating side {_math('k')}."
    )
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-staircase">\n'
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
    popovers_html: list[str] = []
    for row in canonical_asymptotic_rows(asym, "fixed_deficit_families"):
        rid = str(row["id"])
        standing = str(row["standing"])
        deficit = int(row["deficit"])
        links: list[str] = []
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if row.get("alternate_result_ids"):
            links.append(
                _result_links(row["alternate_result_ids"], prefix="Alternate routes: ")
            )
        links.extend(_repo_link(str(rev)) for rev in row.get("review_artifacts", []))
        theorem_range = str(row["theorem_range"])
        small_k_status = str(row["small_k_status"])
        detail_rows: list[tuple[str, str]] = [
            ("Theorem-wide range", _format_plain_scripts(theorem_range, self_id=rid)),
            ("Small-k status", _format_plain_scripts(small_k_status, self_id=rid)),
            ("Proof route", _format_plain_scripts(str(row["proof_route"]), self_id=rid)),
        ]
        if row.get("note"):
            detail_rows.append(("Notes", _format_plain_scripts(str(row["note"]), self_id=rid)))
        if links:
            detail_rows.append(("Sources", " \u00b7 ".join(links)))
        eq_plain = "s(k^2) = k" if deficit == 0 else f"s(k^2 - {deficit}) = k"
        eq_html = (
            "s(k<sup>2</sup>) = k" if deficit == 0 else f"s(k<sup>2</sup> \u2212 {deficit}) = k"
        )
        detail = _row_note_detail(
            rid,
            trigger_label="Proof route and links",
            kicker=f"{rid} \u00b7 Fixed deficit {deficit}",
            title_html=eq_html,
            aria_name=f"{rid}: fixed deficit c = {deficit}, {eq_plain}",
            detail_rows=detail_rows,
        )
        row_pop_attr = f" {detail.attributes}" if detail else ""
        trigger_html = (
            f'<div class="site-asym-notes-row">{detail.trigger}</div>' if detail else ""
        )
        if detail:
            popovers_html.append(detail.popover)
        rows_html.append(
            f'<tr id="{_esc(rid)}"{row_pop_attr}>'
            f'<td class="num" data-value="{deficit}"><em>c</em> = {deficit}</td>'
            f"<td>{_format_plain_scripts(_short_lead_clause(theorem_range))}{trigger_html}</td>"
            f"<td>{_format_plain_scripts(_short_lead_clause(small_k_status, limit=85))}</td>"
            f"<td>{_row_ratings_html(row)}</td>"
            f"<td>{_status_chip(standing, _STANDING_LABELS[standing])}</td>"
            "</tr>"
        )
    body = "".join(rows_html)
    pops = "\n".join(popovers_html)
    return (
        '<div class="site-wide">\n<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-table">\n'
        "<thead><tr>"
        '<th scope="col" class="num" data-sort="num">Deficit</th>'
        '<th scope="col">Theorem-wide range</th>'
        f'<th scope="col">Small-{_math("k")} status</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col">Standing</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>\n"
        f"{pops}"
    )


def above_integer_table(asym: Mapping[str, Any]) -> str:
    """Section 3a table for bounds just above integer squares: delta_k and s(k^2 + m) - k."""
    rows_html: list[str] = []
    popovers_html: list[str] = []
    for row in canonical_asymptotic_rows(asym, "above_integer_bounds"):
        rid = str(row["id"])
        direction = str(row["direction"])
        standing = str(row["standing"])
        eff = str(row["effectiveness"])
        dir_label = {"upper": "Upper", "lower": "Lower", "two_sided": "Two-sided"}[direction]
        authors_str = _authors_year(row["authors"], row.get("year"))
        disp = str(row["display_bound"])
        links: list[str] = []
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if row.get("alternate_result_ids"):
            links.append(
                _result_links(row["alternate_result_ids"], prefix="Alternate routes: ")
            )
        detail_rows: list[tuple[str, str]] = [
            ("Full formula", _popover_statement_html(row, disp)),
            ("Regime", _format_plain_scripts(str(row["regime"]), self_id=rid)),
            ("Notes", _format_plain_scripts(str(row["note"]), self_id=rid)),
        ]
        if links:
            detail_rows.append(("Sources", " \u00b7 ".join(links)))
        detail = _row_note_detail(
            rid,
            trigger_label="Notes",
            kicker=f"{rid} \u00b7 Above-integer {dir_label} \u00b7 {authors_str}",
            title_html=_short_bound_title(row, disp),
            aria_name=f"{rid}: above-integer {dir_label.lower()} bound, {authors_str}",
            detail_rows=detail_rows,
        )
        row_pop_attr = f" {detail.attributes}" if detail else ""
        row_links_html = _inline_result_links(row.get("result_ids"))
        trigger_parts = [p for p in (detail.trigger if detail else "", row_links_html) if p]
        trigger_html = (
            f'<div class="site-asym-notes-row">{" ".join(trigger_parts)}</div>'
            if trigger_parts
            else ""
        )
        if detail:
            popovers_html.append(detail.popover)
        rows_html.append(
            f'<tr id="{_esc(rid)}"{row_pop_attr}>'
            f"<td>{_direction_chip(direction)}</td>"
            f'<td><div class="site-asym-formula">{_table_formula_html(row, disp)}</div>'
            f'<div class="site-cell-quiet">{_format_plain_scripts(str(row["regime"]))}</div>'
            f"{trigger_html}</td>"
            f"<td>{_chip(_EFFECTIVENESS_LABELS[eff])}</td>"
            f"<td>{_row_ratings_html(row)}</td>"
            f'<td class="site-asym-authors">{_esc(authors_str)}</td>'
            f"<td>{_status_chip(standing, _STANDING_LABELS[standing])}</td>"
            "</tr>"
        )
    body = "".join(rows_html)
    pops = "\n".join(popovers_html)
    return (
        '<div class="site-wide">\n<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-table">\n'
        "<thead><tr>"
        '<th scope="col">Direction</th>'
        '<th scope="col">Bound and regime</th>'
        '<th scope="col">Constant</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col">Authors</th>'
        '<th scope="col">Standing</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>\n"
        f"{pops}"
    )


def pending_intake_block(asym: Mapping[str, Any]) -> str:
    """Callout list of unregistered external claims tracked in intake watches or comments."""
    items = canonical_asymptotic_rows(asym, "pending_intake")
    if not items:
        return ""
    lis: list[str] = []
    for row in items:
        rid = str(row["id"])
        actor = _ACTOR_LABELS.get(str(row["actor"]), str(row["actor"]))
        headline = str(row.get("short_label") or row["claim"])
        meta = (
            f"{_esc(', '.join(row['authors']))} ({_esc(row['date'])}) \u00b7 "
            f"<code>{_esc(row['source_ref'])}</code>"
        )
        lis.append(
            f'<li id="{_esc(rid)}">{_status_chip("pending_intake", "Pending intake")} '
            f"{_chip(actor)} "
            f"<strong>{_format_plain_scripts(headline, self_id=rid)}</strong><br>"
            f'<span class="site-cell-quiet">{meta}. '
            f"{_format_plain_scripts(str(row['status_note']), self_id=rid)}</span></li>"
        )
    items_html = "".join(lis)
    return (
        '<div id="pending-intake" class="site-asym-callout">'
        "<h3>Pending Intake (Unreviewed Claims)</h3>"
        f"<ul>{items_html}</ul></div>"
    )


def adjacent_related_block(asym: Mapping[str, Any]) -> str:
    """Callout list of canonical non-W ``related_results`` entries (e.g. Erdős #106 A-027)."""
    items = [
        row
        for row in canonical_asymptotic_rows(asym, "related_results")
        if row.get("actor") != "W"
    ]
    if not items:
        return ""
    lis: list[str] = []
    for row in items:
        rid = str(row["id"])
        actor = _ACTOR_LABELS.get(str(row.get("actor", "adjacent")), str(row.get("actor", "")))
        standing = str(row.get("standing", "adjacent"))
        authors_str = _authors_year(row["authors"], row.get("year"))
        note = str(row.get("note", ""))
        standing_chip = _status_chip(standing, _STANDING_LABELS[standing])
        lis.append(
            f'<li id="{_esc(rid)}">{standing_chip} '
            f"{_chip(actor)} "
            f"<strong>{_format_plain_scripts(str(row['result']))}</strong><br>"
            f'<span class="site-cell-quiet">{_esc(authors_str)}'
            + (f" \u00b7 {_format_plain_scripts(note)}" if note else "")
            + "</span></li>"
        )
    items_html = "".join(lis)
    return (
        '<div class="site-asym-callout">'
        "<h3>Related Adjacent-Problem Records</h3>"
        f"<ul>{items_html}</ul></div>"
    )


def _render_theorems_table(
    rows: Sequence[Mapping[str, Any]],
    theme_labels: Mapping[str, str],
    *,
    filterable: bool,
) -> str:
    rows_html: list[str] = []
    popovers_html: list[str] = []
    for row in rows:
        rid = str(row["id"])
        theme = str(row["theme"])
        status = str(row["status"])
        authors_str = _authors_year(row["authors"], row.get("year"))
        links: list[str] = []
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if row.get("alternate_result_ids"):
            links.append(
                _result_links(row["alternate_result_ids"], prefix="Alternate routes: ")
            )
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Review"))
        links.extend(_repo_link(str(ref)) for ref in row.get("repo_refs", []))
        if row.get("external_url"):
            links.append(
                f'<a href="{_safe_external_url(row["external_url"])}">External source</a>'
            )
        statement = str(row["statement"])
        detail_rows: list[tuple[str, str]] = []
        if _needs_popover_formula(row, statement) or (
            row.get("table_bound") and str(row["table_bound"]) != statement and rid != "G-006"
        ):
            detail_rows.append(("Full statement", _popover_statement_html(row, statement)))
        detail_rows.extend(
            [
                ("Scope", _format_plain_scripts(str(row["scope"]), self_id=rid)),
                ("Notes", _format_plain_scripts(str(row["note"]), self_id=rid)),
            ]
        )
        if links:
            detail_rows.append(("Sources", " \u00b7 ".join(links)))
        detail = _row_note_detail(
            rid,
            trigger_label="Notes and sources",
            kicker=f"{rid} \u00b7 {theme_labels[theme]} \u00b7 {authors_str}",
            title_html=_format_plain_scripts(str(row["title"]), link_refs=False),
            aria_name=f"{rid}: {row['title']}",
            detail_rows=detail_rows,
        )
        row_pop_attr = f" {detail.attributes}" if detail else ""
        row_links_html = _inline_result_links(row.get("result_ids"))
        trigger_parts = [p for p in (detail.trigger if detail else "", row_links_html) if p]
        trigger_html = (
            f'<div class="site-asym-notes-row">{" ".join(trigger_parts)}</div>'
            if trigger_parts
            else ""
        )
        if detail:
            popovers_html.append(detail.popover)
        rows_html.append(
            f'<tr id="{_esc(rid)}" data-gtheme="{_esc(theme)}" data-gstatus="{_esc(status)}"'
            f"{row_pop_attr}>"
            f'<td class="site-asym-theme">{_esc(theme_labels[theme])}</td>'
            f"<td><strong>{_format_plain_scripts(str(row['title']), self_id=rid)}</strong>"
            f'<div class="site-asym-formula">{_table_formula_html(row, statement)}</div>'
            f'<div class="site-cell-quiet">'
            f"{_format_plain_scripts(str(row['scope']), self_id=rid)}</div>"
            f"{trigger_html}</td>"
            f"<td>{_row_ratings_html(row)}</td>"
            f'<td class="site-asym-authors">{_esc(authors_str)}</td>'
            f"<td>{_status_chip(status, _STANDING_LABELS[status])}</td>"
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
            f'  <label>Theme <select data-filter="gtheme">'
            f'<option value="">All themes</option>{options}</select></label>\n'
            '  <label>Status <select data-filter="gstatus">'
            '<option value="">All</option>'
            '<option value="verified">Verified</option>'
            '<option value="analytic">Analytic</option>'
            '<option value="reported">Reported</option>'
            '<option value="literature">Literature</option>'
            '<option value="adjacent">Adjacent</option>'
            "</select></label>\n"
            f'  <span class="site-count" aria-live="polite" data-noun="theorems">'
            f"{len(rows_html)} theorems</span>\n"
            "</div>\n"
        )

    body = "".join(rows_html)
    pops = "\n".join(popovers_html)
    return (
        f'<div class="site-wide">\n{tools}'
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-table">\n'
        "<thead><tr>"
        '<th scope="col" data-sort="text">Theme</th>'
        '<th scope="col" data-sort="text">Theorem and scope</th>'
        '<th scope="col">Ratings</th>'
        '<th scope="col" data-sort="text">Authors</th>'
        '<th scope="col" data-sort="text">Status</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>\n"
        f"{pops}"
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


def _format_dynamic_metric(
    metric: str,
    *,
    plateau: Mapping[str, Any],
    staircase: Sequence[Mapping[str, Any]],
    n2_live: Mapping[str, Any],
    v4_gap: Mapping[str, int],
) -> str:
    text = ""
    if metric == "first_open_plateau":
        max_n = plateau["corpus_max_n"]
        cands = ", ".join(str(n) for n in plateau["record_candidates"])
        cand_suffix = f"; record-table candidates: n = {cands}." if cands else "."
        first_n = plateau["first_open_n"]
        if first_n is not None:
            text = (
                f" Live corpus metric (n \u2264 {max_n}): verified bounds rule out "
                f"non-integer plateaus for every n < {first_n}; first open case is "
                f"s({first_n}) = s({first_n + 1}){cand_suffix}"
            )
        elif max_n:
            text = (
                f" Live corpus metric (n \u2264 {max_n}): verified bounds rule out "
                f"non-integer plateaus for every pair n < {max_n}{cand_suffix}"
            )
    elif metric == "c_star_staircase" and staircase:
        max_k = staircase[-1]["k"]
        upper_vals = [int(r["packing_le"]) for r in staircase]
        monotone = all(a <= b for a, b in itertools.pairwise(upper_vals))
        exact_ks = ", ".join(str(r["k"]) for r in staircase if r["exact"])
        best_proved = max(staircase, key=lambda r: (int(r["proved_ge"]), -int(r["k"])))
        mono_note = "nondecreasing" if monotone else "non-monotone"
        text = (
            f" Live corpus metric (k = 2..{max_k}): best-known c*(k) upper bounds are "
            f"{mono_note}; exact c*(k) verified at k = {exact_ks or 'none'}; largest "
            f"proved deficit is c*({best_proved['k']}) \u2265 {best_proved['proved_ge']}."
        )
    elif metric == "n2_bracket" and n2_live["max_k_checked"]:
        first_le = n2_live["first_atlas_le"]
        atlas_note = (
            f"smallest atlas k with s(k\u00b2 + 1) \u2264 k + 1/2 is k = {first_le}"
            if first_le is not None
            else f"no atlas record through k = {n2_live['max_k_checked']} reaches k + 1/2"
        )
        text = (
            f" Live corpus metric (k \u2264 {n2_live['max_k_checked']}): verified lower "
            f"bounds prove n_2 \u2265 {n2_live['verified_ge']}; {atlas_note}."
        )
    elif metric == "v4_c4_gap" and v4_gap["total"]:
        buckets = [
            f"{v4_gap['v3_c3']} at V3/C3",
            f"{v4_gap['v3_c2']} at V3/C2",
            f"{v4_gap['v3_c1_analytic']} at V3/C1",
            f"{v4_gap['v3_c0']} at V3/C0",
            f"{v4_gap['replay_pending']} awaiting replay",
            f"{v4_gap['reviewed_unregistered']} review-audited unregistered",
            f"{v4_gap['non_rung_proven']} analytic/elementary/literature",
            f"{v4_gap['unrated']} reported unregistered",
        ]
        non_zero = [b for b in buckets if not b.startswith("0 ")]
        detail = ", ".join(non_zero) if non_zero else "none rated"
        text = (
            f" Live register metric (2025\u20132026 wave): {v4_gap['v4_c4']} of "
            f"{v4_gap['total']} entries carry V4/C4 oversight ({detail})."
        )
    return text


def open_questions_table(
    questions_doc: Mapping[str, Any],
    cases: Sequence[Mapping[str, Any]],
    *,
    asym: Mapping[str, Any] | None = None,
    gen: Mapping[str, Any] | None = None,
) -> str:
    """Section 5a sortable/filterable Open Problems register with live frontier metrics."""
    plateau = compute_first_open_plateau(cases)
    staircase = compute_cstar_staircase(cases)
    n2_live = compute_n2_live_bracket(cases)
    v4_gap = compute_v4_c4_gap(asym, gen)
    rows_html: list[str] = []
    popovers_html: list[str] = []
    for row in questions_doc["questions"]:
        qid = str(row["id"])
        actor = str(row["actor"])
        status = str(row["status"])
        scope = str(row["scope"])
        statement = str(row["statement"])
        state_text = str(row["current_state"]).strip()
        if row.get("dynamic_metric"):
            state_text += _format_dynamic_metric(
                str(row["dynamic_metric"]),
                plateau=plateau,
                staircase=staircase,
                n2_live=n2_live,
                v4_gap=v4_gap,
            )
        prize = str(row["prize"]).replace(r"\$", "$") if row.get("prize") else ""
        summary_bits: list[str] = [
            f"Stated by: {_format_plain_scripts(str(row['attributed_to']))}"
        ]
        if prize:
            summary_bits.append(f"Prize: {_esc(prize)}")

        source_links: list[str] = []
        if row.get("external_url"):
            source_links.append(
                f'<a href="{_safe_external_url(row["external_url"])}">Primary tracker</a>'
            )
        source_links.extend(_repo_link(str(rev)) for rev in row.get("review_artifacts", []))
        related_links = [
            f'<a href="result/{_esc(ref.lower())}.html">{_esc(ref)}</a>'
            if ref.startswith("T-")
            else f'<a href="#{_esc(ref)}">{_esc(ref)}</a>'
            for ref in row.get("related_ids", [])
        ]
        if related_links:
            source_links.append("See: " + ", ".join(related_links))

        detail_rows: list[tuple[str, str]] = [
            ("Statement", _popover_statement_html(row, statement)),
            ("Current state", _format_plain_scripts(state_text, self_id=qid)),
            ("Attributed to", " \u00b7 ".join(summary_bits)),
        ]
        if row.get("lean_conjecture"):
            lc = row["lean_conjecture"]
            lean_link = (
                f'<a href="{_safe_external_url(lc["url"])}">'
                f"<code>{_esc(lc['symbol'])}</code></a>"
            )
            detail_rows.append(("Lean conjecture", lean_link))
        if source_links:
            detail_rows.append(("Sources", " \u00b7 ".join(source_links)))

        detail = _row_note_detail(
            qid,
            trigger_label="Details",
            kicker=(
                f"{qid} \u00b7 {_ACTOR_KICKERS[actor]} \u00b7 {_QUESTION_STATUS_LABELS[status]}"
            ),
            title_html=_format_plain_scripts(str(row["title"]), link_refs=False),
            aria_name=f"{qid}: {row['title']}",
            detail_rows=detail_rows,
        )
        row_pop_attr = f" {detail.attributes}" if detail else ""
        trigger_html = (
            f'<div class="site-asym-notes-row">{detail.trigger}</div>' if detail else ""
        )
        if detail:
            popovers_html.append(detail.popover)

        rows_html.append(
            f'<tr id="{_esc(qid)}" data-qactor="{_esc(actor)}" data-qstatus="{_esc(status)}" '
            f'data-qscope="{_esc(scope)}"{row_pop_attr}>'
            f"<td>{_chip(_ACTOR_LABELS[actor])}</td>"
            f"<td>{_status_chip(status, _QUESTION_STATUS_LABELS[status])} "
            f"{_chip(_SCOPE_LABELS[scope])}</td>"
            f"<td><strong>{_format_plain_scripts(str(row['title']))}</strong>"
            f'<div class="site-asym-formula">{_table_formula_html(row, statement)}</div>'
            f'<div class="site-cell-quiet">{" \u00b7 ".join(summary_bits)}</div>'
            f"{trigger_html}</td>"
            "</tr>"
        )

    body = "".join(rows_html)
    pops = "\n".join(popovers_html)
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-tools" hidden>\n'
        '  <label>Regime <select data-filter="qactor">'
        '<option value="">All regimes</option>'
        '<option value="W">W(x)</option>'
        '<option value="c_star">c*(k)</option>'
        '<option value="s">s(n)</option>'
        '<option value="structural">Structural</option>'
        '<option value="adjacent">Adjacent</option>'
        "</select></label>\n"
        '  <label>Status <select data-filter="qstatus">'
        '<option value="">All statuses</option>'
        '<option value="open_conjecture">Open conjecture</option>'
        '<option value="open_question">Open question</option>'
        '<option value="partially_resolved">Partially resolved</option>'
        '<option value="pending_review">Pending review</option>'
        '<option value="settled">Settled</option>'
        '<option value="disproved">Disproved</option>'
        '<option value="reported_disproved">Reported disproved</option>'
        '<option value="known_context">Known context</option>'
        "</select></label>\n"
        f'  <span class="site-count" aria-live="polite" data-noun="questions">'
        f"{len(rows_html)} questions</span>\n"
        "</div>\n"
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-table">\n'
        "<thead><tr>"
        '<th scope="col" data-sort="text">Regime</th>'
        '<th scope="col" data-sort="text">Status and scope</th>'
        '<th scope="col" data-sort="text">Problem and brief statement</th>'
        "</tr></thead>\n"
        f"<tbody>{body}</tbody>\n</table>\n</div>\n</div>\n"
        f"{pops}"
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
            refs.append(_repo_link(str(row["review_artifact"]), "Review"))
        refs.extend(_repo_link(str(ref)) for ref in row.get("repo_refs", []))
        ref_html = f'<div class="site-cell-quiet">{" \u00b7 ".join(refs)}</div>' if refs else ""
        claim_html = _format_plain_scripts(str(row["claim"]), self_id=eid)
        rows_html.append(
            f'<tr id="{_esc(eid)}">'
            f"<td>{_status_chip(status, _ERRATUM_LABELS[status])}</td>"
            f"<td><strong>{_format_plain_scripts(str(row['subject']), self_id=eid)}</strong>"
            f'<div class="site-cell-quiet">{claim_html}</div></td>'
            f"<td>{_format_plain_scripts(str(row['finding']), self_id=eid)}{ref_html}</td>"
            f'<td class="site-asym-authors">'
            f"{_esc(_authors_year(row['corrected_by'], row.get('year')))}</td>"
            "</tr>"
        )
    body = "".join(rows_html)
    return (
        '<div class="site-wide">\n<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-table">\n'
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
    asym, gen, questions_doc = load_registers()
    cases = load_cases()
    return {
        "FRONTIER_CARDS": executive_frontier_cards(),
        "PHASE_DIAGRAM": phase_diagram_svg(),
        "W_SQUEEZE_PLOT": w_exponent_squeeze_svg(asym),
        "W_TABLE": waste_bounds_table(asym),
        "CSTAR_CROSSOVER_PLOT": cstar_crossover_svg(cases),
        "CSTAR_STAIRCASE": cstar_staircase_table(cases),
        "CSTAR_TABLE": deficiency_bounds_table(asym),
        "FIXED_DEFICIT_TABLE": fixed_deficit_table(asym),
        "ROW_ANATOMY_PLOT": row_anatomy_svg(cases, k=17),
        "ABOVE_INTEGER_TABLE": above_integer_table(asym),
        "SN_THEOREMS_TABLE": sn_theorems_table(gen),
        "PENDING_INTAKE": pending_intake_block(asym),
        "GENERAL_THEOREMS_TABLE": general_theorems_table(gen),
        "RELATED_ADJACENT_RESULTS": adjacent_related_block(asym),
        "OPEN_QUESTIONS_TABLE": open_questions_table(questions_doc, cases, asym=asym, gen=gen),
        "ERRATA_TABLE": errata_table(gen),
        "ARROW_RIGHT": overview_sections.arrow_icon("right"),
    }
