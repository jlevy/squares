# Replay the five-unit theorem

Start with [the proof](PROOF.md). The main result completes the rows $21\le k\le31$ of the finite five-unit bound. The 17 new full-board measures support 19 previously uncovered counts. Two further measures for 578 and 843 replace earlier inequalities in the #1434 comparison. There are 22 individual improvements in this proof package after the border rule. These counts overlap.

## Quick audit

In this folder run the following with Python 3.10 or later. No Python packages or internet connection are required.

```sh
python -IB check.py
python -IB tests.py
```

The first command verifies hashes, exact masses, repeating identities, earlier comparisons and each of the 962 finite deductions. The second runs rejection tests and positive controls. Both skip continuous geometry.

## Replay the geometry

Install a 64-bit C++17 compiler with signed 128-bit integer support, such as a current GCC. On Windows use MinGW-w64 g++ on PATH. The double-click file `Replay-Windows.cmd` runs the audit and all new tables with two threads. The commands below use the same code. Use `py -3` in place of `python` when needed.

```sh
python -IB check.py --mode one --n 442 --threads 2
python -IB check.py --mode family --threads 4
python -IB check.py --mode all-new --threads 4 --trap
```

Pick the scope you need. The first is a small example. The family command rechecks the 17 new measures needed for the theorem. The third includes both additional measures. The optional GCC trap flags cover signed overflow and shifts. The optional `--plain` selects the slower area checker without translated-box grouping. A successful geometric run ends in `PASS geometry` with the requested scope. The 19 initial checks covered 6,132 angle and center-window roots. Allow time for subdivision. Existing transcripts never supply a pass to the program.

The historical route uses de Winter's #1461. For a fresh check of the 61 historical tables used in this ledger, run `python -IB check.py --mode historical --threads 4`. The option `--mode everything` combines the new and historical geometric checks. The other referenced theorems remain external premises in every mode. No Windows run is claimed.

## Checks by a second AI model

Claude Opus 5.6 (Anthropic) repeated the geometry of all 19 new tables on 29 December 2026 on one core with the integer traps. All 19 passed, and no table took more than 158 seconds (24 minutes in total). The number of positions checked per table is the same as in [logs](logs). Claude also rebuilt the list of 19 missing counts and the comparison with the 457 counts of #1434 with separate code. A separately written program, which clips a square to every cell, searched each table for unit squares with mass below 1. It tested about 100 million squares in total and found none. The lowest mass was 1 + 5.4 · 10⁻⁵, at 964. This search uses ordinary floating-point numbers. It supports the program and is not part of the proof. The historical tables and the cited theorems were not repeated.

## Data

* [family.csv](family.csv) gives a proof reference per nonsquare. The column `in_website_range` selects the requested $n\le1000$ subset. The remaining 23 entries close the last grid row.
* [family-files.csv](family-files.csv) identifies the 17 new tables used in that deduction.
* [prices.csv](prices.csv) gives full-board masses, insertion counts and exact slack. Integer fractions are authoritative.
* [improvements.csv](improvements.csv) compares 22 endpoints with the strongest earlier values identified, including pending ones. This file covers the area certificates of this folder only.
* [pending.csv](pending.csv) accounts for all 457 original counts in #1434. A blank new-result field means that this small package does not claim that individual count.
* [logs](logs) has one successful transcript per new file. Twelve record the fresh replay with integer traps. Seven record the original successful accelerated checks. The filenames in the original logs can differ. The hashes identify the exact same integer grids.

## Provenance

The geometry engines and original lower-bound tables come from [Joost de Winter's repository at 591f56d](https://github.com/JoostdeWinter/square-packing/tree/591f56ddbdb416f62257b5b25cbd105a5f668aa9). See [#1290](https://github.com/jlevy/squares/issues/1290) and [#1461](https://github.com/jlevy/squares/issues/1461). The [earlier area note](https://github.com/JoostdeWinter/square-packing/blob/591f56ddbdb416f62257b5b25cbd105a5f668aa9/lower_bounds_dec16/ref/SquarePacking.pdf) gives geometric background. The historical collection is the 62 periodic profiles distributed with [Karakuş's calculator](https://github.com/Hakkush-07/square-packing/tree/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8/verification/external/interpolation). Only 61 are required here. Earlier authors and licenses are preserved. The files in `engine` are unchanged copies from the folders [lower_bounds_dec16](../lower_bounds_dec16/) and [lower_bounds_dec26_walls](../lower_bounds_dec26_walls/). Some links in their notes lead to files that are only in those folders.

The individual comparison uses the [project intake](https://github.com/jlevy/squares/tree/dcbc2b22dbf85e4b328dc9200e44265d773f4a4b/packing/resources/web/karakus-1494-1446-intake-2026-12-29), the reported endpoints in the input CSVs, [#1434](https://github.com/jlevy/squares/issues/1434), [#1494](https://github.com/jlevy/squares/issues/1494) and later fixed-deficit submissions through [#1498](https://github.com/jlevy/squares/issues/1498). The website's [Finite Frontier](https://squaremath.org/frontier.html) explicitly flags omissions for larger n. The 29 December 2026 snapshot in `baseline/frontier.csv` is included for orientation. Displayed values above 324 can be truncated. The comparison uses the stronger numerical submissions and formulas. Formula square roots are enclosed from above to 30 places. No claim is made to have audited every prior proof or unpublished result.

Hakan Karakuş, Joost de Winter and the Squares Project contributors retain credit for the prior work. Project data are included under CC BY 4.0, with the original notices in `baseline` and `engine`. The exact geometric conclusions have been checked locally by computer. Independent project review remains pending.

