"""The site's shared assets: how they are named, written, linked, checked and put back.

`devtools.site_assets` publishes what every site page carries as content-hashed files
under `assets/`; `render_overview` links them, `render_case_pages.rebase_links` moves a
page's links when it stands in a directory, and `check_published_site.asset_checks`
holds a built or deployed site to serving them whole. Each is tested here on fixtures,
with the negative control beside the rule.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from threading import Event, Thread
from typing import Any, NamedTuple

import pytest
from nodejs_wheel import node

from devtools import check_published_site, render_overview, site_assets, site_math
from devtools.render_case_pages import rebase_links
from tests import site_renders

FACE = b"wOF2 a face"
#: A page program's bytes, which the bundle only names and copies.
PROGRAM = "a page program"
SCRIPT = site_assets.SiteAssets().script("x.js", PROGRAM)


def _bundle() -> tuple[site_assets.SiteAssets, str, str]:
    return _bundle_into(site_assets.SiteAssets())


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def _bundle_into(assets: site_assets.SiteAssets) -> tuple[site_assets.SiteAssets, str, str]:
    url = assets.face("pt-serif-latin-400-normal.woff2", FACE)
    sheet = assets.stylesheet("kpress.css", f'@font-face {{ src: url("{url}"); }}')
    script = assets.script("table.js", PROGRAM)
    page = (
        f"<head>{site_assets.preload_tags(assets, 'index.html')}\n"
        f"{site_assets.stylesheet_tag(sheet, 'index.html')}</head>"
        f"<body>{site_assets.script_tag(script, 'index.html')}</body>"
    )
    return assets, url, page


def test_a_file_is_named_by_its_content() -> None:
    assets, url, _ = _bundle()
    digest = hashlib.sha256(FACE).hexdigest()[:16]
    assert url == f"../fonts/pt-serif-latin-400-normal.{digest}.woff2"
    ref = assets.script("table.js", PROGRAM + " again")
    assert ref.output_path is not None
    assert ref.output_path != assets.script("table.js", PROGRAM).output_path


def test_a_page_names_a_file_from_where_it_is_served() -> None:
    ref = site_assets.SiteAssets().script("x.js", "1")
    assert site_assets.asset_href(ref, "index.html") == f"assets/{ref.output_path}"
    assert site_assets.asset_href(ref, "cases/index.html") == f"../assets/{ref.output_path}"


def test_a_page_with_a_closing_tag_in_its_asset_is_refused() -> None:
    with pytest.raises(SystemExit):
        site_assets.SiteAssets().script("x.js", "'</script>'")
    with pytest.raises(SystemExit):
        site_assets.SiteAssets().stylesheet("x.css", "/* </style> */")


def test_what_a_page_names_includes_its_stylesheets_faces() -> None:
    assets, url, page = _bundle()
    files = assets.referenced([page])
    assert url.removeprefix("../") in files
    assert len(files) == 3  # the stylesheet, its face and the script
    with pytest.raises(SystemExit, match="no build wrote"):
        assets.referenced(['<script src="assets/js/gone.0000000000000000.js"></script>'])


def test_a_render_kept_for_another_process_takes_its_files_with_it() -> None:
    """A bundle that never ran a render is given the files the render added, and then
    names, writes and puts back the page as the bundle that rendered it does. A file the
    bundle already held is recorded when a render adds it again, since the process that
    reads the render back may hold none of it."""
    assets, _, page = _bundle()
    with assets.recorded() as added:
        assets.face("pt-serif-latin-400-normal.woff2", FACE)
        again = assets.script("table.js", PROGRAM)
    assert added == {
        again.output_path,
        f"fonts/pt-serif-latin-400-normal.{_digest(FACE)}.woff2",
    }
    with assets.recorded() as everything:
        _, _, same = _bundle_into(assets)
    assert same == page
    assert everything == set(assets.files())
    reader = site_assets.SiteAssets()
    with pytest.raises(SystemExit, match="which no build wrote"):
        reader.referenced([page])
    reader.restore({output: assets.files()[output] for output in everything})
    assert reader.referenced([page]) == assets.referenced([page])
    assert reader.inlined(page) == assets.inlined(page)
    assert site_assets.preload_tags(reader, "index.html") == site_assets.preload_tags(
        assets, "index.html"
    )


@pytest.mark.parametrize(
    ("output", "message"),
    [
        ("js/table.0000000000000000.js", "does not hold the bytes it is named for"),
        ("fonts/pt-serif-latin-400-normal.0000000000000000.woff2", "does not hold the bytes"),
        ("pages/index.html", "not a site asset path"),
        ("js/../table.0123.js", "not a site asset path"),
        ("js/table.js", "not a site asset path"),
    ],
)
def test_a_kept_file_that_is_not_what_its_name_says_is_refused(
    output: str, message: str
) -> None:
    """The negative control: kept bytes are served only at the path their content gives,
    and only in a folder the bundle writes."""
    with pytest.raises(SystemExit, match=message):
        site_assets.SiteAssets().restore({output: b"something else"})


def test_processes_that_share_renders_make_each_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two processes of one gate step, played here by two bundles: the first asked
    renders and keeps the text with the files the render added; the second reads both
    back without rendering, and its bundle can then write the page. With no directory
    named, every call renders, as a plain `pytest` run does."""
    calls: list[str] = []
    first = site_assets.SiteAssets()
    current = [first]

    def build() -> list[tuple[str, str]]:
        calls.append("rendered")
        script = current[0].script("shared-render.js", PROGRAM)
        return [("page.html", site_assets.script_tag(script, "page.html"))]

    monkeypatch.setattr(site_assets, "shared", lambda: _Bundle(current[0]))
    monkeypatch.delenv(site_renders.SHARED_RENDERS, raising=False)
    assert site_renders.shared("a page", build) == site_renders.shared("a page", build)
    assert calls == ["rendered", "rendered"]
    assert not list(tmp_path.iterdir())

    _share_in(tmp_path, monkeypatch)
    rendered = site_renders.shared("a page", build)
    current[0] = second = site_assets.SiteAssets()
    assert site_renders.shared("a page", build) == rendered
    assert calls == ["rendered", "rendered", "rendered"]
    text = rendered[0][1]
    assert second.referenced([text]) == first.referenced([text]) != {}
    # A render that names a file this process added earlier, and adds nothing itself,
    # still takes that file to a process that holds none of it.
    current[0] = first
    named = site_assets.script_tag(first.script("shared-render.js", PROGRAM), "later.html")
    assert site_renders.shared("a later page", lambda: [("later.html", named)])
    current[0] = third = site_assets.SiteAssets()
    ((_, later),) = site_renders.shared("a later page", build)
    assert later == named
    assert third.referenced([later]) == first.referenced([later]) != {}
    current[0] = second
    # Another render is another entry, and the journal says which were made.
    site_renders.shared("another page", build)
    journal = [
        json.loads(line)
        for line in (tmp_path / site_renders.RENDER_JOURNAL).read_text().splitlines()
    ]
    assert [(line["key"], line["event"]) for line in journal] == [
        ("a page", "rendered"),
        ("a page", "reused"),
        ("a later page", "rendered"),
        ("a later page", "reused"),
        ("another page", "rendered"),
    ]
    assert all(line["seconds"] >= 0 and line["waited"] >= 0 for line in journal)
    assert not list(tmp_path.glob("*.partial"))


class _Bundle(NamedTuple):
    assets: site_assets.SiteAssets


def _share_in(directory: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Name `directory` as one gate step names its own: with this run's marker in it."""
    (directory / site_renders.RUN_MARKER).write_text("this-run", encoding="utf-8")
    monkeypatch.setenv(site_renders.SHARED_RENDERS, str(directory))
    monkeypatch.setenv(site_renders.SHARED_RENDERS_RUN, "this-run")


def test_blocks_recording_the_same_files_end_independently() -> None:
    """A block inside another records the same paths, so the two sets are equal; each
    block's end removes its own, and the outer goes on recording after the inner ends."""
    assets = site_assets.SiteAssets()
    with assets.recorded() as outer:
        first = assets.script("table.js", PROGRAM).output_path
        with assets.recorded() as inner:
            assert inner == set()
        with assets.recorded() as inner:
            assets.script("table.js", PROGRAM)
            assert inner == outer == {first}
        later = assets.script("later.js", PROGRAM).output_path
        assert inner == {first}
        assert outer == {first, later}
    assets.script("after.js", PROGRAM)
    assert outer == {first, later}


def test_a_directory_without_this_runs_marker_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A directory kept from another run holds no marker, or another run's: nothing is
    rendered into it and nothing read from it, with or without a run named."""
    monkeypatch.setattr(site_assets, "shared", lambda: _Bundle(site_assets.SiteAssets()))
    _share_in(tmp_path, monkeypatch)
    assert site_renders.shared("a page", lambda: [("page.html", "kept")])
    kept = sorted(path.name for path in tmp_path.iterdir())

    def build() -> list[tuple[str, str]]:
        raise AssertionError("rendered into a refused directory")

    for marker, run in ((None, "this-run"), ("another-run", "this-run"), ("this-run", None)):
        if marker is None:
            (tmp_path / site_renders.RUN_MARKER).unlink()
        else:
            (tmp_path / site_renders.RUN_MARKER).write_text(marker, encoding="utf-8")
        if run is None:
            monkeypatch.delenv(site_renders.SHARED_RENDERS_RUN)
        else:
            monkeypatch.setenv(site_renders.SHARED_RENDERS_RUN, run)
        with pytest.raises(RuntimeError, match="does not hold the run marker"):
            site_renders.shared("a page", build)
        (tmp_path / site_renders.RUN_MARKER).write_text("this-run", encoding="utf-8")
        assert sorted(path.name for path in tmp_path.iterdir()) == kept


def test_each_caller_shares_under_a_key_of_its_own_and_reads_back_in_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The keys the callers in `site_renders` share under, over stand-in pages: two
    pages are two entries, the result pages and the forwarders are two entries, and an
    entry of several texts is read back in the order it was rendered, not by name."""
    page = render_overview.Page
    made = {
        "a.html": page("a.html", "<p>A</p>"),
        "b.html": page("b.html", "<p>B</p>"),
    }
    results = [page("results/z.html", "<p>Z</p>"), page("results/a.html", "<p>first</p>")]
    forwarded = [page("old.html", "<p>forwarder</p>")]
    monkeypatch.setattr(site_assets, "shared", lambda: _Bundle(site_assets.SiteAssets()))
    monkeypatch.setattr(render_overview, "PAGES", {n: lambda n=n: made[n] for n in made})
    monkeypatch.setattr(render_overview, "result_fragments", lambda: iter(results))
    monkeypatch.setattr(render_overview, "forwarder_pages", lambda: list(forwarded))
    _share_in(tmp_path, monkeypatch)

    def ask() -> tuple[object, ...]:
        # Past each caller's own memo, as a second process starts.
        return (
            site_renders.page.__wrapped__("a.html"),
            site_renders.page.__wrapped__("b.html"),
            site_renders.result_pages.__wrapped__(),
            site_renders.forwarders.__wrapped__(),
        )

    rendered = ask()
    assert rendered == (made["a.html"], made["b.html"], tuple(results), tuple(forwarded))

    def refuse() -> render_overview.Page:
        raise AssertionError("rendered again")

    monkeypatch.setattr(render_overview, "PAGES", dict.fromkeys(made, refuse))
    monkeypatch.setattr(render_overview, "result_fragments", refuse)
    monkeypatch.setattr(render_overview, "forwarder_pages", refuse)
    assert ask() == rendered
    journal = [
        json.loads(line)
        for line in (tmp_path / site_renders.RENDER_JOURNAL).read_text().splitlines()
    ]
    keys = [line["key"] for line in journal if line["event"] == "rendered"]
    assert keys == ["page a.html", "page b.html", "result pages", "forwarders"]
    assert [line["key"] for line in journal if line["event"] == "reused"] == keys


def test_a_second_asker_waits_for_the_render_and_reads_it_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two askers of one render, each with a descriptor of its own on the lock file as
    two processes have: the second waits while the first renders, renders nothing, and
    reads the finished entry back."""
    monkeypatch.setattr(site_assets, "shared", lambda: _Bundle(site_assets.SiteAssets()))
    _share_in(tmp_path, monkeypatch)
    rendering, finish = Event(), Event()
    calls: list[str] = []

    def build() -> list[tuple[str, str]]:
        calls.append("rendered")
        rendering.set()
        assert finish.wait(30)
        return [("page.html", "<p>once</p>")]

    answers: dict[str, list[tuple[str, str]]] = {}
    first = Thread(target=lambda: answers.update(first=site_renders.shared("a page", build)))
    second = Thread(target=lambda: answers.update(second=site_renders.shared("a page", build)))
    first.start()
    assert rendering.wait(30)
    second.start()
    second.join(0.5)
    assert second.is_alive()
    assert "second" not in answers
    assert not list(tmp_path.glob("*.json"))
    finish.set()
    first.join(30)
    second.join(30)
    assert calls == ["rendered"]
    assert answers["first"] == answers["second"] == [("page.html", "<p>once</p>")]
    journal = [
        json.loads(line)
        for line in (tmp_path / site_renders.RENDER_JOURNAL).read_text().splitlines()
    ]
    assert [line["event"] for line in journal] == ["rendered", "reused"]
    assert journal[1]["waited"] >= 0.4


def test_an_entry_appears_whole_or_not_at_all(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The entry is written beside its name and moved into place, so a reader finds a
    whole entry or none: nothing is written to the entry's own path, the file moved
    there is complete, and what a writer that died left half-written is not read."""
    monkeypatch.setattr(site_assets, "shared", lambda: _Bundle(site_assets.SiteAssets()))
    _share_in(tmp_path, monkeypatch)
    written: list[str] = []
    moved: list[tuple[str, str, bool, object]] = []
    write_text, replace = Path.write_text, Path.replace

    def spy_write(self: Path, *args: Any, **options: Any) -> int:
        written.append(self.name)
        return write_text(self, *args, **options)

    def spy_replace(self: Path, target: Path) -> Path:
        whole = json.loads(self.read_text(encoding="utf-8"))
        moved.append((self.name, target.name, target.exists(), whole["texts"]))
        return replace(self, target)

    monkeypatch.setattr(Path, "write_text", spy_write)
    monkeypatch.setattr(Path, "replace", spy_replace)
    assert site_renders.shared("a page", lambda: [("page.html", "<p>whole</p>")])
    monkeypatch.undo()
    (entry,) = tmp_path.glob("*.json")
    ((source, target, existed, texts),) = moved
    assert target == entry.name
    assert source.endswith(".partial")
    assert not existed
    assert texts == [["page.html", "<p>whole</p>"]]
    assert written == [source]
    # A writer that died mid-write leaves only its partial file, which no reader opens.
    monkeypatch.setattr(site_assets, "shared", lambda: _Bundle(site_assets.SiteAssets()))
    _share_in(tmp_path, monkeypatch)
    entry.rename(entry.with_suffix(".999.partial"))
    entry.with_suffix(".999.partial").write_text('{"key": "a page", "texts": [["pa')
    assert site_renders.shared("a page", lambda: [("page.html", "<p>again</p>")]) == [
        ("page.html", "<p>again</p>")
    ]
    assert json.loads(entry.read_text(encoding="utf-8"))["texts"] == [
        ["page.html", "<p>again</p>"]
    ]


def test_a_stand_in_for_the_raw_case_records_is_never_shared(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`test_case_page_subsets` puts a stand-in where the renderer keeps its raw render
    of every record. With renders shared, a stand-in is used by the process that has it
    and written nowhere; only the renderer's own function is rendered once for all."""
    from devtools import render_case_pages  # noqa: PLC0415

    monkeypatch.setattr(site_assets, "shared", lambda: _Bundle(site_assets.SiteAssets()))
    monkeypatch.setattr(site_renders, "RAW_CASE_RECORDS_SHARED", [])
    _share_in(tmp_path, monkeypatch)
    before = sorted(path.name for path in tmp_path.iterdir())

    def stand_in() -> str:
        return ""

    monkeypatch.setattr(render_case_pages, "_rendered", stand_in)
    site_renders.share_the_raw_case_records()
    assert vars(render_case_pages)["_rendered"] is stand_in
    assert sorted(path.name for path in tmp_path.iterdir()) == before
    assert site_renders.RAW_CASE_RECORDS_SHARED == []

    calls: list[str] = []

    def own() -> str:
        calls.append("rendered")
        return "<p>every record</p>"

    own.__module__, own.__qualname__ = render_case_pages.__name__, "_rendered"
    monkeypatch.setattr(render_case_pages, "_rendered", own)
    site_renders.share_the_raw_case_records()
    site_renders.share_the_raw_case_records()
    assert vars(render_case_pages)["_rendered"]() == "<p>every record</p>"
    assert calls == ["rendered"]
    assert site_renders.RAW_CASE_RECORDS_SHARED == [True]
    assert len(list(tmp_path.glob("*.json"))) == 1


def test_the_gate_step_and_the_tests_name_the_shared_renders_alike() -> None:
    """The step sets the directory and reads the journal by names the tests own."""
    from sqpack.cli import validate  # noqa: PLC0415

    assert validate.SITE_RENDERS == site_renders.SHARED_RENDERS
    assert validate.SITE_RENDER_JOURNAL == site_renders.RENDER_JOURNAL
    assert validate.SITE_RENDERS_RUN == site_renders.SHARED_RENDERS_RUN
    assert validate.SITE_RENDER_MARKER == site_renders.RUN_MARKER


def test_the_render_cost_tool_renders_each_named_page_once_in_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`site_render_costs.measure` on stand-in renders: one call each, in the order
    asked, and a name it does not know refused before anything is rendered."""
    from devtools import site_render_costs  # noqa: PLC0415

    made: list[str] = []
    monkeypatch.setattr(
        render_overview,
        "PAGES",
        {name: lambda name=name: made.append(name) for name in ("a.html", "b.html")},
    )
    monkeypatch.setattr(
        site_render_costs, "COLLECTIONS", {"case records": lambda: made.append("records")}
    )
    rows = site_render_costs.measure(["b.html", "case records", "a.html"])
    assert [name for name, _, _ in rows] == ["b.html", "case records", "a.html"]
    assert made == ["b.html", "records", "a.html"]
    assert all(wall >= 0 and cpu >= 0 for _, wall, cpu in rows)
    with pytest.raises(SystemExit, match=r"not a render this tool knows: c\.html"):
        site_render_costs.measure(["a.html", "c.html"])
    assert made == ["b.html", "records", "a.html"]


def test_independent_builds_keep_each_others_assets(tmp_path: Path) -> None:
    assets, _, page = _bundle()
    files = assets.referenced([page])
    left = tmp_path / "assets" / "js" / "old.0000000000000000.js"
    left.parent.mkdir(parents=True)
    left.write_text("stale", encoding="utf-8")
    assert site_assets.stale_assets(tmp_path, files)
    site_assets.write_assets(tmp_path, files)
    assert left.exists()
    assert site_assets.stale_assets(tmp_path, files) == []
    assert site_assets.stale_assets(tmp_path, files, exact=True) == [
        "assets/js/old.0000000000000000.js"
    ]
    (tmp_path / "assets" / next(iter(files))).write_bytes(b"changed")
    assert site_assets.stale_assets(tmp_path, files) == [f"assets/{next(iter(files))}"]


def test_a_page_put_back_whole_carries_its_assets(tmp_path: Path) -> None:
    assets, _, page = _bundle()
    image = assets.image("packing.svg", b'<svg xmlns="http://www.w3.org/2000/svg"/>')
    page = page.replace(
        "</body>",
        f'<img src="{site_assets.asset_href(image, "index.html")}" alt="Packing"></body>',
    )
    whole = assets.inlined(page)
    assert 'src="data:image/svg+xml;base64,' in whole
    assert PROGRAM in whole
    assert 'url("data:font/woff2;base64,' in whole
    assert "assets/" not in whole
    (tmp_path / "index.html").write_text(page, encoding="utf-8")
    site_assets.write_assets(tmp_path, assets.referenced([page]))
    assert site_assets.inlined_from(tmp_path, "index.html") == whole


def test_a_page_may_fetch_its_shared_assets_and_nothing_else() -> None:
    _, _, page = _bundle()
    render_overview.assert_fetches_only_assets("index.html", page)
    render_overview.assert_fetches_only_assets(
        "cases/index.html", page.replace('"assets/', '"../assets/')
    )
    for fetch in (
        '<script src="vendor/x.js"></script>',
        '<link rel="stylesheet" href="https://example.com/x.css">',
        '<link rel="stylesheet" href="styles/x.css">',
        '<link rel="icon" href="assets/icon.svg">',
        "<style>@import 'x.css';</style>",
        '<style>body { background: url("x.png"); }</style>',
    ):
        with pytest.raises(SystemExit, match="fetches more"):
            render_overview.assert_fetches_only_assets("x.html", fetch)


def test_a_rebase_moves_a_scripts_source_and_not_a_styles_text() -> None:
    markup = (
        f"{site_assets.script_tag(SCRIPT, 'index.html')}"
        "<style>/* assets/css/y.css */</style>"
        '<link rel="stylesheet" href="assets/css/z.0000000000000000.css">'
    )
    moved = rebase_links(markup, "cases")
    assert site_assets.script_tag(SCRIPT, "cases/index.html") in moved
    assert "<style>/* assets/css/y.css */</style>" in moved
    assert 'href="../assets/css/z.0000000000000000.css"' in moved


def test_the_deploy_check_holds_every_named_file_to_its_bytes() -> None:
    assets, _, page = _bundle()
    files = {f"assets/{path}": data for path, data in assets.referenced([page]).items()}
    pages = {"index.html": page, "cases/index.html": page.replace('"assets/', '"../assets/')}
    [(ok, line)] = check_published_site.asset_checks(pages, files.get)
    assert ok, line
    assert "each of 3 files" in line
    face = next(path for path in files if path.endswith(".woff2"))
    missing = {path: data for path, data in files.items() if path != face}
    [(ok, line)] = check_published_site.asset_checks(pages, missing.get)
    assert not ok
    assert "is not served" in line
    altered = {**files, face: b"another face"}
    [(ok, line)] = check_published_site.asset_checks(pages, altered.get)
    assert not ok
    assert "not the bytes" in line
    [(ok, line)] = check_published_site.asset_checks({"x.html": "<p></p>"}, files.get)
    assert ok
    assert "no page here names one" in line


@pytest.fixture(scope="module")
def home() -> tuple[str, str]:
    """The overview as written, and as served with its assets put back."""
    return site_renders.html("index.html"), site_renders.served("index.html")


def test_every_site_page_links_the_shared_design_system(home: tuple[str, str]) -> None:
    """The site's pages carry no face or KaTeX inline, and name the shared files; put
    back whole, they carry what the explainer's functions give."""
    from devtools.render_n11_lower_bounds_explainer import (  # noqa: PLC0415
        katex_js,
        kpress_static,
    )

    page, served = home
    assert "@font-face" not in page
    assert "data-site-font-preload" in page
    assert katex_js(kpress_static()) not in page
    assert katex_js(kpress_static()) not in served
    bundle = site_assets.shared()
    for ref in (bundle.kpress_css, bundle.katex_css, bundle.relation_css):
        inline = bundle.assets.inlined(site_assets.stylesheet_tag(ref, "index.html"))
        assert inline in served
    assert 'data-site-math="' in page
    assert 'data-site-math="' in served
    assert "<style data-site-math-styles>" in served
    version = (kpress_static() / "katex/VERSION").read_text(encoding="utf-8").split()[-1]
    for text in (page, served):
        assert 'class="katex-html"' in text
        assert re.search(r"<math(?:\s|>)", text)
        assert f'<meta name="site-math-katex" content="{version}">' in text


def test_asset_publication_refuses_changed_content_at_an_existing_path(tmp_path: Path) -> None:
    site_assets.write_assets(tmp_path, {"js/example.1234567890123456.js": b"one"})
    with pytest.raises(ValueError, match="asset collision"):
        site_assets.write_assets(tmp_path, {"js/example.1234567890123456.js": b"two"})
    assert (tmp_path / "assets/js/example.1234567890123456.js").read_bytes() == b"one"


def test_linked_inline_assets_preserve_order_fonts_and_json(tmp_path: Path) -> None:
    inline = "<head><style>@font-face{src:url(data:font/woff2;base64,d09GMg==)}</style>"
    inline += "<script>bootstrap</script></head><body><script>application</script>"
    inline += '<script type="application/json">{"kept":true}</script></body>'
    linked, files = site_assets.link_inline_assets(inline, "papers/example.html")
    assert "base64" not in linked
    assert "<script>bootstrap</script>" in linked
    assert '<script type="application/json">{"kept":true}</script>' in linked
    assert '<script src="../assets/js/' in linked
    assert any(path.endswith(".woff2") for path in files)
    site_assets.write_assets(tmp_path, files)
    page = tmp_path / "papers/example.html"
    page.parent.mkdir()
    page.write_text(linked)
    restored = site_assets.read_inline_page(page)
    assert "<script>application</script>" in restored
    assert "base64,d09GMg==" in restored


@pytest.mark.parametrize("page_path", ["index.html", "papers/example.html"])
def test_linked_publication_preloads_only_its_front_faces_once_before_styles(
    page_path: str,
) -> None:
    bundle = site_assets.shared()
    inline = bundle.assets.inlined(
        f"<head>{site_assets.stylesheet_tag(bundle.kpress_css, page_path)}</head>"
    )
    linked, files = site_assets.link_inline_assets(inline, page_path)
    expected = re.findall(
        r"<link data-site-font-preload [^>]+>\n?",
        site_assets.preload_tags(bundle.assets, page_path),
    )
    assert len(expected) == len(site_assets.PRELOADED_FACES)
    assert len(expected) == len(set(expected))
    # Prose variables need the italic face before first layout, just as surrounding
    # prose and navigation need their upright faces.
    for face_name in (
        "pt-serif-latin-400-normal.woff2",
        "pt-serif-latin-400-italic.woff2",
        "source-sans-3-latin-wght-normal.woff2",
    ):
        ref = bundle.assets.face_ref(face_name)
        assert ref is not None
        assert f'href="{site_assets.asset_href(ref, page_path)}"' in "".join(expected)
    for tag in expected:
        assert linked.count(tag) == 1
        assert linked.index(tag) < linked.index('rel="stylesheet"')
        assert "crossorigin" not in tag
        assert 'rel="preload"' not in tag
    bootstrap = site_assets.font_preload_bootstrap_tag()
    assert linked.count(bootstrap) == 1
    assert linked.index(bootstrap) < linked.index('rel="stylesheet"')
    assert site_assets.link_inline_assets(linked, page_path) == (linked, files)
    assert bundle.assets.inlined(linked) == inline

    # A shared bundle cache containing these faces does not make a font-free
    # fragment depend on them or enlarge a tiny prepared-math publication.
    small, small_files = site_assets.link_inline_assets(
        "<head><style>p{color:navy}</style></head>", page_path
    )
    assert "data-site-font-preload" not in small
    assert not any(name.endswith(".woff2") for name in small_files)


def test_font_preload_activation_chooses_credentials_before_starting_requests() -> None:
    fixture = Path(__file__).parent / "node/site_assets/preload-fonts.mjs"
    result = node([str(fixture)], return_completed_process=True, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_prepared_shared_shell_inlines_metric_css_and_remains_idempotent() -> None:
    bundle = site_assets.shared()
    page_path = "papers/example.html"
    shell = (
        f"<html><head><title>Prepared mathematics</title>{bundle.head(page_path)}</head>"
        r'<body><span class="tex">\frac{1}{2}+x</span></body></html>'
    )
    prepared = site_math.prepare(shell, page_path=page_path)
    metric = re.search(
        r'<link data-site-math-styles rel="stylesheet" href="../assets/([^"]+)">',
        prepared,
    )
    assert metric is not None
    metric_css = bundle.assets.files()[metric[1]].decode("utf-8")
    assert "[data-site-math]" in metric_css
    assert re.search(r"\.sm[0-9a-f]{10}", metric_css)
    provenance = re.search(r'<meta name="site-math-katex" content="[^"]+">', prepared)
    assert provenance is not None

    whole = bundle.assets.inlined(prepared)
    inline_metric = re.search(r"<style data-site-math-styles>(.*?)</style>", whole, re.DOTALL)
    assert inline_metric is not None
    assert inline_metric[1] == metric_css
    assert 'rel="stylesheet"' not in whole
    assert "<script" not in whole
    assert not re.search(r'(?:href|src)="(?:\.\./)*assets/', whole)
    assert bundle.assets.referenced([whole]) == {}
    assert provenance[0] in whole
    assert whole.count('name="site-math-katex"') == 1
    assert site_math.prepare(whole, page_path=page_path) == whole

    relinked, files = site_assets.link_inline_assets(whole, page_path)
    relinked_metric = re.search(
        r'<link data-site-math-styles rel="stylesheet" href="../assets/([^"]+)">',
        relinked,
    )
    assert relinked_metric is not None
    assert "<style data-site-math-styles>" not in relinked
    assert files[relinked_metric[1]].decode("utf-8") == metric_css
    assert provenance[0] in relinked
    assert relinked.count('name="site-math-katex"') == 1
    assert site_math.prepare(relinked, page_path=page_path) == relinked
    assert bundle.assets.inlined(relinked) == whole


@pytest.mark.parametrize(
    "tag",
    [
        (
            '<link data-site-math-styles rel="stylesheet" '
            'href="assets/css/missing.0000000000000000.css">'
        ),
        '<link data-site-math-styles rel="stylesheet" href="assets/css/../../outside.css">',
        '<link data-site-math-styles rel="stylesheet" href="https://example.org/metrics.css">',
        '<link data-site-math-styles rel="stylesheet" href="//example.org/metrics.css">',
        '<link data-site-math-styles="wrong" rel="stylesheet" href="assets/css/metrics.css">',
        (
            '<link data-site-math-styles media="print" rel="stylesheet" '
            'href="assets/css/metrics.css">'
        ),
    ],
)
def test_metric_stylesheet_inlining_refuses_undeclared_or_unsupported_links(tag: str) -> None:
    with pytest.raises(SystemExit):
        site_assets.SiteAssets().inlined(f"<head>{tag}</head>")


@pytest.mark.parametrize(
    "output",
    ["css/../../outside.css", "css/./metrics.css", "css/metrics.css?query=1"],
)
def test_metric_stylesheet_inlining_rejects_unsafe_paths_before_read(output: str) -> None:
    reads: list[str] = []

    def read(path: str) -> bytes:
        reads.append(path)
        return b"untrusted contents"

    tag = f'<link data-site-math-styles rel="stylesheet" href="assets/{output}">'
    with pytest.raises(SystemExit):
        site_assets.inline_assets(f"<head>{tag}</head>", read)
    assert reads == []


@pytest.mark.parametrize(
    "tag",
    [
        '<style data-site-math-styles="wrong">body { color: black; }</style>',
        '<style data-site-math-styles media="print">body { color: black; }</style>',
    ],
)
def test_metric_stylesheet_relinking_refuses_unsupported_marked_styles(tag: str) -> None:
    with pytest.raises(SystemExit):
        site_assets.link_inline_assets(f"<head>{tag}</head>", "index.html")


def test_site_code_symbol_stylesheet_publishes_its_joined_face() -> None:
    from devtools.render_n11_lower_bounds_explainer import (  # noqa: PLC0415
        code_symbol_face_css,
        kpress_static,
    )

    head, _script = render_overview.page_assets()
    bundle = site_assets.shared()
    files = bundle.assets.referenced([head])
    sheets = [name for name in files if name.startswith("css/code-symbols.")]
    assert len(sheets) == 1
    css = files[sheets[0]].decode()
    for face in ("KaTeX_AMS-Regular", "KaTeX_Main-Regular"):
        faces = [name for name in files if name.startswith(f"fonts/{face}-code-symbols.")]
        assert len(faces) == 1
        assert files[faces[0]].startswith(b"wOF2")
        assert f'url("../{faces[0]}")' in css
    assert "unicode-range: U+211D;" in css
    assert "unicode-range: U+2194, U+2264;" in css
    assert code_symbol_face_css(kpress_static()) in bundle.assets.inlined(head)


def test_site_glyph_stylesheet_publishes_its_joined_faces() -> None:
    from devtools.render_n11_lower_bounds_explainer import (  # noqa: PLC0415
        kpress_static,
        site_glyph_face_css,
    )

    head, _script = render_overview.page_assets()
    bundle = site_assets.shared()
    files = bundle.assets.referenced([head])
    sheets = [name for name in files if name.startswith("css/site-glyphs.")]
    assert len(sheets) == 1
    css = files[sheets[0]].decode()
    for prefix in (
        "fonts/KaTeX_Main-Bold-site-math.",
        "fonts/pt-serif-latin-400-normal-cedilla.",
        "fonts/pt-serif-latin-700-normal-cedilla.",
        "fonts/source-sans-3-latin-wght-normal-cedilla.",
    ):
        faces = [name for name in files if name.startswith(prefix)]
        assert len(faces) == 1
        assert files[faces[0]].startswith(b"wOF2")
        assert f'url("../{faces[0]}")' in css
    assert "unicode-range: U+221A, U+2264;" in css
    assert "unicode-range: U+015E, U+015F;" in css
    assert site_glyph_face_css(kpress_static()) in bundle.assets.inlined(head)
