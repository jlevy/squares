"""Mutated copies of the verifier of issue 1424, each with one planted error.

Written after the source was read. Usage: r1424_mutate.py SRC OUT DIFFS, where SRC holds
the unchanged cover.h and verify.c. It writes OUT/M01 ... OUT/M13, each with a changed
cover.h and the unchanged verify.c, and DIFFS/mutation-NN.diff. Every replacement must
match the stated number of times, so a mutation cannot silently apply nowhere.

  M01  the crossing charges J and A of an edge set to 0
  M02  the charge per grid line cut to a quarter (half the time radius becomes an eighth)
  M03  the half-diagonal jump dropped from the jump tables
  M04  the radius test against the old cell (ONE) instead of the table's cell (STEP)
  M05  the knots of pairmin on the old mesh (multiples of ONE) instead of the table's
  M06  the subtraction SLACK set to 0
  M07  the remainder and the density-change term of a line end dropped (first-order bound)
  M08  the walk over neighbouring line pieces in addend in steps of ONE instead of STEP
  M09  the time padding TIME_PAD set to 0
  M10  the crossing step of an edge computed for the old cell (ONE) instead of STEP
  M11  the remainder of a line end alone dropped (the term the review of issue 1405 could
       not see dropped, its M2)
  M12  the density-change term of a line end alone dropped
  M13  the angular crossing charge A alone dropped from the variation in the tilt
"""

from __future__ import annotations

import difflib
import sys
from pathlib import Path

MUTATIONS: list[tuple[str, list[tuple[str, str, int]]]] = [
    (
        "M01",
        [
            ("  e->J=(i128)jx.total*cx+(i128)jy.total*cy;", "  e->J=0;", 1),
            ("  e->A=shup((i128)jx.sumA*cx+(i128)jy.sumA*cy,8);", "  e->A=0;", 1),
        ],
    ),
    (
        "M02",
        [
            (
                "i64 cx=min64(TON,(rhx+1)>>1),cy=min64(TON,(rhy+1)>>1);",
                "i64 cx=min64(TON,(rhx+1)>>3),cy=min64(TON,(rhy+1)>>3);",
                1,
            )
        ],
    ),
    ("M03", [("x=max64(x,(abs64(g[id]-g[p0*n+p1])+1)/2);", "x=max64(x,0);", 1)]),
    (
        "M04",
        [
            (
                "if (k->rx >= STEP || k->ry >= STEP) return 0;",
                "if (k->rx >= ONE || k->ry >= ONE) return 0;",
                1,
            )
        ],
    ),
    (
        "M05",
        [
            (
                "for (i64 k = lo >> FC; (k << FC) <= hi; k++) TRY(k << FC);",
                "for (i64 k = lo >> F; (k << F) <= hi; k++) TRY(k << F);",
                1,
            ),
            (
                "for (i64 k = (lo + 3 * p->u0) >> FC; (k << FC) - 3 * p->u0 <= hi; k++) "
                "TRY((k << FC) - 3 * p->u0);",
                "for (i64 k = (lo + 3 * p->u0) >> F; (k << F) - 3 * p->u0 <= hi; k++) "
                "TRY((k << F) - 3 * p->u0);",
                1,
            ),
        ],
    ),
    (
        "M06",
        [
            (
                "#define SLACK ((i64)(ALTERNATE ? 8192 : 512) << E)",
                "#define SLACK ((i64)0)",
                1,
            )
        ],
    ),
    ("M07", [("*err += f + rm;", "*err += 0;", 1)]),
    (
        "M08",
        [
            (
                "for (; p < r; p += STEP, c++) { i64 d = sg > 0 ? D - LT(l->I, c) : LT(l->I, c) - D; "
                "if (d > 0) up += (i128)d * min64(STEP, r - p); }",
                "for (; p < r; p += ONE, c++) { i64 d = sg > 0 ? D - LT(l->I, c) : LT(l->I, c) - D; "
                "if (d > 0) up += (i128)d * min64(ONE, r - p); }",
                1,
            ),
            (
                "for (; p < r; p += STEP, c--) { i64 d = sg > 0 ? LT(l->I, c) - D : D - LT(l->I, c); "
                "if (d > 0) dn += (i128)d * min64(STEP, r - p); }",
                "for (; p < r; p += ONE, c--) { i64 d = sg > 0 ? LT(l->I, c) - D : D - LT(l->I, c); "
                "if (d > 0) dn += (i128)d * min64(ONE, r - p); }",
                1,
            ),
        ],
    ),
    ("M09", [("TIME_PAD = 64 * SUBCELLS,", "TIME_PAD = 0,", 1)]),
    (
        "M10",
        [
            (
                "i64 stS = sat(((i128)STEP << T) / S), stC = sat(((i128)STEP << T) / C);",
                "i64 stS = sat(((i128)ONE << T) / S), stC = sat(((i128)ONE << T) / C);",
                1,
            )
        ],
    ),
    ("M11", [("*err += f + rm;", "*err += f;", 1)]),
    ("M12", [("*err += f + rm;", "*err += rm;", 1)]),
    ("M13", [("  for(int z=0;z<4;z++)qa+=shup(e[z].A,T-20);\n", "", 1)]),
]


def main(argv: list[str]) -> int:
    src, out, diffs = Path(argv[1]), Path(argv[2]), Path(argv[3])
    original = (src / "cover.h").read_text(encoding="utf-8")
    driver = (src / "verify.c").read_bytes()
    diffs.mkdir(parents=True, exist_ok=True)
    for name, edits in MUTATIONS:
        text = original
        for old, new, times in edits:
            if text.count(old) != times:
                raise ValueError(f"{name}: {old!r} occurs {text.count(old)} times")
            text = text.replace(old, new)
        folder = out / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "cover.h").write_text(text, encoding="utf-8")
        (folder / "verify.c").write_bytes(driver)
        diff = difflib.unified_diff(
            original.splitlines(keepends=True),
            text.splitlines(keepends=True),
            "cover.h",
            f"cover.h ({name})",
            n=0,
        )
        number = name[1:]
        (diffs / f"mutation-{number}.diff").write_text("".join(diff), encoding="utf-8")
        sys.stdout.write(f"{name} written\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
