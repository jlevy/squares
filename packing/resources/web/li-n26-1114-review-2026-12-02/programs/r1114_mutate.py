"""Controls K6 and K7: mutations of an accepted certificate (issue 1114).

Written by review lane r1114 before any program of the source was opened; standard
library only.

Usage:
  python -I r1114_mutate.py CERT OUTDIR --unowned a,b,c,d

Writes OUTDIR/<id>.cert for each mutation and OUTDIR/manifest.json. A mutation marked
`forced` must be refused by any sound checker run with the true board and unowned set;
one marked `probe` has no forced outcome, and the requirement is that this lane's checker
and the source's agree on it.

  K6a_final_leaf_deleted       forced   the last line of the proof removed
  K6b_second_child_deleted     forced   the second child of the first split removed
                                        (only if the proof has a split)
  K6c_rho_half                 forced   RHO 1/2
  K6d_mark_moved               forced   the first mark's x raised by 1/1000 (the header no
                                        longer equals the board; a checker that does not
                                        compare the header may accept, and the driver
                                        must then refuse)
  K6e_reason2_unowned          forced   the first reason-2 cut names the first unowned mark
  K7_r<r>_C_minus_<d>          probe    the first cut with reason r in 0, 1, 2, 4 whose
                                        line has C lowered by d in 1, 1024, 102400 (the
                                        removed piece grows)
  K7_r4_partner_changed        probe    the first reason-4 cut names the next tile
"""

from __future__ import annotations

import gzip
import json
import sys
from fractions import Fraction as F
from pathlib import Path


def main() -> int:
    src, outdir = Path(sys.argv[1]), Path(sys.argv[2])
    assert sys.argv[3] == "--unowned"
    unowned = sorted(int(t) for t in sys.argv[4].split(","))
    raw = src.read_bytes()
    if src.name.endswith(".gz"):
        raw = gzip.decompress(raw)
    lines = raw.decode("ascii").replace("\r\n", "\n").split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    ip = lines.index("PROOF")
    head, proof = lines[:ip + 1], lines[ip + 1:]
    outdir.mkdir(parents=True, exist_ok=True)
    manifest = []

    def emit(name: str, kind: str, what: str, h: list[str], p: list[str]) -> None:
        (outdir / f"{name}.cert").write_text("\n".join(h + p) + "\n", encoding="ascii", newline="\n")
        manifest.append({"id": name, "kind": kind, "what": what})

    ntiles = int(next(ln for ln in head if ln.startswith("TILES")).split()[1])

    assert proof[-1].split()[0] in ("E", "H", "M")
    emit("K6a_final_leaf_deleted", "forced", "last proof line removed", head, proof[:-1])

    first_split = next((k for k, ln in enumerate(proof) if ln.startswith("S ")), None)
    if first_split is not None:
        # the first child closes when the count of open subtrees returns to zero
        open_ = 1
        k = first_split + 1
        while open_ > 0:
            op = proof[k].split()[0]
            if op == "S":
                open_ += 1
            elif op in ("E", "H", "M"):
                open_ -= 1
            k += 1
        end_first = k
        open_ = 1
        while open_ > 0:
            op = proof[k].split()[0]
            if op == "S":
                open_ += 1
            elif op in ("E", "H", "M"):
                open_ -= 1
            k += 1
        emit("K6b_second_child_deleted", "forced",
             f"proof lines {end_first + 1} to {k} (second child of the split at line {first_split + 1}) removed",
             head, proof[:end_first] + proof[k:])

    h2 = [("RHO 1/2" if ln.startswith("RHO ") else ln) for ln in head]
    emit("K6c_rho_half", "forced", "RHO 1/2", h2, proof)

    im = next(k for k, ln in enumerate(head) if ln.startswith("MARKS "))
    x, y = head[im + 1].split()
    xn = F(x) + F(1, 1000)
    h3 = list(head)
    h3[im + 1] = f"{xn.numerator}/{xn.denominator} {y}"
    emit("K6d_mark_moved", "forced", "first mark's x raised by 1/1000", h3, proof)

    def first_cut(reason: int):
        for k, ln in enumerate(proof):
            t = ln.split()
            if t[0] == "C" and int(t[6]) == reason:
                return k, t
        return None

    fc = first_cut(2)
    if fc is not None:
        k, t = fc
        t2 = list(t)
        t2[7] = str(unowned[0])
        p = list(proof)
        p[k] = " ".join(t2)
        emit("K6e_reason2_unowned", "forced", f"proof line {k + 1}: mark {t[7]} replaced by unowned mark {unowned[0]}",
             head, p)

    for r in (0, 1, 2, 4):
        fc = first_cut(r)
        if fc is None:
            continue
        k, t = fc
        for d in (1, 1024, 102400):
            t2 = list(t)
            t2[5] = str(int(t[5]) - d)
            p = list(proof)
            p[k] = " ".join(t2)
            emit(f"K7_r{r}_C_minus_{d}", "probe", f"proof line {k + 1}: C {t[5]} lowered by {d}", head, p)
    fc = first_cut(4)
    if fc is not None:
        k, t = fc
        i, j = int(t[1]), int(t[7])
        nj = (j + 1) % ntiles
        if nj == i:
            nj = (nj + 1) % ntiles
        t2 = list(t)
        t2[7] = str(nj)
        p = list(proof)
        p[k] = " ".join(t2)
        emit("K7_r4_partner_changed", "probe", f"proof line {k + 1}: partner tile {j} replaced by {nj}", head, p)

    (outdir / "manifest.json").write_text(json.dumps(
        {"source": src.name, "unowned": unowned, "mutations": manifest}, indent=1) + "\n")
    sys.stdout.write(f"wrote {len(manifest)} mutations to {outdir}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
