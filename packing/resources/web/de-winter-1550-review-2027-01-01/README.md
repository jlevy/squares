# Issue #1550, Fifteen Lower Bounds Between 37 and 86 by Selector Tables on Boards of Side $N/1024$ (Stage 4 Review, 1 January 2027)

Programs, receipts, digests and the acquisition record of the stage 4 review
[`docs/project/reviews/review-2027-01-01-de-winter-1550-fifteen-lower-bounds.md`](../../../../docs/project/reviews/review-2027-01-01-de-winter-1550-fifteen-lower-bounds.md).

Subject: issue [#1550](https://github.com/jlevy/squares/issues/1550) by `JoostdeWinter`
(credit name Joost de Winter), which reports $s(n) \ge N/1024$ at 15 counts, each with a
table of weights on directional selectors and a tree of boxes, and one checking program,
all in the folder `lower_bounds_jan01` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa`, MIT.

**The source was cloned, read and run, and its tables, trees and programs are not
retained here.** The licence at the pin allows keeping them.
They are 1.4 MB of tables and 12.9 MB of trees; this packet records each by digest and
leaves retention to the owner.
One receipt quotes the author’s code: `out/verify-diff.txt`, the 150-line diff of his
two programs. [The Licence of the Quoted Lines](#the-licence-of-the-quoted-lines) has
the notice that goes with it.

**What is new here** is three programs that check the step the author changed without
using his code (`r1550_startcover.py`, `r1550_step6.py`, and `r1550_driver.cpp` to print
what his program builds), and `r1550_cover.cpp`, the coverage checker of
[the packet for #1537](../goregaokar-1537-review-2026-12-31/README.md) with one rule of
its search changed.

## The Material

| Object | Identity |
| --- | --- |
| Commit | `1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa`, tree `3ff79d1d0042db267cbff388c4a1dc8c5178ea5a`, 2027-01-01T23:23:55+01:00, the 157th commit; 9,661 files; the head when cloned on 2027-01-01 and when fetched again on 2027-01-02 |
| Folder | `lower_bounds_jan01/`, tree `ca54ad142b1ab607fc5a2b8624ade043e7fb8da2`, 37 files; `tables/` tree `746b1258807ef50b780e3ed03a1f45eccbc033cf` |
| Program | `lower_bounds_jan01/verify.cpp`, 25,137 bytes, 371 lines, SHA-256 `1ade434ee7094eeb356c2d1767275f51382337f1a29ed5cd6c1c4eacb8851b03` |
| The program it was made from | `s58_proof/verify.cpp`, 360 lines, SHA-256 `e35ae52f2bd22bb95aab02b8be57f9b313d037b364e8d4fe10a65e81399eba18`, the file retained in `../de-winter-s58-s93-s217-selectors-2026-12-28/square-packing/s58_proof/` |
| Proof text | `s58_proof/PROOF.md`, SHA-256 `cf87cddd8e35e647447e760449e8e1d94f9109a451e0f7816ae9191cf9aed515`, the file retained in that packet |
| Licence | `LICENSE` and `lower_bounds_jan01/LICENSE`, one blob, SHA-256 `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`: MIT, “Copyright (c) 2026 Joost de Winter” |
| The 15 tables and trees | listed with size and SHA-256 in `acquisition/identity.txt` and `acquisition/claim-files.sha256`; `sha256sum -c SHA256SUMS` in the folder gives 36 of 36 `OK` |
| The author’s program built here | `g++` 13.3.0: SHA-256 `5f5ea6a1f8999af2dfbfb6603cc9132608b8fb579a5f1e6f2a52ddcd401ac9c6`; `clang++` 18.1.3: `87fbc61fe9002686d2303cf2ddc2cd3d78ce636eb5a6cdfc3d32f4074cf9ba54`; not retained |
| This lane’s checker | `programs/r1550_cover.cpp`, SHA-256 `238e80eae92d16d88d37328c766e978ec61968058b63e7460ccc0b3017d2937e`; the binary built here with `g++` 13.3.0, SHA-256 `a440943a5432c3d44936110b12cc9301fdf7b050299a65c254fe6ad30e6b708a`, not retained |

## Acquisition

- `acquisition/issue-1550.json`: the issue as read through the REST API on 2027-01-02
  (number, title, state, author, times, labels, comment count and body).
- `acquisition/identity.txt`: the output of `programs/r1550_identity.sh` on the clone:
  the pin, its trees, what the commit adds, and the size and SHA-256 of each of the 37
  files of the folder.
- `acquisition/claim-files.sha256`: those digests in the form `sha256sum -c` reads, with
  the retained program, the proof text and the licence.

The clone was made with `--no-checkout` and only read by `git`; the folders were
extracted at the pin with `git archive` into a directory holding nothing else
(`programs/r1550_fetch.sh`). Every file was read before anything was built. The
author’s code ran only inside `unshare -n env -i`; Python that reads his files ran with
`-I`.

## Programs

| Program | What it does |
| --- | --- |
| `r1550_fetch.sh`, `r1550_identity.sh` | obtain the source and record its identity |
| `r1550_build.sh` | every build: the author’s program with two compilers, the driver, the coverage checker with two compilers |
| `r1550_replay.sh` | the author’s program on the 15 tables, two threads, offline, empty environment |
| `r1550_author_tests.sh` | the author’s two tests, as his README describes them |
| `r1550_mass.py` | own reader of a table; the mass, $n\theta - M$ and the shape, in exact rationals |
| `r1550_record.py` | the 15 claims against the case records on `main`, in exact rationals |
| `r1550_convert.py` | a table in the format of `r1537_cover`; the threshold is written as the least fraction at or above the stated one with a denominator below $2^{20}$ |
| `r1550_claim.py` | what one tile claims, from the definition, exactly or in binary64: `r1537_claim.py`, unchanged |
| `r1550_selftest.py` | `r1550_claim.py` against the evaluator in the author’s `tests/random_tiles.py`, and exact against binary64 |
| `r1550_scan.py`, `r1550_scan_all.sh` | a search for a tile below the threshold: `r1537_scan.py` with its names changed |
| `r1550_driver.cpp` | includes the author’s `verify.cpp` with its `main` renamed and calls his functions unchanged: `dump` prints his charts and starting boxes, `widths` replays a tree and measures its boxes, `at` and `search` run his bound with no tree |
| `r1550_startcover.py` | decides in exact rationals whether the dumped starting boxes cover every position and slope; shares no code with `verify.cpp` |
| `r1550_step6.py` | decides in exact rationals whether every line the author’s Step 6 takes to meet the tile does meet it, on the dumped charts |
| `r1550_cover.cpp`, `r1550_cover_run.sh`, `r1550_cover_all.sh` | the second coverage checker and its runs |
| `r1550_mutate.py`, `r1550_controls.py`, `r1550_controls_all.sh`, `r1550_controls_table.py` | the altered tables, the four programs run on each, and the table of results |
| `r1550_nextside.py` | each table with its side raised by $1/1024$ and by $4/1024$: a search for a tile below the threshold |
| `r1550_base_overflow.sh` | finding F5 on the program `main` retains |
| `r1550_tables.py` | the per-count tables of the review, made from the receipts |

## The Second Checker

`r1550_cover.cpp` is `r1537_cover.cpp` with four differences, each marked `r1550` in the
source and all of them in `out/cover-diff.txt`:

- on a box whose range of slope does not reach 0, rule 1 of the choice of the axis to
  halve is open only to an axis at most 1,024 times thinner than the widest;
- the option `--aspect` sets that 1,024;
- the program prints its own name;
- a header says so.

The bound for a box, the reader, the mass check, the root boxes and the rounding are
the lines of `r1537_cover.cpp`.
[The packet for #1537](../goregaokar-1537-review-2026-12-31/README.md#the-second-checker)
gives the derivation of the bound, the conditions under which it holds, and what nobody
has checked about it; all of that applies here unchanged.

**Why the rule was changed.** On the table for 37 the unchanged program halves one box
of the range $[1/2, 1]$ in y and in the slope without end while its x range stays whole
(`out/superseded/r1537_cover-37-range7.log` and the review’s finding F8).
Rule 1 picks an axis whose halving gains at least a tenth of the shortfall, and beside a
set where the bound with x left whole equals the threshold, y and the slope qualify
for ever. With the limit on thinness the search must turn to x.
A box that reaches slope 0 is left to the old rule: its widths are measured against the
upper end of its range of slopes, which its own halving drives to 0, and with the limit
applied there the table for 39 left eight boxes uncovered at depth 90
(`out/superseded/first-build-cover-39.log`).

**Why the change cannot make the checker accept what it should refuse.** A box is
certified only by the bound, and the two halves of a box contain it; which axis is
halved decides only whether and when the search ends.

**The threshold it reads.** The reader accepts a threshold only with numerator and
denominator below $2^{20}$; the tables state theirs over $10^9$. `r1550_convert.py`
writes the upper neighbour of the stated threshold among fractions with a denominator
below $2^{20}$. `out/convert.txt` gives each: the excess is below $5 \times 10^{-12}$.
Coverage at the higher threshold implies coverage at the stated one.

### The Independence Record, as `epistemics.md` Defines Its Fields

Not registered anywhere; given for a recording lane to use or discard.

| Field | Value for `r1550_cover` |
| --- | --- |
| `read` | `mathematics`, `proof-text`, `certificate-format`, `producer-code`, `producer-output`, `earlier-review` |
| `clean_room` | `false` |
| `shares` | none with the author’s program; all but one rule with `r1537_cover` |
| `written_by` | Claude, as the stage 4 review lanes `lane-r1537` and `lane-r1550`, at the tier and reasoning setting their coordinator assigned |
| `overlaps_producer` | `system-family`, in whole, by the issue’s own statement (“The work was done by Claude Opus 5.6”); a prompt of its own; files of its own that copy none of the producer’s code |
| relation | `independent-implementation` |
| coverage | the whole domain of each of the 15 tables, at a threshold above the stated one by less than $5 \times 10^{-12}$ |

## Receipts

All under `out/`.

| Receipt | What it is |
| --- | --- |
| `replay-gcc.log`, `replay-clang.log` | the 15 runs of the author’s program with each compiler |
| `author-tests.txt` | the author’s two tests |
| `verify-diff.txt` | `diff -u` of the retained program against the changed one |
| `mass.txt`, `mass.json` | the exact mass and shape of each table |
| `record.txt`, `record.json` | the claims against `main` |
| `convert.txt`, `selftest.txt` | the conversion and the evaluator’s self-test |
| `scan-N.txt`, `scan-N.json` | the search for a low tile, per count |
| `startcover.txt` | the cover of the starting boxes, 15 tables and five altered inputs |
| `step6.txt` | the lines of Step 6, 15 tables and two altered inputs |
| `widths.txt` | the least parts of the boxes in each tree |
| `cover-N.log` | `r1550_cover`, whole, on the table for $N$; `cover-50-side-7657.log` on the table for 50 with its side raised by $1/1024$ (`convert-50-side-7657.txt` is its conversion) |
| `cover-diff.txt` | `diff` of `r1537_cover.cpp` against `r1550_cover.cpp` |
| `controls-N/` | for $N$ = 37, 50, 51: `mutate.txt` (what each altered table is), `controls.json` (the same with the deficient tiles), `run.txt`, `summary.json`, and one log per control and program |
| `controls.md` | the table of the controls |
| `nextside.txt` | the search at the next sides up |
| `base-overflow.txt` | F5 on `s58_proof/verify.cpp` |
| `tables.md` | the per-count tables of the review |
| `superseded/` | runs of earlier builds of the checker, kept because the review cites them |

## Results in Brief

- **Replay.** The author’s program prints `PROVED` for all 15 tables with no box failed, with `g++` 13.3.0 and `clang++` 18.1.3, the same counts in every line; 440.5 and 420.2 CPU-seconds.
- **Mass.** $M < n\theta$ strictly in all 15, in exact rationals, by a reader of this lane.
- **The program.** `verify.cpp` differs from the retained `s58_proof/verify.cpp` in 37 lines added and 26 removed. No change was found that weakens a check. The side is held exactly. Step 6 of the proof text does not apply to these tables as written, and the folder has no text in its place.
- **The changed step, checked exactly on all 15 tables.** The starting boxes cover the domain, and every line Step 6 takes to meet the tile meets it (least margin $1/1024$, at 51).
- **Second coverage check.** `r1550_cover` holds on all 15 tables, whole, in 14,608 CPU-seconds.
- **One table at a raised side.** `r1550_cover` also holds on the table for 50 at side $7657/1024$, a side the author’s program cannot decide. The review reports it as a fact about that table’s room and not as a result.
- **Altered tables.** 66 copies of the tables for 37, 50 and 51. Each that had to be refused was refused by every program that should refuse it, except `threshold-overflow`.
- **A defect of the author’s program (F5).** A table edited to $n = 1$ and $\theta = 2^{38}$ is accepted, and the program prints `PROVED: 1 unit squares do not fit …`: the threshold overflows a 64-bit integer. The 15 tables are not affected. The retained program has the same line and accepts the same edit of `data58.txt`.
- **A defect of `r1537_cover` (F8).** It does not terminate on the table for 37; the changed rule of `r1550_cover` is the cure.
- **The next side up.** At a side raised by $4/1024$ a tile below the threshold was found for all 15 tables; at $1/1024$ for 10.
- **Against `main`.** All 15 claims are above both lower lanes (`T-440` at each count) and below both upper lanes.

The control records in `out/controls-N/` write this lane’s scratch directory as `S`.
In the receipts for 51, one label of `r1550_mutate.py` was corrected by hand after the run: the program as first run described the copy `malformed-not-an-integer` with the number it had written for the table for 37. The copy itself was right, and the program now prints the corrected label, as the receipts for 50 show.

## To Repeat

From `packing/`, with `S` a scratch directory outside the repository and `P` this
packet’s `programs/`:

```sh
bash $P/r1550_fetch.sh $S > identity.txt                    # custody; needs github.com
F=$S/src/pin/lower_bounds_jan01; T=$F/tables; B=$S/build; O=$S/out; mkdir -p $B $O $S/json $S/jsonx
bash $P/r1550_build.sh $F $B
bash $P/r1550_replay.sh $B/verify_gcc $T $O/replay-gcc.log  # about 7 CPU-minutes
bash $P/r1550_replay.sh $B/verify_clang $T $O/replay-clang.log
bash $P/r1550_author_tests.sh $F $B $PWD/.venv/bin/python3 > $O/author-tests.txt
.venv/bin/python3 -I $P/r1550_mass.py --json $O/mass.json $T/*.dat > $O/mass.txt
.venv/bin/python3 -I $P/r1550_record.py frontier --json $O/record.json > $O/record.txt
for n in 37 39 50 51 65 66 67 68 69 70 82 83 84 85 86; do
  .venv/bin/python3 -I $P/r1550_convert.py $T/$n.dat $S/json/$n.json
  .venv/bin/python3 -I $P/r1550_convert.py --theta-exact $T/$n.dat $S/jsonx/$n.json
  $B/r1550_driver dump $T/$n.dat > $B/dump-$n.txt
  .venv/bin/python3 -I $P/r1550_startcover.py $B/dump-$n.txt
  .venv/bin/python3 -I $P/r1550_step6.py $B/dump-$n.txt $T/$n.dat
  $B/r1550_driver widths $T/$n.dat $T/$n.tree
done
.venv/bin/python3 -I $P/r1550_selftest.py $F/tests/random_tiles.py $T/37.dat $S/jsonx/37.json
bash $P/r1550_scan_all.sh $PWD/.venv/bin/python3 $S/jsonx $O 20000 80 37 39 50 51 65 66 67 68 69 70 82 83 84 85 86
printf '%s\n' 51 85 39 67 84 65 82 83 86 37 69 68 70 66 50 > $O/cover-queue.txt
bash $P/r1550_cover_all.sh $B/r1550_cover $S/json $O $O/cover-queue.txt   # about 4.1 CPU-hours
bash $P/r1550_controls_all.sh $PWD/.venv/bin/python3 $T $S/json $O $B/verify_gcc $B/r1550_driver $B/r1550_cover $S/controls $O 37 51 50
.venv/bin/python3 -I $P/r1550_controls_table.py $O 37 51 50 > $O/controls.md
.venv/bin/python3 -I $P/r1550_nextside.py $T/37.dat $O/scan-37.json                  # and so on for each count
bash $P/r1550_base_overflow.sh $S/src/pin/s58_proof $B
.venv/bin/python3 -I $P/r1550_tables.py $O > $O/tables.md
```

The scan for 37 in `out/` was made with 40,000 tiles and 120 descents and two workers;
the others with 20,000, 80 and one.

## The Licence of the Quoted Lines

`out/verify-diff.txt` contains lines of `s58_proof/verify.cpp` and
`lower_bounds_jan01/verify.cpp`, and `out/controls-N/*.verify.log`,
`out/replay-*.log` and `out/author-tests.txt` contain those programs’ output.
The source’s licence:

```text
MIT License

Copyright (c) 2026 Joost de Winter

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
