# Blind Stage 4 Review of jlevy/squares#1115: Programs and Receipts

Lane r1115 of the intake pass of 2 December 2026 (bead `think-8blv`). This packet holds
the plan, programs, frozen digest lists and receipts of a blind stage 4 mathematical
review of zengxiaohan66-ui's conditional claim at 18 squares: with 16 unit squares
parallel to the container and two of reduced tilt in $[36°, 45°]$, the side is at least
$603/125$. The review itself is
`docs/project/reviews/review-2026-12-02-zeng-1115-n18-case.md`.

The source is read as data at
[zengxiaohan66-ui/square-packing-18-case-exclusion `096d5e4a`](https://github.com/zengxiaohan66-ui/square-packing-18-case-exclusion/tree/096d5e4aa92c365dabb3c4efbfbc0aa8972573b6);
`programs/source-files.sha256` holds the SHA-256 of its eight files. The source states
no licence, so none of its files is copied here. `programs/issue-1115.json` is the issue
as the REST API returned it at 05:48:02 UTC on 2 December (body only; its one comment was
not read before the findings were frozen).

## Programs

Every program is this lane's own, imports nothing from the source or from this
repository, and runs under the project interpreter (CPython 3.14.7) as `python -I`, with
NumPy 2.5.2 and SciPy 1.17.1 (HiGHS) from the project's locked environment where noted.

| Program | Frozen | Reads | Decides |
| --- | --- | --- | --- |
| `r1115_search.py` (NumPy, SciPy) | 1 | this repository's two 18-square packings, as starts | whether its starts reach a packing of the family below $603/125$; "none found" is evidence, not proof |
| `r1115_run_search.sh` | 1 | (a driver) | nothing: the search and its controls K1 to K5, one process at a time |
| `r1115_exact.py` | 1 | a rational packing | every wall and pair exactly, and membership of the family |
| `r1115_lemmas.py` (NumPy integers) | 2 | nothing | tests T1 to T8: one per quantitative statement of `proof.md`, exact except T3 |
| `r1115_milp.py` (SciPy) | 2 | nothing | test T9: the least side of the proof's reduced problem (16 parallel squares and two diamonds), by mixed-integer programming; floating point |
| `r1115_mutations.py` | after | the source's `verify.py` | nothing by itself: runs the source's script as published and under 15 mutations |
| `r1115_general_r.py` | after | nothing | nothing about the claim: asks the frozen T1 at seven other diamond radii, for the review's finding F3 |
| `r1115_summarize.py` | after | the search receipts | nothing about the claim: tabulates the receipts and passes the best family packing, made rational, to `r1115_exact.py` |

`programs/review-plan.md` is the plan.

## Freeze Protocol

1. The plan was written from the issue's body alone and pushed with its digest
   (`frozen/plan-frozen-digest.txt`, 05:49:11Z, pushed 05:50:17Z) before the source
   repository was cloned.
2. The search and the exact checker were frozen (`frozen/checker-frozen-digests-1.txt`,
   06:00:51Z) before any file of the source was opened. They had run on synthetic inputs
   and on this repository's two 18-square packings; a 90-second trial of the family
   search ran before the freeze and is disclosed in the review.
3. `README.md`, `proof.md`, `proof.pdf` and the figure were then read, and the lemma
   tests and the reduced-problem solver were written from the proof's statements and
   frozen (`frozen/checker-frozen-digests-2.txt`, 06:13:46Z).
4. Only then were `verify.py` and `replay.txt` opened and run.
5. The findings were frozen in `frozen/findings-frozen-digests.txt` before the record at
   $n = 18$ was read.

Verify a freeze from this directory:

```bash
cd packing/resources/web/zeng-n18-1115-review-2026-12-02
sha256sum -c frozen/plan-frozen-digest.txt frozen/checker-frozen-digests-1.txt \
  frozen/checker-frozen-digests-2.txt
```

## Reproduction

From the repository root, with the source cloned at the pin into `$S`:

```bash
R=packing/resources/web/zeng-n18-1115-review-2026-12-02
P=$R/programs
PY="$PWD/packing/.venv/bin/python3"
$PY -I $P/r1115_search.py selftest
$PY -I $P/r1115_exact.py selftest
sh $P/r1115_run_search.sh $PY "$PWD" "$PWD/$R/out/search"      # about 1.8 CPU-hours
$PY -I $P/r1115_lemmas.py > $R/out/lemmas.json
$PY -I $P/r1115_milp.py 618/1000 1 --out $R/out/milp-r618-one.json
$PY -I $P/r1115_milp.py 618/1000 2 --out $R/out/milp-r618-two.json
$PY -I $P/r1115_milp.py 618/1000 2 --fix-d 82/100 --out $R/out/milp-r618-two-d082.json
$PY -I $P/r1115_milp.py 618/1000 2 --fix-d 8235/10000 --out $R/out/milp-r618-two-d08235.json
$PY -I $P/r1115_milp.py 618/1000 2 --fix-d 83/100 --out $R/out/milp-r618-two-d083.json
$PY -I $P/r1115_milp.py 7071067811865476/10000000000000000 2 --out $R/out/milp-r45deg-two.json
$PY -I $P/r1115_mutations.py $S/verify.py > $R/out/verify-replay.json
$PY -I $P/r1115_general_r.py > $R/out/general-r.json
$PY -I $P/r1115_summarize.py $R/out/search $R/out/search-summary.json
```

Those six runs of `r1115_milp.py` are every run made with the frozen program on the
proof's radius or at 45 degrees, and all six are reported. Freeze 2 fixed the program,
not this list: the radii and fixed sides were chosen afterwards. The run at
`--fix-d 8235/10000` was added once the synthetic case of radius 1/10 had come back
$1.1 \times 10^{-7}$ below $4r/3$, to have an infeasibility result whose margin
($5 \times 10^{-4}$) is far outside the solver's tolerance; it is not a control stated
in advance. Before the freeze the program ran four times on radius 1/10 and once on the
proof's radius with one diamond, in two formulations (see What Failed Along the Way).

The search driver was stopped by the host's two-hour limit on background commands
during its last step, the free-tilt controls K2 and K3; that step was rerun alone with
the driver's own command line, and `out/search/k2-k3-free.json` is from the rerun. The
`.jsonl` receipts are kept compressed (`xz -d` restores them; `r1115_summarize.py`
reads either form).

The search is seeded and single-threaded; its side values reproduce to the linear
programming solver's tolerance, and the number of basin-hopping moves a run completes
depends on the host's speed, since each run stops on CPU time.

## What Each Program Printed

The review's
[What I Ran](../../../../docs/project/reviews/review-2026-12-02-zeng-1115-n18-case.md#what-i-ran)
lists every run, what it printed and its CPU time. In short: both self-tests pass; the
family search ends with no valid configuration below $603/125$; the lemma tests print
`LEMMAS_HOLD` with every control refused; the reduced-problem solver returns $4r/3$ to
its tolerance; the source's script prints its two `PASS` lines, and each of its
mutations is refused when assertions are on.

## Receipts

- `out/search/*.jsonl`: one line per start (kind, label, side, violation, validity), a
  configuration wherever a run improved on its best, and an `end` line with the totals.
  `*.summary.json` is the `end` line without the configuration.
- `out/search/k2-k3-free.json`: controls K2 and K3.
- `out/search-summary.json`: the tabulation, with the exactly verified family packing.
- `out/lemmas.json`, `out/milp-*.json`, `out/verify-replay.json`, `out/general-r.json`.

## What Failed Along the Way

Before freeze 1, on synthetic inputs and this repository's packings only:

- The first trial of the search left 40% of its results above the $10^{-9}$ validity
  bar. HiGHS's default primal tolerance is $10^{-7}$; the tolerance was set to
  $10^{-10}$ and a final scaling step (`inflate`) was added, which can only raise the
  side it reports.
- The receipt header tried to serialize a function object; fixed.

Before freeze 2:

- The first form of the reduced-problem program, one model with a single large big-M,
  found the optimum at once and proved no lower bound in a minute. It was rewritten to
  confine each diamond's centre to a cell and to compute each big-M from the bounds.
- HiGHS returned `Solve error` on two cell combinations of a synthetic case
  ($r = 1/10$). The program retries without presolve and, if that fails, covers the
  combination by half-size cells; the receipt counts both.
