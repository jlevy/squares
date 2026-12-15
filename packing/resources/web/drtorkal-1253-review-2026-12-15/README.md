# Review Packet: Issue #1253, DrTorkal’s Candidate Proof of s(17) = L and Closed Six-Ball of Optima

The retained clean-room programs, receipts, and freeze records of the blind Stage 4
review lane `r1253`, run on 2026-12-15 for
[the review](../../../../docs/project/reviews/review-2026-12-15-drtorkal-1253-s17-six-ball.md)
of issue [#1253](https://github.com/jlevy/squares/issues/1253). The subject is
`DrTorkal-s17-submission.zip` (SHA-256
`03638301510bde0e510347405dfdab6f906c418787c36148c692ef9496280314`) and its embedded Git
bundle pinned at commit `a4f58d0e69674085e8bf45e6e01d1c2432b54863`. Because the
submission specifies no licence (`START-HERE.md:9`, `CREDITS.md:58`), zero third-party
source or certificate files from the archive are retained here.

## Order of Work

Each freeze is a separate commit on `claude/intake-2026-12-15-review-1253`; verify all
digests from this directory with `shasum -a 256 -c frozen/*-digests.txt`.

| Step | When (UTC) | Commit | Record |
| --- | --- | --- | --- |
| Plan, controls, and issue #1253 snapshot frozen before downloading ZIP | 10:23:42 | `3b0573b2ce` | `frozen/plan-frozen-digests.txt` |
| Clean-room Galois/geometry checkers and `K01`–`K12` selftest frozen before downloading ZIP | 10:31:41 | `d79fd73b79` | `frozen/checker-frozen-digests.txt` |
| Archive verified, clean-room audit + FLINT cross-check + isolated replay run, findings frozen | 10:55:14 | `2caa58239c` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |
| Review document written, mapped in `document-map.yaml` and `SYNOPSIS.md` | 2026-12-15 | Commit 4 | review document |

## Programs

All run under CPython 3.14.7 with `-I` (standard library only, exact
`fractions.Fraction` and `math.isqrt`), importing nothing from DrTorkal’s submission or
from `sqpack`.

| Program | Decides | Usage |
| --- | --- | --- |
| `programs/cleanroom_galois_s18.py` | Irreducibility, Sturm root isolation, H-255 resultant identity, and $\operatorname{Gal} = S_{18}$ for Bidwell’s degree-18 polynomial (Claim G) | `cleanroom_galois_s18.py --out OUT.json` |
| `programs/cleanroom_geometry.py` | Outward-rounded rational intervals `Iv`, exact rational/interval/number-field SAT verifiers, exact strip-sweep cover verifier, and capacity-1 checker | library module |
| `programs/cleanroom_selftest.py` | Pre-registered synthetic positive and negative controls `K01`–`K12` | `cleanroom_selftest.py --out OUT.json` |
| `programs/cleanroom_audit_1253.py` | Independent audit of Claim G match, exact NF upper witness & 16 motions (+ tamper controls), 5 rivals, 23-cell cover & capacities, 8,206-mask orbit census, 512-bin Hessian, 125 axes, 5 $\eta$ margins, witness containment, and corner-lift max | `cleanroom_audit_1253.py SOURCE_DIR --out OUT.json` |
| `programs/cleanroom_extra_checks.py` | Independent check of Claim C’s 164 strict inequalities & 102 open-unit-disk covering rectangles, plus exact-rational polygon re-implementation of `six.cpp` omitted-0 | `cleanroom_extra_checks.py SOURCE_DIR --out OUT.json` |

## Receipts

| File | Produced by | Summary |
| --- | --- | --- |
| `frozen/selftest-receipt.json` | `cleanroom_selftest.py` | `12/12` controls passed before ZIP download |
| `out/receipt-galois-s18.json` | `cleanroom_galois_s18.py` | `CERTIFIED_S18_AND_IDENTITY` ($p = 7, 37, 109$) |
| `out/receipt-flint-galois.txt` | `python-flint 0.9.0` | `S(Y)` and `P(X)` irreducible in $\mathbb{Z}[x]$; mod 7, 37, 109 factor degrees confirmed |
| `out/receipt-cleanroom-audit.json` | `cleanroom_audit_1253.py` | Every check passed (upper witness, 16 motions, 5 rivals, 23-cell cover, 8,206 orbits, Hessian, 125 axes, 5 $\eta$, witness containment, max lift) |
| `out/receipt-cleanroom-extra.json` | `cleanroom_extra_checks.py` | 164 strict gaps (`min = 0.039469`), 102 disk rects, `six` omitted-0 excluded in 3 nodes |
| `out/replay-full.log` | isolated `verify.py` + `check_files.py` | `Full finite replay passed.` in 185.2 s wall (75.0 s user CPU); 58/58 `SHA256SUMS` pass |

## W1 Addendum: Clean-Room C++17 Polygon-Kernel Re-Implementation (2026-12-15)

Added on branch `claude/intake-2026-12-15-val-1253-w1` to close Finding **F1 / W1**
without modifying any frozen file (`shasum -a 256 -c frozen/*-digests.txt` remains
`15/15 OK`).

### W1 Programs

| Program | Decides | Build / Usage |
| --- | --- | --- |
| `programs/w1_kernel.hpp` | Clean-room C++17 `__int128` polygon convex hull, outward unit-box union-of-halfplanes clipping, exact rational $K(\alpha_e, \beta)$ & $\tan^2(\Delta/2)$ arc-loss bounds, adaptive and uniform-grid propagation engines | Header included by `w1_verify.cpp` |
| `programs/w1_verify.cpp` | Independent 5-stage C++17 verifier (`six`, `uniform` 8,206 masks, `adaptive`, `capture`, `reduce` 17/16/wide), 6 C++ negative controls (`NC1`–`NC5`), and `ubsan-smoke` mode | `clang++ -std=c++17 -O3 -Wall -Wextra -pthread programs/w1_verify.cpp -o w1_verify && ./w1_verify --stage all --out-dir out --threads 8` |
| `programs/w1_verify_boxes.py` | Clean-room Python 3.14.7 (`-I`, stdlib + `cleanroom_geometry` / `cleanroom_galois_s18`) bridge, stack-offset, 125-axis, 5-$\eta$, `D <= 12744`, `G` derivative, exact NF witness containment (position & angle), subset comparison, and 5 tamper controls (`TC1`–`TC5`) | `python3 -I programs/w1_verify_boxes.py SOURCE_DIR out --receipt out/w1_bridge_receipt.json` |

### W1 Receipts

| File | Produced by | Summary |
| --- | --- | --- |
| `out/w1_ubsan_smoke.log` | `w1_verify` (`-fsanitize=undefined,address`) | All 5 stages tested under UBSan/ASan in 36.05 s wall (31.43 s user CPU); zero findings |
| `out/w1_cpp_run.log` | `w1_verify --stage all --threads 8` (`-O3`) | All 5 stages + `NC1`–`NC5` passed in 79.87 s wall (176.57 s user CPU) |
| `out/w1_cpp_receipt.json` | `w1_verify --stage all --threads 8` | Machine-readable verdicts: `six` (85 nodes), `uniform` (8,199/8,206 excluded), `adaptive` (6/6 non-Bidwell excluded, 510 nodes), `capture` (`16` empty + `1` captured, `max_err = 0.12586`), `reduce` (`17`, `16`, `wide` unique surviving branch) |
| `out/w1_boxes17.txt` | `w1_verify` (`reduce 17`) | Independently generated 17-square boxes at `4.6756` (`max_err = 0.11513`, strict subset of `regions/boxes17.txt`) |
| `out/w1_boxes16.txt` | `w1_verify` (`reduce 16`) | Independently generated 16-square boxes at `4.6756` (`max_err = 0.10000`, strict subset of `regions/boxes16.txt`) |
| `out/w1_boxeswide.txt` | `w1_verify` (`reduce wide`) | Independently generated 17-square boxes at `4.676` (`max_err = 0.12020`, `D_hi = 12664 <= 12744`, strict subset of `regions/boxeswide.txt`) |
| `out/w1_boxes_nc5_4690.txt` | `w1_verify` (`NC5` at `4.690`) | Negative control boxes at enlarged side `4.690` (all 8 branches survive; rejected by bridge) |
| `out/w1_bridge_receipt.json` | `w1_verify_boxes.py` | All 3 W1 region tables pass 125 axes, 4 stack offsets, 5 transverse/$\eta$ margins, `D <= 12744`, $\partial_g J_L > 0.34$, exact Bidwell NF position & angle containment, pairwise disjointness; `5/5` tamper controls refused |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
