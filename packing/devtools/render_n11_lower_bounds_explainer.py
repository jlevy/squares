#!/usr/bin/env python3
"""Render the standalone explainer page for a retained fractional certificate.

The page carries one article per retained certificate and a picker to choose
between them, and every quantity each article states is read or derived from
its certificate file, so the page cannot drift from the bounds it explains.
When a rung moves, rerunning this is the whole update: no number is typed twice.

The prose is Markdown, in `templates/n11-lower-bounds-explainer-article.md`, and kpress renders
it: headings, lists, math and footnotes are the system's to emit, so the page cannot hand-roll a
footnote or a heading level that the design system would set differently. The HTML template
beside it is only the shell — head, the body wrapper, and the scripts — and the figures are raw
HTML blocks inside the Markdown, because a canvas, an SVG and a control panel are not things
Markdown expresses. `{{PLACEHOLDERS}}` are substituted before the Markdown is parsed, which is
what keeps a link destination a link destination.

The renderer returns a self-contained page for offline tools. Publication prepares its
math while those resources are inline, then links content-addressed stylesheets, fonts
and scripts under the site root. Typography follows the KPress design system.

The paper's slug is `n11-lower-bounds-explainer`, and that is its name everywhere: this
module, its templates, scripts and tests, and what it writes. Given the site's root
(`--site`), a render writes `papers/n11-lower-bounds-explainer.html` and `.md`, and
`render_n11_lower_bounds_explainer_pdf` draws the `.pdf` beside them. The atlas's files
that the page shows and links are the site's, shared with the overview and named in every
link preview, so they are written at the site's root and the page reaches them a level up.
Until 2026-10-01 the page was served at `explainer.html`, and before the overview took the
root, at the root itself; `render_overview` serves the first as a forwarder and forwards
the second's fragments.

Usage, from `packing/`:

    uv run --frozen --all-extras --group dev \\
        python -m devtools.render_n11_lower_bounds_explainer --prepare-math

Add `--check` to compare the prepared result with the existing publication artifact.

Font composition, loading, hydration, fallback, and print are documented in
`vendor/kpress/docs/project/architecture/arch-2026-09-08-font-and-math-loading.md`
(repository-relative). `prepare_n11_lower_bounds_explainer_math` owns this host's measured
geometry; the shared KPress runtime owns matching font metrics and per-formula readiness.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import re
import shutil
import struct
import sys
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from math import isqrt
from pathlib import Path
from typing import Any, Final, NamedTuple, TypedDict

from strif import atomic_output_file

from devtools import paper_front, paper_links, repo_links
from devtools.build_bound_citations import RECENT_SINCE
from devtools.build_composite_figure_data import load_record as load_figure_record
from devtools.measure_net_coarsening import largest_admissible_side
from devtools.migrate_math import plain
from devtools.profile_links import link_prose
from devtools.render_overview import (
    N11_LOWER_BOUNDS_EXPLAINER,
    NAVIGATION_SCRIPT,
    PAPER_TYPE_CSS,
    PAPERS_ROOT,
    SITE_NAV,
    SITE_NAV_CSS,
    SITE_URL,
    PageMeta,
    canonical_url,
    colophon_lines,
    favicon_html,
    head_tags,
    nav_html,
    paper_path,
)
from devtools.repo_links import repo_url
from devtools.site_icons import GITHUB_ICON_INPUTS
from devtools.site_navigation import breadcrumbs_html
from sqpack.fractional.certificate import (
    Certificate,
    closed_form_conditions,
    d4_images,
    verify,
)
from sqpack.fractional.model import Atom
from sqpack.fractional.sweep import minimum_covered_mass, weight_scale
from sqpack.probes import applied, probe
from sqpack.release import (
    EXPLAINER_FIRST_PUBLISHED,
    EXPLAINER_HISTORY,
    EXPLAINER_REVISED,
    EXPLAINER_VERSION,
    PUBLICATION_REVISION,
)
from sqpack.render.style import SQUARE_HUE_PALETTE
from sqpack.yamlio import safe_load

PACKING = Path(__file__).resolve().parents[1]
REPO = PACKING.parent
CASE = PACKING / "cases" / "n11_fractional_certificate"
THRESHOLD_CASE = PACKING / "cases" / "n11_threshold_certificate"
THRESHOLD_CERTIFICATE = THRESHOLD_CASE / "certificate.json"
THRESHOLD_FINE_CERTIFICATE = THRESHOLD_CASE / "certificate-191-50-net1440.json"
THRESHOLD_PROOF = THRESHOLD_CASE / "t-025-threshold-certificate-proof.md"
CURRENT_BOUND_RECORD = THRESHOLD_CASE / "t-026-dilation-limit-corollary.json"
T025_CLAIM = THRESHOLD_CASE / "t-025-verifiable-claim-191-50.md"
T026_CLAIM = THRESHOLD_CASE / "t-026-verifiable-claim-dilation-limit.md"
T026_REVIEW = REPO / "docs/project/reviews/review-2026-09-10-t025-t026-verifiable-claims.md"
# The registered result these certificates belong to, lowercased as a filename
# stem. `conventions.md` builds every case-local document name for a result from this
# id -- `t-018-proof-card.md`, `t-018-verifiable-claim-<bound>.md` -- so the id is
# written once here and the names are derived rather than typed. The published paper
# is not one of them: it is named by its slug (`SLUG`), as every paper on the site is.
RESULT_ID = "t-018"
TEMPLATES = Path(__file__).with_name("templates")
TEMPLATE = TEMPLATES / "n11-lower-bounds-explainer-shell.html"
PUBLICATION_STYLE = TEMPLATES / "paper-publication.css"
MARKDOWN = TEMPLATES / "n11-lower-bounds-explainer-article.md"
#: First-party classic scripts inlined by the shell. The HTML carries placeholders only;
#: these files are the sources Biome, ESLint and tsc check.
EXPLAINER_SCRIPTS = Path(__file__).with_name("n11-lower-bounds-explainer")
INLINE_SCRIPT_ASSETS = {
    "NATIVE_MATH_METRICS": EXPLAINER_SCRIPTS / "native-math-metrics.js",
    "RESERVE_MATH": EXPLAINER_SCRIPTS / "reserve-math.js",
    "KPRESS_CLIENT_SCRIPT": EXPLAINER_SCRIPTS / "kpress-client.js",
    "DIAGRAM_LABEL_SCRIPT": EXPLAINER_SCRIPTS / "diagram-labels.js",
    "EXPLAINER_PAGE_SCRIPT": EXPLAINER_SCRIPTS / "page.js",
    "CERTIFICATE_SCRIPT": EXPLAINER_SCRIPTS / "certificate.js",
    "FINISH_MATH": EXPLAINER_SCRIPTS / "finish-math.js",
    "SITE_EMBED": PACKING / "devtools" / "overview" / "embed.js",
    "SITE_THEME": PACKING / "devtools" / "overview" / "theme.js",
    "SITE_NAVIGATION": NAVIGATION_SCRIPT,
    "SITE_HEADROOM": PACKING / "devtools" / "overview" / "headroom.js",
    "SITE_TOOLTIPS": PACKING / "devtools" / "overview" / "rating-tooltips.js",
}
#: The browser code this module hands the page, one file each under `probes/`.
PROBES = Path(__file__).resolve().parent / "probes"
VERIFIER_CLAIM = CASE / "verify_claim.py"
#: The one-file checker pinned by digest to the headline certificate; the opening says
#: how long it is, so a reader knows the whole check is a short read before deciding
#: whether to make it.
PINNED_VERIFIER = CASE / "minimal_verify.py"
#: The site's root as this build writes it; the paper goes under `papers/` in it.
SITE = PACKING / "site"
#: The paper's slug, which names its page, its Markdown and its PDF.
SLUG = N11_LOWER_BOUNDS_EXPLAINER
#: Where the paper is served, from the site's root, and the way back up to the root.
SITE_PATH = paper_path(SLUG)
SITE_ROOT = PAPERS_ROOT
#: The page a render writes by default, and where every check reads it.
OUTPUT = SITE / SITE_PATH

# Four colors have to stay apart in the prover: the mass comfortably above the
# threshold, the mass near it, the mass below it (a region that never occurs
# inside the domain at a net direction), and the square the reader drags,
# which is an instrument rather than a measurement. All three data colors
# come from the project's own square-hue palette, asserted rather than indexed
# so a reordered palette fails here instead of quietly restyling the figure.
BELOW_ONE = "#e26e82"
NEAR_LIMIT = "#c9a13a"
for _colour in (BELOW_ONE, NEAR_LIMIT):
    assert _colour in SQUARE_HUE_PALETTE, f"{_colour} is no longer in the square-hue palette"

# ---------------------------------------------------------------------------
# Printing numbers.
#
# One rule, and the page keeps it everywhere: a value that has an exact decimal
# is printed in full, and a value that has none is marked as approximate where
# it stands. There is no third case, so there is no unmarked rounding, and a
# reader never has to guess whether a digit is the certificate's or the
# formatter's.
# ---------------------------------------------------------------------------

# The widest exact decimal the page prints before showing the rational instead.
# Every weight on both certificates is a whole multiple of 1/200000, so six
# places is what these values actually need; eight leaves a future certificate
# room without letting a long expansion through as a wall of digits.
MAX_EXACT_PLACES = 8

# How far a value with no exact decimal is carried before it is cut off. Seven
# keeps the two irrational bounds one digit past the six-place forms the
# literature quotes, so a reader can see which way the sixth place rounds.
APPROX_PLACES = 7

#: A covered mass this close to 1 is drawn as tight in Figure 5: the legend's percentage
#: and the heat map's threshold are both this one number.
TIGHT = Fraction(112, 100)


def terminating_places(value: Fraction) -> int | None:
    """The number of decimal places `value` needs written out, or None if it never ends.

    A fraction in lowest terms terminates exactly when its denominator is
    2^a * 5^b, and then it needs max(a, b) places and no fewer.
    """
    denominator = value.denominator
    twos = fives = 0
    while denominator % 2 == 0:
        denominator //= 2
        twos += 1
    while denominator % 5 == 0:
        denominator //= 5
        fives += 1
    return max(twos, fives) if denominator == 1 else None


def digits(value: Fraction, places: int) -> str:
    """`value` cut off after `places`, in integer arithmetic so nothing rounds."""
    scaled = abs(value.numerator) * 10**places // value.denominator
    body = str(scaled).rjust(places + 1, "0")
    text = body if places == 0 else f"{body[:-places]}.{body[-places:]}"
    return f"-{text}" if value < 0 else text


def exact_decimal(value: Fraction) -> str | None:
    """`value` written out in full, or None where no decimal of it is exact.

    None covers both a decimal that never terminates and one that terminates
    past `MAX_EXACT_PLACES`. Callers treat the two the same, because the
    rational form serves for both.
    """
    places = terminating_places(value)
    if places is None or places > MAX_EXACT_PLACES:
        return None
    return digits(value, places)


def decimal(value: Fraction) -> str:
    """`value` in full, or a refusal to render: this one never rounds.

    For the places the page asserts an equality — `s(11) >= 19/5 = 3.8` — where
    a rounded decimal would put a false statement on the page. A certificate
    whose bound or mass has no exact decimal fails the build here rather than
    being quietly shortened.
    """
    text = exact_decimal(value)
    if text is None:
        raise SystemExit(
            f"{value} has no exact decimal within {MAX_EXACT_PLACES} places, and the "
            "page states it as an equality; it cannot be printed as a decimal at all"
        )
    return text


def decimal_or_rational(value: Fraction) -> str:
    """`value` in full where it terminates, and as `n/d` where it does not.

    Both forms are exact, so neither carries a mark. The slash is the project's
    inline fraction; stacked fractions are for display math and the mass readout.
    """
    text = exact_decimal(value)
    return text if text is not None else f"{value.numerator}/{value.denominator}"


def truncated(value: Fraction, *, places: int = APPROX_PLACES, tex: bool = False) -> str:
    """`value` cut off after `places` and marked as cut off: `3.8770835…`.

    Cut off rather than rounded, which is what earns the ellipsis: every digit
    shown is a digit of the value, and the value goes on past the last of them.
    """
    return digits(value, places) + ("\\ldots" if tex else "…")


def nearly(text: str, *, tex: bool = False) -> str:
    """Mark an already-rounded number as approximate: `≈0.23%`.

    For a number no truncation can be claimed for: a percentage, cut to two
    figures because two figures are the point of one, and a value that reaches
    the page already rounded, which no formatter here can undo.
    """
    return f"\\approx {text}" if tex else f"≈{text}"


# The prior state of the case, which the page reports next to the new bound.
# Neither number is rational, so neither has an exact decimal and neither is
# ever printed bare. Both are carried to far more digits than the page shows,
# so that a difference of two of them is truncated once, where it is printed,
# rather than inheriting a rounding from a constant.
#
# Stromquist's bound is 2 + 4/sqrt(5), derived here from that closed form —
# which the page's own footer states — rather than typed: 4/sqrt(5) is
# sqrt(3.2), and 3.2 * 10^(2p) is a whole number, so an integer square root
# gives its first p digits exactly.
CARRIED_PLACES = 32
PRIOR_LOWER = 2 + Fraction(isqrt(32 * 10 ** (2 * CARRIED_PLACES - 1)), 10**CARRIED_PLACES)
PRIOR_SOURCE = "Stromquist 1984/2003"

# Trump's packing is an algebraic number, the root in this interval of the
# minimal polynomial the record cites (resources/web/kingbird-squares-in-squares.md).
# The digits come from the retained witness, witnesses/known-best/n-011.yaml,
# and are checked against that polynomial rather than trusted, because the page
# prints them and claims with an ellipsis that they are the root's own: the
# root lies between the constant and one unit in its last place above it.
BEST_PACKING = Fraction("3.87708359002281417730789706010096")
BEST_PACKING_POLYNOMIAL = (1, -20, 178, -842, 1923, -496, -6754, 12420, -6865)
BEST_SOURCE = "Trump 1979 packing"


def _polynomial(x: Fraction) -> Fraction:
    value = Fraction(0)
    for coefficient in BEST_PACKING_POLYNOMIAL:
        value = value * x + coefficient
    return value


_ULP = Fraction(1, 10**CARRIED_PLACES)
assert _polynomial(BEST_PACKING) < 0 < _polynomial(BEST_PACKING + _ULP), (
    "the best-packing constant is no longer a truncation of its own root"
)

PRIOR_YEAR = 2003
RESULT_YEAR = 2026
PRIOR_MEMO_YEAR = 1984

# Where the page sends a reader for more: the sources the n = 11 record cites
# (frontier/n-011.md, keys [Friedman DS7], [Kingbird] and [Stromquist 2003]) and
# the repository files behind the words, linked on `main`, the branch the page deploys
# from (`repo_links`). A permalink at the build commit was the rule until those links
# began to 404: a squash merge leaves the commit a page was built from on no branch.
# The certificate digests and the edition stamp identify the data; the committed claim
# documents still name the verifier at the edition's revision (`edition_file`), which
# is where a reported run's exact verifier is pinned (review of 2026-09-05, Finding 8).
PROBLEM_URL = "https://erich-friedman.github.io/papers/squares/squares.html"
BEST_URL = "https://kingbird.myphotos.cc/packing/squares_in_squares.html"
PRIOR_URL = "https://www.combinatorics.org/ojs/index.php/eljc/article/view/v10i1r8"
PRIOR_MEMO_URL = "https://walterstromquist.com/papers/squares3.pdf"
PRIOR_SIX_MEMO_URL = "https://walterstromquist.com/papers/squares1.pdf"
PRIOR_TEN_MEMO_URL = "https://walterstromquist.com/papers/squares2.pdf"
# Where the deploy serves this page: the GitHub Pages site for the repository, at
# the project subpath, with the trailing slash the directory URL actually resolves
# to. A link preview is the one part of the page that cannot be relative -- a
# crawler resolves `og:image` and `og:url` on its own machine, not against the
# document -- so the deployment's own address has to be stated somewhere, and that
# one place is `render_overview.SITE_URL`, imported above and read here under its name.
#: The page's own address: under `papers/`, by its slug. The atlas's files it shows and
#: links stay at the site's root, where the overview links them too.
PAGE_URL = SITE_URL + SITE_PATH
#: The atlas the Figure 2 caption sends a reader to browse, linked as a directory.
ATLAS = PACKING / "atlas" / "known-best"
BEST_RENDERING = ATLAS / "rendering" / "n-011.svg"
#: Who each bound is credited to, as the atlas stage prints it. Figure 3 reads the
#: current verified lower bound on s(11) and its credit here: the record's lower value is
#: the frontier record's `verified_lower_bound`, and `build_bound_citations --check` holds
#: the two together, so the figure moves when the register does.
BOUND_CITATIONS = ATLAS / "bound-citations.json"
FRONTIER_N11 = PACKING / "frontier" / "n-011.md"
OPTIMALITY_REVIEW = REPO / "docs/project/reviews/review-2026-09-29-n11-optimality.md"
KLEDDAMAG_REVIEW = REPO / "docs/project/reviews/review-2026-09-22-kleddamag-n11-mathematics.md"
# The atlas composite of every known-best packing, shown as Figure 2 and served
# beside the page rather than inlined: the PNG is the image, the PDF the link.
#: The composite travels with the page: the SVG the figure shows, the PDF it links for
#: print, and the PNG for a reader whose context cannot render the vector.
COMPOSITE_STEM = PACKING / "atlas" / "known-best" / "known-best-1-100"
#: The poster of the whole register, n = 1..324, published beside the figure since
#: 2026-09-07: the caption links its PDF, and the SVG and PNG travel with it so a reader
#: who follows the link to the vector is not sent back to the repository. It has no card
#: of its own; the link preview stays the figure's landscape crop.
POSTER_STEM = PACKING / "atlas" / "known-best" / "known-best-1-324"
#: The film's poster frame, published beside the figure since 2026-09-22 so the player
#: under it has something to show before anyone presses play. It is a frame of the film
#: itself -- n = 88, at 1280x720, the video's own 16:9 -- so the box the page reserves for
#: the poster is the box the video fills, and starting playback moves nothing. It lives
#: with the workbench, whose stage drew it, rather than in the atlas: the atlas directory
#: is a data path, and a file added there would move the version every artifact prints.
FILM_POSTER = REPO / "packages" / "workbench" / "assets" / "ascent-n1-100-poster.png"
#: The overview's film poster, the n = 1..324 film's n = 290 at the same 1280x720, since
#: 2026-09-30. The overview links the assets served beside the explainer by name rather
#: than publishing its own, so its poster travels here with the rest.
OVERVIEW_FILM_POSTER = FILM_POSTER.with_name("ascent-n1-324-poster.png")
COMPOSITE_ASSETS = (
    *(COMPOSITE_STEM.with_suffix(f".{ext}") for ext in ("svg", "png")),
    COMPOSITE_STEM.with_name("square-packings-100-2026-12-14-7477d6.pdf"),
    COMPOSITE_STEM.with_name(f"{COMPOSITE_STEM.name}-card.png"),
    *(POSTER_STEM.with_suffix(f".{ext}") for ext in ("svg", "png")),
    POSTER_STEM.with_name("square-packings-324-2026-12-14-7477d6.pdf"),
    FILM_POSTER,
    OVERVIEW_FILM_POSTER,
)
#: The full-canvas raster, which the published Markdown shows to a reader whose context
#: cannot render the vector. The 1x rather than the committed `@2x`: every consumer
#: downscales to 600px or less anyway, and the 2x would put another 1.2 MiB in the
#: deploy for resolution nothing displays.
COMPOSITE_PNG = COMPOSITE_STEM.with_suffix(".png")
#: The landscape crop of the composite the atlas builder writes: the top of the same
#: drawing with its current canvas width and a retained 1256-unit height. It was this
#: page's link preview until 2026-10-01, when every page of the site took the one card
#: (`render_overview.SOCIAL_CARD`); the overview's atlas card still shows it, so it is
#: still published beside the page.
COMPOSITE_CARD = COMPOSITE_STEM.with_name(f"{COMPOSITE_STEM.name}-card.png")
#: What Figure 2 is a picture of.
COMPOSITE_ALT = (
    "The best known packings of one through one hundred unit squares, in a ten-by-ten "
    "grid, each labelled with its best known upper bound and, where the value is still "
    "open, the strongest lower bound independently verified here"
)
VERIFIER = PACKING / "src" / "sqpack" / "fractional" / "certificate.py"
GENERATOR = PACKING / "src" / "sqpack" / "fractional" / "generate.py"
THIRDPARTY = CASE / "thirdparty" / "README.md"
THIRDPARTY_CERTIFICATE = THIRDPARTY.with_name("certificate.json")


def version_history_markdown() -> str:
    """The paper's own editions, newest first, each with the date it was first published
    and what changed in the paper: `sqpack.release.EXPLAINER_HISTORY`, not the site's
    record, which lists editions in which this paper did not change."""
    return paper_front.version_history_markdown(EXPLAINER_HISTORY)


def edition_file(path: Path) -> str:
    """The file's URL at the edition's pinned revision, for documents that are checked in.

    The verifiable-claim documents and the proof card are generated, committed, and
    compared byte for byte with a fresh render, and they are not site pages: each pins
    the verifier and the evidence a reported run used, so their links name
    `sqpack.release.PUBLICATION_REVISION`, a commit on `main` that each site edition
    used to move and that is frozen since site editions were retired on 22 October 2026
    (think-wdqo). Every link on the site itself names `main` (`repo_links`).
    """
    return repo_url(path, ref=PUBLICATION_REVISION)


def png_size(path: Path) -> tuple[int, int]:
    """The pixel dimensions in a PNG's IHDR, read from the file itself.

    `og:image:width` and `og:image:height` let a consumer reserve the card's box
    before it has fetched the image, and a pair that disagrees with the file is worse
    than none: the preview reflows, or is dropped. So the card's bytes are read for
    their size wherever the two are compared (`check_published_site`, the tests).
    """
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise SystemExit(f"{path} is not a PNG, so it has no size to read")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


# The certificates the page walks through, in tab order. The first is shown by
# default because it is the smaller one and its numbers are easier to follow;
# the headline bound is the largest outer side among them, whichever that is.
WALKTHROUGH = (CASE / "certificate-19-5.json", CASE / "certificate.json")

# Only the KaTeX faces this page can reach. The rest of the distribution's
# @font-face blocks are dropped rather than inlined; every one costs 30-40 KB.
KATEX_FACES = frozenset(
    {
        "KaTeX_AMS-Regular",
        "KaTeX_Caligraphic-Regular",
        "KaTeX_Main-Bold",
        "KaTeX_Main-Italic",
        "KaTeX_Main-Regular",
        "KaTeX_Math-Italic",
        "KaTeX_Size1-Regular",
        "KaTeX_Size2-Regular",
        "KaTeX_Size3-Regular",
        "KaTeX_Size4-Regular",
    }
)


# `page-reset.css` is not in kpress's DEFAULT_CSS_ASSETS: kpress inlines it
# separately, render-blocking, because it owns html/body for a standalone shell
# and an embedded fragment must not carry it. This page is standalone, so it
# goes first. The rest of the order is kpress's own, imported rather than
# copied, so a stylesheet added upstream is picked up here without an edit.
PAGE_RESET = "css/page-reset.css"


def kpress_static() -> Path:
    """The kpress distribution's static asset root.

    Imported inside the function rather than at module scope: this renderer is
    the only devtool that needs kpress, and a module-level import would make
    every other entry point in this package fail if it were ever absent.
    """
    try:
        import kpress.format as kpress_format  # noqa: PLC0415
    except ModuleNotFoundError:  # pragma: no cover - a dependency-group failure
        raise SystemExit(
            "kpress is not installed. Run with `--group dev`, which pins it."
        ) from None
    static = Path(kpress_format.__file__).parent / "static"
    if not (static / "katex" / "katex.min.js").is_file():
        raise SystemExit(f"kpress static assets are missing under {static}")
    return static


#: Where a stylesheet's faces go: given a face's file name and its bytes, the URL the
#: stylesheet names it by. `inline_face` makes the face a data URI, so the page that
#: carries the stylesheet fetches nothing; `site_assets.SiteAssets.face` writes it as a
#: content-hashed file beside the site's shared stylesheets, which every page links.
FaceSink = Callable[[str, bytes], str]


def inline_face(name: str, data: bytes) -> str:  # noqa: ARG001 - a `FaceSink`
    return f"data:font/woff2;base64,{base64.b64encode(data).decode()}"


def data_uri(path: Path) -> str:
    return inline_face(path.name, path.read_bytes())


#: A `@font-face` block, and a woff2 `url()` inside one, quoted or bare. kpress writes
#: `url("../fonts/x.woff2") format("woff2")`; the minified KaTeX bundle writes
#: `url(fonts/x.woff2)`; kpress's composite stylesheet reaches sideways into
#: `../katex/fonts/`. One resolver serves all three, against the directory the
#: stylesheet lives in, which is how a browser would resolve them.
FONT_FACE_BLOCK = re.compile(r"@font-face\s*\{[^}]*\}")
FONT_URL = re.compile(r"""url\(\s*(["']?)([^"')]+\.woff2)\1\s*\)""")


def inline_font_urls(css: str, stylesheet_dir: Path) -> str:
    """Rewrite every relative woff2 `url()` to a data URI, so the page fetches nothing:
    `resolve_font_urls` with `inline_face`."""
    return resolve_font_urls(css, stylesheet_dir, inline_face)


def resolve_font_urls(css: str, stylesheet_dir: Path, faces: FaceSink) -> str:
    """Rewrite every relative woff2 `url()` to the URL `faces` gives the face.

    Resolved against `stylesheet_dir`, the directory the stylesheet is served from,
    so a stylesheet's own relative references land where the browser would land.
    A reference that does not resolve to a file fails the render: an absent face
    would otherwise fall through to whatever the reader's machine supplies.
    """
    given: set[str] = set()

    def rewrite(match: re.Match[str]) -> str:
        target = match.group(2)
        if target.startswith(("data:", "http:", "https:", "/")):
            return match.group(0)
        path = (stylesheet_dir / target).resolve()
        if not path.is_file():
            raise SystemExit(f"{stylesheet_dir}: stylesheet names {target}, which is not there")
        url = faces(path.name, path.read_bytes())
        given.add(url)
        return f'url("{url}")'

    resolved = FONT_URL.sub(rewrite, css)
    # Every source a kept block names has to be one `faces` gave, not only the woff2
    # ones the rewrite recognises: a woff or ttf fallback that kpress or KaTeX added
    # would otherwise ship as a path beside a file that has no such neighbour.
    for block in FONT_FACE_BLOCK.findall(resolved):
        for source in re.findall(r"""url\(\s*["']?([^"')]+)""", block):
            if not source.startswith("data:") and source not in given:
                raise SystemExit(f"{stylesheet_dir}: a face still fetches {source}; inline it")
    return resolved


@cache
def print_sans_family() -> str:
    """The family kpress declares its static print instances under, quoted as CSS has it.

    Read from kpress's own generator rather than written down here, through
    `devtools.sans_instances`, which already loads that module by path. The family is
    kpress's to name -- it renamed it once, from `Source Sans 3` to `KPress Print Sans`,
    when the OFL's reserved name made a family of its own necessary -- and a literal on
    this side would have gone on pruning a family nothing declares, letting twelve
    faces of base64 into every copy of the page served, silently.

    Imported inside the function because `sans_instances` imports this module: the
    cycle is only a problem at import time, and deferring it also keeps this module
    loadable in a checkout whose kpress submodule is not initialised.

    Quoted, and compared whole: `"Source Sans 3 Variable"` is a different family and a
    different string, which is what lets one equality separate the screen's variable
    face from the print instances that stand in for it.

    The dependency this creates is worth stating, because it is on the repository and
    not on the package: the generator is `vendor/kpress/devtools/instance_sans.py`,
    which the kpress wheel does not ship, so this function -- and with it `kpress_css`
    and the whole page render -- needs the submodule checked out and not merely kpress
    installed. That is a contract the gitlink already holds, since every path here
    resolves kpress from `vendor/kpress` rather than from an index, and it is why a
    missing generator is reported as an uninitialised submodule. `think-y15p` asks kpress
    to export the family from the package, which would leave the generator as a
    fallback rather than the only source.
    """
    from devtools.sans_instances import print_family  # noqa: PLC0415

    return f'"{print_family()}"'


#: A `@font-face` block's family, in either of the two shapes kpress and KaTeX write.
FONT_FACE_FAMILY = re.compile(r"font-family:\s*(\"[^\"]+\"|[^;]+);")

#: An at-rule whose body is empty, which is what a `@media print` block is once its
#: faces have been pruned out of it, and a CSS comment.
_EMPTY_AT_RULE = re.compile(r"@[a-zA-Z-]+[^{}]*\{\s*\}")
_CSS_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)


def _print_sans_face(block: str) -> bool:
    """Whether a `@font-face` block is one of kpress's static print instances.

    Those exist so a printed page embeds a font rather than drawing outline paths, and
    they cover KPress's full weight range. This page uses the shared regular weight
    plus its own medium and bold, declared and checked in `devtools.sans_instances`.
    Unused instances cost 20 KB of base64 per face in the served page.
    `render_n11_lower_bounds_explainer_pdf` injects this page's own set
    into the loaded document instead, at the moment it prints it, which is why nothing
    about the served page or the screen changes.

    Judged on the family alone, so it holds however kpress reshapes the stylesheet:
    what must not reach the page is the family, wherever it is declared. PT Serif,
    LocalPunct, `Source Sans 3 Variable`, the KaTeX faces and `KPress Math Text` all
    name something else and are untouched.
    """
    family = FONT_FACE_FAMILY.search(block)
    return family is not None and family.group(1).strip() == print_sans_family()


def _declares_nothing(css: str) -> bool:
    """Whether a stylesheet still declares anything, once comments and empty rules go.

    `print-fonts.css` pruned of its faces is a comment and an `@media print` block with
    nothing in it. Neither draws anything, and emitting them would move the page's
    bytes for a file that contributes nothing to it. Nested empty rules are stripped
    until nothing more comes out, so an empty block inside an empty block goes too.
    """
    stripped = _CSS_COMMENT.sub("", css)
    while True:
        smaller = _EMPTY_AT_RULE.sub("", stripped)
        if smaller == stripped:
            return not stripped.strip()
        stripped = smaller


#: The mono face and the styles of it this page declares, the two publishing decisions
#: `kpress.format.assets` calls `mono_font` and `mono_weights`. Written here rather than
#: left to a default because this page inlines every face it names: kpress's own builds
#: link a woff2 and a browser downloads the styles it draws, so a declared-but-unused
#: style there costs a request nobody makes, while here it costs base64 in every copy of
#: the page ever served, whether or not a reader's screen ever asks for it.
#:
#: `planetaire` and not `system`, because `system` is the reader's machine: it is what
#: put `Menlo-Regular` in this project's PDF and `DejaVuSansMono` in the Linux one, and
#: the rule this page is held to (`docs/project/specs/active/plan-2026-09-07-math-text-face.md`)
#: is that every text run resolves to a face the page ships.
#:
#: All four styles, and not the one this page draws. Measured on the article: eleven code
#: spans, 179 characters, no fenced block and so no highlighted tokens, and none of them
#: inside a heading, a table, a `<strong>` or an `<em>`. kpress's own CSS sets no weight
#: or slant on `code` either -- `syntax.css` does, and every one of its rules is scoped to
#: a `.kpress-code` token that only a fenced block produces. The export agrees: it
#: embedded exactly one mono face, `Menlo-Regular`. A `regular`-only set would therefore
#: have carried every glyph this page draws, and kpress refuses it, because `syntax.css`
#: ships with the design system whether or not a document has a code block, and a browser
#: answers a style it was not given by shearing or emboldening the one it has. The refusal
#: is the right one and this page takes the four: the alternative that costs nothing is
#: `system`, which is the host font again. The price is stated in the plan's Font
#: Consistency section -- three styles of base64 for a page that draws none of them -- and
#: what it buys is that the page keeps no private list of which code may be bold, so an
#: article that adds a fenced block tomorrow gets a drawn face rather than a sheared one.
#:
#: One definition, two consumers, and that is deliberate. It is what `mono_css_assets` and
#: `mono_weights_rejection` are given, and it is what `shell_substitutions` stamps into
#: `data-kpress-mono-font` on `<html>` -- kpress's own switch, which the shell used to
#: carry as a literal. A literal is a second copy of a publishing decision: today the
#: `planetaire` value changes nothing, since it is kpress's default and only `system` has
#: a rule of its own, so a shell that had drifted to a stale or misspelled value would
#: have gone on rendering a page that looked right. Stamping it from here is what makes
#: the two move together, and the render refuses a shell placeholder with no value, so
#: dropping the key fails the build rather than the page.
MONO_FONT: Final = "planetaire"
MONO_WEIGHTS: Final = ("regular", "bold", "italic", "bold-italic")


def mono_stylesheets() -> tuple[str, ...]:
    """kpress's mono stylesheets for this page's settings, refused set and all.

    The names come from `mono_css_assets`, the same call `package_asset_manifest`
    makes, so this page links what a kpress build would link instead of keeping seven
    filenames of its own; and the settings go through `mono_weights_rejection` first,
    the same gate `format.mono_weights` and `RenderOptions` are held to, so a narrowed
    set fails the render here rather than shipping a page whose code is synthesized.
    That gate is the reason this function exists at all: nothing else on this side would
    notice, since a set kpress refuses still returns a perfectly good list of files.
    """
    from kpress.format.assets import mono_css_assets, mono_weights_rejection  # noqa: PLC0415

    rejection = mono_weights_rejection(MONO_WEIGHTS, mono_font=MONO_FONT)
    if rejection is not None:
        raise SystemExit(f"{Path(__file__).name}: {rejection}")
    return tuple(mono_css_assets(mono_font=MONO_FONT, mono_weights=MONO_WEIGHTS))


def kpress_css(static: Path, faces: FaceSink = inline_face) -> str:
    """The kpress design system as one stylesheet, its webfonts given their URLs by
    `faces`: inlined by default.

    Taken whole rather than reimplemented: the reading measure, the type ramp,
    the heading and list treatments, the color roles and both themes are the
    system's to define, and a page that re-declared a subset of them would drift
    from it silently. This page adds only what kpress has no component for.

    The mono stylesheets follow the defaults, which is where kpress's own manifest
    puts them, and they are the one part of the list this page chooses rather than
    imports: `DEFAULT_CSS_ASSETS` names no face for the family `style-tokens.css`
    leads the mono stack with, so a page that took only that constant would name
    `Planetaire Mono Text`, declare nothing under it, and draw code from the reader's
    machine while looking as though it had adopted the face.
    """
    from kpress.format.assets import DEFAULT_CSS_ASSETS  # noqa: PLC0415

    parts = []
    for name in (PAGE_RESET, *DEFAULT_CSS_ASSETS, *mono_stylesheets()):
        css = (static / name).read_text(encoding="utf-8")
        pruned = FONT_FACE_BLOCK.sub(
            lambda match: "" if _print_sans_face(match.group(0)) else match.group(0), css
        )
        # A stylesheet the prune empties carries nothing into the page, so it does not
        # enter it at all, not even as its own comment marker. That is what makes the
        # rendered page's bytes the same before and after kpress registers
        # `print-fonts.css`: the file arrives, and the page does not move.
        if _declares_nothing(pruned):
            continue
        parts.append(f"/* kpress: {name} */")
        # Each stylesheet resolves its own references, from its own directory, so
        # a kpress stylesheet added outside `css/` would still find its faces.
        parts.append(resolve_font_urls(pruned, (static / name).parent, faces))
    from devtools.site_icons import github_link_css  # noqa: PLC0415

    parts.append(github_link_css())
    return "\n".join(parts)


def theme_bootstrap(static: Path) -> str:
    """kpress's pre-paint theme resolution, so light and dark match the system."""
    return (static / "js" / "theme-bootstrap.js").read_text(encoding="utf-8")


# The two kpress behaviors this page borrows — hover previews for footnotes and
# the copy button on a code block — live in six ES modules, listed here in
# dependency order: each may import only from the ones before it. The page
# cannot load them as modules — an inline `<script type="module">` would fetch
# `./viewport.js` and its siblings at view time, which is the one thing this
# page refuses — so they are flattened into a single classic script sharing one
# function scope. The flattening is checked rather than assumed: every rule
# below fails the render, so a kpress upgrade that reshapes these modules
# breaks the build instead of quietly shipping previews that never appear.
KPRESS_MODULES = (
    "icons.js",
    "viewport.js",
    "overlay.js",
    "runtime.js",
    "tooltips.js",
    "code-copy.js",
)

# The only two module forms the flattener can rewrite: a named import from a
# sibling in that list, and an `export` prefixed to a declaration. Everything
# else — `export default`, `export { a, b }`, `export *`, a default or namespace
# import, an aliased binding — fails to match, and a failure to match is a build
# error rather than a silent drop.
_IMPORT_STATEMENT = re.compile(r"^import\b[^;]*;", re.MULTILINE)
_NAMED_IMPORT = re.compile(r'import \{ ?([^}]*?) ?\} from "\./([A-Za-z0-9_.-]+)";')
_JS_NAME = re.compile(r"[A-Za-z_$][\w$]*")
_EXPORT_LINE = re.compile(r"^export\b.*$", re.MULTILINE)
_EXPORT_DECLARATION = re.compile(
    rf"export (?:async )?(?:function|const|let|var|class) ({_JS_NAME.pattern})\b"
)
_EXPORT_PREFIX = re.compile(
    r"^export (?=(?:async )?(?:function|const|let|var|class) )", re.MULTILINE
)
_TOP_LEVEL_DECLARATION = re.compile(
    rf"^(?:async )?(?:function|const|let|var|class) ({_JS_NAME.pattern})\b", re.MULTILINE
)
# Module-only constructs a flat classic script cannot carry. Top-level `await`
# is the sharp one: inside the wrapper's plain arrow function it is a syntax
# error, so the page would die at parse rather than degrade. A dynamic
# `import()` parses but would fetch at view time, against the page's own URL.
# These are textual scans over comments as well as code, so they are written
# literally — `import\s*\(` matched the phrase "register at import (no DOM
# work)" in runtime.js's header comment.
_MODULE_ONLY = (
    (re.compile(r"\bimport\.meta\b"), "import.meta"),
    (re.compile(r"\bimport\("), "a dynamic import()"),
    (
        re.compile(r"^(?:await\b|(?:const|let|var) [^;]*?\bawait\b)", re.MULTILINE),
        "top-level await",
    ),
)

# The three names the shell's epilogue reaches for, and the module each is
# kpress's public API from. Checked against what that module exports rather than
# against what it happens to declare: an upstream that stops exporting one of
# these is retiring it, whatever the flattened scope would still resolve.
KPRESS_API = {
    "runtime.js": "behaviors",
    "tooltips.js": "initKpressTooltips",
    "code-copy.js": "initKpressCodeCopy",
}

# The checked script file is valid on its own because this is a function call. At render
# time the call is replaced by the flattened module declarations, inside the file's IIFE.
CLIENT_PLACEHOLDER = "__SQUARES_KPRESS_CLIENT_JS__();"


def kpress_client_modules(modules: Sequence[str] = KPRESS_MODULES) -> str:
    """The modules the shell's comment names as the client script's sources, in order."""
    return ", ".join(f"js/{name}" for name in modules)


def client_script_frame(frame: Path | None = None) -> tuple[str, str]:
    """The checked script asset around the sentinel where flattened modules land.

    The whole asset is read so the closing-tag guard below also checks the frame around
    the generated bundle.
    """
    frame = frame or INLINE_SCRIPT_ASSETS["KPRESS_CLIENT_SCRIPT"]
    source = frame.read_text(encoding="utf-8")
    if source.count(CLIENT_PLACEHOLDER) != 1:
        raise SystemExit(f"{frame.name} must carry {CLIENT_PLACEHOLDER} exactly once")
    at = source.index(CLIENT_PLACEHOLDER)
    after = at + len(CLIENT_PLACEHOLDER)
    return source[:at], source[after:]


def kpress_client_js(
    static: Path,
    *,
    modules: Sequence[str] = KPRESS_MODULES,
    api: Mapping[str, str] = KPRESS_API,
    frame: Path | None = None,
) -> str:
    """kpress's client modules inside the checked classic-script frame.

    The explainer's modules and frame by default; the site's report pages pass their
    own (`render_overview.kpress_client_script`). Concatenates `modules` in order,
    dropping the imports (every name they bind is already in scope by the time it is
    used) and the `export` keyword. The
    checked asset writes the rest of the script around one sentinel: the IIFE the modules
    share and the epilogue that exposes the two boots. Refuses to produce a
    bundle it cannot vouch for: an import or export form it does not rewrite, an
    imported name the source module no longer exports, a module-only construct, a
    `KPRESS_API` name that is gone, two modules declaring the same top-level name —
    which sharing one scope would silently resolve to whichever came last — or a
    `</script` anywhere in the generated program, including its checked frame.
    """
    exported: dict[str, set[str]] = {}
    declared: dict[str, str] = {}
    parts: list[str] = []

    for name in modules:
        path = static / "js" / name
        if not path.is_file():
            raise SystemExit(f"kpress has no js/{name}; the client modules have moved")
        source = path.read_text(encoding="utf-8")

        names: set[str] = set()
        for line in _EXPORT_LINE.findall(source):
            match = _EXPORT_DECLARATION.match(line)
            if match is None:
                raise SystemExit(
                    f"js/{name}: cannot flatten `{line[:60]}`; "
                    "only `export <declaration>` is rewritten"
                )
            names.add(match.group(1))
        if not names:
            raise SystemExit(f"js/{name} exports nothing; the module shape has changed")
        exported[name] = names

        for statement in _IMPORT_STATEMENT.findall(source):
            flat = " ".join(statement.split())
            match = _NAMED_IMPORT.fullmatch(flat)
            if match is None:
                raise SystemExit(
                    f"js/{name}: cannot flatten `{flat[:60]}`; "
                    'only `import {…} from "./sibling.js"` is rewritten'
                )
            origin = match.group(2)
            if origin not in exported:
                raise SystemExit(
                    f"js/{name} imports from {origin}, which is not bundled before it"
                )
            for binding in match.group(1).rstrip(",").split(","):
                symbol = binding.strip()
                if not _JS_NAME.fullmatch(symbol):
                    raise SystemExit(f"js/{name}: cannot flatten the import binding `{symbol}`")
                if symbol not in exported[origin]:
                    raise SystemExit(f"js/{name} imports {symbol}, which js/{origin} lost")

        body = _EXPORT_PREFIX.sub("", _IMPORT_STATEMENT.sub("", source))
        stray = _EXPORT_LINE.search(body)
        if stray is not None:
            raise SystemExit(f"js/{name}: `{stray.group()[:60]}` survived the export rewrite")
        for pattern, label in _MODULE_ONLY:
            if pattern.search(body):
                raise SystemExit(
                    f"js/{name} uses {label}, which a flattened script cannot carry"
                )

        for match in _TOP_LEVEL_DECLARATION.finditer(body):
            symbol = match.group(1)
            owner = declared.setdefault(symbol, name)
            if owner != name:
                raise SystemExit(
                    f"js/{name} declares `{symbol}`, which js/{owner} also declares; "
                    "one scope cannot hold both"
                )
        parts.append(f"/* kpress: js/{name} */\n{body.strip()}\n")

    for module, wanted in api.items():
        if wanted not in exported.get(module, frozenset()):
            raise SystemExit(
                f"js/{module} no longer exports `{wanted}`; the page cannot boot it"
            )

    bundle = "\n".join(parts)
    before, after = client_script_frame(frame)
    element = (
        before.replace("{{KPRESS_CLIENT_MODULES}}", kpress_client_modules(modules))
        + bundle
        + after
    )
    if re.search(r"</script", element, re.IGNORECASE):
        raise SystemExit(
            "the kpress client script carries `</script`, in a module or in its checked "
            "frame; it cannot be inlined"
        )
    return element


def icon_sprite(static: Path) -> str:
    """kpress's icon sprite, which its chrome references by fragment.

    The copy button's glyph is a `<use href="#kpress-icon-copy">`, so the sprite
    has to be in the document for the control to have a face at all; kpress's own
    renderer inlines it once per document and this does the same. It is hidden,
    costs 5 KB, and referencing a fragment rather than a file is what keeps the
    button drawn under a strict content-security policy.
    """
    sprite = (static / "icons" / "icons.svg").read_text(encoding="utf-8")
    if "kpress-icon-copy" not in sprite:
        raise SystemExit("kpress's icon sprite has no copy glyph; the button would be blank")
    return sprite


#: The KaTeX face under each slot of kpress's `KPress Math Text` composite, the family
#: that draws the letters and digits of mathematics from the reading face (kpress:
#: `katex/katex-text-face.css`). A slot's reading-face block names no KaTeX face, so
#: its reachability is its KaTeX partner's: the page sets nothing in bold italic, and
#: the PT Serif Bold Italic copy goes with `KaTeX_Math-BoldItalic`.
COMPOSITE_SLOT_FACES = {
    ("normal", "400"): "KaTeX_Main-Regular",
    ("italic", "400"): "KaTeX_Math-Italic",
    ("normal", "700"): "KaTeX_Main-Bold",
    ("italic", "700"): "KaTeX_Math-BoldItalic",
}

_WEIGHT_TOKENS = {"normal": "400", "bold": "700"}


class Composite(NamedTuple):
    """One of kpress's math text composites, as the prune and its staleness guard read it.

    `slots` is the KaTeX face under each style-and-weight slot; `drawn` is the subset of
    those slots this page can reach; `blocks` is how many `@font-face` rules kpress
    declares for the family, which is what the guard holds the copy to.
    """

    slots: Mapping[tuple[str, str], str]
    drawn: frozenset[tuple[str, str]]
    blocks: int


@cache
def math_composites() -> Mapping[str, Composite]:
    """Reachable slots by exact family, using KPress's generated regular weight.

    Each slot has a Latin and a Greek face; sans also has a static print face.
    Keep upright bold for the saved sans-prose preference's bold D expressions.
    Unused slots cost another 20-40 KB of inlined fonts, so prune by weight/style.
    Loading the generator here preserves imports before a submodule is initialized.
    """
    from devtools.sans_instances import generator  # noqa: PLC0415

    regular = str(generator().REGULAR_WEIGHT)
    sans_slots = {
        ("normal", regular): "KaTeX_Main-Regular",
        ("italic", regular): "KaTeX_Math-Italic",
        ("normal", "650"): "KaTeX_Main-Bold",
        ("italic", "650"): "KaTeX_Math-BoldItalic",
    }
    return {
        "KPress Math Text": Composite(
            slots=COMPOSITE_SLOT_FACES,
            drawn=frozenset(COMPOSITE_SLOT_FACES),
            blocks=2 * len(COMPOSITE_SLOT_FACES),
        ),
        "KPress Math Text Sans": Composite(
            slots=sans_slots,
            drawn=frozenset({("normal", regular), ("italic", regular), ("normal", "650")}),
            blocks=3 * len(sans_slots),
        ),
    }


def _face_family(block: str) -> str | None:
    """The family a `@font-face` block declares, unquoted, or `None` when it names none."""
    family = FONT_FACE_FAMILY.search(block)
    return None if family is None else family.group(1).strip().strip('"')


def _composite_slot(block: str) -> tuple[str, str]:
    """The style-and-weight slot a composite's `@font-face` block belongs to."""
    style = re.search(r"font-style:\s*([a-z]+)", block)
    weight = re.search(r"font-weight:\s*([a-z0-9]+)", block)
    return (
        style.group(1) if style else "normal",
        _WEIGHT_TOKENS.get(weight.group(1), weight.group(1)) if weight else "400",
    )


def _font_face_reachable(block: str) -> bool:
    """Whether a `@font-face` block names a face this page can reach.

    Three kinds of block are known: a face of one of kpress's math text composites, kept
    if the page draws that slot and the slot's KaTeX partner is reachable; a KaTeX face,
    kept if the page can reach it; and nothing else. A composite under a third name fails
    the render rather than being inlined unread at 20-40 KB a face.
    """
    family = _face_family(block)
    composite = math_composites().get(family) if family is not None else None
    if composite is not None:
        # The composite is asked FIRST, and the KaTeX rule below only afterwards. A
        # composite's Greek half names a KaTeX woff2 in its `src`, so the other order
        # answers for it on the partner's reachability alone and keeps the Greek half of
        # a slot whose reading-face half has just been pruned -- glyphs laid out from a
        # table for a face the page no longer draws, which is the one state the design
        # forbids.
        slot = _composite_slot(block)
        partner = composite.slots.get(slot)
        return slot in composite.drawn and (partner is None or partner in KATEX_FACES)
    ref = re.search(r"(KaTeX_[A-Za-z0-9-]+)\.woff2", block)
    if ref is not None:
        return ref.group(1) in KATEX_FACES
    raise SystemExit(
        f"a KaTeX stylesheet declares a face this renderer does not know how to prune: "
        f"{family or block.strip()[:60]}"
    )


def katex_css(static: Path, faces: FaceSink = inline_face) -> str:
    """KaTeX's stylesheets with the reachable faces kept, given their URLs by `faces`
    (inlined by default), and the rest dropped.

    Two of them, in kpress's order: the vendored `katex.min.css`, and kpress's own
    `katex-text-face.css`, which declares the composite that draws the letters and
    digits of mathematics from PT Serif, scales KaTeX's Greek to it, and leaves the
    rest to the KaTeX faces. Both are pruned by the same rule: a block whose face the
    page cannot reach is dropped rather than inlined, since every face costs 30-40 KB.
    """
    from kpress.format.assets import KATEX_CSS_ASSETS  # noqa: PLC0415

    parts = []
    for name in KATEX_CSS_ASSETS:
        css = (static / name).read_text(encoding="utf-8")
        # The prune reads each composite through `math_composites`, matching KPress's slot
        # tables. A slot added upstream would be kept unread at 20-40 KB a face, so the
        # copy is checked against the stylesheet it mirrors -- by exact family, because
        # one composite's name is a prefix of the other's.
        declared = Counter(
            family
            for block in FONT_FACE_BLOCK.findall(css)
            for family in [_face_family(block)]
            if family in math_composites()
        )
        for family, composite in math_composites().items():
            count = declared[family]
            if count and count != composite.blocks:
                raise SystemExit(
                    f"{name} declares {count} faces of {family}; the renderer knows "
                    f"{len(composite.slots)} slots and expects {composite.blocks} faces. "
                    f"Update math_composites."
                )
        pruned = FONT_FACE_BLOCK.sub(
            lambda match: match.group(0) if _font_face_reachable(match.group(0)) else "", css
        )
        parts.append(f"/* kpress: {name} */")
        parts.append(
            _blocking_faces(resolve_font_urls(pruned, (static / name).parent, faces), name)
        )
    return "\n".join(parts)


#: KaTeX ships its faces `font-display: swap`, which is the opposite of what this page
#: promises: swap invites the browser to paint a formula in whatever family the reader's
#: machine offers and reflow it when the real face lands, and this page draws no glyph
#: from a host font. kpress's own composite already declares `block` for that reason
#: (`katex-text-face.css`), so this brings the KaTeX faces to the same rule.
#:
#: It also stops WebKit reporting a face that is merely in flight as a failure. WebKit
#: maps its internal `TimedOut` state onto `FontFace.status === "error"`, and `swap` is
#: a zero-length block period, so a swap face reads `error` from the moment its load
#: starts until its bytes arrive; `block` reads `loading`, which is what it is.
#: Measured on ubuntu-latest with the pinned WebKit: three identical data-URI faces
#: differing only in `font-display` read `error` (swap), `loading` (block) and `loading`
#: (auto) at 8 ms, and all three `loaded` at 52 ms, with all three `load()` promises
#: resolved. Recorded in think-kdkq.
#:
#: Only KaTeX's own stylesheet is rewritten. kpress declares `swap` on the static print
#: instances in `katex-text-face.css` deliberately -- a print run has no reader waiting
#: at a blank line -- and those blocks are left as they are.
SWAP_STYLESHEET = "katex/katex.min.css"
SWAP_DISPLAY = re.compile(r"font-display:\s*swap")


def _blocking_faces(css: str, name: str) -> str:
    """Draw no fallback glyph: every screen face this page ships blocks until it lands."""
    if name != SWAP_STYLESHEET:
        return css
    rewritten, count = SWAP_DISPLAY.subn("font-display:block", css)
    if not count:
        raise SystemExit(
            f"{name} no longer declares `font-display: swap`; drop this rewrite rather "
            f"than leaving a substitution that does nothing"
        )
    return rewritten


#: The three characters this page sets in a sans run that no text face it ships carries:
#: the relation in the title and the verdict badges, the approximation sign in the chart
#: labels and in two captions, and the arrow in Figure 7's label. Source Sans 3 and PT
#: Serif both stop at 231 and 216 code points and have none of them; KaTeX_Main has all
#: three, in Regular and in Bold.
#:
#: Left to the browser, they are drawn from whatever family on the reader's machine has
#: them, which is a different face for every reader and, on macOS, one that the PDF
#: writes as outline paths. `--check` in `render_n11_lower_bounds_explainer_pdf` now refuses
#: that, and this is how the page stops asking for it.
RELATION_POINTS: tuple[int, ...] = (0x2192, 0x2248, 0x2265)

#: The KaTeX_Main face the relations come from, and the weights it answers.
#:
#: Declared as a face of the families the page already carries rather than as a family of
#: its own, so no font stack has to be edited: a `@font-face` whose `unicode-range`
#: covers three code points joins the family it names for those three and for nothing
#: else, and every run already asking for that family gets them. That is the same
#: composite technique `compare_math_fonts` builds its variants from.
#:
#: Bold rather than Regular, and one face rather than a pair split at the sans's bold.
#: `compare_math_fonts metrics` puts the rule thickness of the minus -- the bar every
#: relation here is drawn on -- at 40 thousandths of an em in KaTeX_Main-Regular and 60
#: in its Bold, against Source Sans 3's own 62 at the 410 the captions run at, 78 at the
#: 550 of the title and 100 at the 680 of a caption label. Bold is within 3% of the sans
#: at 410 and at 77% of it at 550, where Regular is at 65% and 51%: the hairline the
#: template comment's earlier three-way comparison saw and rejected. Declared across the
#: whole range so that the relation cannot change weight between the title and a caption
#: the way the host's own fallback did, which is what the class it replaces was for.
#:
#: The range is `200 900` and not `100 900`, and the two units matter more than they look.
#: Blink chooses one face per family for a given weight before it looks at which face has
#: the character: among faces whose weight ranges match equally well the coverage decides,
#: which is how a Google Fonts subset set works, but a face that matches the weight better
#: wins outright and the search moves to the next family when it turns out to have no
#: glyph. Declared at `100 900`, this face beat the sans's own `200 900` at every weight
#: and every upright sans run on the page came from the reader's machine: measured with
#: `CSS.getPlatformFontsForNode`, fourteen glyphs of the title in `.SFNS-Regular` and the
#: sans face reported `unloaded`. Matching the range exactly puts the two faces level and
#: lets the coverage decide. `inspect_n11_lower_bounds_explainer_typography --check-supporting`
#: is what found it, and it is the reason that check exists.
RELATION_FACES: tuple[tuple[str, str], ...] = (("KaTeX_Main-Bold", "200 900"),)

#: What the face is scaled to, as a `size-adjust` percentage, and it is not optional.
#: KaTeX_Main is a mathematics face and its relations are drawn for a mathematics line:
#: measured in thousandths of an em, its `≈` is 765 of ink on an advance of 894, against
#: Source Sans 3's own `=`, `+` and minus at 441 on 509. Unscaled, the sign is 1.7 times
#: size of the arithmetic beside it, and the five coarsening-chart labels it appears in
#: collide: `inspect_n11_lower_bounds_explainer_typography --check-supporting` reported four
#: overlaps of 7 to 8 pixels in print at 100%, and still 3.4 to 4.2 after the literal space
#: beside the sign came out. 80% leaves one of 1.4. 70% is where the page's own crowding check
#: passes, and it is also where the sign stops dominating: at 57%, where the advance comes to
#: 510 against Source Sans 3's own 509, it reads as a mark rather than as a relation, at the
#: title's size and in a caption both.
#:
#: The trade this makes is worth stating. Scaling takes the stroke down with the width, so
#: the relation is lighter than the sans's own signs at every size, and the earlier
#: comparison's objection to a Computer Modern relation among Source Sans stands. It is
#: accepted because the alternative is not a better-looking relation, it is a different
#: relation for every reader. The fix that would settle it is a sans that carries the
#: three characters: Source Sans 3 does upstream, and the woff2 kpress ships is a Latin
#: subset of 231 code points that does not.
RELATION_SIZE_ADJUST = 70

#: The family the relation face joins, and only this one, which is the second half of the
#: matching lesson in `RELATION_FACES`.
#:
#: `Source Sans 3 Variable` is the screen stack's name and the print stack's second, so a
#: face declared on it is reachable in both media. The print stack's first name is
#: kpress's own print family, `KPress Print Sans`, and declaring the relation there as
#: well is what the obvious reading suggests and what breaks the PDF:
#: `render_n11_lower_bounds_explainer_pdf` injects this page's static instances into that family
#: at 410, 550 and 680, and against a face declared over `200 900` an exact 410 does not win
#: cleanly. Measured: the sans came back out of the export as Type3 outline paths and the file
#: grew by 127 KB, which is `think-988s` undone. The instances carry the Latin `unicode-range`
#: kpress gives them, so they exclude the three relation code points and the search falls
#: through to this family.
#:
#: All three characters appear in sans runs only. A relation that turned up in prose would
#: be caught by the provenance probe rather than drawn from the host, which is the point
#: of having the probe: the fix would be to add the prose family here.
RELATION_FAMILIES: tuple[str, ...] = ("Source Sans 3 Variable",)


def _relation_families_reachable(css: str) -> None:
    """Fail the render when kpress no longer declares a family the relation face joins.

    The name above is a copy of kpress's, and a copy of a name is a thing that goes
    stale: kpress renamed the print sans family once already (`think-9r58`), and a
    screen rename would leave `relation_face_css` emitting an `@font-face` on a family
    nothing in the page names. The render would still reproduce byte for byte, every
    browser-free test would still pass, and the three relation characters would go back
    to the reader's own machine -- caught, if at all, only by the browser guards.

    So the family is checked against the stylesheet it is a copy of, the way
    `_font_face_reachable` checks a KaTeX face before inlining it. A `@font-face` block
    declaring the family is what makes it reachable: it is the evidence that kpress
    still ships faces under this name, and it moves under exactly the rename this
    guards against.
    """
    declared = {
        family.group(1).strip().strip('"')
        for block in FONT_FACE_BLOCK.findall(css)
        for family in [FONT_FACE_FAMILY.search(block)]
        if family is not None
    }
    missing = [family for family in RELATION_FAMILIES if family not in declared]
    if missing:
        raise SystemExit(
            f"kpress declares no @font-face for {', '.join(missing)}, so the relation face "
            f"would join a family nothing on the page names; RELATION_FAMILIES is stale"
        )


def relation_face_css(static: Path, faces: FaceSink = inline_face) -> str:
    """The relation glyphs as `@font-face` rules on the families the page already ships.

    Subset out of KaTeX_Main at render time rather than vendored: the source is the same
    woff2 the page inlines for its mathematics, so the two can never disagree about what
    a relation looks like, and three glyphs come to 684 bytes against the 26 KB of the
    whole face. fontTools is imported here rather than at module scope because it
    re-enables the GIL in the process that loads it, and only this function needs it.

    The hinting programs go with the outlines they no longer serve: `fpgm`, `prep` and
    `cvt ` are 1.8 KB of the 2.5 KB a hinted three-glyph subset weighs, and they are
    written for the whole face rather than for these three. The mathematics still draws
    from the complete hinted KaTeX_Main, so nothing that could be compared against this
    subset shares a glyph with it.

    The `name` table stays, and that is not an oversight. Dropping it saves 300 bytes and
    costs the face its identity: Chromium's font sanitiser renames a nameless face to
    `OTS-derived-font`, which is what the PDF then embeds it as, and the provenance guard
    in `render_n11_lower_bounds_explainer_pdf` has no way to tell that from a face off the
    reader's machine. Measured: the subset embedded under that name until the table was kept.

    One `@font-face` per name in `RELATION_FAMILIES`, which is one name: the screen
    family, which the print stack also carries, so a single declaration is reachable in
    both media. Declaring the relation on `KPress Print Sans` beside it is the reading
    the print stack invites and the one that took the sans out of the PDF as outline
    paths -- the measurement is under `RELATION_FAMILIES`. That name is a copy of
    kpress's, so `_relation_families_reachable` reads kpress's own stylesheets first and
    fails the render if the family is gone, rather than emitting a face nothing reaches.
    """
    from fontTools import subset  # noqa: PLC0415
    from fontTools.ttLib import TTFont  # noqa: PLC0415

    _relation_families_reachable(kpress_css(static))
    ranges = ", ".join(f"U+{point:04X}" for point in RELATION_POINTS)
    rules: list[str] = []
    for face, weights in RELATION_FACES:
        source = static / "katex" / "fonts" / f"{face}.woff2"
        if not source.is_file():
            raise SystemExit(f"{source} is missing; kpress ships no {face} to subset")
        # `flavor` through the constructor rather than by assignment: its declared type is
        # the `None` of its default, and the assignment is what a type checker reads.
        options = subset.Options(flavor="woff2")
        options.layout_features = []
        options.notdef_outline = False
        options.hinting = False
        options.glyph_names = False
        # `recalcTimestamp=False`, or the render is not reproducible: `TTFont.save` stamps
        # `head.modified` from the clock by default, and two renders a second apart
        # differ in four bytes of the compressed subset. `render_n11_lower_bounds_explainer
        # --check` is what caught it, which is what that check is for.
        font = TTFont(source, recalcTimestamp=False)
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(unicodes=RELATION_POINTS)
        subsetter.subset(font)
        buffer = io.BytesIO()
        font.flavor = "woff2"
        font.save(buffer)
        url = faces(f"{face}-relations.woff2", buffer.getvalue())
        rules.extend(
            f'@font-face {{ font-family: "{family}";\n'
            f'  src: url("{url}") format("woff2");\n'
            f"  font-weight: {weights}; font-style: normal; font-display: block;\n"
            f"  size-adjust: {RELATION_SIZE_ADJUST}%;\n"
            f"  unicode-range: {ranges}; }}"
            for family in RELATION_FAMILIES
        )
    return f"/* {ranges}, from KaTeX_Main, on the families this page ships */\n" + "\n".join(
        rules
    )


@cache
def _code_symbol_font(static: Path, *, relations: bool = False) -> bytes:
    """Site-only literal code glyphs; ASCII code and standalone paper assets stay intact."""
    from fontTools import subset  # noqa: PLC0415
    from fontTools.ttLib import TTFont  # noqa: PLC0415

    if not any(
        _face_family(block) == "Planetaire Mono Text"
        for block in FONT_FACE_BLOCK.findall(kpress_css(static))
    ):
        raise SystemExit("kpress declares no Planetaire Mono Text family for code symbols")
    face = "KaTeX_Main-Regular" if relations else "KaTeX_AMS-Regular"
    points = (0x2194, 0x2264) if relations else (0x211D,)
    font = TTFont(static / f"katex/fonts/{face}.woff2", recalcTimestamp=False)
    if not relations:
        # KaTeX encodes blackboard R at ASCII R; literal Lean code uses U+211D.
        # Join that outline at U+211D only, leaving ordinary R in Planetaire.
        glyph = (font.getBestCmap() or {}).get(ord("R"))
        if glyph is None:
            raise SystemExit("KaTeX_AMS carries no blackboard R for literal code")
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[0x211D] = glyph
    if not set(points) <= (font.getBestCmap() or {}).keys():
        raise SystemExit(f"{face} lacks the declared literal code glyphs")
    options = subset.Options(flavor="woff2")
    options.layout_features = []
    options.notdef_outline = False
    options.hinting = False
    options.glyph_names = False
    options.bidi_closure = False
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=points)
    subsetter.subset(font)
    buffer = io.BytesIO()
    font.flavor = "woff2"
    font.save(buffer)
    return buffer.getvalue()


def code_symbol_face_css(static: Path, faces: FaceSink = inline_face) -> str:
    """Opt-in site code glyphs; standalone papers keep their existing font declarations."""
    rules = []
    for face, relations, points in (
        ("KaTeX_AMS-Regular", False, "U+211D"),
        ("KaTeX_Main-Regular", True, "U+2194, U+2264"),
    ):
        url = faces(
            f"{face}-code-symbols.woff2", _code_symbol_font(static, relations=relations)
        )
        rules.append(
            '@font-face { font-family: "Planetaire Mono Text";\n'
            f'  src: url("{url}") format("woff2");\n'
            "  font-weight: 400; font-style: normal; font-display: block;\n"
            f"  unicode-range: {points}; }}"
        )
    return "\n".join(rules)


#: Additional mathematical glyphs that appear in plain-text sans site chrome (such as the
#: homepage changelog rollup's `s(27) = 5 + √2/2`), subsetted out of KaTeX_Main-Bold onto
#: `Source Sans 3 Variable` for site pages only so standalone papers keep their exact bytes.
SITE_SANS_MATH_POINTS: tuple[int, ...] = (0x221A, 0x2264)

#: Turkish S-cedilla code points missing from kpress's Latin-only PT Serif and Source Sans 3
#: subsets, composed at build time from each face's own `S`/`s` and cedilla outlines so names
#: such as `Karakuş` render in the shipped prose and sans faces without host fallback.
SITE_CEDILLA_POINTS: tuple[int, ...] = (0x015E, 0x015F)
_SITE_CEDILLA_SPECS: tuple[tuple[int, int, int, str, int], ...] = (
    (ord("S"), ord("C"), ord("Ç"), "Scedilla", 0x015E),
    (ord("s"), ord("c"), ord("ç"), "scedilla", 0x015F),
)
_SITE_CEDILLA_FACES: tuple[tuple[str, str, str, str], ...] = (
    ("PT Serif", "400", "normal", "pt-serif-latin-400-normal.woff2"),
    ("PT Serif", "400", "italic", "pt-serif-latin-400-italic.woff2"),
    ("PT Serif", "700", "normal", "pt-serif-latin-700-normal.woff2"),
    ("PT Serif", "700", "italic", "pt-serif-latin-700-italic.woff2"),
    ("Source Sans 3 Variable", "200 900", "normal", "source-sans-3-latin-wght-normal.woff2"),
    ("Source Sans 3 Variable", "200 900", "italic", "source-sans-3-latin-wght-italic.woff2"),
)


@cache
def _site_sans_math_font(static: Path) -> bytes:
    """Site-only sans math glyphs (`√`, `≤`) subsetted from kpress's KaTeX_Main-Bold."""
    from fontTools import subset  # noqa: PLC0415
    from fontTools.ttLib import TTFont  # noqa: PLC0415

    _relation_families_reachable(kpress_css(static))
    source = static / "katex" / "fonts" / "KaTeX_Main-Bold.woff2"
    if not source.is_file():
        raise SystemExit(f"{source} is missing; kpress ships no KaTeX_Main-Bold to subset")
    font = TTFont(source, recalcTimestamp=False)
    if not set(SITE_SANS_MATH_POINTS) <= (font.getBestCmap() or {}).keys():
        raise SystemExit("KaTeX_Main-Bold lacks the declared site sans math glyphs")
    options = subset.Options(flavor="woff2")
    options.layout_features = []
    options.notdef_outline = False
    options.hinting = False
    options.glyph_names = False
    options.bidi_closure = False
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=SITE_SANS_MATH_POINTS)
    subsetter.subset(font)
    buffer = io.BytesIO()
    font.flavor = "woff2"
    font.save(buffer)
    return buffer.getvalue()


@cache
def _site_cedilla_font(static: Path, face_file: str) -> bytes:
    """Compose `Ş` and `ş` from a shipped kpress face's own `S`/`s` and cedilla outlines."""
    from fontTools import subset  # noqa: PLC0415
    from fontTools.ttLib import TTFont  # noqa: PLC0415
    from fontTools.ttLib.tables import _g_l_y_f as glyf_mod  # noqa: PLC0415
    from fontTools.ttLib.tables._g_v_a_r import TupleVariation  # noqa: PLC0415

    source = static / "fonts" / face_file
    if not source.is_file():
        raise SystemExit(f"{source} is missing; kpress ships no {face_file} to subset")
    font = TTFont(source, recalcTimestamp=False)
    # Decompile tables indexed by the original glyph count before appending composite glyphs.
    glyf: Any = font["glyf"]
    hmtx: Any = font["hmtx"]
    gvar: Any = font.get("gvar")
    hvar: Any = font.get("HVAR")
    for tag in ("GDEF", "GPOS", "GSUB"):
        if tag in font:
            _ = font[tag]
    cmap: dict[int, str] = font.getBestCmap() or {}
    order = list(font.getGlyphOrder())
    created: list[tuple[str, int, Any]] = []
    for base_cp, ref_base_cp, ref_cedilla_cp, new_name, new_cp in _SITE_CEDILLA_SPECS:
        base_name = cmap.get(base_cp)
        ref_base_name = cmap.get(ref_base_cp)
        ref_cedilla_name = cmap.get(ref_cedilla_cp)
        if base_name is None or ref_base_name is None or ref_cedilla_name is None:
            raise SystemExit(f"{face_file} lacks base glyphs needed to compose {new_name}")
        ref_cedilla_glyph = glyf[ref_cedilla_name]
        ref_base_glyph = glyf[ref_base_name]
        base_glyph = glyf[base_name]
        if ref_cedilla_glyph.isComposite():
            mark_component = next(
                (
                    comp
                    for comp in ref_cedilla_glyph.components
                    if comp.glyphName != ref_base_name
                ),
                None,
            )
            if mark_component is None:
                raise SystemExit(
                    f"{face_file} composite {ref_cedilla_name} lacks a cedilla mark"
                )
            mark_name = str(mark_component.glyphName)
            ref_mid = (ref_base_glyph.xMin + ref_base_glyph.xMax) / 2
            base_mid = (base_glyph.xMin + base_glyph.xMax) / 2
            dx = round(mark_component.x + (base_mid - ref_mid))
            dy = int(mark_component.y)
        else:
            mark_name = cmap.get(0x00B8)
            if mark_name is None:
                raise SystemExit(f"{face_file} lacks cedilla (U+00B8) to compose {new_name}")
            ref_coords = ref_cedilla_glyph.getCoordinates(glyf)[0]
            low_ref = [x for x, y in ref_coords if y < -15]
            mark_coords = glyf[mark_name].getCoordinates(glyf)[0]
            low_mark = [x for x, y in mark_coords if y < -15]
            if not low_ref or not low_mark:
                raise SystemExit(f"{face_file} cedilla geometry missing below baseline")
            ref_cedilla_mid = (min(low_ref) + max(low_ref)) / 2
            mark_mid = (min(low_mark) + max(low_mark)) / 2
            ref_mid = (ref_base_glyph.xMin + ref_base_glyph.xMax) / 2
            base_mid = (base_glyph.xMin + base_glyph.xMax) / 2
            dx = round((base_mid + (ref_cedilla_mid - ref_mid)) - mark_mid)
            dy = 0

        glyph = glyf_mod.Glyph()
        glyph.numberOfContours = -1
        comp_base = glyf_mod.GlyphComponent()
        comp_base.glyphName = base_name
        comp_base.x = 0
        comp_base.y = 0
        comp_base.flags = 0x204  # USE_MY_METRICS | ROUND_XY_TO_GRID
        comp_mark = glyf_mod.GlyphComponent()
        comp_mark.glyphName = mark_name
        comp_mark.x = dx
        comp_mark.y = dy
        comp_mark.flags = 0x4  # ROUND_XY_TO_GRID
        glyph.components = [comp_base, comp_mark]
        if new_name not in order:
            order.append(new_name)
        created.append((new_name, new_cp, (glyph, base_name, ref_cedilla_name)))

    font.setGlyphOrder(order)
    for new_name, new_cp, (glyph, base_name, ref_cedilla_name) in created:
        glyf[new_name] = glyph
        hmtx[new_name] = hmtx[base_name]
        if gvar is not None:
            base_vars = gvar.variations.get(base_name, [])
            ref_vars = gvar.variations.get(ref_cedilla_name, [])
            composed_vars = []
            for base_var in base_vars:
                mark_delta = (0, 0)
                for ref_var in ref_vars:
                    if (
                        ref_var.axes == base_var.axes
                        and len(ref_var.coordinates) >= 2
                        and ref_var.coordinates[1] is not None
                    ):
                        mark_delta = ref_var.coordinates[1]
                        break
                phantoms = (
                    base_var.coordinates[-4:]
                    if len(base_var.coordinates) >= 4
                    else [(0, 0)] * 4
                )
                composed_vars.append(
                    TupleVariation(base_var.axes, [(0, 0), mark_delta, *phantoms])
                )
            gvar.variations[new_name] = composed_vars
        if hvar is not None and hvar.table.AdvWidthMap is not None:
            adv_map = hvar.table.AdvWidthMap.mapping
            if base_name in adv_map:
                adv_map[new_name] = adv_map[base_name]
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[new_cp] = new_name
        glyph.recalcBounds(glyf)

    options = subset.Options(flavor="woff2")
    options.layout_features = []
    options.notdef_outline = False
    options.hinting = False
    options.glyph_names = False
    options.bidi_closure = False
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(unicodes=SITE_CEDILLA_POINTS)
    subsetter.subset(font)
    buffer = io.BytesIO()
    font.flavor = "woff2"
    font.save(buffer)
    return buffer.getvalue()


def site_glyph_face_css(static: Path, faces: FaceSink = inline_face) -> str:
    """Opt-in site glyphs missing from kpress's Latin subsets (`√`, `≤`, `Ş`, `ş`).

    Standalone papers keep their existing font declarations untouched; site pages link
    this sheet alongside `code-symbols.css` so names like `Karakuş` and plain-text rollup
    formulas like `s(27) = 5 + √2/2` draw from shipped faces without host fallback.
    """
    math_ranges = ", ".join(f"U+{point:04X}" for point in SITE_SANS_MATH_POINTS)
    math_url = faces("KaTeX_Main-Bold-site-math.woff2", _site_sans_math_font(static))
    rules = [
        f"/* {math_ranges}, from KaTeX_Main-Bold, on Source Sans 3 Variable for site pages */",
        (
            '@font-face { font-family: "Source Sans 3 Variable";\n'
            f'  src: url("{math_url}") format("woff2");\n'
            "  font-weight: 200 900; font-style: normal; font-display: block;\n"
            f"  size-adjust: {RELATION_SIZE_ADJUST}%;\n"
            f"  unicode-range: {math_ranges}; }}"
        ),
    ]
    cedilla_ranges = ", ".join(f"U+{point:04X}" for point in SITE_CEDILLA_POINTS)
    rules.append(f"/* {cedilla_ranges}, composed from kpress's own prose and sans faces */")
    for family, weight, style, face_file in _SITE_CEDILLA_FACES:
        stem = face_file.removesuffix(".woff2")
        url = faces(f"{stem}-cedilla.woff2", _site_cedilla_font(static, face_file))
        rules.append(
            f'@font-face {{ font-family: "{family}";\n'
            f'  src: url("{url}") format("woff2");\n'
            f"  font-weight: {weight}; font-style: {style}; font-display: block;\n"
            f"  unicode-range: {cedilla_ranges}; }}"
        )
    return "\n".join(rules)


#: The host supplies custom context and TeX spacing; KPress owns profile selection,
#: metric installation, font readiness, and rendering for every caller.
KATEX_RUNTIME = "katex/katex-math-runtime.js"
MATH_WRAPPERS = ".katex, .kpress-math, .kpress-math-render, .tex, .tex-d, .squares-math-variant"


def host_math_init() -> str:
    """Adapt the paper's custom math wrappers and spacing to KPress's shared runtime.

    The adapter is `probes/render_n11_lower_bounds_explainer/host_math_init.js`, applied to the
    wrappers selector, so the page carries it as one call that installs `squaresMath`.
    """
    return applied(
        probe(PROBES, "render_n11_lower_bounds_explainer/host_math_init"), MATH_WRAPPERS
    )


def katex_js(static: Path) -> str:
    """Bundle the shared KPress runtime without its native auto-render entry point."""
    from kpress.format.assets import KATEX_JS_ASSETS  # noqa: PLC0415

    required = ("katex/katex.min.js", "katex/katex-text-metrics.js", KATEX_RUNTIME)
    for name in required:
        if name not in KATEX_JS_ASSETS:
            raise SystemExit(f"kpress no longer lists {name}; the math text face has moved")
    positions = [KATEX_JS_ASSETS.index(name) for name in required]
    if positions != sorted(positions):
        raise SystemExit(
            "kpress lists the math runtime before its dependencies, which cannot be right"
        )
    return "\n".join(
        [(static / name).read_text(encoding="utf-8") for name in required] + [host_math_init()]
    )


class CoarseningRow(TypedDict):
    """One row of the retained net-coarsening measurement."""

    K: int
    D: str
    B: str
    least_mass: str
    least_mass_exact: str
    passes: bool
    seconds: float


@dataclass(frozen=True, slots=True)
class Facts:
    """Everything the page states about one certificate, derived from its file."""

    identifier: str
    source: Path
    n: int
    outer_side: Fraction
    square_side: Fraction
    steps: int
    angle_limit: Fraction
    atoms: tuple[Atom, ...]
    total_mass: Fraction
    least_mass: Fraction
    witness: tuple[Fraction, Fraction]
    orbits: int
    distinct_weights: int
    weight_scale: int
    # `D`, the tangent of the net's widest half-gap, and the largest side on the
    # shrink figure's grid that Condition 4 admits for it: what Figure 6 shows.
    half_gap: Fraction
    admitted_side: Fraction


@dataclass(frozen=True, slots=True)
class CurrentBoundFacts:
    """The advanced threshold rung, read from the two retained proof inputs."""

    bounded_side: Fraction
    bounded_side_tex: str
    bounded_side_inline_tex: str
    bounded_side_plain: str
    bounded_side_decimal: str
    endpoint: Fraction
    point_atoms: int
    threshold_atoms: int
    point_mass: Fraction
    threshold_budget: Fraction
    total_budget: Fraction
    least_charge: Fraction
    coarse_directions: int
    coarse_interval_directions: int
    fine_square_side: Fraction
    fine_total_budget: Fraction
    fine_directions: int
    fine_interval_directions: int
    fine_half_gap: Fraction
    normalization: Fraction
    dilation_factor_tex: str


def _sqrt_fraction_floor(value: Fraction, places: int) -> Fraction:
    """Floor a positive square root to `places`, using integer arithmetic."""
    scale = 10**places
    root = isqrt(value.numerator * scale * scale // value.denominator)
    answer = Fraction(root, scale)
    step = Fraction(1, scale)
    assert answer * answer <= value < (answer + step) * (answer + step)
    return answer


@cache
def current_bound_facts() -> CurrentBoundFacts:
    """Read and cross-check the retained T-025 certificate and T-026 corollary."""
    coarse = json.loads(THRESHOLD_CERTIFICATE.read_text(encoding="utf-8"))
    fine = json.loads(THRESHOLD_FINE_CERTIFICATE.read_text(encoding="utf-8"))
    if any(
        any(key in atom for key in ("variant", "multiplicities", "weighted_points"))
        for record in (coarse, fine)
        for atom in record["threshold_atoms"]
    ):
        raise SystemExit("weighted threshold publication has not been admitted")
    limit = json.loads(CURRENT_BOUND_RECORD.read_text(encoding="utf-8"))
    threshold_proof = THRESHOLD_PROOF.read_text(encoding="utf-8")
    source = limit["source"]
    conclusion = limit["conclusion"]
    expression = conclusion["bounded_side"]
    match = re.fullmatch(r"(\d+)\*sqrt\((\d+)\)/(\d+)", expression)
    if match is None:
        raise SystemExit(
            f"unsupported exact bound form in {CURRENT_BOUND_RECORD.name}: {expression}"
        )
    multiplier, radicand, denominator = map(int, match.groups())
    squared = Fraction(conclusion["bounded_side_squared"])
    if Fraction(multiplier * multiplier * radicand, denominator * denominator) != squared:
        raise SystemExit(f"{CURRENT_BOUND_RECORD.name}: exact bound and square disagree")
    if conclusion["relation"] != ">=" or conclusion["endpoint_certificate"] is not False:
        raise SystemExit(
            f"{CURRENT_BOUND_RECORD.name}: explainer requires a >= dilation-limit bound"
        )
    endpoint = Fraction(coarse["outer_side"])
    if endpoint != Fraction(source["outer_side"]) or fine["outer_side"] != coarse["outer_side"]:
        raise SystemExit("T-025 and T-026 disagree about their source endpoint")
    if coarse["variant"] != "threshold" or fine["variant"] != "threshold":
        raise SystemExit("advanced explainer inputs must be threshold certificates")
    if coarse["symmetry"] != "D4" or fine["symmetry"] != "D4":
        raise SystemExit("advanced explainer inputs must carry D4 symmetry")
    if (
        len(coarse["atoms"]) != source["point_atoms"]
        or len(coarse["threshold_atoms"]) != source["threshold_atoms"]
    ):
        raise SystemExit("T-025 atom counts disagree with the T-026 retained record")
    if any(
        atom["threshold"] != 2 or len(atom["points"]) != 3 for atom in coarse["threshold_atoms"]
    ):
        raise SystemExit("the explainer's two-of-three statement no longer describes T-025")
    # The proof's table writes the charge as math since `devtools.migrate_math`, as
    # `$\frac{a}{b} = d$`, which `plain` reads back as the `a/b = d` it was written from.
    least_match = re.search(
        r"Least cell charge \| (?:`(?P<code>[^`]+)`|\$(?P<math>[^$]+)\$)", threshold_proof
    )
    if least_match is None:
        raise SystemExit(f"{THRESHOLD_PROOF.name}: retained least charge is missing")
    written = least_match["code"] or plain(least_match["math"])
    least_charge = Fraction(written.split(" = ", 1)[0])
    normalization = Fraction(fine["point_mass"]) / Fraction(coarse["point_mass"])
    if (
        Fraction(fine["threshold_budget"]) / Fraction(coarse["threshold_budget"])
        != normalization
    ):
        raise SystemExit("T-026 did not normalize point and threshold weights together")
    if Fraction(coarse["point_mass"]) + Fraction(coarse["threshold_budget"]) != Fraction(
        coarse["total_budget"]
    ):
        raise SystemExit("T-025 point mass and threshold budget do not sum to its total")
    if Fraction(fine["point_mass"]) + Fraction(fine["threshold_budget"]) != Fraction(
        fine["total_budget"]
    ):
        raise SystemExit("T-026 point mass and threshold budget do not sum to its total")
    bounded_side = _sqrt_fraction_floor(squared, 18)
    factor_expression = limit["strict_dilation_family"]["factor_supremum"]
    factor_match = re.fullmatch(r"(\d+)\*sqrt\((\d+)\)/(\d+)", factor_expression)
    if factor_match is None:
        raise SystemExit(f"unsupported dilation factor form: {factor_expression}")
    factor_multiplier, factor_radicand, factor_denominator = factor_match.groups()
    return CurrentBoundFacts(
        bounded_side=bounded_side,
        bounded_side_tex=f"\\frac{{{multiplier}\\sqrt{{{radicand}}}}}{{{denominator}}}",
        bounded_side_inline_tex=f"{multiplier}\\sqrt{{{radicand}}}/{denominator}",
        bounded_side_plain=expression,
        bounded_side_decimal=truncated(bounded_side),
        endpoint=endpoint,
        point_atoms=len(coarse["atoms"]),
        threshold_atoms=len(coarse["threshold_atoms"]),
        point_mass=Fraction(coarse["point_mass"]),
        threshold_budget=Fraction(coarse["threshold_budget"]),
        total_budget=Fraction(coarse["total_budget"]),
        least_charge=least_charge,
        coarse_directions=int(coarse["direction_steps"]) + 1,
        coarse_interval_directions=2 * int(coarse["direction_steps"]) + 1,
        fine_square_side=Fraction(fine["square_side"]),
        fine_total_budget=Fraction(fine["total_budget"]),
        fine_directions=int(fine["direction_steps"]) + 1,
        fine_interval_directions=2 * int(fine["direction_steps"]) + 1,
        fine_half_gap=Fraction(source["half_gap_tangent"]),
        normalization=normalization,
        dilation_factor_tex=(
            f"\\frac{{{factor_multiplier}\\sqrt{{{factor_radicand}}}}}{{{factor_denominator}}}"
        ),
    )


def load_certificate(path: Path) -> tuple[Certificate, dict[str, str]]:
    record = json.loads(path.read_text(encoding="utf-8"))
    limit = Fraction(record["angle_limit"])
    steps = int(record["direction_steps"])
    certificate = Certificate(
        n=int(record["n"]),
        outer_side=Fraction(record["outer_side"]),
        square_side=Fraction(record["square_side"]),
        atoms=tuple(
            Atom(f"{index:04d}", Fraction(x), Fraction(y), Fraction(weight))
            for index, (x, y, weight) in enumerate(record["atoms"])
        ),
        half_tangents=tuple(limit * k / steps for k in range(steps + 1)),
        symmetry=record["symmetry"],
    )
    return certificate, record


def derive(path: Path, *, full_sweep: bool = False) -> Facts:
    """Read a certificate and compute what the page reports, deciding it first.

    Conditions 1 through 4 are re-decided on every render: they are exact rational
    comparisons costing microseconds, and a page explaining a proof should not be
    renderable from a file those conditions refuse. Condition 5 is the expensive one, a
    sweep over every direction and minutes at this atom count, and the case
    already owns a replay gate that decides it, so re-deciding it here would buy
    a second copy of one verdict at the price of the build. The upright direction
    is swept regardless: the page marks its witness, and the record's declared
    least covered mass has to be exactly what that sweep finds, since the prose
    says the least cell lies at direction 0; a certificate whose least cell lies
    elsewhere is refused rather than described wrongly. `--verify-condition-5`
    runs the whole sweep and holds it to the same value.
    """
    certificate, record = load_certificate(path)
    refused = [report for report in closed_form_conditions(certificate) if not report.holds]
    if refused:
        raise SystemExit(
            f"{path.name} fails {', '.join(r.name for r in refused)}; refusing to render"
        )
    upright = certificate.directions[0]
    least, witness = minimum_covered_mass(
        certificate.atoms, upright, certificate.outer_side, certificate.square_side
    )
    if full_sweep:
        verdict = verify(certificate)
        if not verdict.accepted:
            raise SystemExit(
                f"{path.name} fails {', '.join(verdict.failures)}; refusing to render"
            )
        if verdict.minimum_cell_mass != least:
            raise SystemExit(
                f"{path.name}: the least cell lies at direction {verdict.worst_direction} "
                f"({verdict.minimum_cell_mass}), not at the upright one the page describes "
                f"({least})"
            )

    seen: set[frozenset[tuple[Fraction, Fraction]]] = set()
    for atom in certificate.atoms:
        seen.add(frozenset(d4_images(atom.x, atom.y, certificate.outer_side)))

    scale = weight_scale(certificate.atoms)
    # The prover's readout prints its integer count of 1/scale units as a
    # six-place decimal, and that is exact only because the scale divides a
    # million. A certificate with a finer unit would make `= 1.000060` a
    # rounding, which is the one thing the page does not do.
    if 10**6 % scale:
        raise SystemExit(
            f"{path.name} carries weights in units of 1/{scale}, which does not divide "
            "10^6; the page's six-place mass readout would round rather than report"
        )

    declared_total = Fraction(record["total_mass"])
    if declared_total != certificate.total_mass:
        raise SystemExit(
            f"{path.name} declares total mass {declared_total}, "
            f"carries {certificate.total_mass}"
        )
    declared_least = Fraction(record["least_cell_mass"])
    if least != declared_least:
        raise SystemExit(
            f"{path.name} declares least cell mass {declared_least}, and the upright "
            f"direction's is {least}; the page says the least cell is at direction 0"
        )
    gap, admitted = largest_admissible_side(certificate.half_tangents)

    return Facts(
        identifier=record["id"],
        source=path,
        n=certificate.n,
        outer_side=certificate.outer_side,
        square_side=certificate.square_side,
        steps=int(record["direction_steps"]),
        angle_limit=Fraction(record["angle_limit"]),
        atoms=certificate.atoms,
        total_mass=certificate.total_mass,
        least_mass=least,
        witness=witness,
        orbits=len(seen),
        distinct_weights=len({atom.weight for atom in certificate.atoms}),
        weight_scale=scale,
        half_gap=gap,
        admitted_side=admitted,
    )


def frac_tex(value: Fraction) -> str:
    """`value` as a stacked fraction, for display math; prose wants `frac_inline_tex`."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"\\frac{{{value.numerator}}}{{{value.denominator}}}"


def frac_inline_tex(value: Fraction) -> str:
    """`value` as a slashed fraction, for a fraction set in a line of prose.

    `frac_tex` builds it in two storeys, which is right in a display block and
    wrong inline: a stacked fraction is taller than the line it sits in, so it
    sets its own leading and the numerator and denominator end up on either side
    of the words around them. The figure readouts already spell an inline
    fraction with a slash; this is the same spelling, for the prose.
    """
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def atom_array(facts: Facts) -> str:
    """The atoms as exact integers: numerator and denominator per coordinate.

    The page sums weights as integer multiples of `1 / weight_scale`, so the
    covered mass it reports is exact rather than a float total. Coordinates go
    the same way so a hovered atom can name the rational the certificate holds
    rather than a rounding of it; the float pair every draw call needs is
    derived once at load. These are the rows only: the certificate script in the
    shell declares `ATOM_Q` around `{{ATOMS}}` and derives `ATOMS` from it.
    """
    rows = []
    for atom in facts.atoms:
        weight = atom.weight * facts.weight_scale
        assert weight.denominator == 1
        rows.append(
            f"[{atom.x.numerator},{atom.x.denominator},"
            f"{atom.y.numerator},{atom.y.denominator},{weight.numerator}]"
        )
    return ",".join(rows)


def crop_to_container(svg: str, *, name: str, margin: int = 12) -> str:
    """An atlas rendering cut to its container's outline plus a margin, for inlining.

    The atlas draws a packing on a wide canvas with room for a caption beside and under
    it; a paper sets the drawing alone, centred, with its caption as the figure's. The
    prolog and the provenance metadata go, and the viewBox is cut to the container's
    outline plus `margin`, which also takes the root's fixed width and height with it,
    so the drawing is as wide as the page's own rule makes it. Both papers' first
    figures are cut this way.
    """
    svg = re.sub(r"<\?xml[^>]*\?>\s*", "", svg)
    svg = re.sub(r"<metadata>.*?</metadata>\s*", "", svg, flags=re.DOTALL)
    outline = re.search(
        r'data-feature="container-outline" x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"', svg
    )
    if outline is None:
        raise SystemExit(f"{name} has no container outline to crop to")
    x, y, side = (round(float(v)) for v in outline.groups())
    box = f'viewBox="{x - margin} {y - margin} {side + 2 * margin} {side + 2 * margin}"'
    svg, count = re.subn(r'width="\d+" height="\d+" viewBox="[^"]*"', box, svg, count=1)
    if count != 1:
        raise SystemExit(f"{name} root has no width/height/viewBox to replace")
    # The figure that carries this is a raw HTML block in the Markdown, and a
    # Markdown HTML block ends at the first blank line: one inside the drawing
    # would hand the rest of the file to the paragraph parser.
    if any(not line.strip() for line in svg.splitlines()):
        raise SystemExit(f"{name} has a blank line; it would end the figure's HTML block")
    return svg


def best_packing_svg() -> str:
    """The atlas rendering of the best packing known, cropped to the container.

    Inlined rather than linked so the page stays self-contained. The file's own caption
    and ground are restyled by the page's CSS rather than edited here.
    """
    return crop_to_container(
        BEST_RENDERING.read_text(encoding="utf-8"), name=BEST_RENDERING.name
    )


def coarsening_path(facts: Facts) -> Path:
    """The certificate's retained net-coarsening measurement, named for its bound."""
    return CASE / f"net-coarsening-{slug(facts)}.json"


def coarsening_rows(facts: Facts) -> list[CoarseningRow] | None:
    """The retained net-coarsening measurement for this certificate, or None.

    The measurement belongs to one certificate and is retained in a file named
    for its bound, so a certificate that has not been measured yet renders
    without that figure rather than blocking on it or borrowing another
    certificate's numbers. A file that is there is held to the certificate it
    names: its id, its path, nets in order ending at the certificate's own, and
    a pass flag that agrees with the mass beside it.
    """
    path = coarsening_path(facts)
    if not path.is_file():
        return None
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("certificate_id") != facts.identifier:
        raise SystemExit(
            f"{path.name} measures {payload.get('certificate_id')}, not {facts.identifier}"
        )
    source = facts.source.resolve()
    if source.is_relative_to(REPO) and payload.get("certificate") != (
        source.relative_to(REPO).as_posix()
    ):
        raise SystemExit(f"{path.name} names {payload.get('certificate')} as its certificate")
    rows: list[CoarseningRow] = payload["rows"]
    nets = [int(row["K"]) for row in rows]
    if nets != sorted(nets) or nets[-1] != facts.steps:
        raise SystemExit(
            f"{path.name} runs nets {nets}; the page expects them ascending and ending at "
            f"the certificate's own K = {facts.steps}"
        )
    for row in rows:
        if bool(row["passes"]) != (row_mass(row) >= 1):
            raise SystemExit(f"{path.name} row K={row['K']} declares passes={row['passes']}")
    return rows


def row_mass(row: CoarseningRow) -> Fraction:
    """One row's least covered mass, exactly, checked against its rounded twin.

    The measurement records both, and the figure prints the exact one; a file
    whose two fields are not the same number is a stale record rather than a
    rounding to reconcile, so it fails the render instead of being averaged over.
    """
    exact = Fraction(row["least_mass_exact"])
    if abs(exact - Fraction(row["least_mass"])) > Fraction(1, 2 * 10**6):
        raise SystemExit(
            f"net-coarsening row K={row['K']} declares {row['least_mass']} and "
            f"{row['least_mass_exact']}; those are not the same measurement"
        )
    return exact


def coarsening_svg(rows: list[CoarseningRow]) -> tuple[str, str, str]:
    """Bars, value labels and axis labels for the net-coarsening figure."""
    left, width, gap = 100.0, 66.0, 50.0
    top, base = 56.0, 160.0
    bars, values, labels = [], [], []
    for index, row in enumerate(rows):
        x = left + index * (width + gap)
        mass = row_mass(row)
        height = min(float(mass), 1.0) * (base - top)
        passes = bool(row["passes"])
        accent = 'fill="var(--kpress-doc-accent)"'
        fill = accent if passes else f'{accent} opacity=".3"'
        bars.append(
            f'<rect x="{x:.0f}" y="{base - height:.0f}" width="{width:.0f}" '
            f'height="{height:.0f}" {fill}/>'
        )
        emphasis = ' fill="var(--kpress-doc-accent)" font-weight="650"' if passes else ""
        # The label is the measurement itself, in full: these five all
        # terminate inside the cap, and one that did not would be labelled with
        # its rational rather than with a rounding of it.
        values.append(
            f'<text x="{x + width / 2:.0f}" y="{base - height - 6:.0f}"{emphasis}>'
            f"{decimal_or_rational(mass)}</text>"
        )
        tone = ' fill="var(--kpress-doc-text)"' if passes else ""
        # The B each net admits is a whole multiple of 10^-7, and the
        # measurement records it rounded to six places rather than exactly, so
        # the label says as much. The mass above the bar is the exact one.
        # No space before the relation, unlike every other use of `nearly` on the page.
        # These five labels sit at a fixed pitch and were already within a pixel of
        # touching; the approximation sign now comes from `relation_face_css` rather than
        # from the reader's machine, and a mathematics face carries its own space in the
        # glyph's side bearings, so a literal one beside it is that space twice.
        labels.append(
            f'<text x="{x + width / 2:.0f}" y="188"{tone}>K = {row["K"]}</text>'
            f'<text x="{x + width / 2:.0f}" y="220">'
            f"B{nearly(row['B'])}</text>"
        )
    return "\n        ".join(bars), "\n        ".join(values), "\n        ".join(labels)


def halving_cost(rows: list[CoarseningRow]) -> tuple[str, str]:
    """What halving the finest net costs, as percentages, from the measurement.

    Stated in the figure's caption, so it is derived rather than written:
    the same sentence carried a figure from an earlier certificate for one
    render, and the two nets it compares are exactly the ones the rows hold.
    """
    by_net = {int(row["K"]): row for row in rows}
    finest = max(by_net)
    half = finest // 2
    if half not in by_net:
        raise SystemExit(
            f"the net-coarsening rows run to K = {finest} with no K = {half} row; the "
            "caption compares those two and cannot be stated"
        )
    fine, coarse = by_net[finest], by_net[half]
    b_drop = 1 - Fraction(coarse["B"]) / Fraction(fine["B"])
    mass_drop = 1 - row_mass(coarse) / row_mass(fine)
    # Each is an exact rational and each is printed to a couple of figures,
    # because a couple of figures is the whole point of a percentage. That is a
    # rounding, so both go out marked.
    return nearly(f"{float(b_drop) * 100:.2f}%"), nearly(f"{float(mass_drop) * 100:.0f}%")


# The bounds figure's axis, in the pixels of its own 700-wide viewBox. These are
# pixels, not quantities: a rounded coordinate is a rounded coordinate and not a
# rounded bound.
LINE_LOW, LINE_HIGH, LINE_X0, LINE_X1 = 3.75, 3.90, 20.0, 680.0
# The axis sits at y = 76; a certificate's mark hangs below it, one row per
# certificate, the largest bound first so deeper leaders stay left of earlier labels.
LINE_AXIS_Y = 76.0
LINE_FIRST_ROW = 128.0
LINE_ROW = 32.0
# The bottom of the viewBox the figure declares. A certificate count that would not fit
# under the axis fails the render rather than drawing off the bottom of the box. The box
# starts one row above zero, where Trump's packing labels sit so the verified bound's
# label can take their row beside the axis.
LINE_HEIGHT = 260.0


@dataclass(frozen=True, slots=True)
class VerifiedLowerBound:
    """The citation's decimal value, which may only be a display of an algebraic root."""

    value: Fraction
    display: str
    #: The reference without its venue, `Overbeck after Levy et al. 2026`: who and when, which
    #: is what the figure's other sources print (`Stromquist 1984/2003`).
    credit: str
    confirmed_by: tuple[str, ...]


@cache
def verified_lower_bound(n: int) -> VerifiedLowerBound:
    """The verified lower bound on s(n) and its credit, read from the citation record.

    Figure 3 marks it beside Trump's packing. The value is the frontier record's
    `verified_lower_bound`, carried by `bound-citations.json`; the credit is that line's
    reference, `authors year, venue` as `build_bound_citations.cite` writes it, cut at
    the venue. A line of another shape, a bound the register has not verified, or one
    whose note says anything but which register entry confirms it fails the render
    rather than being cut somewhere else. The confirmation is allowed because since
    2026-09-29 every replayed external bound has an entry of its own that confirms it,
    and the figure prints the source's credit, not the register's.
    """
    entries = json.loads(BOUND_CITATIONS.read_text(encoding="utf-8"))["citations"]["entries"]
    lower = next((entry["lower"] for entry in entries if entry["n"] == n), None)
    confirmation = f"(confirmed {', '.join(lower['confirmed_by'])})" if lower else None
    if (
        lower is None
        or lower["assurance"] != "verified"
        or lower["note"] not in (None, confirmation)
    ):
        raise SystemExit(
            f"{BOUND_CITATIONS.name}: n = {n} has no verified lower bound without a note "
            f"for Figure 3 to mark: {lower!r}"
        )
    reference = re.fullmatch(r"(.+ \d{4}), ([^,]+)", lower["text"])
    if reference is None:
        raise SystemExit(
            f"{BOUND_CITATIONS.name}: n = {n} lower line {lower['text']!r} is not "
            "`authors year, venue`"
        )
    value = Fraction(lower["value"])
    display = exact_decimal(value)
    return VerifiedLowerBound(
        value=value,
        display=display if display is not None else truncated(value),
        credit=reference[1],
        confirmed_by=tuple(lower["confirmed_by"]),
    )


def n11_solved(verified: VerifiedLowerBound) -> bool:
    """Admit an equality caption only from the case's matching exact root claims.

    The citation and packing constants carry rounded display digits. Their numeric
    equality alone cannot establish equality of the underlying algebraic bounds.
    """
    parts = FRONTIER_N11.read_text(encoding="utf-8").split("---", 2)
    if len(parts) != 3 or parts[0].strip():
        raise SystemExit(f"{FRONTIER_N11.name}: missing case frontmatter")
    case = safe_load(parts[1])["packing"]
    if case["status"] != "proved":
        if verified.value >= BEST_PACKING:
            raise SystemExit("the displayed n=11 lower endpoint reached Trump without a proof")
        return False
    lower = case["verified_lower_bound"]
    upper = case["verified_upper_bound"]
    root = f"root(P_trump11, {digits(BEST_PACKING, CARRIED_PLACES)})"
    if not (
        case["n"] == 11
        and lower["exact_form"] == upper["exact_form"] == root
        and Fraction(lower["value"]) == Fraction(upper["value"]) == verified.value
        and verified.value == BEST_PACKING
        and "T-060" in verified.confirmed_by
    ):
        raise SystemExit("n=11 solved display lacks matching exact T-060 endpoint claims")
    return True


def line_x(value: float) -> float:
    """Where a bound falls on the axis, in the figure's own pixels."""
    return LINE_X0 + (value - LINE_LOW) / (LINE_HIGH - LINE_LOW) * (LINE_X1 - LINE_X0)


def number_line_marks(facts: list[Facts], headline: Facts, current: CurrentBoundFacts) -> str:
    """Every certificate's mark on the shared axis: a tick, a dot and a label.

    The figure states all of the bounds at once, so the marks are generated here
    the way the coarsening bars are, rather than written once and stamped per
    certificate. Rows go by bound, largest first: labels run to the right of
    their marks, so deeper leaders stay to the left of the labels above them.
    """
    ordered = sorted(facts, key=lambda f: f.outer_side, reverse=True)
    if ordered[0] is not headline:
        raise SystemExit("the headline bound is not the largest; the marks would stack wrong")
    entries = [
        (current.bounded_side, "T-026: bound explained here", True),
        (current.endpoint, f"191/50 = {decimal(current.endpoint)}, direct certificate", False),
        *[
            (
                f.outer_side,
                f"{f.outer_side.numerator}/{f.outer_side.denominator} = {decimal(f.outer_side)}"
                + (", point proof below" if f is headline else ", simpler point proof"),
                False,
            )
            for f in ordered
        ],
    ]
    depth = LINE_FIRST_ROW + LINE_ROW * (len(entries) - 1)
    if depth + 10 > LINE_HEIGHT:
        raise SystemExit(
            f"{len(entries)} bound marks need {depth + 10:.0f} pixels of axis and the "
            f"figure's viewBox is {LINE_HEIGHT:.0f} tall; raise it in the Markdown"
        )
    marks = []
    for index, (value, label, lead) in enumerate(entries):
        x = line_x(float(value))
        y = LINE_FIRST_ROW + LINE_ROW * index
        colour = "var(--cert-probe)" if lead else "var(--kpress-doc-muted)"
        emphasis = ' font-weight="550"' if lead else ""
        marks.append(
            f'<line x1="{x:.0f}" y1="{LINE_AXIS_Y}" x2="{x:.0f}" y2="{y:.0f}" '
            f'stroke="{colour}" stroke-width="{2 if lead else 1.25}"/>'
            f'<circle cx="{x:.0f}" cy="{LINE_AXIS_Y}" r="{4.4 if lead else 3.2}" '
            f'fill="{colour}"/>'
            f'<text x="{x:.0f}" y="{y + 4:.0f}" dx="11"{emphasis} '
            f'fill="{colour}">{label}</text>'
        )
    return "\n    ".join(marks)


def _figure_totals() -> dict[str, Any]:
    return next(
        composite["totals"]
        for composite in load_figure_record()["composites"]
        if composite["stem"] == COMPOSITE_STEM.name
    )


def starred_lower_bounds() -> int:
    """How many cells in Figure 2 have a recent lower bound, whoever proved it.

    The composite counts them in its own legend from the figure record; the caption
    beside the image reads the same total, so the two cannot disagree.
    """
    return int(_figure_totals()["lower_bound_recent_result"])


def lower_bounds_proved_here() -> int:
    """How many of Figure 2's lower bounds are this project's own new results.

    The recent-bound count includes results by others; a sentence about what this
    research agenda produced needs its own total.
    """
    return int(_figure_totals()["lower_bound_first_proved_here"])


def novel_results() -> int:
    """How many registered results the register scores as new, counted rather than typed.

    Seven of the register's entries are audits and replays of published work, scored
    `previously-published`; the opening's "results" sentence says how many of the count
    are apparently new, so the reader is not left to assume all of them (review of
    2026-09-06, C4). The novelty vocabulary is the register's own.
    """
    register = PACKING / "frontier" / "results.yaml"
    entries = safe_load(register.read_text(encoding="utf-8"))["results"]
    return sum(
        1
        for entry in entries
        if entry.get("novelty") in {"apparently-novel", "confirmed-novel"}
    )


def registered_results() -> int:
    """How many results the frontier register holds, counted rather than typed.

    The opening says this bound is one of several the program has registered; the
    register is the only place that number lives, so the page reads it there.
    """
    register = PACKING / "frontier" / "results.yaml"
    entries = safe_load(register.read_text(encoding="utf-8"))["results"]
    if not entries:
        raise SystemExit(f"{register.name} lists no results; the opening states a count")
    return len(entries)


def bound_substitutions() -> dict[str, str]:
    """The two irrational bounds, in the forms the page is allowed to print them.

    Neither has a bare form, and that is the point: a template that reaches for
    `{{BEST_PACKING}}` fails the render rather than printing six digits that
    look exact. `_DEC` is what prose, an aria-label and an SVG label carry;
    `_TEX` is the same truncation with KaTeX's ellipsis, so it can stand on
    either side of a relation without claiming to be the whole number.
    """
    return {
        "PRIOR_LOWER_DEC": truncated(PRIOR_LOWER),
        "BEST_PACKING_DEC": truncated(BEST_PACKING),
        "BEST_PACKING_TEX": truncated(BEST_PACKING, tex=True),
        "BEST_PACKING_LONG_TEX": truncated(BEST_PACKING, places=15, tex=True),
    }


def shrink_peak_tex(facts: Facts, side: Fraction) -> str:
    """The largest value Figure 6's readout reaches on the certificate's own net.

    The readout is `B (cos d + sin d)` for a side `B` and a mismatch `d` up to the
    widest half-gap, whose tangent is `D`; `cos d + sin d` grows with `d` below an
    eighth turn, so the peak is `B (1 + D) / sqrt(1 + D^2)`. The caption states it
    twice, for the side the figure uses (`facts.admitted_side`, one grid step below
    the largest the net admits) and for the certificate's own `square_side`, since
    the two differ in the sixth place. Irrational, so it is cut off by an integer
    square root and marked as cut off.
    """
    scaled = side * (1 + facts.half_gap) * 10**APPROX_PLACES
    cut = isqrt(int(scaled * scaled / (1 + facts.half_gap**2)))
    return truncated(Fraction(cut, 10**APPROX_PLACES), tex=True)


def ceiled(value: Fraction, places: int) -> str:
    """`value` rounded up to `places` decimals, as a bound that is safe to state."""
    scale = 10**places
    return f"{-((-value * scale) // 1) / scale:.{places}f}"


def k3_limit_tex(facts: Facts) -> str:
    """The side Condition 4 admits on the three-step net Figure 6 opens at, as a bound.

    Figure 6 says the coarsest net it offers admits only `B` below this; the value is
    `1/(1 + D_3)` for that net's widest half-gap, rounded up so that `B` below the stated
    figure is what the reader needs and no more.
    """
    tangents = tuple(facts.angle_limit * k / 3 for k in range(4))
    gap, _ = largest_admissible_side(tangents)
    return ceiled(1 / (1 + gap), 4)


def coarsening_verdict(rows: list[CoarseningRow] | None) -> str:
    """The sentence under Figure 7's bars, read off the rows' own pass flags."""
    if not rows:
        return ""
    passing = [index for index, row in enumerate(rows) if bool(row["passes"])]
    if passing == [len(rows) - 1]:
        return "Only the last bar clears the threshold."
    if passing == list(range(len(rows))):
        return "Every bar clears the threshold."
    if passing and passing == list(range(passing[0], len(rows))):
        return f"The bars from K = {rows[passing[0]]['K']} on clear the threshold."
    raise SystemExit("the net-coarsening rows pass in no order the figure's sentence can state")


# The check is about fetches, not about outward addresses, and the two came apart
# when the page gained a link preview. `rel="canonical"` is the only `<link>` a
# browser does not act on: it is a statement to a crawler about which URL this
# document is, read from the markup and never resolved or requested while the page
# is being viewed, so a page carrying one still opens from a file with the network
# off. A link whose href is a data URI, such as the site icon, carries its bytes and
# fetches nothing. Every other `<link ... href=>` -- a stylesheet, an icon at an
# address, a preload, a manifest -- is a fetch and is still refused, and the exemption
# is written as the exact quoted form the shell emits so nothing broader slips through
# it. The
# `og:*` and `twitter:*` URLs need no exemption: they are `<meta content=>`, which
# this pattern has never matched, and are likewise read rather than fetched.
EXTERNAL_REFERENCE = re.compile(
    r"<script[^>]*\ssrc="
    r'|<link(?![^>]*\srel="canonical")(?![^>]*\shref="data:)[^>]*\shref='
    r"|@import\b"
    # JavaScript's `new URL(...)` constructs an address; it is not CSS url(...).
    # Keep every script body under the other reference checks.
    r"|(?<!\bnew\s)\burl\((?!\s*[\"']?(?:data:|#))",
    re.IGNORECASE,
)


def assert_self_contained(page: str) -> None:
    """Refuse a page that would fetch anything at view time.

    The page inlines kpress's faces and the KaTeX distribution as data URIs and is
    meant to open from a file with the network off. A script or stylesheet element
    with a source, a CSS import, or a `url()` that is not a data URI or a fragment
    is a fetch, so the render refuses it rather than leaving it to a grep in CI.

    Metadata is not a fetch. The canonical link and the link-preview `<meta>` tags
    carry absolute URLs on purpose -- a crawler has no base to resolve a relative one
    against -- and no browser requests any of them to display the page.
    """
    hit = EXTERNAL_REFERENCE.search(page)
    if hit:
        start = max(hit.start() - 40, 0)
        excerpt = page[start : hit.end() + 60]
        raise SystemExit(f"the page is not self-contained: ...{excerpt}...")


def slug(facts: Facts) -> str:
    """The certificate's outer side as an id fragment and hash: `19-5`, `381-100`."""
    return f"{facts.outer_side.numerator}-{facts.outer_side.denominator}"


def claim_path(facts: Facts) -> Path:
    """The certificate's verifiable-claim document, one self-contained file beside it."""
    return CASE / f"{RESULT_ID}-verifiable-claim-{slug(facts)}.md"


# The claim verifier's whole decision, `python verify_claim.py <certificate>`,
# timed on 2026-09-04 on an Apple Silicon laptop under CPython 3.14: what the claim
# documents and the page promise a reader. A certificate not measured here gets no
# promise, and the page drops its list of claims rather than guess one.
MEASURED_SECONDS = {"19-5": 36, "381-100": 175}

# The pinned one-file checker's whole decision, `python minimal_verify.py
# certificate.json`, as the proof card records it from 2026-09-05: 47.5 s on one
# four-core machine and 67.0 s on a slower one. The page speaks from the slower, so
# that its loose phrase is not the optimistic one (review of 2026-09-06, C6).
PINNED_SECONDS = {"381-100": 67}


def source_lines_phrase(path: Path) -> str:
    """How long a verifier is, said loosely: its line count to the nearest ten.

    Counted from the file rather than typed, so the sentence that calls the checker a
    short read stays true as the checker is edited; rounded so that a comment added to
    it does not change the page.
    """
    lines = len(path.read_text(encoding="utf-8").splitlines())
    return f"about {round(lines, -1):,} lines"


def runtime_phrase(facts: Facts, *, pinned: bool = False) -> str:
    """How long the claim verifier takes, said loosely; `pinned` asks for the checker's.

    'about half a minute', 'about 3 minutes': loose on purpose, since the reader's
    machine is not this one.
    """
    seconds = (PINNED_SECONDS if pinned else MEASURED_SECONDS).get(slug(facts))
    if seconds is None:
        program = "minimal_verify.py" if pinned else "the claim verifier"
        raise SystemExit(f"{facts.source.name}: {program} has not been timed on it")
    if seconds < 45:
        return "about half a minute"
    if seconds < 90:
        return "about a minute"
    return f"about {round(seconds / 60)} minutes"


def claim_substitutions(headline: Facts, default: Facts) -> dict[str, str]:
    """What each certificate is, named by the role it plays rather than by its bound.

    The page states the size of a certificate in two places that are not inside its own
    article -- the opening summary, which describes the headline proof before either
    article begins, and the list of claim documents, which states both at once. Neither
    can use the per-certificate values, so both read these; the counts are the same
    quantities `certificate_substitutions` derives, taken from the same facts.
    """
    values = {}
    for role, f in (("DEFAULT", default), ("HEADLINE", headline)):
        values[f"{role}_CLAIM_NAME"] = claim_path(f).name
        values[f"{role}_CLAIM_URL"] = repo_url(claim_path(f))
        values[f"{role}_N_ATOMS"] = f"{len(f.atoms):,}"
        values[f"{role}_N_DIRECTIONS"] = str(f.steps + 1)
        values[f"{role}_RUNTIME"] = runtime_phrase(f)
    values["HEADLINE_PINNED_RUNTIME"] = runtime_phrase(headline, pinned=True)
    values["PINNED_VERIFIER_LINES"] = source_lines_phrase(PINNED_VERIFIER)
    values["PINNED_VERIFIER_URL"] = repo_url(PINNED_VERIFIER)
    values["PROOF_CARD_URL"] = repo_url(CASE / f"{RESULT_ID}-proof-card.md")
    return values


#: The visible title, the owner's wording in the site's title case (2026-09-30): the page
#: proves the earlier lower bounds for n = 11, a case T-060 has since settled. The
#: exact theorem follows in the opening section, where the notation and the status of
#: the claim are defined. This is the plain-text form `<title>` and the link preview
#: carry; the hero sets it as `HERO_TITLE`.
TITLE = "New Lower Bounds for Square Packing for n = 11"
#: The title as the hero sets it. The hero's heading is in caps, so `n = 11` is a `.tex`
#: run, as the title's `s(11)` once was: typeset as math, it keeps its lowercase italic
#: `n` (`.hero h1 .tex`), where plain text would print `N = 11`, a different symbol. The
#: Markdown edition writes it `$n = 11$`.
HERO_TITLE = TITLE.replace("n = 11", '<span class="tex">n = 11</span>')
#: The paper's front, in the two papers' one form (`devtools.paper_front`): who oversaw
#: it and which agents wrote it; the paper's own version, which links its version
#: history at the foot of the page, since this paper has had several; and its dates,
#: when the paper was first published, its oldest edition's day, and when the article
#: last changed (`sqpack.release`). The site's edition and the data hash are on no paper
#: (the owner, 2026-10-01). It explains the project's own proofs, so it credits no
#: source.
FRONT = paper_front.check(
    paper_front.PaperFront(
        slug=SLUG,
        title=HERO_TITLE,
        oversight=(
            paper_front.Person("Joshua Levy", canonical_url("profiles/joshua-levy.html")),
        ),
        agents=("Opus 5", "Fable 5.1", "GPT 5.6 Sol", "GPT-6 Astra"),
        version=EXPLAINER_VERSION,
        dates=(
            paper_front.Dated("First published", EXPLAINER_FIRST_PUBLISHED),
            paper_front.Dated(paper_front.REVISED, EXPLAINER_REVISED),
        ),
        history="version-history",
        series=paper_front.series(SLUG),
    )
)


def iso_date(written: str) -> str:
    """A date as `sqpack.release` writes one (`September 5, 2026`), as an ISO date."""
    return paper_front.iso_date(written)


class ScholarlyMetadata(TypedDict):
    structured_data: tuple[Mapping[str, Any], ...]
    extra_meta: tuple[tuple[str, str], ...]


def scholarly_metadata(
    front: paper_front.PaperFront, title: str, published: str, modified: str
) -> ScholarlyMetadata:
    """Search metadata from the paper's own credits and recorded edition dates."""
    from devtools.render_overview import breadcrumb_data  # noqa: PLC0415

    url = SITE_URL + paper_path(front.slug)
    authors = tuple(person.name for person in front.oversight)
    article = {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": title,
        "url": url,
        "author": [
            {"@type": "Person", "name": person.name, "url": person.url}
            for person in front.oversight
        ],
        "datePublished": published,
        "dateModified": modified,
        "isPartOf": {
            "@type": "CreativeWorkSeries",
            "name": "Packing eleven unit squares",
            "url": SITE_URL + "papers.html",
        },
        "encoding": {
            "@type": "MediaObject",
            "contentUrl": url.removesuffix(".html") + ".pdf",
            "encodingFormat": "application/pdf",
        },
    }
    return {
        "structured_data": (
            article,
            breadcrumb_data(
                ("Home", "index.html"),
                ("Papers", "papers.html"),
                (title, paper_path(front.slug)),
            ),
        ),
        "extra_meta": (
            ("citation_title", title),
            *(("citation_author", author) for author in authors),
            ("citation_publication_date", published),
            ("citation_pdf_url", url.removesuffix(".html") + ".pdf"),
            ("citation_abstract_html_url", url),
        ),
    }


def page_meta(n: int, current: CurrentBoundFacts) -> PageMeta:
    """What the page says of itself in its head: its title, its sentence, its address and
    the two dates its hero prints. `n` is the case its certificates are for.

    The title is the page's own, with no bound after it: one bound beside a title about
    several, in a case T-060 has since settled, would read as the case's current bound.
    The bound in the sentence is T-026's (`current_bound_facts`). The dates are the
    front's, first published and last revised (`FRONT`, from `sqpack.release`), the same
    two the hero states.
    """
    return PageMeta(
        name=TITLE,
        description=(
            "How weighted point and threshold certificates prove T-026's historical bound "
            f"s({n}) ≥ {current.bounded_side_decimal}, with visual point-only "
            "proofs."
        ),
        path=PAGE_URL.removeprefix(SITE_URL),
        kind="article",
        published=iso_date(FRONT.dates[0].day),
        modified=iso_date(paper_front.revised(FRONT)),
        **scholarly_metadata(
            FRONT, TITLE, iso_date(FRONT.dates[0].day), iso_date(paper_front.revised(FRONT))
        ),
    )


def published_page_meta() -> PageMeta:
    """`page_meta` for the page the site publishes, the walkthrough's (`WALKTHROUGH`), read
    without deciding its certificates: the case is the one their files name. The
    forwarder at the page's old address, `explainer.html`, previews the page with it
    (`render_overview.forwarded_metas`)."""
    cases = {int(json.loads(path.read_text(encoding="utf-8"))["n"]) for path in WALKTHROUGH}
    if len(cases) != 1:
        raise SystemExit(
            f"the walkthrough's certificates are for {sorted(cases)}, not one case"
        )
    (n,) = cases
    return page_meta(n, current_bound_facts())


def card_substitutions(headline: Facts, current: CurrentBoundFacts) -> dict[str, str]:
    """The page's head, its tab icon and Figure 2's alt text.

    The head is the site's one set (`render_overview.head_tags`), written from this
    page's record (`page_meta`): the title, the description, the canonical link and the
    link preview, so a shared link and the page it opens cannot say different things,
    and this page's card cannot drift from any other page's. The image is the site's
    one card, the homepage's packing; until 2026-10-01 it was the composite's landscape
    crop, which a paper of its own might take again (think-3w07).
    """
    return {
        "PAGE_HEAD": head_tags(page_meta(headline.n, current)),
        "SITE_FAVICON": favicon_html(inline=True),
        "COMPOSITE_ALT": COMPOSITE_ALT,
    }


def shared_substitutions(facts: list[Facts], headline: Facts, default: Facts) -> dict[str, str]:
    """Values the whole page states: T-026, point lesson, deck, and shared axis.

    The axis positions are here rather than in `certificate_substitutions`
    because the bounds figure states every rung at once and stands outside the stamped
    article; the band it shades runs from T-026's lower bound to the best packing.
    """
    headline_frac = f"{headline.outer_side.numerator}/{headline.outer_side.denominator}"
    current = current_bound_facts()
    verified = verified_lower_bound(headline.n)
    solved = headline.n == 11 and n11_solved(verified)
    # The old separate lower-bound tick needs a positive gap from Trump's packing.
    # At the exact T-060 endpoint there is one tick, not two rounded-equal marks.
    if verified.value <= current.bounded_side:
        raise SystemExit("the verified lower bound is outside Figure 3's certificate band")
    if solved and verified.value != BEST_PACKING:
        raise SystemExit("the exact optimum does not match Figure 3's packing endpoint")
    if not solved and verified.value >= BEST_PACKING:
        raise SystemExit(
            f"the verified lower bound {verified.display} is not between T-026's bound and "
            "the best packing; Figure 3's marks would stack wrong"
        )
    verified_x = f"{line_x(float(verified.value)):.0f}"
    if solved:
        verified_tex = truncated(verified.value, tex=True)
        frontier_update = (
            "**Frontier update, September 30, 2026:** The independently checked T-060 "
            f"proof by {verified.credit} establishes $s(11)=T$, where $T$ is Trump's "
            "exact degree-eight packing "
            f"side specified in the [case record]({repo_url(FRONTIER_N11)}). The decimal "
            f"${verified_tex}$ is a truncated display, not the definition of $T$. "
            "[Part II]({{PAPER:n11-threshold-bound-review}}) of this series explains "
            "Marc Leonard Overbeck's intermediate $s(11) \\gt 31/8$ (T-037), "
            "[Part III]({{PAPER:n11-optimality-review}}) explains that proof, and the "
            f"[mathematical review]({repo_url(OPTIMALITY_REVIEW)}) records its "
            "independent checks. This article retains the earlier T-018, T-025, and T-026 "
            "lower-bound proofs below."
        )
        figure_aria = (
            "Number line from 3.75 to 3.90 showing the earlier point and threshold "
            "lower bounds, and one exact optimum endpoint shared by the T-060 lower "
            f"proof and Trump's packing, displayed approximately as {verified.display}"
        )
        # Keep the raw SVG block contiguous for Markdown's HTML-block parser.
        verified_mark = "<!-- T-060 shares the packing endpoint tick. -->"
        figure_end = (
            f"T-060, by {verified.credit}, closes the remaining gap: its independently "
            "checked lower bound "
            "equals Trump's upper bound at the exact algebraic side "
            '<span class="tex">T</span>. '
            f'<span class="tex">{verified_tex}</span> is a truncated decimal display of '
            '<span class="tex">T</span>.'
        )
    else:
        frontier_update = (
            "**Frontier update, September 22, 2026:** We have verified Marc Leonard Overbeck's "
            "stronger lower bound, developed from the T-026 certificate below, so the "
            f"[current bracket]({repo_url(FRONTIER_N11)}) is "
            f"${verified.display} < s(11) \\le {truncated(BEST_PACKING, tex=True)}$. "
            f"The [mathematical review]({repo_url(KLEDDAMAG_REVIEW)}) "
            "records the replays and proof. This article retains the T-018, T-025, "
            "and T-026 proofs below."
        )
        figure_aria = (
            "Number line from 3.75 to 3.90 showing the previous lower bound, the point "
            f"and threshold bounds, the current verified lower bound {verified.display} "
            f"({verified.credit}), and the best known packing at {truncated(BEST_PACKING)}"
        )
        verified_mark = (
            f'<line x1="{verified_x}" y1="56" x2="{verified_x}" y2="76" '
            'stroke="var(--kpress-doc-muted)" stroke-width="1.25"/>\n'
            f'<circle cx="{verified_x}" cy="76" r="3.2" fill="var(--kpress-doc-muted)"/>\n'
            f'<text x="{verified_x}" y="52" dx="-6" text-anchor="end" '
            f'fill="var(--kpress-doc-text)">{verified.display}, {verified.credit}</text>'
        )
        figure_end = (
            f'The current verified lower bound, <span class="tex">{verified.display}</span> '
            f"({verified.credit}), leaves a gap of "
            f'<span class="tex">{truncated(BEST_PACKING - verified.value, tex=True)}</span> '
            "beside Trump's packing."
        )
    package_side = Fraction(
        json.loads(THIRDPARTY_CERTIFICATE.read_text(encoding="utf-8"))["outer_side"]
    )
    return {
        "BELOW_ONE": BELOW_ONE,
        "NEAR_LIMIT": NEAR_LIMIT,
        "N": str(headline.n),
        "HEADLINE_L_FRAC": headline_frac,
        "HEADLINE_L_DEC": decimal(headline.outer_side),
        "HEADLINE_N_ATOMS": f"{len(headline.atoms):,}",
        "HEADLINE_N_DIRECTIONS": str(headline.steps + 1),
        "REFINEMENT_URL": (
            repo_url(CASE / "t-022-dilation-limit-proof.md")
            if headline.n == 11 and headline.outer_side == Fraction(381, 100)
            else ""
        ),
        "THIRDPARTY_L_FRAC": f"{package_side.numerator}/{package_side.denominator}",
        "TITLE": HERO_TITLE,
        **card_substitutions(headline, current),
        "DEFAULT_L_FRAC": f"{default.outer_side.numerator}/{default.outer_side.denominator}",
        "DEFAULT_ID": default.identifier,
        # Print shows one certificate deterministically, and this names which.
        "DEFAULT_SLUG": slug(default),
        "DEFAULT_CERT_URL": repo_url(default.source),
        "N_RESULTS": str(registered_results()),
        "N_NOVEL": str(novel_results()),
        "RESULTS_URL": repo_url(repo_links.RESULTS),
        "FRONTIER_N11_URL": repo_url(PACKING / "frontier/n-011.md"),
        "FRONTIER_N11_REVIEW_URL": repo_url(
            REPO / "docs/project/reviews/review-2026-09-22-kleddamag-n11-mathematics.md"
        ),
        "N_STARRED": str(starred_lower_bounds()),
        "N_PROVED_HERE": str(lower_bounds_proved_here()),
        "RECENT_SINCE_DATE": f"{RECENT_SINCE.day} {RECENT_SINCE:%B %Y}",
        # The atlas's files the page links are a level up, at the site's root.
        "SITE_ROOT": SITE_ROOT,
        # The front of the paper, the two papers' one component: the formats row, which
        # offers the Markdown and the PDF beside the page under its slug, the title and
        # the credits. The top of the page names when the paper was first published,
        # when the article last changed, and which version of the paper is being read,
        # the paper's own; the full list of the paper's editions is linked rather than
        # repeated there (the owner, 2026-09-22).
        "FRONT_MATTER": paper_front.front_matter(FRONT),
        "VERSION_HISTORY": version_history_markdown(),
        "PRIOR_YEAR": str(PRIOR_YEAR),
        "YEARS_SINCE_PRIOR": str(RESULT_YEAR - PRIOR_YEAR),
        "PRIOR_MEMO_YEAR": str(PRIOR_MEMO_YEAR),
        "PRIOR_MEMO_URL": PRIOR_MEMO_URL,
        "PRIOR_SIX_MEMO_URL": PRIOR_SIX_MEMO_URL,
        "PRIOR_TEN_MEMO_URL": PRIOR_TEN_MEMO_URL,
        **bound_substitutions(),
        "PRIOR_SOURCE": PRIOR_SOURCE,
        "PRIOR_URL": PRIOR_URL,
        "PROBLEM_URL": PROBLEM_URL,
        "BEST_URL": BEST_URL,
        "BEST_SOURCE": BEST_SOURCE,
        "BEST_RENDER_URL": repo_url(BEST_RENDERING),
        "ATLAS_URL": repo_url(ATLAS),
        "ARCHIVE_URL": repo_url(REPO / "packing/resources"),
        "NAGAMOCHI_URL": repo_url(
            REPO
            / "packing/resources/papers"
            / "nagamochi-2005-packing-unit-squares-in-a-rectangle.pdf"
        ),
        "TUTORIAL_URL": repo_url(repo_links.TUTORIAL),
        "STROMQUIST_N26_REVIEW_URL": repo_url(
            REPO / "docs/project/research/research-2026-09-07-stromquist-n26-verification.md"
        ),
        "WORKFLOWS_URL": repo_url(repo_links.OPERATING_RULES, "#workflow-entry-contracts"),
        "PRINCIPLES_URL": repo_url(repo_links.README, "#operating-principles"),
        "EPISTEMICS_URL": repo_url(repo_links.EPISTEMICS),
        "TRUMP_SVG": best_packing_svg(),
        "CURRENT_BOUND_DEC": current.bounded_side_decimal,
        "CURRENT_BOUND_TEX": current.bounded_side_tex,
        "CURRENT_BOUND_INLINE_TEX": current.bounded_side_inline_tex,
        "CURRENT_BOUND_PLAIN": current.bounded_side_plain,
        "CURRENT_GAP": truncated(BEST_PACKING - current.bounded_side, tex=True),
        "CURRENT_ENDPOINT_FRAC": frac_inline_tex(current.endpoint),
        "CURRENT_ENDPOINT_DEC": decimal(current.endpoint),
        "T025_POINT_ATOMS": f"{current.point_atoms:,}",
        "T025_THRESHOLD_ATOMS": f"{current.threshold_atoms:,}",
        "T025_POINT_MASS": decimal_or_rational(current.point_mass),
        "T025_THRESHOLD_BUDGET": decimal_or_rational(current.threshold_budget),
        "T025_TOTAL_BUDGET": decimal_or_rational(current.total_budget),
        "T025_LEAST_EXCESS": frac_inline_tex(current.least_charge - 1),
        "T025_DIRECTIONS": str(current.coarse_directions),
        "T025_INTERVAL_DIRECTIONS": str(current.coarse_interval_directions),
        "T025_CERT_URL": repo_url(THRESHOLD_CERTIFICATE),
        "T025_PROOF_URL": repo_url(THRESHOLD_PROOF),
        "T025_CLAIM_URL": repo_url(T025_CLAIM),
        "T026_FINE_B": frac_inline_tex(current.fine_square_side),
        "T026_TOTAL_BUDGET": decimal_or_rational(current.fine_total_budget),
        "T026_TOTAL_DEC": truncated(current.fine_total_budget),
        "T026_DIRECTIONS": str(current.fine_directions),
        "T026_INTERVAL_DIRECTIONS": str(current.fine_interval_directions),
        "T026_HALF_GAP": frac_inline_tex(current.fine_half_gap),
        "T026_NORMALIZATION": frac_inline_tex(current.normalization),
        "T026_FACTOR": current.dilation_factor_tex,
        "T026_CERT_URL": repo_url(THRESHOLD_FINE_CERTIFICATE),
        "T026_PROOF_URL": repo_url(THRESHOLD_CASE / "t-026-dilation-limit-proof.md"),
        "T026_CLAIM_URL": repo_url(T026_CLAIM),
        "T026_REVIEW_URL": repo_url(T026_REVIEW),
        "T026_RECORD_URL": repo_url(CURRENT_BOUND_RECORD),
        "NUMBER_LINE_MARKS": number_line_marks(facts, headline, current),
        "VERIFIED_LOWER_DEC": verified.display,
        "VERIFIED_SOURCE": verified.credit,
        "FRONTIER_UPDATE": frontier_update,
        "FIGURE3_ARIA": figure_aria,
        "VERIFIED_MARK": verified_mark,
        "FIGURE3_END": figure_end,
        "PRIOR_X": f"{line_x(float(PRIOR_LOWER)):.0f}",
        "VERIFIED_X": verified_x,
        "BEST_X": f"{line_x(float(BEST_PACKING)):.0f}",
        "BAND_X": f"{line_x(float(current.bounded_side)):.0f}",
        "BAND_W": f"{line_x(float(BEST_PACKING)) - line_x(float(current.bounded_side)):.0f}",
    }


def shell_substitutions(static: Path, shared: dict[str, str], body: str) -> dict[str, str]:
    """Values for the page shell: the inlined assets and the rendered body.

    `BODY_HTML` goes in last, after every other value: it is already substituted
    through, and a later key must not reach inside it.

    `MONO_FONT` is stamped from the constant rather than written into the shell, so the
    attribute and the stylesheets cannot disagree: `data-kpress-mono-font` is kpress's
    switch, and a page that named the face in one place and asked `mono_css_assets` for
    the other would be a page whose markup says `planetaire` while it ships no face --
    exactly the drift the attribute is supposed to prevent. Under `system` the two move
    together: the attribute hands code to the platform stack and `mono_css_assets`
    returns nothing.
    """
    return {
        "MONO_FONT": MONO_FONT,
        "KPRESS_CSS": kpress_css(static) + katex_css(static),
        **publication_layer(),
        "RELATION_CSS": relation_face_css(static),
        "PAPER_TYPE_CSS": PAPER_TYPE_CSS.read_text(encoding="utf-8"),
        "THEME_BOOTSTRAP": theme_bootstrap(static),
        "KATEX_JS": katex_js(static),
        **{
            key: path.read_text(encoding="utf-8")
            for key, path in INLINE_SCRIPT_ASSETS.items()
            if key not in {"KPRESS_CLIENT_SCRIPT", "CERTIFICATE_SCRIPT"}
        },
        "KPRESS_CLIENT_SCRIPT": kpress_client_js(static),
        "SITE_NAV_CSS": SITE_NAV_CSS.read_text(encoding="utf-8"),
        "SITE_NAV": nav_html(SITE_PATH, root=SITE_ROOT)
        + breadcrumbs_html(SITE_PATH, TITLE, root=SITE_ROOT),
        # A paper's closing credit carries no version: its own is in its credits, and
        # the site's goes on no paper.
        "COLOPHON": colophon_lines(edition=""),
        **shared,
        "BODY_HTML": link_prose(body, prefix=SITE_ROOT, full_names=True),
    }


def publication_layer() -> dict[str, str]:
    """The publication layer both papers inline, as the values their shells take.

    The stylesheet and the head script are one layer and travel together. The stylesheet
    sets a formula's `text-rendering` to `geometricPrecision`, for the linear advances
    the explainer's prepared widths are measured in, and takes it back to `auto` on
    macOS, where CoreText's advances are already linear and Chromium draws a
    `geometricPrecision` run lighter than the `auto` text beside it. It knows macOS by an
    attribute the script stamps on the root before the body paints. A shell that inlines
    the stylesheet without the script leaves its formulas at `geometricPrecision` on
    macOS: the same formula then holds 15 to 17% less ink than on the explainer in the
    light theme and 23 to 26% less in the dark one (`measure_site_pages glyphs`), which
    is how the optimality paper's formulas came to look thinner than the explainer's
    (think-jc3w). Both renderers take the pair from here, the paper's refuses a value its
    shell has no place for, and `tests/test_site_glyphs.py` holds every shell that names
    one to naming the other.
    """
    return {
        "PUBLICATION_CSS": PUBLICATION_STYLE.read_text(encoding="utf-8"),
        "NATIVE_MATH_METRICS": INLINE_SCRIPT_ASSETS["NATIVE_MATH_METRICS"].read_text(
            encoding="utf-8"
        ),
    }


def certificate_switch(facts: list[Facts], headline: Facts) -> str:
    """The switch every figure head carries: one button per certificate."""
    buttons = []
    for f in facts:
        rank = "Tighter" if f is headline else "Looser"
        bound = f"{f.outer_side.numerator}/{f.outer_side.denominator}"
        buttons.append(
            f'<button type="button" data-cert="{slug(f)}" aria-pressed="false">'
            f"{rank}: s({f.n}) ≥ {bound}</button>"
        )
    return (
        '<span class="cert-toggle" role="group" aria-label="Certificate">'
        + "".join(buttons)
        + "</span>"
    )


def certificate_substitutions(facts: Facts, *, default: Facts, toggle: str) -> dict[str, str]:
    """Values for one certificate's article, switch and script."""
    n = facts.n
    total = facts.total_mass
    shortfall = n - total
    # Each of these two is a distance from an irrational, so each is a
    # truncation of one and goes out with the ellipsis that says so.
    gap_now = BEST_PACKING - facts.outer_side
    gap_before = BEST_PACKING - PRIOR_LOWER
    margin = facts.least_mass - 1
    rows = coarsening_rows(facts)
    verdict = coarsening_verdict(rows)
    if rows:
        bars, values, labels = coarsening_svg(rows)
        alt = "Least covered mass against net size: " + ", ".join(
            f"K={row['K']} gives {decimal_or_rational(row_mass(row))}" for row in rows
        )
        halving_b, halving_mass = halving_cost(rows)
    else:
        bars = values = labels = alt = ""
        halving_b = halving_mass = ""
    return {
        "SLUG": slug(facts),
        "CERT_TOGGLE": toggle,
        "ATOMS": atom_array(facts),
        "ID": facts.identifier,
        "N": str(n),
        "N_ATOMS": f"{len(facts.atoms):,}",
        "N_ORBITS": str(facts.orbits),
        "N_DIRECTIONS": str(facts.steps + 1),
        "N_DIRECTIONS_MAX": str(facts.steps),
        "LIMIT_NUM": str(facts.angle_limit.numerator),
        "LIMIT_DEN": str(facts.angle_limit.denominator),
        "N_WEIGHTS": str(facts.distinct_weights),
        "L_FRAC": f"{facts.outer_side.numerator}/{facts.outer_side.denominator}",
        "L_DEC": decimal(facts.outer_side),
        "L_JS": repr(float(facts.outer_side)),
        "SHRINK_PEAK_TEX": shrink_peak_tex(facts, facts.admitted_side),
        # The side the peak above is quoted at. Named in the caption rather than left as
        # "the side the figure uses", which resolves only for a reader who has the figure.
        "SHRINK_SIDE_TEX": frac_inline_tex(facts.admitted_side),
        "SHRINK_PEAK_CERT_TEX": shrink_peak_tex(facts, facts.square_side),
        "K3_LIMIT_TEX": k3_limit_tex(facts),
        "TIGHT_PERCENT": str((TIGHT - 1) * 100),
        "TIGHT_JS": decimal(TIGHT),
        "B_JS": repr(float(facts.square_side)),
        "TOTAL_TEX": frac_tex(total),
        "TOTAL_DEC": decimal(total),
        "TOTAL_PLAIN": f"{total.numerator}/{total.denominator}",
        "SHORTFALL": decimal(shortfall),
        "LEAST_TEX": frac_tex(facts.least_mass),
        "LEAST_TEX_PLAIN": f"{facts.least_mass.numerator}/{facts.least_mass.denominator}",
        "LEAST_DEC": decimal(facts.least_mass),
        "LEAST_MARGIN": f"{(margin * facts.weight_scale).numerator:,}",
        "SCALE": f"1/{facts.weight_scale}",
        "SCALE_JS": str(facts.weight_scale),
        # Weights are whole multiples of 1/weight_scale, so they terminate; the
        # narrowest one on the 381/100 certificate needs all six places, and
        # the five the page used to print made it 0.00008.
        "WEIGHT_MIN": decimal_or_rational(min(a.weight for a in facts.atoms)),
        "WEIGHT_MAX": decimal_or_rational(max(a.weight for a in facts.atoms)),
        "WITNESS_X_JS": f"{facts.witness[0].numerator}/{facts.witness[0].denominator}",
        "WITNESS_Y_JS": f"{facts.witness[1].numerator}/{facts.witness[1].denominator}",
        **bound_substitutions(),
        "PRIOR_SOURCE": PRIOR_SOURCE,
        "PRIOR_URL": PRIOR_URL,
        "BEST_SOURCE": BEST_SOURCE,
        "BEST_URL": BEST_URL,
        "DEFAULT_L_FRAC": f"{default.outer_side.numerator}/{default.outer_side.denominator}",
        "CERT_URL": repo_url(facts.source),
        "RENDERER_URL": repo_url(Path(__file__).resolve()),
        "VERIFIER_URL": repo_url(VERIFIER),
        "GENERATOR_URL": repo_url(GENERATOR),
        "THIRDPARTY_URL": repo_url(THIRDPARTY),
        "GAP_NOW": truncated(gap_now, tex=True),
        "GAP_BEFORE": truncated(gap_before, tex=True),
        "HALVING_B_DROP": halving_b,
        "HALVING_MASS_DROP": halving_mass,
        "COARSEN_ALT": alt,
        "COARSEN_BARS": bars,
        "COARSEN_VALUES": values,
        "COARSEN_LABELS": labels,
        "COARSEN_VERDICT": verdict,
    }


def fill(block: str, values: dict[str, str], *, where: str) -> str:
    """Substitute every placeholder in a block, refusing one that has no value."""
    missing = {m.group(1) for m in re.finditer(r"\{\{([A-Z_]+)\}\}", block)} - values.keys()
    if missing:
        raise SystemExit(f"{where}: template placeholders with no value: {sorted(missing)}")
    for key, value in values.items():
        block = block.replace(f"{{{{{key}}}}}", value)
    left = sorted({m.group(1) for m in re.finditer(r"\{\{([A-Z_]+)\}\}", block)})
    if left:
        raise SystemExit(f"{where}: a value carried placeholders into the page: {left}")
    return block


CERTIFICATE_SCRIPT_SENTINELS = {
    "__SQUARES_ATOMS__": "ATOMS",
    "__SQUARES_SCALE__": "SCALE_JS",
    "__SQUARES_L__": "L_JS",
    "__SQUARES_B__": "B_JS",
    "__SQUARES_LIMIT_NUM__": "LIMIT_NUM",
    "__SQUARES_LIMIT_DEN__": "LIMIT_DEN",
    "__SQUARES_STEPS__": "N_DIRECTIONS_MAX",
    "__SQUARES_TIGHT__": "TIGHT_JS",
    "__SQUARES_WITNESS_X__": "WITNESS_X_JS",
    "__SQUARES_WITNESS_Y__": "WITNESS_Y_JS",
}


def certificate_script(values: dict[str, str]) -> str:
    """One checked certificate program, with its numeric sentinels materialized."""
    source = INLINE_SCRIPT_ASSETS["CERTIFICATE_SCRIPT"].read_text(encoding="utf-8")
    for sentinel, key in CERTIFICATE_SCRIPT_SENTINELS.items():
        if source.count(sentinel) != 1:
            raise SystemExit(f"certificate.js must carry {sentinel} exactly once")
        source = source.replace(sentinel, values[key])
    return fill(source, values, where=f"certificate.js {values['SLUG']}")


def drop_block(text: str, name: str) -> str:
    """Remove a marked block and its markers, wherever it stands; a no-op if absent."""
    return re.sub(rf"<!--BEGIN:{name}-->.*?<!--END:{name}-->", "", text, flags=re.DOTALL)


def wrap_figure(body: str, cert: str, *, visible: bool) -> str:
    """One certificate's copy of a figure, in a wrapper the switch can hide.

    The blank line on each side of the two wrapper tags is required by Markdown parsing.
    An HTML block runs to the next blank line, so a wrapper pressed
    against a paragraph would swallow it into the raw block and leave its
    Markdown unrendered.
    """
    hidden = "" if visible else " hidden"
    opening = f'\n<div class="cert-figure" data-cert="{cert}"{hidden}>'
    return f"{opening}\n\n{body.strip()}\n\n</div>\n\n"


def expand(
    source: str, name: str, per_certificate: list[dict[str, str]], *, article: bool
) -> str:
    """Repeat a marked block once per certificate, in order, filled for each.

    The article and its script are each one block, written once with `{{SLUG}}`
    in every id, and this stamps them out: the article into the Markdown source,
    the script into the shell. A certificate with no matching net-coarsening
    measurement loses that figure rather than borrowing another's numbers.
    """
    pattern = re.compile(rf"<!--BEGIN:{name}-->(.*?)<!--END:{name}-->", re.DOTALL)
    if pattern.search(source) is None:
        raise SystemExit(f"there is no {name} block to stamp")

    def stamp(match: re.Match[str]) -> str:
        block = match.group(1)
        copies = []
        for index, values in enumerate(per_certificate):
            # The coarsening figure belongs to a measured certificate; a
            # certificate without a measurement has no copy of it.
            if "{{COARSEN_BARS}}" in block and not values["COARSEN_BARS"]:
                continue
            copy = fill(block, values, where=f"{name} {values['SLUG']}")
            copies.append(
                wrap_figure(copy, values["SLUG"], visible=index == 0) if article else copy
            )
        return "".join(copies)

    return pattern.sub(stamp, source)


# Comments in the Markdown source — the contract note at its head, the block
# markers this file reads, any working annotation — belong to the source and not
# to the reader, so none of them reach the page.
_HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)


#: A function name set in italic leans into the parenthesis that follows it, so `s(n)`
#: sets the bracket against the letter's terminal. One mu, a thousandth of an em quad,
#: is the smallest space TeX offers and is what the drawn figures use as an offset.
#: Applied wherever the page sets mathematics so the spacing is the same in the prose,
#: the captions and the drawings.
_FUNCTION_APPLICATION = re.compile(r"(?<![A-Za-z\\])([a-z])\(")


def kerned_math(source: str) -> str:
    """Put a thin space between a one-letter function name and its parenthesis."""
    return _FUNCTION_APPLICATION.sub(r"\1\\mkern1mu(", source)


def kerned_math_spans(source: str) -> str:
    """Apply that spacing inside every `$...$` span, and nowhere else.

    Markdown prose is full of parentheses that follow a letter; only the maths is
    typeset, so only the maths is touched.
    """
    return re.sub(
        r"(?<!\\)(\$\$?)(.+?)(?<!\\)\1",
        lambda m: f"{m.group(1)}{kerned_math(m.group(2))}{m.group(1)}",
        source,
        flags=re.DOTALL,
    )


#: Where the published Markdown is written: beside the page it is the source of, under
#: the same slug. It was `t-018-explainer.md` at the site's root until the papers took
#: their slugs (2026-10-01); that address is still served, as a copy
#: (`render_overview.MOVED_FILES`).
MARKDOWN_OUTPUT = OUTPUT.with_suffix(".md")


#: Every repository path a render reads, repository-relative, stated where the outputs
#: are. The Pages workflow republishes on a change to any of them, and its `paths:`
#: filters are a hand-written list in a different language, so the list drifts unless
#: something compares the two: `test_the_pages_filter_covers_every_render_input` is that
#: comparison. Four inputs had already drifted out of the filter when this was written
#: (think-bl0n) -- the composite SVG the figure shows, the frontier register the opening
#: counts, and the figure record with the module it is read through -- and a change to
#: any of them would have left the deployed page stale with every gate green.
RENDER_INPUTS = (
    CASE,
    THRESHOLD_CASE,
    Path(__file__),
    PACKING / "devtools/site_assets.py",
    *GITHUB_ICON_INPUTS,
    EXPLAINER_SCRIPTS,
    # The front of the paper is written by the component both papers share.
    PACKING / "devtools" / "paper_front.py",
    PACKING / "devtools/profile_links.py",
    PACKING / "contributors/people",
    PACKING / "devtools" / "prepare_n11_lower_bounds_explainer_math.py",
    PACKING / "devtools" / "measure_net_coarsening.py",
    PACKING / "devtools" / "build_composite_figure_data.py",
    PACKING / "devtools" / "render_n11_lower_bounds_explainer_pdf.py",
    PACKING / "devtools" / "sans_instances.py",
    PACKING / "devtools" / "check_print_layout.py",
    PACKING / "devtools" / "probes",
    PACKING / "src" / "sqpack",
    PACKING / "frontier" / "results.yaml",
    FRONTIER_N11,
    PACKING / "atlas" / "known-best" / "composite-figure.json",
    BOUND_CITATIONS,
    PACKING / "atlas" / "known-best" / "rendering" / "n-011.svg",
    *COMPOSITE_ASSETS,
    TEMPLATE,
    PUBLICATION_STYLE,
    MARKDOWN,
    SITE_NAV,
    SITE_NAV_CSS,
    NAVIGATION_SCRIPT,
    PACKING / "devtools/site_navigation.py",
    INLINE_SCRIPT_ASSETS["SITE_HEADROOM"],
    INLINE_SCRIPT_ASSETS["SITE_TOOLTIPS"],
    PAPER_TYPE_CSS,
    PACKING / "devtools" / "render_overview.py",
    PACKING / "devtools" / "templates" / "fonts",
    REPO / "vendor" / "kpress",
    PACKING / "pyproject.toml",
    PACKING / "uv.lock",
)


def _balanced(source: str, start: int, tag: str) -> int:
    """The index just past the `</tag>` that closes the `<tag` opening at `start`."""
    depth = 0
    position = start
    opening = f"<{tag}"
    closing = f"</{tag}>"
    while position < len(source):
        next_open = source.find(opening, position)
        next_close = source.find(closing, position)
        if next_close == -1:
            raise SystemExit(f"{MARKDOWN.name}: an unclosed <{tag}> reached the publisher")
        if next_open != -1 and next_open < next_close:
            depth += 1
            position = next_open + len(opening)
            continue
        depth -= 1
        position = next_close + len(closing)
        if depth == 0:
            return position
    raise SystemExit(f"{MARKDOWN.name}: an unclosed <{tag}> reached the publisher")


_TEX_SPAN = re.compile(r'<span class="(tex(?:-d)?)">(.*?)</span>', re.DOTALL)
_SCREEN_ONLY = re.compile(r'<span class="screen-only">.*?</span>', re.DOTALL)
_ANCHOR = re.compile(r'<a\s[^>]*?href="([^"]*)"[^>]*>(.*?)</a>', re.DOTALL)
_IMG = re.compile(r"<img\s[^>]*>")
_ATTRIBUTE = re.compile(r'(\w[\w-]*)="([^"]*)"')
_SIMPLE_TAG = re.compile(r"</?(?:strong|b|em|i|code|span|br)\b[^>]*>")


def _inline_markdown(fragment: str) -> str:
    """Inline HTML the article uses inside a caption, written as Markdown instead."""
    fragment = _SCREEN_ONLY.sub("", fragment)
    fragment = _TEX_SPAN.sub(
        lambda m: (
            f"$${m.group(2).strip()}$$" if m.group(1) == "tex-d" else f"${m.group(2).strip()}$"
        ),
        fragment,
    )
    fragment = _ANCHOR.sub(
        lambda m: f"[{_inline_markdown(m.group(2))}]({m.group(1)})", fragment
    )
    for opening, closing, mark in (("<strong>", "</strong>", "**"), ("<b>", "</b>", "**")):
        fragment = fragment.replace(opening, mark).replace(closing, mark)
    for opening, closing, mark in (("<em>", "</em>", "*"), ("<i>", "</i>", "*")):
        fragment = fragment.replace(opening, mark).replace(closing, mark)
    fragment = fragment.replace("<code>", "`").replace("</code>", "`")
    fragment = _SIMPLE_TAG.sub("", fragment)
    return re.sub(r"[ \t]*\n[ \t]*", " ", fragment).strip()


def _image_markdown(tag: str) -> str:
    attributes = dict(_ATTRIBUTE.findall(tag))
    return f"![{attributes.get('alt', '').strip()}]({attributes.get('src', '')})"


#: Sentences that only make sense with the page in front of the reader, named by the
#: words they would leak. The class is stripped upstream; this is what notices when it
#: is not, because the failure it guards against is silent by construction -- a leaked
#: span reads as ordinary prose and nothing about the output looks wrong.
_ONLY_ON_SCREEN = re.compile(
    r"\b(?:chooser|hover|tap|drag|click|button|slider|toggle)\b", re.IGNORECASE
)


#: What a reader holding this file alone cannot otherwise work out. Figure 2 carries its
#: image; Figure 1 and Figures 3 through 7 are drawn by the page, so here they are
#: captions with nothing above them -- readable, and describing something the reader
#: cannot see. A reader who does not know that is left assuming an image failed to
#: load, and a reader who wants the drawings has no idea where they are, because the
#: chip row that would have said so is one of the things this edition drops.
_EDITION_NOTE = f"""

> This is the Markdown edition, written by the same render that writes the page. The
> argument is complete here, and every figure's caption states what its figure shows.
> Only Figure 2 carries its image; the rest are drawn by [the page
> itself]({PAGE_URL})."""


def _with_edition_note(document: str) -> str:
    """Put the note between the credits and the first section.

    Anchored on the first heading rather than on the last credit line: the credits are
    a list whose items carry links, and inserting after any one of them by text lands
    inside it and cuts the item in half.
    """
    heading = document.find("\n## ")
    if heading == -1:
        raise SystemExit(f"{MARKDOWN_OUTPUT.name}: no section to put the edition note above")
    return document[:heading] + "\n" + _EDITION_NOTE.strip() + "\n" + document[heading:]


def _refuse_screen_only_prose(document: str) -> None:
    """Refuse to publish prose that addresses a reader who has the page in front of them.

    `screen-only` marks the sentences the interactive page needs and this edition must
    not carry. One leaked once and shipped: `_SCREEN_ONLY` is `re.DOTALL` but was being
    applied per line, so a span opening on one line and closing on the next matched
    nothing and came through as prose. Nothing caught it, because a leaked sentence is
    well-formed Markdown in a well-formed document.

    So the check is on the words rather than on the markup: a published edition that
    tells its reader to hover, tap or use a chooser is wrong however it got that way.
    Refused rather than stripped, because the fix belongs in the template or the
    publisher and a silent repair would hide which.
    """
    leaked = [
        line
        for line in document.split("\n")
        if _ONLY_ON_SCREEN.search(line) and "screen-only" not in line
    ]
    if leaked:
        joined = "\n  ".join(leaked[:5])
        raise SystemExit(
            f"{MARKDOWN_OUTPUT.name}: prose addresses a reader who has the page:\n  {joined}"
        )


def published_markdown(source: str, *, default_slug: str) -> str:
    """The article as a document, for a reader or a model rather than for a browser.

    The page and this file say the same things; they differ in what they can do. A
    canvas the reader drags, a panel of controls, a chooser between certificates and a
    drawn diagram are all apparatus, and none of it survives as text. What the figures
    mean is in their captions, so a figure here is its caption, plus its image where the
    image is a file rather than markup.

    Two reductions beyond that. The page carries one copy of every figure per retained
    certificate and switches between them, which as text would read as the same figure
    stated twice; only the certificate the page opens on is kept. And the front is
    written in this edition's form by the component that wrote the page's
    (`paper_front.published`): the chip row is navigation, whose one purpose is to
    offer this file, so it goes, and the credits are a list rather than a grid of
    spans, so they survive the formatter as separate lines.
    """
    source = paper_front.published(source, FRONT)
    kept = f'<div class="cert-figure" data-cert="{default_slug}"'
    while (start := source.find('<div class="cert-figure"')) != -1:
        end = _balanced(source, start, "div")
        block = source[start:end]
        if not block.startswith(kept):
            source = source[:start] + source[end:]
            continue
        inner = block[block.index(">") + 1 : -len("</div>")]
        source = source[:start] + inner + source[end:]

    while (start := source.find('<div class="fig-choose"')) != -1:
        source = source[:start] + source[_balanced(source, start, "div") :]

    out: list[str] = []
    position = 0
    while (start := source.find("<figure", position)) != -1:
        end = _balanced(source, start, "figure")
        block = source[start:end]
        out.append(source[position:start])
        images = [_image_markdown(tag) for tag in _IMG.findall(block)]
        caption = re.search(r"<figcaption>(.*?)</figcaption>", block, re.DOTALL)
        parts = [*images]
        if caption:
            text = _inline_markdown(caption.group(1))
            if not images:
                # The caption describes colours and outlines this edition cannot show,
                # so it says where they are drawn before it describes them (review of
                # 2026-09-06, D3). The figure number is the caption's own.
                number = re.match(r"\*\*Figure (\d+)", text)
                which = f"Figure {number.group(1)}" if number else "This figure"
                parts.append(
                    f"*{which} is drawn by [the page]({PAGE_URL}); its caption follows.*"
                )
            parts.append(text)
        out.append("\n\n".join(part for part in parts if part))
        position = end
    out.append(source[position:])
    source = "".join(out)

    source = _IMG.sub(lambda m: _image_markdown(m.group(0)), source)
    source = _with_edition_note(source)
    # Every remaining div is a named block whose name is a style. The content is the
    # document; the box around it is the page's.
    source = re.sub(r"</?div\b[^>]*>", "", source)
    source = re.sub(r"</?p\b[^>]*>", "", source)
    source = _inline_markdown_document(source)
    # The page reaches the site's files a level up, which only resolves from where the
    # page is served. This edition is read wherever it is taken -- downloaded, handed to
    # a model, or served at the address it had before the papers moved -- so it names
    # each of those files where the site serves it.
    source = source.replace(f"]({SITE_ROOT}", f"]({SITE_URL}")
    source = re.sub(r"\n{3,}", "\n\n", source).strip() + "\n"
    _refuse_screen_only_prose(source)

    # Formatted by the same tool that owns every other Markdown file here, so the
    # published document wraps the way the repository's prose does. It has to run in
    # process: the Makefile drives the Rust build through `uvx`, and a network fetch
    # inside the page build would make the deploy depend on an index being reachable.
    # `flowmark` is the Python build of the same formatter, pinned in the dev group.
    from flowmark import reformat_text  # noqa: PLC0415

    return reformat_text(source, semantic=True, cleanups=True)


def _inline_markdown_document(source: str) -> str:
    """`_inline_markdown` over a whole document, line structure intact.

    The caption form collapses its input to one line, which is right for a caption and
    wrong for prose, so the paragraph shape is preserved by running the conversion
    within each line rather than over the whole string.

    Screen-only spans are dropped first, over the whole document, and that ordering is
    the point rather than a detail. `_SCREEN_ONLY` is compiled `re.DOTALL` so it can
    span lines, but a per-line pass can never hand it both halves of one: the opening
    line matches nothing, `_SIMPLE_TAG` then strips the bare `<span>` and `</span>` as
    ordinary inline tags, and the sentence survives into a document that has no screen
    to speak of. That is how "The chooser under each figure switches every figure
    between the two at once" reached a published edition with no chooser in it -- a
    silent failure that repeats for every multi-line screen-only span written after it.
    """
    return "\n".join(
        _inline_markdown(line) if line.strip() else ""
        for line in _SCREEN_ONLY.sub("", source).split("\n")
    )


def markdown_source(
    per_certificate: list[dict[str, str]],
    headline_values: dict[str, str],
    shared: dict[str, str],
    *,
    claimed: bool,
) -> str:
    """The article's Markdown with every value filled in: what the page is made of.

    Split out from the render because it is an artifact in its own right, not just an
    intermediate. The template is not publishable -- it carries `{{PLACEHOLDERS}}`, so
    it states no bound and names no number -- and this is the same document with the
    certificate's own values in it.

    The maths is left unkerned here. `kerned_math_spans` inserts `\\mkern1mu` so KaTeX
    does not set an italic function name against its parenthesis, which is a fact about
    typesetting and not about the mathematics; a reader, or a model, reading this file
    should see `s(11)`.
    """
    source = MARKDOWN.read_text(encoding="utf-8")
    if not claimed:
        source = drop_block(source, "CLAIM")
    if not shared["REFINEMENT_URL"]:
        source = drop_block(source, "REFINEMENT")
    comparison = shared["HEADLINE_L_FRAC"] != shared["DEFAULT_L_FRAC"]
    if not comparison and shared["REFINEMENT_URL"]:
        # The refinement still applies when the page shows only the stronger bound.
        source = re.sub(
            r"<!--BEGIN:COMPARISON-->.*?<!--BEGIN:REFINEMENT-->"
            r"(.*?)<!--END:REFINEMENT-->.*?<!--END:COMPARISON-->",
            lambda match: f"({match.group(1).strip()})",
            source,
            flags=re.DOTALL,
        )
    source = drop_block(source, "NO_COMPARISON" if comparison else "COMPARISON")
    unmeasured = [v["SLUG"] for v in per_certificate if not v["COARSEN_BARS"]]
    if unmeasured:
        # Figure 7 is stamped per certificate and switched with the others, so a
        # page where one certificate lacks its measurement would show a figure
        # that vanishes on a switch; the section waits for the measurement.
        print(f"no net-coarsening measurement for {', '.join(unmeasured)}; dropping Figure 7")
        source = drop_block(source, "COARSENING")
    source = expand(source, "FIGURE", per_certificate, article=True)
    source = fill(
        _HTML_COMMENT.sub("", source), {**headline_values, **shared}, where=MARKDOWN.name
    )
    left = {m.group(1) for m in re.finditer(r"\{\{([A-Z_]+)\}\}", source)}
    if left:
        raise SystemExit(f"{MARKDOWN.name}: a substituted value carried {sorted(left)} into it")
    return source


def markdown_body(source: str, *, title: str) -> str:
    """The page body: the Markdown source assembled, then rendered once by kpress.

    Order matters twice. The figures are stamped before anything is
    substituted, so each copy is filled with its own certificate's values, and
    the pass that follows fills the prose once, with the headline certificate's
    values and the shared ones. And every placeholder is
    substituted before the Markdown is parsed, because markdown-it
    percent-encodes a link destination: `[computed]({{RENDERER_URL}})` parsed
    first would leave `href="%7B%7B..."` behind.
    """
    source = kerned_math_spans(source)

    from kpress.format.markdown import parse_markdown  # noqa: PLC0415

    document = parse_markdown(
        source,
        title=title,
        trust_mode="trusted",
        math="auto",
    )
    refused = [d for d in document.diagnostics if d.severity == "error"]
    for diagnostic in document.diagnostics:
        print(f"{MARKDOWN.name}: {diagnostic.severity}: {diagnostic.message}", file=sys.stderr)
    if refused:
        raise SystemExit(f"{MARKDOWN.name} did not render cleanly; refusing to write the page")
    return document.html


class Render(NamedTuple):
    """What one render produces: the page, and the document it is made of."""

    page: str
    markdown: str


# Math that stacks: two storeys or more, so the box is taller than the line box.
_STACKED_MATH = re.compile(r"\\(?:d|t)?frac|\\binom|\\over\b|\\atop\b|\\substack")
# The article's two inline runs. `$$` is display and is deliberately excluded: the
# alternation takes the doubled form first so a display block cannot be read as two
# inline ones.
_INLINE_MATH = re.compile(
    r'<span class="tex">(.*?)</span>|\$\$.*?\$\$|\$([^$\n]+)\$', re.DOTALL
)


def _refuse_stacked_inline_math(source: str) -> None:
    """Refuse a two-storey fraction set in a line of prose.

    A stacked fraction is taller than the line box it sits in. Inline, it pushes the
    line open and lands its numerator and denominator above and below the words on
    either side, which is how `B = \\frac{9977039}{10000000}` read in Figure 6's
    caption. Display math is where a fraction gets to be two storeys; `frac_inline_tex`
    is the spelling for everything else, and the figure readouts already use it.

    Refused rather than rewritten, because the choice belongs at the value's own call
    site: which of the two forms a number wants is a fact about where it is printed.
    """
    stacked = [
        run
        for match in _INLINE_MATH.finditer(source)
        for run in (match.group(1) or match.group(2) or "",)
        if _STACKED_MATH.search(run)
    ]
    if stacked:
        joined = "\n  ".join(stacked[:5])
        raise SystemExit(
            f"{MARKDOWN.name}: stacked math in a line of prose; use `frac_inline_tex`:\n"
            f"  {joined}"
        )


def render(certificate_paths: tuple[Path, ...], *, full_sweep: bool = False) -> Render:
    """One page for every certificate given, the first shown by default."""
    if not certificate_paths:
        raise SystemExit("no certificate to render")
    facts = [derive(path, full_sweep=full_sweep) for path in certificate_paths]
    if len({f.n for f in facts}) != 1:
        raise SystemExit("the certificates on one page must all be for the same n")
    if len({slug(f) for f in facts}) != len(facts):
        raise SystemExit("two certificates share an outer side; their ids would collide")
    headline = max(facts, key=lambda f: f.outer_side)
    toggle = certificate_switch(facts, headline)
    per_certificate = [
        certificate_substitutions(f, default=facts[0], toggle=toggle) for f in facts
    ]
    for values in per_certificate:
        values["CERTIFICATE_SCRIPT"] = certificate_script(values)

    shared = shared_substitutions(facts, headline, facts[0])
    claimed = (
        all(claim_path(f).is_file() and slug(f) in MEASURED_SECONDS for f in facts)
        and slug(headline) in PINNED_SECONDS
    )
    if claimed:
        shared.update(claim_substitutions(headline, facts[0]))
    else:
        print("a certificate lacks a claim document or a timing; the page drops that section")
    static = kpress_static()
    headline_values = per_certificate[facts.index(headline)]
    source = markdown_source(per_certificate, headline_values, shared, claimed=claimed)
    _refuse_stacked_inline_math(source)
    # A link to another paper of the series is page-relative on the page and the site's
    # address in the Markdown edition, which is read away from the site.
    prose = markdown_body(
        paper_links.fill_paper_links(source, edition="page"),
        title=f"s({shared['N']}) >= {shared['HEADLINE_L_FRAC']}",
    )
    # The sprite leads the body the way kpress's own renderer places it: the copy
    # button on a code block draws its glyph from a fragment of it.
    body = f"{icon_sprite(static)}\n{prose}"
    shell = expand(
        TEMPLATE.read_text(encoding="utf-8"), "SCRIPT", per_certificate, article=False
    )
    page = fill(shell, shell_substitutions(static, shared, body), where=TEMPLATE.name)
    assert_self_contained(page)
    return Render(
        page=page,
        markdown=published_markdown(
            paper_links.fill_paper_links(source, edition="markdown"),
            default_slug=slug(facts[0]),
        ),
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--certificate",
        type=Path,
        action="append",
        help="a certificate to explain; repeatable, first is shown by default "
        "(default: the retained 19/5 and 381/100 certificates for n = 11)",
    )
    parser.add_argument(
        "--site",
        type=Path,
        default=SITE,
        help="the site's root: the page and its Markdown are written under papers/ in it, "
        "and the atlas's files the page shows at the root itself",
    )
    parser.add_argument(
        "--prepare-math",
        action="store_true",
        help="compatibility flag; published math is always prepared using pinned Chromium",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit non-zero if the committed page differs from a fresh render",
    )
    parser.add_argument(
        "--verify-condition-5",
        action="store_true",
        help="sweep every direction before rendering; the case replay gate decides the same "
        "condition, so this is for a release build rather than an edit loop",
    )
    parser.add_argument(
        "--emit-katex-css",
        action="store_true",
        help="write the self-contained, pruned KaTeX CSS used by repository pages",
    )
    args = parser.parse_args(argv)

    # The workbench package shares the explainer's exact font-pruning contract. Expose it
    # through a process boundary so a package-installed builder can run from any working
    # directory without making the repository's uninstalled `devtools` tree importable.
    if args.emit_katex_css:
        sys.stdout.write(katex_css(kpress_static()))
        return 0

    # Paths are resolved here, once: a relative `--certificate` or `--site`
    # used to render the whole page and then fail on `relative_to`.
    site = args.site.resolve()
    output = site / SITE_PATH
    label = output.relative_to(REPO).as_posix() if output.is_relative_to(REPO) else str(output)
    certificates = (
        tuple(path.resolve() for path in args.certificate) if args.certificate else WALKTHROUGH
    )
    rendered = render(certificates, full_sweep=args.verify_condition_5)
    page = rendered.page
    from devtools.prepare_n11_lower_bounds_explainer_math import (  # noqa: PLC0415
        prepare_math_html,
    )

    page = prepare_math_html(page)
    assert_self_contained(page)
    from devtools import site_assets  # noqa: PLC0415

    page = page.replace(favicon_html(inline=True), favicon_html(root="../"))
    page, assets = site_assets.link_inline_assets(page, SITE_PATH)
    document = output.with_name(MARKDOWN_OUTPUT.name)
    written = ((output, page), (document, rendered.markdown))
    if args.check:
        if site_assets.stale_assets(site, assets):
            raise SystemExit("stale paper assets")
        for path, content in written:
            name = path.relative_to(REPO).as_posix() if path.is_relative_to(REPO) else str(path)
            if not path.is_file():
                print(f"{name} has not been rendered", file=sys.stderr)
                return 1
            if path.read_bytes() != content.encode("utf-8"):
                print(f"{name} is stale; rerender it", file=sys.stderr)
                return 1
        print(f"{label} is current")
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    for path, content in written:
        with atomic_output_file(path) as temporary:
            temporary.write_text(content, encoding="utf-8")
    site_assets.write_assets(site, assets)
    # At the site's root, not beside the page: the overview links these files by name,
    # as it did before the papers moved under `papers/`.
    for asset in COMPOSITE_ASSETS:
        shutil.copyfile(asset, site / asset.name)
    print(f"wrote {label} ({len(page) / 1024:.0f} KB)")
    name = (
        document.relative_to(REPO).as_posix()
        if document.is_relative_to(REPO)
        else str(document)
    )
    print(f"wrote {name} ({len(rendered.markdown) / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
