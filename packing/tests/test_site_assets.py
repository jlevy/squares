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
from typing import NamedTuple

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

    class Bundle(NamedTuple):
        assets: site_assets.SiteAssets

    monkeypatch.setattr(site_assets, "shared", lambda: Bundle(current[0]))
    monkeypatch.delenv(site_renders.SHARED_RENDERS, raising=False)
    assert site_renders.shared("a page", build) == site_renders.shared("a page", build)
    assert calls == ["rendered", "rendered"]
    assert not list(tmp_path.iterdir())

    monkeypatch.setenv(site_renders.SHARED_RENDERS, str(tmp_path))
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


def test_the_gate_step_and_the_tests_name_the_shared_renders_alike() -> None:
    """The step sets the directory and reads the journal by names the tests own."""
    from sqpack.cli import validate  # noqa: PLC0415

    assert validate.SITE_RENDERS == site_renders.SHARED_RENDERS
    assert validate.SITE_RENDER_JOURNAL == site_renders.RENDER_JOURNAL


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
