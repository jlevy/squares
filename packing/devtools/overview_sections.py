"""The overview page's generated blocks, as HTML, from `devtools.overview_data`.

The page's prose lives in `templates/overview-article.md`; every block that states a
fact is built here and substituted into it, so a bound or a count never appears in the
template as a literal. Values are set as `$…$` inline math for KaTeX, and every table
works without scripts: rows are all present, a row's detail opens in its popover from
the native trigger in the row (`row_detail`), and `overview/table.js` adds sorting and
filters on top while `overview/row-popover.js` makes the whole row the control.
"""

from __future__ import annotations

import base64
import html
import itertools
import json
import math
import re
import textwrap
from collections import Counter
from collections.abc import Collection, Iterable, Mapping, Sequence
from datetime import date, timedelta
from functools import cache
from html.parser import HTMLParser
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, NamedTuple, get_args
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from devtools import repo_links
from devtools.artifact_dates import long_date, written_date
from devtools.check_results import KINDS
from devtools.contributor_credit import occurrence_registry
from devtools.github_references import parse_github_reference

if TYPE_CHECKING:  # `render_changelog` imports this module, so only the type.
    from devtools.render_changelog import Document as ChangelogDocument
from devtools.overview_data import (
    APOSTROPHE,
    BIBLIOGRAPHY,
    EN_DASH,
    FRONTIER,
    REPO,
    Overview,
    Result,
    compress,
    prose_html,
    tex_bounds,
)
from devtools.overview_data import (
    load as load_overview,
)
from devtools.profile_links import link_prose, public_index
from devtools.record_presentation import record_tally
from devtools.render_overview import (
    DOCUMENT_PAGES,
    N11_LOWER_BOUNDS_EXPLAINER,
    N11_OPTIMALITY_REVIEW,
    N11_THRESHOLD_BOUND_REVIEW,
    PACKING_METHODS,
    RESULTS_PAGE,
    SITE_PAGES,
    paper_path,
)
from devtools.render_overview import PAPERS as PAPER_RECORDS
from devtools.render_recent_results import (
    REPORTED_MARK,
    SUPERSEDED,
    Records,
    lane_holders,
    listed,
    load_records,
    superseded,
)
from devtools.repo_links import branch_file
from devtools.result_status import CONFIRMED, STATUSES, recent_contributions_by_case
from devtools.site_icons import account_icon, github_reference_icon
from devtools.site_popovers import popover_controls

# The curated source tuples remain exported here for recorded evidence locators;
# site_resources owns their shared homepage/profile projection.
from devtools.site_resources import (
    CATALOGUE_SITES,
    KINGBIRD,
    OTHER_PROJECTS,
    OTHER_SITES,
    Resource,
    profile_ids_for_byline,
    resources,
)
from devtools.site_tallies import (
    TALLY_SEPARATOR,
    project_credit_associations,
    project_primary_results,
    render_tally,
    tally_credits,
    tally_results,
)
from devtools.site_tallies import (
    ResultTally as ProjectTally,
)
from devtools.site_topics import topic_chip, topic_label
from sqpack import release
from sqpack.known_best import (
    PackingSegment,
    composite_pdf_name,
    grid_transitions,
    poster_pdf_name,
)
from sqpack.yamlio import safe_load


def _esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def _fill(rung: str) -> str:
    """The attributes `site.css` colours a rung chip by: its scale, `V` or `C`, and its
    level, which darkens the fill. Significance is no chip (`significance_mark`)."""
    return f'data-rung="{_esc(rung[0])}" data-level="{_esc(rung[1:])}"'


def _rung(label: str, *, titled: bool = True) -> str:
    """A rung chip as a table or popover prints it. The rung's full meaning is the title
    of the diagram's chip (`_ladder_cell`), where the rubric is explained once; table rows
    omit the repeated `title` attribute and let `rating-tooltips.js` read the table's
    shared `data-site-rung-meanings` map."""
    title = f' title="{_esc(rung_meanings()[label])}"' if titled else ""
    return f'<span class="site-chip site-rung-fill"{title} {_fill(label)}>{_esc(label)}</span>'


#: The significance ladder's top rung, the most bars its mark draws.
SIGNIFICANCE_TOP = 5
#: One bar of a significance meter: an empty element, the shortest HTML has. `site.css`
#: draws each bar and fills the first `data-level` of them from the meter's own level,
#: so a bar carries no class and no fill of its own. Every row of `results.html` holds
#: a meter, and five classed bars with a `data-filled` each cost about 277 bytes a row
#: more than these, 166,520 bytes of the 601-result page (think-onf6).
SIGNIFICANCE_BAR = "<i></i>"


def significance_mark(level: int, meaning: str = "") -> str:
    """One fixed-width significance meter everywhere: S plus five filled/empty bars.

    Its ink and tooltip distinguish importance from verification and confirmation;
    one accessible image names the score while its visual segments stay decorative.
    The bars are `SIGNIFICANCE_BAR` five times; `site.css` fills the first `level`.
    """
    if not 0 <= level <= SIGNIFICANCE_TOP:
        raise ValueError("significance must be between zero and five")
    bars = SIGNIFICANCE_BAR * SIGNIFICANCE_TOP
    title = f' title="{_esc(meaning)}"' if meaning else ""
    return (
        f'<span class="site-significance" data-level="{level}" role="img" '
        f'aria-label="Significance S{level} of {SIGNIFICANCE_TOP}"{title}>'
        f'<span aria-hidden="true">S{level}</span>'
        f'<span class="site-significance-bars" aria-hidden="true">{bars}</span></span>'
    )


def standing_key(standing: str) -> str:
    """A standing as a row attribute and a filter value: `current best, reported`
    is `current-best-reported`. A result that has no standing, one that claims no
    bound, has the empty key."""
    return re.sub(r"[^a-z]+", "-", standing).strip("-")


def is_superseded(result: Result) -> bool:
    """Whether a result is no longer the best (`render_recent_results.superseded`): it
    is a bound, no case bound rests on it now and its cases hold one at least as good,
    which is derived from the case records and held to the numbers by
    `devtools.check_standing`; or it is a result of another kind whose register entry
    declares a later result that implies the whole of it (`superseded_by`). A result that
    still holds a bound, a better bound pending adoption, a second proof of a value
    another result holds, a result that is no bound, and one superseded only in part are
    all current. A row says so as `data-current`, which the bar's "Hide superseded"
    reads (`result_filters`), and draws the `superseded` chip (`supersession_marks`)."""
    return superseded(result.record, result.standing)


def standing_chip(standing: str, words: str | None = None) -> str:
    """A result's standing as a chip, the plain gray one, lettered with the standing or
    with `words`. A table draws one word, `superseded`, for both its marks: the
    `superseded in part` mark's chip says `superseded` and keeps its own standing in
    `data-standing` (`supersession_marks`). Superseded marks keep the neutral gray
    fill; kind and status chips use their own semantic colors."""
    return (
        f'<span class="site-chip" data-standing="{_esc(standing_key(standing))}">'
        f"{_esc(standing if words is None else words)}</span>"
    )


def kind_chip(result: Result) -> str:
    """What a result is, as a chip: its `kind` in the rubric's words, `lower bound` or
    `case exclusion` (epistemics.md, Result Kinds). Every result has one; bound kinds
    share News topic ink and the neutral topic surface."""
    kind = str(result.record["kind"])
    return topic_chip(kind, attribute="data-kind")


def status_chip(status: str) -> str:
    """A result's status as its chip: `recorded`, `reviewed`, `confirmed` or
    `incomplete` (`devtools.result_status`), the one word for how far this project's
    workflow has taken the result. Recorded results use the warning yellow fill."""
    return f'<span class="site-chip" data-status="{_esc(status)}">{_esc(status)}</span>'


def case_status_chip(status: str) -> str:
    """A case's status as its chip, `proved` or `open`, the one chip for it on every page
    that draws it, the frontier table, a case record and a result's list of cases: its
    fill is the status's own, green for `proved` and yellow for `open` (`site.css`,
    `think-c19o`)."""
    return f'<span class="site-chip" data-case-status="{_esc(status)}">{_esc(status)}</span>'


def activity_chip(result: Result) -> str:
    """Who has the next move on a result, where the register records it: `in analysis`
    for work under way here, `waiting on source` for a request with another party
    (`Result.activity`). Its title is what the register says is in hand and since when.
    Nothing where the register records none."""
    activity = result.record.get("activity")
    if not activity:
        return ""
    title = f"{' '.join(str(activity['what']).split())} Since {activity['since']}."
    return (
        f'<span class="site-chip" data-activity="{_esc(activity["state"])}" '
        f'title="{_esc(title)}">{_esc(result.activity)}</span>'
    )


def result_url(result_id: str) -> str:
    """A result's row in the results table, on its own page."""
    return f"{RESULTS_PAGE}#{result_id.lower()}"


def card_kind(href: str) -> str:
    """Where a card's popover leads, which its icons show: a row on this page, another
    site, or another page of this one."""
    if href.startswith("#"):
        return "scroll"
    if href.startswith("https://"):
        return "external"
    return "page"


def is_site_page(href: str) -> bool:
    """Whether `href` is a full page this site serves, the one rule for which cards
    navigate in the same tab (`link_card`, `new_tab=False`): an entry of
    `render_overview.SITE_PAGES`, the papers under `papers/` among them
    (`papers/n11-optimality-review.html`), or a directory the site serves by
    its `index.html`, as `workbench/` is. A query or fragment on it does not matter. A
    file beside the page, such as a poster's PDF, an address off the site and a place
    on this page are not pages."""
    page = href.partition("#")[0].partition("?")[0]
    return page in SITE_PAGES or (page.endswith("/") and f"{page}index.html" in SITE_PAGES)


def embed_url(href: str) -> str:
    """A site page's address framed in a popover: `view=embed`, which its `embed.js`
    reads to drop the site chrome, added before any fragment."""
    base, hash_mark, fragment = href.partition("#")
    joined = f"{base}{'&' if '?' in base else '?'}view=embed"
    return joined + hash_mark + fragment


def card_hero(src: str) -> str:
    """A card's optional hero: a small picture at its head, in a fixed 16:9 box the
    picture covers from its top edge. It is decorative (`alt=""`), since the card's own
    label and value say what it shows, and loads lazily. `src` is a published atlas image,
    served unchanged under its content-hashed asset name, never an address off the site."""
    from devtools.render_n11_lower_bounds_explainer import COMPOSITE_ASSETS  # noqa: PLC0415
    from devtools.render_overview import image_dimensions  # noqa: PLC0415
    from devtools.site_assets import asset_href, shared  # noqa: PLC0415

    if "://" in src or src.startswith("//"):
        raise SystemExit(f"{src}: a card's hero is served beside the page, never fetched")
    source = next((path for path in COMPOSITE_ASSETS if path.name == src), None)
    if source is None:
        raise SystemExit(f"{src}: a card's hero must be a published atlas image")
    width, height = image_dimensions(source)
    image = shared().assets.image_file(source)
    href = asset_href(image, "index.html")
    return (
        '<span class="site-card-hero">'
        f'<img src="{_esc(href)}" alt="" width="{width}" height="{height}" '
        'loading="lazy" decoding="async"></span>'
    )


#: A card's size, narrowest first. A card says which it is in `data-card-size`, and
#: `site.css` gives each its width: a column of the grid of that size's minimum column
#: the card section's frame fits (`paper-design.md`, Cards).
CardSize = Literal["small", "medium", "large"]
CARD_SIZES: tuple[CardSize, ...] = get_args(CardSize)

#: The default size's two thresholds, in characters of a card's own text, its headline
#: and its note together: fewer than the first is a small card, the second or more a
#: large one, and anything between a medium one.
CARD_SMALL_BELOW = 80
CARD_LARGE_FROM = 160

#: Each card section's size, declared here so its cards are one width and its lines one
#: grid, in the order the sections stand on the page. Each is the size its typical
#: card's text asks for by `card_size` (a test holds the two together): the documents'
#: one-line notes are small; the rest carry a sentence and are medium.
SECTION_CARD_SIZES: dict[str, CardSize] = {
    "pages": "medium",
    "atlas": "medium",
    "projects": "medium",
    "profiles": "medium",
    "documents": "small",
}

#: A section set in lines of its own, as counts of its cards in order, where one
#: wrapping row would not set them as they are meant to read: the seven page cards stand
#: one, three and three, the Frontier page alone at the top, then the three parts of the
#: n = 11 series on one line, one card per paper in reading order (the series plan,
#: 2026-10-05), then the methods tutorial, the first-principles tutorial and the workbench.
#: They stood one, two and two while
#: the site had two papers (the owner, 2026-10-02, `think-ns3d`; two over three from
#: `think-ec5k` the same day, the Frontier page's card last). Each line is a row of its
#: own, and none sets more cards to a line than the longest line holds, so the lines
#: share one column width, a third of the frame's. The stylesheet holds each longest
#: line here to a rule.
SECTION_CARD_LINES: dict[str, tuple[int, ...]] = {"pages": (1, 3, 3)}


#: Elements with no end tag, which open nothing a parser must later close.
_VOID_TAGS = frozenset({"br", "hr", "img", "input", "wbr"})


class _ReadingText(HTMLParser):
    """An HTML fragment's text as a reader sees it: a formula is its MathML's text, not
    also the TeX kpress carries beside it for KaTeX to set. `outside` is the text that
    is in no formula, and `formulas` counts them."""

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.outside: list[str] = []
        self.formulas = 0
        self._skipping = 0
        self._in_math = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in _VOID_TAGS:
            return
        classes = (dict(attrs).get("class") or "").split()
        if self._in_math:
            self._in_math += 1
        elif "kpress-math" in classes:
            self._in_math = 1
            self.formulas += 1
        if self._skipping:
            self._skipping += 1
        elif "kpress-math-render" in classes:
            self._skipping = 1

    def handle_endtag(self, tag: str) -> None:
        if tag in _VOID_TAGS:
            return
        if self._skipping:
            self._skipping -= 1
        if self._in_math:
            self._in_math -= 1

    def handle_data(self, data: str) -> None:
        if not self._skipping:
            self.parts.append(data)
        if not self._in_math:
            self.outside.append(data)


def _read(fragment: str) -> _ReadingText:
    reader = _ReadingText()
    reader.feed(fragment)
    reader.close()
    return reader


def reading_text(fragment: str) -> str:
    """`fragment`'s text as it reads, with runs of white space as one space."""
    return " ".join("".join(_read(fragment).parts).split())


def formulas(fragment: str) -> int:
    """How many formulas `fragment` holds."""
    return _read(fragment).formulas


def words(fragment: str) -> str:
    """`fragment`'s text that is in no formula, with runs of white space as one space."""
    return " ".join("".join(_read(fragment).outside).split())


def is_all_math(fragment: str) -> bool:
    """Whether `fragment` is mathematics standing alone: at least one formula, and no
    word, digit or mark outside one. `$n = 11$` is; "Earlier $n = 11$ lower bounds" is
    not."""
    return formulas(fragment) > 0 and not words(fragment)


#: The mark that sets a block's mathematics in the serif face whatever the words around
#: it are set in; the host adapter's sans test (`host_math_init.js`) honours it.
SERIF_MATH = 'data-math-face="serif"'


def headline_math_face(headline: str) -> str:
    """The attribute, with its leading space, for a headline's element: `SERIF_MATH`
    when the headline is mathematics standing alone, such as `$n = 11$`, and nothing
    when it has words, whose math then follows them into the sans face."""
    return f" {SERIF_MATH}" if is_all_math(headline) else ""


def size_for_length(length: float) -> CardSize:
    """The size a card whose text runs to `length` characters takes by default: under
    `CARD_SMALL_BELOW` is small, `CARD_LARGE_FROM` or more is large, and between them
    medium."""
    if length < CARD_SMALL_BELOW:
        return "small"
    return "large" if length >= CARD_LARGE_FROM else "medium"


def card_size(*text: str) -> CardSize:
    """The size a card takes when its spec declares none, from how much text it carries:
    its headline and its note (and a direct card's address), as HTML, counted as they
    read (`reading_text`) and sized by `size_for_length`."""
    return size_for_length(sum(len(reading_text(part)) for part in text))


def _size_attribute(size: CardSize | None, *text: str) -> str:
    """A card's `data-card-size`: the size its spec declares, or `card_size`'s default."""
    chosen = size or card_size(*text)
    if chosen not in CARD_SIZES:
        raise SystemExit(f"{chosen!r} is not a card size: {', '.join(CARD_SIZES)}")
    return f'data-card-size="{chosen}"'


def card(
    target: str,
    label: str,
    value: str,
    note: str,
    *,
    href: str,
    action: str,
    preview: str = "",
    also: tuple[str, str] | None = None,
    hero: str = "",
    size: CardSize | None = None,
) -> str:
    """A card and the popover it opens. The card is a caps label, the summary and a line
    under it; pressing it opens a popover that repeats the label and summary, shows
    where the card leads, and ends in a button that goes there.

    What the popover shows depends on the target. Another page of the site, a document
    among them, is rendered in the popover itself: framed narrow, without its site
    chrome, and the button expands it to the full page. A place on this page is
    previewed from `preview`, and the button scrolls there; so is a row on another page,
    such as a result's in the results table, and the button goes to that page. `also`
    adds a second, quiet link, such as the document on GitHub. `hero` heads the card
    with a picture (`card_hero`). `size` is the card's width, small, medium or large;
    left out, `card_size` chooses it from the length of the value and note.

    The popover is native (`popover`), so it opens, closes on Escape or a click outside,
    and follows its button with no script. It is set in sans, so its math is sans too,
    with one exception the card shares: a headline that is mathematics standing alone
    (`headline_math_face`) is set in the serif. The label and action are escaped here;
    the value, note and preview are HTML, so they may carry math.
    """
    face = headline_math_face(value)
    kind = card_kind(href)
    if kind == "page" and not preview:
        body = (
            f'<iframe class="site-popover-frame" src="{_esc(embed_url(href))}" '
            f'loading="lazy" title="{_esc(label)}"></iframe>'
        )
    else:
        body = f'<div class="site-popover-preview">{preview}</div>'
    second = (
        f' <a class="site-popover-also" href="{_esc(also[0])}">{_esc(also[1])}</a>'
        if also
        else ""
    )
    return (
        f'<button type="button" class="site-card" popovertarget="{_esc(target)}" '
        f'data-go="{kind}" {_size_attribute(size, value, note)}>'
        f"{card_hero(hero) if hero else ''}"
        f'<span class="site-card-label">{_esc(label)}</span>'
        f'<span class="site-card-value"{face}>{value}</span>'
        f'<span class="site-card-note">{note}</span></button>'
        f'<div class="site-popover" id="{_esc(target)}" popover '
        f'data-go="{kind}">'
        f"{popover_controls(target, destination=(href, action), sprite=True)}"
        f'<span class="site-card-label">{_esc(label)}</span>'
        f'<p class="site-popover-value"{face}>{value}</p>{body}'
        f'<p class="site-popover-actions"><a class="site-popover-action" href="{_esc(href)}" '
        f'data-go="{kind}">{_esc(action)}</a>{second}</p>'
        "</div>"
    )


def _cards(cards: list[str], section: str = "") -> str:
    """A card section's frame and its cards: one wrapping row, or for a section of
    `SECTION_CARD_LINES` a row per line, each no wider than its longest line."""
    lines = SECTION_CARD_LINES.get(section, (len(cards),))
    if sum(lines) != len(cards):
        raise SystemExit(f"{section}: {len(cards)} cards in lines of {lines}")
    most = f' data-cards-most="{max(lines)}"' if section in SECTION_CARD_LINES else ""
    rows = "".join(
        f'<div class="site-cards"{most}>{"".join(cards[end - count : end])}</div>'
        for count, end in zip(lines, itertools.accumulate(lines), strict=True)
    )
    return f'<div class="site-cards-frame site-wide">{rows}</div>'


# ---------- Row popovers: the one way a table row shows its detail ----------


class RowDetail(NamedTuple):
    """The three pieces that make a table row the unit (paper-design.md, Row popovers).

    The caller writes `attributes` into the row's `<tr>`, `trigger` into one of its
    cells, and `popover` after the table, outside every cell, so no cell expands and the
    panel takes no style from the table. The row finds its popover by id, so sorting and
    filtering, which move and hide rows, never part a row from its popover.
    """

    attributes: str
    """For the `<tr>`: `data-row-popover`, the id of the row's popover, and `aria-label`,
    the row's accessible name. It carries no `tabindex`: `overview/row-popover.js` makes
    the row focusable, so a row is never a stop that does nothing."""
    trigger: str
    """The native entry around the row's key: a generic `<button popovertarget>` or a
    result's ordinary link to its complete page. Enhancement makes the row focusable
    and removes native popover buttons from the tab order; result links remain links.
    """
    popover: str
    """The panel: a card's popover in every way (`.site-popover`: the close cross, the caps
    label, the headline, Escape and a click outside), with the row's body and an optional
    action at its foot."""


def row_detail(
    target: str,
    *,
    name: str,
    trigger: str,
    label: str,
    title: str,
    body: str,
    action: tuple[str, str] | None = None,
    deferred: bool = False,
    fallback: str = "",
    source: str = "",
    sprite: bool = True,
) -> RowDetail:
    """A table row's popover and the markup that ties its row to it.

    `target` is the popover's id, unique on the page; `name` the row's accessible name,
    plain text; `trigger` the HTML the native trigger wraps, the row's own key such as its
    id. The popover repeats `label` as its caps label and `title` as its headline, set as
    every headline is (`headline_math_face`: serif when it is mathematics standing alone,
    sans with its words otherwise), then `body`, the row's detail, and, when
    `action` is `(href, words)`, the one button that goes there. `name`, `label` and the
    action's words are escaped here; `trigger`, `title` and `body` are HTML.

    A `deferred` body is held in a `<template>`, which the browser parses but neither
    lays out nor typesets, and `overview/row-popover.js` places it the first time the
    popover opens: for a body too heavy to render once per row at load. It costs the
    same bytes. Without scripts a template stays inert, so `fallback`, HTML in a
    `<noscript>` beside it, is what such a reader's popover shows.

    `source` is for a body too heavy to carry in the page at all: the address, beside
    the page, of a fuller body that the script fetches when the popover is first opened
    and puts in place of `body`, which is then the short form the page itself holds and
    what a reader without scripts, or off the network, keeps. The page gains only the
    address.
    """
    if deferred and source:
        raise SystemExit(f"{target}: a row body waits in a template or is fetched, not both")
    if deferred:
        body = f"<template data-row-pop-body>{body}</template>" + (
            f"<noscript>{fallback}</noscript>" if fallback else ""
        )
    fetched = f' data-row-pop-src="{_esc(source)}"' if source else ""
    controls = popover_controls(target, destination=action, sprite=sprite)
    target = _esc(target)
    attributes = f'data-row-popover="{target}" aria-label="{_esc(name)}"'
    button = (
        f'<button type="button" class="site-row-open" popovertarget="{target}">'
        f"{trigger}</button>"
    )
    foot = ""
    if action:
        href, words = action
        kind = card_kind(href)
        foot = (
            f'<p class="site-popover-actions"><a class="site-popover-action" '
            f'href="{_esc(href)}" data-go="{kind}">{_esc(words)}</a></p>'
        )
    popover = (
        f'<div class="site-popover site-row-pop" id="{target}" popover role="dialog" '
        f'aria-labelledby="{target}-title">'
        f"{controls}"
        f'<span class="site-card-label">{_esc(label)}</span>'
        f'<p class="site-popover-value"{headline_math_face(title)} id="{target}-title">'
        f"{title}</p>"
        f'<div class="site-row-pop-body"{fetched}>{body}</div>{foot}</div>'
    )
    return RowDetail(attributes, button, popover)


def plain_text(register: str) -> str:
    """Register prose as an accessible name: its code marks dropped, its spaces one."""
    return " ".join(register.replace("`", "").split())


def _dl(rows: list[tuple[str, str]]) -> str:
    body = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in rows)
    return f'<dl class="site-detail">{body}</dl>'


def _detail(result: Result) -> str:
    """The claim, significance, novelty and record links carried by a result's row.

    This preview remains available without scripts or a network connection. The full
    result fragment retains composition and next-rung details (`result_overview.head`).
    """
    record = result.record
    rows = [("Claim", link_prose(prose_html(record["claim"])))]
    rows.append(("Significance", link_prose(prose_html(record["significance"]["rationale"]))))
    meaning = novelty_labels().get(result.novelty, "")
    rows.append(
        (
            "Novelty",
            (
                f'<span class="site-chip" data-novelty="{_esc(result.novelty)}">'
                f"{_esc(result.novelty)}</span> {_esc(meaning)}"
            ),
        )
    )
    rows.append(("Records", f'<div class="site-records">{_records(result)}</div>'))
    body = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in rows)
    return f'<dl class="site-detail">{body}</dl>'


def _records(result: Result) -> str:
    """A result's records, its case link, the register, its evidence, source and reviews,
    as the short form of its row's popover ends with them (`_detail`): one line, a dot
    drawn between two links (`site.css`). The table carried them as a Details column
    until 2026-10-04 (`think-46fw`); the row opens to them, and the overview it fetches
    links each of them again (`result_overview.links_section`)."""
    return "".join(
        f'<a href="{_esc(link.url)}"'
        + (f' title="{_esc(link.title)}"' if link.title else "")
        + f">{_esc(link.label)}</a>"
        for link in result.records
    )


def result_row_popover_body(
    result: Result,
    overview: Overview,
    *,
    amendments: Sequence[Mapping[str, Any]] = (),
    registered_paths: Collection[str] = (),
) -> str:
    """The body of a result row's popover, the one source of it for every table that
    lists results: the recent table on the overview and the results page's table. It is
    the result's whole overview (`result_overview.result_popover_html`): its case drawn,
    the chain of results on that case, and every link.

    The overviews run to 2.8 MB between them, and two pages list the results, so no page
    carries one. Each is written once, beside the pages (`result_fragment`,
    `render_overview.result_fragments`), and a row's popover fetches its own when it
    first opens (`result_row`).
    """
    # `result_overview` reads this module for the chips and the film's facts.
    from devtools import result_overview  # noqa: PLC0415

    return result_overview.result_popover_html(
        result, overview, amendments=amendments, registered_paths=registered_paths
    )


#: Where complete result pages are served under the site's root. The historic
#: constant name remains for callers that also use their articles in popovers.
#: Keep the singular directory distinct from the canonical `results.html` index;
#: a host may also serve that index at `/results`.
RESULT_FRAGMENTS = "result"


def result_fragment(result_id: str) -> str:
    """The complete result page's address from the site root.

    Its article's relative links are rebased against the response URL when fetched.
    """
    return f"{RESULT_FRAGMENTS}/{result_id.lower()}.html"


#: Accessible wording for a recent result.
NEW_RESULT = "new result"


def new_result_label(result: Result, overview: Overview) -> str:
    """A recent result's accessible label, or nothing for a historical result: it is a
    new result, and the cases whose verified lower bound it holds now.

    The rule is the atlas's (`overview_data.starred_results`): the result is the one a
    case's verified lower bound rests on, and that bound is recent, proved or published
    since `RECENT_SINCE`. It is the "new result" of the film and of a case's
    visual summary, asked of the result instead of the case.
    """
    cases = overview.starred.get(result.id)
    if not cases:
        return ""
    return (
        f"{NEW_RESULT.capitalize()}: holds the verified lower bound for n = "
        f"{compress(list(cases))}"
    )


#: The id of the one shared popover a results table opens every result record in,
#: mirroring `render_case_pages.CASE_POPOVER_ID` (`think-v1qe`).
RESULT_POPOVER_ID = "pop-result"


def result_popover() -> str:
    """The one popover a results table opens every result record in, mirroring
    `render_case_pages.case_popover`. `overview/row-popover.js` fetches the clicked row's
    canonical page (`result/t-nnn.html`), places its prepared article in the body, and
    points the expand and Open Result Record actions at it."""
    controls = popover_controls(
        RESULT_POPOVER_ID, destination=(RESULTS_PAGE, "Open Result Record"), sprite=True
    )
    return (
        f'<div class="site-popover site-row-pop" id="{RESULT_POPOVER_ID}" popover '
        'data-result-popover role="dialog" aria-label="Result record">'
        f"{controls}"
        '<div class="site-row-pop-body" data-result-body></div>'
        '<p class="site-popover-actions"><a class="site-popover-action" '
        f'href="{RESULTS_PAGE}" data-go="page" data-result-open>Open Result Record</a></p>'
        "</div>"
    )


def result_row(
    result: Result,
    *,
    trigger: str,
    starred: bool = False,
    shared_popover: bool = False,
) -> RowDetail:
    """A result's row wiring and popover.

    On `results.html` (`shared_popover=True`, `think-v1qe`), every row names its
    canonical result page (`data-result-row`, `data-result-href`) and opens in the
    table's one shared result popover (`result_popover`), while its ID cell and
    headline remain ordinary links to `result/t-nnn.html` without JavaScript. On the
    homepage recent preview (`shared_popover=False`), the small slice of rows keeps its
    per-row static fallback popover (`pop-result-t-nnn`), replaced on first opening by
    the fetched `result_fragment`. A recent row's accessible name ends ", new result"."""
    name = f"{result.id}: {plain_text(result.summary)}"
    label = f"{name}, {NEW_RESULT}" if starred else name
    href = result_fragment(result.id)
    if shared_popover:
        attributes = (
            f'data-result-row="{_esc(result.id.lower())}" '
            f'data-result-href="{_esc(href)}" '
            f'aria-label="{_esc(label)}"'
        )
        return RowDetail(
            attributes,
            f'<a class="site-row-open" href="{_esc(href)}">{trigger}</a>',
            "",
        )
    # The persistent action also serves the short body's native fallback, including
    # after a failed fetch. A second identical link adds bytes to every table row.
    detail = row_detail(
        f"pop-result-{result.id.lower()}",
        name=label,
        trigger=trigger,
        label=result.id,
        title=link_prose(tex_bounds(result.summary)),
        body="<p>Full record</p>",
        source=href,
        action=(href, "Open Result Record"),
    )
    return RowDetail(
        detail.attributes,
        f'<a class="site-row-open" href="{_esc(href)}">{trigger}</a>',
        detail.popover,
    )


# ---------- Result filters: one tools bar for every table of results ----------


class FilterDefaults(NamedTuple):
    """Where a table's bar starts, which is all that differs between the two tables of
    results: the lowest significance shown and the greatest age in days, each `None`
    for no limit, and whether "Hide superseded" starts checked. Every other control
    starts at all on both."""

    significance: int | None = None
    max_age: int | None = None
    hide_superseded: bool = False


#: The overview's Recent Major Results: S4 or higher from the last half year, and of
#: that only what nothing has superseded.
RECENT_DEFAULTS = FilterDefaults(significance=4, max_age=180, hide_superseded=True)

#: The homepage writes this many eligible rows, rather than hiding the rest of the
#: register in its DOM. The complete Results page remains the filtering surface.
RECENT_LIMIT = 12

#: The results page: every result, of any significance, any age and any standing.
RESULTS_DEFAULTS = FilterDefaults()

#: The rung filters, in the bar's order: the scale, which names the row's attribute
#: (`data-s`), and the select's label.
RUNG_FILTERS: tuple[tuple[str, str], ...] = (
    ("S", "Significance"),
    ("V", "Verification"),
    ("C", "Confirmation"),
)

#: What every select of the bar offers first: no filter on that facet.
ALL = "All"


def result_cases(result: Result) -> str:
    """A result's cases as its row's `data-n`, which the Case filter reads: each count,
    and a run of counts as a range, `18-21 26`."""
    return result.scope.replace(EN_DASH, "-").replace(",", "")


def result_facets(result: Result) -> str:
    """A result row's facets as attributes, the same on every table of results, each one
    a filter of `result_filters`: whose result it is, its V, C and S rungs as numbers,
    its kind, the listed projects it is attributed to, as their slugs a space apart
    (`result_projects`; empty for most rows), its status, whether it is current, which
    is to say not superseded (`is_superseded`), its cases, the date the table shows, and
    the day it reached the site (`landed_day`), which the Added filters read."""
    record = result.record
    return (
        f'data-source="{"ours" if result.ours else "others"}" '
        f'data-v="{_esc(record["verification"][1:])}" '
        f'data-c="{_esc(record["confirmation"][1:])}" '
        f'data-s="{significance(result)}" '
        f'data-kind="{_esc(record["kind"])}" '
        f'data-project="{_esc(" ".join(result_projects(result)))}" '
        f'data-status="{_esc(result.status)}" '
        f'data-current="{"false" if is_superseded(result) else "true"}" '
        f'data-n="{_esc(result_cases(result))}" '
        f'data-date="{_esc(first_day(result.dated[1]))}" '
        f'data-added="{landed_day(result).isoformat()}"'
    )


def reference_date(overview: Overview) -> date:
    """The day a render measures a result's age from: the newest `registered` date in
    the register. It is the register's own and never the clock's, so two renders of one
    tree are the same bytes. It decides only what the HTML starts with: on the page,
    `overview/table.js` measures every age again from the reader's own day."""
    return max(date.fromisoformat(str(r.record["registered"])) for r in overview.results)


def age_cutoff(reference: date, days: int) -> str:
    """The first day a row may be dated to be no older than `days` on `reference`, as
    `overview/table.js` reckons it (`ageCutoff`): 180 days on 2026-09-30 is 2026-04-03."""
    return (reference - timedelta(days=days)).isoformat()


def shown_by_default(result: Result, defaults: FilterDefaults, reference: date) -> bool:
    """Whether a result's row shows before the reader touches the filters, a table's
    `defaults`, with its age measured from `reference`."""
    if defaults.significance is not None and significance(result) < defaults.significance:
        return False
    if defaults.hide_superseded and is_superseded(result):
        return False
    return defaults.max_age is None or first_day(result.dated[1]) >= age_cutoff(
        reference, defaults.max_age
    )


def rung_options(scale: str) -> list[tuple[str, str]]:
    """A rung filter's choices: all, then each level above the scale's lowest as a
    floor, `S4 and up`, the top one bare. The levels are the rubric's own."""
    levels = sorted(level for level, _ in rubric_levels()[scale])
    return [
        ("", ALL),
        *(
            (str(level), f"{scale}{level}" + ("" if level == levels[-1] else " and up"))
            for level in levels[1:]
        ),
    ]


def _options(options: Iterable[tuple[str, str]], selected: str = "") -> str:
    return "".join(
        f'<option value="{_esc(value)}"{" selected" if value == selected else ""}>'
        f"{_esc(label)}</option>"
        for value, label in options
    )


def first_day(dated: str) -> str:
    """A date the register gives only to its year or its month, as the first day of it,
    so every row's `data-date` is a whole date and orders as text: `1979` is
    `1979-01-01`, and `2005-03` is `2005-03-01`."""
    missing = "-01-01"[max(len(dated) - 4, 0) :]
    return dated + missing if len(dated) < len("2026-01-01") else dated


def count_text(shown: int, total: int, noun: str = "results") -> str:
    """A tools bar's count, as `overview/table.js` writes it (`countText`)."""
    return f"{total} {noun}" if shown == total else f"{shown} of {total} {noun}"


def result_filters(
    overview: Overview, listed: Sequence[Result], defaults: FilterDefaults
) -> str:
    """The one tools bar every table of results carries: the overview's recent table and
    the results page's table. `overview/table.js` drives it.

    One control per facet a row carries (`result_facets`), and they compose: Significance,
    Verification and Confirmation as floors (`data-bound="min"`), Kind, Status and
    Source as equalities, "Hide superseded" as a flag the row must carry
    (`data-current`), Case as a number the row's cases must hold (`covers`), Max age
    as the most days the row's date may lie behind the reader's day (`age`), empty for no
    limit, and "Added within" as the same for the day the row reached the site
    (`data-added`, `?added-age=1`), which is not the date the row shows: T-087, published
    in 2018, was added on 3 October 2026.

    Kind offers the kinds the register holds, in the rubric's order. Status offers the
    workflow statuses some result has (`result_status`): recorded, reviewed, confirmed
    and incomplete. "Hide superseded" stands straight after it and is a different
    question, the result's place on the frontier: checked, it hides exactly the
    superseded rows (`is_superseded`), whatever their status.

    Four more controls are preset-only (`data-preset`): Project, which holds a row to one
    of the listed projects it is attributed to (`has`, against the row's `data-project`),
    At significance, which holds it to one S rung exactly, Added on, which holds it to
    one day of arrival, offering every day a result reached the site, newest first, and
    Added since, which holds it to that day or later (`since`). Each is `hidden` in the
    HTML and starts at all. A link sets them, `results.html?project=…&s=4`, as the
    tallies on the other projects' cards do (`project_tally`), each day of the
    overview's seven does (`?added=2026-10-12`) and its arrival link does
    (`?added-since=2026-10-06`), and the script shows a preset control
    while it filters, so the reader sees what narrows the table and can set it back to
    All. A preset value no option offers is kept and applied, so it shows no row.

    A table's `defaults` are where Significance, Max age and "Hide superseded" start;
    every other control starts at all. The tables write the rows outside those defaults
    `hidden` and the bar writes the count of the rows left, so the first paint is the
    filtered table. An age is measured there from `reference_date`, and by the script
    from the reader's day.
    Without scripts nothing stays filtered: `site.css` shows every row and drops the bar.

    The choices come from the whole register, never from `listed`, the rows of the table
    the bar sits over, so the bar is the same on both pages but for where it starts and
    its count.
    """
    present = {result.status for result in overview.results}
    held = {str(result.record["kind"]) for result in overview.results}
    last = f' max="{max(overview.cases)}"' if overview.cases else ""
    floor = "" if defaults.significance is None else str(defaults.significance)
    age = "" if defaults.max_age is None else f' value="{defaults.max_age}"'
    hide = " checked" if defaults.hide_superseded else ""
    reference = reference_date(overview)
    default_scores = {
        level
        for level in range(1, 6)
        if defaults.significance is None or level >= defaults.significance
    }
    score_buttons = "".join(
        f'<button type="button" data-site-score="{level}" '
        f'aria-pressed="{str(level in default_scores).lower()}" '
        f'title="{_esc(rung_meanings()[f"S{level}"])}">S{level}</button>'
        for level in range(1, 6)
    )
    significance_choices = (
        '<fieldset class="site-result-significance"><legend class="site-visually-hidden">'
        'Significance</legend><span class="site-tabs site-chooser-small" '
        'role="group" aria-label="Significance" data-site-significance '
        f'data-default-floor="{floor}">{score_buttons}</span></fieldset>'
    )
    rungs = "".join(
        f"<label{' hidden' if scale == 'S' else ''}>{label} "
        f'<select data-filter="{scale.lower()}" data-bound="min">'
        f"{_options(rung_options(scale), floor if scale == 'S' else '')}"
        "</select></label>"
        for scale, label in RUNG_FILTERS
    )
    kinds = [("", ALL), *((kind, topic_label(kind)) for kind in KINDS if kind in held)]
    statuses = [("", ALL), *((status, status) for status in STATUSES if status in present)]
    sources = [("", ALL), ("ours", "This project"), ("others", "Others")]
    projects = [("", ALL), *((project_slug(url), project_name(url)) for url in project_urls())]
    exact = [("", ALL), *((str(level), f"S{level}") for level in significance_levels())]
    taken = sorted({landed_day(result) for result in overview.results}, reverse=True)
    added = [("", ALL), *((day.isoformat(), day_label(day)) for day in taken)]
    shown = sum(shown_by_default(result, defaults, reference) for result in listed)
    return (
        '<div class="site-table-tools site-result-filters">'
        f"{significance_choices}{rungs}"
        f'<label>Kind <select data-filter="kind">{_options(kinds)}</select></label>'
        f'<label>Status <select data-filter="status">{_options(statuses)}</select></label>'
        f'<label><input type="checkbox" data-filter="current"{hide}> Hide superseded</label>'
        f'<label>Source <select data-filter="source">{_options(sources)}</select></label>'
        '<label>Case <var>n</var> <input type="number" data-filter="n" data-bound="covers" '
        f'min="1"{last} placeholder="any"></label>'
        '<label>Max age <input type="number" data-filter="date" data-bound="age" '
        f'min="0" placeholder="any"{age}> days</label>'
        '<label>Added within <input type="number" data-filter="added" data-bound="age" '
        'min="0" placeholder="any"> days</label>'
        '<label hidden>Project <select data-filter="project" data-bound="has" data-preset>'
        f"{_options(projects)}</select></label>"
        '<label hidden>At significance <select data-filter="s" data-preset>'
        f"{_options(exact)}</select></label>"
        '<label hidden>Added on <select data-filter="added" data-preset>'
        f"{_options(added)}</select></label>"
        '<label hidden>Added since <input type="date" data-filter="added" data-bound="since" '
        "data-preset></label>"
        '<span class="site-count" data-count data-noun="results" aria-live="polite">'
        f"{count_text(shown, len(listed))}</span></div>"
    )


def result_head() -> str:
    """The header row of a table of results: the one set of columns both tables carry,
    in one order. The date; the significance; the result; the
    cases; the credit; the verification and confirmation rungs, with the kind under
    them; the status; and the id, which is the row's trigger. The owner set this order
    on 2026-10-02: the id led and the date closed the row until then (`think-t090`);
    the status stood under the kind, in the rungs' cell, though it is where the result
    stands and no rung (`think-ybt5`); and the records stood on a line under the
    summary, where the result's cell holds the claim alone now (`think-e4o3`).
    Significance left the rungs for a column of its own, the second, on 2026-10-03
    (`think-m3m4`). The records, a Details column from 2026-10-02, moved into the row's
    popover on 2026-10-04 (`think-46fw`), which reads more cleanly than a column of
    links. A column sorts where an order means something, on either page."""
    return (
        "<thead><tr>"
        '<th data-sort="text" title="Published, for a result by others; established, for '
        f'this project{APOSTROPHE}s">Date</th>'
        '<th data-sort="num" class="site-col-s" title="Significance, S1 to S5">S</th>'
        '<th class="site-col-result">Result</th>'
        '<th data-sort="num" class="num site-col-n">n</th>'
        '<th data-sort="text">Credit</th>'
        '<th data-sort="text" title="Verification and confirmation, then what the result '
        'is">Rungs</th>'
        '<th data-sort="text" class="site-col-status" title="How far the work on it here '
        "has gone: recorded, reviewed, confirmed or incomplete; then who has the next "
        'move, and superseded, wholly or in part, and by what, where it is">Status</th>'
        '<th data-sort="text" class="site-col-id">ID</th>'
        "</tr></thead>"
    )


def id_cell(result: Result, detail: RowDetail) -> str:
    """A result's id cell, the last of its row in both tables of results: the id in a
    column of its own (`.site-col-id`), as the row's native trigger, which opens the
    row's popover without scripts (`row_detail`)."""
    return f'<td class="site-col-id" data-value="{_esc(result.id)}">{detail.trigger}</td>'


#: The most characters a result's list of cases may have and stay on one line, half the
#: `--site-cases-measure` of `site.css`: a cell wraps from five values, and also when a
#: shorter list is longer than this, since on one line it would hold the column wider
#: than the floor it narrows to before the table scrolls. T-075's four values, two counts
#: and two ranges, are 20 characters, and on one line ran the table of results 26 pixels
#: past its frame at 1024 with six columns, and 47 past its floors with eight.
CASES_ONE_LINE = 12


def case_cell_class(result: Result) -> str:
    """The n cell's classes: `site-n-wraps` where its list wraps in the measure."""
    long = len(result.scope.split(", ")) >= 5 or len(result.scope) > CASES_ONE_LINE
    return "num site-col-n site-n-wraps" if long else "num site-col-n"


def case_list(result: Result) -> str:
    """A result's cases as its n cell sets them: the register's counts and ranges
    (`Result.scope`: `68, 102`, then `130` to `132` as a range with an en dash), each
    with the comma after it in a box of its own (`.site-n-value`), a space between two
    boxes. The cell reads as it did, to a reader and to a screen reader, and a line ends
    between two values and never inside one: without the box a browser ends a line after
    a range's dash. A cell of five values or more wraps in a column of its own measure,
    and a shorter one stays on one line (`site.css`, `--site-cases-measure`). The column
    sorts on the cell's `data-value`, the first case, and the Case filter reads the row's
    `data-n` (`result_cases`)."""
    *before, last = result.scope.split(", ")
    values = (*(f"{value}," for value in before), last)
    return " ".join(f'<span class="site-n-value">{_esc(value)}</span>' for value in values)


def result_text(result: Result) -> str:
    """A result's summary as its Result cell sets it, in both tables of results: the
    register's headline, its math typeset. It links to the canonical result page
    (`result/t-nnn.html`)."""
    return f'<a href="{result_fragment(result.id)}">{tex_bounds(result.summary)}</a>'


def credit_cell(credit: str, markup: str = "") -> str:
    """A credit as its cell sets it, whatever the register's credit line says: the
    finder first, and "after …", the work it builds on, quiet after it, in full. So a
    row says whose the result is and what it rests on without a heading over it."""
    finder, _, after = (markup or _esc(credit)).partition(" after ")
    if not after:
        return finder
    return f'{finder} <span class="site-cell-quiet">after {after}</span>'


def date_cell(
    result: Result, *, recent_label: str = "", arrival_date: date | None = None
) -> str:
    """What a result's date cell holds, in both tables of results: the date first, then
    what it dates, `published` or `established`, quiet (`.site-date-kind`). The cell
    sorts and filters on the date alone, its `data-value` and the row's `data-date`.
    A result's overview sets its date, and each date of its chain, with this too
    (`result_overview.head`, `step`), so the order has one definition."""
    kind, dated = ("added", arrival_date.isoformat()) if arrival_date else result.dated
    shown = _esc(dated)
    if recent_label:
        shown = f'<span title="{_esc(recent_label)}">{shown}</span>'
    return f'{shown} <span class="site-date-kind">{_esc(kind)}</span>'


def result_cells(
    result: Result,
    overview: Overview,
    detail: RowDetail,
    *,
    replacement_dates: Mapping[str, str],
    arrival_date: date | None = None,
) -> str:
    """A result's cells, one for each column of `result_head`, the same on both tables:
    its date (`date_cell`), with a tooltip for a recent result; its significance
    (`significance_cell`), its summary (`result_text`), its cases (`case_list`), its
    credit (`credit_cell`), its verification and confirmation chips with its kind on a
    line under them (`ladder_chips`, `kind_chip`), its status line (`status_marks`), and
    its id (`id_cell`). Its records are in the popover the row opens (`_detail`). The
    status cell sorts on the status word alone."""
    record = result.record
    standing = (
        '<span class="site-standing">'
        f"{status_marks(result, replacement_dates=replacement_dates)}</span>"
    )
    dated = arrival_date.isoformat() if arrival_date else result.dated[1]
    date_markup = date_cell(
        result, recent_label=new_result_label(result, overview), arrival_date=arrival_date
    )
    return (
        f'<td class="site-col-date" data-value="{_esc(dated)}">{date_markup}</td>'
        f"{significance_cell(result)}"
        f'<td class="site-col-result">{result_text(result)}</td>'
        f'<td class="{case_cell_class(result)}" data-value="{result.first_n}">'
        f"{case_list(result)}</td>"
        f'<td class="site-col-credit" data-value="{_esc(result.credit)}">'
        f"{credit_cell(result.credit, result.credit_html)}</td>"
        f'<td class="site-rungs" '
        f'data-value="{_esc(record["confirmation"] + record["verification"])}">'
        f'{ladder_chips(result)}<span class="site-kind">{kind_chip(result)}</span></td>'
        f'<td class="site-col-status" data-value="{_esc(result.status)}">{standing}</td>'
        f"{id_cell(result, detail)}"
    )


def result_table_row(
    result: Result,
    overview: Overview,
    *,
    here: bool,
    shown: bool,
    replacement_dates: Mapping[str, str] | None = None,
    arrival_date: date | None = None,
    shared_popover: bool = False,
) -> tuple[str, str]:
    """One result's row in a table of results, and its popover, if any. On the results
    page (`here`) the row is the result's own address, `id="t-018"`; anywhere else it
    names the result as `data-result`, since that address is the results page's. A row
    that is not `shown`, one outside its table's defaults, is `hidden` in the HTML. When
    `shared_popover` is true (`results.html`), the row opens in the table's one shared
    popover (`result_popover`) instead of carrying a per-row fallback panel."""
    if replacement_dates is None:
        replacement_dates = {other.id: first_day(other.dated[1]) for other in overview.results}
    starred = bool(new_result_label(result, overview))
    detail = result_row(
        result, trigger=_esc(result.id), starred=starred, shared_popover=shared_popover
    )
    key = "id" if here else "data-result"
    cells = result_cells(
        result,
        overview,
        detail,
        replacement_dates=replacement_dates,
        arrival_date=arrival_date,
    )
    row = (
        f'<tr {key}="{_esc(result.id.lower())}" {result_facets(result)} '
        f"{detail.attributes}{'' if shown else ' hidden'}>"
        f"{cells}</tr>"
    )
    return row, detail.popover


def retired_result_aliases() -> dict[str, str]:
    """Exact withdrawn result addresses retained by the published URL register."""
    from devtools.site_urls import load_registry  # noqa: PLC0415

    return {
        Path(row.path).stem: row.path
        for row in load_registry()
        if row.status == "withdrawn"
        and row.kind == "result"
        and not row.pattern
        and re.fullmatch(r"result/t-\d+\.html", row.path)
    }


def all_results_link_attributes(overview: Overview) -> str:
    """Keep query state and retired result fragments on the homepage's Results link."""
    retired = json.dumps(retired_result_aliases(), separators=(",", ":"))
    return (
        "data-all-results "
        f'data-result-ids="{_esc(" ".join(r.id.lower() for r in overview.results))}" '
        f'data-retired-results="{_esc(retired)}"'
    )


def table_of_results(overview: Overview, defaults: FilterDefaults, *, here: bool) -> str:
    """The complete results table or the overview's static recent selection.

    The complete page keeps every result and its filtering tools, with rows outside
    the defaults hidden at first paint. The overview emits only rows selected by its
    published reference date and RECENT_DEFAULTS, followed by an ordinary link to the
    complete table. Supported query state travels through that link.

    Both use the same cells and record popovers. Complete-table rows own their
    canonical fragment IDs; overview rows name the same result with data-result.
    """

    results = recent_results(overview)
    reference = reference_date(overview)
    if not here:
        results = [
            result for result in results if shown_by_default(result, defaults, reference)
        ]
    if not here:
        results = results[:RECENT_LIMIT]
    aliases = retired_result_aliases()
    notices = (
        "".join(
            f'<p class="site-withdrawn-result" id="{_esc(name)}">'
            f'{_esc(name.upper())} was withdrawn. <a href="{_esc(path)}">'
            f"{_esc(name.upper())} withdrawal explanation</a>.</p>"
            for name, path in aliases.items()
        )
        if here
        else ""
    )
    body = []
    popovers = []
    replacement_dates = {other.id: first_day(other.dated[1]) for other in overview.results}
    for result in results:
        row, popover = result_table_row(
            result,
            overview,
            here=here,
            shown=shown_by_default(result, defaults, reference),
            replacement_dates=replacement_dates,
            shared_popover=here,
        )
        body.append(row)
        if popover:
            popovers.append(popover)
    panels = result_popover() if here and results else "".join(popovers)
    meanings = json.dumps(rung_meanings(), separators=(",", ":"), ensure_ascii=False)
    return (
        '<div class="site-wide">'
        + (result_filters(overview, results, defaults) if here else "")
        + '<div class="site-table-wrap">'
        '<table class="kpress-table site-table site-results" data-site-table '
        f'data-site-rung-meanings="{_esc(meanings)}">'
        f"{result_head()}"
        f"<tbody>{''.join(body)}</tbody></table></div>"
        f"{notices}{panels}</div>"
    )


#: Where the rating ladders define every rung in full: the Results page's section.
LADDERS_SECTION = "verification-ladders"


def results_table(overview: Overview, defaults: FilterDefaults = RESULTS_DEFAULTS) -> str:
    """The results page's table: every registered result (`table_of_results`), each row
    the result's own address, under a bar that starts by hiding nothing."""
    return table_of_results(overview, defaults, here=True)


# ---------- Result arrival dates ----------

#: The seven-day arrival filter window used by the results table.
ADDED_DAYS = 7


def registered_day(result: Result) -> date:
    """The day a lane wrote a result into the register, its `registered`, which the
    result reaches the site up to two days after (`landed_day`)."""
    return date.fromisoformat(str(result.record["registered"]))


def landed_day(result: Result) -> date:
    """The recorded arrival date used by Added filters, falling back to registration.

    This differs from the result's publication date, which may be years earlier.
    """
    return date.fromisoformat(str(result.record.get("landed") or result.record["registered"]))


def added_reference(overview: Overview) -> date:
    """The latest recorded arrival, a deterministic reference for date filters."""
    return max(landed_day(result) for result in overview.results)


def day_label(day: date) -> str:
    """A day as its block's summary names it, never relative to the reader's day: `12
    October 2026`."""
    return f"{day.day} {day:%B %Y}"


# ---------- Recently Added: the home page's last seven days of arrivals ----------
#
# The owner, 22 October 2026: "It should be clear if you come to the site and see all
# the things that have recently merged now." The home page's Recently Added lists what
# reached `main`, and with it the site, over the newest arrival day and the seven before
# it (`arrival_reference`, `recent_days`), one disclosure a day, newest first: every
# result at any significance, by its `landed` (`added_entry`), linked to its row in All
# Results; each count whose house best packing changed, by the day `main` first held its
# current house (`house_moves`); and each source's dated beyond-horizon rows, by the day
# `main` first held them (`beyond_rows`). All three are merge days stamped into the
# record (`devtools.stamp_landed`, `frontier/landings.yaml`; #736's review A, finding
# A2), so nothing here reads Git (OR-18) and one window bounds them all (finding A3).
# The helpers below are the ones the results page's retired day and week blocks shared
# with this section; #743 removed the rest with those blocks.

#: The longest list of cases an entry writes whole (`added_cases`). A longer one, T-124's
#: 178 counts among them, is written as how many and its first and last.
ADDED_CASES = 40
#: The anchor Results Table opens on, where a filter link lands (`added_link`).
ALL_RESULTS = "all-results"
#: The lowest S rung an entry's score is set in the significance ink for: S4 and S5
#: (`added_entry`); S3 and below stay plain.
INKED_SIGNIFICANCE = 4
#: The class on a result's id where it opens a line of the log (`added_entry`,
#: `house_entry`): the id holds together on its line (`results.css`), where a change's
#: title and a source's rows wrap like prose (#896's review, finding 5).
ROLLUP_ID = "site-rollup-id"


class AddedDay(NamedTuple):
    """One day results reached the site, and every result that arrived that day, the
    most significant first and then by id (`added_order`)."""

    day: date
    results: tuple[Result, ...]


def added_order(result: Result) -> tuple[int, str]:
    """A day's results in the order its block lists them: the highest S rung first, then
    by id."""
    return (-significance(result), result.id)


def added_days(results: Iterable[Result], since: date) -> list[AddedDay]:
    """The days from `since` on that any result reached the site, newest first, each with
    every result that arrived that day (`landed_day`) at every significance. A day
    nothing arrived on has no block."""
    taken: dict[date, list[Result]] = {}
    for result in results:
        day = landed_day(result)
        if day >= since:
            taken.setdefault(day, []).append(result)
    return [
        AddedDay(day, tuple(sorted(taken[day], key=added_order)))
        for day in sorted(taken, reverse=True)
    ]


def counted(count: int) -> str:
    """A block's count as its summary ends: `1 result`, `14 results`, `no results`. The
    number is the part a reader scans, so it carries the weight (`tally_count`)."""
    return tally_count(count, f"result{'' if count == 1 else 's'}") if count else "no results"


def tally_count(count: int, noun: str) -> str:
    """One part of a tally: the number in bold, then its noun in the summary's own case.
    Every tally is written this way, so one reads like the next (the owner,
    26 October 2026)."""
    return f"<b>{count}</b> {_esc(noun)}"


def tallied_summary(label: str, tally: Sequence[str]) -> str:
    """A day's summary with its tally (`recent_tally`), each part a count of its own
    (`.site-rollup-count`, markup from `tally_count`): a summary that wraps breaks
    between parts, never inside one, and its toggle keeps the first line."""
    counts = " ".join(f'<span class="site-rollup-count">· {part}</span>' for part in tally)
    return f"<summary><span>{_esc(label)} {counts}</span></summary>"


def credit_finder(credit: str) -> str:
    """Whose a result is, as a credit line names it: the finder, before any "after …",
    which names the work it rests on (`credit_cell` sets the two apart the same way)."""
    return credit.partition(" after ")[0]


def finder_projects(results: Iterable[Result]) -> tuple[str, ...]:
    """The listed projects the record attributes any of `results` to (`result_projects`),
    by address, the one holding most of them first and the list's order breaking a tie."""
    held = Counter(slug for result in results for slug in result_projects(result))
    addresses = {project_slug(url): url for url in project_urls()}
    # `sorted` is stable, so projects holding as many stay in the list's order.
    ranked = sorted((slug for slug in addresses if slug in held), key=lambda slug: -held[slug])
    return tuple(addresses[slug] for slug in ranked)


def external_link(url: str, text: str) -> str:
    """A link to a place off the site, opened in a new tab as a project's card opens
    it (`link_card`). `text` is markup already escaped."""
    return f'<a href="{_esc(url)}" target="_blank" rel="noopener noreferrer">{text}</a>'


def credit_link(finder: str, projects: Sequence[str], *, results: Sequence[Result] = ()) -> str:
    """Prefer the reviewed finder joins, otherwise an exact identity or cited project."""
    if results:
        reviewed = {
            credit_finder(result.credit_html or _esc(result.credit)) for result in results
        }
        # Identical words do not authorize choosing between different reviewed joins.
        if len(reviewed) != 1:
            return _esc(finder)
        linked = next(iter(reviewed))
        if '<a href="profiles/' in linked:
            return f"<span data-contributor-plain>{linked}</span>"
        # A source-addressed unresolved credit stays unresolved in its summary too.
        name = _esc(finder)
        return external_link(projects[0], name) if projects else name
    linked = project_author(finder).removeprefix("By ")
    if '<a href="profiles/' in linked:
        return f"<span data-contributor-plain>{linked}</span>"
    name = _esc(finder)
    return external_link(projects[0], name) if projects else name


def added_link(query: str) -> str:
    """Results Table opened by a filter link (`overview/table.js`, `presetFilters`), landing
    on its table: `results.html?added=2026-10-23#all-results`."""
    return f"{RESULTS_PAGE}?{query}#{ALL_RESULTS}"


def added_day_link(day: date, count: int) -> str:
    """A day's link to Results Table on that day alone (`?added=`), closing its block."""
    query = f"added={day.isoformat()}"
    return (
        f'<p><a href="{_esc(added_link(query))}">'
        f"Show {'it' if count == 1 else f'these {count}'} in the table</a></p>"
    )


def added_cases(result: Result) -> str:
    """An entry's cases: the row's own list (`Result.scope`) after `n =`, or, where that
    runs past `ADDED_CASES` characters, how many and the first and last, `178 counts
    from 1 to 324`. Asymptotic results print `asymptotic` rather than `n = ...`."""
    scope = result.record["scope"]
    if scope.get("asymptotic"):
        return "asymptotic" if result.scope == "asymptotic" else f"asymptotic ({result.scope})"
    if len(result.scope) <= ADDED_CASES:
        return f"n = {result.scope}"
    values = scope.get("n_values") or range(scope["n_min"], scope["n_max"] + 1)
    return f"{len(values)} counts from {min(values)} to {max(values)}"


#: Minimum number of pre-project historical backfill rows landing on one day before
#: collapsing them into a single concise summary line in the Changelog / homepage log.
BACKFILL_COLLAPSE_MIN = 3


def partition_day_results(results: Sequence[Result]) -> tuple[list[Result], list[Result]]:
    """Split one day's landed results into `(modern, historical_backfill)` around
    `RECENT_SINCE` (`2026-08-22`) by publication/establishment date."""
    from devtools.build_bound_citations import RECENT_SINCE  # noqa: PLC0415

    cutoff = RECENT_SINCE.isoformat()
    modern: list[Result] = []
    historical: list[Result] = []
    for result in results:
        _, raw = result.dated
        if first_day(raw) < cutoff:
            historical.append(result)
        else:
            modern.append(result)
    return modern, historical


def backfill_summary_entry(day: date, results: Sequence[Result]) -> str:
    """One collapsed summary line for a day's pre-project historical backfill batch."""
    years = [int(first_day(result.dated[1])[:4]) for result in results]
    min_year, max_year = min(years), max(years)
    span = f"{min_year}{EN_DASH}{max_year}" if min_year != max_year else str(min_year)
    count = len(results)
    query = f"added={day.isoformat()}"
    return (
        f'<li class="site-rollup-backfill" data-backfill-count="{count}">'
        f"Historical literature backfill: <b>{count}</b> pre-project milestones ({span}) "
        f"added to the register · "
        f'<a href="{_esc(added_link(query))}">Show in Results Table</a></li>'
    )


def added_entry(result: Result) -> str:
    """One result in a day's block: its id, linking to its row in Results Table
    (`result_url`); its headline as plain text (`plain_text`), the math as written; then,
    on a quieter line, its cases (`added_cases`), its V and C rungs and its S score, and
    its credit
    (`credit_link`). An S4 or S5 score is set in the significance ink. A result since
    superseded (`is_superseded`) is muted and its quiet line ends "superseded", where
    touch screens and screen readers see it. Its links retain their colour."""
    record = result.record
    level = significance(result)
    score = f"<b>S{level}</b>" if level >= INKED_SIGNIFICANCE else f"S{level}"
    superseded = is_superseded(result)
    mark = ' class="site-rollup-superseded"' if superseded else ""
    headline = link_prose(html.escape(plain_text(result.summary), quote=False))
    rungs = f"{_esc(record['verification'])} {_esc(record['confirmation'])} {score}"
    who = credit_link(
        credit_finder(result.credit), finder_projects((result,)), results=(result,)
    )
    note = " · superseded" if superseded else ""
    return (
        f'<li{mark}><a class="{ROLLUP_ID}" href="{_esc(result_url(result.id))}">'
        f"{_esc(result.id)}</a> "
        f"{headline}<small>{_esc(added_cases(result))} · {rungs} · {who}{note}</small></li>"
    )


#: How many of the newest days start open on the home page: the newest alone, so the
#: section stays a few lines long.
RECENT_OPEN = 1
#: The day each house best packing and each source's rows reached `main`, as `landed` is
#: for a register entry (`devtools.stamp_landed`).
LANDINGS = FRONTIER / "landings.yaml"
#: A beyond-horizon row's claim as a line counts it.
_CLAIM_NOUNS = {
    "upper-bound": "upper bound",
    "lower-bound": "lower bound",
    "exact-value": "exact value",
}


class HouseMove(NamedTuple):
    """The counts whose house best packing became one result on one day: the day `main`
    first held it, the result, and those counts."""

    day: date
    result: str
    counts: tuple[int, ...]


class BeyondRows(NamedTuple):
    """One source's dated rows beyond the case corpus: the day `main` first held them,
    the source's entry, and its rows."""

    day: date
    source: Mapping[str, Any]
    rows: tuple[Mapping[str, Any], ...]


class RecentDay(NamedTuple):
    """One day of Recently Added: the results, house best packings and rows that
    reached `main` that day."""

    day: date
    results: tuple[Result, ...]
    houses: tuple[HouseMove, ...]
    rows: tuple[BeyondRows, ...]


@cache
def _coverage() -> Mapping[str, Any]:
    return safe_load(SOURCE_COVERAGE.read_text(encoding="utf-8"))


@cache
def _landings() -> Mapping[str, Any]:
    return safe_load(LANDINGS.read_text(encoding="utf-8"))


def house_landings() -> dict[int, tuple[str, date]]:
    """Each adopted count's house result and the day `main` first held it."""
    return {
        int(entry["n"]): (str(entry["result"]), date.fromisoformat(str(entry["landed"])))
        for entry in _landings()["houses"]
    }


def source_landings() -> dict[str, date]:
    """Each row source and the day `main` first held its rows."""
    return {
        str(entry["id"]): date.fromisoformat(str(entry["landed"]))
        for entry in _landings()["sources"]
    }


def arrival_reference(overview: Overview) -> date:
    """The newest day anything reached `main` by the record: a result's `landed`, a house
    best packing's or a source's rows' landing. It is the newest merge the build's
    records were stamped by, never the clock's or Git's, so two renders of one tree are
    the same bytes. Recently Added's window ends on it."""
    return max(
        added_reference(overview),
        *(day for _, day in house_landings().values()),
        *source_landings().values(),
    )


@cache
def _house_records() -> Records:
    """The register and the case records, read once, for `house_moves` to ask which
    results a count's verified upper bound rests on."""
    return load_records()


def house_moves(since: date, until: date) -> list[HouseMove]:
    """The counts whose house best packing reached `main` from `since` to `until`, newest
    first and then by result: each under the result that houses it now, on the day `main`
    first held that house (`landings.yaml`). A count whose house changed again is listed
    on the later day alone.

    A landing whose result no longer holds the count's verified upper bound is left out,
    as a count with no landing is: `main` holds one when a pull request moved a house
    without stamping it. The landing test turns CI red, and the page never says a
    superseded result "is now the house best packing" (#736's review B, finding B2)."""
    records = _house_records()
    moved: dict[tuple[date, str], list[int]] = {}
    for n, (result, day) in house_landings().items():
        if (
            since <= day <= until
            and n in records.cases
            and result in lane_holders(n, records, "upper", ["verified"])
        ):
            moved.setdefault((day, result), []).append(n)
    ordered = sorted(moved, key=lambda key: (-key[0].toordinal(), int(key[1].split("-")[1])))
    return [
        HouseMove(day, result, tuple(sorted(moved[day, result]))) for day, result in ordered
    ]


def beyond_rows(since: date, until: date) -> list[BeyondRows]:
    """The dated beyond-horizon rows that reached `main` from `since` to `until`, one
    entry a source, newest first, then the source with more rows first, then by id. A row
    carries no date of its own; its source's landing is the day `main` first held its
    rows, which so far have always come in one merge. A source with no landing yet is
    left out, as `house_moves` leaves out a count with none."""
    coverage = _coverage()
    landed = source_landings()
    held: dict[str, list[Mapping[str, Any]]] = {}
    for row in coverage["beyond_horizon_claims"]:
        held.setdefault(str(row["source_id"]), []).append(row)
    # A source the merge step has not stamped yet is left out, as an unstamped house is:
    # `test_every_house_and_row_source_carries_the_day_it_landed` turns CI red, and a
    # render never fails on it (#736's review A, finding A10).
    found = [
        BeyondRows(landed[source["id"]], source, tuple(held[source["id"]]))
        for source in coverage["sources"]
        if source["id"] in held
        and source["id"] in landed
        and since <= landed[source["id"]] <= until
    ]
    return sorted(
        found, key=lambda found: (-found.day.toordinal(), -len(found.rows), found.source["id"])
    )


def recent_days(overview: Overview, *, days: int | None = ADDED_DAYS) -> list[RecentDay]:
    """Every day from `days` before the newest arrival (`arrival_reference`) to it on
    which a result, a house best packing or rows reached `main`, newest first.

    `days=None` is the whole record, which is what the Changelog page shows.
    """
    until = arrival_reference(overview)
    since = date.min if days is None else until - timedelta(days=days)
    results = {added.day: added.results for added in added_days(overview.results, since)}
    houses: dict[date, list[HouseMove]] = {}
    for move in house_moves(since, until):
        houses.setdefault(move.day, []).append(move)
    rows: dict[date, list[BeyondRows]] = {}
    for found in beyond_rows(since, until):
        rows.setdefault(found.day, []).append(found)
    return [
        RecentDay(
            day, results.get(day, ()), tuple(houses.get(day, ())), tuple(rows.get(day, ()))
        )
        for day in sorted({*results, *houses, *rows}, reverse=True)
    ]


def corpus_end() -> int:
    """The largest count the case corpus holds, past which a row is beyond the horizon."""
    return int(_coverage()["case_corpus"]["n_max"])


def recent_tally(recent: RecentDay) -> tuple[str, ...]:
    """A day's summary counts: its results, its counts with a new record packing
    (`house_entry`) and its rows beyond the corpus, each where it has any: `5 results`,
    `4 new records`, `425 bounds beyond 324`, each written by `tally_count`. A count
    never names a variable, since a summary's own label is set in capitals."""
    moved = sum(len(move.counts) for move in recent.houses)
    rows = sum(len(found.rows) for found in recent.rows)
    parts = (
        counted(len(recent.results)) if recent.results else "",
        tally_count(moved, f"new record{'' if moved == 1 else 's'}") if moved else "",
        tally_count(rows, f"bound{'' if rows == 1 else 's'} beyond {corpus_end()}")
        if rows
        else "",
    )
    return tuple(part for part in parts if part)


def house_entry(move: HouseMove) -> str:
    """A day's house move: the result, linking to its row on the results page, and the
    counts whose house best packing it now is, each linking to its case.

    The line says *record packing*, not *house best packing*: by the import runbook's
    house rule the house best is the smallest packing this record holds for a count, so
    it is the record here, and *house best* reads as a term a reader has to look up (the
    owner, 26 October 2026)."""
    from devtools.render_case_pages import case_link  # noqa: PLC0415

    counts = listed([case_link(n, str(n)) for n in move.counts])
    return (
        f'<li><a class="{ROLLUP_ID}" href="{_esc(result_url(move.result))}">'
        f"{_esc(move.result)}</a> is now the record packing at {counts}</li>"
    )


def claims_phrase(rows: Sequence[Mapping[str, Any]]) -> str:
    """What a source's rows claim, counted by claim: `111 upper bounds`."""
    held = Counter(str(row["claim"]) for row in rows)
    return listed(
        [
            f"{held[claim]} {noun}{'' if held[claim] == 1 else 's'}"
            for claim, noun in _CLAIM_NOUNS.items()
            if held[claim]
        ]
    )


def source_readme(source: Mapping[str, Any]) -> str:
    """Where a reader sees a source's rows: its packet's README on GitHub, the first
    README the register says represents it, or else its packet's directory."""
    readme = next(
        (path for path in source["represented_by"] if str(path).endswith("README.md")),
        None,
    )
    if readme is not None:
        return branch_file(f"packing/{readme}")
    return repo_links.repo_url(f"packing/{source['local']}", kind="tree")


def beyond_entry(found: BeyondRows, sources: Mapping[str, Mapping[str, Any]]) -> str:
    """A source's rows on their day: how many and of what, linking to the source's
    packet on GitHub, which lists them; then, on the quieter line, their counts, the
    source's credit (`credit_link`) and how many a later row has since superseded."""
    from devtools.result_credit import credit_line  # noqa: PLC0415

    counts = [int(row["n"]) for row in found.rows]
    span = f"{min(counts)}{EN_DASH}{max(counts)}" if len(set(counts)) > 1 else f"{counts[0]}"
    finder = credit_finder(
        credit_line({"attribution": {"source_keys": [found.source["source_key"]]}}, sources)
    )
    superseded = sum(row["disposition"] == "superseded" for row in found.rows)
    note = ""
    if superseded:
        note = (
            " · all since superseded"
            if superseded == len(counts)
            else (f" · {superseded} since superseded")
        )
    link = external_link(source_readme(found.source), _esc(claims_phrase(found.rows)))
    return (
        f"<li>{link} beyond n = {corpus_end()}"
        f"<small>n = {span} · {credit_link(finder, ())}{note}</small></li>"
    )


def changelog_rollup(overview: Overview, document: ChangelogDocument) -> str:
    """The Changelog page's whole log: one disclosure a day over the entire record,
    newest first, holding that day's results, its new record packings and its rows
    beyond the corpus, as `added_entry`, `house_entry` and `beyond_entry` write them, and
    then its site and project changes as one brief line each
    (`render_changelog.changelog_entry_line`).

    This is the section that used to open the home page as Recently Added. It moved here
    on 26 October 2026, when the owner asked for the Changelog to be "concise, mostly
    complete, linked to github issues and PRs clearly" rather than a story an entry, and
    for the home page to carry a button here instead of the block itself.

    Every day block keeps `changelog-date-<day>`, so the day bookmarks that
    `render_changelog.archived_news_targets` forwards to this page resolve.
    """
    return _changelog_log(overview, document, preview=False)


def changelog_since(overview: Overview, document: ChangelogDocument) -> str:
    """The day the Changelog opens on: the oldest day it shows, over results and changes
    alike, as its introduction names it."""
    days = [recent.day for recent in recent_days(overview, days=None)]
    days.extend(date.fromisoformat(entry["date"]) for entry in document["entries"])
    return day_label(min(days) if days else arrival_reference(overview))


# ---------- The home page's Changelog: the log's newest days ----------
#
# The owner, 3 November 2026: the home page should have "two sections, one the first few
# most recent news items and then the button to all news, and then a new section which
# the last few days of entries of the changelog and a button to the whole changelog",
# so that it "consistently shows both and shows last few days of changelog below the last
# few news items, each with its own section and button to go to the dedicated page".
# The section is the head of the Changelog page's own log (`changelog_rollup`), drawn by
# the same code: the same day blocks and lines, with more recent days open at home.

#: The newest seven days with entries. A quiet stretch leaves the latest activity visible.
HOME_CHANGELOG_DAYS = 7
#: Expand the two newest days in the preview so their entries are immediately readable.
HOME_CHANGELOG_OPEN = 2
#: The line cap keeps the longer preview compact. The newest day appears whole, and
#: older days are included whole while they fit. The seven most recent days held
#: 71 lines on November 22, 2026, when the homepage preview was expanded.
HOME_CHANGELOG_LINES = 74
#: A day block's address in the home page's Changelog. It is not the Changelog page's
#: `changelog-date-<day>`, which the home page's News box already gives the first card
#: of each of its days (`render_changelog.render_news`).
HOME_CHANGELOG_DAY = "home-changelog-"
#: What the home page's Changelog says with nothing logged, as the News box says "No
#: news yet." (`render_changelog.NEWS_NONE`); while the record holds an entry, never.
CHANGELOG_NONE = "<p>No changes yet.</p>"


def changelog_window(days: Sequence[tuple[date, int]]) -> list[date]:
    """The days the home page's Changelog shows, from every day the log holds with its
    number of lines, newest first: the newest `HOME_CHANGELOG_DAYS`, the newest always
    and each older one while the lines stay within `HOME_CHANGELOG_LINES`. No date is
    read but the days' own, so a quiet stretch never empties it."""
    kept: list[date] = []
    total = 0
    for day, lines in days[:HOME_CHANGELOG_DAYS]:
        if kept and total + lines > HOME_CHANGELOG_LINES:
            break
        kept.append(day)
        total += lines
    return kept


def changelog_preview(overview: Overview, document: ChangelogDocument) -> str:
    """The home page's Changelog: the log's newest days (`changelog_window`), drawn as
    the Changelog page draws them, with the two newest open. A day block is addressed
    `home-changelog-<day>` and a change's line carries no anchor, since the News box
    above it holds the Changelog's day and story anchors on the same page."""
    return _changelog_log(overview, document, preview=True)


def _changelog_log(overview: Overview, document: ChangelogDocument, *, preview: bool) -> str:
    """The log's day blocks: every day for the Changelog page, or the home page's window
    of them (`preview`)."""
    from devtools import render_changelog  # noqa: PLC0415
    from devtools.render_results import load_sources  # noqa: PLC0415

    sources = load_sources()
    public = {entry["id"] for entry in render_changelog.news_entries(document)}
    changes: dict[date, list[Mapping[str, Any]]] = {}
    for entry in render_changelog.ordered_entries(document):
        changes.setdefault(date.fromisoformat(entry["date"]), []).append(entry)
    recents = {recent.day: recent for recent in recent_days(overview, days=None)}
    ordered = sorted({*recents, *changes}, reverse=True)
    if preview:
        ordered = changelog_window(
            [(day, day_lines(recents.get(day), len(changes.get(day, [])))) for day in ordered]
        )
        if not ordered:
            return CHANGELOG_NONE
    prefix = HOME_CHANGELOG_DAY if preview else render_changelog.DAY_ANCHOR
    open_days = HOME_CHANGELOG_OPEN if preview else RECENT_OPEN
    blocks = []
    for index, day in enumerate(ordered):
        recent = recents.get(day)
        today = changes.get(day, [])
        entries: list[str] = []
        if recent is not None:
            modern, historical = partition_day_results(recent.results)
            if len(historical) >= BACKFILL_COLLAPSE_MIN:
                entries.extend(added_entry(result) for result in modern)
                entries.append(backfill_summary_entry(day, historical))
            else:
                entries.extend(added_entry(result) for result in recent.results)
            entries.extend(house_entry(move) for move in recent.houses)
            entries.extend(beyond_entry(found, sources) for found in recent.rows)
        entries.extend(
            render_changelog.changelog_entry_line(
                document, entry, in_news=entry["id"] in public, anchored=not preview
            )
            for entry in today
        )
        tally = [*(recent_tally(recent) if recent else ())]
        if today:
            tally.append(tally_count(len(today), f"change{'' if len(today) == 1 else 's'}"))
        shown = added_day_link(day, len(recent.results)) if recent and recent.results else ""
        state = " open" if index < open_days else ""
        day_key = day.isoformat()
        day_attribute = f' data-day="{day_key}"' if preview else ""
        blocks.append(
            f'<details{day_attribute} id="{prefix}{day_key}"{state}>'
            f"{tallied_summary(day_label(day), tally)}"
            f"<ul>{''.join(entries)}</ul>{shown}</details>"
        )
    return f'<div class="site-rollup site-added">{"".join(blocks)}</div>'


def day_lines(recent: RecentDay | None, changes: int) -> int:
    """How many lines a day's block holds: a line a result (or one collapsed line for
    `>= BACKFILL_COLLAPSE_MIN` pre-project historical backfill rows), a record packing's
    move, a source's rows and a change, as `_changelog_log` writes them."""
    if recent is None:
        return changes
    modern, historical = partition_day_results(recent.results)
    result_lines = (
        len(modern) + 1 if len(historical) >= BACKFILL_COLLAPSE_MIN else len(recent.results)
    )
    return result_lines + len(recent.houses) + len(recent.rows) + changes


#: The rubric's three scored dimensions, in the site's order, significance first: the
#: scale, its name, the `epistemics.md` section that defines it, and the question it
#: answers, each a short plain question in the same form (the owner's wording,
#: 2026-10-01). In the axis table's terms `V` is what the result's own source certifies
#: and `C` how far that has been independently confirmed; the rungs under each head say
#: so in full.
DIMENSIONS: tuple[tuple[str, str, str, str], ...] = (
    ("S", "Significance", "significance-and-novelty", "How significant is the result?"),
    ("V", "Verification", "verification", "How was it originally verified?"),
    ("C", "Confirmation", "confirmation", "How has it been confirmed?"),
)

_LEVEL_ROW = re.compile(r"^\| `([VCS])(\d)` \| ([^|]+?) \|", re.MULTILINE)


def rubric_levels() -> dict[str, list[tuple[int, str]]]:
    """Each dimension's levels and their one-line meanings, read from the tables in
    `epistemics.md`, so the ladder diagram cannot drift from the rubric it summarizes."""
    text = (REPO / repo_links.EPISTEMICS).read_text(encoding="utf-8")
    levels: dict[str, list[tuple[int, str]]] = {}
    for scale, level, meaning in _LEVEL_ROW.findall(text):
        levels.setdefault(scale, []).append((int(level), meaning.strip()))
    for scale, *_ in DIMENSIONS:
        if not levels.get(scale):
            raise SystemExit(f"epistemics.md defines no {scale} levels")
    return levels


_NOVELTY_ROW = re.compile(r"^\| `([a-z]+(?:-[a-z]+)+)` \| ([^|]+?) \|$", re.MULTILINE)


def novelty_labels() -> dict[str, str]:
    """Each novelty label and its one-line meaning, read from the table in
    `epistemics.md` as `rubric_levels` reads the scored dimensions."""
    text = (REPO / repo_links.EPISTEMICS).read_text(encoding="utf-8")
    section = text.split("Novelty uses four labels", 1)[-1]
    labels = {label: meaning.strip() for label, meaning in _NOVELTY_ROW.findall(section)}
    for label in ("apparently-novel", "confirmed-novel", "previously-published"):
        if label not in labels:
            raise SystemExit(f"epistemics.md defines no novelty label {label}")
    return labels


#: The short form the ladder diagram prints for an `S` rung whose anchor in
#: `epistemics.md` does not fit a cell's two lines. The `V` and `C` rungs carry their
#: short form in the `Short` column of their tables in `epistemics.md`, the one place a
#: short form is written for them (`_SHORT_ROW`); a rung named in neither prints its
#: meaning whole. The chip's `title` carries the full meaning either way.
RUNG_SHORT_MEANINGS: dict[str, str] = {
    "S4": "Reusable technique, bound family, or settled value",
    "S5": "Moves a central open case, or broad adoption",
}

#: A `V` or `C` row of the rubric with its `Short` column: the label, the meaning, then
#: the short form the diagram prints.
_SHORT_ROW = re.compile(r"^\| `([VC])(\d)` \| [^|]+? \| ([^|]+?) \|", re.MULTILINE)


def rubric_short_forms() -> dict[str, str]:
    """The `Short` column of the `V` and `C` tables in `epistemics.md`, by rung label;
    every `V` and `C` rung has one, or the page does not build."""
    text = (REPO / repo_links.EPISTEMICS).read_text(encoding="utf-8")
    short = {f"{scale}{level}": form.strip() for scale, level, form in _SHORT_ROW.findall(text)}
    missing = sorted(
        label for label in rung_meanings() if label[0] in "VC" and label not in short
    )
    if missing:
        raise SystemExit(f"epistemics.md gives no Short form to {', '.join(missing)}")
    return short


#: How many characters one line of a ladder cell's description holds where the cell is
#: narrowest, 13.5rem or 216px (`--site-ladders-meaning-min` in `site.css`): the note
#: size sets a line of prose at 7.3 to 8.4px a character, so 25 characters are at most
#: 210px. A description fits its two lines when it wraps to two lines of this many
#: characters; `tests/test_site_ladders.py` measures the same in a browser, in pixels.
SHORT_MEANING_LINE = 25


@cache
def rung_meanings() -> dict[str, str]:
    """Every rung chip's label (`V3`, `C5`, `S2`) and its one-line meaning, from the
    tables in `epistemics.md`, so a chip's `title` says what the rubric says."""
    return {
        f"{scale}{level}": meaning
        for scale, levels in rubric_levels().items()
        for level, meaning in levels
    }


@cache
def rung_short_meanings() -> dict[str, str]:
    """Every rung's description in a ladder cell: its short form in `RUNG_SHORT_MEANINGS`,
    or the rubric's own meaning where that fits. One that does not fit two lines of the
    narrowest cell fails the build, since the fix is a shorter text, never a clipped one."""
    meanings = rung_meanings()
    unknown = sorted(set(RUNG_SHORT_MEANINGS) - set(meanings))
    if unknown:
        raise SystemExit(f"a short form names no rung of epistemics.md: {', '.join(unknown)}")
    written = {**rubric_short_forms(), **RUNG_SHORT_MEANINGS}
    short = {label: written.get(label, meaning) for label, meaning in meanings.items()}
    for label, text in short.items():
        if len(textwrap.wrap(text, SHORT_MEANING_LINE)) > 2:
            raise SystemExit(
                f"{label}'s description, {text!r}, does not fit two lines of "
                f"{SHORT_MEANING_LINE} characters: give it a short form in RUNG_SHORT_MEANINGS"
            )
    return short


def _ladder_cell(scale: str, level: int) -> str:
    """One rung of the ladder diagram: the chip the tables use, or for significance its
    mark (`significance_mark`), titled with the rubric's full meaning, and the two-line
    description."""
    label = f"{scale}{level}"
    meaning = rung_meanings()[label]
    rung = (
        significance_mark(level, meaning)
        if scale == "S"
        else f'<span class="site-chip site-rung-fill" title="{_esc(meaning)}" '
        f"{_fill(label)}>{label}</span>"
    )
    return (
        f'<div class="site-ladders-cell" role="cell" data-ladder="{scale}">'
        '<div class="site-ladders-rung">'
        f"{rung}"
        f'<span class="site-ladders-meaning">{_esc(rung_short_meanings()[label])}</span>'
        "</div></div>"
    )


def verification_block() -> str:
    """The rating ladders as one diagram: a column per dimension of the rubric,
    Significance, Verification, Confirmation, headed by its name and the question it
    answers, and a row per level, the highest at the top, so the rungs of the three
    ladders line up. A cell is the rung's chip and its description on two lines; a ladder
    with no rung at a level leaves its cell empty, as Significance does at level 0.

    It is a grid marked with table roles, not a `<table>`: kpress wraps every table on a
    page in its own scroller and restyles it as `.kpress-table`, which this diagram is
    not. Each name links to that section of `epistemics.md`.
    """
    heads = {
        scale: (
            f'<a class="site-ladders-name" href="epistemics.html#{section}">{_esc(name)}</a> '
            f'<span class="site-ladders-question">{_esc(question)}</span>'
        )
        for scale, name, section, question in DIMENSIONS
    }
    names = ", ".join(name.lower() for _, name, _, _ in DIMENSIONS)
    return _ladder_grid(heads, f"Verification ladders by level: {names}", "site-ladders-frame")


def _ladder_grid(heads: dict[str, str], label: str, frame: str) -> str:
    """The ladders' grid under `heads`, each column's head by its letter: a header row,
    then a row per level, the highest at the top, each cell a rung (`_ladder_cell`) or
    empty where a ladder has no rung at that level, in a frame of class `frame` in the
    wide track."""
    levels = {scale: {level for level, _ in rungs} for scale, rungs in rubric_levels().items()}
    columns = "".join(
        f'<div class="site-ladders-head" role="columnheader" data-ladder="{scale}">'
        f"{heads[scale]}</div>"
        for scale, *_ in DIMENSIONS
    )
    rows = [
        (
            '<div class="site-ladders-row" role="row">'
            f'<span class="site-ladders-level" role="columnheader">Level</span>{columns}</div>'
        )
    ]
    every = sorted({level for scale, *_ in DIMENSIONS for level in levels[scale]}, reverse=True)
    for level in every:
        cells = "".join(
            _ladder_cell(scale, level)
            if level in levels[scale]
            else f'<div class="site-ladders-cell site-ladders-empty" role="cell" '
            f'data-ladder="{scale}"></div>'
            for scale, *_ in DIMENSIONS
        )
        rows.append(
            f'<div class="site-ladders-row" role="row" data-level="{level}">'
            f'<span class="site-ladders-level" role="rowheader">Level {level}</span>'
            f"{cells}</div>"
        )
    return (
        f'<div class="{frame} site-wide">'
        f'<div class="site-ladders" role="table" aria-label="{label}">'
        f"{''.join(rows)}</div></div>"
    )


def recent_results(overview: Overview) -> list[Result]:
    """Every result ordered by displayed date, then ID, newest first.

    The complete table uses this whole list. The overview selects its static recent
    subset from it with RECENT_DEFAULTS and the publication's reference date.
    """
    return sorted(overview.results, key=lambda r: (first_day(r.dated[1]), r.id), reverse=True)


def significance(result: Result) -> int:
    """A result's S rung, the level its significance mark shows."""
    return int(result.record["significance"]["score"])


def significance_cell(result: Result) -> str:
    """A result's significance cell, the second of its row in both tables of results:
    its mark (`significance_mark`), whose tooltip `rating-tooltips.js` resolves from the
    table's shared `data-site-rung-meanings` map. The column is narrow and sorts on the
    level."""
    level = significance(result)
    mark = significance_mark(level)
    return f'<td class="site-col-s" data-value="{level}">{mark}</td>'


def result_rungs(result: Result) -> tuple[str, str, str]:
    """A result's three rungs in the order the site lists them wherever it shows them:
    significance first, then verification and confirmation (`S4`, `V4`, `C3`). The
    register's own documents keep theirs, verification first."""
    record = result.record
    return (f"S{significance(result)}", record["verification"], record["confirmation"])


def ladder_chips(result: Result, *, titled: bool = False) -> str:
    """A result's verification and confirmation chips, V and C, a space apart, as a
    table's rungs cell sets them, its significance having a column of its own. Pass
    `titled=True` outside a shared-meanings table (popovers, result fragments and case
    records) so each chip keeps its own `title` attribute."""
    return " ".join(_rung(rung, titled=titled) for rung in result_rungs(result)[1:])


def rung_chips(result: Result) -> str:
    """A result's rungs, S, V and C, a space apart: its significance mark
    (`significance_mark`), then its verification and confirmation chips
    (`ladder_chips`). The one place their order is set, for a popover, a result's
    overview and a case record; a table's row sets the significance in a column of its
    own."""
    level = significance(result)
    return (
        f"{significance_mark(level, rung_meanings()[f'S{level}'])} "
        f"{ladder_chips(result, titled=True)}"
    )


def superseder_link(other: str, reported: Collection[str]) -> str:
    """A superseding result as a mark names it: a link to its row, followed where it is a
    report no replay has confirmed by `(reported)` (`Supersession.named`)."""
    link = f'<a href="{_esc(result_url(other))}">{_esc(other)}</a>'
    return f"{link} {REPORTED_MARK}" if other in reported else link


def supersession_marks(
    result: Result, *, replacement_dates: Mapping[str, str] | None = None
) -> str:
    """Whether a result is superseded, and by what, as its status line ends: `superseded`
    where it is (`is_superseded`), then `superseded in part` where a later result implies
    some of it, each followed by the results that supersede it as links to their rows
    (`Result.supersessions`): the results a superseded bound's cases rest on now, or
    those a result of another kind declares imply it. Each mark and its results are one
    element, and an id never breaks at its hyphen (`site.css`).

    The chip is the one word `superseded` for both marks, and `in part` leads the quiet
    text after it, so the line reads as the register's words do (`Supersession.words`):
    a chip never wraps, the status column is as wide as its widest chip, and the four
    words as one chip, 150 pixels, set the column 52 pixels wider than `superseded` does,
    which the n column paid for (`think-kmi4`). The partial mark's chip keeps its own
    standing, `data-standing="superseded-in-part"`, and its row stays current.

    Tables pass `replacement_dates` to name only the newest replacement, ordered by
    the normalized display date and then its id, with `and others` for further
    replacements. Without that lookup, records and popovers retain every link."""
    marks = []
    for mark in result.supersessions:
        if replacement_dates is not None and mark.by:
            newest = max(mark.by, key=lambda other: (replacement_dates[other], other))
            links = superseder_link(newest, mark.reported)
            if len(mark.by) > 1:
                links += " and others"
        else:
            links = listed([superseder_link(other, mark.reported) for other in mark.by])
        extent = _esc(mark.mark.removeprefix(SUPERSEDED).strip())
        after = " ".join(filter(None, (extent, f"by {links}" if links else "")))
        quiet = f' <span class="site-cell-quiet">{after}</span>' if after else ""
        chip = standing_chip(mark.mark, SUPERSEDED)
        marks.append(f'<span class="site-superseded">{chip}{quiet}</span>')
    return " ".join(marks)


def status_marks(result: Result, *, replacement_dates: Mapping[str, str] | None = None) -> str:
    """A result's status line: its status chip, always; who has the next move, where
    the register records it (`activity_chip`); and whether it is superseded, with the
    results that supersede it (`supersession_marks`)."""
    marks = (
        status_chip(result.status),
        activity_chip(result),
        supersession_marks(result, replacement_dates=replacement_dates),
    )
    return " ".join(filter(None, marks))


def kind_and_status(result: Result) -> str:
    """What a result is and where it stands, as chips a space apart: its kind chip, then
    its status line (`status_marks`). A popover's head and a chain's step set them on
    one line; a table's row sets each on a line of its own."""
    return f"{kind_chip(result)} {status_marks(result)}"


def status_chips(result: Result) -> str:
    """A result's rung chips, S, V and C, then its kind chip and its status line, side
    by side."""
    return f"{rung_chips(result)} {kind_and_status(result)}"


def recent_table(overview: Overview, defaults: FilterDefaults = RECENT_DEFAULTS) -> str:
    """The homepage's bounded preview, using the complete table's rows and popovers.

    Only the newest `RECENT_LIMIT` eligible results are emitted; the complete table
    keeps all rows and owns their filters and fragment addresses.
    """
    return table_of_results(overview, defaults, here=False)


def status_counts(overview: Overview) -> str:
    """One Markdown sentence on the results this project has not confirmed, counted from
    the register, for the results page's prose where the statuses are defined: how many
    are confirmed, and how many are recorded, reviewed or incomplete, each count the
    link to those rows of the table. A result reported and not yet replayed is a row
    like any other, and its status is a value of the table's filter."""
    held = [result.status for result in overview.results]
    confirmed = held.count(CONFIRMED)
    links = [
        f"[{held.count(status)} {status}]({RESULTS_PAGE}?status={status})"
        for status in STATUSES
        if status != CONFIRMED and status in held
    ]
    if not links:
        return f"All {len(held)} results are confirmed."
    listed = links[0] if len(links) == 1 else ", ".join(links[:-1]) + " and " + links[-1]
    return f"Of the {len(held)} results, {confirmed} are confirmed; the rest are {listed}."


def _since() -> str:
    """`RECENT_SINCE` as prose, 22 August 2026, written by the Frontier page's own
    helper so every page writes the date one way."""
    from devtools.render_frontier_page import since_prose  # noqa: PLC0415

    return since_prose()


#: The repository's reader documents, as the overview's cards show them: the file, a
#: label, and one line on what a reader finds there, in the order of
#: `render_overview.DOCUMENT_PAGES`. README and `epistemics.md` lead, as the two a reader
#: needs most: what the project is, and how each result is graded. The synopsis, the
#: full technical record, follows, then the two reference documents, for the record's
#: formats and for the code. The results register, the status table and the defect log
#: are not here: the results table and the Frontier page show the first two from the
#: same record, and the defect log is internal to the repository (think-bk2e).
DOCUMENTS: tuple[tuple[str, str, str], ...] = (
    (
        repo_links.README,
        "The Squares Project",
        "What the project is, how it works, and where to start.",
    ),
    (repo_links.EPISTEMICS, "Epistemics", "How each result is verified, confirmed and scored."),
    (repo_links.CONVENTIONS, "Conventions", "Record formats, identifiers and naming."),
    (repo_links.DEVELOPMENT, "Development", "Building, testing and validating the code."),
)


def document_cards() -> str:
    """One card per reader document; its popover renders the document, served as a page
    of the site, and expands to it, with its latest version on GitHub beside."""
    return _cards(
        [
            card(
                f"pop-doc-{page.removesuffix('.html')}",
                path.rsplit("/", 1)[-1],
                _esc(label),
                _esc(note),
                href=page,
                action=f"Expand {path.rsplit('/', 1)[-1]}",
                also=(branch_file(path), "On GitHub"),
                size=SECTION_CARD_SIZES["documents"],
            )
            for (path, label, note), page in zip(DOCUMENTS, DOCUMENT_PAGES, strict=True)
        ]
    )


#: The canonical profile directory, retained for link and route consumers.
PROFILES_DIRECTORY = "profiles/index.html"


def documentation_block() -> str:
    """The repository introduction and complete reader-document cards on About."""
    lead = (
        '<p class="site-navigation-copy">Everything for this site, the full archive of '
        "all historic and current research, and an extensive set of tools and research "
        f'workflows are in <a href="{repo_links.REPO_URL}">'
        "the Squares Project repository</a>.</p>"
    )
    return f"{lead}\n\n{document_cards()}"


class Paper(NamedTuple):
    """One of the site's papers, as its card says what it is: where it is served, a caps
    label naming it, its title, one or two sentences on what it is, and the size of its
    card on the Papers page. The title and description are register prose, so `n = 11`
    and a bound in either are set as math. The card is the link to the paper and holds
    no other, so what a description names (T-060, the series) is linked from the Papers
    page's introduction (`templates/papers-article.md`)."""

    href: str
    label: str
    title: str
    description: str
    size: CardSize = "large"


#: Each paper's card description, by slug. Titles come from the same paper record as
#: the renderer and series strip. Part III's description respects T-060's V3/C3 rungs:
#: a proof, machine-checked here with its review record pending, never a formal one.
PAPER_DESCRIPTIONS: dict[str, str] = {
    N11_LOWER_BOUNDS_EXPLAINER: (
        "How weighted points and 2-of-3 threshold atoms prove T-018, T-025 and T-026, "
        "s(11) >= 3.8264\u2026, with interactive figures."
    ),
    N11_THRESHOLD_BOUND_REVIEW: (
        "Explains Marc Leonard Overbeck\u2019s proof that s(11) > 31/8 (T-037): "
        "five-site k-of-m charges, k-of-m charges on shrunken parents with strict cores, and a "
        "reoptimized certificate over 12,028 angle rows."
    ),
    N11_OPTIMALITY_REVIEW: (
        "Explains Manasseh Ahmed\u2019s proof that Trump\u2019s packing is optimal, "
        "s(11) = 3.8770835\u2026 (T-060): construction, case exclusions, capture and "
        "local isolation."
    ),
    PACKING_METHODS: (
        "How seeds, search, local refinement and exact checks produce record upper bounds."
    ),
}

#: The first-principles tutorial's title, as its own H1 writes it in TUTORIAL.md.
TUTORIAL_TITLE = "Square Packing from First Principles"
TUTORIAL_ADVANCED_TITLE = "Square Packing, Search, and Proof"

#: Where each part of the series is served, under `papers/` by its slug
#: (`render_overview.paper_path`); each renderer's `SITE_PATH` is the same path from the
#: same slug.
LOWER_BOUNDS_PAPER = paper_path(N11_LOWER_BOUNDS_EXPLAINER)
THRESHOLD_BOUND_PAPER = paper_path(N11_THRESHOLD_BOUND_REVIEW)
OPTIMALITY_PAPER = paper_path(N11_OPTIMALITY_REVIEW)

#: The site's papers, in the order the Papers page shows them, one large card each
#: (`paper_cards`): the three parts of the n = 11 series in reading order, I, II, III,
#: each labelled by its part (`render_overview.PAPERS`, the one registry a new paper is
#: entered in), then the standalone methods paper and the two tutorials. Explanations
#: places the basic and advanced tutorials first, in its own Tutorial section; the
#: remaining papers retain the series' reading order.
PAPERS: tuple[Paper, ...] = (
    *(
        Paper(
            href=paper_path(record.slug),
            label=record.label,
            title=record.title,
            description=PAPER_DESCRIPTIONS[record.slug],
        )
        for record in PAPER_RECORDS
    ),
    Paper(
        href="tutorial.html",
        label="Tutorial",
        title=TUTORIAL_TITLE,
        description=("The problem, bounds, small examples, and how to read a packing result."),
    ),
    Paper(
        href="tutorial-advanced.html",
        label="Advanced tutorial",
        title=TUTORIAL_ADVANCED_TITLE,
        description=(
            "Linear programs, exact certificates, search, regularization, "
            "and global optimality proofs."
        ),
    ),
)
#: Each part of the series, whose card reads the same on the overview as on the Papers
#: page.
EXPLAINER = next(paper for paper in PAPERS if paper.href == LOWER_BOUNDS_PAPER)
THRESHOLD_REVIEW = next(paper for paper in PAPERS if paper.href == THRESHOLD_BOUND_PAPER)
OPTIMALITY = next(paper for paper in PAPERS if paper.href == OPTIMALITY_PAPER)


#: First site publications, independent of later tutorial revisions. The basic page
#: first shipped in Pages run 36833533118 (2026-10-01, source f9a3409f0); its manuscript
#: predates the website. The advanced page first shipped in run 38636016372
#: (2026-10-14, source 16ea3bd0606). Both runs successfully deployed these addresses.
TUTORIAL_FIRST_PUBLISHED = {
    "tutorial.html": date(2026, 10, 1),
    "tutorial-advanced.html": date(2026, 10, 14),
}


def article_header(
    title_html: str,
    published: date,
    *,
    eyebrow: str = "",
    metadata_html: str = "",
    extra_class: str = "",
) -> str:
    """A reading card's heading; title and optional metadata are already safe HTML."""
    label = f'<span class="site-card-label">{_esc(eyebrow)}</span>' if eyebrow else ""
    classes = "site-article-header" + (f" {_esc(extra_class)}" if extra_class else "")
    return (
        f'<header class="{classes}">{label}'
        f"<h3{headline_math_face(title_html)}>{title_html}</h3>"
        '<p class="site-article-date publication-date">'
        f'<time datetime="{published.isoformat()}">{long_date(published)}</time></p>'
        f"{metadata_html}</header>"
    )


def paper_first_published(paper: Paper) -> date:
    """Use the paper's first retained edition, never its current revision or site cut."""
    if paper.href in TUTORIAL_FIRST_PUBLISHED:
        return TUTORIAL_FIRST_PUBLISHED[paper.href]
    slug = Path(paper.href).stem
    return written_date(release.component_history(f"paper:{slug}")[-1].first_published)


def paper_cards(*, papers: Sequence[Paper] | None = None) -> str:
    """Same-tab reading cards with the shared article heading and original dates."""
    return _cards(
        [
            f'<a class="site-card site-card-link" href="{_esc(paper.href)}" '
            f'data-go="page" {_size_attribute(paper.size)}>'
            + article_header(
                tex_bounds(paper.title),
                paper_first_published(paper),
                eyebrow=paper.label,
            )
            + f'<span class="site-card-note">{tex_bounds(paper.description)}</span></a>'
            for paper in (PAPERS if papers is None else papers)
        ]
    )


def homepage_paper_cards() -> str:
    """Three starting points from the learning collections."""
    starting_points = (*PAPERS[-2:], PAPERS[0])
    return paper_cards(papers=starting_points)


#: The site's reading and working pages, as the overview's cards under The Squares
#: Project show them: the page, a label, its title, and one line on what a reader finds
#: there. Both are register prose, so a bound in either is written in ASCII
#: (`s(11) >= 3.8264…`) and set as math. The three parts of the n = 11 series stand
#: together, in reading order, each card in its paper's own words, as on the Papers page.
#: Every address is a full page the site serves, a paper's a directory below the root,
#: so its card links straight to it. The Frontier page's card is first, on a line of its
#: own (`SECTION_CARD_LINES`, `think-ns3d`): it stood in The Frontier Survey section,
#: beside a card to the recent cases, until the owner dropped that section on 2026-10-02
#: and moved the card to every case up here (`think-ec5k`), last of the five at first.
#: The Results page is reached from Recent Results, whose pointer is its own.
PAGES: tuple[tuple[str, str, str, str], ...] = (
    (
        "frontier.html",
        "Finite Frontier",
        "Every Case from n = 1 to 1,024",
        "Reported and verified bounds side by side, with their sources.",
    ),
    *((paper.href, paper.label, paper.title, paper.description) for paper in PAPERS[:-2]),
    (
        "tutorial.html",
        "Tutorial",
        TUTORIAL_TITLE,
        "The problem, bounds, small examples, and how to read a packing result.",
    ),
    (
        "workbench/",
        "Workbench",
        "Pack Squares by Hand",
        "Move squares yourself and watch the known packings.",
    ),
)


def page_cards() -> str:
    """One card per page of `PAGES`, at the section's declared size. Each card is the
    link itself and goes to its page in the same tab: the target is a full page the site
    serves, so no popover previews it (`link_card`, `new_tab=False`)."""
    return _cards(
        [
            link_card(
                href,
                label,
                tex_bounds(title),
                tex_bounds(note),
                size=SECTION_CARD_SIZES["pages"],
                new_tab=False,
            )
            for href, label, title, note in PAGES
        ],
        "pages",
    )


#: The representative packing retained by the site's social card.
HERO_CASE = 53
#: The homepage's native packing examples, in reading order.
HERO_CASES = (HERO_CASE,)


def hero() -> str:
    """The representative native packing with its shared case popover, drawn as its
    default picture in its canonical pose (`render_frontier_page.default_svg`)."""
    from devtools.render_case_pages import case_url  # noqa: PLC0415
    from devtools.render_frontier_page import default_svg  # noqa: PLC0415

    links = "".join(
        f'<a href="{case_url(n)}" data-case="{n}" '
        f'aria-label="The best packing known for {n} squares: packing and bounds">'
        f"{default_svg(n, units=1000)}</a>"
        for n in HERO_CASES
    )
    return (
        '<figure class="site-hero-figure"><div class="site-hero-packings">'
        f"{links}</div>"
        "<figcaption>Best known packing for 53 identical squares</figcaption>"
        "</figure>"
    )


def site_name(url: str) -> str | None:
    """A listed website's name, `None` for a repository on GitHub."""
    for address, name, _, _ in (*CATALOGUE_SITES, *OTHER_SITES):
        if address == url:
            return name
    return None


#: Favicons for other projects hosted off GitHub, saved here by host name
#: (`example.org.png`, `.svg` or `.ico`) and inlined, so the page fetches nothing.
PROJECT_FAVICONS = Path(__file__).resolve().parent / "overview" / "favicons"

#: Shared standard GitHub brand glyph, in the project-link icon role.
GITHUB_MARK = account_icon("github", class_name="site-link-icon")

#: Shared KPress external-link glyph where a source's saved favicon is unavailable.
WEB_MARK = account_icon("personal", class_name="site-link-icon")


_FAVICON_TYPES = {".png": "image/png", ".svg": "image/svg+xml", ".ico": "image/x-icon"}


def link_icon(url: str) -> str:
    """The mark beside a project's address: GitHub's for a GitHub URL, otherwise the
    site's own favicon where one is saved in `PROJECT_FAVICONS`, and the globe,
    `WEB_MARK`, where none is. None is saved yet: the hosts the cards for websites name
    refused this project's sessions when the cards were added (2026-10-05), and a page
    fetches nothing, so a favicon arrives only as a saved file."""
    host = (urlsplit(url).hostname or "").removeprefix("www.")
    if host == "github.com":
        return GITHUB_MARK
    for suffix, mime in _FAVICON_TYPES.items():
        path = PROJECT_FAVICONS / f"{host}{suffix}"
        if path.is_file():
            data = base64.b64encode(path.read_bytes()).decode("ascii")
            return (
                f'<img class="site-link-icon" src="data:{mime};base64,{data}" alt="" '
                'width="16" height="16">'
            )
    return WEB_MARK


def _breakable(address: str) -> str:
    """An address that may wrap after each slash rather than inside a name, and after
    the two slashes of an address it holds, an archived one's, not between them."""
    return "/<wbr>".join(_esc(part) for part in address.split("/")).replace(
        "/<wbr>/<wbr>", "//<wbr>"
    )


def link_card(
    url: str,
    label: str,
    value: str,
    note: str,
    *,
    hero: str = "",
    size: CardSize | None = None,
    new_tab: bool = True,
    foot: str = "",
    byline: str = "",
) -> str:
    """A card that is itself the link, with no popover: for a place whose address, or
    whose picture, is the whole of what a preview would say, and for a full page of this
    site, which needs no preview. It carries the label, the value and note, and `hero`
    heads it with a picture (`card_hero`). `size` is its width, as `card` takes it; left
    out, `card_size` chooses it from the value, the note and the address shown.

    A direct card opens its target in a new tab unless `new_tab` is false, so the page
    the reader chose it from stays where they left it: a poster's PDF, the film, a place
    off the site. A card for one of the site's own pages passes `new_tab=False` and
    navigates in the same tab, as the navigation bar does, and only a page the site
    serves may (`is_site_page`). Its corner icon is `data-go`'s (`card_kind`): the right
    arrow for a page or file of this site, the external arrow for a place off it. An
    address off the site is shown under the note beside the host's mark; a PDF is typed
    as one, so the browser opens it in place.

    `foot` is a closing line that holds links of its own, such as a project's tally of
    results. A link cannot hold a link, so a card with a foot is a box, `div.site-card`,
    holding the card's link (`site-card-main`, everything above the foot) and then the
    foot (`site-card-foot`), inside the one border. It sizes, washes and shows its
    corner icon as every card does (`site.css`). An optional HTML `byline` sits between
    the linked heading and the note, with independent links of its own; the source
    address remains a separate external link.
    """
    kind = card_kind(url)
    if not new_tab and not is_site_page(url):
        raise SystemExit(f"{url}: only a page of this site opens in the same tab")
    tab = ' target="_blank" rel="noopener noreferrer"' if new_tab else ""
    typed = ' type="application/pdf"' if url.endswith(".pdf") else ""
    address = ""
    address_value = ""
    source_label = ""
    if kind == "external":
        shown = url.removeprefix("https://").rstrip("/")
        if reference := parse_github_reference(url):
            icon = github_reference_icon(reference.kind, class_name="site-link-icon")
            address_value = f'{icon}<span class="site-card-url-text">#{reference.number}</span>'
            reference_kind = "issue" if reference.kind == "issue" else "pull request"
            source_label = (
                f' aria-label="GitHub {reference_kind} '
                f'{_esc(reference.repository)}#{reference.number}"'
            )
        else:
            address_value = (
                f'{link_icon(url)}<span class="site-card-url-text">{_breakable(shown)}</span>'
            )
        address = f'<span class="site-card-url">{address_value}</span>'
    heading = (
        f"{card_hero(hero) if hero else ''}"
        f'<span class="site-card-label">{_esc(label)}</span>'
        f'<span class="site-card-value"{headline_math_face(value)}>{value}</span>'
    )
    body = heading + f'<span class="site-card-note">{note}</span>' + address
    sized = _size_attribute(size, value, note, address)
    if byline:
        source = (
            f'<a class="site-card-url" href="{_esc(url)}"{source_label}{typed}{tab}>'
            f"{address_value}</a>"
            if address_value
            else ""
        )
        closing = f'<p class="site-card-foot">{foot}</p>' if foot else ""
        return (
            f'<div class="site-card site-card-footed" data-go="{kind}" {sized}>'
            '<div class="site-card-main">'
            f'<a class="site-card-link site-card-heading" href="{_esc(url)}"{typed}{tab}>'
            f'{heading}</a><p class="site-card-byline">{byline}</p>'
            f'{source}<span class="site-card-note">{note}</span></div>{closing}</div>'
        )
    if foot:
        return (
            f'<div class="site-card site-card-footed" data-go="{kind}" {sized}>'
            f'<a class="site-card-link site-card-main" href="{_esc(url)}"{typed}{tab}>'
            f'{body}</a><p class="site-card-foot">{foot}</p></div>'
        )
    return (
        f'<a class="site-card site-card-link" href="{_esc(url)}"{typed} data-go="{kind}" '
        f"{sized}{tab}>{body}</a>"
    )


#: Where a listed project's results are attributed under a bibliography key that the
#: source-coverage register ties to no repository of its own. The September 20 packet
#: of weighted certificates is two repositories under one key, Guzhou0806's R012 and
#: Mira's measure; Guzhou0806's is listed here, so the result registered from the packet
#: counts for it. The key of Burns's and Massaccesi's n = 17 bound names both authors
#: and both posts; reviewed roles separate Massaccesi's Results from Burns's Credits.
PROJECT_EXTRA_KEYS: dict[str, tuple[str, ...]] = {
    "https://github.com/Guzhou0806/n17-square-packing": (
        "[n17 weighted certificates 2026-09-20]",
    ),
    "https://sam-burns.com/posts/proposing-better-lower-bound-for-n17-square-packing/": (
        "[Burns\u2013Massaccesi n17]",
    ),
    "https://gus-massa.blogspot.com/2026/08/another-better-lower-bound-for-n17.html": (
        "[Burns\u2013Massaccesi n17]",
    ),
}

#: Where a listed website's results are cited under a bibliography venue of their own:
#: every key with that `venue` counts for it, so a result a later intake of the
#: catalogue registers counts without an edit here. The catalogue's own key, `[Kingbird]`,
#: is the baseline and attributes no result; each registered packing it carries has a
#: key of its own whose venue is the catalogue (T-088 and T-089).
SOURCE_VENUES: dict[str, str] = {KINGBIRD: "Squares in Squares"}

#: The source-coverage register: each source repository the record reviews, with the
#: bibliography key its results are attributed under, and the dated rows beyond the case
#: corpus (`beyond_horizon_claims`) that Recently Added lists.
SOURCE_COVERAGE = FRONTIER / "source-coverage.yaml"


def project_urls() -> tuple[str, ...]:
    """Every listed project's address, the websites' first, in the order
    `CATALOGUE_SITES`, `OTHER_SITES` and `OTHER_PROJECTS` write them, which is not the
    order the page shows them in (`listed_projects`)."""
    return (
        *(url for url, _, _, _ in (*CATALOGUE_SITES, *OTHER_SITES)),
        *(url for url, _, _ in OTHER_PROJECTS),
    )


def project_name(url: str) -> str:
    """A project as the Project filter names it: a website by its name, and a repository
    as its owner and repository, `evand/square-packing`, since three of the repositories
    are called `square-packing`."""
    return site_name(url) or urlsplit(url).path.strip("/")


def project_slug(url: str) -> str:
    """A project as the slug its results' rows carry (`data-project`) and a link names
    (`?project=`): its owner and repository in lower case, joined by a hyphen."""
    return re.sub(r"[^a-z0-9]+", "-", project_name(url).lower()).strip("-")


#: A gist's address at a pinned revision, `https://gist.github.com/<owner>/<id>/<sha>`:
#: the gist itself is the part before the revision.
_GIST_REVISION = re.compile(r"(https://gist\.github\.com/[\w.-]+/[0-9a-f]+)/[0-9a-f]{40}/?")


def source_repository(url: str) -> str:
    """A source's address as its repository's: a revision or a directory under it,
    `/tree/…`, names the same project, and a gist's revision names the gist."""
    if gist := _GIST_REVISION.fullmatch(url):
        return gist[1]
    return re.sub(r"/tree/.*", "", url).rstrip("/")


@cache
def project_source_keys() -> dict[str, frozenset[str]]:
    """Each listed project's bibliography keys: those the source-coverage register gives
    the sources at its address, those `PROJECT_EXTRA_KEYS` adds, and every key whose
    venue is the project's in `SOURCE_VENUES`. These keys establish source scope;
    reviewed author and credit roles separately decide primary Results and received Credits."""
    coverage = safe_load(SOURCE_COVERAGE.read_text(encoding="utf-8"))["sources"]
    bibliography = safe_load(BIBLIOGRAPHY.read_text(encoding="utf-8"))["sources"]
    keys: dict[str, set[str]] = {
        url: set(PROJECT_EXTRA_KEYS.get(url, ())) for url in project_urls()
    }
    listed = {source_repository(url): url for url in keys}
    for source in coverage:
        url = listed.get(source_repository(source["url"]))
        if url is not None and source.get("source_key"):
            keys[url].add(source["source_key"])
    for url, venue in SOURCE_VENUES.items():
        keys[url] |= {entry["key"] for entry in bibliography if entry.get("venue") == venue}
    return {url: frozenset(found) for url, found in keys.items()}


@cache
def _project_primary_ids() -> dict[str, frozenset[str]]:
    records, _ = _tally_records()
    authors = {resource.url: resource.profile_ids for resource in resources()}
    occurrences = occurrence_registry().occurrences
    return {
        url: frozenset(
            project_primary_results(authors.get(url, ()), keys, occurrences, records)
        )
        for url, keys in project_source_keys().items()
    }


def result_projects(result: Result) -> tuple[str, ...]:
    """Projects with reviewed primary authorship of this registered result."""
    return tuple(
        project_slug(url) for url, ids in _project_primary_ids().items() if result.id in ids
    )


def significance_levels() -> tuple[int, ...]:
    """The significance rubric's levels, the highest first: 5 down to 1."""
    return tuple(sorted((level for level, _ in rubric_levels()["S"]), reverse=True))


class Cited(NamedTuple):
    """One registered result as the projects' order reads it: its id, its S rung, the
    date its row shows, and the projects it is attributed to, by any hashable name."""

    id: str
    level: int
    dated: str
    projects: tuple[str, ...]


def project_tallies(
    projects: Sequence[str], results: Iterable[Cited], levels: Sequence[int]
) -> dict[str, ProjectTally]:
    """Use the shared distinct-result projection for every explicitly attributed project."""
    cited = list(results)
    measures = {result.id: (result.level, result.dated) for result in cited}
    return {
        project: tally_results(
            (result.id for result in cited if project in result.projects), measures, levels
        )
        for project in projects
    }


def project_order(tallies: dict[str, ProjectTally], names: dict[str, str]) -> list[str]:
    """The projects by the significance of the results the register cites from each (the
    owner, 2026-10-01): by how many stand at the highest level, then at the next, and so
    down the scale, more first at each, compared in that order, so any project with a
    result at a level stands before every project with none at it or above. Projects
    level on every count stand by their newest result, the most recent first, and then
    by name. A project with no registered result has every count at zero and no date, so
    it comes after all the others, by name."""

    def newest_first(dated: str) -> int:
        return -date.fromisoformat(first_day(dated)).toordinal() if dated else 0

    return sorted(
        tallies,
        key=lambda project: (
            tuple(-count for _, count in tallies[project].counts),
            newest_first(tallies[project].latest),
            names[project].lower(),
            project,
        ),
    )


def cited_results(overview: Overview) -> list[Cited]:
    """The register's results as `project_tallies` reads them: each with its S rung, the
    date its row shows (`Result.dated`, to the day) and the slugs of its projects."""
    return [
        Cited(
            result.id, significance(result), first_day(result.dated[1]), result_projects(result)
        )
        for result in overview.results
    ]


def repository_name(url: str) -> str:
    """A project's repository by its name alone."""
    return urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]


def project_headline(url: str) -> str:
    """A project card's headline: a website's name, or its repository's."""
    return site_name(url) or repository_name(url)


def headline_html(url: str) -> str:
    """`project_headline` as the card sets it: a website's name is prose, so a case it
    names (`n = 17`) is set as math; a repository's name is an identifier, set as it is."""
    name = site_name(url)
    return tex_bounds(name) if name else _esc(repository_name(url))


def _tallied(urls: Sequence[str], overview: Overview) -> dict[str, ProjectTally]:
    """Each project's reviewed primary results, with the shared significance ordering."""
    authors = {resource.url: resource.profile_ids for resource in resources()}
    records = tuple(result.record for result in overview.results)
    measures = {
        result.id: (significance(result), result.dated[1]) for result in overview.results
    }
    occurrences = occurrence_registry().occurrences
    return {
        url: tally_results(
            project_primary_results(
                authors.get(url, ()), project_source_keys().get(url, ()), occurrences, records
            ),
            measures,
            significance_levels(),
        )
        for url in urls
    }


def ranked_projects(overview: Overview) -> list[tuple[str, ProjectTally]]:
    """Every resource kind by descending S5-to-S1 counts, newest result, name and URL."""
    urls = project_urls()
    tallies = _tallied(urls, overview)
    names = {url: project_headline(url) for url in urls}
    return [(url, tallies[url]) for url in project_order(tallies, names)]


def listed_projects(overview: Overview) -> list[tuple[str, ProjectTally]]:
    """One significance order for catalogues, repositories and other source cards."""
    return ranked_projects(overview)


def results_filter_url(project: str, level: int | None = None) -> str:
    """The results page opened on one project's results, and on those at one S rung with
    `level`: the Project and At significance presets of the bar (`result_filters`). The
    page's own defaults hide no result, so the link clears nothing."""
    exact = "" if level is None else f"&s={level}"
    return f"{RESULTS_PAGE}?project={project}{exact}"


@cache
def _tally_records() -> tuple[tuple[Mapping[str, Any], ...], dict[str, tuple[int, str]]]:
    records = tuple(safe_load((FRONTIER / "results.yaml").read_text())["results"])
    measures = {
        str(record["id"]): (
            int(record["significance"]["score"]),
            str(
                (record.get("attribution") or {}).get("published")
                or record.get("established")
                or record["registered"]
            ),
        )
        for record in records
    }
    return records, measures


def project_tally(url: str, tally: ProjectTally) -> str:
    """Records, Results and Credits scoped to this project's explicit sources."""
    slug = project_slug(url)
    records, measures = _tally_records()
    authors = next(
        (resource.profile_ids for resource in resources() if resource.url == url), ()
    )
    associations = project_credit_associations(
        authors, project_source_keys().get(url, ()), occurrence_registry().occurrences, records
    )
    credit_markup = (
        TALLY_SEPARATOR
        + render_tally(
            tally_credits(associations, measures, significance_levels()), noun="credit"
        )
        if associations
        else ""
    )
    records_markup = record_tally(tally.results, measures, blank_zero=True)
    return (
        '<span class="site-credit-tally">'
        + (records_markup + TALLY_SEPARATOR if records_markup else "")
        + render_tally(
            tally,
            total_href=results_filter_url(slug) if tally.results else None,
            level_hrefs={level: results_filter_url(slug, level) for level, _ in tally.counts},
        )
        + credit_markup
        + "</span>"
    )


def project_author(author: str, *, current_profile: str | None = None) -> str:
    """Link a curated project byline to its uniquely evidenced public identity."""
    index = public_index()
    key = " ".join(author.split()).casefold()
    matches = profile_ids_for_byline(author, index)
    if not matches:
        return "By " + _esc(author)
    if len(matches) == 1 and key in index.personal_labels[matches[0]]:
        identifier = matches[0]
        if identifier == current_profile:
            return "By " + _esc(index.people[identifier].full_name)
        return (
            f'By <a href="profiles/{identifier}.html" data-profile-name="full">'
            f"{_esc(index.people[identifier].full_name)}</a>"
        )
    return "By " + link_prose(
        _esc(author), index=index, current_profile=current_profile, full_names=True
    )


def resource_byline(resource: Resource, *, current_profile: str | None = None) -> str:
    """Mixed proof/support contributors are explicit reviewed identities, not authors."""
    if resource.byline_label == "By":
        return project_author(resource.byline, current_profile=current_profile)
    names = public_index().people
    labels = [
        _esc(names[identifier].full_name)
        if identifier == current_profile
        else (
            f'<a href="profiles/{identifier}.html" data-profile-name="full">'
            f"{_esc(names[identifier].full_name)}</a>"
        )
        for identifier in resource.profile_ids
    ]
    return "Contributors: " + ", ".join(labels)


@cache
def _profile_resource_tallies() -> dict[str, ProjectTally]:
    """Compute the resource inventory's register projection once for complete profiles."""
    return dict(listed_projects(load_overview()))


def resource_card(
    resource: Resource, tally: ProjectTally, *, current_profile: str | None = None
) -> str:
    """One shared external-resource card in the directory and a credited person's profile."""
    url = resource.url
    return link_card(
        url,
        "Repository" if resource.kind == "repository" else "Website",
        _esc(resource.title) if resource.kind == "repository" else tex_bounds(resource.title),
        link_prose(
            tex_bounds(resource.description), current_profile=current_profile, full_names=True
        ),
        size=SECTION_CARD_SIZES["projects"],
        foot=f'<span class="site-project-tally">{project_tally(url, tally)}</span>',
        byline=(
            '<span class="site-project-author" data-contributor-plain>'
            + resource_byline(resource, current_profile=current_profile)
            + "</span>"
        ),
    )


def resource_cards(
    records: Sequence[Resource],
    *,
    overview: Overview | None = None,
    current_profile: str | None = None,
) -> str:
    """The same card grid and resource projection in the directory and profiles."""
    tallies = (
        _profile_resource_tallies() if overview is None else dict(listed_projects(overview))
    )
    by_url = {record.url: record for record in records}
    empty = ProjectTally((), tuple((level, 0) for level in significance_levels()), "")
    selected = {url: tallies.get(url, empty) for url in by_url}
    order = project_order(selected, {url: record.title for url, record in by_url.items()})
    return _cards(
        [
            resource_card(by_url[url], selected[url], current_profile=current_profile)
            for url in order
        ]
    )


def other_project_cards(overview: Overview) -> str:
    """The shared source cards in descending significance order across every kind."""
    by_url = {resource.url: resource for resource in resources()}
    return resource_cards(
        [by_url[url] for url, _ in listed_projects(overview)], overview=overview
    )


#: The page the atlas's film card opens: the film alone, at full size.
VISUALIZE_PAGE = "visualize.html"

#: The posters and film available from the homepage: where each
#: goes, the picture heading it (a file served beside the page), its label, value and
#: note. PDF cards also belong to Papers; the film opens Visualize.
ATLAS_CARDS: tuple[tuple[str, str, str, str, str], ...] = (
    (
        composite_pdf_name("known-best-1-100"),
        "known-best-1-100-card.png",
        "PDF",
        "n = 1 to 100",
        (
            "The first hundred, each labelled with its best-known side and, where the case is "
            "open, its strongest verified lower bound."
        ),
    ),
    (
        composite_pdf_name("known-best-1-324"),
        "known-best-1-324.png",
        "PDF",
        "n = 1 to 324",
        ("Every tracked case as its best-known packing, arranged in a triangle on one sheet."),
    ),
    (
        VISUALIZE_PAGE,
        "ascent-n1-324-poster.png",
        "Video",
        "The Ascent to n = 324",
        (
            "The atlas built one square at a time, each step naming the bound it reaches and "
            "its source. 8\u00a0m\u00a014\u00a0s."
        ),
    ),
)


#: The print sheets and the film are separate groups on the homepage.
PDF_CARD_SPECS = ATLAS_CARDS[:2]
VIDEO_CARD_SPEC = ATLAS_CARDS[2]

#: Optional third poster card covering n = 1 to 1,024, enabled only when a staged
#: poster directory (`--poster-1024-dir`) supplies the dated+hashed PDF and SVG/PNG.
PDF_1024_CARD_SPEC: tuple[str, str, str, str, str] = (
    poster_pdf_name(1024),
    "known-best-1-1024.png",
    "PDF",
    "n = 1 to 1,024",
    (
        "All 1,024 best-known square packings in a 32-row right-aligned triangle on one "
        "vector sheet."
    ),
)
#: Default intrinsic preview dimensions for `known-best-1-1024.png` (2400 px wide).
POSTER_1024_PREVIEW_DIMENSIONS: tuple[int, int] = (2400, 1708)


def poster_1024_pdf_name(poster_1024_dir: Path | None = None) -> str:
    """Resolve the dated+hashed PDF filename for a staged `1..1024` poster directory."""
    if poster_1024_dir is not None:
        receipt_path = poster_1024_dir / "poster-receipt.json"
        if receipt_path.is_file():
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            outputs = receipt.get("outputs") if isinstance(receipt, Mapping) else None
            pdf_meta = outputs.get("pdf") if isinstance(outputs, Mapping) else None
            file_name = pdf_meta.get("file") if isinstance(pdf_meta, Mapping) else None
            if isinstance(file_name, str) and file_name.endswith(".pdf"):
                return file_name
        matches = sorted(poster_1024_dir.glob("square-packings-1024-*.pdf"))
        if len(matches) == 1:
            return matches[0].name
    return PDF_1024_CARD_SPEC[0]


def _media_card_markup(spec: tuple[str, str, str, str, str], *, size: CardSize) -> str:
    href, hero, label, value, note = spec
    return link_card(href, label, tex_bounds(value), tex_bounds(note), hero=hero, size=size)


def _media_cards(specs: Sequence[tuple[str, str, str, str, str]]) -> str:
    """Direct media links with their existing thumbnails, labels and descriptions."""
    size = SECTION_CARD_SIZES["atlas"]
    return _cards([_media_card_markup(spec, size=size) for spec in specs])


def poster_1024_card(
    *,
    size: CardSize | None = None,
    poster_1024_dir: Path | None = None,
) -> str:
    """Direct PDF card for the optional staged `n = 1 to 1,024` vector poster."""
    from devtools.render_overview import image_dimensions  # noqa: PLC0415

    _default_href, hero, label, raw_value, raw_note = PDF_1024_CARD_SPEC
    href = poster_1024_pdf_name(poster_1024_dir)
    value = tex_bounds(raw_value)
    note = tex_bounds(raw_note)
    width, height = POSTER_1024_PREVIEW_DIMENSIONS
    if poster_1024_dir is not None:
        preview = poster_1024_dir / hero
        if preview.is_file():
            width, height = image_dimensions(preview)
    hero_html = (
        '<span class="site-card-hero">'
        f'<img src="{_esc(hero)}" alt="" width="{width}" height="{height}" '
        'loading="lazy" decoding="async"></span>'
    )
    heading = (
        f"{hero_html}"
        f'<span class="site-card-label">{_esc(label)}</span>'
        f'<span class="site-card-value"{headline_math_face(value)}>{value}</span>'
    )
    body = heading + f'<span class="site-card-note">{note}</span>'
    sized = _size_attribute(size or SECTION_CARD_SIZES["atlas"], value, note)
    return (
        f'<a class="site-card site-card-link" href="{_esc(href)}" type="application/pdf" '
        f'data-go="page" {sized} target="_blank" rel="noopener noreferrer">{body}</a>'
    )


def pdf_cards(
    *,
    include_1024: bool = False,
    poster_1024_dir: Path | None = None,
) -> str:
    """Poster PDF cards on `posters.html` (two tracked, plus optional 1..1,024 third card)."""
    if not include_1024:
        return _media_cards(PDF_CARD_SPECS)
    size = SECTION_CARD_SIZES["atlas"]
    return _cards(
        [
            *(_media_card_markup(spec, size=size) for spec in PDF_CARD_SPECS),
            poster_1024_card(size=size, poster_1024_dir=poster_1024_dir),
        ]
    )


def homepage_pdf_card(
    *,
    include_1024: bool = False,
    poster_1024_dir: Path | None = None,
) -> str:
    """The homepage's featured poster PDF card (`1 to 324` by default, or `1 to 1,024`)."""
    if include_1024:
        return _cards([poster_1024_card(size="large", poster_1024_dir=poster_1024_dir)])
    href, hero, label, value, note = PDF_CARD_SPECS[1]
    return _cards(
        [link_card(href, label, tex_bounds(value), tex_bounds(note), hero=hero, size="large")]
    )


def homepage_video(film_url: str) -> str:
    """The existing ascent film, started only through the reader's native controls."""
    return (
        '<figure class="site-film-frame site-homepage-film">'
        '<video class="site-film" controls playsinline preload="none" '
        f'width="1920" height="1080" poster="{VIDEO_CARD_SPEC[1]}" '
        'aria-label="The atlas built one unit square at a time, from n = 1 to n = 324.">'
        f'<source src="{_esc(film_url)}" type="video/mp4; codecs=&quot;avc1.640028&quot;">'
        f'<a href="{_esc(film_url)}">The film of the ascent from 1 to 324</a>.'
        "</video></figure>"
    )


def pdf_note(*, include_1024: bool = False) -> str:
    """Retained SVG/source links for the packing posters."""
    atlas = REPO / "packing" / "atlas" / "known-best"
    svg_links = (
        f'<a href="{branch_file(atlas / "known-best-1-100.svg")}">1 to 100</a>, '
        f'<a href="{branch_file(atlas / "known-best-1-324.svg")}">1 to 324</a>'
    )
    if include_1024:
        svg_links += ', <a href="known-best-1-1024.svg">1 to 1,024</a>'
    return (
        f'<p class="site-atlas-note site-navigation-copy">Each poster is also an SVG '
        f'({svg_links}), and the <a href="{branch_file(atlas / "README.md")}">atlas README</a> '
        "describes them all.</p>"
    )


#: The atlas grid's drawings, in units across the frame. One drawing serves the cell and
#: the popover, which shows it about four hundred pixels across: at 100 units the
#: rounding shows there as uneven gaps, and 400 costs about 26 kB more gzipped.
ATLAS_UNITS = 400

#: The film's panel labels, keyed by the composite record's badge (glyph, style): the
#: words `packages/workbench/src/view/facts.ts` draws under each badge (`BADGE_LABELS`).
FILM_BADGES: dict[tuple[str, str], str] = {
    ("O", "solid"): "optimal",
    ("=", "solid"): "exact",
    ("\u2248", "muted"): "numerical",
    ("R", "solid"): "rigid",
    ("R", "muted"): "rigid",
}

#: `side.display` and `lower.display` as the composite record writes them.
_FILM_DISPLAY = re.compile(r"^s\((\d+)\) ([=\u2264\u2265]) (.+)$")


def _film_value(display: str, n: int, relations: str) -> tuple[str, str]:
    match = _FILM_DISPLAY.match(display)
    if match is None or int(match[1]) != n or match[2] not in relations:
        raise SystemExit(f"n = {n}: the atlas figure's {display!r} is not s({n}) {relations}")
    return match[2], match[3]


def atlas_film_facts() -> list[dict[str, object]]:
    """What the ascent film's panel says about each case, n = 1 to 324, read as the film
    reads it (`packages/workbench/tools/workbench_tools/build_candidate.py`, `load_facts`
    and `load_citations`).

    From the atlas figure's record: the bound as one statement, its values as the record
    displays them, the badges, recency for any recent displayed contribution, and what
    is open (rigidity never is, as in the film). From `bound-citations.json`: the frontier
    record and each bound's source with this project's note.
    """
    import json  # noqa: PLC0415

    from devtools.build_bound_citations import corrects_tag  # noqa: PLC0415
    from devtools.overview_data import CITATIONS, COMPOSITE  # noqa: PLC0415

    figure = json.loads(COMPOSITE.read_text(encoding="utf-8"))["figure"]["entries"]
    cited = {
        entry["n"]: entry
        for entry in json.loads(CITATIONS.read_text(encoding="utf-8"))["citations"]["entries"]
    }
    facts: list[dict[str, object]] = []
    recent = recent_contributions_by_case()
    for entry in figure:
        n = entry["n"]
        relation, upper = _film_value(entry["side"]["display"], n, "=\u2264")
        lower = (
            _film_value(entry["lower"]["display"], n, "\u2265")[1]
            if entry["lower"]["shown"]
            else None
        )
        badges: list[list[str]] = []
        for badge in entry["badges"]:
            key = (badge["glyph"], badge["style"])
            if key not in FILM_BADGES:
                raise SystemExit(f"n = {n}: badge {key} is not one the film draws")
            style = "solid" if badge["glyph"] == "R" else badge["style"]
            badges.append([badge["glyph"], style, FILM_BADGES[key]])
        open_items: list[str] = []
        if entry["optimality"]["status"] == "open":
            open_items.append("optimality")
        if entry["exactness"]["state"] not in ("closed-form", "minimal-polynomial"):
            open_items.append("exact value")
        record = cited[n]
        # A lower bound standing in for a published result found unsound names that work,
        # `corrects Nagamochi 2005`, between its reference and its note (the owner,
        # 2026-10-02); it names outside work, never a correction to this register.
        citations = {
            bound: None
            if record.get(bound) is None
            else {
                "text": record[bound]["text"],
                "corrects": corrects_tag(record[bound].get("corrects")),
                "note": record[bound]["note"],
            }
            for bound in ("lower", "upper")
        }
        facts.append(
            {
                "n": n,
                "exact": relation == "=",
                "upper": upper,
                "lower": lower,
                "star": recent[n].any,
                "badges": badges,
                "open": open_items,
                "record": record["record"],
                "cite": citations,
            }
        )
    if [fact["n"] for fact in facts] != list(range(1, len(facts) + 1)):
        raise SystemExit("the atlas figure's entries are not n = 1, 2, 3 and on, in order")
    return facts


#: The directions of the site's one arrow (paper-design.md, Arrows): each is the one
#: drawing, `--site-arrow` in site.css, turned or mirrored by `data-arrow`.
#: The arrow's five directions, the double chevron's two (`double-down` to show more,
#: `double-up` to show less), and the down arrow onto a line for a download.
ARROW_DIRECTIONS = (
    "right",
    "left",
    "down",
    "up",
    "external",
    "double-down",
    "double-up",
    "download",
)


def arrow_icon(direction: str = "right") -> str:
    """The site's arrow pointing `direction`, as inline markup: an empty, hidden span that
    site.css paints with the one arrow drawing in the text colour. It is never a typed
    `→`: the site's text face has no arrow glyphs, and each browser fell back to a
    different font for them, so no two arrows matched."""
    if direction not in ARROW_DIRECTIONS:
        raise ValueError(f"unknown arrow direction {direction!r}")
    return f'<span class="site-icon-arrow" data-arrow="{direction}" aria-hidden="true"></span>'


#: The atlas's two views, in tab order: the key the block's `data-atlas-view` and the
#: address's `?atlas=` take, and the tab's label. The default is independent of tab
#: order; `overview/atlas-view.js` selects the view the address asks for.
ATLAS_VIEWS: tuple[tuple[str, str], ...] = (("grid", "Grid"), ("triangle", "Triangle"))
#: The view a plain address opens, also rendered in the first response.
ATLAS_DEFAULT = "triangle"
ATLAS_VIEW = ATLAS_DEFAULT

#: The atlas's four sizes of tile, in tab order: the key the block's `data-atlas-size`
#: and the address's `?size=` take, and the tab's short label, S, M, L and XL, each
#: named in full (`ATLAS_SIZE_NAMES`) by its tab's title and in its accessible name,
#: "Small (S)", which keeps the letter it shows (WCAG 2.5.3). Medium is the size the
#: atlas had before it offered a choice; Small is the rendered default, and a Triangle
#: that follows the scroll opens at XL. site.css scales a tile by each
#: (`--site-atlas-scale`), and `overview/atlas-view.js` rearranges the tiles for it
#: (think-ht8t, think-apqd).
ATLAS_SIZES: tuple[tuple[str, str], ...] = (
    ("small", "S"),
    ("medium", "M"),
    ("large", "L"),
    ("xlarge", "XL"),
)
ATLAS_SIZE_NAMES: dict[str, str] = {
    "small": "Small",
    "medium": "Medium",
    "large": "Large",
    "xlarge": "Extra large",
}

#: The size the page is rendered in.
ATLAS_SIZE = "small"

#: Drawing scale within each fixed tile slot, independent of layout and tile size.
ATLAS_SCALES: tuple[tuple[str, str], ...] = (
    ("fixed", "Fixed"),
    ("row", "Row"),
    ("global", "Global"),
)
ATLAS_SCALE = "row"
ATLAS_SCALE_DESCRIPTIONS = {
    "fixed": "Every enclosing square has the same display size.",
    "row": (
        "Actual enclosing side relative to its logical row's grid side, in either layout. "
        "Gray outlines show that grid-sized reference square for smaller containers."
    ),
    "global": (
        "Actual enclosing side relative to the largest side among the cases currently shown."
    ),
}

#: The id the script gives the box of tiles, which each view, size and scale tab controls.
ATLAS_PANEL = "atlas-cells"

#: The retained derived-layer index label, used to validate the selected drawings.
#: This provenance remains in the repository; the website uses the drawings directly.
ATLAS_REGULARIZED = "regularized"


def atlas_regularized() -> tuple[int, ...]:
    """The cases drawn from their regularized view: each whose default picture the view
    is (regularization policy, section 12; `devtools.default_drawings`), among the records
    the layer's index lists as regularized, whose views `devtools.render_regularized_atlas`
    has drawn.

    The sets are the index's and the record's, so a view the layer gains joins the atlas
    at the next render once it improves on its house drawing. A drawing the index does not
    ask for, or one it asks for that is not there, is a stale render, and the page is
    refused rather than drawn from it.
    """
    import json  # noqa: PLC0415

    from devtools import render_frontier_page as frontier  # noqa: PLC0415

    index = json.loads(frontier.REGULARIZED_INDEX.read_text(encoding="utf-8"))
    if index.get("label") != ATLAS_REGULARIZED:
        raise SystemExit(f"the regularized index labels its drawings {index.get('label')!r}")
    listed = tuple(sorted(e["n"] for e in index["entries"] if e["status"] == "regularized"))
    drawn = tuple(
        sorted(
            int(path.stem.removeprefix("n-"))
            for path in frontier.REGULARIZED_RENDERINGS.glob("n-*.svg")
        )
    )
    if drawn != listed:
        missing = sorted(set(listed) - set(drawn))
        extra = sorted(set(drawn) - set(listed))
        raise SystemExit(
            f"the regularized drawings are stale (missing {missing}, unexpected {extra}); "
            "run python -m devtools.render_regularized_atlas --update"
        )
    return tuple(n for n in listed if n in frontier.drawn_regularized())


@cache
def atlas_enclosing_sides(*, original: bool = False) -> dict[int, float]:
    """Actual enclosing sides of the selected drawings, independent of frontier bounds.

    `original` reads every current house witness for the comparison mode.
    House drawings use their canonical witness; a case drawn from its regularized view
    (`atlas_regularized`) uses its retained derived witness, whose certified side the
    renderer draws. Project the same scalar
    sources as the renderer to browser precision without changing the witnesses.
    The shared frame reader preserves algebraic coefficient vectors and their root
    declarations as one exact side, and is asked for the side alone
    (`build_known_best_atlas.side_from_witness`): reading every square's corners too,
    and every house witness once for each of the two modes, was 28 s of a first call
    here against 4 s now.
    """
    from devtools.build_known_best_atlas import side_from_witness  # noqa: PLC0415
    from devtools.render_regularized_atlas import (  # noqa: PLC0415
        regularized_entries,
        view_witness,
    )
    from sqpack.yamlio import load_yaml  # noqa: PLC0415

    def side_of(n: int, witness: dict) -> float:
        side = float(side_from_witness(witness).projected)
        if witness["n"] != n or not math.isfinite(side) or side <= 0:
            raise ValueError(f"n={n}: invalid atlas enclosing side {witness['side']!r}")
        return side

    if not original:
        # The selected drawings differ from the house ones only where a regularized
        # view is drawn, so every other side is the house reading, made once.
        drawn = set(atlas_regularized())
        views = {entry["n"]: entry for entry in regularized_entries() if entry["n"] in drawn}
        return {
            n: side_of(n, view_witness(views[n])) if n in views else side
            for n, side in atlas_enclosing_sides(original=True).items()
        }
    manifest = json.loads((REPO / "packing/atlas/known-best/manifest.json").read_text())
    return {
        entry["n"]: side_of(
            entry["n"],
            load_yaml((REPO / "packing" / entry["witness"]["path"]).read_text())["witness"],
        )
        for entry in manifest["atlas"]["entries"]
    }


@cache
def atlas_frame_fractions() -> tuple[float, float]:
    """The compact renderer's actual frame inset and span within its SVG viewport.

    Read the shared renderer's bounds so a Row reference coincides with a Fixed
    enclosing frame, including its viewBox margin, at any tile size.
    """
    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    svg = ET.fromstring(packing_svg(1, units=ATLAS_UNITS))
    left, top, width, height = map(float, svg.attrib["viewBox"].split())
    frame = svg.find("rect")
    if frame is None:
        raise ValueError("the compact atlas drawing has no enclosing frame")
    x, y, side, vertical = (float(frame.attrib[key]) for key in ("x", "y", "width", "height"))
    if width <= 0 or side <= 0 or width != height or side != vertical or x - left != y - top:
        raise ValueError("the compact atlas enclosing frame is not a centered square")
    return (x - left) / width, side / width


@cache
def atlas_frame_stroke_fraction() -> float:
    """The enclosing outline's width as a fraction of its SVG viewport."""
    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    svg = ET.fromstring(packing_svg(1, units=ATLAS_UNITS))
    frame = svg.find("rect")
    if frame is None:
        raise ValueError("the compact atlas drawing has no enclosing frame")
    return float(frame.attrib["stroke-width"]) / float(svg.attrib["viewBox"].split()[2])


@cache
def atlas_reference_stroke() -> str:
    """The compact renderer's enclosing outline stroke width, in SVG user units."""
    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    svg = ET.fromstring(packing_svg(1, units=ATLAS_UNITS))
    frame = svg.find("rect")
    if frame is None:
        raise ValueError("the compact atlas drawing has no enclosing frame")
    return frame.attrib["stroke-width"]


@cache
def atlas_reference_svg() -> str:
    """A Row reference with the same centered stroke as the packing renderer.

    Shared stroke width, stroke color, and fill live in `site.css` and on
    `.site-atlas-cells` (`--site-atlas-reference-stroke`), avoiding per-tile duplication
    while preserving the `<svg class="site-atlas-reference"><rect/></svg>` geometry
    contract (`test_overview.py`, `probes/site_atlas_views/reference.js`)."""
    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    svg = ET.fromstring(packing_svg(1, units=ATLAS_UNITS))
    frame = svg.find("rect")
    if frame is None:
        raise ValueError("the compact atlas drawing has no enclosing frame")
    for child in list(svg):
        if child is not frame:
            svg.remove(child)
    svg.set("class", "site-atlas-reference")
    for attr in ("fill", "stroke", "stroke-width"):
        frame.attrib.pop(attr, None)
    for attr in ("x", "y"):
        if frame.attrib.get(attr) == "0":
            frame.attrib.pop(attr, None)
    return ET.tostring(svg, encoding="unicode")


@cache
def atlas_frame_ink_inset() -> float:
    """The whitespace outside a compact drawing's enclosing outline, including stroke."""
    from devtools.render_frontier_page import packing_svg  # noqa: PLC0415

    svg = ET.fromstring(packing_svg(1, units=ATLAS_UNITS))
    left, _top, extent, _height = map(float, svg.attrib["viewBox"].split())
    frame = svg.find("rect")
    if frame is None:
        raise ValueError("the compact atlas drawing has no enclosing frame")
    return (float(frame.attrib["x"]) - left - float(frame.attrib["stroke-width"]) / 2) / extent


def _atlas_drawing(n: int, *, regularized: bool, side: float) -> str:
    """One lazy image, with current-source credit and the approved comparison pair.

    Every tile starts in Regularized mode, drawing its default picture in its canonical
    pose (`render_frontier_page.default_svg`; regularization policy, sections 12 and 13),
    and carries both drawings, so Original switches every tile to its house drawing as
    published, in its source's pose. `regularized` says whether the default picture is
    the case's regularized view, whose generator's credit the Regularized title adds;
    `side` is the default picture's. The Regularized title identifies a selected view,
    states when it keeps the house side and says when the canonical pose turns it."""
    from devtools import render_frontier_page as frontier  # noqa: PLC0415
    from devtools.build_bound_citations import load_case  # noqa: PLC0415
    from devtools.default_drawings import credit_line, regularized_defaults  # noqa: PLC0415
    from devtools.pictured_source import pictured_source_key  # noqa: PLC0415

    upper = load_case(n)["reported_upper_bound"]
    credit = html.unescape(frontier.credit(upper.get("found_by"), upper.get("found_year")))
    source = pictured_source_key(n, str(upper.get("source_key") or ""))
    attribution = [part for part in (credit, source) if part]
    original_credit = ", ".join(["Packing as published", *attribution])
    turned = [] if frontier.default_pose(n).identity else ["turned to its canonical pose"]
    label = "Packing as published"
    if regularized:
        label = "Regularized drawing"
        if regularized_defaults()[n]["side"]["against_house"] == "same":
            label += " at the published side"
    shown = ", ".join([label, *turned, *attribution])
    title = f"{shown}. {credit_line(n)}" if regularized else shown
    choices = (
        f' data-atlas-original-src="{frontier.drawing_path(n)}"'
        f' data-atlas-regularized-src="{frontier.drawing_path(n, regularized=True)}"'
        f' data-atlas-original-side="{atlas_enclosing_sides(original=True)[n]}"'
        f' data-atlas-regularized-side="{side}"'
        f' data-atlas-original-credit="{_esc(original_credit)}"'
        f' data-atlas-regularized-credit="{_esc(title)}"'
    )
    return (
        f'<img src="{frontier.drawing_path(n, regularized=True)}" width="{ATLAS_UNITS}" '
        f'height="{ATLAS_UNITS}" loading="lazy" decoding="async" '
        f'alt="Regularized packing of {n} unit squares" title="{_esc(title)}"{choices}>'
    )


def _atlas_cell(
    n: int,
    status: str,
    *,
    regularized: bool = False,
    recent: bool = False,
    side: float | None = None,
    grid_from: int | None = None,
    segment: PackingSegment | None = None,
) -> str:
    """A selected drawing and count, linking to its case record.

    The first retained grid packing in a square-bound row identifies its grid
    suffix for layout and accessibility. Derived drawing provenance stays in the atlas
    index. Case numbers keep ordinary ink.
    """
    from devtools.render_case_pages import case_url  # noqa: PLC0415

    row = math.isqrt(n - 1) + 1
    square = " data-atlas-square" if row * row == n else ""
    side = atlas_enclosing_sides(original=not regularized)[n] if side is None else side
    reference = " data-atlas-row-smaller" if side < row else ""
    first_grid = n == grid_from
    grid = " data-atlas-grid-from" if first_grid else ""
    relative_grid = (grid_from or (row - 1) ** 2 + 1) - (row - 1) ** 2
    position = (
        f' style="--r:{row};--c:{row * row - n};--g:{relative_grid};'
        f"--i:{n - (segment.first_n if segment else (row - 1) ** 2 + 1) + 1};"
        f"--o:{int(row > 1 and n == (row - 1) ** 2 + 1)};"
        f'--site-atlas-side:{side}"'
    )
    drawing = _atlas_drawing(n, regularized=regularized, side=side)
    needs_reference = bool(reference) or (
        regularized and atlas_enclosing_sides(original=True)[n] < row
    )
    meaning = f", first grid packing in row {row}" if first_grid else ""
    name = f"n = {n}, {_esc(status)}{meaning}"
    if recent:
        name += f", {NEW_RESULT}"
    return (
        f'<a class="site-atlas-cell" id="atlas-n-{n}" href="{case_url(n)}" data-case="{n}" '
        f'data-atlas-n="{n}" data-atlas-side="{side}"{square}{grid}{reference} '
        f'data-status="{_esc(status)}" aria-label="{name}"{position}>'
        f"{drawing}{atlas_reference_svg() if needs_reference else ''}"
        f'<span class="site-atlas-n">{n}</span></a>'
    )


def _atlas_tablist(
    choices: Sequence[tuple[str, str]],
    *,
    default: str,
    ids: str,
    data: str,
    classes: str,
    name: str,
    extra: str = "",
    descriptions: Mapping[str, str] | None = None,
    names: Mapping[str, str] | None = None,
    panel: str = ATLAS_PANEL,
) -> str:
    """One strip of the atlas's tabs: a tablist of buttons, `default` selected and the
    strip's one stop in the tab order, each controlling the static box of tiles. A tab
    with a description carries it as its `aria-description` and title; a tab whose label
    abbreviates a name (`names`) is named in full, its accessible name the name with the
    label it shows, "Small (S)", and its title the name."""

    def described(key: str, label: str) -> str:
        if names is not None:
            full = f"{names[key]} ({label})"
            return f' aria-label="{_esc(full)}" title="{_esc(names[key])}"'
        if descriptions is not None:
            text = _esc(descriptions[key])
            return f' aria-description="{text}" title="{text}"'
        return ""

    tabs = "".join(
        f'<button type="button" role="tab" id="{ids}-{key}" {data}="{key}" '
        f'aria-selected="{"true" if key == default else "false"}" '
        f'aria-controls="{panel}"{described(key, label)}'
        f"{'' if key == default else ' tabindex="-1"'}>"
        f"{_esc(label)}</button>"
        for key, label in choices
    )
    return (
        f'<div class="site-tabs site-chooser-small {classes}" role="tablist" '
        f'aria-label="{_esc(name)}" '
        f"{extra.rstrip()}>{tabs}</div>"
    )


def atlas_view_tabs(panel: str = ATLAS_PANEL) -> str:
    """The tabs over the atlas's tiles that choose its view, Grid or Triangle: the
    section tabs' strip (`.site-tabs`), but a tablist of two buttons that rearrange the
    one set of tiles in place, where the Visualize section's are links to two pages.

    Triangle is selected and is the only tab in the page's tab order; the arrow
    keys move between the two (`overview/atlas-view.js`). The strip is present in the
    first response.
    """
    return _atlas_tablist(
        ATLAS_VIEWS,
        default=ATLAS_VIEW,
        ids="atlas-view",
        data="data-atlas-tab",
        classes="site-atlas-views",
        name="Atlas layout",
        extra=f'data-atlas-views data-atlas-panel="{panel}" ',
        panel=panel,
    )


def atlas_drawing_tabs(panel: str = ATLAS_PANEL) -> str:
    """A page-local comparison, starting with the policy-selected default drawings.

    The strip is present and laid out in the first response, as the other choosers are:
    arriving `hidden` and revealed by `overview/atlas-view.js`, it wrapped the controls
    onto two more lines whenever a frame was painted before that script ran (think-pusk).
    A reader without scripting cannot use it, and the stylesheet hides it from them
    (`@media (scripting: none)`).
    """
    return _atlas_tablist(
        (("regularized", "Regularized"), ("original", "Original")),
        default="regularized",
        ids="atlas-drawing",
        data="data-atlas-drawing-tab",
        classes="site-atlas-drawings",
        name="Atlas drawings",
        extra="data-atlas-drawings ",
        descriptions={
            "regularized": "Cleaner drawings selected by the regularization policy.",
            "original": "Current packings as published.",
        },
        panel=panel,
    )


def atlas_size_tabs(panel: str = ATLAS_PANEL) -> str:
    """The tabs beside the view tabs that choose the size of the tiles, S, M, L and XL
    (think-ht8t, think-apqd): the view tabs' strip, a tablist of four buttons that resize
    the one set of tiles in place, in either view, each named in full by its title and
    its accessible name, "Small (S)", which keeps the letter it shows (WCAG 2.5.3). Small
    is selected and is the strip's one stop in the tab order; the arrow keys move between
    the four (`overview/atlas-view.js`). The strip is present in the first response."""
    return _atlas_tablist(
        ATLAS_SIZES,
        default=ATLAS_SIZE,
        ids="atlas-size",
        data="data-atlas-size-tab",
        classes="site-atlas-sizes",
        name="Atlas tile size",
        extra="data-atlas-sizes ",
        names=ATLAS_SIZE_NAMES,
        panel=panel,
    )


def atlas_scale_tabs(panel: str = ATLAS_PANEL) -> str:
    """Accessible drawing scale choices, with the reference side described per tab."""
    return _atlas_tablist(
        ATLAS_SCALES,
        default=ATLAS_SCALE,
        ids="atlas-scale",
        data="data-atlas-scale-tab",
        classes="site-atlas-scales",
        name="Atlas drawing scale",
        extra="data-atlas-scales ",
        descriptions=ATLAS_SCALE_DESCRIPTIONS,
        panel=panel,
    )


def atlas_range_tabs(
    panel: str = ATLAS_PANEL,
    *,
    default_max_n: int,
    available_max_n: int,
    stops: tuple[int, ...] = (324, 1024),
) -> str:
    """Interactive case-horizon chooser (1..324, 1..1024, etc.) when multiple stops exist.

    Returns an empty string when fewer than two stops fall within `available_max_n`,
    keeping the `n = 1..324` controls markup unchanged until extended data is wired.
    """
    if available_max_n < 1:
        raise ValueError(f"available_max_n must be >= 1, got {available_max_n}")
    effective_default = max(1, min(default_max_n, available_max_n))
    effective_stops = tuple(
        sorted(
            {stop for stop in stops if 1 <= stop <= available_max_n}
            | {effective_default, available_max_n}
        )
    )
    if len(effective_stops) <= 1:
        return ""
    tabs = "".join(
        f'<button type="button" role="tab" id="atlas-range-{stop}" '
        f'data-atlas-range-tab="{stop}" '
        f'aria-selected="{"true" if stop == effective_default else "false"}" '
        f'aria-controls="{panel}"'
        f"{'' if stop == effective_default else ' tabindex="-1"'}>"
        f"1\u2013{stop}</button>"
        for stop in effective_stops
    )
    return (
        f'<div class="site-tabs site-chooser-small site-atlas-ranges" role="tablist" '
        f'aria-label="Atlas range" data-atlas-ranges data-atlas-panel="{panel}">'
        f'<span class="site-atlas-control-label" aria-hidden="true">Range</span>'
        f"{tabs}</div>"
    )


def atlas_legend() -> str:
    """The web key explains angle colors and contact shades, one item per column."""
    from devtools.atlas_legend import LegendItem, atlas_color_items  # noqa: PLC0415
    from sqpack.render.color import square_fill_palette  # noqa: PLC0415
    from sqpack.render.model import RenderSpec  # noqa: PLC0415

    spec = RenderSpec(overlays=frozenset())
    palette = square_fill_palette(
        hue_count=spec.hue_count,
        shades_per_hue=spec.shades_per_hue,
        lightness_span=spec.shade_lightness_span,
    )

    def marker(item: LegendItem) -> str:
        swatches = []
        for index, value in enumerate(item.marker_values):
            fill = (
                palette[value][spec.shades_per_hue // 2]
                if item.marker == "angles"
                else palette[1][spec.shades_per_hue - 1 - value]
            )
            label = (
                item.marker_labels[index]
                if item.marker_labels
                else str(value)
                if item.marker == "shades"
                else ""
            )
            angle_label = (
                f' data-angle-label="{_esc(label)}"'
                if item.marker == "angles" and label
                else ""
            )
            swatches.append(
                f'<span class="site-atlas-swatch" data-value="{value}"{angle_label} '
                f'style="--site-atlas-swatch: {fill}">{_esc(label)}</span>'
            )
        return (
            f'<span class="site-atlas-swatches" aria-hidden="true">{"".join(swatches)}</span>'
        )

    columns = [
        '<span class="site-atlas-legend-column">'
        f'<span class="site-atlas-legend-item" data-atlas-legend-key="{item.key}">'
        f"{marker(item)} <span>{_esc(item.text)}</span></span></span>"
        for item in atlas_color_items()
    ]
    return (
        '<div class="site-atlas-legend" role="note" '
        f'aria-label="What a tile{APOSTROPHE}s colors mean" data-atlas-legend>'
        f"{''.join(columns)}</div>"
    )


def _atlas_rows() -> tuple[list[str], str, int]:
    """Canonical split rows, their drawing geometry, and max n for either Atlas surface.
    The geometry is the box of tiles' own style: whether the triangle's widest row, the
    last, keeps the extra gap before its grid suffix (`--site-atlas-extra`), the largest
    enclosing side of all, which Global scale draws against until the script counts the
    tiles shown (`--site-atlas-global-side`), the widest row's tile count
    (`--site-atlas-widest`), the shared reference stroke, and the drawing frame's
    fractions."""
    from devtools import render_frontier_page as frontier  # noqa: PLC0415

    cases = frontier.frontier_cases()
    tracked = {case["n"] for case in cases}
    regularized = atlas_regularized()
    if not set(regularized) <= tracked:
        untracked = sorted(set(regularized) - tracked)
        raise SystemExit(f"regularized views of untracked cases: {untracked}")
    manifest = json.loads((REPO / "packing/atlas/known-best/manifest.json").read_text())
    transitions = list(grid_transitions(manifest["atlas"]["entries"]))
    sides = atlas_enclosing_sides()
    by_n = {case["n"]: case for case in cases}
    recent = recent_contributions_by_case()
    rows: list[str] = []
    if not transitions:
        raise SystemExit("no atlas grid transitions found")
    merged_top = (
        (transitions[0], transitions[1])
        if (
            len(transitions) >= 2
            and transitions[0].row == 1
            and transitions[1].row == 2
            and transitions[0].non_grid.empty
            and transitions[1].non_grid.empty
        )
        else None
    )
    if merged_top is not None:
        first_t, second_t = merged_top
        top_groups: list[str] = []
        for transition in (first_t, second_t):
            segment = transition.grid
            cells = "".join(
                _atlas_cell(
                    n,
                    by_n[n]["status"],
                    regularized=n in regularized,
                    recent=recent[n].any,
                    side=sides[n],
                    grid_from=segment.first_n,
                    segment=segment,
                )
                for n in segment.numbers
            )
            top_groups.append(
                f'<div class="site-atlas-segment" data-atlas-segment="grid" '
                f'data-first-n="{segment.first_n}" data-stop-n="{segment.stop_n}" '
                f'style="--site-atlas-segment-count:{segment.count}">{cells}</div>'
            )
        rows.append(
            f'<div class="site-atlas-row" data-atlas-row="1" '
            f'style="--site-atlas-prefix-count:{first_t.grid.count};'
            f'--site-atlas-row-count:{first_t.grid.count + second_t.grid.count}">'
            f"{''.join(top_groups)}</div>"
        )
    remaining = transitions[2:] if merged_top is not None else transitions
    for transition in remaining:
        groups: list[str] = []
        for kind, segment in (("non-grid", transition.non_grid), ("grid", transition.grid)):
            cells = "".join(
                _atlas_cell(
                    n,
                    by_n[n]["status"],
                    regularized=n in regularized,
                    recent=recent[n].any,
                    side=sides[n],
                    grid_from=transition.grid.first_n,
                    segment=segment,
                )
                for n in segment.numbers
            )
            empty = " data-empty" if segment.empty else ""
            groups.append(
                f'<div class="site-atlas-segment" data-atlas-segment="{kind}" '
                f'data-first-n="{segment.first_n}" data-stop-n="{segment.stop_n}"{empty} '
                f'style="--site-atlas-segment-count:{segment.count}">{cells}</div>'
            )
        visual_row = transition.row - 1 if merged_top is not None else transition.row
        rows.append(
            f'<div class="site-atlas-row" data-atlas-row="{visual_row}" '
            f'style="--site-atlas-prefix-count:{transition.non_grid.count};'
            f'--site-atlas-row-count:{transition.non_grid.count + transition.grid.count}">'
            f"{''.join(groups)}</div>"
        )
    frame_inset, frame_span = atlas_frame_fractions()
    max_row = transitions[-1].row
    max_n = max(tracked)
    widest = max(2 * max_row - 1, min(4, max_n))
    has_extra = transitions[-1].has_irregular_prefix or (
        merged_top is not None and max_row <= 2
    )
    positions = (
        f"--site-atlas-extra:{int(has_extra)};"
        f"--site-atlas-global-side:{max(sides[n] for n in tracked)};"
        f"--site-atlas-widest:{widest};"
        f"--site-atlas-reference-stroke:{atlas_reference_stroke()}px;"
        f"--site-atlas-frame-inset:{frame_inset};--site-atlas-frame-span:{frame_span};"
        f"--site-atlas-ink-inset:{atlas_frame_ink_inset()}"
    )
    return rows, positions, max_n


def atlas_grid(
    *,
    homepage: bool = False,
    default_max_n: int | None = None,
    available_max_n: int | None = None,
    pose_bundle: str | None = None,
) -> str:
    """Every tracked case's known-best packing (`n = 1` to `324` in the static fallback,
    and up to `1,024` via compiled pose bundles), as a grid of drawings,
    each a link to its case record. With scripts, a cell opens the page's one case
    popover instead (`overview/case-popover.js`), which shows the case's record as its
    own page does: the visual summary, the drawing large and the bounds' number line,
    then the record's further data (`render_case_pages`, think-t21m).

    The block is rendered in the triangle view (`data-atlas-view`), under tabs that
    also offer the grid (`atlas_view_tabs`). Both views are one set of tiles: the triangle
    uses positions supplied by the static markup and stylesheet, so a tile's markup is
    the same in both.
    A perfect square's tile is marked `data-atlas-square`: it ends its row of the
    triangle, and is numbered at the same weight as every other tile. The
    block is rendered at the small size (`data-atlas-size`), under tabs beside the view
    tabs that make every tile smaller or larger (`atlas_size_tabs`), in either view.
    Scale changes only the drawing within each tile: Fixed gives every frame the
    same size; Row (the default) scales its actual side relative to its logical row's
    grid side; Global uses the largest currently shown actual enclosing side.
    Slots, number type and the grid separator stay fixed.

    Every case arrives as static markup with reserved, lazy-loaded SVG images, and both
    surfaces show all of them, with scripts or without. The homepage's copy is marked
    `data-atlas-preview`, which keeps its controls out of the address. An expander, "Show
    More" and "Show Less" under the tiles with the cases after the first hundred in a
    hidden box, stood here until 2026-10-22 (the owner). Ordinary links give readers
    without scripting all case records and the Finite Frontier. The atlas popover, filled
    by the script from a JSON of the film's facts, stood after the block until 2026-10-03;
    the case popover took its place.

    A case whose default picture is its regularized view (`atlas_regularized`) is drawn
    from it directly, and every other case from its house rendering: one tile a case,
    each in its canonical pose (flip regularization, section 13).
    Regularized is the initial drawing choice on each page, using only views that
    improve on their house drawings (regularization policy, sections 11 and 12).
    Original switches every tile to the current house packing as published, in its
    source's pose.
    The drawing choice stays local to the page. Drawing, Layout, Size and Scale strips and
    the key (`atlas_legend`) share the controls box (`.site-atlas-controls`) above the
    tiles.
    """
    from devtools.render_case_pages import case_popover  # noqa: PLC0415
    from devtools.site_horizons import resolve_page_horizon  # noqa: PLC0415

    panel = "homepage-atlas-cells" if homepage else ATLAS_PANEL
    preview = " data-atlas-preview" if homepage else ""
    home_class = " site-homepage-atlas" if homepage else ""
    rows, positions, max_n = _atlas_rows()
    horizon = resolve_page_horizon(
        "homepage" if homepage else "atlas",
        corpus_max_n=max_n,
        available_override=available_max_n,
    )
    effective_available = horizon.available_max_n
    effective_default = (
        max(1, min(default_max_n, effective_available))
        if default_max_n is not None
        else horizon.default_max_n
    )
    range_tabs = (
        atlas_range_tabs(
            panel,
            default_max_n=effective_default,
            available_max_n=effective_available,
            stops=horizon.range_stops,
        )
        if horizon.allow_toggle
        else ""
    )
    extra_cells_attrs = ""
    if effective_available > 324 or range_tabs:
        extra_cells_attrs += (
            f' data-atlas-default-max-n="{effective_default}"'
            f' data-atlas-available-max-n="{effective_available}"'
        )
    if pose_bundle is not None:
        extra_cells_attrs += f' data-atlas-pose-bundle="{_esc(pose_bundle)}"'
    # The triangle's one-line key ("Each row ends at a perfect square…") stood after the
    # tiles, and the line under the expander ("Every case from n = 1 to 324 is also in
    # the frontier survey, and each has a case record.") after that, until 2026-10-02
    # (the owner, think-l38m): each tile opens its case record, and the Frontier page is
    # a page card. The tiles end the block.
    fallback = (
        ""
        if homepage
        else '<noscript><p><a href="frontier.html">Every packing and bound in the finite '
        "frontier</a></p></noscript>"
    )
    return (
        f'<div class="site-wide site-atlas-grid{home_class}" data-atlas-view="{ATLAS_VIEW}" '
        f'data-atlas-size="{ATLAS_SIZE}" data-atlas-scale="{ATLAS_SCALE}" '
        f'data-atlas-drawing="regularized" data-atlas-grid{preview}>'
        '<div class="site-atlas-controls" data-atlas-controls>'
        f"{atlas_view_tabs(panel)}{atlas_size_tabs(panel)}{atlas_scale_tabs(panel)}"
        f"{atlas_drawing_tabs(panel)}{range_tabs}"
        f"{atlas_legend()}</div>"
        f'<div class="site-atlas-cells" id="{panel}" data-atlas-max-n="{effective_default}"'
        f'{extra_cells_attrs} style="{positions}">'
        f"{''.join(rows)}</div>{fallback}</div>{case_popover()}"
    )


@cache
def atlas_preview() -> str:
    """The same initial overview, controls and prepared case links as the Atlas page."""
    return atlas_grid(homepage=True)
