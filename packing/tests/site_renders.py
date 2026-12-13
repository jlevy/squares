"""One render of each site page, and of each result's overview, per test process.

Rendering a page of the site costs seconds: the overview and the frontier atlas about
two each, the case records about five (one render of every record, which the record page
and the 324 record files are cut from), every page together about ten, and the
sixty-one result overviews about eight. Rendering is deterministic
(`test_overview.test_the_render_is_deterministic` renders afresh to say so), and the
site's test modules only read what is rendered, so they share one render of each, kept
here for the life of the process. Before this, `test_overview`, `test_repo_links`,
`test_case_pages`, `test_frontier_page`, `test_site_documents`, `test_result_overview`,
`test_site_math_faces` and `test_site_text_tokens` each rendered their own, and the
overview was rendered five times in one run of the suite (think-lfnl).

A test module takes these in a module-scoped fixture, never in a test's body, for two
reasons. A fixture's time is setup time, so no check carries a 9 MB render in its own
call time. And a module-scoped fixture is built before a test's own `monkeypatch`
applies, so a test that patches a renderer cannot leave a patched page in the cache; a
test that needs a page rendered under a patch calls the renderer itself.

A worker of a parallel run is a process of its own and renders its own, unless the run
names a directory in `SHARED_RENDERS`. Then the processes that name it share one render
of each page, of every result page, of the forwarders and of the case records' raw
render: the first to ask renders under a lock and writes the text with the files the
render added to the asset bundle or its text names, and the rest read both back. The
gate's browser step sets it for its xdist workers and its two serial commands, which
had each been rendering the homepage (46 s of CPU: the record's load and every case's
enclosing side) and the raw case records (32 s) for themselves, five processes in all
(think-w5cx, think-4ogr; `python -m devtools.site_render_costs` prints what a render
costs). The directory lasts one step, so a kept render is never read against a tree
that changed under it: the step writes a run marker into it and names the marker in
`SHARED_RENDERS_RUN`, and `shared` refuses a directory whose marker is not the one this
process was given, which a directory kept from another run cannot be. A plain `pytest`
run sets nothing and renders as before.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import time
from collections.abc import Callable, Iterable, Iterator
from functools import cache
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

import pytest

from devtools import overview_data, render_overview, result_overview
from devtools.repo_links import REPO

#: What the Pages jobs' partial checkouts leave out, as `pages.yml` writes the patterns
#: (`!/packing/resources/*/`, `!/packing/campaign/*/`, which
#: `test_pages_workflow` holds): every directory directly under either, with all it
#: holds. The files directly under them, `bibliography.yaml` among them, are kept.
PARTIAL_CHECKOUT_OMITS = (REPO / "packing" / "resources", REPO / "packing" / "campaign")


def leave_out_the_archive_and_the_campaign(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the working tree answer as a Pages job's checkout does: nothing under a
    directory of `PARTIAL_CHECKOUT_OMITS` is a file, is a directory or exists. Git still
    has every path, as it does there. A renderer that reads the content of such a file
    is not caught here; the Pages job itself fails on that."""
    asked = {name: getattr(Path, name) for name in ("is_file", "is_dir", "exists")}

    def omitted(path: Path) -> bool:
        for root in PARTIAL_CHECKOUT_OMITS:
            if not path.is_absolute() or root not in path.parents:
                continue
            below = path.relative_to(root).parts
            if len(below) > 1 or asked["is_dir"](path):
                return True
        return False

    def patched(name: str) -> Callable[..., bool]:
        def answer(self: Path, *args: object, **kwargs: object) -> bool:
            return False if omitted(self) else asked[name](self, *args, **kwargs)

        return answer

    for name in asked:
        monkeypatch.setattr(Path, name, patched(name))


#: Names the directory the processes of one gate step share their renders in.
#: `sqpack.cli.validate.SITE_RENDERS` is the same name, where the step sets it.
SHARED_RENDERS = "SQPACK_SITE_RENDERS"
#: One line per render asked of a shared directory, for the step's own report.
RENDER_JOURNAL = "journal.jsonl"
#: Names the run the directory belongs to, and the file in the directory that holds the
#: same text: `sqpack.cli.validate.SITE_RENDERS_RUN` and `SITE_RENDER_MARKER`.
SHARED_RENDERS_RUN = "SQPACK_SITE_RENDERS_RUN"
RUN_MARKER = "run"

type Texts = list[tuple[str, str]]


def shared(key: str, build: Callable[[], Texts]) -> Texts:
    """What `build` returns, named texts, rendered by one process of those that share a
    directory and read back by the others with the asset files the render added or
    its text names.

    The lock is held through the render, so a second process asking for the same thing
    waits for it rather than rendering beside it. With no directory named this is
    `build()`. A directory that does not hold this run's marker is refused, not read
    and not written: a render kept from another run is not checked against this tree.
    """
    root = os.environ.get(SHARED_RENDERS)
    if not root:
        return build()
    import fcntl  # noqa: PLC0415

    from devtools import site_assets  # noqa: PLC0415

    directory = Path(root)
    run = os.environ.get(SHARED_RENDERS_RUN)
    marker = directory / RUN_MARKER
    if not run or not marker.is_file() or marker.read_text(encoding="utf-8") != run:
        raise RuntimeError(
            f"{SHARED_RENDERS} names {directory}, which does not hold the run marker "
            f"{SHARED_RENDERS_RUN} names: shared renders last one gate step, so unset "
            f"{SHARED_RENDERS} rather than point it at a kept directory"
        )
    stem = hashlib.sha256(key.encode()).hexdigest()[:24]
    entry = directory / f"{stem}.json"
    assets = site_assets.shared().assets
    with (directory / f"{stem}.lock").open("w") as lock:
        asked = time.perf_counter()
        fcntl.flock(lock, fcntl.LOCK_EX)
        started = time.perf_counter()
        if entry.exists():
            kept = json.loads(entry.read_text(encoding="utf-8"))
            assets.restore(
                {output: base64.b64decode(data) for output, data in kept["assets"].items()}
            )
            texts = [(name, text) for name, text in kept["texts"]]
            event = "reused"
        else:
            with assets.recorded() as added:
                texts = build()
            # What the render added, and what its text names: a renderer that keeps a
            # file's name from an earlier render in this process (the math stylesheet)
            # adds nothing the second time, and the reader may hold none of it.
            files = {
                **{output: assets.files()[output] for output in added},
                **assets.referenced(text for _, text in texts),
            }
            kept = {
                "key": key,
                "texts": texts,
                "assets": {
                    output: base64.b64encode(files[output]).decode("ascii")
                    for output in sorted(files)
                },
            }
            partial = entry.with_suffix(f".{os.getpid()}.partial")
            partial.write_text(json.dumps(kept), encoding="utf-8")
            partial.replace(entry)
            event = "rendered"
        line = {
            "key": key,
            "event": event,
            "waited": round(started - asked, 3),
            "seconds": round(time.perf_counter() - started, 3),
            "pid": os.getpid(),
        }
        with (directory / RENDER_JOURNAL).open("a", encoding="utf-8") as journal:
            journal.write(json.dumps(line) + "\n")
    return texts


@cache
def page(name: str) -> render_overview.Page:
    """The page `render_overview.PAGES` builds as `name`, rendered once."""

    def build() -> Texts:
        built = render_overview.PAGES[name]()
        return [(built.name, built.html)]

    ((served_name, text),) = shared(f"page {name}", build)
    return render_overview.Page(served_name, text)


def html(name: str) -> str:
    """That page's text."""
    return page(name).html


class _FrontierMath(HTMLParser):
    """Count the complete canonical page before any browser or font mutation."""

    VOID = frozenset(
        (
            "area",
            "base",
            "br",
            "col",
            "embed",
            "hr",
            "img",
            "input",
            "link",
            "meta",
            "param",
            "source",
            "track",
            "wbr",
        )
    )
    MATH_CLASSES = frozenset(("kpress-math", "tex", "tex-d"))
    TOKENS = frozenset(("mi", "mn", "mo", "mtext", "ms"))

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, dict[str, str | None]]] = []
        self.rows: list[str] = []
        self.total = 0
        self.native = 0
        self.native_depth: int | None = None
        self.roots = 0
        self.token = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        classes = set((values.get("class") or "").split())
        if classes & self.MATH_CLASSES and not any(
            set((item.get("class") or "").split()) & self.MATH_CLASSES for _, item in self.stack
        ):
            self.total += 1
        in_frontier = any(item.get("id") == "frontier-table" for _, item in self.stack)
        in_results = any(
            "site-results" in (item.get("class") or "").split() for _, item in self.stack
        )
        if tag == "tr" and in_frontier and any(name == "tbody" for name, _ in self.stack):
            self.rows.append(values.get("id") or "")
        native_scope = values.get("data-site-native-math")
        if native_scope in {"frontier", "results"}:
            assert self.native_depth is None
            if native_scope == "frontier":
                assert in_frontier
                assert any(
                    name == "tr" and item.get("id") == self.rows[-1]
                    for name, item in self.stack
                )
            else:
                assert in_results
            assert {"tbody", "td"} <= {name for name, _ in self.stack}
            assert classes & self.MATH_CLASSES
            self.native_depth = len(self.stack) + 1
            self.roots, self.token = 0, False
        if self.native_depth is not None:
            assert tag != "merror"
            if tag == "math":
                assert values.get("xmlns") == "http://www.w3.org/1998/Math/MathML"
                self.roots += 1
                assert self.roots == 1
        if tag not in self.VOID:
            self.stack.append((tag, values))

    def handle_endtag(self, tag: str) -> None:
        assert self.stack
        assert self.stack[-1][0] == tag
        if len(self.stack) == self.native_depth:
            assert self.roots == 1
            assert self.token
            self.native += 1
            self.native_depth = None
        self.stack.pop()

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if (
            self.native_depth is not None
            and data.strip()
            and any(tag == "math" for tag, _ in self.stack)
            and self.stack[-1][0] in self.TOKENS
        ):
            self.token = True

    def counts(self) -> tuple[int, int]:
        assert not self.stack
        assert self.native_depth is None
        assert self.rows == [f"n-{n}" for n in range(1, 325)]
        assert self.native > 0
        return self.native, self.total


def count_frontier_math(source: str) -> tuple[int, int]:
    """Require the complete row roster and structurally readable native formulas."""
    parser = _FrontierMath()
    parser.feed(source)
    parser.close()
    return parser.counts()


@cache
def frontier_math_counts() -> tuple[int, int]:
    """Native and total formulas from every canonical frontier row and its prose."""
    return count_frontier_math(html("frontier.html"))


def served(name: str) -> str:
    """That page as a reader's browser assembles it: with every shared asset it links
    put back in it (`site_assets.SiteAssets.inlined`), for a test of what the page
    carries rather than of how it names it."""
    from devtools import site_assets  # noqa: PLC0415

    return site_assets.shared().assets.inlined(html(name))


def write(root: Path, *names: str) -> dict[str, Path]:
    """Write the pages `names` under `root` as the site serves them, with every shared
    asset they name under `root`'s `assets/` and every declared support file. Return each
    page's path, with its browser dependencies present. Pages written into
    the same `root` by several calls keep each other's assets."""
    from devtools import site_assets  # noqa: PLC0415

    written = {}
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html(name), encoding="utf-8")
        written[name] = path
    support = render_overview.support_files()
    for output in render_overview.support_file_paths():
        target = root / output
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(support[output])
    files = site_assets.shared().assets.referenced(html(name) for name in names)
    for output, data in files.items():
        target = root / site_assets.ASSETS_DIR / output
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return written


def pages() -> dict[str, str]:
    """Every page `render_overview.PAGES` builds, by name."""
    return {name: html(name) for name in render_overview.PAGES}


@cache
def overview() -> overview_data.Overview:
    """The record as the site reads it, loaded once."""
    return overview_data.load()


@cache
def result_bodies() -> dict[str, str]:
    """Every registered result's overview, by id, in the register's order."""
    loaded = overview()
    return {
        result.id: result_overview.result_popover_html(result, loaded)
        for result in loaded.results
    }


def case_records(only: tuple[int, ...] | None = None) -> dict[str, str]:
    """Canonical record files, all by default or a normalized, cached fixture subset."""
    selected = None if only is None else tuple(sorted(set(only)))
    return _case_records(selected)


def _texts(build: Callable[[], Iterable[render_overview.Page]]) -> Callable[[], Texts]:
    return lambda: [(built.name, built.html) for built in build()]


#: Holds one entry once this process reads the shared raw render of the case records.
RAW_CASE_RECORDS_SHARED: list[bool] = []


def share_the_raw_case_records() -> None:
    """Where renders are shared, give `render_case_pages` the one raw render of every
    record that all of its record files are cut from, which is nearly all a subset
    costs: 32 s of CPU against a second or two for cutting and preparing a few cases.
    The module keeps that render in an attribute it reads on every call, so the shared
    text takes its place for the life of this process, as its own `@cache` would.

    Only the renderer's own function is shared. A test that has put a stand-in there
    (`test_case_page_subsets` does) gets its stand-in, and nothing of it is written for
    another process to read."""
    if RAW_CASE_RECORDS_SHARED or not os.environ.get(SHARED_RENDERS):
        return
    from devtools import render_case_pages  # noqa: PLC0415

    # The renderer's one private memo is the seam.
    build = render_case_pages._rendered  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    own = (render_case_pages.__name__, "_rendered")
    if (getattr(build, "__module__", None), getattr(build, "__qualname__", None)) != own:
        return
    ((_, raw),) = shared("raw case records", lambda: [("", build())])
    render_case_pages._rendered = cache(lambda: raw)  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    RAW_CASE_RECORDS_SHARED.append(True)


@cache
def _case_records(only: tuple[int, ...] | None) -> dict[str, str]:
    from devtools import render_case_pages  # noqa: PLC0415

    if only is None:
        return dict(shared("case records", _texts(render_overview.case_records)))
    share_the_raw_case_records()
    return {record.name: record.html for record in render_case_pages.case_records(only=only)}


@cache
def result_pages() -> tuple[render_overview.Page, ...]:
    """Every complete result document, immutable and rendered once per process."""
    texts = shared("result pages", _texts(render_overview.result_fragments))
    return tuple(render_overview.Page(name, text) for name, text in texts)


@cache
def forwarders() -> tuple[render_overview.Page, ...]:
    """The actual forwarders, including the validated case-routing inventory."""
    texts = shared("forwarders", _texts(render_overview.forwarder_pages))
    return tuple(render_overview.Page(name, text) for name, text in texts)


@pytest.fixture(scope="module")
def prepared_forwarders() -> Iterator[tuple[render_overview.Page, ...]]:
    """Prepare immutable renderer input before per-test patches, then give each
    checker invocation a fresh list. Its parsing and every mutated-page check still
    run; repeated fake deploys need not revalidate 324 unchanged case records."""
    rendered = forwarders()
    with patch.object(render_overview, "forwarder_pages", side_effect=lambda: list(rendered)):
        yield rendered
