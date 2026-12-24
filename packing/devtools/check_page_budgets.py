#!/usr/bin/env python3
"""Check exact rendered HTML byte budgets for targeted site pages in seconds.

Building the complete 800+ page site in `Certificate page / overview` takes minutes; a
page budget breach on `news.html` or `changelog.html` should fail locally in seconds
before anything is pushed. This tool renders only the requested pages and checks each
against the exact same `site_urls.page_budget` and `site_urls.HARD_HTML_LIMIT` limits
enforced on the published site, reporting every page together without short-circuiting.

Usage, from `packing/`:
    uv run --frozen --all-extras --group dev python -m devtools.check_page_budgets
    uv run --frozen --all-extras --group dev python -m devtools.check_page_budgets \
        --pages news.html index.html
"""

from __future__ import annotations

import argparse
import json
import time
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass

from devtools import render_overview, site_urls

#: Lightweight pages that grow with routine PRs and intake passes.
DEFAULT_PAGES: tuple[str, ...] = ("news.html", "changelog.html")


@dataclass(frozen=True)
class PageBudgetResult:
    """Measured rendered HTML size of one page against its declared ceiling."""

    page: str
    bytes: int
    budget: int
    hard_limit: int
    seconds: float
    passed: bool
    message: str


def check_rendered_budget(
    page: str,
    html_bytes: int,
    *,
    budget: int,
    hard_limit: int = site_urls.HARD_HTML_LIMIT,
    seconds: float = 0.0,
) -> PageBudgetResult:
    """Judge one rendered HTML byte count against its page ceiling and the hard limit."""
    over_budget = html_bytes > budget
    over_hard = html_bytes > hard_limit
    passed = not over_budget and not over_hard
    headroom = budget - html_bytes
    ratio = (100.0 * html_bytes / budget) if budget > 0 else 0.0
    if over_hard:
        over = html_bytes - hard_limit
        message = (
            f"OVER HARD LIMIT: {page} is {html_bytes:,} bytes "
            f"(budget {budget:,}, hard limit {hard_limit:,}, +{over:,} over hard limit)"
        )
    elif over_budget:
        message = (
            f"OVER BUDGET: {page} is {html_bytes:,} bytes "
            f"(budget {budget:,}, +{html_bytes - budget:,} over; {ratio:.1f}%)"
        )
    else:
        message = (
            f"OK: {page} is {html_bytes:,} / {budget:,} bytes "
            f"({ratio:.1f}%, {headroom:,} bytes headroom, {seconds:.2f}s)"
        )
    return PageBudgetResult(
        page=page,
        bytes=html_bytes,
        budget=budget,
        hard_limit=hard_limit,
        seconds=round(seconds, 3),
        passed=passed,
        message=message,
    )


def _registry_by_path(
    rows: Sequence[site_urls.SiteURL] | None = None,
) -> dict[str, site_urls.SiteURL]:
    loaded = site_urls.load_registry() if rows is None else rows
    return {entry.path: entry for entry in loaded}


def budget_for_page(
    page: str,
    by_path: Mapping[str, site_urls.SiteURL] | None = None,
) -> int:
    """Return the exact `site_urls.page_budget` ceiling for `page`."""
    lookup = _registry_by_path() if by_path is None else by_path
    if entry := lookup.get(page):
        return site_urls.page_budget(entry)
    if exception := site_urls.PAGE_BUDGET_EXCEPTIONS.get(page):
        return exception[0]
    return site_urls.PAGE_BUDGETS["page"]


def render_page_html(page: str) -> bytes:
    """Render one registered site page and return its UTF-8 HTML bytes."""
    if builder := render_overview.PAGES.get(page):
        return builder().html.encode("utf-8")
    known = sorted(render_overview.PAGES)
    preview = ", ".join(known[:12])
    raise KeyError(f"unknown lightweight page {page!r}; supported pages include: {preview}...")


def check_pages(
    pages: Sequence[str] = DEFAULT_PAGES,
    *,
    by_path: Mapping[str, site_urls.SiteURL] | None = None,
) -> list[PageBudgetResult]:
    """Render and check every requested page, returning all results without short-circuiting."""
    lookup = _registry_by_path() if by_path is None else by_path
    results: list[PageBudgetResult] = []
    for page in pages:
        started = time.perf_counter()
        budget = budget_for_page(page, lookup)
        try:
            rendered = render_page_html(page)
        except KeyError as error:
            elapsed = time.perf_counter() - started
            results.append(
                PageBudgetResult(
                    page=page,
                    bytes=0,
                    budget=budget,
                    hard_limit=site_urls.HARD_HTML_LIMIT,
                    seconds=round(elapsed, 3),
                    passed=False,
                    message=f"ERROR: {error.args[0]}",
                )
            )
            continue
        elapsed = time.perf_counter() - started
        results.append(
            check_rendered_budget(
                page,
                len(rendered),
                budget=budget,
                hard_limit=site_urls.HARD_HTML_LIMIT,
                seconds=elapsed,
            )
        )
    return results


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pages",
        nargs="+",
        default=list(DEFAULT_PAGES),
        metavar="PAGE",
        help="Site pages to render and check (default: news.html changelog.html)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit per-page measurements as JSON",
    )
    args = parser.parse_args(argv)
    results = check_pages(args.pages)
    if args.json:
        print(json.dumps([asdict(item) for item in results], indent=2))
    else:
        for item in results:
            print(item.message)
    return 0 if all(item.passed for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
