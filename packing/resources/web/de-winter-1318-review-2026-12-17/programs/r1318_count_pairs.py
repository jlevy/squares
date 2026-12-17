#!/usr/bin/env python3
"""Run a folder's verify.py with a counter on its pair predicate `ratio`.

Written after both routes had decided and after verify.py had been read. It loads the
author's program as a module, wraps the one function that decides a pair, runs `main`
with its printing discarded, and prints how often a pair was decided. Run it the way
the author's program itself was run: from a fresh extraction, with `env -i`, `-I`,
`-B` and no network.

    python3 -I -B r1318_count_pairs.py verify.py
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys

spec = importlib.util.spec_from_file_location("author_verify", sys.argv[1])
assert spec is not None
assert spec.loader is not None
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
calls = [0]
original = module.ratio


def counted(*args: int) -> tuple[int, int]:
    calls[0] += 1
    return original(*args)


module.ratio = counted
with contextlib.redirect_stdout(io.StringIO()):
    module.main()
sys.stdout.write(f"{calls[0]}\n")
