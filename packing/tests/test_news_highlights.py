"""The home page's News box keeps the canonical News articles and their public metadata,
under the archive's own significance filter in its compact form."""

from __future__ import annotations

import copy
import html
import inspect
import json
import re
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from itertools import pairwise

import pytest

from devtools import (
    activity_chart,
    check_colour_tokens,
    check_results,
    news_highlights,
    render_changelog,
    render_overview,
    site_topics,
    site_urls,
)
from devtools.profile_links import public_names


@pytest.fixture(scope="module")
def document() -> render_changelog.Document:
    return render_changelog.load()


def _entry(identifier: str, day: str, score: int) -> render_changelog.Document:
    return {
        "id": identifier,
        "date": day,
        "result_ids": ["T-154"],
        "significance": {"score": score, "rationale": "A News article."},
    }


def test_the_box_opens_on_s5_alone_whenever_news_holds_enough_s5_articles() -> None:
    """The opening levels (`default_levels`; the owner, 22 October 2026: "preselected to
    S5 when there are enough S5 items for the box, else S4+S5"): S5 alone where News holds
    `LIMIT` S5 articles, however old, and S4 and S5 where it holds fewer. An article
    outside News, below S3 or excluded, never counts. No age rule applies (#736's review
    B, finding B1)."""
    limit = news_highlights.LIMIT
    assert limit == 3
    assert not hasattr(news_highlights, "FRESH_DAYS")
    # The S5 articles are a year older than the rest, which does not matter.
    fives = [_entry(f"five-{index}", f"2025-10-0{index + 1}", 5) for index in range(limit)]
    others = [
        _entry("four", "2026-10-20", 4),
        _entry("three", "2026-10-21", 3),
        _entry("two", "2026-10-22", 2),
        {**_entry("excluded", "2026-10-22", 5), "news_exclusion": "Retained history only."},
    ]
    full = {"entries": [*fives, *others]}
    assert news_highlights.default_levels(full) == (5,)
    assert [entry["id"] for entry in news_highlights.highlights(full)] == [
        f"five-{index}" for index in reversed(range(limit))
    ]
    # Two S5 articles and an excluded one are not enough.
    short = {"entries": [*fives[1:], *others]}
    assert news_highlights.default_levels(short) == render_changelog.NEWS_LEVELS
    assert render_changelog.NEWS_LEVELS == (4, 5)
    assert [entry["id"] for entry in news_highlights.highlights(short)] == [
        "four",
        *(f"five-{index}" for index in reversed(range(1, limit))),
    ]
    assert news_highlights.default_levels({"entries": others}) == (4, 5)
    assert not news_highlights.highlights({"entries": []})


def test_on_the_record_the_box_opens_on_s5_while_news_holds_enough_of_them(
    document: render_changelog.Document,
) -> None:
    """On the record: News holds at least `LIMIT` S5 articles, so the box opens on S5 and
    shows the newest `LIMIT` of them. With all but `LIMIT - 1` of them rescored S4 it opens
    on S4 and S5. The rule takes no day, so the render is the same on any day."""
    fives = [
        entry
        for entry in render_changelog.news_entries(document)
        if render_changelog.entry_significance(entry)["score"] == 5
    ]
    assert len(fives) >= news_highlights.LIMIT
    assert news_highlights.default_levels(document) == (5,)
    assert list(news_highlights.highlights(document)) == fives[: news_highlights.LIMIT]
    assert list(inspect.signature(news_highlights.default_levels).parameters) == ["document"]
    fewer = copy.deepcopy(document)
    kept = {entry["id"] for entry in fives[: news_highlights.LIMIT - 1]}
    for entry in fewer["entries"]:
        if entry["id"] not in kept and entry["significance"]["score"] == 5:
            entry["significance"]["score"] = 4
    assert news_highlights.default_levels(fewer) == (4, 5)
    shown = news_highlights.highlights(fewer)
    assert len(shown) == news_highlights.LIMIT
    assert all(entry["significance"]["score"] in (4, 5) for entry in shown)


def test_the_box_always_shows_its_newest_few_however_long_ago_they_were() -> None:
    """The owner, 3 November 2026: the home page "consistently shows both", the last few
    News items and the Changelog's last few days under them. News reads no date but its
    articles' own, as the Changelog section's window does, so a quiet year leaves the
    box full: the newest `LIMIT` at its opening levels, two years old or not."""
    limit = news_highlights.LIMIT
    first = date(2024, 1, 15)
    stale = [
        _entry(f"stale-{index:03d}", (first + timedelta(days=index)).isoformat(), 4)
        for index in range(limit + 2)
    ]
    document = {"entries": stale}
    assert news_highlights.default_levels(document) == render_changelog.NEWS_LEVELS
    assert [entry["id"] for entry in news_highlights.highlights(document)] == [
        f"stale-{index:03d}" for index in reversed(range(2, limit + 2))
    ]


def test_the_box_carries_the_newest_of_each_level_in_frozen_date_and_id_order() -> None:
    """Any choice of levels finds its newest `LIMIT` among the carried articles: the
    newest `LIMIT` at each level, in News order, ties on a day broken by id."""
    entries = [
        _entry("z-third", "2026-10-12", 5),
        _entry("low-score", "2026-10-14", 4),
        _entry("a-second", "2026-10-12", 5),
        _entry("older", "2026-09-29", 5),
        _entry("newest", "2026-10-13", 5),
        _entry("oldest", "2026-09-28", 5),
        _entry("three", "2026-10-15", 3),
        {**_entry("excluded", "2026-10-16", 5), "news_exclusion": "Retained history only."},
    ]
    for ordered in (entries, list(reversed(entries))):
        document = {"entries": ordered}
        assert [entry["id"] for entry in news_highlights.carried(document)] == [
            "three",
            "low-score",
            "newest",
            "a-second",
            "z-third",
        ]
        assert [entry["id"] for entry in news_highlights.highlights(document)] == [
            "newest",
            "a-second",
            "z-third",
        ]


def test_the_box_follows_new_s5_articles_with_and_without_t194(
    document: render_changelog.Document,
) -> None:
    """On the record today, and with the S5 article for T-194 of 16 October that another
    lane adds: the box opens on S5 whenever News holds three S5 articles, and leads with
    the newest of them."""
    for added in (False, True):
        data = copy.deepcopy(document)
        if added and not any(
            "T-194" in entry.get("result_ids", []) for entry in data["entries"]
        ):
            model = next(
                entry
                for entry in render_changelog.news_entries(data)
                if render_changelog.entry_significance(entry)["score"] == 5
            )
            data["entries"].append(
                {**copy.deepcopy(model), "id": "t194-for-this-test", "date": "2026-10-16"}
            )
        fives = [
            entry
            for entry in render_changelog.news_entries(data)
            if render_changelog.entry_significance(entry)["score"] == 5
        ]
        levels = news_highlights.default_levels(data)
        assert levels == ((5,) if len(fives) >= news_highlights.LIMIT else (4, 5))
        shown = news_highlights.highlights(data)
        assert len(shown) == news_highlights.LIMIT
        if levels == (5,):
            assert list(shown) == fives[: news_highlights.LIMIT]
        if added:
            assert shown[0]["date"] >= "2026-10-16"


def _cards(rendered: str) -> dict[str, str]:
    return {
        identifier: card
        for card, identifier in re.findall(
            r'(<section (?:hidden )?class="site-news-day"[^>]*>.*?data-news-entry="([^"]+)"'
            r".*?</section>)",
            rendered,
            re.DOTALL,
        )
    }


def test_homepage_and_archive_render_the_same_articles_and_cards(
    document: render_changelog.Document,
) -> None:
    before = copy.deepcopy(document)
    carried = news_highlights.carried(document)
    selected = news_highlights.highlights(document)
    rendered = news_highlights.render(document)
    archive = render_changelog.render_news(document)
    preview_cards = _cards(rendered)
    archive_cards = _cards(archive)
    assert list(preview_cards) == [entry["id"] for entry in carried]
    shown = [
        identifier
        for identifier, card in preview_cards.items()
        if card.startswith('<section class="site-news-day"')
    ]
    assert shown == [entry["id"] for entry in selected]
    assert 0 < len(shown) <= news_highlights.LIMIT
    assert f'data-news data-news-limit="{news_highlights.LIMIT}"' in rendered
    assert "site-result-status" not in rendered
    assert "data-kind=" not in rendered
    for entry in carried:
        identifier = entry["id"]
        anchor = render_changelog.entry_anchor(identifier)
        # Which cards start hidden is each list's own choice.
        preview = preview_cards[identifier].replace("<section hidden ", "<section ", 1)
        canonical = archive_cards[identifier].replace("<section hidden ", "<section ", 1)
        # Preview titles link to the full archive. Daily bookmarks occur only once.
        preview = re.sub(
            r'<h3><a href="news.html#[^"]+">(.*?)</a></h3>', r"<h3>\1</h3>", preview
        )
        preview = re.sub(r'<div id="changelog-date-[^"]+"></div>\n?', "", preview)
        canonical = re.sub(r'<div id="changelog-date-[^"]+"></div>\n?', "", canonical)
        assert preview == canonical
        assert f'id="{anchor}"' in preview
        assert f'data-news-day="{entry["date"]}"' in preview
        assert (
            f"<h3>{render_changelog.inline_html(entry['title'], allow_links=False)}</h3>"
            in preview
        )
        assert render_changelog.news_topics(entry.get("topics", [])) in preview
        assert preview.count('class="site-significance"') == 1
        assert f'aria-controls="{anchor}-body"' in preview
        assert f'href="news.html#{anchor}"' in rendered
    assert document == before


def test_homepage_draws_the_archives_significance_filter_compact_and_preselected(
    document: render_changelog.Document,
) -> None:
    """The box's filter is the archive's own significance widget, drawn by the one
    function both call, in its compact form: the same buttons, titles and legend, pressed
    at the box's opening levels, with no topics or reset, and the archive's live count
    kept for screen readers out of sight (#736's review A, finding A5), all hidden until
    the script shows it."""
    rendered = news_highlights.render(document)
    archive = render_changelog.render_news(document)
    levels = news_highlights.default_levels(document)
    widget = render_changelog.news_significance_filter(levels)
    assert rendered.startswith(
        '<div class="site-news-filters site-news-filters-compact sans-text" '
        f"data-news-filters data-site-tooltip-outside hidden>{widget}"
        f"{render_changelog.NEWS_EMPTY}"
        '<span class="site-visually-hidden" data-news-count role="status" '
        'aria-live="polite"></span></div>'
    )
    assert render_changelog.news_significance_filter() in archive
    assert re.findall(r'data-news-score="(\d)"[^>]*aria-pressed="true"', widget) == [
        str(level) for level in levels
    ]
    for absent in ('aria-labelledby="news-topics-label"', "data-news-reset"):
        assert absent not in rendered
        assert absent in archive
    for rendered_list in (rendered, archive):
        assert rendered_list.count('role="status" aria-live="polite"') == 1
    # The archive itself still opens on S4 and S5 under its full filters.
    assert re.findall(
        r'data-news-score="(\d)"[^>]*aria-pressed="true"',
        archive.split('aria-labelledby="news-topics-label"', 1)[0],
    ) == ["4", "5"]


def test_an_archive_given_levels_presses_the_levels_it_shows(
    document: render_changelog.Document,
) -> None:
    """`render_news(selected=...)` without a limit opens the archive on those levels: its
    filter presses them, which is what `news-filters.js` starts from, and its cards at
    any other level start hidden (#736's review A, finding A7)."""
    archive = render_changelog.render_news(document, selected=(5,))
    controls = archive.split('aria-labelledby="news-topics-label"', 1)[0]
    assert re.findall(r'data-news-score="(\d)"[^>]*aria-pressed="true"', controls) == ["5"]
    for card in _cards(archive).values():
        five = 'data-news-score="5"' in card.split(">", 1)[0]
        assert card.startswith("<section hidden ") is not five


def test_a_box_with_no_news_says_so_and_draws_no_filter() -> None:
    """With no News article, the box says "No news yet." and draws no filter, rather than
    an empty list under a filter that says nothing matches (#736's review A, finding
    A8)."""
    # Below S3 nothing is News; the archive's frozen entries keep their dates.
    empty = copy.deepcopy(render_changelog.load())
    for entry in empty["entries"]:
        entry["significance"]["score"] = 2
    assert not render_changelog.news_entries(empty)
    rendered = news_highlights.render(empty)
    assert rendered == (
        '<div class="site-news" data-news data-news-limit="3" data-contributor-plain>'
        "<p>No news yet.</p></div>"
    )
    assert "data-news-filters" not in rendered
    assert "No news matches" not in rendered


def test_news_keeps_both_reported_proofs_and_their_complete_qualification_text(
    document: render_changelog.Document,
) -> None:
    cards = _cards(render_changelog.render_news(document))
    fitzharding = cards["fitzharding-n17-reported-proof"]
    overbeck = cards["overbeck-n17-candidate-proof"]
    for card in (fitzharding, overbeck):
        assert 'data-news-topic="optimality">Optimality</span>' in card
        assert 'data-news-topic="verification">Verification</span>' in card
        assert 'data-news-topic="formalization"' not in card
        assert 'datetime="2026-10-13"' in card
    assert "V0/C1" in overbeck
    assert "V3/C1 based on the inspected source build" in fitzharding
    assert "Independent confirmation of the complete build is pending" in fitzharding
    assert "The full capture computation" in overbeck
    assert "These samples do not confirm the whole" in overbeck
    assert 'href="https://squaremath.org/result/t-154.html"' in fitzharding
    assert 'href="https://squaremath.org/result/t-153.html"' in overbeck


def test_homepage_leads_with_the_s12_and_s19_lean_proof_reports(
    document: render_changelog.Document,
) -> None:
    # The three newest S5 items lead the box, all three of 29 December in id order: the
    # intake pass with Joost de Winter's reported proofs and Hakan Karakuş's lower bounds
    # (T-576..T-585 at V0/C0, with T-581/T-582 at V3/C3), de Winter's reported
    # s(775) = 28 and s(832) = 29 (T-588/T-589 at V0/C0, PR 1502), and his reported
    # s(891) = 30 and s(1671) = 41 (T-586/T-587 at V0/C0, PR 1499). Earlier S5 items,
    # including Wave 6 PR 2's beyond-horizon V3/C2 milestones and A3 reports
    # (T-540..T-555, 28 December), Wave 6 PR 1's confirmed Lean 4 milestones at n = 17,
    # 19, and 28 (T-465, T-534..T-539), Poojan Vachharajani's reported proofs of
    # s(43) = 7 and s(248) = 16 (T-530/T-531), de Winter's s(30) proof T-464, FFMeat's
    # initial s(28) report T-465, and Vachharajani's s(38) and infinite-family proofs
    # T-466/T-467, stay in the archive. De Winter's reported s(1590) = 40 (T-590 at
    # V0/C0, PR 1503, 29 December) is S4: the box carries it second, in the day's id
    # order, hidden until a reader adds S4 to the choice.
    cards = _cards(news_highlights.render(document))
    archive_cards = _cards(render_changelog.render_news(document))
    shown = [key for key, card in cards.items() if not card.startswith("<section hidden ")]
    assert shown[:3] == [
        "intake-2026-12-29-de-winter-karakus-reported",
        "intake-2026-12-29-de-winter-s775-s832",
        "intake-2026-12-29-de-winter-s891-s1671",
    ]
    assert list(cards)[:5] == [
        "asymptotic-reviews-karakus-li-2026-12-30",
        "intake-2026-12-29-de-winter-karakus-reported",
        "intake-2026-12-29-de-winter-s1590",
        "intake-2026-12-29-de-winter-s775-s832",
        "intake-2026-12-29-de-winter-s891-s1671",
    ]
    asym_rev = cards["asymptotic-reviews-karakus-li-2026-12-30"]
    assert asym_rev.startswith("<section hidden ")
    assert 'data-news-score="4"' in asym_rev.split(">", 1)[0]
    assert 'datetime="2026-12-30"' in asym_rev
    assert "A-047" in asym_rev
    assert "A-049" in asym_rev
    s1590 = cards["intake-2026-12-29-de-winter-s1590"]
    assert s1590.startswith("<section hidden ")
    assert 'data-news-score="4"' in s1590.split(">", 1)[0]
    assert 'datetime="2026-12-29"' in s1590
    assert "T-590" in s1590
    assert "V0/C0" in s1590
    s775 = cards["intake-2026-12-29-de-winter-s775-s832"]
    assert 'datetime="2026-12-29"' in s775
    assert "T-588" in s775
    assert "T-589" in s775
    assert "V0/C0" in s775
    s891 = cards["intake-2026-12-29-de-winter-s891-s1671"]
    assert 'datetime="2026-12-29"' in s891
    assert "T-586" in s891
    assert "T-587" in s891
    assert "V0/C0" in s891
    intake = cards["intake-2026-12-29-de-winter-karakus-reported"]
    assert 'datetime="2026-12-29"' in intake
    assert "V0/C0" in intake
    assert "V3/C3" in intake
    w6pr2 = archive_cards["wave6-pr2-beyond-horizon-and-a3-registrations"]
    assert 'datetime="2026-12-28"' in w6pr2
    assert "T-540" in w6pr2
    assert "T-541" in w6pr2
    assert "T-542" in w6pr2
    assert "V3/C2" in w6pr2
    w6pr1 = archive_cards["wave6-pr1-lean-formalizations-t465-t537-t538"]
    assert 'datetime="2026-12-27"' in w6pr1
    assert "T-465" in w6pr1
    assert "T-537" in w6pr1
    assert "T-538" in w6pr1
    assert "V3/C2" in w6pr1
    assert "V3/C3" in w6pr1
    s43 = archive_cards["vachharajani-t530-t531-s43-s248-lean"]
    assert 'datetime="2026-12-25"' in s43
    assert "T-530" in s43
    assert "T-531" in s43
    assert "V0/C0" in s43
    s30 = archive_cards["de-winter-t464-s30-audited"]
    assert 'datetime="2026-12-23"' in s30
    assert "T-464" in s30
    assert "V3/C2" in s30
    s28 = archive_cards["ffmeat-t465-s28-lean-reported"]
    assert 'datetime="2026-12-23"' in s28
    assert "T-465" in s28
    assert "V0/C1" in s28
    s38 = archive_cards["vachharajani-t466-t467-s38-families-lean"]
    assert 'datetime="2026-12-23"' in s38
    assert "T-466" in s38
    assert "T-467" in s38
    assert "V0/C1" in s38
    bystrov = archive_cards["bystrov-s18-lean4-formalization-t451"]
    assert 'datetime="2026-12-20"' in bystrov
    assert "T-451" in bystrov
    assert "V0/C1" in bystrov
    s18 = archive_cards["mira-cult-gold14526-s18-optimality-confirmed"]
    assert 'datetime="2026-12-20"' in s18
    assert "T-383" in s18
    assert "T-455" in s18
    assert "V3/C3" in s18
    s31 = archive_cards["wlo2-de-winter-t382-s31-proved"]
    assert 'datetime="2026-12-20"' in s31
    assert "T-382" in s31
    assert "T-459" in s31
    assert "V3/C3" in s31
    k2m7 = archive_cards["k2-minus-7-family-breakthrough-and-201-lower-bounds"]
    assert 'datetime="2026-12-19"' in k2m7
    assert "T-437" in k2m7
    assert "V3/C3" in k2m7
    family = archive_cards["k2-minus-6-family-breakthrough-25-cases-closed"]
    assert 'datetime="2026-12-16"' in family
    assert "T-424" in family
    assert "V3/C3" in family
    top = archive_cards["de-winter-1227-s20-optimality-verified"]
    assert 'datetime="2026-12-15"' in top
    assert "T-397" in top
    assert "V3/C3" in top
    s17 = archive_cards["drtorkal-1253-s17-optimality-and-six-ball"]
    assert 'datetime="2026-12-15"' in s17
    assert "T-417" in s17
    assert "V3/C3" in s17
    s190 = archive_cards["vachharajani-1261-s190-optimality"]
    assert 'datetime="2026-12-15"' in s190
    assert "T-421" in s190
    assert "V3/C3" in s190
    earlier = archive_cards["v0-optimality-and-formalizations-t382-t386"]
    assert 'datetime="2026-12-11"' in earlier
    assert "T-382" in earlier
    assert "V0/C1" in earlier
    lead = archive_cards["wlo2-s27-exact-optimality"]
    assert 'datetime="2026-12-07"' in lead
    assert "T-367" in lead
    assert "V3/C3" in lead
    assert 'href="https://squaremath.org/results.html#t-367"' in lead
    assert (
        'datetime="2026-12-07"' in archive_cards["karakus-asymptotic-waste-and-deficiency-lean"]
    )
    latest = archive_cards["jatloe-n12-reported-proof"]
    assert 'datetime="2026-10-25"' in latest
    assert "T-245 remains reported at V0/C0" in latest
    assert "the Lean build has not been replayed" in latest
    assert 'href="https://squaremath.org/result/t-245.html"' in latest
    card = archive_cards["fitzharding-n19-reported-proof"]
    assert 'datetime="2026-10-16"' in card
    assert "V0/C1" in card
    assert "the Lean build has not been replayed here" in card
    assert 'href="https://squaremath.org/result/t-194.html"' in card


def test_ahmed_article_keeps_the_result_and_explainer_reachable(
    document: render_changelog.Document,
) -> None:
    # Newer S5 announcements have moved it off the homepage; the archive keeps it.
    card = _cards(render_changelog.render_news(document))["ahmed-eleven-square-optimality"]
    assert 'datetime="2026-09-30"' in card
    assert "V3/C3" in card
    assert "a second independent proof method" in card
    assert 'href="https://squaremath.org/result/t-060.html"' in card
    assert 'href="https://squaremath.org/papers/n11-optimality-review.html"' in card


def test_homepage_and_archive_link_preferred_names_directly_to_reviewed_profiles(
    document: render_changelog.Document,
) -> None:
    expected = {
        "asymptotic-reviews-karakus-li-2026-12-30": (
            ("Hakan Karakuş", "hakan-karakus"),
            ("Xingchen Li", "xingchen-li"),
        ),
        "bystrov-s18-lean4-formalization-t451": (("Viktor Bystrov", "viktor-bystrov"),),
        "daniel-1245-above-integer-lower-bounds-lean": (
            ("Evan Daniel", "evan-daniel"),
            ("Hakan Karakuş", "hakan-karakus"),
        ),
        "hosono-1249-uniform-deficiency-upper-bound": (("Hiroaki Hosono", "hiroaki-hosono"),),
        "strydom-1329-s19-optimality-confirmed": (
            ("Migael Strydom", "migael-strydom"),
            ("Oscar Fitzharding", "oscar-fitzharding"),
        ),
        "k2-minus-7-family-breakthrough-and-201-lower-bounds": (
            ("Hakan Karakuş", "hakan-karakus"),
            ("Joost de Winter", "joost-de-winter"),
            ("Poojan Vachharajani", "poojan-vachharajani"),
        ),
        "wlo2-de-winter-t382-s31-proved": (("Joost de Winter", "joost-de-winter"),),
        "k2-minus-6-family-breakthrough-25-cases-closed": (
            ("Poojan Vachharajani", "poojan-vachharajani"),
            ("Joost de Winter", "joost-de-winter"),
            ("Hakan Karakuş", "hakan-karakus"),
        ),
        "de-winter-1227-s20-optimality-verified": (("Joost de Winter", "joost-de-winter"),),
        "drtorkal-1253-s17-optimality-and-six-ball": (
            ("DrTorkal", "drtorkal"),
            ("Marc Leonard Overbeck", "marc-leonard-overbeck"),
        ),
        "vachharajani-1261-s190-optimality": (("Poojan Vachharajani", "poojan-vachharajani"),),
        "de-winter-1227-s20-optimality-reported": (("Joost de Winter", "joost-de-winter"),),
        "karakus-1228-half-integer-lower-bounds": (("Hakan Karakuş", "hakan-karakus"),),
        "wlo2-s27-exact-optimality": (
            ("Frits Göbel", "f-gobel"),
            ("Hiroaki Hosono", "hiroaki-hosono"),
        ),
        "fitzharding-n19-reported-proof": (
            ("Oscar Fitzharding", "oscar-fitzharding"),
            ("Robert Wainwright", "robert-wainwright"),
        ),
        "fitzharding-n17-reported-proof": (
            ("Oscar Fitzharding", "oscar-fitzharding"),
            ("John Bidwell", "john-bidwell"),
            ("Marc Leonard Overbeck", "marc-leonard-overbeck"),
            ("Hiroaki Hosono", "hiroaki-hosono"),
        ),
        "overbeck-n17-candidate-proof": (
            ("Marc Leonard Overbeck", "marc-leonard-overbeck"),
            ("John Bidwell", "john-bidwell"),
        ),
        "ahmed-eleven-square-optimality": (
            ("Manasseh Ahmed", "manasseh-ahmed"),
            ("Walter Trump", "walter-trump"),
            ("Joshua Levy", "joshua-levy"),
            ("Marc Leonard Overbeck", "marc-leonard-overbeck"),
        ),
        "de-winter-t464-s30-audited": (("Joost de Winter", "joost-de-winter"),),
        "vachharajani-t466-t467-s38-families-lean": (
            ("Poojan Vachharajani", "poojan-vachharajani"),
        ),
        "vachharajani-t530-t531-s43-s248-lean": (
            ("Poojan Vachharajani", "poojan-vachharajani"),
        ),
        "intake-2026-12-29-de-winter-karakus-reported": (
            ("Joost de Winter", "joost-de-winter"),
            ("Hakan Karakuş", "hakan-karakus"),
        ),
        "intake-2026-12-29-de-winter-s891-s1671": (("Joost de Winter", "joost-de-winter"),),
        "intake-2026-12-29-de-winter-s775-s832": (("Joost de Winter", "joost-de-winter"),),
        "intake-2026-12-29-de-winter-s1590": (("Joost de Winter", "joost-de-winter"),),
    }
    home = news_highlights.render(document)
    archive = render_changelog.render_news(document)
    # The archive carries every article; the box the newest of each level, so these
    # leave it in time.
    assert set(expected) & set(_cards(home))
    limited = f' data-news-limit="{news_highlights.LIMIT}"'
    for rendered, attributes, every in ((home, limited, False), (archive, "", True)):
        # The names stay plain links, since their container says so once and the profile
        # popover leaves every profile link inside it alone.
        assert (
            f'<div class="site-news" data-news{attributes} data-contributor-plain>' in rendered
        )
        cards = _cards(rendered)
        assert "intake-2026-12-29-de-winter-s1590" in cards
        assert "intake-2026-12-29-de-winter-s775-s832" in cards
        assert "intake-2026-12-29-de-winter-s891-s1671" in cards
        assert "intake-2026-12-29-de-winter-karakus-reported" in cards
        if every:
            assert "wave6-pr2-beyond-horizon-and-a3-registrations" in cards
            assert "wave6-pr1-lean-formalizations-t465-t537-t538" in cards
            assert "vachharajani-t530-t531-s43-s248-lean" in cards
            assert "de-winter-t464-s30-audited" in cards
            assert "vachharajani-t466-t467-s38-families-lean" in cards
            assert "bystrov-s18-lean4-formalization-t451" in cards
            assert "wlo2-de-winter-t382-s31-proved" in cards
            assert "wlo2-s27-exact-optimality" in cards
            assert "fitzharding-n19-reported-proof" in cards
        for identifier, people in expected.items():
            if identifier not in cards and not every:
                continue
            card = cards[identifier]
            for _preferred_name, profile_id in people:
                label = public_names()[profile_id].label
                assert f'<a href="profiles/{profile_id}.html">{html.escape(label)}</a>' in card
            assert "data-person" not in card


@pytest.mark.parametrize("suffix", ["", "?plain=1&view=full#accounts"])
def test_inline_news_converts_repository_profile_links_once(suffix: str) -> None:
    target = f"packing/contributors/people/hiroaki-hosono.md{suffix}"
    rendered = render_changelog.inline_html(f"Reviewed by [Hiroaki Hosono]({target}).")
    canonical = html.escape(f"profiles/hiroaki-hosono.html{suffix}", quote=True)
    assert rendered == f'Reviewed by <a href="{canonical}">Hiroaki Hosono</a>.'
    math = render_changelog.inline_html(rf"$\href{{{target}}}{{H}}$")
    assert "<math" in math
    assert f'href="{canonical}"' in math


def test_inline_news_keeps_authored_preferred_names_and_styling() -> None:
    target = "packing/contributors/people/hiroaki-hosono.md"
    for label, styled in (
        ("**Hiroaki Hosono**", "<strong>Hiroaki Hosono</strong>"),
        (
            "*Reviewed by **Hiroaki Hosono***",
            "<em>Reviewed by <strong>Hiroaki Hosono</strong></em>",
        ),
    ):
        rendered = render_changelog.inline_html(
            f"Hiroaki Hosono; [{label}]({target}); "
            "[**Hiroaki Hosono**](https://example.org/proof); Hiroaki Hosono."
        )
        assert rendered == (
            f'Hiroaki Hosono; <a href="profiles/hiroaki-hosono.html">{styled}</a>; '
            '<a href="https://example.org/proof"><strong>Hiroaki Hosono</strong></a>; '
            "Hiroaki Hosono."
        )


@pytest.mark.parametrize(
    ("target", "message"),
    [
        ("packing/contributors/people/missing-person-not-a-profile.md", "missing repository"),
        ("packing/contributors/people/%252e%252e/README.md", "repository-relative"),
        ("packing/contributors/people/hiroaki-hosono.md?x=%3Cscript%3E", "unsafe"),
    ],
)
def test_inline_news_rejects_missing_and_unsafe_profile_targets(
    target: str, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        render_changelog.inline_html(f"[Person]({target})")


def test_news_schema_uses_the_shared_topic_vocabulary() -> None:
    import yaml  # noqa: PLC0415

    schema = yaml.safe_load(render_changelog.SCHEMA.read_text())
    entry = schema["$defs"]["entry"]
    assert set(entry["properties"]["topics"]["items"]["enum"]) == set(
        render_changelog.NEWS_TOPICS
    )
    assert set(render_changelog.NEWS_TOPICS) == set(site_topics.TOPICS) - {
        "correction",
        "audit",
    }
    assert set(check_results.KINDS) <= set(site_topics.TOPICS)
    assert site_topics.topic_label("lower-bound") == "Lower bound"
    assert site_topics.topic_label("upper-bound") == "Upper bound"
    with pytest.raises(ValueError, match="unknown topic"):
        site_topics.topic_label("unregistered")
    with pytest.raises(ValueError, match="unknown topic"):
        site_topics.topic_label("documentation")
    filters = render_changelog.news_filters()
    for topic in ("documentation", "correction", "audit"):
        assert f'data-news-topic="{topic}"' not in filters
        with pytest.raises(ValueError, match="unknown News topic"):
            render_changelog.news_topics([topic])


_ACTIVITY_SVG_NS = {"svg": "http://www.w3.org/2000/svg"}


def test_activity_chart_maps_every_registered_result_kind() -> None:
    points = activity_chart.load_register_points()
    seen = {p.kind for p in points}
    assert seen
    for kind in seen:
        group = activity_chart.type_group_for_kind(kind)
        assert group in activity_chart.TYPE_GROUPS


def test_activity_chart_partitions_classical_and_modern_publication_dates() -> None:
    points = activity_chart.load_register_points()
    modern, earlier = activity_chart.partition_points_by_era(points)
    assert len(modern) + len(earlier) == len(points)
    assert modern
    assert earlier
    assert all(p.day < activity_chart.SERIES_START for p in earlier)
    assert all(p.day >= activity_chart.SERIES_START for p in modern)

    weekly = activity_chart.bucket_points(modern, granularity="week")
    daily = activity_chart.bucket_points(modern, granularity="day")
    assert sum(b.total for b in weekly) == len(modern)
    assert sum(b.total for b in daily) == len(modern)
    assert all(b.start.weekday() == 0 for b in weekly)
    for prev, curr in pairwise(weekly):
        assert curr.start == prev.start + timedelta(days=7)
    for prev, curr in pairwise(daily):
        assert curr.start == prev.start + timedelta(days=1)


def test_activity_chart_stacks_s5_to_s1_and_serializes_compact_daily_data() -> None:
    points = activity_chart.load_register_points()
    modern, earlier = activity_chart.partition_points_by_era(points)
    markup = activity_chart.render_activity_chart_from_register()
    assert "data-activity-chart" in markup
    assert 'data-activity-granularity="week"' in markup
    assert 'data-activity-granularity="day"' in markup
    assert 'data-activity-mode="type"' in markup
    assert 'data-activity-mode="significance"' in markup
    assert 'data-activity-key="type"' in markup
    assert 'data-activity-key="significance"' in markup
    for sig in activity_chart.SIGNIFICANCE_ORDER:
        assert f'data-activity-sig="{sig}"' in markup
    assert f"+ {len(earlier)} earlier" in markup

    # Weekly SVG renders server-side and stacks strictly S5 -> S1 bottom-to-top.
    week_start = markup.index('data-activity-panel="week"')
    svg_start = markup.index("<svg ", week_start)
    svg_end = markup.index("</svg>", svg_start) + len("</svg>")
    root = ET.fromstring(markup[svg_start:svg_end])

    week_total = 0
    for col in root.findall(".//svg:g[@data-activity-col]", _ACTIVITY_SVG_NS):
        rects = col.findall("./svg:rect[@data-s]", _ACTIVITY_SVG_NS)
        prev_s = 6
        prev_y_top = float(activity_chart.PLOT_BOTTOM)
        for rect in rects:
            s = int(rect.attrib["data-s"])
            count = int(rect.attrib["data-count"])
            y_top = float(rect.attrib["y"])
            height = float(rect.attrib["height"])
            assert s <= prev_s, "segments must stack S5 -> S1 from bottom to top"
            assert y_top + height == pytest.approx(prev_y_top, abs=0.05)
            assert height > 0
            prev_s = s
            prev_y_top = y_top
            week_total += count
    assert week_total == len(modern)

    # Daily payload is compact JSON carrying `d0`, `names`, and per-day item lists
    # ordered by significance descending then time (cells and week indices derived in JS).
    daily_match = re.search(
        r'<script type="application/json" data-activity-daily>(.*?)</script>', markup
    )
    assert daily_match is not None
    daily_payload = json.loads(daily_match.group(1))
    names = daily_payload["names"]
    assert names
    first_day = date.fromisoformat(daily_payload["d0"])
    assert first_day == min(p.day for p in modern)
    item_total = 0
    for items in daily_payload["days"]:
        prev_item_s = 6
        for sig, type_idx, *name_indices in items:
            assert sig <= prev_item_s
            assert 0 <= type_idx < len(activity_chart.TYPE_GROUPS)
            assert name_indices
            for idx in name_indices:
                assert 0 <= idx < len(names)
            prev_item_s = sig
        item_total += len(items)
    assert item_total == len(modern)


def test_activity_chart_primary_credit_names_and_bar_ordering() -> None:
    assert activity_chart.primary_credit_names("de Winter after Vachharajani") == ("de Winter",)
    assert activity_chart.primary_credit_names(
        "Chang, Ellsworth after Cantrell, Hajba; Chang after Ellsworth, Cantrell"
    ) == ("Chang", "Ellsworth")
    assert activity_chart.primary_credit_names(
        "Daniel after Couzo; register seed data from Levy"
    ) == ("Daniel",)
    assert activity_chart.primary_credit_names(
        "Ozden after Xu, Daniel; de Winter certificate"
    ) == ("Ozden", "de Winter")
    assert activity_chart.primary_credit_names("Park and de Winter") == ("Park", "de Winter")
    assert activity_chart.primary_credit_names("Levy") == ("Levy",)

    # Verify serialized payload carries exact primary credits in significance-then-time order.
    points = activity_chart.load_register_points()
    modern, _ = activity_chart.partition_points_by_era(points)
    weekly = activity_chart.bucket_points(modern, granularity="week")
    markup = activity_chart.render_activity_chart_from_register()
    daily_match = re.search(
        r'<script type="application/json" data-activity-daily>(.*?)</script>', markup
    )
    assert daily_match is not None
    payload = json.loads(daily_match.group(1))
    names = payload["names"]
    start_weekday = date.fromisoformat(payload["d0"]).weekday()

    def week_credits(monday: date) -> list[str]:
        week_idx = next(i for i, b in enumerate(weekly) if b.start == monday)
        matching: list[tuple[int, int, int, list[int]]] = []
        for day_idx, items in enumerate(payload["days"]):
            if (start_weekday + day_idx) // 7 == week_idx:
                for item_idx, (sig, _, *name_indices) in enumerate(items):
                    matching.append((sig, day_idx, item_idx, name_indices))
        matching.sort(key=lambda entry: (-entry[0], entry[1], entry[2]))
        seen: list[str] = []
        for _, _, _, name_indices in matching:
            for idx in name_indices:
                name = names[idx]
                if name not in seen:
                    seen.append(name)
        return seen

    # Peak week 2026-10-05 has 17 distinct primary authors (triggers the 16-name cap).
    oct5 = week_credits(date(2026, 10, 5))
    assert len(oct5) == 17
    assert oct5[:4] == ["Hosono", "Ryu", "Levy", "Chaoweeraprasit"]

    # Week 2026-12-14 leads with its S5 breakthroughs in chronological order. Its S2
    # upper bounds registered on 29 December under A2 (T-595, Chilton and Dvorkin, of
    # 15 December; T-597 and T-600, goodpjw2008, of 19 and 20 December) come last,
    # with Park's case exclusion of 18 December between them.
    dec14 = week_credits(date(2026, 12, 14))
    assert len(dec14) == 12
    assert dec14[:6] == [
        "DrTorkal",
        "Vachharajani",
        "Karakus",
        "de Winter",
        "Bystrov",
        "Strydom",
    ]
    assert dec14[6:] == ["Gold14526", "Hosono", "Chilton", "Dvorkin", "Park", "goodpjw2008"]


def test_activity_chart_stylesheet_uses_colour_tokens_only() -> None:
    css = render_overview.ACTIVITY_CHART_CSS.read_text(encoding="utf-8")
    findings = check_colour_tokens.stylesheet_findings(css, render_overview.ACTIVITY_CHART_CSS)
    assert findings == []


def test_activity_chart_by_year_covers_full_1975_to_2026_span_and_preserves_totals() -> None:
    assert date(2026, 8, 1) == activity_chart.SERIES_START
    points = activity_chart.load_register_points()
    modern, earlier = activity_chart.partition_points_by_era(points)
    markup = activity_chart.render_activity_chart_from_register()

    assert 'data-granularity="week"' in markup
    assert 'data-activity-granularity="year"' in markup
    assert 'data-activity-panel="year"' in markup

    daily_match = re.search(
        r'<script type="application/json" data-activity-daily>(.*?)</script>', markup
    )
    assert daily_match is not None
    payload = json.loads(daily_match.group(1))
    assert payload["y0"] == 1975
    assert payload["yEnd"] >= 2026
    earlier_years = payload["earlierYears"]
    assert isinstance(earlier_years, dict)
    assert len(json.dumps(earlier_years, separators=(",", ":"))) < 4096

    earlier_total = sum(len(items) for items in earlier_years.values())
    modern_total = sum(len(items) for items in payload["days"])
    assert earlier_total == len(earlier)
    assert modern_total == len(modern)
    assert earlier_total + modern_total == len(points)
    assert "1975" in earlier_years

    # Legend counts expose both modern-series totals and all-time totals cleanly.
    type_counts = re.findall(
        r'data-activity-type-count="[^"]+" data-modern-count="(\d+)" data-all-count="(\d+)"',
        markup,
    )
    assert sum(int(m) for m, _ in type_counts) == len(modern)
    assert sum(int(a) for _, a in type_counts) == len(points)
    sig_counts = re.findall(
        r'data-activity-sig-count="\d+" data-modern-count="(\d+)" data-all-count="(\d+)"',
        markup,
    )
    assert sum(int(m) for m, _ in sig_counts) == len(modern)
    assert sum(int(a) for _, a in sig_counts) == len(points)


def test_activity_chart_appears_on_news_and_homepage_but_not_results() -> None:
    news_html = render_overview.news_page().html
    assert "data-activity-chart" in news_html
    assert len(news_html.encode("utf-8")) < site_urls.PAGE_BUDGET_EXCEPTIONS["news.html"][0]
    assert "{{ACTIVITY_CHART}}" in render_overview.NEWS_ARTICLE.read_text(encoding="utf-8")
    assert "{{ACTIVITY_CHART}}" in render_overview.OVERVIEW_ARTICLE.read_text(encoding="utf-8")
    assert "{{ACTIVITY_CHART}}" not in render_overview.RESULTS_ARTICLE.read_text(
        encoding="utf-8"
    )
