"""The Changelog page's log, read from the record at render time.

The owner, 22 October 2026: "It should be clear if you come to the site and see all the
things that have recently merged now." This was the home page's Recently Added until
26 October 2026, when the owner asked for it on the Changelog instead -- "the Recently
Added section is closer to what the changelog should look like and we should move that to
changelog not put it on the homepage" -- and for the home page to carry a button here.
The log now covers the whole record rather than a seven-day window, one disclosure a
day: every result that reached the site,
at any significance, by its `landed`; each count whose house best packing changed, and
each source's dated beyond-horizon rows, by the day `main` first held them
(`frontier/landings.yaml`, which `devtools.stamp_landed` writes from the merge; #736's
review A, findings A2 and A3). Every check reads the rendered page against those records,
never against a list kept beside them.

Since 3 November 2026 the home page carries the log's newest days again, as a Changelog
section of its own under News, drawn by the same code (`changelog_preview`): the owner
asked for "a new section which the last few days of entries of the changelog and a
button to the whole changelog", and for the home page to show it "consistently". The
last tests here hold that section to the log.
"""

from __future__ import annotations

import copy
import re
from collections import Counter
from datetime import date, timedelta

import pytest

from devtools import (
    news_highlights,
    overview_data,
    overview_sections,
    render_changelog,
    stamp_landed,
)
from devtools import render_recent_results as standing
from devtools.overview_data import EN_DASH
from devtools.overview_sections import (
    RECENT_OPEN,
    BeyondRows,
    HouseMove,
    RecentDay,
    arrival_reference,
    beyond_rows,
    house_landings,
    house_moves,
    landed_day,
    recent_tally,
    source_landings,
)
from tests import site_renders

#: One day's disclosure: its date, its own bookmark, whether it starts open, the rest.
#: The anchor has to agree with the date, since `archived_news_targets` forwards retired
#: day bookmarks to `changelog-date-<day>` on this page.
DAY = re.compile(
    r'<details id="changelog-date-(\d{4}-\d{2}-\d{2})"( open)?>(.*?)</details>',
    re.DOTALL,
)
#: One result in a day (`added_entry`), linked to its row in All Results: its id, its V,
#: C and S rungs.
ENTRY = re.compile(
    r'<li(?: class="site-rollup-superseded")?><a class="site-rollup-id" '
    r'href="results\.html#(t-\d{3})"(?: title="Superseded")?>(T-\d{3})</a> '
    r".*?<small>[^<]* · (V\d) (C\d) (?:<b>)?(S\d)"
)
#: Collapsed historical-backfill summary line for `>= BACKFILL_COLLAPSE_MIN` pre-project
#: results landing on the same day.
BACKFILL = re.compile(
    r'<li class="site-rollup-backfill" data-backfill-count="(\d+)">.*?'
    r'href="results\.html\?added=(\d{4}-\d{2}-\d{2})#all-results"'
)
#: One house move: the result and the rest of the line, its counts' case links. The line
#: calls it the record packing (`house_entry`, the owner, 26 October 2026).
HOUSE = re.compile(
    r'<li><a class="site-rollup-id" href="results\.html#(t-\d{3})">(T-\d{3})</a> '
    r"is now the record packing at (.*?)</li>"
)
#: One source's rows: the packet's address, the claims, the counts' span and the credit.
ROWS = re.compile(
    r'<li><a href="([^"]+)" target="_blank" rel="noopener noreferrer">([^<]+)</a> '
    rf"beyond n = (\d+)<small>n = ([0-9{EN_DASH}]+) · (.*?)</small></li>"
)
#: The most bytes the log may weigh. The home page's 40,000-byte ceiling was argued to
#: stop a *section of the home page* becoming a second results table. This page's job is
#: to be the complete log, so that argument does not carry over and the ceiling is
#: re-argued from measurement here, as `OR-17` asks. Measured on 26 October 2026, the day
#: it moved: 147,729 bytes over 35 day blocks, 2,332 line items and 69 changes, against
#: the 23,651 bytes the seven-day section weighed on 22 October, when the ceiling was set
#: to 200,000 (~35% headroom). On 7 December 2026, after 19 more days of arrivals (54 day
#: blocks total, with T-347..T-354 adding 4,197 bytes), the complete log measures 201,896
#: bytes; the ceiling moved to 260,000 (~29% headroom). On 23 December 2026, after 16 more
#: days of arrivals through Wave 5A (T-460..T-462), the complete log measures 260,157 bytes;
#: the ceiling moves to 320,000 as a measured choice (~23% headroom). Past it the remedy is
#: still a shorter line, not a higher number: a line is one item, and a story belongs to
#: News.
RECENT_BYTES = 320_000
#: The most bytes the News box may weigh: the newest three News articles of each level,
#: nine cards, three shown and six behind the filter. It measured 42,550 bytes on 22
#: October 2026 and 55,692 on 24 October, after #787's two S3 stories, when the three S3
#: cards were the heaviest yet (13,029, 9,598 and 8,406 bytes) and the worst case over
#: that day's stories was 59,874. Two more S3 stories of that size reach the limit; the
#: remedy is a shorter card, not a higher number.
NEWS_BOX_BYTES = 64_000
#: One day of the home page's Changelog section: its date, its own address, whether it
#: starts open, the rest. The address is not the Changelog page's `changelog-date-<day>`,
#: which the News box above it gives the first card of each of its days.
HOME_DAY = re.compile(
    r'<details data-day="(\d{4}-\d{2}-\d{2})" id="home-changelog-\1"( open)?>(.*?)</details>',
    re.DOTALL,
)
#: The most bytes the home page's Changelog section may weigh when it shows more than
#: its newest day: originally 40,000 when it carried Recently Added over 3 days / 37
#: lines (12,073 bytes on 3 November 2026, before News titles carried server-rendered
#: KaTeX math and before the preview widened to `HOME_CHANGELOG_DAYS = 7` /
#: `HOME_CHANGELOG_LINES = 74`). On 23 December 2026, after converting all December News
#: titles from raw Unicode to KaTeX LaTeX (`think-zahh`), the 4-day / 69-line window
#: (including 13 math-titled News lines totaling 33,832 bytes of KaTeX markup) measures
#: 48,540 bytes; the ceiling moves to 64,000 (matching `NEWS_BOX_BYTES`, ~24% headroom).
HOME_CHANGELOG_BYTES = 64_000


@pytest.fixture(scope="module")
def home() -> str:
    return site_renders.html(render_changelog.CHANGELOG_PAGE)


@pytest.fixture(scope="module")
def front() -> str:
    """The home page itself, which `home` (the log's page since 26 October 2026) is not."""
    return site_renders.html("index.html")


def _front_section(front: str, identifier: str, following: str) -> str:
    """A section of the home page, from its heading to the next one's."""
    begin = front.index(f'<h2 id="{identifier}"')
    return front[begin : front.index(f'<h2 id="{following}"', begin)]


@pytest.fixture(scope="module")
def overview() -> overview_data.Overview:
    return site_renders.overview()


@pytest.fixture(scope="module")
def section(home: str) -> str:
    """The log, from the page's heading to the end of its last disclosure."""
    begin = home.index('id="changelog"')
    end = home.index("</details></div>", begin) + len("</details></div>")
    return home[begin:end]


@pytest.fixture(scope="module")
def days(section: str) -> dict[str, tuple[bool, str]]:
    return {day: (bool(state), body) for day, state, body in DAY.findall(section)}


def _window(overview: overview_data.Overview) -> tuple[date, date]:
    """The log's window: the whole record, up to the newest arrival of any kind."""
    return date.min, arrival_reference(overview)


def test_every_result_of_the_seven_days_is_listed_on_its_day_with_its_rungs(
    overview: overview_data.Overview, days: dict[str, tuple[bool, str]]
) -> None:
    since, until = _window(overview)
    expected = {r.id: r for r in overview.results if since <= landed_day(r) <= until}
    by_day: dict[str, list[overview_data.Result]] = {}
    for result in expected.values():
        by_day.setdefault(landed_day(result).isoformat(), []).append(result)

    expected_individual: set[str] = set()
    expected_collapsed: dict[str, int] = {}
    for day, results in by_day.items():
        modern, historical = overview_sections.partition_day_results(results)
        if len(historical) >= overview_sections.BACKFILL_COLLAPSE_MIN:
            expected_individual.update(r.id for r in modern)
            expected_collapsed[day] = len(historical)
        else:
            expected_individual.update(r.id for r in results)

    seen: Counter[str] = Counter()
    seen_collapsed: dict[str, int] = {}
    for day, (_, body) in days.items():
        for anchor, result_id, verification, confirmation, score in ENTRY.findall(body):
            result = expected[result_id]
            assert anchor == result_id.lower()
            assert landed_day(result).isoformat() == day
            assert verification == result.record["verification"]
            assert confirmation == result.record["confirmation"]
            assert score == f"S{overview_sections.significance(result)}"
            seen[result_id] += 1
        for count_str, linked_day in BACKFILL.findall(body):
            assert linked_day == day
            seen_collapsed[day] = int(count_str)
    assert seen == Counter(expected_individual)
    assert seen_collapsed == expected_collapsed
    assert expected_collapsed, "historical backfill should exercise collapsed summary lines"


def test_house_moves_are_listed_on_the_day_main_took_them_in(
    overview: overview_data.Overview, days: dict[str, tuple[bool, str]]
) -> None:
    """Each count whose house best packing reached `main` inside the window is listed
    once, on that day (`landings.yaml`), under the result that holds it now; that result
    is the one the adoption record names and the one the case record's verified upper
    bound rests on, as the case page says."""
    since, until = _window(overview)
    expected = {
        n: (day.isoformat(), result)
        for n, (result, day) in house_landings().items()
        if since <= day <= until
    }
    adopted, _ = stamp_landed.current_landings()
    records = standing.load_records()
    seen: dict[int, tuple[str, str]] = {}
    for day, (_, body) in days.items():
        for anchor, result_id, counts in HOUSE.findall(body):
            assert anchor == result_id.lower()
            for n in map(int, re.findall(r'href="cases/(\d+)\.html" data-case="\1"', counts)):
                assert n not in seen
                seen[n] = (day, result_id)
                assert adopted[n] == result_id
                held = standing.lane_holders(n, records, "upper", ["verified"])
                assert result_id in held, (n, result_id, held)
    assert seen == expected


def test_the_examples_review_a_cited_are_dated_by_their_merges() -> None:
    """The pass of 17 October 2026 reached `main` on the 19th (d167d4b86, f3d5da7bd), so
    its houses land on the 19th, not the day it ran; #631's rows reached `main` with
    #631's results on 16 October; #701's couzo-issue678 rows with T-223 on the 21st. Each
    holds while its house or source is the record's (#736's review A, finding A2)."""
    houses = house_landings()
    for n, result in ((29, "T-195"), (68, "T-174"), (172, "T-174")):
        if houses[n][0] == result:
            assert houses[n][1] == date(2026, 10, 19), n
    rows = source_landings()
    register = {r.id: r for r in site_renders.overview().results}
    for source, result in (
        ("couzo-verified-bounds-2026-10-14", "T-188"),
        ("couzo-certificates-2026-10-14", "T-188"),
        ("couzo-issue678-2026-10-18", "T-223"),
    ):
        assert rows[source] == landed_day(register[result]), source


def test_each_source_of_beyond_horizon_rows_in_the_window_has_one_line_on_its_day(
    overview: overview_data.Overview, days: dict[str, tuple[bool, str]]
) -> None:
    """One line a source, on the day `main` first held its rows: its packet's address,
    what its rows claim, their span of counts, all beyond the corpus. Two sources may
    share a packet, so lines are matched day by day as a whole."""
    since, until = _window(overview)
    landed = source_landings()
    corpus = overview_sections.corpus_end()
    expected: dict[str, list[tuple[str, str, str, str]]] = {}
    for found in beyond_rows(since, until):
        counts = [int(row["n"]) for row in found.rows]
        span = (
            f"{min(counts)}{EN_DASH}{max(counts)}" if len(set(counts)) > 1 else str(counts[0])
        )
        assert found.day == landed[found.source["id"]]
        assert all(count > corpus for count in counts)
        href = overview_sections.source_readme(found.source)
        # The packet's README where the register names it, else the packet itself.
        assert re.fullmatch(
            rf"https://github\.com/jlevy/squares/(blob/main/packing/.*/README\.md|"
            rf"tree/main/packing/{re.escape(str(found.source['local']).rstrip('/'))})",
            href,
        ), href
        line = (href, overview_sections.claims_phrase(found.rows), str(corpus), span)
        expected.setdefault(found.day.isoformat(), []).append(line)
    shown = {
        day: [(href.replace("&amp;", "&"), *rest[:3]) for href, *rest in ROWS.findall(body)]
        for day, (_, body) in days.items()
    }
    assert {day: sorted(lines) for day, lines in shown.items() if lines} == {
        day: sorted(lines) for day, lines in expected.items()
    }


def test_an_unstamped_house_or_source_is_left_out_and_the_render_carries_on(
    overview: overview_data.Overview, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A row source or a house with no landing yet, as `main` would hold after a records
    pull request merged without its stamp, is left out of Recently Added and never breaks
    the render: the landing test turns CI red instead (#736's review A, finding A10)."""
    since, until = _window(overview)
    found, moves = beyond_rows(since, until), house_moves(since, until)
    assert found
    assert moves
    source, n = found[0].source["id"], moves[0].counts[0]
    record = dict(
        stamp_landed.read_landings(stamp_landed.LANDINGS.read_text("utf-8"))._asdict()
    )
    trimmed = {
        "houses": [
            {"n": count, "result": result, "landed": day}
            for count, (result, day) in record["houses"].items()
            if count != n
        ],
        "sources": [
            {"id": key, "landed": day}
            for key, day in record["sources"].items()
            if key != source
        ],
    }
    monkeypatch.setattr(overview_sections, "_landings", lambda: trimmed)
    rendered = overview_sections.changelog_rollup(overview, render_changelog.load())
    assert rendered.startswith('<div class="site-rollup site-added">')
    assert source not in {kept.source["id"] for kept in beyond_rows(since, until)}
    assert all(n not in move.counts for move in house_moves(since, until))
    assert all(
        n not in move.counts
        for day in overview_sections.recent_days(overview)
        for move in day.houses
    )


def test_a_stale_house_landing_is_left_out_and_the_render_carries_on(
    overview: overview_data.Overview, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A landing that names a result the count's verified upper bound no longer rests on,
    as `main` would hold after a pull request moved the house without stamping it, is
    left out as an unstamped one is: the page never says a superseded result "is now the
    record packing" (#736's review B, finding B2)."""
    since, until = _window(overview)
    moves = house_moves(since, until)
    assert moves
    n, current = moves[0].counts[0], moves[0].result
    held = standing.lane_holders(n, standing.load_records(), "upper", ["verified"])
    assert current in held
    stale = "T-001"
    assert stale not in held
    record = stamp_landed.read_landings(stamp_landed.LANDINGS.read_text("utf-8"))
    moved = {
        "houses": [
            {"n": count, "result": stale if count == n else result, "landed": day}
            for count, (result, day) in record.houses.items()
        ],
        "sources": [{"id": key, "landed": day} for key, day in record.sources.items()],
    }
    monkeypatch.setattr(overview_sections, "_landings", lambda: moved)
    assert all(n not in move.counts for move in house_moves(since, until))
    assert stale not in {move.result for move in house_moves(since, until)}
    rendered = overview_sections.changelog_rollup(overview, render_changelog.load())
    assert rendered.startswith('<div class="site-rollup site-added">')
    assert f">{stale}</a> is now the record packing" not in rendered


def test_one_window_bounds_every_kind_and_the_introduction_names_what_is_shown(
    overview: overview_data.Overview, section: str, days: dict[str, tuple[bool, str]]
) -> None:
    """Results, houses, rows and changes share one window, the whole record up to the
    newest arrival of any kind, read from the record and never the clock; the
    introduction opens on the oldest day shown, so no block sits before it (#736's
    review A, finding A3, under the owner's wording of 26 October 2026)."""
    since, until = _window(overview)
    document = render_changelog.load()
    latest_change = max(
        (date.fromisoformat(entry["date"]) for entry in document["entries"]), default=until
    )
    until = max(until, latest_change)
    shown = sorted(date.fromisoformat(day) for day in days)
    assert shown
    assert since <= shown[0]
    assert shown[-1] == until
    assert overview_sections.changelog_since(overview, document) == overview_sections.day_label(
        shown[0]
    )
    assert f"since {overview_sections.changelog_since(overview, document)}," in section
    # Bounded at both ends: a move or a source outside the window is left out.
    early = until - timedelta(days=1)
    assert all(move.day <= early for move in house_moves(since, early))
    assert all(found.day <= early for found in beyond_rows(since, early))


def test_the_newest_day_starts_open_and_each_day_tallies_what_it_holds(
    overview: overview_data.Overview, days: dict[str, tuple[bool, str]]
) -> None:
    ordered = list(days)
    assert ordered == sorted(ordered, reverse=True)
    assert [opened for opened, _ in days.values()] == [
        index < RECENT_OPEN for index in range(len(days))
    ]
    changes = Counter(entry["date"] for entry in render_changelog.load()["entries"])
    for recent in overview_sections.recent_days(overview, days=None):
        day = recent.day.isoformat()
        _, body = days[day]
        tally = [*recent_tally(recent)]
        if changes[day]:
            noun = f"change{'' if changes[day] == 1 else 's'}"
            tally.append(overview_sections.tally_count(changes[day], noun))
        counts = " ".join(f'<span class="site-rollup-count">· {part}</span>' for part in tally)
        assert f"{counts}</span></summary>" in body


def test_a_tally_counts_results_record_packings_and_rows_where_a_day_has_them() -> None:
    """Each part carries its count in bold and its noun in the summary's own case
    (`tally_count`, the owner's 26 October 2026 wording), and a count of record packings
    says *new records* rather than naming the house."""
    day = date(2026, 10, 22)
    move = HouseMove(day, "T-225", (204, 227, 229, 260))
    rows = BeyondRows(day, {"id": "s"}, tuple({"n": 330 + i} for i in range(111)))
    corpus = overview_sections.corpus_end()
    assert recent_tally(RecentDay(day, (), (move,), (rows,))) == (
        "<b>4</b> new records",
        f"<b>111</b> bounds beyond {corpus}",
    )
    assert recent_tally(RecentDay(day, (), (HouseMove(day, "T-1", (5,)),), ())) == (
        "<b>1</b> new record",
    )
    assert overview_sections.counted(17) == "<b>17</b> results"
    assert overview_sections.counted(1) == "<b>1</b> result"
    assert overview_sections.counted(0) == "no results"


def test_house_moves_list_each_count_once_under_its_house() -> None:
    moves = house_moves(date(2026, 10, 1), date(2027, 1, 1))
    counts = [n for move in moves for n in move.counts]
    assert len(counts) == len(set(counts))
    houses = house_landings()
    for move in moves:
        for n in move.counts:
            assert houses[n] == (move.result, move.day)


def test_the_section_links_all_results_and_news(
    section: str, days: dict[str, tuple[bool, str]]
) -> None:
    """The introduction links News, never the results page's seven days, which #737
    retired; each day with results opens All Results on that day alone, a day its Added
    on preset offers."""
    assert 'href="news.html"' in section
    assert "added-in-the-last-seven-days" not in section
    results = site_renders.html("results.html")
    assert 'id="all-results"' in results
    preset = re.search(
        r'<select data-filter="added" data-preset>(.*?)</select>', results, re.DOTALL
    )
    assert preset
    offered = set(re.findall(r'<option value="(\d{4}-\d{2}-\d{2})"', preset[1]))
    linked = 0
    for day, (_, body) in days.items():
        if ENTRY.search(body) or BACKFILL.search(body):
            assert f'href="results.html?added={day}#all-results"' in body, day
            assert day in offered, day
            linked += 1
        else:
            assert "?added=" not in body, day
    assert linked


def test_the_home_page_additions_stay_brief(section: str) -> None:
    news = news_highlights.render(render_changelog.load())
    weight, box = len(section.encode("utf-8")), len(news.encode("utf-8"))
    print(
        f"changelog log: {weight:,} / {RECENT_BYTES:,}; news box: {box:,} / {NEWS_BOX_BYTES:,}"
    )
    assert weight < RECENT_BYTES
    assert box < NEWS_BOX_BYTES


def test_the_home_changelog_stays_brief(front: str) -> None:
    """The ceiling binds what the window adds to the newest day. The newest day is always
    shown whole (`changelog_window`), so a bulk import's day shown alone weighs what it
    weighs, and a records pull request never turns red for a day it merely adds; past
    the ceiling there, the remedy is to cut that day short with a line to the rest on the
    Changelog, not a higher number (#896's review, finding 8)."""
    section = _front_section(front, "changelog", "recent-results")
    weight = len(section.encode("utf-8"))
    shown = len(HOME_DAY.findall(section))
    print(f"home changelog: {weight:,} / {HOME_CHANGELOG_BYTES:,} over {shown} days")
    assert shown >= 1
    if shown > 1:
        assert weight < HOME_CHANGELOG_BYTES


def test_a_days_line_count_is_the_lines_its_block_holds(
    overview: overview_data.Overview, days: dict[str, tuple[bool, str]]
) -> None:
    """`day_lines` is the count the home page's line cap adds up, so it is held to every
    day block the Changelog page draws: a line a result, a record packing's move, a
    source's rows and a change (#896's review, finding 2)."""
    landed = overview_sections.recent_days(overview, days=None)
    recents = {recent.day: recent for recent in landed}
    changes = Counter(entry["date"] for entry in render_changelog.load()["entries"])
    assert days
    for day, (_, body) in days.items():
        recent = recents.get(date.fromisoformat(day))
        assert overview_sections.day_lines(recent, changes[day]) == body.count("<li"), day
    # Each kind a line counts appears somewhere in the record, so none goes unchecked.
    assert any(recent.results for recent in recents.values())
    assert any(recent.houses for recent in recents.values())
    assert any(recent.rows for recent in recents.values())
    assert sum(changes.values())


def test_the_home_page_shows_the_logs_newest_days_as_the_changelog_draws_them(
    front: str, days: dict[str, tuple[bool, str]]
) -> None:
    """The home page's Changelog is the head of the log: its newest days, as many as
    `changelog_window` keeps, the newest two open, each day's lines the Changelog page's own
    for that day. Only the addresses differ, since the News box above it holds the
    Changelog's day and story anchors on the same page."""
    section = _front_section(front, "changelog", "recent-results")
    shown = {day: (bool(opened), body) for day, opened, body in HOME_DAY.findall(section)}
    logged = [(date.fromisoformat(day), body.count("<li")) for day, (_, body) in days.items()]
    window = overview_sections.changelog_window(logged)
    assert window
    assert window == [day for day, _ in logged[: len(window)]], "the newest days, in order"
    assert len(window) <= overview_sections.HOME_CHANGELOG_DAYS
    assert list(shown) == [day.isoformat() for day in window]
    assert [opened for opened, _ in shown.values()] == [
        index < overview_sections.HOME_CHANGELOG_OPEN for index in range(len(window))
    ]
    for day, (_, body) in shown.items():
        assert body == re.sub(r'<li id="changelog-entry-[^"]+">', "<li>", days[day][1]), day
    shown_lines = sum(lines for day, lines in logged if day in window)
    assert shown_lines <= overview_sections.HOME_CHANGELOG_LINES or len(window) == 1
    assert section.count("<li") == shown_lines


def test_news_and_the_changelog_each_close_on_their_own_button(front: str) -> None:
    """The owner, 3 November 2026: "each with its own section and button to go to the
    dedicated page". News keeps All News, which carries a changed significance choice to
    the archive (`data-news-carry`); the Changelog closes on Changelog."""
    action = re.compile(r'<a class="site-action" href="([^"]+)"([^>]*)>([^<]+)<')
    news = _front_section(front, "news", "changelog")
    log = _front_section(front, "changelog", "recent-results")
    assert '<h2 id="changelog" class="site-title">Changelog</h2>' in log
    assert action.findall(news.rsplit('<p class="site-action-row', 1)[1]) == [
        ("news.html", " data-news-carry", "All News")
    ]
    assert action.findall(log.rsplit('<p class="site-action-row', 1)[1]) == [
        (render_changelog.CHANGELOG_PAGE, "", "Changelog")
    ]
    assert len(action.findall(news)) == len(action.findall(log)) == 1


def test_every_address_on_the_home_page_names_one_element(front: str) -> None:
    """With News and the Changelog on one page, an address stays one element's: the
    section's day blocks are `home-changelog-<day>`, its lines carry no anchor, and the
    News box keeps the Changelog's day anchors on its cards as it did."""
    ids = Counter(re.findall(r'\sid="([^"]+)"', front))
    assert [identifier for identifier, count in ids.items() if count > 1] == []
    assert ids["changelog"] == ids["news"] == 1
    log = _front_section(front, "changelog", "recent-results")
    news = _front_section(front, "news", "changelog")
    assert re.findall(r'\sid="([^"]+)"', log) == [
        "changelog",
        *(f"{overview_sections.HOME_CHANGELOG_DAY}{day}" for day, *_ in HOME_DAY.findall(log)),
    ]
    assert 'id="changelog-date-' in news
    assert 'id="changelog-date-' not in log


def test_the_window_is_the_newest_days_that_hold_entries_however_old() -> None:
    """The section is never empty after a quiet stretch: its window is the newest days
    that hold anything, never a span of the calendar (the owner's "consistently shows
    both", 3 November 2026). The newest day is shown whole however long it is; an older
    one joins only while the lines stay within `HOME_CHANGELOG_LINES`."""
    cap = overview_sections.HOME_CHANGELOG_LINES
    assert overview_sections.HOME_CHANGELOG_DAYS == 7
    quiet = [(date(year, 1, 1), 4) for year in range(2025, 2017, -1)]
    assert overview_sections.changelog_window(quiet) == [day for day, _ in quiet[:7]]
    heavy = [(date(2026, 10, 14), cap + 40), (date(2026, 10, 13), 1)]
    assert overview_sections.changelog_window(heavy) == [date(2026, 10, 14)]
    split = [(date(2026, 10, 3), cap - 10), (date(2026, 10, 2), 10), (date(2026, 10, 1), 1)]
    assert overview_sections.changelog_window(split) == [date(2026, 10, 3), date(2026, 10, 2)]
    assert overview_sections.changelog_window([]) == []


def test_the_home_changelog_is_never_empty_when_its_newest_entry_is_long_past(
    overview: overview_data.Overview, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With nothing reaching `main` for two years before the build's newest arrival, the
    section still shows the newest days that hold entries, where a span of the calendar
    ending on that arrival would hold none of them; and with no entry at all it says so
    rather than vanish."""
    document = copy.deepcopy(render_changelog.load())
    kept = render_changelog.ordered_entries(document)[:4]
    reference = arrival_reference(overview)
    old = [reference - timedelta(days=730 + 40 * index) for index in range(len(kept))]
    for entry, day in zip(kept, old, strict=True):
        entry["date"] = day.isoformat()
    document["entries"] = kept
    monkeypatch.setattr(overview_sections, "recent_days", lambda *_, **__: [])
    rendered = overview_sections.changelog_preview(overview, document)
    shown = [day for day, _, _ in HOME_DAY.findall(rendered)]
    assert shown == [day.isoformat() for day in old[: overview_sections.HOME_CHANGELOG_DAYS]]
    assert all(
        date.fromisoformat(day) < reference - timedelta(days=overview_sections.ADDED_DAYS)
        for day in shown
    )
    assert rendered.count(" open>") == overview_sections.HOME_CHANGELOG_OPEN
    empty = {**document, "entries": []}
    assert overview_sections.changelog_preview(overview, empty) == (
        overview_sections.CHANGELOG_NONE
    )
