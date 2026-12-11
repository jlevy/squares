#!/usr/bin/env python3
"""What one render of each site page costs, in wall and in CPU seconds.

The browser tests of the site read rendered pages, and every test process that needs a
page renders it for itself unless the gate step shares renders between its processes
(`tests/site_renders.py`, `SQPACK_SITE_RENDERS`). What that sharing can save is the cost
of a render times the number of processes that would repeat it, so this prints the first
factor: each page of `render_overview.PAGES`, then every case record, every result page
and the forwarders, rendered once each in this process and in that order.

The order matters to the reading. The first render pays for what the later ones reuse in
the process (the loaded record, the shared asset bundle, the math renderer's start), so
the first row is a page plus that start-up, and a page named alone with `--only` reads
higher than its row in the full table. CPU is this process's and its reaped children's;
a wall far above it is a machine busy with something else, not a slower render.

Usage, from `packing/`:
    uv run --frozen --group dev python -m devtools.site_render_costs [--only NAME ...]

It renders the whole site, 259 s of CPU when measured on 2026-12-09, so it is a tool to
run on purpose and not a gate step (think-w5cx).
"""

from __future__ import annotations

import argparse
import resource
import time
from collections.abc import Callable, Sequence

from devtools import render_overview

#: The renders the site's tests share that are not single pages, by the name printed.
COLLECTIONS: dict[str, Callable[[], object]] = {
    "case records": render_overview.case_records,
    "result pages": lambda: list(render_overview.result_fragments()),
    "forwarders": render_overview.forwarder_pages,
}


def _cpu_seconds() -> float:
    used = 0.0
    for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN):
        usage = resource.getrusage(who)
        used += usage.ru_utime + usage.ru_stime
    return used


def measure(names: Sequence[str]) -> list[tuple[str, float, float]]:
    """Render each of `names` once, in order; return its wall and CPU seconds."""
    builders: dict[str, Callable[[], object]] = {**render_overview.PAGES, **COLLECTIONS}
    unknown = [name for name in names if name not in builders]
    if unknown:
        raise SystemExit(f"not a render this tool knows: {', '.join(unknown)}")
    rows = []
    for name in names:
        wall, cpu = time.perf_counter(), _cpu_seconds()
        builders[name]()
        rows.append((name, time.perf_counter() - wall, _cpu_seconds() - cpu))
    return rows


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="What one render of each site page costs, in wall and CPU seconds."
    )
    parser.add_argument("--only", action="append", metavar="NAME", help="render just this")
    arguments = parser.parse_args(argv)
    rows = measure(arguments.only or [*render_overview.PAGES, *COLLECTIONS])
    width = max(len(name) for name, _, _ in rows)
    print(f"{'render':<{width}}  {'wall s':>8}  {'cpu s':>8}")
    for name, wall, cpu in rows:
        print(f"{name:<{width}}  {wall:8.2f}  {cpu:8.2f}")
    print(
        f"{'total':<{width}}  {sum(row[1] for row in rows):8.2f}  "
        f"{sum(row[2] for row in rows):8.2f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
