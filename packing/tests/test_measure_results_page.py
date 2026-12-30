"""The results-page measuring tool's arithmetic, with no browser: every byte of a row
given to one part, the room test's 90th-percentile row, and the report's figures."""

from __future__ import annotations

import gzip
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from devtools import measure_results_page as tool
from devtools import overview_data, overview_sections, site_urls
from devtools.check_results import KINDS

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


def test_the_room_is_the_room_tests_strict_bound() -> None:
    """`room` counts the rows the room test admits, those whose bytes added to the
    page's stay strictly below the limit (`projected < ceiling`): where the headroom is
    an exact multiple of the row, the last row would reach the limit, and it is not
    counted."""
    found = tool.Measurement(
        page_bytes=1_000,
        gzip_bytes=0,
        rows=1,
        row_bytes=100,
        other_bytes=900,
        p90_row=100,
        ceiling=1_500,
        hard_limit=2_000,
    )
    for limit in (900, 1_000, 1_001, 1_100, 1_101, 1_500, 1_501, 2_000):
        admitted = [more for more in range(30) if found.page_bytes + more * 100 < limit]
        assert found.room(limit) == max(admitted, default=0), limit
    assert found.room(found.ceiling) == 4


@pytest.mark.parametrize(
    "markup",
    ["<!-- a note -->", "<!DOCTYPE html>", '<?pi target="x"?>'],
    ids=["comment", "declaration", "processing instruction"],
)
def test_a_comment_declaration_or_instruction_counts_where_it_sits(markup: str) -> None:
    """A comment, a declaration or a processing instruction in a row counts in the part
    that holds it, as every other byte of the row does, rather than failing the sum."""
    cell = '<td class="site-col-id" data-value="T-007">'
    parts, _ = tool.row_parts(ROW.replace(cell, cell + markup))
    plain, _ = tool.row_parts(ROW)
    assert parts - plain == Counter({"id cell": len(markup)})
    assert not plain - parts


def _round(
    directory: str, cls: tuple[float, float], lcp: tuple[float, float]
) -> dict[str, Any]:
    """One `load` report for `directory`, cut down to what `pooled` reads: two
    scenarios, one load, one set of counters and one action."""
    return {
        "directory": directory,
        "check_site_rendering": {
            "scenarios": [
                {"cls": shift, "lcpMs": paint, "longestTaskMs": 100.0, "blockingMs": 50.0}
                for shift, paint in zip(cls, lcp, strict=True)
            ]
        },
        "loads": [{"dcl_ms": 300.0, "load_ms": 400.0, "fcp_ms": 200.0}],
        "counters": [{"task_ms": 900.0, "style_ms": 550.0, "layout_ms": 120.0}],
        "interactions": [{"action": "sort by id", "median_ms": 600.0}],
    }


def test_the_pooled_readings_take_the_worst_scenario_of_all_four_limits() -> None:
    """`pooled` takes each scenario's median over a directory's rounds and then the worst
    scenario, for layout shift as for the three timings `check_site_rendering` limits,
    and its table carries each, so a pooled reading can show a layout-shift regression."""
    reports = [
        _round("before", (0.012, 0.117), (500.0, 900.0)),
        _round("before", (0.032, 0.021), (700.0, 800.0)),
    ]
    [row] = tool.pooled(reports)
    assert row["rounds"] == 2
    assert row["cls"] == 0.069
    assert row["lcpMs"] == 850.0
    header, rule, body = (
        [cell.strip() for cell in line.strip("|").split("|")]
        for line in tool.pooled_markdown(reports).splitlines()
    )
    assert len(header) == len(rule) == len(body)
    assert body[header.index("CLS")] == "0.069"
    assert body[header.index("LCP ms")] == "850"


class _Element:
    """One element of a parsed page: its tag, its attributes, its parent, and what it
    holds, text and elements, in order."""

    def __init__(self, tag: str, attrs: dict[str, str], parent: _Element | None) -> None:
        self.tag = tag
        self.attrs = attrs
        self.parent = parent
        self.content: list[str | _Element] = []

    @property
    def children(self) -> list[_Element]:
        return [item for item in self.content if isinstance(item, _Element)]

    def text(self, *, own: bool = False) -> str:
        """The text the element holds, or with `own` only the text outside its elements."""
        return "".join(
            item if isinstance(item, str) else ("" if own else item.text())
            for item in self.content
        )


class _Document(HTMLParser):
    """A page's elements as a tree, in document order."""

    def __init__(self, markup: str) -> None:
        super().__init__()
        self.root = _Element("", {}, None)
        self.elements: list[_Element] = []
        self._open = self.root
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        element = _Element(tag, {name: value or "" for name, value in attrs}, self._open)
        self._open.content.append(element)
        self.elements.append(element)
        if tag not in tool.VOID:
            self._open = element

    def handle_endtag(self, tag: str) -> None:
        node = self._open
        while node.parent is not None and node.tag != tag:
            node = node.parent
        if node.parent is not None:
            self._open = node.parent

    def handle_data(self, data: str) -> None:
        self._open.content.append(data)


#: One simple selector of a compound: its tag, a class, an attribute's value, or its
#: place among its parent's elements.
SIMPLE = re.compile(
    r'(?P<tag>^[a-z]+)|\.(?P<cls>[\w-]+)|\[(?P<name>[\w-]+)="(?P<value>[^"]*)"\]'
    r"|:nth-child\((?P<nth>\d+)\)"
)


def _matches(element: _Element, compound: str) -> bool:
    simple = list(SIMPLE.finditer(compound))
    assert "".join(found[0] for found in simple) == compound, f"unread selector {compound}"
    for found in simple:
        if found["tag"] and element.tag != found["tag"]:
            return False
        if found["cls"] and found["cls"] not in element.attrs.get("class", "").split():
            return False
        if found["name"] and element.attrs.get(found["name"]) != found["value"]:
            return False
        if found["nth"] and (
            element.parent is None
            or element.parent.children.index(element) + 1 != int(found["nth"])
        ):
            return False
    return True


def _select(document: _Document, selector: str) -> list[_Element]:
    """What `querySelectorAll(selector)` finds in `document`, in document order, for a
    selector of compounds joined by descendant combinators, the only ones `ACTIONS`
    writes."""
    *outer, last = selector.split()
    found = []
    for element in document.elements:
        if not _matches(element, last):
            continue
        node = element.parent
        for compound in reversed(outer):
            while node is not None and not _matches(node, compound):
                node = node.parent
            if node is None:
                break
            node = node.parent
        else:
            found.append(element)
    return found


class Claim(NamedTuple):
    """What an action of `ACTIONS` says it presses or sets: a heading by its text and
    the class it carries, if any, or a control by its tag, its label and, for a select,
    the option the action chooses."""

    tag: str
    text: str
    cls: str | None = None
    option: str | None = None


#: Each action's claim, by the action's name.
CLAIMS = {
    "sort by date": Claim("th", "Date"),
    "sort by significance": Claim("th", "S", cls="site-col-s"),
    "sort by id": Claim("th", "ID", cls="site-col-id"),
    "kind: upper bound": Claim("select", "Kind", option="Upper bound"),
    "hide superseded": Claim("input", "Hide superseded"),
}


def test_every_action_presses_or_sets_the_control_its_name_claims() -> None:
    """Each action `load` times finds its control as the `interact` probe does, the
    first match of its selector, here on the filter bar `result_filters` writes for a
    register that holds every kind and on the table's header `result_head` writes; and
    that control is the one the action's name claims. A sort presses its column's
    heading, by the heading's text and class, and a filter sets the control its label
    names, which offers the value the action sets and the empty one it sets back. The
    owner reordered the columns twice in October (think-t090, think-m3m4): a sort left
    on an old position after a third would time another column under this one's name."""
    register = overview_data.Overview(
        results=[
            overview_data.Result(
                record={"id": f"T-{index:03d}", "kind": kind, "registered": "2026-12-01"},
                group="",
                credit="",
                ours=False,
                status="recorded",
            )
            for index, kind in enumerate(KINDS, start=1)
        ],
        cases={5: {}},
        recent_lower=frozenset(),
        groups=[],
    )
    # The table's own class, as `table_of_results` writes it and `test_overview` holds.
    page = _Document(
        overview_sections.result_filters(register, [], overview_sections.RESULTS_DEFAULTS)
        + '<table class="kpress-table site-table site-results">'
        + overview_sections.result_head()
        + "<tbody></tbody></table>"
    )
    assert [name for name, _selector, _value in tool.ACTIONS] == list(CLAIMS)
    for name, selector, value in tool.ACTIONS:
        claim = CLAIMS[name]
        found = _select(page, selector)
        assert found, (name, selector)
        control = found[0]
        assert control.tag == claim.tag, (name, selector)
        if claim.tag == "th":
            assert control.text().strip() == claim.text, (name, selector)
            assert "data-sort" in control.attrs, (name, selector)
            assert claim.cls is None or claim.cls in control.attrs.get("class", "").split()
            assert value is None, name
            continue
        label = control.parent
        assert label is not None, name
        assert label.tag == "label", name
        assert "hidden" not in label.attrs, name
        assert label.text(own=True).strip() == claim.text, (name, selector)
        if value is None:
            assert control.attrs.get("type") == "checkbox", (name, selector)
        else:
            options = {
                option.attrs.get("value"): option.text().strip()
                for option in control.children
                if option.tag == "option"
            }
            assert options.get(value) == claim.option, (name, options)
            assert "" in options, (name, options)
    assert tool.INTERACT.strip()
