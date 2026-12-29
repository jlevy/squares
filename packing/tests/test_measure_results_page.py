"""The results-page measuring tool's arithmetic, with no browser: every byte of a row
given to one part, the room test's 90th-percentile row, and the report's figures."""

from __future__ import annotations

import gzip
import re
from pathlib import Path

import pytest

from devtools import measure_results_page as tool
from devtools import overview_sections, site_urls

#: A row as `overview_sections.result_table_row` writes one, cut down to the parts the
#: tool names: two row attributes, a meter, a formula with its prepared and semantic
#: halves, a case value, chips and an id.
ROW = (
    '<tr id="t-007" data-s="3" aria-label="T-007: n = 5">'
    '<td class="site-col-s" data-value="3">'
    f"{overview_sections.significance_mark(3)}</td>"
    '<td class="site-col-result"><a href="result/t-007.html">s'
    '<span class="kpress-math kpress-math-inline" data-kpress-math="inline">'
    '<span class="kpress-math-render" aria-hidden="true"><span class="katex">n</span></span>'
    '<span class="kpress-math-semantic"><math><mi>n</mi></math></span></span>'
    " &amp; more</a></td>"
    '<td class="num site-col-n" data-value="5"><span class="site-n-value">5\u20136</span></td>'
    '<td class="site-rungs"><span class="site-chip site-rung-fill" data-rung="V" '
    'data-level="0">V0</span><span class="site-kind"><span class="site-chip" '
    'data-kind="upper-bound">Upper bound</span></span></td>'
    '<td class="site-col-id" data-value="T-007"><a href="result/t-007.html">T-007</a></td>'
    "</tr>"
)


def _page(rows: list[str]) -> str:
    return (
        "<!DOCTYPE html><html><body><p>before</p>"
        '<table class="kpress-table site-table site-results"><tbody>'
        + "".join(rows)
        + "</tbody></table><p>after</p></body></html>"
    )


def test_every_byte_of_a_row_belongs_to_exactly_one_part() -> None:
    parts, attributes = tool.row_parts(ROW)
    assert sum(parts.values()) == len(ROW.encode())
    assert parts["row attribute: id"] == len(' id="t-007"')
    assert parts["row attribute: data-s"] == len(' data-s="3"')
    assert parts["row tag"] == len("<tr>") + len("</tr>")
    bars = overview_sections.SIGNIFICANCE_BAR * overview_sections.SIGNIFICANCE_TOP
    assert parts["significance bars"] == len(
        f'<span class="site-significance-bars" aria-hidden="true">{bars}</span>'
    )
    assert parts["math: prepared KaTeX"] == len(
        '<span class="kpress-math-render" aria-hidden="true">'
        '<span class="katex">n</span></span>'
    )
    assert parts["math: semantic MathML"] == len(
        '<span class="kpress-math-semantic"><math><mi>n</mi></math></span>'
    )
    assert parts["case values"] == len('<span class="site-n-value">5\u20136</span>'.encode())
    assert parts["kind chip"] == len('<span class="site-chip" data-kind="upper-bound">') + len(
        "Upper bound</span>"
    )
    assert set(parts) - {name for name in parts if name.startswith("row attribute: ")} <= set(
        tool.PARTS
    )
    assert attributes["data-value"] == sum(
        len(f' data-value="{value}"') for value in ("3", "5", "T-007")
    )


def test_the_p90_row_and_the_room_are_the_room_tests() -> None:
    padded = [
        ROW.replace("t-007", f"t-{index:03d}").replace("&amp; more", "&amp;" + "y" * index * 10)
        for index in range(10)
    ]
    page = _page(padded)
    found = tool.measure(page, ceiling=len(page.encode()) + 1_000)
    sizes = sorted(len(row.encode()) for row in padded)
    assert found.rows == 10
    assert found.p90_row == sizes[int(len(sizes) * 0.9)]
    assert found.row_bytes == sum(sizes)
    assert found.other_bytes == len(page.encode()) - sum(sizes)
    assert found.room(found.ceiling) == 1_000 // found.p90_row
    assert found.gzip_bytes == len(gzip.compress(page.encode(), compresslevel=6, mtime=0))
    assert found.hard_limit == site_urls.HARD_HTML_LIMIT
    assert tool.measure(page).ceiling == site_urls.PAGE_BUDGET_EXCEPTIONS[tool.PAGE][0]


def test_a_report_sets_each_figure_beside_its_baseline() -> None:
    lighter = tool.measure(_page([ROW]), ceiling=10_000)
    heavier_row = ROW.replace("<i></i>", '<span class="site-significance-bar"></span>')
    heavier = tool.measure(_page([heavier_row]), ceiling=10_000)
    text = tool.report(lighter, heavier)
    saved = len(heavier_row.encode()) - len(ROW.encode())
    assert (
        f"| page bytes | {heavier.page_bytes:,} | {lighter.page_bytes:,} | -{saved:,} |" in text
    )
    assert "| significance bars | " in text
    assert f"-{saved:,} |" in text.split("Bytes by part of a row")[1]
    alone = tool.report(lighter)
    assert "| part | total | rows | mean a row | P90 a row | most |" in alone


def test_a_page_with_no_result_row_is_refused() -> None:
    with pytest.raises(ValueError, match="no result row"):
        tool.measure(_page([]))


def test_load_refuses_a_directory_without_the_page(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as raised:
        tool.main(["load", str(tmp_path)])
    assert raised.value.code == 2


def test_bytes_measures_a_built_page_and_saves_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    built = tmp_path / "results.html"
    built.write_text(_page([ROW]), encoding="utf-8")
    saved = tmp_path / "saved.html"
    assert tool.main(["bytes", "--html", str(built), "--save", str(saved), "--json"]) == 0
    assert saved.read_text(encoding="utf-8") == built.read_text(encoding="utf-8")
    assert '"rows": 1' in capsys.readouterr().out
    with pytest.raises(SystemExit):
        tool.main(["bytes", "--html", str(built), "--write", str(tmp_path / "site")])


def test_every_action_names_a_control_the_results_table_has() -> None:
    """The actions `load` times press a heading the table sorts on or set a control of
    its filter bar, by the selectors `result_head` and `result_filters` write."""
    headings = re.findall(r"<th\b[^>]*>", overview_sections.result_head())
    for _name, selector, value in tool.ACTIONS:
        if selector.startswith(".site-results thead th:nth-child("):
            index = int(selector.removeprefix(".site-results thead th:nth-child(").rstrip(")"))
            assert 'data-sort="' in headings[index - 1], (selector, headings)
        else:
            assert selector.split("[", 1)[1].startswith("data-filter="), selector
            assert value in {None, "upper-bound"}
    assert tool.INTERACT.strip()
