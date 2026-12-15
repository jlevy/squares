# Review Packet: Issue #1249, wand125’s $c^*(K) \le \lceil 25 K^{3/8} \rceil - 2$ Deficiency Upper Bound (Stage 4 Blind Review, 14 December 2026)

Plan, clean-room programs, and receipts of the blind Stage 4 review for
[`docs/project/reviews/review-2026-12-14-wand125-1249-deficiency-upper.md`](../../../../docs/project/reviews/review-2026-12-14-wand125-1249-deficiency-upper.md).

The subject is
[wand125/square-packing](https://github.com/wand125/square-packing/tree/b4ed315701592dab2b5013aa07f6d749369dcd5d/problems/square-deficiency)
at commit `b4ed315701592dab2b5013aa07f6d749369dcd5d` and release
[square-deficiency-v1](https://github.com/wand125/square-packing/releases/tag/square-deficiency-v1).
No file of the external repository or release archive is retained here; only digests,
this lane’s clean-room programs, and their receipts are kept.

## The Order of Work

Three freezes, each committed before the next stage ran.
Verify with `shasum -a 256 -c frozen/<file>` from this directory.

| Freeze | Commit | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `167bac7d` | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1249.json` | Every file of `wand125/square-packing@b4ed3157` and release `square-deficiency-v1` |
| `frozen/checker-frozen-digests.txt` | `c8d950ec` | `programs/r1249_bounds_and_compare.py`, `programs/r1249_sat_verifier.py`, `out/selftest-bounds-compare.json`, `out/selftest-sat.json` | Same; checkers had run on synthetic controls only |
| `frozen/findings-frozen-digests.txt` | `b4a91323` | `frozen/findings.txt`, `programs/r1249_clean_intervals.py`, `programs/r1249_clean_tail.py`, `programs/r1249_sat_geometry_probe.py`, `out/custody-pins-1249.json`, `out/clean-tail-1249.json`, `out/clean-intervals-1249.json`, `out/sat-split-end-probe.json` | Every `.py` and `.cpp` source file of `wand125/square-packing` (`verify.py`, `finite/check.py`, `finite/check.cpp`, `tail/check.py`, `tail/ranges.py`, `construct.py`, etc.) |

After the findings freeze (`b4a91323`), the lane audited `verify.py` and
`finite/check.cpp` and replayed both in isolated scratch space
(`out/source-replay.log`).

## Programs

| Program | Frozen before reading source code | What it does |
| --- | --- | --- |
| `programs/r1249_bounds_and_compare.py` | yes (Commit 2) | Exact integer $\lceil 25 K^{3/8} \rceil - 2$, grid check $2 \le K \le 32$ (+ max $K = 57$), boundary ceiling check including exact 8th powers, 50-digit Theorem 2 constant, exact integer comparisons against every row in `deficiency_upper_bounds`, interval coverage checker, controls `W-CTRL-5` and `W-CTRL-6` |
| `programs/r1249_sat_verifier.py` | yes (Commit 2) | Clean-room exact rational 4-axis SAT unit-square packing verifier with spatial hashing, plus positive tilted control and negative controls `W-CTRL-1` through `W-CTRL-4` |
| `programs/r1249_clean_intervals.py` | yes (Commit 3) | Clean-room exact `Fraction` verifier written from `PAPER.md` Sections 2–5 and `finite/README.md` deciding all 2,778 intervals ($33 \le K \le 2^{92}$), 4,039,288 intermediate blocks, transfer conditions, and 10 explicit Profile $-2$ SAT packings |
| `programs/r1249_clean_tail.py` | yes (Commit 3) | Clean-room exact `Fraction` and rational-interval (`FInt`) verifier written from `PAPER.md` Sections 6–10 and `tail/RANGES.md`, deciding all 5 Section 7 rows, all Section 8–9 rescaled inequalities, Equation (25), and Theorem 2’s exponent algebra |
| `programs/r1249_sat_geometry_probe.py` | yes (Commit 3) | Clean-room coordinate expander + SAT check for complete two-block split-end + rotated gap isometry + 5-trapezoid packings ($K = 140$, transferred $K = 132$, and `+1/20` gap-shift negative control) |

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest-bounds-compare.json` | Grid check ($2 \le K \le 32$, max $57$), exact 8th-power boundaries, Theorem 2 constant `21.649744958...`, ledger crossovers ($144{,}857$ vs Fang Thm A, $145{,}265$ vs Daniel), and controls `W-CTRL-5`, `W-CTRL-6` all pass |
| `selftest-sat.json` | Positive tilted control accepted; `W-CTRL-1..4` all refused |
| `custody-pins-1249.json` | Exact sizes and SHA-256 digests of all release assets and git files at `b4ed3157` |
| `clean-intervals-1249.json` | All 2,778 intervals covering $[33, 2^{92}]$, 4,039,288 blocks, $\sum C = 36{,}893{,}768{,}240{,}716$, worst `[13354663937, 13388218368]` ($C = 156{,}694$), and 10 explicit SAT packings all pass (`3,231.5 s` CPU) |
| `clean-tail-1249.json` | All 5 Section 7 rows, Section 8–9 rescaled intervals, total `6.94`, and Equation (25) `24.96139146 < 24.962` all pass |
| `sat-split-end-probe.json` | $K = 140$ ($19{,}260$ squares, 98,684 pairs) and transferred $K = 132$ ($17{,}084$ squares, 88,944 pairs, $C = 340$) accepted; `+1/20` gap-shift control refused |
| `source-replay.log` | After findings freeze: C++17/GMP `finite/check.cpp` (`23.03 s` CPU, `75.79 s` wall) and Python `verify.py` (`156.12 s` CPU, `394.05 s` wall) both pass completely (`PASS all`) |

These programs are archived review-packet checks retained under `epistemics.md` (“Every
Run’s Code Is Kept”) and are not registered in `verifiers.yaml`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
