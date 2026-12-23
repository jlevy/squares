#!/usr/bin/env python3
"""Split the source's `lean/Sq28/Global/Blocks.lean` into one module per block.

The source proves its covering lemma `tangent_cover : Covers 0 2048` in one module of 31
kernel decisions, which the producer's log prices at 3,078 seconds. This lane's limit is
30 minutes for one computation, so the module is replayed in 31 pieces. Each piece is a
block of the source, its statement and proof term copied byte for byte; only the words
`private theorem blockNN` become `theorem r1357_blockNN`, since a private name cannot be
imported. The last module carries the module name `Sq28.Global.Blocks` and the source's
own statement and proof term of `tangent_cover`, with the 31 names replaced, so every
module downstream of it is the source's file unchanged.

Usage: split_blocks.py SRC/lean/Sq28/Global/Blocks.lean OUT_DIR
Standard library only. It reads the source file as text and runs nothing.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys


def main() -> int:
    source = Path(sys.argv[1])
    out = Path(sys.argv[2])
    text = source.read_text(encoding="utf-8")
    head, rest = text.split("private theorem block00", 1)
    rest = "private theorem block00" + rest
    body, tail = rest.split("theorem tangent_cover", 1)
    blocks = re.findall(r"private theorem (block\d\d) : (Covers \d+ \d+) :=\n(  range_cover [^\n]*\n)", body)
    if len(blocks) != 31 or "".join(f"private theorem {n} : {s} :=\n{p}\n" for n, s, p in blocks) != body:
        raise SystemExit("the source module is not 31 one-line blocks")
    if head != "import Sq28.Global.Rack\n\nnamespace Sq28.Global\n\nset_option maxHeartbeats 15000000\nset_option maxRecDepth 16000\n\n":
        raise SystemExit("unexpected head")
    (out / "R1357Blocks").mkdir(parents=True)
    (out / "Sq28" / "Global").mkdir(parents=True)
    names = []
    for name, statement, proof in blocks:
        module = "B" + name[-2:]
        names.append(module)
        (out / "R1357Blocks" / f"{module}.lean").write_text(
            f"{head}theorem r1357_{name} : {statement} :=\n{proof}\nend Sq28.Global\n", encoding="utf-8"
        )
    final = "".join(f"import R1357Blocks.{m}\n" for m in names)
    final += "\nnamespace Sq28.Global\n\ntheorem tangent_cover" + re.sub(r"\bblock(\d\d)\b", r"r1357_block\1", tail)
    (out / "Sq28" / "Global" / "Blocks.lean").write_text(final, encoding="utf-8")
    print(json.dumps({
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "blocks": [{"module": f"R1357Blocks.{m}", "statement": s} for m, (_, s, _) in zip(names, blocks)],
        "assembled_sha256": hashlib.sha256(final.encode()).hexdigest(),
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
