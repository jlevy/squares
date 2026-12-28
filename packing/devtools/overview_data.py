"""The overview page's facts, read from the record and nowhere else.

The overview states the problem's central bracket, the headline results, a table of
every registered result, and counts of how each is verified. Each of those is a view of
something the repository already records and already gates:

- results, their rungs, credit and grouping: `frontier/results.yaml`, grouped and
  ordered by `devtools.render_results` so the page and `RESULTS.md` cannot disagree;
- case bounds and status: the `SquarePackingCase/v2` records in `frontier/n-NNN.md`,
  loaded by `devtools.render_research_tables.load_cases`;
- which lower bounds are recent, and which results they rest on:
  `atlas/known-best/bound-citations.json`, which the atlas star reads too;
- evidence, retained source copies and reviews: `frontier/evidence.yaml`;
- each result's status, how far this project's workflow has taken it:
  `devtools.result_status`, which `RESULTS.md`'s status column reads too;
- whether a result is superseded, and the survey's counts:
  `devtools.render_recent_results`, so the page and the register view cannot disagree
  about any of them.

Counts are of *declared* rungs. `check_results` accepts a declared rung below the one
it derives when a `composition` note explains why, so re-deriving here would disagree
with the record; the page runs after that gate instead.
"""

from __future__ import annotations

import bisect
import html
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from typing import Any

from devtools import render_results, result_status
from devtools.build_bound_citations import load_case
from devtools.migrate_math import classify
from devtools.register_prose import LINK, paragraphs
from devtools.render_recent_results import (
    RecentCounts,
    Row,
    Supersession,
    load_records,
    recent_counts,
    recent_rows,
    standing,
    supersessions,
)
from devtools.repo_links import path_kind, repo_url
from devtools.result_credit import credit_line, regularization_sentence, result_credit_html
from devtools.significance import headline as first_sentence
from sqpack.known_best import sorted_case_paths
from sqpack.yamlio import safe_load

PACKING = Path(__file__).resolve().parents[1]
REPO = PACKING.parent
RESULTS = PACKING / "frontier" / "results.yaml"
EVIDENCE = PACKING / "frontier" / "evidence.yaml"
BIBLIOGRAPHY = PACKING / "resources" / "bibliography.yaml"
CITATIONS = PACKING / "atlas" / "known-best" / "bound-citations.json"
#: The atlas figure's per-case facts, which the ascent film's panel is drawn from.
COMPOSITE = PACKING / "atlas" / "known-best" / "composite-figure.json"
FRONTIER = PACKING / "frontier"

#: Typography the page prints, written as escapes for the reason `render_results` gives:
#: a literal one is invisible in a diff and ambiguous on sight.
APOSTROPHE = "\u2019"
EN_DASH = "\u2013"

#: Every file this module reads, for the renderer's declared inputs.
INPUTS: tuple[Path, ...] = (
    Path(__file__).resolve(),
    RESULTS,
    EVIDENCE,
    BIBLIOGRAPHY,
    CITATIONS,
    COMPOSITE,
    FRONTIER,
    PACKING / "devtools" / "render_results.py",
    PACKING / "devtools" / "result_credit.py",
    PACKING / "devtools" / "render_recent_results.py",
    PACKING / "devtools" / "migrate_math.py",
    PACKING / "devtools" / "significance.py",
    PACKING / "devtools" / "render_research_tables.py",
    REPO / "epistemics.md",
)

#: A result about more cases than this links to the frontier atlas, not to each case.
CASE_LINKS = 4

#: The ASCII relations the register's prose uses, and their LaTeX.
_RELATIONS = {">=": r"\ge", "<=": r"\le", ">": ">", "<": "<", "=": "="}
_NUMBER = r"[0-9]+(?:/[0-9]+|\.[0-9]+(?:\.\.\.|…)?)?"
_VALUE = rf"{_NUMBER}(?:\s*\+\s*[0-9]+/sqrt\([0-9]+\))?"
_RELATION = r"(?:>=|<=|>|<|=)"
#: The runs of register prose that are mathematics: a bound on one or more `s(n)`, a
#: range of `N`, a grid's `k x k`, a side compared with a value, a bare `s(n)`, and `n = 5`.
MATH = re.compile(
    rf"(?:s\([0-9]+\),\s*)*s\([0-9]+\)\s*{_RELATION}\s*{_VALUE}"
    rf"|\b[0-9]+\s*<=\s*N\s*<=\s*[0-9]+"
    rf"|\b[0-9]+ x [0-9]+(?= grid)"
    rf"|(?<=side )>=\s*{_VALUE}"
    r"|\bs\((?:[0-9]+|N|n)\)"
    r"|\b[nN] = [0-9]+\b"
)


def prose_tex(run: str) -> str:
    """One run matched by `MATH`, rewritten from the register's ASCII into TeX."""
    run = re.sub(r"([0-9]+)/sqrt\(([0-9]+)\)", r"\1/\\sqrt{\2}", run)
    run = re.sub(r"(?<=[0-9]) x (?=[0-9])", r" \\times ", run)
    run = re.sub(r"\s*(>=|<=|>|<|=)\s*", lambda m: f" {_RELATIONS[m.group(1)]} ", run)
    return run.replace("...", r"\ldots").replace("…", r"\ldots").strip()


#: How many digits a quotient has, over and under its solidus together, before a line
#: may end inside it (`breakable_quotients`). The longest quotient the register holds
#: under it, `3875000000/999999999`, is 19 digits and one piece 197 pixels wide in a
#: table of results; the four over it are 33 to 40 digits.
LONG_QUOTIENT = 24

#: A quotient of whole numbers, with a root over the solidus or without one.
_QUOTIENT = re.compile(r"(?<![0-9.])([0-9]+(?:\\sqrt\{[0-9]+\})?)/([0-9]+)(?![0-9.])")


def breakable_quotients(tex: str) -> str:
    r"""`tex` with the solidus of each long quotient set as a binary operator.

    KaTeX ends a line of inline math only after a relation or a binary operator at the
    top level of a formula, and a solidus is neither. So
    `955000\sqrt{2073600042893309449}/359341754646249 =` was one piece, 395 pixels of a
    table of results, and four such quotients held the result column to 411 pixels
    whatever the window. A quotient of more than `LONG_QUOTIENT` digits, at the top
    level, is written `…\mathbin{/}…`: a line may end after the solidus, as it may after
    a `+`, and the solidus is spaced as an operator, which a quotient that long reads
    better with on one line too. A shorter quotient, and one inside a group, is left
    as it is.
    """

    def spaced(match: re.Match[str]) -> str:
        before = tex[: match.start()]
        digits = sum(character.isdigit() for character in match.group(0))
        if digits <= LONG_QUOTIENT or before.count("{") != before.count("}"):
            return match.group(0)
        return rf"{match.group(1)}\mathbin{{/}}{match.group(2)}"

    return _QUOTIENT.sub(spaced, tex)


def math_html(tex: str, *, display: bool = False, native: str | None = None) -> str:
    """kpress's own math markup for `tex`, for math inside a raw HTML block.

    kpress sets `$…$` as math only in Markdown text; inside an HTML block it stays
    literal. This is the span its Markdown renderer emits: TeX that the page's KaTeX
    scripts enhance, with server-rendered MathML as the no-script fallback. When
    `native` names a native-table surface (such as `"results"`), emit validated
    semantic MathML directly, mirroring `render_frontier_page.math_html`.
    """
    from kpress.format.markdown import (  # noqa: PLC0415
        _render_math,  # pyright: ignore[reportPrivateUsage]
    )

    rendered = _render_math(
        tex, display="display" if display else "inline", math="auto", env={}
    )
    # MathML's padded numeric entities and their UTF-8 characters have identical XML
    # semantics. Keep XML delimiters escaped; neither attributes nor math state change.
    rendered = re.sub(
        r"&#(?:x[0-9a-fA-F]+|[0-9]+);",
        lambda match: html.escape(html.unescape(match[0]), quote=True),
        rendered,
    )
    if native is None:
        return rendered
    roots = re.findall(r"<math\b[^>]*>.*?</math>", rendered, re.DOTALL)
    if 'data-kpress-math-error="true"' in rendered or len(roots) != 1:
        raise ValueError(f"{native} table mathematics has missing, ambiguous or errored MathML")
    try:
        semantic = ET.fromstring(roots[0])
    except ET.ParseError as error:
        raise ValueError(f"{native} table mathematics has malformed MathML") from error
    ns = "{http://www.w3.org/1998/Math/MathML}"
    tokens = {f"{ns}{tag}" for tag in ("mi", "mn", "mo", "mtext", "ms")}
    if (
        semantic.tag != f"{ns}math"
        or semantic.find(f".//{ns}merror") is not None
        or not any(
            node.tag in tokens and "".join(node.itertext()).strip() for node in semantic.iter()
        )
    ):
        raise ValueError(f"{native} table mathematics has invalid or empty semantic MathML")
    return (
        f'<span class="kpress-math kpress-math-inline" '
        f'data-site-native-math="{html.escape(native, quote=True)}">' + roots[0] + "</span>"
    )


#: One inline code span in register prose. Headlines write their mathematics this way
#: (`s(11) ≥ 31/8`), as `RESULTS.md` prints them.
_CODE_SPAN = re.compile(r"`([^`\n]+)`")


def _prose_html(text: str, *, native: str | None = None) -> str:
    """Escape plain register prose, setting each ASCII mathematical run as inline math
    and each Markdown link to a web address (`register_prose.LINK`) as a link."""
    parts: list[str] = []
    last = 0
    for link in LINK.finditer(text):
        parts.append(_math_html(text[last : link.start()], native=native))
        href = html.escape(link.group(2), quote=True)
        parts.append(f'<a href="{href}">{_math_html(link.group(1), native=native)}</a>')
        last = link.end()
    parts.append(_math_html(text[last:], native=native))
    return "".join(parts)


def _math_html(text: str, *, native: str | None = None) -> str:
    """Escape a run of register prose, setting each ASCII mathematical run as math."""
    parts: list[str] = []
    last = 0
    for match in MATH.finditer(text):
        parts.append(html.escape(text[last : match.start()], quote=False))
        parts.append(math_html(breakable_quotients(prose_tex(match.group(0))), native=native))
        last = match.end()
    parts.append(html.escape(text[last:], quote=False))
    return "".join(parts)


def _code_span_html(content: str, *, native: str | None = None) -> str:
    """A code span as math when `migrate_math` reads it as mathematics, else as code."""
    classified = classify(content)
    if classified.kind == "math" and classified.latex:
        return math_html(breakable_quotients(classified.latex), native=native)
    return f"<code>{html.escape(content, quote=False)}</code>"


def tex_bounds(text: str, *, native: str | None = None) -> str:
    """Escape register prose for HTML and set each mathematical run in it as inline math.

    A code span is judged by `devtools.migrate_math.classify`, the rule the reader
    documents were migrated by, so a headline's `` `s(11) ≥ 31/8` `` is set as math and
    an identifier stays code; prose outside code spans is read as before. A long
    quotient in either may end a line after its solidus (`breakable_quotients`).
    """
    parts: list[str] = []
    last = 0
    for match in _CODE_SPAN.finditer(text):
        parts.append(_prose_html(text[last : match.start()], native=native))
        parts.append(_code_span_html(match.group(1), native=native))
        last = match.end()
    parts.append(_prose_html(text[last:], native=native))
    return "".join(parts)


def prose_html(text: object, *, between: str = "<br><br>") -> str:
    """A register prose field as HTML: each paragraph set by `tex_bounds`, the
    paragraphs kept apart by `between`. A field of one paragraph reads as it always did."""
    return between.join(tex_bounds(paragraph) for paragraph in paragraphs(text))


#: An `id: NAME` anchor, whole: the longest run of name characters after `id: `.
_ID_ANCHOR = re.compile(r"id: ([\w-]+)")
#: The same anchor wherever one starts, read without consuming it: a name can end in
#: `id`, so one anchor can start inside the name of another (`id: grid: E-a`).
_ID_ANCHOR_AT = re.compile(r"(?=id: ([\w-]+))")


@dataclass(frozen=True)
class LineIndex:
    """One file's text and where each of its lines starts, read once for many anchors.

    `load` asks for 386 anchors into the register and the evidence file, which are 0.5
    and 1.0 MB. Reading and splitting the file again for each, and testing every line in
    Python, was two thirds of `load`'s time and most of the overview's (2.41 of 3.63 s
    measured 2026-10-05); one read, one split and one regex search per anchor is not.
    """

    path: Path
    text: str
    starts: tuple[int, ...]

    @classmethod
    def read(cls, path: Path) -> LineIndex:
        text = path.read_text(encoding="utf-8")
        starts: list[int] = []
        offset = 0
        for line in text.splitlines(keepends=True):
            starts.append(offset)
            offset += len(line)
        return cls(path, text, tuple(starts))

    def line_of(self, needle: str) -> int:
        """The 1-based line of the first line containing `needle` whole, for a line
        anchor: not followed by another letter, digit, `_` or `-`, so
        `id: E-n020-fractional-certificate` is not found in
        `id: E-n020-fractional-certificate-97-20`, the line before it, where T-020's
        first evidence link pointed until 2026-10-04.

        Lines are `str.splitlines`'s, as they were when each line was searched alone. A
        needle holds no line break, so the first match in the whole text lies on the first
        line holding one; and no line break is a letter, digit, `_` or `-`, so the end of
        a line ends a needle there as the end of the line alone did.
        """
        named = _ID_ANCHOR.fullmatch(needle)
        if named is not None:
            start = self._ids.get(named[1])
        else:
            match = re.compile(re.escape(needle) + r"(?![\w-])").search(self.text)
            start = None if match is None or len(needle.splitlines()) > 1 else match.start()
        if start is None:
            raise SystemExit(f"{self.path.name} has no line containing {needle!r}")
        return bisect.bisect_right(self.starts, start)

    @cached_property
    def _ids(self) -> dict[str, int]:
        """Where each `id: NAME` first stands whole in the text, found in one pass.

        Every anchor `load` asks for is an `id: NAME` whose name is letters, digits,
        `_` and `-`, and by 2026-12-09 it asked for 1,504 of them at 3 ms a search of
        the whole text: 4.5 s of a 10 s `load` that a page render repeats (think-4ogr).
        `_ID_ANCHOR_AT` reads, at every place an `id: ` starts, the longest such name
        after it, so a name read there is followed by none of those characters, which
        is the needle's own condition. It consumes nothing, so an anchor that starts
        inside another's name is read too: in `note: id: grid: E-a` the search finds
        `id: E-a` in `grid: E-a`, and so does this. The first place a name is read is
        therefore the first place the search matched.
        """
        first: dict[str, int] = {}
        for match in _ID_ANCHOR_AT.finditer(self.text):
            first.setdefault(match[1], match.start())
        return first

    def link(self, needle: str) -> str:
        """A link on `main` to the line where `needle` first appears."""
        return f"{repo_url(self.path)}?plain=1#L{self.line_of(needle)}"


def line_link(path: Path, needle: str) -> str:
    """A link on `main` to the line of `path` where `needle` first appears, as it is
    in the tree the page is rendered from."""
    return LineIndex.read(path).link(needle)


@dataclass(frozen=True)
class Link:
    label: str
    url: str
    title: str = ""


@dataclass
class Result:
    """One register entry as the overview shows it."""

    record: dict
    group: str
    credit: str
    ours: bool
    credit_html: str = ""
    records: list[Link] = field(default_factory=list)
    standing: str = ""
    """Whether a case bound rests on the result now, and if not, why not:
    `render_recent_results.standing`. A table shows one thing of it, whether the result
    is superseded; a result's chain shows it case by case. Empty for a result that
    claims no bound, which has no standing."""
    status: str = ""
    """How far this project's workflow has taken the result: recorded, reviewed,
    confirmed or incomplete (`result_status.status`), the word `RESULTS.md` prints."""
    supersessions: tuple[Supersession, ...] = ()
    """Whether the result is superseded, wholly or in part, and by which results
    (`render_recent_results.supersessions`): what a table's status line names after
    its status, as `RESULTS.md` names it."""
    regularizations: tuple[str, ...] = ()
    """Each count at which the result's certificate regularizes a packing another result
    holds, one sentence a count as `RESULTS.md` prints it
    (`result_credit.regularization_sentence`)."""
    drawings: tuple[str, ...] = ()
    """Each count at which the atlas draws this result's packing from a view this project
    regularized, one sentence a count from the register's `regularized_drawings`, as
    `RESULTS.md` prints it."""

    @property
    def activity(self) -> str:
        """Who has the next move, where the register records it: `in analysis`, or
        `waiting on source` (`result_status.activity_label`); else nothing."""
        return result_status.activity_label(self.record.get("activity"))

    @property
    def id(self) -> str:
        return self.record["id"]

    @property
    def summary(self) -> str:
        return self.record.get("headline") or first_sentence(self.record)

    @property
    def date(self) -> str:
        record = self.record
        return str(
            record.get("registered")
            or record.get("attribution", {}).get("published")
            or record["significance"]["scored"]
        )

    @property
    def published(self) -> str | None:
        """When a result by others was published, as its attribution records it."""
        attribution = self.record.get("attribution")
        return str(attribution["published"]) if attribution else None

    @property
    def dated(self) -> tuple[str, str]:
        """The date a reader is shown and what it is: publication for a result by
        others, as the register's `attribution.published` dates it; establishment
        for this project's, the register's `established`."""
        if self.published is not None:
            return "published", self.published
        return "established", str(self.record.get("established") or self.date)

    @property
    def novelty(self) -> str:
        return str(self.record["novelty"])

    @property
    def scope(self) -> str:
        """The result's `n`, with runs of three or more consecutive counts as ranges."""
        return _scope_label_for_result(self.record["scope"])

    @property
    def first_n(self) -> int:
        scope = self.record["scope"]
        if scope.get("asymptotic"):
            return 10**9
        return min(scope["n_values"]) if "n_values" in scope else scope["n_min"]


def _asymptotic_label(scope: Mapping[str, Any]) -> str:
    quantity = scope.get("quantity")
    return {
        "W": "W(x)",
        "c_star": "c*(k)",
        "delta_n": "δ_n",
    }.get(str(quantity), "asymptotic")


def _scope_label_for_result(scope: Mapping[str, Any]) -> str:
    if scope.get("asymptotic"):
        return _asymptotic_label(scope)
    if "n_values" not in scope:
        return f"{scope['n_min']}{EN_DASH}{scope['n_max']}"
    return compress(scope["n_values"])


def compress(values: list[int]) -> str:
    """`18, 19, 20, 21, 26` as `18-21, 26` (en dash): a run of three or more becomes a range."""
    runs: list[list[int]] = []
    for n in sorted(values):
        if runs and n == runs[-1][-1] + 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    return ", ".join(
        f"{run[0]}{EN_DASH}{run[-1]}" if len(run) >= 3 else ", ".join(map(str, run))
        for run in runs
    )


@dataclass
class Overview:
    results: list[Result]
    cases: dict[int, dict]
    recent_lower: frozenset[int]
    groups: list[tuple[str, list[Result]]]
    """The results as `RESULTS.md` groups them, by lineage. No page shows the groups:
    a table of results is one flat list, and a result's credit says its lineage."""
    recent: list[Row] = field(default_factory=list)
    """Every case `n <= 100` with a recent lower bound in either lane, as the survey
    section lists them: `render_recent_results.recent_rows`."""
    starred: dict[str, tuple[int, ...]] = field(default_factory=dict[str, tuple[int, ...]])
    """The results the atlas's stars rest on, each with the cases it is starred for
    (`starred_results`): what a table of results stars as a new result."""

    @property
    def counts(self) -> RecentCounts:
        """The survey's four counts, as the survey section quotes them."""
        return recent_counts(self.recent)


def _evidence() -> dict[str, dict]:
    return {
        entry["id"]: entry
        for entry in safe_load(EVIDENCE.read_text(encoding="utf-8"))["evidence"]
    }


def _repo_path(path: str) -> Path | None:
    """A record's path, which may be packing-relative or repository-relative, where the
    repository has it (`repo_links.path_kind`, which a partial checkout cannot fool)."""
    for base in (REPO, PACKING):
        candidate = base / path
        if path_kind(candidate) is not None:
            return candidate
    return None


def _records(
    record: dict,
    evidence: dict[str, dict],
    register_lines: LineIndex,
    evidence_lines: LineIndex,
    case_ids: Collection[int] | None = None,
) -> list[Link]:
    """The places a reader checks a result: case files, evidence, sources, reviews."""
    links: list[Link] = []
    scope = record["scope"]
    if scope.get("asymptotic"):
        links.append(Link(_asymptotic_label(scope), "asymptotics.html"))
    elif "n_values" in scope:
        n_values = scope["n_values"]
        in_corpus = (
            [n for n in n_values if n in case_ids]
            if case_ids is not None
            else [n for n in n_values if n <= 324]
        )
        if not in_corpus:
            links.append(Link(f"{len(n_values)} cases (n > 324)", "frontier.html"))
        elif len(in_corpus) > CASE_LINKS:
            links.append(Link(f"{len(n_values)} cases", "frontier.html"))
        else:
            links.extend(Link(f"n = {n}", f"cases/{n}.html") for n in in_corpus)
    else:
        links.append(
            Link(
                f"n = {scope['n_min']}{EN_DASH}{scope['n_max']}",
                "frontier.html",
            )
        )
    links.append(Link("register", register_lines.link(f"id: {record['id']}"), record["id"]))
    seen: set[str] = set()
    extra: list[Link] = []
    for number, evidence_id in enumerate(record["evidence"], start=1):
        entry = evidence.get(evidence_id)
        if entry is None:
            continue
        links.append(
            Link(f"evidence {number}", evidence_lines.link(f"id: {evidence_id}"), evidence_id)
        )
        proof = entry.get("proof") or {}
        for label, path in (
            ("source", proof.get("source")),
            ("review", proof.get("audit_record")),
            ("source build receipt", entry.get("build_receipt")),
        ):
            if path and path not in seen and (resolved := _repo_path(path)) is not None:
                seen.add(path)
                extra.append(Link(label, repo_url(resolved), path))
    review = record.get("review_artifact")
    if review and review not in seen and (resolved := _repo_path(review)) is not None:
        extra.append(Link("review", repo_url(resolved), review))
    extra.sort(key=lambda link: link.label == "review")
    for label in ("source", "review"):
        same = [i for i, link in enumerate(extra) if link.label == label]
        if len(same) > 1:
            for number, i in enumerate(same, start=1):
                extra[i] = Link(f"{label} {number}", extra[i].url, extra[i].title)
    links.extend(extra)
    return links


def starred_results(citations: Sequence[Mapping[str, Any]]) -> dict[str, tuple[int, ...]]:
    """The results that are new and the current best for a case, each with those cases
    in order: the atlas's star, asked of a result instead of a case.

    The atlas stars a case whose verified lower bound is a recent result, the `recent`
    flag of the case's lower citation in `bound-citations.json`
    (`build_bound_citations.LowerOrigin.recent`: this project's own new bound, or
    another's from a source dated on or after `RECENT_SINCE`). The film and the atlas
    popover read the same decision as `recent_result` in the atlas figure's record and
    write "new result" beside the star. The citation also names the register entries
    that bound rests on now, its `results`, and those are the results starred here. So
    a superseded result is never starred, whatever its date, and no upper bound is: the
    atlas stars none.
    """
    cases: dict[str, list[int]] = {}
    for entry in citations:
        lower = entry["lower"]
        if lower and lower["recent"]:
            for result in lower["results"]:
                cases.setdefault(str(result), []).append(int(entry["n"]))
    return {result: tuple(sorted(found)) for result, found in cases.items()}


def load() -> Overview:
    """Everything the overview shows, grouped as `RESULTS.md` groups it."""
    register = safe_load(RESULTS.read_text(encoding="utf-8"))
    sources = render_results.load_sources()
    evidence = _evidence()
    records = load_records()
    register_lines, evidence_lines = LineIndex.read(RESULTS), LineIndex.read(EVIDENCE)
    drawn = (register.get("regularized_drawings") or {}).get("items") or []
    results: list[Result] = []
    groups: list[tuple[str, list[Result]]] = []
    for title, members in render_results.grouped_results(register, sources):
        group = [
            Result(
                r,
                group=title,
                credit=credit_line(r, sources).replace(r"\|", "|"),
                ours=not r.get("attribution"),
                credit_html=result_credit_html(r, sources),
                records=_records(r, evidence, register_lines, evidence_lines, records.cases),
                standing=(stands := standing(r, records)),
                status=result_status.status(r, evidence),
                supersessions=tuple(supersessions(r, stands, records)),
                regularizations=tuple(
                    regularization_sentence(item, sources)
                    for item in r.get("regularizations") or ()
                ),
                drawings=tuple(
                    regularization_sentence(item, sources)
                    for item in drawn
                    if item["of"] == r["id"]
                ),
            )
            for r in members
        ]
        groups.append((title, group))
        results.extend(group)

    # Reuse the frontier cases already parsed into `records.cases` instead of reading and
    # YAML-parsing every `frontier/n-NNN.md` file a second time; fall back to `load_case`
    # only for any frontier file not yet in any result's scope.
    cases: dict[int, dict[str, Any]] = {}
    for path in sorted_case_paths(FRONTIER.glob("n-*.md")):
        n = int(path.stem.split("-", 1)[1])
        existing = records.cases.get(n)
        cases[n] = dict(existing) if existing is not None else load_case(n)
    citations = json.loads(CITATIONS.read_text(encoding="utf-8"))["citations"]["entries"]
    recent = frozenset(
        entry["n"] for entry in citations if entry["lower"] and entry["lower"]["recent"]
    )
    return Overview(
        results=results,
        cases=cases,
        recent_lower=recent,
        groups=groups,
        recent=recent_rows(records),
        starred=starred_results(citations),
    )


@dataclass(frozen=True)
class Stats:
    total: int
    ours: int
    others: int
    verification: Counter[str]
    confirmation_ours: Counter[str]
    confirmation_others: Counter[str]
    cases_1_100_proved: int
    cases_1_100_open: int
    cases_total: int
    cases_proved: int
    recent_lower_1_100: int
    recent_lower_total: int


def stats(overview: Overview) -> Stats:
    """Declared-rung counts and case counts; nothing re-derived."""
    ours = [r for r in overview.results if r.ours]
    others = [r for r in overview.results if not r.ours]
    status = {n: case["status"] for n, case in overview.cases.items()}
    first_hundred = [n for n in status if n <= 100]
    return Stats(
        total=len(overview.results),
        ours=len(ours),
        others=len(others),
        verification=Counter(r.record["verification"] for r in overview.results),
        confirmation_ours=Counter(r.record["confirmation"] for r in ours),
        confirmation_others=Counter(r.record["confirmation"] for r in others),
        cases_1_100_proved=sum(status[n] == "proved" for n in first_hundred),
        cases_1_100_open=sum(status[n] != "proved" for n in first_hundred),
        cases_total=len(status),
        cases_proved=sum(s == "proved" for s in status.values()),
        recent_lower_1_100=sum(n <= 100 for n in overview.recent_lower),
        recent_lower_total=len(overview.recent_lower),
    )
