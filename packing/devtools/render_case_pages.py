"""Complete canonical case pages with shared styles and build-time mathematics.

Each case opens with its packing, bounds and evidence, followed by its registered
results and original case prose. Every record is rendered once from the same source
and published as ``cases/N.html``. Atlas and frontier overlays fetch that complete
page on input and extract its article. The static case index preserves historical
query and fragment aliases through a constrained forwarding program.
"""

from __future__ import annotations

import html
import posixpath
import re
from collections.abc import Mapping
from functools import cache
from html.parser import HTMLParser
from pathlib import Path
from typing import TYPE_CHECKING, Any

from devtools import render_frontier_page as frontier
from devtools import render_research_tables as tables
from devtools.build_bound_citations import CORRECTS
from devtools.profile_links import link_prose
from devtools.site_popovers import popover_controls

if TYPE_CHECKING:
    from devtools.render_overview import Page, PageMeta

PACKING = Path(__file__).resolve().parents[1]
TEMPLATES = PACKING / "devtools" / "templates"
CASES_ARTICLE = TEMPLATES / "cases-article.md"
CASE_RECORD = TEMPLATES / "case-record.html"
CASE_PAGE_SCRIPT = PACKING / "devtools" / "overview" / "case-page.js"
CASE_POPOVER_SCRIPT = PACKING / "devtools" / "overview" / "case-popover.js"

#: The directory the records are served from, under the site's root.
CASES_DIR = "cases"
#: The static index of every canonical case page.
CASES_PAGE = f"{CASES_DIR}/index.html"
#: What a link to the record page names, from the site's root: the directory.
CASES_HOME = f"{CASES_DIR}/"
#: The one popover a page opens every case record in.
CASE_POPOVER_ID = "pop-case"

#: Original case figures published locally, preserving their source drawing and size.
CASE_IMAGE_FILES = {
    "atlas/trump11-overview.svg": PACKING / "atlas" / "rendering" / "trump11-overview.svg",
}

#: Every file this page reads beyond the frontier atlas's own inputs.
CASES_INPUTS: tuple[Path, ...] = (
    Path(__file__).resolve(),
    CASES_ARTICLE,
    CASE_RECORD,
    CASE_PAGE_SCRIPT,
    CASE_POPOVER_SCRIPT,
    *CASE_IMAGE_FILES.values(),
)

#: A case file's minimal polynomial longer than this, in characters, opens on request.
POLYNOMIAL_OPEN = 400
#: A result about more cases than this is summarized in each of their records, with its
#: claim and records left to its row in the overview's results table.
BROAD_RESULT = 4


def case_url(n: int) -> str:
    """A case record's address from the site's root, the same from every page that
    links it: the record file, `cases/11.html`."""
    return f"{CASES_DIR}/{n}.html"


def case_link(n: int, content: str, *, classes: str = "", label: str = "") -> str:
    """A link to case `n`'s record that `case-popover.js` opens in the shared popover.

    Without scripts it is an ordinary link to the record file.
    """
    attributes = f' class="{classes}"' if classes else ""
    if label:
        attributes += f' aria-label="{html.escape(label)}"'
    return f'<a{attributes} href="{case_url(n)}" data-case="{n}">{content}</a>'


def case_step(n: int, *, rel: str, arrow: str) -> str:
    """A record's step to its neighbouring case `n`: the arrow alone beside the record's
    count, which names the case it loads in its accessible name and its tooltip, so the
    title line reads as the count between two arrows (the owner, 2026-10-23). `rel` is
    `prev` or `next`; `case-popover.js` follows it on a press and on the arrow keys."""
    label = f"{'Previous' if rel == 'prev' else 'Next'} case, n = {n}"
    return (
        f'<a href="{case_url(n)}" rel="{rel}" data-case-step="{n}" '
        f'aria-label="{label}" title="n = {n}">{arrow}</a>'
    )


#: A link to a case's record file, from the site's root, as a page's prose writes one.
_CASE_LINK = re.compile(r'<a\b[^>]*?\shref="cases/(\d+)\.html(?:#[^"]*)?"[^>]*>')


def mark_case_links(markup: str) -> str:
    """Every link in `markup` to a case's record file marked as `case_link` marks one,
    `data-case`, so the case popover on a page, and the record page in a record, opens
    it in place: a link the prose writes, `[case of 11 squares](cases/11.html)` or a case
    file's link to another case file, reads as the atlas's and the frontier's do."""

    def marked(match: re.Match[str]) -> str:
        tag = match.group(0)
        # A step already says which case it loads (`data-case-step`).
        if " data-case=" in tag or " data-case-step=" in tag:
            return tag
        return f'{tag[:-1]} data-case="{match.group(1)}">'

    return _CASE_LINK.sub(marked, markup)


def case_popover() -> str:
    """The one popover a page opens every case record in, a card's popover in every
    other way. `case-popover.js` fetches the record file of the case that was pressed,
    puts its record in the body, and points the action at the record's own address; the
    record's steps, and the arrow keys, move it to the neighbouring case in place."""
    controls = popover_controls(
        CASE_POPOVER_ID, destination=("atlas.html", "Open the Case Record")
    )
    return (
        f'<div class="site-popover site-case-pop" id="{CASE_POPOVER_ID}" popover '
        'data-case-popover role="dialog" aria-label="Case record">'
        f"{controls}"
        '<div class="site-case-pop-body" data-case-body data-kpress-prose-font="sans"></div>'
        '<p class="site-popover-actions"><a class="site-popover-action" data-go="page" '
        'data-case-open href="atlas.html">Open the Case Record</a>'
        '<a class="site-popover-action" data-go="page" data-case-frontier href="frontier.html">'
        "Finite Frontier row</a>"
        '<a class="site-popover-action" data-go="page" data-case-atlas href="atlas.html">'
        "Atlas diagram</a></p>"
        "</div>"
    )


#: A script's or a style's whole text, which no rebase touches, or else one `href` or
#: `src` attribute's value in markup.
_LINK_OR_RAW = re.compile(
    r'(<(script|style)\b[^>]*>.*?</\2>)|(\s(?:href|src)=")([^"]*)(")',
    re.DOTALL | re.IGNORECASE,
)
#: A link that names no file of the site by a relative path: a fragment, a scheme, a
#: host or an absolute path.
_NOT_RELATIVE = re.compile(r"#|[a-zA-Z][a-zA-Z0-9+.-]*:|/")


def rebase_link(url: str, directory: str) -> str:
    """A link written from the site's root, written again from `directory` under it:
    from `cases`, `frontier.html#n-11` is `../frontier.html#n-11`, `cases/12.html` is
    `12.html`, `cases/` is `./` and `./` is `../`. A fragment, a scheme, a host or an
    absolute path is kept."""
    if not url or _NOT_RELATIVE.match(url):
        return url
    cut = min((i for i in (url.find("?"), url.find("#")) if i >= 0), default=len(url))
    path, rest = url[:cut], url[cut:]
    moved = posixpath.relpath(posixpath.normpath(path or "."), directory)
    if moved == ".":
        return f"./{rest}"
    folder = path in {"", "."} or path.endswith("/")
    return f"{moved}/{rest}" if folder else f"{moved}{rest}"


#: A script element's opening tag and its `src`, which a rebase moves like any link.
_SCRIPT_SOURCE = re.compile(r'^(<script\b[^>]*\ssrc=")([^"]*)(")', re.IGNORECASE)


def rebase_links(markup: str, directory: str) -> str:
    """Every relative `href` and `src` in `markup` written again from `directory`
    (`rebase_link`), a script's own `src` among them, with scripts' and styles' text
    left as it is."""

    def moved(url: str) -> str:
        return html.escape(rebase_link(html.unescape(url), directory), quote=True)

    def rebase(match: re.Match[str]) -> str:
        if match.group(1):
            return _SCRIPT_SOURCE.sub(
                lambda tag: f"{tag.group(1)}{moved(tag.group(2))}{tag.group(3)}",
                match.group(1),
                count=1,
            )
        return f"{match.group(3)}{moved(match.group(4))}{match.group(5)}"

    return _LINK_OR_RAW.sub(rebase, markup)


# ---------- Mathematics in the case files' code spans ----------

_TOKEN = re.compile(
    r"(?P<space>\s+)"
    r"|(?P<sci>\d+(?:\.\d+)?[eE][-+]?\d+)"
    r"|(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
    r"|(?P<ellipsis>\.\.\.|\u2026)"
    r"|(?P<word>[A-Za-z]+(?:_\d+)?)"
    r"|(?P<greek>[\u03b1-\u03c9\u0391-\u03a9])"
    r"|(?P<sup>[\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207b]+)"
    r"|(?P<sub>[\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089]+)"
    r"|(?P<rel><=|>=|[=<>\u2264\u2265\u2248\u2260\u2208\u2209\u2282\u2286\u2192])"
    r"|(?P<op>[-+\u2212\u00b1*\u00b7\u00d7/,|'\u2032\u00b0%!^])"
    r"|(?P<vulgar>[\u00bd\u00bc\u00be\u2153\u2154])"
    r"|(?P<open>[(\[{\u2308\u230a])"
    r"|(?P<close>[)\]}\u2309\u230b])"
    r"|(?P<root>\u221a)"
    r"|(?P<set>[\u211a\u211d\u2124\u2115\u221e])"
    r"|(?P<dot>\.)"
)
_FUNCTIONS = {
    "sqrt": r"\sqrt",
    "floor": r"\lfloor",
    "ceil": r"\lceil",
    "min": r"\min",
    "max": r"\max",
    "cos": r"\cos",
    "sin": r"\sin",
    "tan": r"\tan",
    "log": r"\log",
    "arcsin": r"\arcsin",
    "arccos": r"\arccos",
    "arctan": r"\arctan",
    "epsilon": r"\varepsilon",
    "delta": r"\delta",
    "pi": r"\pi",
}
_GREEK = dict(
    zip(
        "\u03b1\u03b2\u03b3\u03b4\u03b5\u03b6\u03b7\u03b8\u03b9\u03ba\u03bb\u03bc"
        "\u03bd\u03be\u03bf\u03c0\u03c1\u03c3\u03c4\u03c5\u03c6\u03c7\u03c8\u03c9",
        [
            *(r"\alpha", r"\beta", r"\gamma", r"\delta", r"\varepsilon", r"\zeta"),
            *(r"\eta", r"\theta", r"\iota", r"\kappa", r"\lambda", r"\mu"),
            *(r"\nu", r"\xi", "o", r"\pi", r"\rho", r"\sigma"),
            *(r"\tau", r"\upsilon", r"\varphi", r"\chi", r"\psi", r"\omega"),
        ],
        strict=True,
    )
) | {
    "\u0394": r"\Delta",
    "\u0398": r"\Theta",
    "\u03a3": r"\Sigma",
    "\u03a0": r"\Pi",
    "\u03a9": r"\Omega",
}
_SYMBOLS = {
    "<=": r"\le",
    ">=": r"\ge",
    "\u2264": r"\le",
    "\u2265": r"\ge",
    "\u2248": r"\approx",
    "\u2260": r"\ne",
    "\u2212": "-",
    "*": r"\cdot",
    "\u00b7": r"\cdot",
    "\u00d7": r"\times",
    "\u00b0": r"^\circ",
    "\u2032": "'",
    "%": r"\%",
    "{": r"\{",
    "}": r"\}",
    "\u2308": r"\lceil",
    "\u2309": r"\rceil",
    "\u230a": r"\lfloor",
    "\u230b": r"\rfloor",
    "\u211a": r"\mathbb{Q}",
    "\u211d": r"\mathbb{R}",
    "\u2124": r"\mathbb{Z}",
    "\u2115": r"\mathbb{N}",
    "\u221e": r"\infty",
    "\u00b1": r"\pm",
    "\u2208": r"\in",
    "\u2209": r"\notin",
    "\u2282": r"\subset",
    "\u2286": r"\subseteq",
    "\u2192": r"\to",
    "\u00bd": r"\tfrac{1}{2}",
    "\u00bc": r"\tfrac{1}{4}",
    "\u00be": r"\tfrac{3}{4}",
    "\u2153": r"\tfrac{1}{3}",
    "\u2154": r"\tfrac{2}{3}",
}
_SUPERSCRIPT = str.maketrans(
    "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207b", "0123456789-"
)
_SUBSCRIPT = str.maketrans(
    "\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089", "0123456789"
)
_ROOT_NEXT = ([("word", "sqrt")], [("root", "\u221a")])
_PAIRS = {"(": ")", "[": "]", "{": "}", "\u2308": "\u2309", "\u230a": "\u230b"}
#: What marks a code span as a name rather than mathematics: a letter run straight into
#: a digit (`V4`, `n011`), or a hyphenated identifier (`T-026`, `n-012`).
_SCIENTIFIC = re.compile(r"\d+(?:\.\d+)?[eE][-+]?\d+")
_IDENTIFIER = re.compile(r"[A-Za-z]\d|[A-Za-z]-[A-Za-z0-9]")


def _tokens(code: str) -> list[tuple[str, str]] | None:
    """The span's tokens, spaces dropped; `None` when any character is not mathematics."""
    found: list[tuple[str, str]] = []
    position = 0
    while position < len(code):
        match = _TOKEN.match(code, position)
        if match is None or match.lastgroup is None:
            return None
        if match.lastgroup != "space":
            found.append((match.lastgroup, match.group(0)))
        position = match.end()
    return found


class _RefusedError(ValueError):
    """The span is not mathematics this reader can set."""


def _group(tokens: list[tuple[str, str]], start: int) -> tuple[str, int]:
    """The TeX of the bracketed group opening at `start`, without its brackets, and the
    index after its closing bracket."""
    closer = _PAIRS[tokens[start][1]]
    inner, index = _sequence(tokens, start + 1, closer)
    return inner, index + 1


def _atom(tokens: list[tuple[str, str]], index: int) -> tuple[str, int]:
    """One operand, for a root or an exponent: a number, a letter or a bracketed group."""
    if index >= len(tokens):
        raise _RefusedError
    kind, text = tokens[index]
    if kind == "open":
        inner, after = _group(tokens, index)
        return (
            inner
            if text == "("
            else f"{_SYMBOLS.get(text, text)} {inner} "
            f"{_SYMBOLS.get(_PAIRS[text], _PAIRS[text])}"
        ), after
    if kind == "op" and text in "-\u2212":
        rest, after = _atom(tokens, index + 1)
        return f"-{rest}", after
    if kind in {"num", "sci", "word", "greek", "vulgar", "set"}:
        return _piece(kind, text), index + 1
    raise _RefusedError


def _piece(kind: str, text: str) -> str:  # noqa: PLR0911 -- one return per token kind
    if kind == "num":
        return text.replace(",", "{,}")
    if kind == "sci":
        mantissa, _, exponent = text.lower().partition("e")
        return rf"{mantissa} \times 10^{{{int(exponent)}}}"
    if kind == "word":
        if len(text) == 1 or re.fullmatch(r"[A-Za-z]_\d+", text):
            letter, _, subscript = text.partition("_")
            return f"{letter}_{{{subscript}}}" if subscript else letter
        if text in _FUNCTIONS:
            return _FUNCTIONS[text]
        raise _RefusedError
    if kind == "greek":
        return _GREEK[text] if text in _GREEK else _SYMBOLS[text]
    if kind == "ellipsis":
        return r"\ldots"
    return _SYMBOLS.get(text, text)


def _sequence(tokens: list[tuple[str, str]], index: int, closer: str | None) -> tuple[str, int]:
    """TeX for the tokens from `index` up to `closer` (or the end); the index it stopped at."""
    out: list[str] = []
    while index < len(tokens):
        kind, text = tokens[index]
        if kind == "close":
            if text != closer:
                raise _RefusedError
            return " ".join(out), index
        if kind == "word" and text in {"sqrt", "floor", "ceil"}:
            if index + 1 >= len(tokens) or tokens[index + 1][1] != "(":
                raise _RefusedError
            inner, index = _group(tokens, index + 1)
            if text == "sqrt":
                out.append(rf"\sqrt{{{inner}}}")
            else:
                close = r"\rfloor" if text == "floor" else r"\rceil"
                out.append(rf"{_FUNCTIONS[text]} {inner} {close}")
            continue
        if kind == "root":
            inner, index = _atom(tokens, index + 1)
            out.append(rf"\sqrt{{{inner}}}")
            continue
        if kind == "op" and text == "*" and tokens[index + 1 : index + 2] in _ROOT_NEXT:
            # `18*sqrt(5)` reads as the record's exact forms set it, `18\sqrt{5}`.
            index += 1
            continue
        if kind == "op" and text == "^":
            inner, index = _atom(tokens, index + 1)
            out.append(f"^{{{inner}}}")
            continue
        if kind == "open":
            inner, index = _group(tokens, index)
            left, right = _SYMBOLS.get(text, text), _SYMBOLS.get(_PAIRS[text], _PAIRS[text])
            out.append(f"{left}{inner}{right}")
            continue
        if kind == "sup":
            out.append(f"^{{{text.translate(_SUPERSCRIPT)}}}")
        elif kind == "sub":
            out.append(f"_{{{text.translate(_SUBSCRIPT)}}}")
        elif kind == "dot":
            if index != len(tokens) - 1:
                raise _RefusedError
            out.append(".")
        else:
            out.append(_piece(kind, text))
        index += 1
    if closer is not None:
        raise _RefusedError
    return " ".join(out), index


def code_tex(code: str) -> str | None:
    """A case file's code span as TeX when it is mathematics, else `None`.

    Mathematics here is what the case files write: `s(11) > 31/8 = 3.875`,
    `2 + 4/sqrt(5)`, `⌈√112⌉ = 11`, `q^2 B^2(1 + D)^2 < 1 + D^2`, `cos θ₁`, `n ≤ 100`,
    a bare number or a single letter. A span is left as code when it has a word that is
    not a known function (`minSide`, `reported_lower_bound`), a character no formula
    uses (a path's `/x` is fine, its `.json` is not), or the shape of an identifier
    (`T-026`, `V4/C5`, `n-012.md`).
    """
    if not code.strip() or _IDENTIFIER.search(_SCIENTIFIC.sub("0", code)):
        return None
    tokens = _tokens(code)
    if not tokens:
        return None
    kinds = {kind for kind, _ in tokens}
    if not kinds & {"num", "sci", "rel", "word", "greek", "root", "set", "vulgar"}:
        return None
    try:
        tex, _ = _sequence(tokens, 0, None)
    except _RefusedError:
        return None
    return tex


_FENCE = re.compile(r"^```[ \t]*\n(.*?)\n```[ \t]*$", re.MULTILINE | re.DOTALL)
_FENCED = re.compile(r"(^```.*?^```[ \t]*$)", re.MULTILINE | re.DOTALL)
#: A code span, unless it opens a link's text: ``[`T-018`](RESULTS.md)`` names a record.
_CODE_SPAN = re.compile(r"(?<![`\\\[])`([^`\n]+)`(?!`)")
_HEADING = re.compile(r"^(#{1,4}) ", re.MULTILINE)
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
#: The labelled ASCII bound in the case prose, including a wrapped source line.
_PLAIN_BOUND = re.compile(r"(General bound: )([^.$`]+?)(?=\.)")


def prose_markdown(body: str) -> str:
    """A case file's prose as this page sets it.

    A fenced block that is one formula becomes display math; a code span that is
    mathematics becomes inline math, except one that is a link's text. Headings drop
    two levels, under the record's own, and the guideline footer comment goes.
    """
    body = _COMMENT.sub("", body).strip()

    def fence(match: re.Match[str]) -> str:
        tex = code_tex(" ".join(match.group(1).split()))
        return f"$$\n{tex}\n$$" if tex is not None else match.group(0)

    def span(match: re.Match[str]) -> str:
        tex = code_tex(match.group(1))
        return f"${tex}$" if tex is not None else match.group(0)

    parts = _FENCED.split(_FENCE.sub(fence, body))

    def plain_bound(match: re.Match[str]) -> str:
        raw = re.sub(r"\\([+-])", r"\1", match.group(2))
        tex = code_tex(" ".join(raw.split()))
        return f"{match.group(1)}${tex}$" if tex is not None else match.group(0)

    def demote(match: re.Match[str]) -> str:
        return "#" * (len(match.group(1)) + 2) + " "

    return "".join(
        part
        if number % 2
        else _HEADING.sub(demote, _PLAIN_BOUND.sub(plain_bound, _CODE_SPAN.sub(span, part)))
        for number, part in enumerate(parts)
    )


# ---------- The record ----------


def _esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def bound_tex(bound: dict[str, Any]) -> str:
    """A bound as TeX: its closed form, or its decimal cut as the atlas cuts it."""
    exact = bound.get("exact_form")
    if isinstance(exact, str) and exact and not tables.ROOT_FORM.fullmatch(exact):
        tex = tables.latex(exact)
        if len(tex) <= frontier.VALUE_SHOWN:
            return frontier.cell_tex(tex)
    text = frontier.decimal_text(bound["value"])
    return text.replace("\u2026", "\\text{\u2026}")


def _closed_form(bound: dict[str, Any]) -> bool:
    exact = bound.get("exact_form")
    return (
        isinstance(exact, str)
        and bool(exact)
        and not tables.ROOT_FORM.fullmatch(exact)
        and len(tables.latex(exact)) <= frontier.VALUE_SHOWN
    )


def _math(tex: str, *, display: bool = False) -> str:
    from devtools.overview_data import math_html  # noqa: PLC0415

    return math_html(tex, display=display)


def interval_tex(case: dict[str, Any]) -> str:
    """The verified interval: `s(n) = v` when it is closed, `L ≤ s(n) ≤ U` otherwise."""
    n = case["n"]
    upper, lower = case["verified_upper_bound"], case["verified_lower_bound"]
    if frontier.Decimal(str(upper["value"])) == frontier.Decimal(str(lower["value"])):
        return f"s({n}) = {bound_tex(upper)}"
    return rf"{bound_tex(lower)} \le s({n}) \le {bound_tex(upper)}"


def _full_decimal(bound: dict[str, Any]) -> str:
    value = str(bound["value"])
    return f'<span class="site-case-decimal">{_esc(value)}</span>'


def _value_block(bound: dict[str, Any]) -> str:
    """A bound's value, a closed form as math and a decimal as figures, with the recorded
    decimal in full under it where the two differ."""
    shown = (
        _math(bound_tex(bound))
        if _closed_form(bound)
        else '<span class="site-case-figures">'
        f"{_esc(frontier.decimal_text(bound['value']))}</span>"
    )
    exact = bound.get("exact_form")
    exact_text = str(exact) if exact else ""
    if frontier.is_integer(exact_text) or str(bound["value"]).rstrip("0").rstrip(".") in {
        exact_text,
        frontier.decimal_text(bound["value"]),
    }:
        return f'<p class="site-case-value">{shown}</p>'
    return f'<p class="site-case-value">{shown}</p>{_full_decimal(bound)}'


def polynomial_block(upper: dict[str, Any]) -> str:
    """The minimal polynomial, typeset whatever its length; a long one opens on request."""
    polynomial = upper.get("minimal_polynomial")
    if not polynomial:
        return ""
    degree = upper.get("algebraic_degree")
    shown = _math(tables.polynomial_latex(polynomial))
    label = f"Minimal polynomial, degree {degree}" if degree else "Minimal polynomial"
    if len(polynomial) > POLYNOMIAL_OPEN:
        return (
            f'<details class="site-case-polynomial"><summary>{_esc(label)}</summary>'
            f"<p>{shown}</p></details>"
        )
    return f"<dt>{_esc(label)}</dt><dd>{shown}</dd>"


def _row(label: str, value: str) -> str:
    return f"<dt>{_esc(label)}</dt><dd>{value}</dd>" if value else ""


def _upper_panel(case: dict[str, Any]) -> str:
    upper = case["reported_upper_bound"]
    method = upper.get("construction_method")
    construction = _esc(tables.UB_LABEL.get(method, method or "\u2014"))
    if upper.get("catalogue_rigid") == "rigid":
        construction += ", catalogue rigid"
    angles = upper.get("tilt_angles_deg") or []
    tilts = ", ".join(
        _math(frontier.decimal_text(a).replace("\u2026", "\\text{\u2026}") + r"^\circ")
        for a in angles
    )
    polynomial = polynomial_block(upper)
    inline_polynomial = polynomial if polynomial.startswith("<dt>") else ""
    rows = (
        _row(
            "Found by",
            frontier.credit(upper.get("found_by"), upper.get("found_year"), n=case["n"]),
        )
        + _row(
            "Improved by",
            frontier.case_credit(
                case["n"], "/reported_upper_bound/improved_by", upper.get("improved_by")
            ),
        )
        + _row("Construction", construction)
        + _row("Tilt angles", tilts)
        + inline_polynomial
        + _row("Source", _esc(upper.get("source_key") or ""))
        + _row("Evidence", frontier.evidence_links(upper["evidence"]))
    )
    long_polynomial = "" if inline_polynomial else polynomial
    return _panel("Best known packing", _value_block(upper), rows, long_polynomial)


def corrected_work(corrects: Mapping[str, str]) -> str:
    """The published work a lower bound corrects, `Nagamochi 2005`, linked to the
    register's record of it in the results table."""
    from devtools.overview_sections import result_url  # noqa: PLC0415

    return f'<a href="{_esc(result_url(corrects["result"]))}">{_esc(corrects["credit"])}</a>'


def corrects_tag(corrects: Mapping[str, str] | None) -> str:
    """The tag beside a correcting lower bound in a record's head, `corrects
    Nagamochi 2005`, with the work linked; nothing for a bound that corrects nothing."""
    if not corrects:
        return ""
    return f' <span class="site-corrects">{CORRECTS} {corrected_work(corrects)}</span>'


def _verified_panel(
    label: str,
    verified: dict[str, Any],
    reported: dict[str, Any],
    corrects: Mapping[str, str] | None = None,
) -> str:
    """A verified bound's panel. The lower bound's names the published result it
    corrects, where it corrects one, ahead of its evidence (the owner, 2026-10-02)."""
    from sqpack.assurance import bounds_agree_at_declared_precision  # noqa: PLC0415

    same = bounds_agree_at_declared_precision(reported, verified)
    note = '<p class="site-case-same">The reported value, verified here.</p>' if same else ""
    corrected = f"{corrected_work(corrects)} ({_esc(corrects['result'])})" if corrects else ""
    rows = _row("Corrects", corrected) + _row(
        "Evidence", frontier.evidence_links(verified["evidence"])
    )
    return _panel(label, _value_block(verified) + note, rows)


def _lower_panel(case: dict[str, Any]) -> str:
    from devtools.overview_data import tex_bounds  # noqa: PLC0415

    lower = case["reported_lower_bound"]
    kind = str(tables.LB_LABEL.get(lower["kind"], lower["kind"])).replace("`", "")
    rows = (
        _row(
            "Proved by",
            frontier.credit(
                lower.get("proved_by"),
                lower.get("proved_year"),
                n=case["n"],
                field="/reported_lower_bound/proved_by",
            ),
        )
        + _row("Kind", _esc(kind))
        + _row("Scope", link_prose(tex_bounds(lower.get("scope") or "")))
        + _row("Note", link_prose(tex_bounds(" ".join(str(lower.get("note") or "").split()))))
        + _row("Source", _esc(lower.get("source_key") or ""))
        + _row("Evidence", frontier.evidence_links(lower["evidence"]))
    )
    return _panel("Reported lower bound", _value_block(lower), rows)


def _panel(label: str, value: str, rows: str, extra: str = "") -> str:
    listing = f'<dl class="site-detail">{rows}</dl>' if rows else ""
    return (
        f'<div class="site-case-bound"><span class="site-card-label">{_esc(label)}</span>'
        f"{value}{listing}{extra}</div>"
    )


def _gap_panel(case: dict[str, Any]) -> str:
    gap_html, _ = frontier.gap(case)
    closed = case["status"] == "proved"
    note = (
        "Solved: the verified bounds meet."
        if closed
        else "Verified upper minus verified lower."
    )
    return _panel(
        "Gap",
        f'<p class="site-case-value">{gap_html}</p><p class="site-case-same">{note}</p>',
        "",
    )


@cache
def _evidence_entries() -> dict[str, dict[str, Any]]:
    """The evidence register, read once for every record."""
    return tables.load_evidence()


def _verification(case: dict[str, Any]) -> str:
    """How the bounds were verified and the case's disposition, as `STATUS.md` writes
    them (`render_research_tables`): what the frontier row's popover said until it went
    on 2026-10-03 (think-necq)."""
    origins = tables.verification_origins(case, _evidence_entries())
    notes = tables.case_disposition(case, _evidence_entries())
    return (
        '<div class="site-case-note"><span class="site-card-label">Verification</span>'
        f"<p>{_esc(origins)}</p><p>{_esc(notes)}</p></div>"
    )


def _rigidity(case: dict[str, Any]) -> str:
    rigidity = case.get("rigidity") or {}
    if not rigidity:
        return ""
    words = [
        str(rigidity.get(key, "")).replace("-", " ")
        for key in ("property", "assurance", "method")
        if rigidity.get(key)
    ]
    scope = rigidity.get("scope")
    detail = (
        f"<details><summary>Scope</summary><p>{_esc(' '.join(str(scope).split()))}</p>"
        "</details>"
        if scope
        else ""
    )
    evidence = rigidity.get("evidence") or []
    links = f"<p>Evidence: {frontier.evidence_links(evidence)}</p>" if evidence else ""
    return (
        '<div class="site-case-note"><span class="site-card-label">Rigidity</span>'
        f"<p>{_esc(', '.join(words))}</p>{links}{detail}</div>"
    )


def _regularization(case: dict[str, Any]) -> str:
    """Who regularized the drawing the atlas shows, and whether it is a pure
    regularization, which is no result, or one whose exact side a result registers, or
    where the atlas draws no regularized view, this project's regularization a result
    registers: the record's generated note (`devtools.regularized_drawings`), one short
    credit line, labelled for what it credits; nothing for a record without one."""
    field = case.get("regularization") or {}
    note = field.get("note")
    if not note:
        return ""
    # The label says a regularized drawing only where the page draws one: a view that ties
    # its house drawing on every goal is not the default picture (policy, section 12).
    drawn = any(item.get("view") for item in field.get("items") or []) and (
        case["n"] in frontier.drawn_regularized()
    )
    # A source's exact solve of the house is a conversion to an exact packing, not a
    # regularization (review A5 of #756), and the record's items say which (`kind`).
    items = field.get("items") or []
    solved = bool(items) and all(item.get("kind") == "exact-solve" for item in items)
    label = "Regularized drawing" if drawn else "Exact solve" if solved else "Regularization"
    # Where the layer holds a view that is not the default picture, the note itself opens
    # by saying the house drawing is drawn, and why (`regularized_drawings.case_note`).
    text = " ".join(str(note).split())
    return (
        f'<div class="site-case-note"><span class="site-card-label">{label}</span>'
        f"<p>{link_prose(_esc(text))}</p></div>"
    )


def _open_questions(case: dict[str, Any]) -> str:
    items = []
    for label, entries in (("Conflict", case["conflicts"]), ("Blocker", case["blockers"])):
        for entry in entries:
            kind = str(entry.get("kind", "")).replace("-", " ")
            items.append(
                f"<li><b>{label}</b> ({_esc(kind)}): {_esc(entry.get('detail', ''))} "
                f"{frontier.evidence_links(entry.get('evidence') or [])}</li>"
            )
    for note in case.get("priority_notes") or []:
        who = ", ".join(note.get("claimed_by") or [])
        items.append(
            f"<li><b>Priority</b>: {_esc(note.get('claim', ''))}"
            + (f" ({_esc(who)})" if who else "")
            + "</li>"
        )
    if not items:
        return ""
    return (
        '<div class="site-case-note"><span class="site-card-label">Open questions</span>'
        f'<ul class="site-case-list">{link_prose("".join(items))}</ul></div>'
    )


@cache
def _results_by_case() -> dict[int, list[Any]]:
    """Every registered result, filed under each case it concerns."""
    from devtools import overview_data  # noqa: PLC0415

    found: dict[int, list[Any]] = {}
    for result in overview_data.load().results:
        scope = result.record["scope"]
        if scope.get("asymptotic"):
            continue
        members = (
            scope["n_values"]
            if "n_values" in scope
            else range(scope["n_min"], scope["n_max"] + 1)
        )
        for n in members:
            found.setdefault(n, []).append(result)
    return found


def results_block(n: int) -> str:
    """Every result in the register that concerns case `n`: its rungs, summary, claim
    and records, and a link to its row in the results table."""
    from devtools.overview_data import tex_bounds  # noqa: PLC0415
    from devtools.overview_sections import (  # noqa: PLC0415
        _detail,  # pyright: ignore[reportPrivateUsage]
        _records,  # pyright: ignore[reportPrivateUsage]
        result_url,
        rung_chips,
    )

    results = sorted(_results_by_case().get(n, []), key=lambda r: r.id)
    if not results:
        return (
            '<p class="site-case-empty">No result in the register concerns this case; '
            "its bounds are the sources\u2019 and the record\u2019s.</p>"
        )
    items = []
    for result in results:
        record = result.record
        rungs = rung_chips(result)
        scope = record["scope"]
        count = (
            len(scope["n_values"])
            if "n_values" in scope
            else scope["n_max"] - scope["n_min"] + 1
        )
        # A result about many cases is repeated in each of their records, so it is
        # summarized there; its claim and records are one click away, in its row.
        broad = count > BROAD_RESULT
        where = f"{count} cases" if broad else f"n = {_esc(result.scope)}"
        detail = (
            ""
            if broad
            else f"<details><summary>Claim and records</summary>{_detail(result)}"
            f'<p class="site-records">{_records(result)}</p></details>'
        )
        items.append(
            f'<li class="site-case-result" data-result="{_esc(result.id)}">'
            f'<p class="site-case-result-head"><a href="{_esc(result_url(result.id))}">'
            f"{_esc(result.id)}</a> {rungs} "
            f'<span class="site-credit">{result.credit_html or _esc(result.credit)} '
            f"· {_esc(result.date)} · "
            f"{where}</span></p>"
            f'<p class="site-case-result-summary">{link_prose(tex_bounds(result.summary))}</p>'
            f"{detail}</li>"
        )
    return f'<ul class="site-case-results">{"".join(items)}</ul>'


def _sources(case: dict[str, Any]) -> str:
    items = []
    for resource in case.get("resources") or []:
        role = str(resource.get("role", "")).replace("-", " ")
        url = resource.get("url")
        key = _esc(resource.get("key", ""))
        name = f'<a href="{_esc(url)}">{key}</a>' if url else key
        items.append(f'<li>{name} <span class="site-credit">{_esc(role)}</span></li>')
    if not items:
        return ""
    return f'<ul class="site-case-list site-case-sources">{"".join(items)}</ul>'


def packing_figure(n: int, *, units: int = 1000, upper: dict[str, Any] | None = None) -> str:
    """The case's default picture in its canonical pose and optional best-known
    side/source caption.

    Where the default picture is the case's regularized view (regularization policy,
    section 12), the figure draws the view and its caption carries the regularization's
    credit line (section 7). The figure is drawn in the case's flip regularization
    (section 13, `render_frontier_page.default_svg`). Wherever it differs from the house
    drawing as published, because it draws the view or because the pose turns it, the
    house drawing follows one click away, in a disclosure named "As published", with its
    source's credit (`as_published`).
    """
    regularized = n in frontier.drawn_regularized()
    published = regularized or not frontier.default_pose(n).identity
    caption = []
    if upper is not None:
        caption.append(
            f"The best packing known for {n} square{'s' if n != 1 else ''}, "
            f"side {_math(bound_tex(upper))}, "
            f"{frontier.credit(upper.get('found_by'), upper.get('found_year'), n=n)}"
        )
    if regularized:
        from devtools.default_drawings import credit_line  # noqa: PLC0415

        caption.append(
            f'<span class="site-case-regularized">{link_prose(_esc(credit_line(n)))}</span>'
        )
    figcaption = f"<figcaption>{'. '.join(caption)}</figcaption>" if caption else ""
    return (
        f'<figure class="site-case-figure">{frontier.default_svg(n, units=units)}'
        f"{figcaption}</figure>{as_published(n, units=units) if published else ''}"
    )


def as_published(n: int, *, units: int = 1000) -> str:
    """The house drawing of a case whose figure is its regularized view or is turned by
    its flip regularization, as published: a disclosure under the figure, closed until
    it is pressed, holding the house rendering of the record's witness in its source's
    pose and its credit. Without scripts it opens as any `details` does.

    The credit is the finders' and the source whose packing the house drawing pictures
    (`devtools.pictured_source`, the rule the atlas builder reads the witness by), which
    is not always the source of the side: where an exact optimum of a packing reports the
    side, the packing is its finder's. A record that names no finder is credited to its
    source alone."""
    from devtools.build_bound_citations import load_case  # noqa: PLC0415
    from devtools.pictured_source import pictured_source_key  # noqa: PLC0415

    upper = load_case(n)["reported_upper_bound"]
    credit = frontier.credit(upper.get("found_by"), upper.get("found_year"), n=n)
    key = pictured_source_key(n, str(upper.get("source_key") or ""))
    finders = f", {credit}" if credit else ""
    source = f' <span class="site-credit">{_esc(key)}</span>' if key else ""
    return (
        '<details class="site-case-published"><summary>As published</summary>'
        '<figure class="site-case-figure site-case-published-figure">'
        f"{frontier.packing_svg(n, units=units)}"
        "<figcaption>The packing as published, in its source\u2019s pose"
        f"{finders}{source}</figcaption></figure>"
        "</details>"
    )


def visual_summary(n: int, *, drawing: bool = True) -> str:
    """The shared number line, main bound statement, badges and source facts.

    A standalone summary includes the packing figure. Case and result records place
    that same figure before their count heading and pass `drawing=False`, retaining
    the number line and all facts below it.
    """
    from devtools.result_overview import (  # noqa: PLC0415
        film_bound,
        film_facts,
        film_facts_html,
        gap_bar,
    )

    fact = film_facts()[n]
    figure = packing_figure(n) if drawing else ""
    return (
        '<section class="site-case-summary site-atlas-pop" aria-label="Visual summary" '
        'data-kpress-prose-font="sans">'
        f"{figure}"
        f'<div class="site-case-summary-facts">{gap_bar(fact)}'
        f'<p class="site-atlas-pop-head">Proven</p>{film_bound(fact)}'
        f"{film_facts_html(fact)}</div></section>"
    )


def record_head(
    case: dict[str, Any],
    *,
    first: int,
    last: int,
    corrects: Mapping[str, str] | None = None,
) -> str:
    """The record's head, its visual summary and the rest of its structured part, as
    one HTML block. Its links are written from the site's root, as every page's are,
    and each record file writes them again from its own directory (`rebase_links`). The
    case count keeps ordinary ink. Where the bound corrects a
    published result, the status row names that work (`corrects_tag`)."""
    from devtools.overview_sections import (  # noqa: PLC0415
        SERIF_MATH,
        arrow_icon,
        case_status_chip,
    )
    from devtools.repo_links import branch_file  # noqa: PLC0415
    from devtools.result_overview import case_badges  # noqa: PLC0415

    n = case["n"]
    status = case["status"]
    chip = case_status_chip(status)
    reported = ""
    if case["reported_status"] != status:
        reported = f' <span class="site-credit">reported {_esc(case["reported_status"])}</span>'
    count = _math(f"n = {n}")
    correction = corrects_tag(corrects)
    steps = "".join(
        case_step(neighbour, rel=rel, arrow=arrow_icon(direction))
        for neighbour, rel, direction in ((n - 1, "prev", "left"), (n + 1, "next", "right"))
        if first <= neighbour <= last
    )
    upper, lower = case["reported_upper_bound"], case["reported_lower_bound"]
    evidence = list(dict.fromkeys(case["evidence"]))
    source = f"packing/frontier/n-{n:03d}.md"
    verified_lower = _verified_panel(
        "Verified lower bound", case["verified_lower_bound"], lower, corrects
    )
    return (
        f'<header class="site-case-head" data-kpress-prose-font="sans">'
        '<span class="site-card-label site-case-eyebrow">Case record</span>'
        f'<div class="site-case-title-line"><p class="site-case-title" {SERIF_MATH}>{count}</p>'
        f'<nav class="site-case-steps" aria-label="Cases">{steps}</nav></div>'
        f"{packing_figure(n, upper=upper)}"
        f'<p class="site-case-status">{case_badges(n)}{correction}{reported}{chip}</p>'
        f'<p class="site-case-interval" {SERIF_MATH}>{_math(interval_tex(case))}</p></header>'
        f"{visual_summary(n, drawing=False)}"
        '<div class="site-case-data" data-kpress-prose-font="sans">'
        '<h3 class="site-case-heading">Bounds</h3>'
        '<div class="site-case-bounds">'
        f"{_upper_panel(case)}"
        f"{_verified_panel('Verified upper bound', case['verified_upper_bound'], upper)}"
        f"{_lower_panel(case)}"
        f"{verified_lower}"
        f"{_gap_panel(case)}</div>"
        f'<h3 class="site-case-heading">Results in the register</h3>{results_block(n)}'
        f"{_verification(case)}{_rigidity(case)}{_regularization(case)}"
        f"{_open_questions(case)}"
        '<div class="site-case-note"><span class="site-card-label">Evidence and sources</span>'
        f"<details><summary>{len(evidence)} evidence entries</summary>"
        f"<p>{frontier.evidence_links(evidence)}</p></details>{_sources(case)}</div>"
        f'<p class="site-case-links"><a href="frontier.html#n-{n}">In the Finite Frontier</a>'
        f' <a class="site-case-github" href="{branch_file(source)}">On GitHub</a></p></div>'
    )


def _body(n: int) -> tuple[str, str]:
    """The case file's title line and its prose, as this page sets them."""
    text = (tables.FRONTIER / f"n-{n:03d}.md").read_text(encoding="utf-8")
    body = text.split("---\n", 2)[2]
    title, _, rest = body.strip().partition("\n")
    if not title.startswith("# "):
        title, rest = "", body
    heading = title.removeprefix("# ").strip()
    return heading, rest


#: What brackets each record in the one render of every record (`_rendered`), so each
#: can be cut out whole into its own file.
_RECORD_OPEN = "<!-- case-record {n} -->"
_RECORD_CLOSE = "<!-- /case-record -->"
_PROFILE_PROSE_OPEN = "<!-- profile-prose -->"
_PROFILE_PROSE_CLOSE = "<!-- /profile-prose -->"


def _profile_prose(page: str) -> str:
    """Link the explicitly bracketed case narrative after Markdown rendering."""
    return re.sub(
        re.escape(_PROFILE_PROSE_OPEN) + r"(.*?)" + re.escape(_PROFILE_PROSE_CLOSE),
        lambda match: link_prose(match[1]),
        page,
        flags=re.DOTALL,
    )


def record_markdown(
    case: dict[str, Any],
    *,
    first: int,
    last: int,
    corrects: Mapping[str, str] | None = None,
) -> str:
    """One case's record: its head, visual summary and structured part, then the case
    file's prose, bracketed for cutting out (`_RECORD_OPEN`). It is a `section` here and
    an `article` in its own file (`_records`)."""
    n = case["n"]
    heading, prose = _body(n)
    shown = prose_markdown(f"# {heading}\n") if heading else ""
    head = record_head(case, first=first, last=last, corrects=corrects)
    return (
        f"{_RECORD_OPEN.format(n=n)}\n"
        f'<section class="site-case" data-case="{n}" data-status="{_esc(case["status"])}">\n'
        f"{head}\n\n"
        '<div class="site-case-prose">\n\n'
        f"{_PROFILE_PROSE_OPEN}\n{shown.strip()}\n\n{prose_markdown(prose)}\n"
        f"{_PROFILE_PROSE_CLOSE}\n\n</div>\n\n</section>\n"
        f"{_RECORD_CLOSE}"
    )


def index_html(cases: list[dict[str, Any]]) -> str:
    """Every case as a link to its record file, marked solved or open, which the record
    page (`case-page.js`) opens in place."""
    links = "".join(
        f'<a href="{case_url(case["n"])}" data-case="{case["n"]}" '
        f'data-status="{_esc(case["status"])}">{case["n"]}</a>'
        for case in cases
    )
    return (
        '<nav class="site-case-index site-wide" id="cases" aria-label="Every case" '
        f'data-case-index data-kpress-prose-font="sans">{links}</nav>'
    )


#: Where the record page shows one record, in place of every record.


def cases_markdown(fill: Any) -> str:
    """The article: its prose from the template, the index and every record, each
    bracketed so it can be cut out (`_rendered`)."""
    cases = frontier.frontier_cases()
    corrected = frontier.corrected_lower_bounds()
    first, last = min(c["n"] for c in cases), max(c["n"] for c in cases)
    records = "\n\n".join(
        record_markdown(
            case,
            first=first,
            last=last,
            corrects=corrected.get(case["n"]),
        )
        for case in cases
    )
    values = {
        "COUNT": str(len(cases)),
        "LAST_N": str(last),
        "INDEX": index_html(cases),
        "RECORDS": f'<div class="site-case-records" data-case-records>\n\n{records}\n\n</div>',
    }
    template = CASES_ARTICLE.read_text(encoding="utf-8")
    return fill(template, values, where=CASES_ARTICLE.name)


CASES_DESCRIPTION = (
    "Every tracked case of packing n unit squares in the smallest square, one record "
    "each: the best packing known, every bound and its credit, and its results."
)


def cases_meta() -> PageMeta:
    """What the record page says of itself in its head (`render_overview.head_tags`): its
    name, its sentence and its address. The forwarder at its old address, `cases.html`,
    previews it with the same record (`render_overview.forwarded_metas`)."""
    from devtools.render_overview import PageMeta  # noqa: PLC0415

    return PageMeta("Case Records", CASES_DESCRIPTION, CASES_PAGE)


def reserve_case_images(markup: str) -> str:
    """Reserve each locally published case figure before its lazy image loads."""
    from devtools.render_overview import image_dimensions  # noqa: PLC0415

    dimensions = {name: image_dimensions(source) for name, source in CASE_IMAGE_FILES.items()}

    def reserve(match: re.Match[str]) -> str:
        tag = match.group(0)
        source = re.search(r'\ssrc="([^"]+)"', tag)
        if source is None or source[1] not in dimensions:
            return tag
        width, height = dimensions[source[1]]
        for name, value in (("width", width), ("height", height)):
            attribute = re.compile(rf'\s{name}="[^"]*"')
            tag = attribute.sub("", tag)
            tag = f'{tag[:-1]} {name}="{value}">'
        return tag

    return re.sub(r"<img\b[^>]*>", reserve, markup)


@cache
def _rendered() -> str:
    """Every record as one kpress page, with the case files' links made to work, its
    links written from the site's root. The record page and each record file are cut
    from it (`cases_page`, `case_records`).

    The prose's links are rewritten as a reader document's are (`site_documents`): a
    link to another case file becomes that case's record file, a link to the results
    register the results table, at the result's row when its text is a result's id
    (`site_documents.RECORD_PAGES`), a link to a rendered document its page, and
    anything else its link on `main`; a link the record itself writes to a served page
    or to a record file is kept.
    """
    from devtools import render_overview, site_documents  # noqa: PLC0415
    from devtools.repo_links import repository_tree  # noqa: PLC0415

    numbers = [int(path.stem.split("-")[1]) for path in tables.FRONTIER.glob("n-*.md")]
    context = site_documents.LinkContext(
        CASES_PAGE,
        repository_tree(),
        "packing/frontier",
        served=frozenset(
            {*site_documents.served_pages(), "./", CASES_HOME, *(case_url(n) for n in numbers)}
        ),
        aliases={
            **site_documents.RECORD_PAGES,
            **{
                source.relative_to(PACKING.parent).as_posix(): name
                for name, source in CASE_IMAGE_FILES.items()
            },
            **{f"packing/frontier/n-{n:03d}.md": case_url(n) for n in numbers},
        },
    )
    report = site_documents.LinkReport()
    meta = cases_meta()
    rendered = render_overview.kpress_page(
        cases_markdown(render_overview.fill),
        name=meta.path,
        current="atlas",
        title=meta.name,
        description=meta.description,
        toc=False,
        rewrite_body=lambda text: reserve_case_images(
            _profile_prose(site_documents.rewrite_article(text, context=context, report=report))
        ),
        page_scripts=(CASE_PAGE_SCRIPT,),
        prepare_math=False,
    )
    # Reader documents validate together when published. Case records only need
    # their rendered IDs when a rewritten link actually names a reader anchor.
    reader_pages = site_documents.site_documents() if report.anchors else {}
    problems = site_documents.unresolved({**reader_pages, CASES_PAGE: rendered}, report)
    if problems:
        listing = "\n  ".join(problems)
        raise SystemExit(f"{len(problems)} unresolved links in the case records:\n  {listing}")
    refuse_footnotes(rendered.html)
    return rendered.html


#: What kpress writes on a footnote's mark in the text.
FOOTNOTE_MARK = "data-kpress-footnote-ref"


def refuse_footnotes(page: str) -> None:
    """Refuse the one render of every record if a case file has a footnote: kpress
    gathers footnotes at the foot of the page, after the last record, so one would be
    cut off from its record file. Refused until a record carries its own."""
    if FOOTNOTE_MARK in page:
        raise SystemExit("a case file has a footnote, which its record file would lose")


#: A heading kpress wrote, with its id and its content.
_HTML_HEADING = re.compile(r'(<h([1-6])\b[^>]*?\sid=")([^"]*)("[^>]*>)(.*?)(</h\2>)', re.DOTALL)
#: A formula as kpress writes one, which a heading's id leaves out, as kpress's does.
_MATH_MARKUP = re.compile(r'<(span|div) class="kpress-math[ "].*?</math></\1></\1>', re.DOTALL)
_NUMERIC_ENTITY = re.compile(r"&#(?:x[0-9a-fA-F]+|[0-9]+);")


def compact_math_entities(record: str) -> str:
    """Use XML-equivalent UTF-8 for padded numeric references in generated math.

    Case prose goes through KPress's Markdown renderer, while the generated bound
    panels already use this encoding through `overview_data.math_html`.
    Keep XML delimiters escaped and leave all surrounding markup untouched.
    """

    def compact(match: re.Match[str]) -> str:
        return _NUMERIC_ENTITY.sub(
            lambda entity: html.escape(html.unescape(entity[0]), quote=True), match[0]
        )

    return _MATH_MARKUP.sub(compact, record)


class _OptionalAttributeQuotes(HTMLParser):
    """Locate optional HTML quotes while retaining foreign XML and article anchors."""

    ATOMS = re.compile(
        r'^(<span) class="(mord|mop|mbin|mrel|mopen|mclose|mpunct|minner)"(?=[\t\n\f\r >])'
    )
    HTML_CLASSES = re.compile(r'^(<[a-z][a-z0-9-]*) class="([A-Za-z0-9_-]+)"(?=[\t\n\f\r >])')
    ATTRIBUTES = re.compile(
        r"""[\t\n\f\r ]+(?P<name>[^\t\n\f\r \"'<>/=]+)"""
        r"""(?:[\t\n\f\r ]*=[\t\n\f\r ]*"""
        r"""(?:(?P<double>"(?P<value>[^"]*)")|'[^']*'|[^\t\n\f\r \"'=<>`]+))?"""
    )
    TOKEN = re.compile(r"""[^\t\n\f\r \"'=<>`]+""")

    def __init__(
        self,
        record: str,
        *,
        all_html_classes: bool = False,
        result_article_attributes: bool = False,
        profile_links: bool = False,
    ) -> None:
        super().__init__(convert_charrefs=False)
        self.pattern = self.HTML_CLASSES if all_html_classes else self.ATOMS
        self.result_article_attributes = result_article_attributes
        self.profile_links = profile_links
        self.lines = [0, *(match.end() for match in re.finditer("\n", record))]
        self.foreign = 0
        self.article = 0
        self.target: int | None = None
        self.changes: list[tuple[int, int, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"math", "svg"}:
            self.foreign += 1
        if self.foreign:
            return
        if tag == "article":
            self.article += 1
            if (
                self.target is None
                and "site-result" in (dict(attrs).get("class") or "").split()
            ):
                self.target = self.article
            # Complete articles keep the quoted extraction anchor used by site consumers.
            return
        original = self.get_starttag_text()
        assert original is not None
        compact = original
        if self.result_article_attributes and self.target is not None:

            def unquote(match: re.Match[str]) -> str:
                value = match["value"]
                if (
                    value is None
                    or not self.TOKEN.fullmatch(value)
                    # Shared-asset discovery still consumes quoted href/src references.
                    or match["name"].lower() == "src"
                    or (match["name"].lower() == "href" and "assets/" in value)
                    # Without separating whitespace, an unquoted value absorbs '/>'.
                    or original[match.end() : match.end() + 1] == "/"
                ):
                    return match[0]
                return match[0][: -len(match["double"])] + value

            compact = self.ATTRIBUTES.sub(unquote, compact)
        if self.profile_links and tag == "a":

            def profile_href(match: re.Match[str]) -> str:
                value = match["value"]
                if (
                    match["name"].lower() == "href"
                    and value is not None
                    and re.fullmatch(r"(?:\.\./)*profiles/[a-z0-9-]+\.html", value)
                ):
                    return match[0][: -len(match["double"])] + value
                return match[0]

            compact = self.ATTRIBUTES.sub(profile_href, compact)
        compact = self.pattern.sub(r"\1 class=\2", compact)
        if compact != original:
            line, column = self.getpos()
            start = self.lines[line - 1] + column
            self.changes.append((start, start + len(original), compact))

    def handle_endtag(self, tag: str) -> None:
        if tag in {"math", "svg"}:
            self.foreign -= 1
        if tag == "article" and not self.foreign:
            if self.target == self.article:
                self.target = None
            self.article -= 1


def compact_visual_math_classes(
    record: str,
    *,
    all_html_classes: bool = False,
    result_article_attributes: bool = False,
    profile_links: bool = False,
) -> str:
    """Omit optional HTML quotes, retaining SVG/MathML XML and article anchors.

    Cases compact KaTeX atom classes and may opt in to unquoted profile hrefs.
    Complete result pages opt in to every
    first-position class with one ASCII identifier, plus valid unquoted attribute
    tokens inside their result article. Source bodies and other page attributes keep
    their quotes. Complete attribute tokens protect attribute-like text inside values.
    """
    parser = _OptionalAttributeQuotes(
        record,
        all_html_classes=all_html_classes,
        result_article_attributes=result_article_attributes,
        profile_links=profile_links,
    )
    parser.feed(record)
    parser.close()
    pieces = []
    cursor = 0
    for start, end, replacement in parser.changes:
        pieces.extend((record[cursor:start], replacement))
        cursor = end
    pieces.append(record[cursor:])
    return "".join(pieces)


def _own_ids(record: str) -> str:
    """`record` with its headings' ids its own. kpress gives every heading of the one
    render an id unique across all of it, so a case's heading was `the-packing-312` for
    the 312 records above it, and one heading more in an earlier case renumbered every
    later record's, breaking a shared `cases/N.html#…`. Each id is made again from its
    heading's text with kpress's own slugger, counted within the record alone, and the
    record's links to its own headings follow."""
    from kpress.format._github_slugger import GithubSlugger  # noqa: PLC0415

    slugger = GithubSlugger()
    renamed: dict[str, str] = {}

    def heading(match: re.Match[str]) -> str:
        text = html.unescape(re.sub(r"<[^>]+>", "", _MATH_MARKUP.sub("", match.group(5))))
        new = slugger.slug(text) or f"section-{len(renamed) + 1}"
        renamed[match.group(3)] = new
        return f"{match.group(1)}{new}{match.group(4)}{match.group(5)}{match.group(6)}"

    record = _HTML_HEADING.sub(heading, record)
    return re.sub(
        r'href="#([^"]+)"',
        lambda m: f'href="#{renamed.get(html.unescape(m.group(1)), m.group(1))}"',
        record,
    )


def _records(page: str) -> dict[int, str]:
    """Each record's markup, cut from the one render of every record, by case, as the
    article it is in its own file, its headings' ids its own (`_own_ids`). In the one
    render it is a `section`: the page's own article holds every record, and the site's
    link rewriting reads that article to its first close
    (`site_documents.rewrite_article`)."""
    found: dict[int, str] = {}
    for match in re.finditer(
        r"<!-- case-record (\d+) -->(.*?)" + re.escape(_RECORD_CLOSE), page, re.DOTALL
    ):
        record = match.group(2).strip()
        if not (
            record.startswith('<section class="site-case"') and record.endswith("</section>")
        ):
            raise SystemExit(f"n = {match.group(1)}: the record is not one section")
        record = compact_math_entities(record)
        found[int(match.group(1))] = _own_ids(
            mark_case_links(
                "<article"
                + record.removeprefix("<section").removesuffix("</section>")
                + "</article>"
            )
        )
    return found


def cases_page() -> Page:
    """The static case index, with constrained forwarding for published aliases."""
    from devtools import site_math  # noqa: PLC0415
    from devtools.render_overview import Page  # noqa: PLC0415

    page = _rendered()
    start = page.index(_RECORD_OPEN.format(n=min(_records(page))))
    end = page.rindex(_RECORD_CLOSE) + len(_RECORD_CLOSE)
    shell = page[:start] + page[end:]
    return Page(CASES_PAGE, rebase_links(site_math.prepare(shell), CASES_DIR))


def _description(case: dict[str, Any]) -> str:
    """Record-derived bound bracket, credit and status for a shared case address."""
    from decimal import Decimal  # noqa: PLC0415

    lower = format(Decimal(str(case["verified_lower_bound"]["value"])), ".9g")
    upper = format(Decimal(str(case["verified_upper_bound"]["value"])), ".9g")
    credit = ", ".join(
        case["reported_upper_bound"].get("found_by") or ["the recorded construction"]
    )
    state = "proved optimal" if case["status"] == "proved" else "open"
    squares = "unit square" if case["n"] == 1 else "unit squares"
    description = (
        f"Packing {case['n']} {squares}: verified side bounds {lower} to {upper}; "
        f"best packing by {credit}. Case {state}."
    )
    if len(description) > 160:
        description = (
            f"Packing {case['n']} {squares}: verified side bounds {lower} to {upper}. "
            f"Case {state}; bounds, packing and credited sources."
        )
    return description


def case_records(*, only: tuple[int, ...] | None = None) -> list[Page]:
    """Complete canonical pages, optionally just the requested counts.

    Subsets are cut from the same full raw render, preserving KPress's cross-case
    IDs. Selecting before math preparation keeps small browser fixtures inexpensive.
    Publication omits `only` and still prepares every case.
    """
    from devtools import site_math  # noqa: PLC0415
    from devtools.render_overview import (  # noqa: PLC0415
        PageMeta,
        breadcrumb_data,
        static_content_page,
    )

    raw = _records(_rendered())
    if only is not None:
        selected = tuple(sorted(set(only)))
        if not selected:
            raise ValueError("a case subset must request at least one count")
        unknown = set(selected) - raw.keys()
        if unknown:
            raise ValueError(f"unknown case counts: {sorted(unknown)}")
        raw = {n: raw[n] for n in selected}
    prepared = site_math.prepare(
        "".join(
            f"<!-- static-case {n} -->{record}<!-- /static-case -->"
            for n, record in raw.items()
        )
    )
    records = {
        int(match[1]): match[2]
        for match in re.finditer(
            r"<!-- static-case (\d+) -->(.*?)<!-- /static-case -->", prepared, re.DOTALL
        )
    }
    pages = []
    for case in frontier.frontier_cases():
        n = case["n"]
        if only is not None and n not in raw:
            continue
        name = case_url(n)
        title = f"{n} Unit Squares in a Square: Bounds and Best Packing"
        meta = PageMeta(
            title,
            _description(case),
            name,
            structured_data=(
                breadcrumb_data(
                    ("Home", "index.html"), ("Atlas", "atlas.html"), (f"n = {n}", name)
                ),
            ),
        )
        record = records[n]
        record = re.sub(
            r'<p class="site-case-title"([^>]*)>(.*?)</p>',
            r'<h1 class="site-case-title" id="case-title"\1>\2</h1>',
            record,
            count=1,
            flags=re.DOTALL,
        )
        page = static_content_page(record, meta=meta, current="atlas")
        # Compact only after the page's quoted root links have been rebased to cases/.
        # Optional href quotes retain every link within the case-page byte ceiling.
        pages.append(
            page._replace(html=compact_visual_math_classes(page.html, profile_links=True))
        )
    return pages
