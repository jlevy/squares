"""Damaged and synthetic tables that the 1424 packet's planter (r1424_plant.py) does not
write.

Written after the source was read. The loader of verify.c reads entries up to 2^36 at
the scale 2^32, where the older checkers stopped at 2^35, and its main() refuses every
side but 27; the planter's `large` and its header modes do not reach either test.

  large TABLE OUT         the first cell density set to 2^36 + 1
  side TABLE VALUE OUT    the header's side set to VALUE, the data left
  scale TABLE VALUE OUT   the header's scale set to VALUE, the data left
  lattice SIDE MESH OUT   a synthetic table, no line mass: cell density 2 where both cell
                          indices are odd and 0 elsewhere. Across a grid line the density
                          jumps by 2 in every other row of cells and by nothing in the
                          rows between, so a jump looked up in the wrong row is wrong by
                          the whole of it. Mass K^2 / 2.

Each mode prints the SHA-256 of what it wrote. Usage: r1512_plant.py MODE ...
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    mode = argv[1]
    if mode == "lattice":
        side, mesh, out = int(argv[2]), int(argv[3]), Path(argv[4])
        half = side * mesh // 2
        rows = [
            " ".join(str(2**33 if i % 2 and j % 2 else 0) for j in range(half))
            for i in range(half)
        ]
        rows.extend(" ".join("0" for _ in range(half)) for _ in range(side // 2))
        text = "\n".join([f"FINITE {side} {mesh} {2**32}", *rows, ""]).encode("ascii")
        out.write_bytes(text)
        sys.stdout.write(f"{out.name} sha256 {hashlib.sha256(text).hexdigest()}\n")
        return 0
    table = Path(argv[2])
    lines = table.read_text(encoding="ascii").split("\n")
    head = lines[0].split()
    if mode == "large":
        out = Path(argv[3])
        first = lines[1].split(" ")
        first[0] = str(2**36 + 1)
        lines[1] = " ".join(first)
    elif mode in {"side", "scale"}:
        out = Path(argv[4])
        head[1 if mode == "side" else 3] = argv[3]
        lines[0] = " ".join(head)
    else:
        raise ValueError(mode)
    data = "\n".join(lines).encode("ascii")
    out.write_bytes(data)
    sys.stdout.write(f"{out.name} sha256 {hashlib.sha256(data).hexdigest()}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
