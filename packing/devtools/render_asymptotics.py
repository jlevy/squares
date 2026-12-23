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
from decimal import Decimal, InvalidOperation
from functools import lru_cache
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
RESULTS_YAML = overview_data.RESULTS

INPUTS: tuple[Path, ...] = (
    Path(__file__).resolve(),
    ASYMPTOTIC_YAML,
    GENERAL_YAML,
    QUESTIONS_YAML,
    RESULTS_YAML,
)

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

#: Certified Ryu v1.1 (A-023) Theorem 1.1 upper-envelope tiers: (k_min, C_i, a_i).
_RYU_V11_ENVELOPE_TIERS: tuple[tuple[float, float, float], ...] = (
    (2.48e12, 42.09, 0.05),
    (2.95e12, 41.78, 0.047),
    (5.22e12, 41.19, 0.04),
    (3.4e26, 40.62, 1.4e-5),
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
_CMD_RE = re.compile(r"\\([A-Za-z]+)")
_NUMBER_RE = re.compile(r"[0-9]+(?:\.[0-9]+)?")
_FRAC_COMMANDS: frozenset[str] = frozenset({"frac", "tfrac", "dfrac"})
_MULTIPLICATIVE_COMMANDS: frozenset[str] = frozenset(
    {
        "sqrt",
        "lfloor",
        "lceil",
        "left",
        "bigl",
        "Bigl",
        "sin",
        "cos",
        "tan",
        "log",
        "ln",
        "exp",
        "min",
        "max",
        "sup",
        "inf",
        "operatorname",
        "mathrm",
        "mathit",
        "mathbf",
        "mathcal",
        "mathbb",
        "alpha",
        "beta",
        "gamma",
        "delta",
        "epsilon",
        "varepsilon",
        "theta",
        "kappa",
        "lambda",
        "mu",
        "nu",
        "pi",
        "rho",
        "sigma",
        "tau",
        "phi",
        "chi",
        "psi",
        "omega",
        "Delta",
        "Theta",
        "Omega",
        "Sigma",
        "Pi",
    }
)
_EDGE_SPACE_PREFIX_RE = re.compile(r"^(?:\s|\\[,:;! ]|\\q?quad\b)+")
_EDGE_SPACE_SUFFIX_RE = re.compile(r"(?:\s|\\[,:;! ]|\\q?quad\b)+$")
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
    r"(?P<result>\bT-\d{3}\b)"
    r"|(?P<reg>\b[AGEQ]-\d{3}\b)"
    r"|(?P<case>\bn-0*(?P<case_n>[1-9]\d{0,3})\.md\b)"
    r"|(?P<issue>(?<!\w)#(?P<issue_n>\d{3,4})\b)"
)


@lru_cache(maxsize=1)
def _registered_result_ids() -> frozenset[str]:
    """Return every registered ``T-NNN`` ID in ``packing/frontier/results.yaml``."""
    data = safe_load(RESULTS_YAML.read_text(encoding="utf-8"))
    if not isinstance(data, Mapping):
        return frozenset()
    rows = data.get("results", ())
    return frozenset(
        str(row["id"]) for row in rows if isinstance(row, Mapping) and row.get("id")
    )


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
    """HTML-escape plain prose, convert ASCII TeX scripts, and auto-link site references."""
    escaped = _esc(text)
    escaped = _BRACED_SUP_RE.sub(r"<sup>\1</sup>", escaped)
    escaped = _BRACED_SUB_RE.sub(r"<sub>\1</sub>", escaped)
    escaped = _SIMPLE_EXP_RE.sub(r"\1<sup>\2</sup>", escaped)
    formatted = _SIMPLE_SUB_RE.sub(r"\1<sub>\2</sub>", escaped)
    return _link_prose_refs(formatted, self_id=self_id) if link_refs else formatted


def _read_braced(text: str, pos: int) -> tuple[str, int] | None:
    """Read a balanced ``{...}`` group starting at or after ``pos`` (skipping whitespace)."""
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n or text[pos] != "{":
        return None
    depth = 0
    i = pos
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n and text[i + 1] in "{}\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[pos + 1 : i], i + 1
        i += 1
    return None


def _has_top_level_add_sub(expr: str) -> bool:
    """Return True iff ``expr`` contains a binary ``+`` or ``-`` at delimiter depth 0."""
    brace = 0
    paren = 0
    bracket = 0
    seen_atom = False
    prev_nonspace = ""
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch == "\\" and i + 1 < n:
            m = _CMD_RE.match(expr, i)
            if m:
                i = m.end()
                seen_atom = True
                prev_nonspace = m.group(0)
                continue
            i += 2
            seen_atom = True
            prev_nonspace = expr[i - 2 : i]
            continue
        if ch == "{":
            brace += 1
        elif ch == "}":
            brace = max(0, brace - 1)
        elif ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            bracket = max(0, bracket - 1)
        elif (
            brace == 0
            and paren == 0
            and bracket == 0
            and ch in "+-"
            and seen_atom
            and prev_nonspace not in ("(", "[", "{", ",", "+", "-", "=")
        ):
            return True
        if not ch.isspace():
            seen_atom = True
            prev_nonspace = ch
        i += 1
    return False


def _match_delimited_pair(expr: str, open_tok: str, close_tok: str) -> int | None:
    """Return end index after a matching ``open_tok`` ... ``close_tok`` pair at index 0."""
    if not expr.startswith(open_tok):
        return None
    depth = 0
    i = 0
    n = len(expr)
    while i < n:
        if expr.startswith(open_tok, i):
            depth += 1
            i += len(open_tok)
            continue
        if expr.startswith(close_tok, i):
            depth -= 1
            i += len(close_tok)
            if depth == 0:
                return i
            continue
        if expr[i] == "\\" and i + 1 < n and expr[i + 1] in "{}\\":
            i += 2
            continue
        i += 1
    return None


def _is_tight_denominator_atom(expr: str) -> bool:
    """Return True iff ``expr`` binds tightly enough as an unparenthesized slash denominator."""
    s = expr.strip()
    if not s:
        return False
    end: int | None = None
    if s[0] == "(":
        end = _match_delimited_pair(s, "(", ")")
    elif s.startswith(r"\lfloor"):
        end = _match_delimited_pair(s, r"\lfloor", r"\rfloor")
    elif s.startswith(r"\lceil"):
        end = _match_delimited_pair(s, r"\lceil", r"\rceil")
    elif s.startswith(r"\sqrt"):
        pos = len(r"\sqrt")
        if pos < len(s) and s[pos] == "[":
            close_sq = s.find("]", pos + 1)
            if close_sq == -1:
                return False
            pos = close_sq + 1
        braced = _read_braced(s, pos)
        end = braced[1] if braced is not None else None
    elif (num_m := _NUMBER_RE.match(s)) is not None:
        end = num_m.end()
    elif s[0].isalpha():
        end = 1
    elif (cmd_m := _CMD_RE.match(s)) is not None and cmd_m.group(1) not in _FRAC_COMMANDS:
        end = cmd_m.end()

    if end is None:
        return False

    # Allow tight trailing superscript/subscript attachments like (2k)^{1/3} or k^{3/5}.
    n = len(s)
    while end < n and s[end] in "^_":
        pos = end + 1
        if pos >= n:
            return False
        if s[pos] == "{":
            braced = _read_braced(s, pos)
            if braced is None:
                return False
            end = braced[1]
        else:
            end = pos + 1
    return end == n


def _followed_by_implicit_mult(tex: str, pos: int) -> bool:
    """Return True iff ``tex[pos:]`` begins with an exponent or implicit factor."""
    n = len(tex)
    i = pos
    while i < n:
        if tex[i].isspace():
            i += 1
            continue
        if tex[i] == "\\" and i + 1 < n and tex[i + 1] in ",:;! ":
            i += 2
            continue
        break
    if i >= n:
        return False
    ch = tex[i]
    if ch == "^":
        return True
    if ch in "+-=<>.,;:?!)]}&":
        return False
    if ch == "\\":
        m = _CMD_RE.match(tex, i)
        if m is None:
            return False
        return m.group(1) in _MULTIPLICATIVE_COMMANDS
    return ch.isalnum() or ch in "(["


def inline_table_math(tex: str) -> str:
    """Rewrite stacked ``\\frac``/``\\tfrac``/``\\dfrac`` commands into inline solidus form."""
    out: list[str] = []
    i = 0
    n = len(tex)
    while i < n:
        if tex[i] == "\\":
            m = _CMD_RE.match(tex, i)
            if m and m.group(1) in _FRAC_COMMANDS:
                first = _read_braced(tex, m.end())
                if first is not None:
                    second = _read_braced(tex, first[1])
                    if second is not None:
                        num = inline_table_math(first[0].strip())
                        den = inline_table_math(second[0].strip())
                        num_str = f"({num})" if _has_top_level_add_sub(num) else num
                        den_str = den if _is_tight_denominator_atom(den) else f"({den})"
                        frag = f"{num_str}/{den_str}"
                        if _followed_by_implicit_mult(tex, second[1]):
                            frag = f"({frag})"
                        out.append(frag)
                        i = second[1]
                        continue
        out.append(tex[i])
        i += 1
    return "".join(out)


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


#: Concise, single-line inline-slash formulas for table cells; full multi-clause and stacked
#: display-math equations live in each row's native full-measure detail popover.
_TABLE_FORMULA_OVERRIDES: dict[str, str] = {
    "A-005": r"W(x) = O(x^{3/5})",
    "A-013": r"W(k + 1/2) \ge c\,k^{3/5}",
    "A-017": r"c^*(k) \le k - 1 - F(k) \approx (19/21)k \ (k \ge 15)",
    "A-023": r"c^*(k) < 40.62\,k^{3/8} + 1.4\times 10^{-5}",
    "A-024": r"c^*(K) \le \lceil 25 K^{3/8}\rceil - 2 \ (\forall K \ge 2)",
    "A-025": r"W(x) = \Theta(W^*(x))",
    "A-028": r"\delta_k < 3/(2k)^{1/3} + 3/(2k)^{2/3} \ (n_2 \le 43)",
    "A-029": r"\delta_k = O(k^{-2/5})",
    "A-030": r"\delta_k \ge 1/(2k - 1) - O(k^{-3})",
    "A-031": r"\delta_k \ge c\,k^{-1/2}",
    "G-001": r"s(N) \ge 1/2 + \sqrt{N - \lfloor\sqrt{N}\rfloor + 1/4} > \sqrt{N}",
    "G-002": r"s(N) \ge k + \sup\{\delta \in (0, 1] : (k + \delta)^2 - 4S^*(\delta) < N\}",
    "G-003": r"W(k + 1/2) \ge 25/4,\; s(k^2 + k - 5) > k + 1/2",
    "G-004": (
        r"s(n) \ge \min\bigl(n/\lfloor\sqrt{n}\rfloor,\, "
        r"2\sqrt{2}\,n/(2n/\lceil\sqrt{n}\rceil + \lfloor\sqrt{n}\rfloor)\bigr)"
    ),
    "G-005": r"s(k^2 + \lceil ck\rceil) - k \to c/2; \ s(n) - \sqrt{n} = O(n^{-1/5})",
    "G-006": r"m \le n \implies s(m) \le s(n); \ s(n) > \sqrt{n}",
    "G-007": r"s(n + 2\lfloor s(n)\rfloor + 1) \le s(n) + 1",
    "G-009": r"\delta((R_x + 1, R_y), m + R_y - 1) \ge \delta((R_x, R_y), m)",
    "G-010": r"s(a^2 + a + 3 + \lfloor(a-1)\sqrt{2}\rfloor) \le a + 1 + 1/\sqrt{2}",
    "G-011": r"s(2a^2 + 4a + b^2 + 1) \le a + 3/2 + b/\sqrt{2}",
    "G-012": r"\text{Feasible space closed; } s(n) \text{ attained for all } n \ge 1.",
    "G-013": r"s(n) \in \overline{\mathbb{Q}}\text{; finitely many local minima at fixed } n.",
    "G-014": (
        r"\operatorname{Gal}(s(17)/\mathbb{Q}) = S_{18}\text{; records reach } "
        r"S_{26910} \ (n = 304)."
    ),
    "G-015": r"\text{Second-order rigidity at } n = 5, 40\text{; local isolation at } n = 28.",
    "G-016": (
        r"\mathcal{M}_{11}/(D_4 \times S_{11}) \cong \{\mathrm{pt}\}; \ "
        r"\mathcal{M}_{17}/(D_4 \times S_{17}) \cong D^6"
    ),
    "G-017": (
        r"\text{Contacts } \le 2n - 2 \text{ (homothetic), } 2n - 1 \text{ (rotated); } "
        r"H_j[C(n;p,q)] = 0 \text{ above threshold.}"
    ),
    "G-018": (
        r"\nu_\circ(L) = \tau_\circ(L) = \tau_{\mathrm{fin}}(L) "
        r"= \tau_{\mathrm{ac}}(L) = \nu_{\mathrm{ae}}(L)"
    ),
    "G-019": r"L_*(11) \approx 3.8288 < s(11); \ s_{\mathrm{torus}}(11) \le 11/3 < s(11)",
    "G-020": (
        r"\text{Fixed angles reduce packing to an LP; } "
        r"s_{0,45}(11) = 2 + (4/3)\sqrt{2} > s(11)."
    ),
    "G-021": r"C(x) \le (16\sqrt{2} + 38)\,x^{5/8}",
    "G-022": r"\pi(U_n) \lesssim (2/\sqrt{3})\,n^2; \ \tau \le 6\nu, \ \chi \le 6\Delta",
    "G-023": (
        r"\text{Rectangles: 64-rectangle counterexample (gap } 5/2\text{); squares: } "
        r"\tau \le 2\nu - 1 \text{ open.}"
    ),
    "G-024": r"\nu(a, b) \le ab - 7 \ (a, b \ge 14)",
    "G-025": r"s(30) < 6 \implies \ge 13 \text{ centres within } < 497/400 \text{ of a wall}",
    "Q-001": r"W(x) = O(x^{1/2})",
    "Q-002": r"W(x) = o(x^{3/5}), \; O(x^{3/5-c}), \; W(N + 1/2) \gg N^{1/2+c}",
    "Q-003": r"c^*(k) \to \infty \text{ (} s(k^2 - c) = k \text{ for large } k\text{)}",
    "Q-004": (
        r"\text{Explicit } c > 0, k_0 \text{ with } W(k + 1/2) \ge c\,k^{3/5} \ (k \ge k_0)"
    ),
    "Q-005": r"\text{Explicit, verified } W(x) \le C\,x^{3/5} \ (x \ge x_0)",
    "Q-006": r"\text{Does } W(k + r)/k^{3/5} \text{ converge for } r \in (0, 1)?",
    "Q-007": (
        r"\text{Trapezoid waste } O(x^{1-\gamma/2})\text{, path-waste, tilt } "
        r"10^{-10} \to o(1)"
    ),
    "Q-008": r"C(x) = O(x^{3/5}) \text{ and } C(x) = \Theta(W(x))?",
    "Q-009": r"\nu(a, b) < ab - \Delta(a) - \Delta(b) \text{ for large } a, b?",
    "Q-010": (
        r"\text{Explicit } c^*(k) \ge c\,k^{3/8}\text{; does } "
        r"c^*(k)/k^{3/8} \text{ converge?}"
    ),
    "Q-011": r"c^*(k + 1) \ge c^*(k) \ (\forall k \ge 1)",
    "Q-012": r"c^*(k + 1) \le c^*(k) + 1 \ (\forall k \ge 1)",
    "Q-013": r"\text{Which } k \in \{4, 6, 7, 8, 9\} \text{ satisfy } s(k^2 - k) = k?",
    "Q-014": (
        r"\text{Decide } s(12)\text{, small-}k\text{ cases } c = 6, 7"
        r"\text{; attack } c = 8\text{; replay backlog.}"
    ),
    "Q-015": (
        r"\text{Exponent } \beta \text{ in } \delta_k = \Theta(k^{-\beta}) "
        r"\text{ and shelf } [k, k + \delta_k)"
    ),
    "Q-016": (
        r"\text{Smallest } k \text{ with } s(k^2 + 1) \le k + 1/2 "
        r"\text{ (breaking } 5/\sqrt{2} - 3\text{)}"
    ),
    "Q-017": r"\exists\, n \ge 1 \text{ with } s(n) = s(n + 1) \notin \mathbb{Z}?",
    "Q-018": r"\text{Finitely many plateaus, bounded length } L\text{, or finite per } \beta?",
    "Q-019": (
        r"\text{Finite template list? Explicit } O(k^\kappa) \ (\kappa < 1) "
        r"\text{ beating Göbel below } n = 2043?"
    ),
    "Q-020": (
        r"\text{Does } \deg_{\mathbb{Q}}(s(n)) \to \infty?"
        r"\text{ Any rational non-integer optimum?}"
    ),
    "Q-021": r"\text{With } \le m \text{ angles, is } W_m(k + \beta) = \Omega(k)?",
    "Q-022": r"s(n) \notin \mathbb{Z} \implies s(k^2 n) < k\,s(n) \ (k \ge 2)",
    "Q-023": r"\text{Free-motion plateau optima, alternative growth, asymmetry/stability?}",
    "Q-024": (
        r"\text{Zero 2025"
        "\u2013"
        r"2026 asymptotic theorems have V4/C4 review; replays pending.}"
    ),
    "Q-025": (
        r"f(k^2 + 1) = k \text{ (disproved at } n = 17"
        r"\text{); when does } f(n + 1) = f(n)?"
    ),
    "Q-026": (
        r"\text{Is } c^*(a, b) \text{ monotone in } a, b?"
        r"\text{ Does } s_3(k^3 - c) = k \text{ for large } k?"
    ),
    "Q-027": (
        r"\pi(U_n) \sim (2/\sqrt{3})\,n^2?"
        r"\text{ Wegner"
        "\u2019"
        r"s } \tau \le 2\nu - 1 \text{ for squares?}"
    ),
}

#: Full-size ``\displaystyle`` popover equations for every stacked-fraction row
#: (all 19 ``\frac``/``\tfrac`` register rows plus ``Q-006``/``Q-010`` limit quotients):
#: ``(prefix_tex, display_tex, suffix_tex)``.
_POPOVER_DISPLAY_OVERRIDES: dict[str, tuple[str, str, str]] = {
    "A-013": (
        "",
        (
            r"W\!\left(k + \frac{1}{2}\right) \ge c\,k^{3/5}, \qquad "
            r"W(x) \ge c\min(p, p^{3/5}) \quad (p = x\lVert x\rVert)"
        ),
        "",
    ),
    "A-017": (
        "",
        r"c^*(k) \le k - 1 - F(k) \approx \frac{19}{21}k \qquad (k \ge 15)",
        "",
    ),
    "A-028": (
        "",
        (
            r"\delta_k < \frac{3}{(2k)^{1/3}} + \frac{3}{(2k)^{2/3}} "
            r"\quad (\forall k \ge 1), \qquad n_2 \le 43"
        ),
        "",
    ),
    "A-029": (
        "",
        (
            r"\delta_k = O(k^{-2/5}), \qquad "
            r"s(k^2 + m) - k \le \frac{m}{2k} + O(k^{-2/5})"
        ),
        "",
    ),
    "A-030": ("", r"\delta_k \ge \frac{1}{2k - 1} - O(k^{-3})", ""),
    "G-001": (
        "",
        r"s(N) \ge \frac{1}{2} + \sqrt{N - \lfloor\sqrt{N}\rfloor + \frac{1}{4}} > \sqrt{N}",
        r"\text{For every non-square } N \ge 8.",
    ),
    "G-003": (
        "",
        (
            r"W\!\left(k + \frac{1}{2}\right) \ge \frac{25}{4} \quad\text{and}\quad "
            r"s(k^2 + k - 5) > k + \frac{1}{2} \qquad (k \ge 6)"
        ),
        "",
    ),
    "G-004": (
        "",
        (
            r"s(n) < \lceil\sqrt{n}\rceil \implies s(n) \ge "
            r"\min\!\left(\frac{n}{\lfloor\sqrt{n}\rfloor},\; "
            r"\frac{2\sqrt{2}\,n}{2n/\lceil\sqrt{n}\rceil + \lfloor\sqrt{n}\rfloor}\right)"
        ),
        "",
    ),
    "G-005": (
        "",
        (
            r"\lim_{k \to \infty}\bigl[s(k^2 + \lceil c k\rceil) - k\bigr] = \frac{c}{2} "
            r"\ (0 < c < 2), \qquad s(n) - \sqrt{n} = O(n^{-1/5})"
        ),
        "",
    ),
    "G-010": (
        "",
        (
            r"\begin{aligned} "
            r"s\bigl(a^2 + a + 3 + \lfloor(a-1)\sqrt{2}\rfloor\bigr) "
            r"&\le a + 1 + \frac{1}{\sqrt{2}} \quad (a \ge 1), \\ "
            r"s\bigl(2a(a+1)+b^2\bigr) &\le a + 1 + \frac{b}{\sqrt{2}} "
            r"\quad \left(a - 1 < \frac{b}{\sqrt{2}} < a + 1\right)."
            r"\end{aligned}"
        ),
        "",
    ),
    "G-011": (
        "",
        (
            r"s(2a^2 + 4a + b^2 + 1) \le a + \frac{3}{2} + \frac{b}{\sqrt{2}} \qquad "
            r"\left(a - \frac{1}{2} \le \frac{b}{\sqrt{2}} \le a + \frac{1}{2}\right)"
        ),
        "",
    ),
    "G-019": (
        "",
        (
            r"\begin{aligned} "
            r"L_*(11) &\approx 3.8288 < s(11) \approx 3.8771, \\ "
            r"s_{\mathrm{torus}}(11) &\le \frac{11}{3} < s(11), \qquad "
            r"s_{\mathrm{torus}}(17) \le 4.25 < s(17)."
            r"\end{aligned}"
        ),
        "",
    ),
    "G-020": (
        r"\text{Fixed angles + separating axes reduce side minimization to an LP:}",
        r"s_{0,45}(11) = 2 + \frac{4}{3}\sqrt{2} > s(11).",
        "",
    ),
    "G-022": (
        "",
        (
            r"\begin{aligned} "
            r"\pi(U_n) &= n^2 \ (n \le 7), \qquad "
            r"\pi(U_n) \lesssim \frac{2}{\sqrt{3}}\,n^2, \\ "
            r"\tau &\le 6\nu \ \text{(unit)}, \quad \tau \le 10\nu \ \text{(varying)}, "
            r"\quad \chi \le 6\Delta."
            r"\end{aligned}"
        ),
        "",
    ),
    "G-025": (
        (
            r"\text{If } s(30) < 6\text{, then } \ge 13 "
            r"\text{ unit-square centres lie within distance}"
        ),
        r"< \frac{497}{400}",
        r"\text{of a container wall.}",
    ),
    "Q-002": (
        "",
        (
            r"\begin{aligned} "
            r"W(x) &= o(x^{3/5}) \ \text{(Ch. 1)}, \qquad "
            r"W(x) = O(x^{3/5-c}) \ \text{(Ch. 2)}, \\ "
            r"W\!\left(N + \frac{1}{2}\right) &\gg N^{1/2+c} \ \text{(Ch. 3)}."
            r"\end{aligned}"
        ),
        "",
    ),
    "Q-004": (
        r"\text{Find an explicit } c > 0 \text{ and threshold } k_0 \text{ with}",
        r"W\!\left(k + \frac{1}{2}\right) \ge c\,k^{3/5} \qquad (\forall k \ge k_0).",
        "",
    ),
    "Q-006": (
        r"\text{Does the rescaled waste limit}",
        r"\lim_{k \to \infty} \frac{W(k + r)}{k^{3/5}}",
        r"\text{exist for } r \in (0, 1)\text{, and how does it depend on } r?",
    ),
    "Q-010": (
        (
            r"\text{Find an explicit } c > 0 \text{ with } c^*(k) \ge c\,k^{3/8} \ (k \ge k_0)"
            r"\text{, and decide whether}"
        ),
        r"\lim_{k \to \infty} \frac{c^*(k)}{k^{3/8}}",
        r"\text{exists.}",
    ),
    "Q-016": (
        r"\text{Determine the smallest } k \text{ with}",
        r"s(k^2 + 1) \le k + \frac{1}{2}",
        r"\text{and where tilted strips break the } 5/\sqrt{2} - 3 \text{ plateau.}",
    ),
    "Q-027": (
        r"\text{Does}",
        r"\pi(U_n) \sim \frac{2}{\sqrt{3}}\,n^2?",
        (
            r"\text{Does Wegner"
            "\u2019"
            r"s } \tau \le 2\nu - 1 \text{ hold for axis-parallel squares?}"
        ),
    ),
}

#: Crisp one-line plain-HTML headlines for long A-rows so popovers open cleanly without
#: dumping 300-character raw ASCII paragraphs into `.site-popover-value`.
_POPOVER_BOUND_TITLES: dict[str, str] = {
    "A-009": "k<sup>2</sup> \u2212 M(k) \u2265 0.033 ln k",
    "A-010": "k<sup>2</sup> \u2212 M(k) \u2265 0.1 k<sup>1/4</sup>",
    "A-011": "k<sup>2</sup> \u2212 M(k) \u2265 0.06285 k<sup>1/3</sup> (piecewise)",
    "A-012": "k<sup>2</sup> \u2212 M(k) \u2265 0.0353 ln k",
    "A-013": "W(k + 1/2) \u2265 c k<sup>3/5</sup>",
    "A-014": "c*(k) \u2265 c k<sup>3/8</sup>",
    "A-015": "W(L) \u2265 c<sub>\u03b4</sub> L<sup>5/9</sup>",
    "A-017": "c*(k) \u2264 k \u2212 1 \u2212 F(k) \u2248 (19/21)k",
    "A-018": "c*(k) \u2264 8\u2308\u221a(k \u2212 4)\u2309 \u2212 1",
    "A-019": "c*(k) \u2264 4\u2308\u221a(2k \u2212 7)\u2309 \u2212 1",
    "A-020": "c*(k) \u2264 \u2308\u221a(32k)\u2309",
    "A-021": "c*(k) < 20.668 k<sup>2/5</sup> + 0.623",
    "A-022": "c*(k) < 43.06 k<sup>3/8</sup> + 2\u00d710<sup>\u22125</sup>",
    "A-023": "c*(k) < 40.62 k<sup>3/8</sup> + 1.4\u00d710<sup>\u22125</sup> (tier A5)",
    "A-024": "c*(K) \u2264 \u230825 K<sup>3/8</sup>\u2309 \u2212 2",
    "A-025": "Good-squares reduction: W(x) = \u0398(W*(x))",
    "A-028": (
        "\u03b4<sub>k</sub> < 3/(2k)<sup>1/3</sup> + 3/(2k)<sup>2/3</sup> "
        "(n<sub>2</sub> \u2264 43)"
    ),
    "A-029": "\u03b4<sub>k</sub> = O(k<sup>\u22122/5</sup>)",
    "A-030": "\u03b4<sub>k</sub> \u2265 1/(2k \u2212 1) \u2212 O(k<sup>\u22123</sup>)",
    "A-031": "\u03b4<sub>k</sub> \u2265 c k<sup>\u22121/2</sup>",
}


def _table_formula_html(rid: str, raw_tex: str) -> str:
    """Render a compact, inline-slash formula (or prose + inline math) for a table cell."""
    tex = _TABLE_FORMULA_OVERRIDES.get(rid, raw_tex)
    return _split_text_math_html(tex, inline_fracs=True)


#: Plain-English popover restatements for non-fraction rows whose YAML ``statement`` uses
#: arrow notation (avoiding redundant inline KaTeX duplication while keeping zero typed arrows
#: outside KaTeX per ``test_no_arrow_on_a_site_page_is_a_typed_character``).
_POPOVER_PROSE_OVERRIDES: dict[str, str] = {
    "Q-003": (
        "As <em>k</em> grows without bound, <em>c</em>*(<em>k</em>) diverges: for every "
        "<em>c</em> \u2265 1, <em>s</em>(<em>k</em><sup>2</sup> \u2212 <em>c</em>) = "
        "<em>k</em> for all sufficiently large <em>k</em>."
    ),
    "Q-011": (
        "For all <em>k</em> \u2265 1, <em>c</em>*(<em>k</em> + 1) \u2265 "
        "<em>c</em>*(<em>k</em>); equivalently, "
        "<em>s</em>(<em>k</em><sup>2</sup> \u2212 <em>c</em>) = <em>k</em> implies "
        "<em>s</em>((<em>k</em> + 1)<sup>2</sup> \u2212 <em>c</em>) = <em>k</em> + 1."
    ),
    "Q-020": (
        "Does the algebraic degree deg<sub>\u211a</sub>(<em>s</em>(<em>n</em>)) grow without "
        "bound along <em>s</em>(<em>n</em>) \u2209 \u2124? Is there a last square-root-only "
        "optimum or any rational non-integer optimum?"
    ),
    "Q-022": (
        "Whenever <em>s</em>(<em>n</em>) \u2209 \u2124, strict sub-multiplicativity "
        "<em>s</em>(<em>k</em><sup>2</sup>\u2009<em>n</em>) < <em>k</em>\u2009"
        "<em>s</em>(<em>n</em>) holds for every <em>k</em> \u2265 2."
    ),
}


def _popover_statement_html(rid: str, raw_tex: str) -> str:
    """Render a full statement inside a popover using display math for stacked-fraction rows."""
    if (prose := _POPOVER_PROSE_OVERRIDES.get(rid)) is not None:
        return prose
    override = _POPOVER_DISPLAY_OVERRIDES.get(rid)
    if override is not None:
        prefix, display_tex, suffix = override
        bits: list[str] = []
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


def _short_bound_title(rid: str, raw_bound: str) -> str:
    """Return a clean one-line plain-HTML headline for an A-row popover."""
    if rid in _POPOVER_BOUND_TITLES:
        return _POPOVER_BOUND_TITLES[rid]
    return _format_plain_scripts(raw_bound)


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
    elif status in ("pending_intake", "pending_review", "partial", "reported"):
        attr = ' data-status="recorded"'
    elif status in ("erroneous", "disproved", "refuted"):
        attr = ' data-status="incomplete"'
    else:
        attr = ""
    return f'<span class="site-chip site-asym-chip{wrap}"{attr}>{_esc(label)}</span>'


def _result_links(result_ids: Sequence[str] | None) -> str:
    if not result_ids:
        return ""
    links = [f'<a href="result/{_esc(rid.lower())}.html">{_esc(rid)}</a>' for rid in result_ids]
    return "Results: " + ", ".join(links)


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
                "packing_le": upper_c,
                "exact": proved_c == upper_c,
                "boundary_n": boundary_n,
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
    """Compute live verified lower bound on n_2 = min{k : s(k^2 + 1) <= k + 1/2}."""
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
    asym: Mapping[str, Any] | None, gen: Mapping[str, Any] | None
) -> dict[str, int]:
    """Count 2025-2026 square-packing wave entries across mutually exclusive rating buckets."""
    total = 0
    v4_c4 = 0
    v3_c3 = 0
    v3_c2 = 0
    v3_c1_analytic = 0
    replay_pending = 0
    unrated = 0
    rows: list[Mapping[str, Any]] = []
    if asym:
        for section in (
            "upper_bounds",
            "lower_bounds",
            "deficiency_upper_bounds",
            "above_integer_bounds",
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
        rungs = row.get("rungs")
        is_wave = (isinstance(year, int) and year >= 2025) or (
            year is None and isinstance(rungs, Mapping) and int(row.get("deficit", 0)) >= 1
        )
        if not is_wave:
            continue
        total += 1
        if isinstance(rungs, Mapping):
            v = int(rungs.get("V", 0))
            c = int(rungs.get("C", 0))
            if v >= 4 and c >= 4:
                v4_c4 += 1
            elif v >= 3 and c >= 3:
                v3_c3 += 1
            elif v >= 3 and c == 2:
                v3_c2 += 1
            elif v >= 3 and c == 1:
                v3_c1_analytic += 1
            else:
                replay_pending += 1
        else:
            unrated += 1
    return {
        "total": total,
        "v4_c4": v4_c4,
        "v3_c3": v3_c3,
        "v3_c2": v3_c2,
        "v3_c1_analytic": v3_c1_analytic,
        "replay_pending": replay_pending,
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
    """Figure 1: One-Cycle Phase Diagram across x in [k, k + 1] linking W, c*, and s."""
    x0, x1 = 76.0, 712.0
    y0, y1 = 232.0, 42.0

    def sx(t: float) -> float:
        return x0 + t * (x1 - x0)

    def sy(val: float) -> float:
        return y0 - val * (y0 - y1)

    # Smooth normalized arch: val(0) = 0, val(0.08) = 0.14, val(0.5) = 0.88, val(1) = 0.36.
    u_half = (0.5 - 0.08) / 0.92
    base_half = 0.14 + 0.22 * u_half
    amp = (0.88 - base_half) / (math.sin(math.pi * u_half) ** 0.85)

    curve_pts: list[str] = []
    for i in range(81):
        t = i / 80
        if t <= 0.08:
            val = 0.14 * (t / 0.08)
        else:
            u = (t - 0.08) / 0.92
            val = 0.14 + 0.22 * u + amp * (math.sin(math.pi * u) ** 0.85)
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
            jump_y + 22,
            "Actor 2: c*(k+1) + 1 = \u0398(k^(3/8))",
            anchor="end",
        ),
        _svg_text(
            "asym-annot-muted",
            x1 - 12,
            jump_y + 37,
            "Left-limit jump as x \u2192 (k+1)\u207b",
            anchor="end",
        ),
    ]
    caption = (
        f"<strong>Figure 1 \u2014 One integer cycle {_math('x \\in [k, k+1]')}.</strong> "
        "Uniform waste lower bounds vanish at both integer endpoints, producing three "
        f"distinct asymptotic regimes: the just-above-integer grid shelf "
        f"{_math('\\delta_k = s(k^2 + 1) - k')} (Actor 3), the interior peak "
        f"{_math('W(k + 1/2) = \\Theta(k^{3/5})')} (Actor 1), and the left-hand "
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
    x0, x1 = 96.0, 714.0
    y0, y1 = 248.0, 34.0
    y_min, y_max = 0.48, 0.66
    year_min, year_max = 1974.0, 2027.0

    def sx(yr: float) -> float:
        return x0 + (yr - year_min) / (year_max - year_min) * (x1 - x0)

    def sy(exp: float) -> float:
        return y0 - (exp - y_min) / (y_max - y_min) * (y0 - y1)

    upper_points: list[tuple[str, float, float, bool]] = []
    for row in canonical_asymptotic_rows(asym, "upper_bounds"):
        rid = str(row["id"])
        raw_yr = row.get("year")
        if raw_yr is not None:
            yr = float(raw_yr)
        elif rid in _UNDATED_PLOT_YEARS:
            yr = _UNDATED_PLOT_YEARS[rid]
        else:
            continue
        exp = float(row["exponent"])
        erroneous = row.get("status") == "erroneous" or row.get("standing") == "erroneous"
        upper_points.append((rid, yr, exp, erroneous))

    # Monotone running-minimum upper envelope (ordered by year ascending, exp descending).
    valid_up = sorted(
        ((yr, exp) for _, yr, exp, err in upper_points if not err),
        key=lambda item: (item[0], -item[1]),
    )
    up_step_pts: list[str] = []
    best_up: float | None = None
    for yr, exp in valid_up:
        if best_up is None:
            best_up = exp
            up_step_pts.append(f"{sx(yr):.1f},{sy(best_up):.1f}")
        else:
            new_best = min(best_up, exp)
            up_step_pts.append(f"{sx(yr):.1f},{sy(best_up):.1f}")
            if new_best < best_up:
                best_up = new_best
                up_step_pts.append(f"{sx(yr):.1f},{sy(best_up):.1f}")

    # Lower-bound curve and markers driven directly from YAML lower_bounds (actor == "W").
    lower_points: list[tuple[str, float, float, str]] = []
    for row in canonical_asymptotic_rows(asym, "lower_bounds"):
        if row.get("actor") != "W":
            continue
        raw_yr = row.get("year")
        raw_exp = row.get("exponent")
        if raw_yr is None or not isinstance(raw_exp, (int, float)):
            continue
        authors = row.get("authors") or []
        short_author = (
            "Roth\u2013Vaughan"
            if len(authors) >= 2 and "Roth" in str(authors[0])
            else str(authors[0]).split()[-1]
            if authors
            else str(row["id"])
        )
        lower_points.append((str(row["id"]), float(raw_yr), float(raw_exp), short_author))
    lower_points.sort(key=lambda item: (item[1], item[2]))

    low_step_pts: list[str] = []
    best_low: float | None = None
    for _, yr, exp, _ in lower_points:
        if best_low is None:
            best_low = exp
            low_step_pts.append(f"{sx(yr):.1f},{sy(best_low):.1f}")
        else:
            new_best = max(best_low, exp)
            low_step_pts.append(f"{sx(yr):.1f},{sy(best_low):.1f}")
            if new_best > best_low:
                best_low = new_best
                low_step_pts.append(f"{sx(yr):.1f},{sy(best_low):.1f}")

    elems: list[str] = []
    for exp_tick, lbl, label_dy in (
        (0.50, "1/2 = 0.500", 0.0),
        (5 / 9, "5/9 = 0.556", 0.0),
        (0.60, "3/5 = 0.600", 0.0),
        (0.625, "5/8 = 0.625", 2.0),
        (7 / 11, "7/11 = 0.636", -2.0),
    ):
        yy = sy(exp_tick)
        elems.append(_svg_line("asym-grid", x0, yy, x1, yy))
        elems.append(
            _svg_text("asym-label-muted", x0 - 8, yy + 4 + label_dy, lbl, anchor="end")
        )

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

    for _, yr, exp, err in upper_points:
        xx, yy = sx(yr), sy(exp)
        if err:
            elems.append(_svg_circle("asym-dot-err", xx, yy, 5.5))
            elems.append(
                _svg_text(
                    "asym-annot-err",
                    xx - 8,
                    yy + 34,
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
                sy(7 / 11) - 10,
                "Erd\u0151s\u2013Graham (7/11)",
            ),
            _svg_text(
                "asym-annot-muted",
                sx(1977) + 8,
                sy(0.63397) + 15,
                "Montgomery (\u22641978)",
            ),
            _svg_text(
                "asym-annot-upper",
                sx(2009) - 8,
                sy(0.6306) - 10,
                "Chung\u2013Graham 2009",
                anchor="end",
            ),
            _svg_text(
                "asym-annot-upper",
                sx(2016),
                sy(0.625) - 12,
                "Wang\u2013Dong\u2013Li (5/8, explicit)",
                anchor="middle",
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
    frac_names = {0.5: "1/2", round(5 / 9, 5): "5/9", 0.6: "3/5"}
    for _, yr, exp, author in lower_points:
        xx, yy = sx(yr), sy(exp)
        elems.append(_svg_circle("asym-dot-lower", xx, yy, 4.8))
        exp_lbl = frac_names.get(round(exp, 5), f"{exp:.3f}")
        dx = 8.0 if yr < 2000 else -10.0
        anchor = "start" if yr < 2000 else "end"
        dy = -9.0 if exp < 0.59 else 15.0
        elems.append(
            _svg_text(
                "asym-annot-lower", xx + dx, yy + dy, f"{author} ({exp_lbl})", anchor=anchor
            )
        )

    caption = (
        f"<strong>Figure 2 \u2014 51-year exponent squeeze on "
        f"{_math('W(k + 1/2)')} (1975\u20132026).</strong> Upper bounds (green) "
        f"descend from {_math('7/11')} through Montgomery\u2019s unpublished "
        f"{_math('(3-\\sqrt{3})/2')} ({_math('\\le 1978')}) to {_math('3/5')} (hollow "
        f"marker: Chung\u2013Graham 2020 {_math('W_5')} flaw) and meet lower bounds "
        f"(scarlet) jumping from Roth\u2013Vaughan\u2019s {_math('1/2')} through "
        f"Bian\u2019s smooth-kernel {_math('5/9')} to Karaku\u015f\u2019s Lean-verified "
        f"{_math('3/5')}. The exponents match, while effective constants and peer review "
        "remain open."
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
    39: 35,
}


def _ceil_sqrt(n: int) -> int:
    root = math.isqrt(n)
    return root if root * root == n else root + 1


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


def cstar_crossover_svg() -> str:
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
        text: str,
        anchor: str = "start",
        leader_start: tuple[float, float] | None = None,
    ) -> list[str]:
        tx, ty = sx(target[0]), sy(target[1])
        label_x, label_y = label_pos
        lx, ly = label_pos if leader_start is None else leader_start
        return [
            _svg_line(leader_cls, lx, ly, tx, ty),
            _svg_circle(dot_cls, tx, ty, 2.6),
            _svg_text(annot_cls, label_x, label_y, text, anchor=anchor),
        ]

    # Upper envelope: exact integer values across every regime up to 10^27.
    # For k = 12..14 Arslanov's k - 1 (G-009) leads Daniel/Fang before Fang T-163 at k = 15.
    early_upper_pts = [
        (
            math.log10(k),
            math.log10(min(k - 1 if k >= 12 else 999, daniel_layers(k), fang_theorem_a(k))),
        )
        for k in (10, 11, 12, 13, 14)
    ]
    fang_pts = [
        (math.log10(k), math.log10(max(1, val))) for k, val in FANG_THEOREM_TWO_SAMPLES.items()
    ]
    df_ks = (40, 100, 316, 1000, 3162, 10_000, 31_623, 100_000, 145_265)
    daniel_fang_pts = [
        (math.log10(k), math.log10(min(daniel_layers(k), fang_theorem_a(k)))) for k in df_ks
    ]
    hosono_pts = [
        (math.log10(k), math.log10(wand125_theorem_1(k)))
        for k in (145_265, *(10**e for e in range(6, 28)))
    ]
    ryu_u_ks = (2.48e12, 2.95e12, 5.22e12, 1e16, 1e20, 1e24, 3.4e26, 1e27)
    ryu_u_pts = [(math.log10(k), math.log10(ryu_v11_upper(k))) for k in ryu_u_ks]

    # Lower curves projected strictly onto c*(k) = k^2 - M(k) - 1 (no max(1.0) floor).
    lk_log1 = math.log10(math.exp(1.0 / 0.0353))
    lk_log2 = math.log10(math.exp(2.0 / 0.0353))
    ryu_log_pts = [
        (lk_log1, math.log10(1.0)),
        (lk_log2, math.log10(1.0)),
        (lk_log2, math.log10(2.0)),
        (27.0, math.log10(2.0)),
    ]
    ryu_q_pts = [
        (lk, math.log10(0.1 * (10.0 ** (0.25 * lk)) - 1.0))
        for lk in (math.log10(4.62e12), 14.0, 16.0, 18.0, 20.0, 24.0, 27.0)
    ]
    ryu_sqrt_1 = [
        (lk, math.log10(1e-4 * (10.0 ** (0.5 * lk)) - 1.0))
        for lk in (math.log10(4e8), 9.0, 10.0, 12.0, 14.0, math.log10(2.5e15))
    ]
    ryu_sqrt_2 = [
        (lk, math.log10(7e-5 * (10.0 ** (0.5 * lk)) - 1.0))
        for lk in (math.log10(2.5e15), 16.0, 17.0, math.log10(3.5e17))
    ]
    ryu_c_pts = [
        (math.log10(3.5e17), math.log10(0.06 * ((3.5e17) ** (1.0 / 3.0)) - 1.0)),
        (19.0, math.log10(0.06 * (10.0 ** (19.0 / 3.0)) - 1.0)),
        (21.0, math.log10(0.06 * (10.0**7.0) - 1.0)),
        (21.0, math.log10(0.0625 * (10.0**7.0) - 1.0)),
        (24.0, math.log10(0.0625 * (10.0**8.0) - 1.0)),
        (24.0, math.log10(0.06285 * (10.0**8.0) - 1.0)),
        (27.0, math.log10(0.06285 * (10.0**9.0) - 1.0)),
    ]
    # Illustrative slope ray placed cleanly in the open band between upper and effective
    # lower bounds (constant is ineffective; vertical offset is illustrative only).
    karakus_ray = [(lk, 3.0 + 0.375 * (lk - 10.0)) for lk in (10.0, 14.0, 18.0, 22.0, 27.0)]
    ryu_certs = (
        (5.0, math.log10(1583)),
        (6.0, math.log10(3972)),
        (7.0, math.log10(10039)),
        (math.log10(3.825e7), math.log10(16988)),
        (8.0, math.log10(24790)),
    )

    elems: list[str] = [
        # Two-row compact legend above the plot frame clarifying every stroke style.
        _svg_line("asym-curve-upper", 76.0, 18.0, 98.0, 18.0),
        _svg_text("asym-label", 104.0, 22.0, "Best upper envelope"),
        _svg_line("asym-curve-muted", 232.0, 18.0, 254.0, 18.0, dash="5 4"),
        _svg_text("asym-label-muted", 260.0, 22.0, "Dominated upper/lower (Ryu)"),
        _svg_circle("asym-dot-accent", 442.0, 18.0, 3.5),
        _svg_text("asym-label", 451.0, 22.0, "Ryu Thm 1.6 certs (5)"),
        _svg_line("asym-grid", 590.0, 18.0, 610.0, 18.0, dash="3 3"),
        _svg_text("asym-label-muted", 616.0, 22.0, "K = 145,265 crossover"),
        _svg_line("asym-curve-lower", 76.0, 38.0, 98.0, 38.0),
        _svg_text("asym-label", 104.0, 42.0, "Best effective lower bounds"),
        _svg_line("asym-curve-lower", 278.0, 38.0, 300.0, 38.0, dash="6 4"),
        _svg_text(
            "asym-label",
            306.0,
            42.0,
            "Karaku\u015f \u03a9(k^(3/8)) slope ray "
            "(constant ineffective; height illustrative)",
        ),
    ]
    for lc in (0, 3, 6, 9, 12):
        yy = sy(float(lc))
        elems.append(_svg_line("asym-grid", x0, yy, x1, yy))
        elems.append(_svg_text("asym-label-muted", x0 - 8, yy + 4, f"10^{lc}", anchor="end"))
    for lk in (1, 5, 10, 15, 20, 25):
        xx = sx(float(lk))
        elems.append(_svg_line("asym-grid", xx, y1, xx, y0))
        elems.append(_svg_text("asym-label", xx, y0 + 18, f"10^{lk}", anchor="middle"))

    cross_x = sx(math.log10(145_265))
    cross_y = sy(math.log10(wand125_theorem_1(145_265)))
    elems.extend(
        [
            _svg_line("asym-grid", cross_x, y1, cross_x, cross_y, dash="3 3"),
            _svg_line("asym-axis", x0, y0, x1, y0),
            _svg_line("asym-axis", x0, y1, x0, y0),
            _svg_path("asym-curve-muted", _d(ryu_u_pts), dash="5 4"),
            _svg_path("asym-curve-muted", _d(ryu_q_pts), dash="3 4"),
            _svg_path("asym-curve-upper", _d(early_upper_pts)),
            _svg_path("asym-curve-upper", _d(fang_pts)),
            _svg_path("asym-curve-upper", _d(daniel_fang_pts)),
            _svg_path("asym-curve-upper", _d(hosono_pts)),
            _svg_path("asym-curve-lower", _d(ryu_log_pts)),
            _svg_path("asym-curve-lower", _d(ryu_sqrt_1)),
            _svg_path("asym-curve-lower", _d(ryu_sqrt_2)),
            _svg_path("asym-curve-lower", _d(ryu_c_pts)),
            _svg_path("asym-curve-lower", _d(karakus_ray), dash="6 4"),
            _svg_circle("asym-dot-open", cross_x, cross_y, 3.2),
        ]
    )
    elems.extend(_svg_circle("asym-dot-accent", sx(lk), sy(lc), 3.5) for lk, lc in ryu_certs)

    # Direct leader-linked callouts so every curve and dotted line is unambiguously named.
    elems.extend(
        _callout(
            leader_cls="asym-leader-upper",
            dot_cls="asym-dot-upper",
            annot_cls="asym-annot-upper",
            target=(3.0, math.log10(min(daniel_layers(1000), fang_theorem_a(1000)))),
            label_pos=(sx(1.3), sy(7.2)),
            text="Daniel / Fang (4\u221a2 \u221ak)",
            leader_start=(sx(2.5), sy(6.9)),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-accent",
            dot_cls="asym-dot-accent",
            annot_cls="asym-annot-s",
            target=(6.0, math.log10(3972)),
            label_pos=(sx(1.4), sy(1.1)),
            text="Ryu Thm 1.6 certs",
            leader_start=(sx(5.0), sy(1.45)),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-upper",
            dot_cls="asym-dot-upper",
            annot_cls="asym-annot-upper",
            target=(12.0, math.log10(wand125_theorem_1(10**12))),
            label_pos=(sx(11.8), sy(9.6)),
            text="Hosono: \u230825 K^(3/8)\u2309 \u2212 2",
            anchor="end",
            leader_start=(sx(11.2), sy(9.2)),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader",
            dot_cls="asym-dot-muted",
            annot_cls="asym-annot-muted",
            target=(20.0, math.log10(ryu_v11_upper(1e20))),
            label_pos=(sx(20.0), sy(11.3)),
            text="Ryu v1.1 (42.09 to 40.62 k^(3/8))",
            anchor="end",
            leader_start=(sx(19.6), sy(10.95)),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-lower",
            dot_cls="asym-dot-lower",
            annot_cls="asym-annot-lower",
            target=(18.0, 3.0 + 0.375 * (18.0 - 10.0)),
            label_pos=(sx(14.8), sy(6.25)),
            text="Karaku\u015f \u03a9(k^(3/8))",
            anchor="end",
            leader_start=(sx(15.2), sy(6.15)),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-lower",
            dot_cls="asym-dot-lower",
            annot_cls="asym-annot-lower",
            target=(15.0, math.log10(1e-4 * (10.0**7.5) - 1.0)),
            label_pos=(sx(11.5), sy(4.35)),
            text="Ryu A-011: \u221ak to 0.06285 k^(1/3)",
            anchor="end",
            leader_start=(sx(11.9), sy(4.2)),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader",
            dot_cls="asym-dot-muted",
            annot_cls="asym-annot-muted",
            target=(22.0, math.log10(0.1 * (10.0**5.5) - 1.0)),
            label_pos=(sx(26.7), sy(3.1)),
            text="Ryu A-010: 0.1 k^(1/4) \u2212 1",
            anchor="end",
            leader_start=(sx(24.2), sy(3.45)),
        )
    )
    elems.extend(
        _callout(
            leader_cls="asym-leader-lower",
            dot_cls="asym-dot-lower",
            annot_cls="asym-annot-lower",
            target=(24.0, math.log10(2.0)),
            label_pos=(sx(26.7), sy(1.45)),
            text="Ryu A-012: \u23080.0353 ln k\u2309 \u2212 1",
            anchor="end",
            leader_start=(sx(24.4), sy(1.2)),
        )
    )
    elems.extend(
        [
            _svg_text("asym-annot-muted", cross_x + 5, y1 + 13, "K = 145,265"),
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
        f"{_math('k = 10^1 \\ldots 10^{27}')}.</strong> Solid green upper envelope (exact "
        "integers matching <code>deficiency_family.py</code>): Fang "
        '<a href="result/t-163.html">T-163</a> '
        f"({_math('15 \\le k \\le 39')}, tied with Daniel at "
        f"{_math('34, 39')}; Daniel leads at {_math('35')}), Evan Daniel / Kevin Fang Thm A "
        f"({_math('40 \\le k \\le 145{,}264')}, alternating with Hosono from "
        f"{_math('143{,}652')}), and Hiroaki Hosono\u2019s uniform "
        f"{_math('\\lceil 25 K^{3/8}\\rceil - 2')} (strictly leading for all "
        f"{_math('K \\ge 145{,}265')}; dashed grey: Ryu v1.1 piecewise tiers "
        f"{_math('42.09 \\to 40.62\\,k^{3/8}')}; teal dots: Ryu\u2019s 5 isolated Theorem 1.6 "
        "certificates). Solid scarlet lower curves (projected to "
        f"{_math('c^*(k) = k^2 - M(k) - 1')}): Ryu\u2019s active "
        f'<a href="#A-012">A-012</a> {_math("\\lceil 0.0353\\ln k\\rceil - 1")} '
        f"({_math('k > 2\\times 10^{12}')}) and "
        f'<a href="#A-011">A-011</a> piecewise {_math("\\sqrt{k}")} '
        f"({_math('10^8 \\ldots 3.5\\times 10^{17}')}) to "
        f"{_math('0.06 / 0.0625 / 0.06285\\,k^{1/3}')} ({_math('k \\ge 3.5\\times 10^{17}')}); "
        f'dotted grey: dominated <a href="#A-010">A-010</a> '
        f"{_math('0.1\\,k^{1/4} - 1')}; dashed scarlet: Karaku\u015f\u2019s "
        f'<a href="#A-014">A-014</a> {_math("\\Omega(k^{3/8})")} slope ray (constant '
        "ineffective; vertical placement illustrative)."
    )
    return _figure(
        "fig-cstar-crossover",
        760,
        364,
        "Log-log crossover map of upper and lower bounds on deficiency c*(k) from 10 to 10^27",
        elems=elems,
        caption=caption,
    )


def row_anatomy_svg(cases: Sequence[Mapping[str, Any]], k: int = 17) -> str:
    """Figure 4: Row Anatomy s(k^2 + d) - k across a full row (default k = 17)."""
    pts = _row_anatomy_points(cases, k=k)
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
    plateau_label = (
        f"k\u00b2 + 1 G\u00f6bel plateau (~{u1_val:.3f})"
        if 8 <= k <= 17
        else f"k\u00b2 + 1 side (~{u1_val:.3f})"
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
            _svg_text(
                "asym-annot-upper",
                sx(0.04 * max_d),
                sy(0.95),
                f"Best known s(n) \u2212 {k} (finite atlas)",
            ),
            _svg_text(
                "asym-annot-lower",
                sx(0.32 * max_d),
                sy(0.72),
                f"Verified lower bound \u2212 {k}",
            ),
            _svg_text(
                "asym-annot-s",
                sx(0.96 * max_d),
                sy(0.54),
                "Asymptotic limit d / (2k)",
                anchor="end",
            ),
            _svg_text("asym-annot-muted", sx(0.04 * max_d), plateau_y + 13, plateau_label),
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
            "Actor 1 \u00b7 Wasted Space",
            _math("W(k + 1/2) = \\Theta(k^{3/5})"),
            (
                "Lower bound Lean-verified (V3/C3, ineffective <em>c</em>); upper "
                "O(<em>x</em><sup>3/5</sup>) unformalized and unrefereed. Best explicit "
                "upper: (16\u221a2 + 38)<em>x</em><sup>5/8</sup>."
            ),
            "#wasted-space",
        ),
        (
            "Actor 2 \u00b7 Deficiency",
            _math("c^*(k) = \\Theta(k^{3/8})"),
            (
                "Lower bound Lean-verified (V3/C3, ineffective <em>c</em>); best "
                "effective lower: 0.06285\u2009<em>k</em><sup>1/3</sup>. Uniform upper: "
                "\u230825\u2009<em>K</em><sup>3/8</sup>\u2309 \u2212 2 (<em>K</em> \u2265 2)."
            ),
            "#deficiency",
        ),
        (
            "Actor 3 \u00b7 Row Behavior of s(n)",
            _math("\\Omega(k^{-1/2}) \\le \\delta_k \\le O(k^{-2/5})"),
            (
                "Global <em>s</em>(<em>n</em>) \u2212 \u221a<em>n</em> = "
                "O(<em>n</em><sup>\u22121/5</sup>), mid-row "
                "\u0398(<em>k</em><sup>\u22122/5</sup>), proved "
                "7 \u2264 <em>n</em><sub>2</sub> \u2264 43. "
                "Karaku\u015f above-integer claim awaits review."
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


def _needs_popover_formula(rid: str, tex: str) -> bool:
    """Return True iff the row's full formula merits a display-math row inside its popover."""
    return (
        rid in _POPOVER_DISPLAY_OVERRIDES
        or r"\frac" in tex
        or r"\tfrac" in tex
        or r"\dfrac" in tex
    )


def waste_bounds_table(asym: Mapping[str, Any]) -> str:
    """Section 1 sortable/filterable table for Actor 1: W(x) bounds."""
    entries: list[tuple[str, Mapping[str, Any]]] = [
        ("upper", row) for row in canonical_asymptotic_rows(asym, "upper_bounds")
    ]
    entries.extend(
        ("lower", row)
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
        exp_display = f"{float(exp):.5f}" if isinstance(exp, (int, float)) else "\u2014"
        exp_sort = f"{float(exp):.5f}" if isinstance(exp, (int, float)) else ""
        disp = row.get("display_bound")
        if disp or rid in _TABLE_FORMULA_OVERRIDES:
            bound_cell = _table_formula_html(rid, str(disp or ""))
        else:
            bound_cell = _format_plain_scripts(str(row.get("bound") or row.get("result") or ""))
        regime = str(row.get("regime") or row.get("side_condition") or "Good-squares reduction")
        authors_str = _authors_year(row["authors"], row.get("year"))
        dir_label = {"upper": "Upper", "lower": "Lower", "structural": "Structural"}[direction]
        raw_bound = str(row.get("bound") or row.get("result") or rid).strip()
        detail_rows: list[tuple[str, str]] = []
        if disp and _needs_popover_formula(rid, str(disp)):
            detail_rows.append(("Full formula", _popover_statement_html(rid, str(disp))))
        if rid in _POPOVER_BOUND_TITLES and row.get("bound"):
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
            links.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if links:
            detail_rows.append(("Sources", " \u00b7 ".join(links)))
        detail = _row_note_detail(
            rid,
            trigger_label="Notes",
            kicker=f"{rid} \u00b7 W(x) {dir_label} \u00b7 {authors_str}",
            title_html=_short_bound_title(rid, raw_bound),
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
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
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
        '<option value="explicit">Explicit constant</option>'
        '<option value="effective_in_principle">Effective in principle</option>'
        '<option value="ineffective">Ineffective constant</option>'
        '<option value="none">No constant</option>'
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
        ("lower", row)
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
            exp_display = f"{float(exp):.5f}"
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
            _table_formula_html(rid, str(disp))
            if disp
            else _format_plain_scripts(str(row["bound"]))
        )
        regime = str(row.get("regime") or row.get("side_condition") or "")
        authors_str = _authors_year(row["authors"], row.get("year"))
        dir_label = "Upper" if direction == "upper" else "Lower"
        raw_bound = str(row["bound"]).strip()
        detail_rows: list[tuple[str, str]] = []
        if disp and _needs_popover_formula(rid, str(disp)):
            detail_rows.append(("Full formula", _popover_statement_html(rid, str(disp))))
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
            links.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        if links:
            detail_rows.append(("Sources", " \u00b7 ".join(links)))
        detail = _row_note_detail(
            rid,
            trigger_label="Notes",
            kicker=f"{rid} \u00b7 c*(k) {dir_label} \u00b7 {authors_str}",
            title_html=_short_bound_title(rid, raw_bound),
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
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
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
        "</select></label>\n"
        '  <label>Standing <select data-filter="cstanding">'
        '<option value="">All</option>'
        '<option value="current">Current</option>'
        '<option value="historical">Historical</option>'
        "</select></label>\n"
        '  <label>Constant <select data-filter="ceffectiveness">'
        '<option value="">All</option>'
        '<option value="explicit">Explicit constant</option>'
        '<option value="ineffective">Ineffective constant</option>'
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
        "staircase table). Clicking any upper-row number opens the first packing count "
        f"{_math('n = k^2 - c - 1')} beating side {_math('k')}."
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
            kicker=f"{rid} \u00b7 Fixed deficit c = {deficit}",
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
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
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
        dir_label = "Upper" if direction == "upper" else "Lower"
        authors_str = _authors_year(row["authors"], row.get("year"))
        disp = str(row["display_bound"])
        links: list[str] = []
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        if row.get("lean_ref"):
            links.append(f"Lean: <code>{_esc(row['lean_ref'])}</code>")
        if row.get("result_ids"):
            links.append(_result_links(row["result_ids"]))
        detail_rows: list[tuple[str, str]] = [
            ("Full formula", _popover_statement_html(rid, disp)),
            ("Regime", _format_plain_scripts(str(row["regime"]), self_id=rid)),
            ("Notes", _format_plain_scripts(str(row["note"]), self_id=rid)),
        ]
        if links:
            detail_rows.append(("Sources", " \u00b7 ".join(links)))
        detail = _row_note_detail(
            rid,
            trigger_label="Notes",
            kicker=f"{rid} \u00b7 Above-integer {dir_label} \u00b7 {authors_str}",
            title_html=_short_bound_title(rid, disp),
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
            f'<td><div class="site-asym-formula">{_table_formula_html(rid, disp)}</div>'
            f'<div class="site-cell-quiet">{_format_plain_scripts(str(row["regime"]))}</div>'
            f"{trigger_html}</td>"
            f"<td>{_chip(_EFFECTIVENESS_LABELS[eff])}</td>"
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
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
        meta = (
            f"{_esc(', '.join(row['authors']))} ({_esc(row['date'])}) \u00b7 "
            f"<code>{_esc(row['source_ref'])}</code>"
        )
        if row.get("bead"):
            meta += f" \u00b7 bead <code>{_esc(row['bead'])}</code>"
        lis.append(
            f'<li id="{_esc(rid)}">{_status_chip("pending_intake", "Pending intake")} '
            f"{_chip(actor)} "
            f"<strong>{_format_plain_scripts(str(row['claim']))}</strong><br>"
            f'<span class="site-cell-quiet">{meta}. '
            f"{_format_plain_scripts(str(row['status_note']))}</span></li>"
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
        if row.get("review_artifact"):
            links.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
        links.extend(_repo_link(str(ref)) for ref in row.get("repo_refs", []))
        if row.get("external_url"):
            links.append(
                f'<a href="{_safe_external_url(row["external_url"])}">External source</a>'
            )
        statement = str(row["statement"])
        detail_rows: list[tuple[str, str]] = []
        if _needs_popover_formula(rid, statement) or (
            rid in _TABLE_FORMULA_OVERRIDES and rid != "G-006"
        ):
            detail_rows.append(("Full statement", _popover_statement_html(rid, statement)))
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
            f'<div class="site-asym-formula">{_table_formula_html(rid, statement)}</div>'
            f'<div class="site-cell-quiet">'
            f"{_format_plain_scripts(str(row['scope']), self_id=rid)}</div>"
            f"{trigger_html}</td>"
            f"<td>{_rungs_html(row.get('rungs'))}</td>"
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
        text = (
            f" Live register metric (2025\u20132026 wave): {v4_gap['v4_c4']} of "
            f"{v4_gap['total']} entries carry V4/C4 peer review ({v4_gap['v3_c3']} at "
            f"V3/C3, {v4_gap['v3_c2']} at V3/C2, {v4_gap['v3_c1_analytic']} at V3/C1, "
            f"{v4_gap['replay_pending']} at V0/C1 awaiting replay, "
            f"{v4_gap['unrated']} unrated)."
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
            ("Statement", _popover_statement_html(qid, statement)),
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
                f"{qid} \u00b7 {_ACTOR_LABELS[actor]} \u00b7 {_QUESTION_STATUS_LABELS[status]}"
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
            f'<div class="site-asym-formula">{_table_formula_html(qid, statement)}</div>'
            f'<div class="site-cell-quiet">{" \u00b7 ".join(summary_bits)}</div>'
            f"{trigger_html}</td>"
            "</tr>"
        )

    body = "".join(rows_html)
    pops = "\n".join(popovers_html)
    return (
        '<div class="site-wide">\n'
        '<div class="site-table-tools" hidden>\n'
        '  <label>Actor <select data-filter="qactor">'
        '<option value="">All actors</option>'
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
        '<option value="pending_review">Pending review</option>'
        '<option value="settled">Settled</option>'
        '<option value="disproved">Disproved</option>'
        '<option value="known_context">Known context</option>'
        "</select></label>\n"
        f'  <span class="site-count" aria-live="polite" data-noun="questions">'
        f"{len(rows_html)} questions</span>\n"
        "</div>\n"
        '<div class="site-table-wrap">\n'
        '<table class="kpress-table site-table site-asym-table">\n'
        "<thead><tr>"
        '<th scope="col" data-sort="text">Actor</th>'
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
            refs.append(_repo_link(str(row["review_artifact"]), "Stage 4 review"))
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
        "CSTAR_CROSSOVER_PLOT": cstar_crossover_svg(),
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
