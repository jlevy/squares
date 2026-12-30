"""Mutated copies of verify.c of issue 1512, each with one planted error.

Written after the source and its four notes were read. Usage: r1512_mutate.py SRC OUT
DIFFS, where SRC is the unchanged verify.c. It writes OUT/M01/verify.c ... and
DIFFS/mutation-NN.diff. Every replacement must match the stated number of times, so a
mutation cannot silently apply nowhere.

The code that is new against the checker audited in the review of issue 1405:

  M01  crossings: the global width of a crossing cut to a quarter
  M02  crossings: the local width without the half-width of the box
  M03  crossings: the local width without the angular motion
  M04  crossings: the jump looked up in the one cell of the reference crossing only
  M05  crossings: the jump looked up one grid line too low
  M06  crossings, eight lanes: the signed reduction four times too strong
  M07  crossings, eight lanes: the signed reduction applied to the opposite sign
  M08  sharp: the slow coordinate's changes dropped
  M09  sharp: the fast coordinate's changes dropped
  M10  sharp: the angular charge W dropped
  M11  prepare: the angular crossing charge W dropped from the variation in the tilt
  M12  prepare: the smooth motion term dropped from all three variations
  M13  the subtraction SLACK set to 0
  M14  crossings: the charge J halved
  M15  crossings: the second coordinate's lookup without the position radius
  M16  first-order bound: the cotangent remainder without its curvature terms
  M17  first-order bound: the tangent remainder without its curvature term
  M18  pairmin: the new lower limit of the switch point removed
  M21  crossings: the grid lines beyond the rounded ends of an edge left out
  M26  crossings, eight lanes: the eighth lane never read
  M27  the padded jump tables holding the unpadded jumps
  M29  edge: `crossings` used on the first interval of u wherever its step exists,
       outside the range its note states (slope at least 1/8 and twice the radius)

Carried over from the mutation sets of the reviews of issues 1405 and 1424, for the
code this checker shares with theirs:

  M19  the remainder of a line end dropped (1424's M11, 1405's M2)
  M20  the density-change term of a line end dropped (1424's M12)
  M22  the angle radius of a box halved
  M23  the row primitive taken at the start of a piece of an edge, not at its middle
  M24  paired bound: the lines of half the square's width only
  M25  paired bound: the upper end's rising branch raised and its falling branch delayed
  M28  the gradient in the tilt without its moment term
"""

from __future__ import annotations

import difflib
import sys
from pathlib import Path

Edit = tuple[str, str, int]

COTREM = (
    "#define COTREM(DD, EX) (12 * th2 + (EX) + to64(shup((i128)shup((i128)A * A, 30) "
    "* sat(cdiv((i128)(DD) << 60, sig)), 30)) + mix + grad)"
)
TANREM = (
    "#define TANREM(NUM, DD) (to64(shup((i128)th2 * ((to64(NUM) << 20) + "
    "to64(shup((DD), F - 22))), 21) + mixt + grad))"
)
HI_LINE = (
    "i64 a = max64(w + {up} * p->u0, p->Y0 + p->S0), o = w - (p->Y0 + p->SC0 - {down} * p->u1),"
)
SHARP_GUARD = (
    "if(!ux || !uy || (first_tilt && (min64(abs64(dx),abs64(dy)) < ONE/8 || "
    "min64(abs64(dx),abs64(dy)) < 2*max64(rx,ry)))){"
)

MUTATIONS: list[tuple[str, list[Edit]]] = [
    ("M01", [("av=(av+3)>>2; if(av>L)av=L;", "av=(av+3)>>4; if(av>L)av=L;", 1)]),
    (
        "M02",
        [
            (
                "unsigned base=(unsigned)(((i128)(rx-mv+32)*step1)>>(F+T+1-22))+1;",
                "unsigned base=1;",
                1,
            )
        ],
    ),
    (
        "M03",
        [
            (
                "unsigned rise=(unsigned)(((i128)mv*step1)>>(F+T+1-26))+1;",
                "unsigned rise=0;",
                1,
            )
        ],
    ),
    (
        "M04",
        [
            (
                "int z=(fr>dz&&fr<L-dz&&dz<L)?0:1;\n   if(dz>L)z=33-__builtin_clz((dz-1)>>22);",
                "int z=0;",
                1,
            ),
            (
                "z=_mm512_maskz_mov_epi64(_mm512_cmple_epi64_mask(MINV(fr,VS(VQ(L),fr)),dz),z);",
                "z=VQ(0);",
                1,
            ),
        ],
    ),
    (
        "M05",
        [
            ("i64 jmp=jump[z][k*n+j];", "i64 jmp=jump[z][(k-1)*n+j];", 1),
            ("V off=VM(VQ(n),VA(VQ(lo),lane));", "V off=VM(VQ(n),VA(VQ(lo-1),lane));", 1),
        ],
    ),
    (
        "M06",
        [
            (
                "if(a0<a1)cap=(unsigned)((a0*L+a1-1)/a1);",
                "if(a0<4*a1)cap=(unsigned)((a0*L+a1-1)/(4*a1));",
                1,
            )
        ],
    ),
    ("M07", [(" int up=(dg<0);", " int up=(dg>0);", 1)]),
    (
        "M08",
        [
            ("      if(left<=r+8){", "      if(0){", 1),
            ("      if(right<=r+8){", "      if(0){", 1),
        ],
    ),
    (
        "M09",
        [
            ("      if(min64(u0,u1)<=u+8){", "      if(0){", 1),
            ("      if(max64(u0,u1)>=ONE-u-8){", "      if(0){", 1),
        ],
    ),
    ("M10", [("      J+=jj; W+=jj*coef;", "      J+=jj;", 1)]),
    (
        "M11",
        [
            (
                "k->V[2] = shup(e[0].W+e[1].W+e[2].W+e[3].W,T-E-12)+shup(",
                "k->V[2] = shup(",
                1,
            )
        ],
    ),
    ("M12", [("i128 mov=(i128)(mv-8)*ib;", "i128 mov=0;", 1)]),
    ("M13", [("#define SLACK ((i64)1 << 20)", "#define SLACK ((i64)0)", 1)]),
    (
        "M14",
        [
            ("*J+=((i128)sum)<<(T-22);", "*J+=((i128)sum)<<(T-23);", 1),
            (
                "*J+=((i128)_mm512_reduce_add_epi64(sj))<<(32+T-24-22);",
                "*J+=((i128)_mm512_reduce_add_epi64(sj))<<(31+T-24-22);",
                1,
            ),
        ],
    ),
    ("M15", [("unsigned ryo=first?1:(unsigned)(ry>>(F-22))+2;", "unsigned ryo=1;", 1)]),
    (
        "M16",
        [
            (
                COTREM,
                "#define COTREM(DD, EX) (mix + grad)",
                1,
            )
        ],
    ),
    (
        "M17",
        [
            (
                TANREM,
                "#define TANREM(NUM, DD) (mixt + grad)",
                1,
            )
        ],
    ),
    ("M18", [("  ws = max64(ws, p->Y0 + p->C1 - 6 * p->u0);\n", "", 1)]),
    ("M19", [("*err += f + rm;", "*err += f;", 1)]),
    ("M20", [("*err += f + rm;", "*err += rm;", 1)]),
    (
        "M21",
        [
            (
                "int lo=(int)max64(1,(x-rx+ONE-1)>>F),hi=(int)min64(n-1,(x+dx+rx)>>F);",
                "int lo=(int)max64(1,(x+ONE-1)>>F),hi=(int)min64(n-1,(x+dx)>>F);",
                1,
            )
        ],
    ),
    (
        "M22",
        [
            (
                "k->ht = to64(cdiv((i128)hu << (62 + 1 + R - M), k->a0.W));",
                "k->ht = to64(cdiv((i128)hu << (62 + R - M), k->a0.W));",
                1,
            )
        ],
    ),
    ("M23", [("i64 rel = ((xt + xe) >> 1), pm", "i64 rel = xt, pm", 2)]),
    (
        "M24",
        [("wide = k->a1.S + k->a1.C + 8;", "wide = (k->a1.S + k->a1.C) / 2;", 1)],
    ),
    (
        "M25",
        [
            (
                HI_LINE.format(up=6, down=6),
                HI_LINE.format(up=12, down=3),
                1,
            )
        ],
    ),
    (
        "M26",
        [
            (
                "__mmask8 active=(__mmask8)((1u<<min64(8,hi+1-k))-1);",
                "__mmask8 active=(__mmask8)((1u<<min64(7,hi+1-k))-1);",
                1,
            )
        ],
    ),
    (
        "M27",
        [
            ("pairs[z*n*n+i]=(up<<32)|dn;", "pairs[z*n*n+i]=m;", 1),
            (
                "jump[z][i]=max64(p[j],max64(p[max64(0,j-d)],p[min64(n-1,j+d)]));",
                "jump[z][i]=p[j];",
                1,
            ),
        ],
    ),
    (
        "M28",
        [
            (
                "k->G[2] = (gt >> (F + 20 - E)) - (kk >> (20 - E));",
                "k->G[2] = (gt >> (F + 20 - E));",
                1,
            )
        ],
    ),
    (
        "M29",
        [
            (
                SHARP_GUARD,
                "if(!ux || !uy){",
                1,
            )
        ],
    ),
]


def main(argv: list[str]) -> int:
    src, out, diffs = Path(argv[1]), Path(argv[2]), Path(argv[3])
    original = src.read_text(encoding="utf-8")
    diffs.mkdir(parents=True, exist_ok=True)
    for name, edits in MUTATIONS:
        text = original
        for old, new, times in edits:
            if text.count(old) != times:
                raise ValueError(f"{name}: {old!r} occurs {text.count(old)} times")
            text = text.replace(old, new)
        folder = out / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "verify.c").write_text(text, encoding="utf-8")
        diff = difflib.unified_diff(
            original.splitlines(keepends=True),
            text.splitlines(keepends=True),
            "verify.c",
            f"verify.c ({name})",
            n=0,
        )
        (diffs / f"mutation-{name[1:]}.diff").write_text("".join(diff), encoding="utf-8")
        sys.stdout.write(f"{name} written\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
