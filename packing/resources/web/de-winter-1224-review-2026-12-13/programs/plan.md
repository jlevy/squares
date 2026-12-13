# Lane r1224 Plan: Blind Stage 4 Review of Issues #1224 and #1225

Written 2026-12-13 about 04:40 UTC, before any program of either package was opened and
before any program of this lane was written.
This plan covers both subjects of the lane; the packet of #1225 holds a short plan that
points here.

## Subjects and Pins

Source: `JoostdeWinter/square-packing` at `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`,
cloned here with `--no-checkout`; archives written out with `git cat-file`.

| Issue | Archive | Git blob | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| #1224 | `attachments/eight-lower-bounds.zip` | `2ca0c06985a2cb7c5bf2020e61050dd91c6bda40` | 2,874,872 | `93120484bd110a91fc5e7d7829970f88caa0d0cac57e169b577da1730289cfdb` |
| #1225 | `attachments/SquareMath-s38-6.58.zip` | `d0e86adaa960811856c742a02128b02d41aa44ad` | 1,259,238 | `c29fa4b54c77ddd6ef582d5da0db40a2cba9858efceec24b1d2cddef5b604547` |

Both digests match the triage pins; the internal `SHA256SUMS` (52 lines) and
`MANIFEST.sha256` (26 lines) all match.
`r1185/r1185_bnb.c`, `r1185_common.py`, `r1185_cover.py` and `r1185_decide.py` in both
archives are byte-identical to
`packing/resources/web/de-winter-n161-n188-1185-review-2026-12-10/programs/`
(SHA-256 `c3964971…`, `01fa9872…`, `f47b070a…`, `d5dfee4d…`); `s38/fast/` differs in
`r1185_bnb.c` and `r1185_decide.py` and is not part of the claim.

## Claims

#1224, strict lower bounds, each from one rational density in `fields/N.json.gz`:

| n | Claimed side $T$ | Field rows | Declared total | Route in the package |
| ---: | --- | ---: | --- | --- |
| 53 | `76414514997/10000000000` | 648 | $53 - 10^{-10}$ | r1185, whole board |
| 55 | `7746855803/1000000000` | 433 | $55 - 10^{-10}$ | r1185, whole board |
| 56 | `78210940767/10000000000` | 597 | $56 - 10^{-10}$ | r1185, whole board |
| 57 | `78878343113/10000000000` | 621 | $57 - 10^{-7}$ | r1185, whole board |
| 58 | `7951799/1000000` | 1,006 | $58 - 10^{-8}$ | r1185, whole board |
| 161 | `128655784261/10000000000` | 9,288 | $161 - 10^{-9}$ | T-380 review K5 receipt plus integer kernel on the new gaps; `--direct` r1185 |
| 188 | `346640057/25000000` | 11,060 | $188 - 10^{-9}$ | same |
| 217 | `743259/50000` | 12,980 | $217 - 10^{-9}$ | r1185, whole board |

#1225: $s(38) > 329/50$ from `field.json.gz` (664 rows, total $38 - 10^{-9}$) and
$s(38) > 131577/20000$ from `baseline/field.json.gz` (701 rows, same total).

## Read Before This Plan Was Frozen

- The lane brief; `AGENTS.md`; `result-import.md` stage 4; `epistemics.md` on
  confirmation, the independence record, kept code and review records.
- The review of #1214 and its packet README, as the precedent of shape (not its
  programs). The review of #1185, its packet README, and `r1185_bnb.c` in full; of
  `r1185_decide.py` only its `argparse` lines. `r1185_common.py`, `r1185_cover.py` and
  the rest of `r1185_decide.py` are not read before the checker freeze, so that this
  lane's exact evaluator is written without them.
- The register entries T-362, T-375 and T-380 on `main`, the lower-bound lines of the
  case records at 38, 53, 55 to 58, 161, 188 and 217, and the registry record
  `V-de-winter-1185-review-slit-bnb`.
- The triage of both issues: lane reports and bead notes of lanes t1213a and t1213c.
- The two issues (no comments), and from the packages as prose or data only: file lists,
  `README.md`, `PROOF.md`, `SOURCES.md`, `ISSUE.md`, `results.csv`,
  `integer/INTEGER_CHECKER.md`, `checks/integer-inputs.txt`, the keys and summaries of
  `checks/*.json(.gz)`, `record.json` and `baseline/record.json`, the structure of every
  field and source file and their digests; for #1225 `README.md`, `METHOD.md`,
  `ISSUE.md`.
- Not opened: every other program of either package (`verify.py`, `construct.py`,
  `slits.py`, `direct.py`, `upstream.py`, `controls.py`, `limits.py`,
  `integer/kernel.py`, `integer/gram.cpp`, `rebuild.py`, `baseline/rebuild.py`,
  `spot_check.py`, `test_area.py`, `fast/`), `Summary.pdf`, and any earlier review of
  these results (none is known).

## What the Lane Decides, Measures and Replays

**D1, premises, exact (own program).** For each of the ten fields: strict read; $n$ and
$T$ as claimed; every row inside $[0,T]^2$ with positive mass and positive area; the
declared total equals the sum of the row masses and is below $n$; the eight images
expanded with multiplicity give a nonnegative density of the same total, invariant
under the eight symmetries of the board.

**D2, the reduction and the core lemma, exact (own program).** The bin rule as PROOF.md
and METHOD.md state it: for every bin $[a,b]$ the replay uses, $z$ and $B = 1 - 2z$
satisfy $0 < B < 1$ and $B(1 + 2z - z^2) < 1 + z^2$; re-derived in the review.

**R1, replay (this repository's r1185, unchanged).** After the checker freeze:
`r1185_decide.py FIELD --sigma none --levels 8 --lowest 40 --workers 2` with the other
options at their defaults (as the source's receipts record them: `per_unit 4`,
`maxboxes 400000`, `width 0`, `pad 0`, `mass_factor 1`), on the fields at 53, 55, 56,
57, 58 and both fields at 38. The source prices these at 406, 260, 374, 330, 711, 687
and 1,311 CPU-seconds, about 68 CPU-minutes. Expected: every cell `DECIDED`, premises
true, and, if this host's binary64 behaves as the author's, every cell's leaf digest
equal to the author's receipt (a difference is reported, not a failure).

**S1, exact sample (own program, decides nothing).** Exact rational unit-square captures
by polygon clipping in `Fraction`, at:

- every pose the replay lists among its lowest estimates, both as a unit square and as
  the core of side $B$ at the bin's midpoint (the core value is compared with r1185's
  float estimate there: an estimate above the exact core capture by more than $10^{-9}$
  would be a soundness defect of r1185 and is a stated stop condition);
- the 40 poses of each `--lowest 40` list, where both programs' exact values must be
  equal as rationals;
- local minima of the unit-square capture found by this lane's own float search, started
  from those poses and from a coarse grid over the reduced pose space, each minimum then
  evaluated exactly;
- uniformly random poses and squares against a wall and in a corner.

Any exact unit-square capture below 1 inside the board refutes the claim.
The least found value is the measured margin, an upper bound on the true one.

**S2, 161 and 188 identity (own program).** Rebuild the final densities from the K5
fields in `source/161.json.gz` and `source/188.json.gz` as PROOF.md and README.md state
(scale to $n - 10^{-9}$; cut at 3.95 and 4.25 from each end of each axis with gaps of
0.0003; a central gap of 0.00025 at 161 and 0.00020 at 188) and compare with
`fields/161.json.gz` and `fields/188.json.gz` as measures, exactly. Check that the K5
fields are the T-380 review's (digests `a4cbe518…11e1`, `5277a278…4389`) and that
`source/lift-*.json.gz` are its receipts byte for byte.

**A1, audit (reading, after the checker freeze).** `r1185_common.py`, `r1185_cover.py`,
`r1185_decide.py` against `r1185_bnb.c`'s rounding argument: how $c$, $s$, $H$, the
rectangle bounds, `dens_lo` and `mass_lo` are produced; whether the argument holds for
coordinates up to 15 (the board at 217 is 14.86518) and at 8 levels; how much of a thin
accepted bound (#1225, $1 + 2.46 \times 10^{-12}$) is rounding allowance.

**M1, the mathematics.** PROOF.md sections 1 to 3 and METHOD.md re-derived; section 4 of
PROOF.md (limits) read as a statement about the density only.

## Held, Not Run Here

- 217 with r1185 (source: 4,712.6 CPU-s).
- 161 and 188 `--direct` with r1185 (no source receipt; about 0.75 CPU-h estimated
  from the #1185 review's 2,606 CPU-s at 6 levels on the same lifted fields).
- 161 and 188 default route: the integer kernel on 1,012 and 1,128 intervals (the source
  says “substantial CPU time” and gives no figure).

The review writes a validation block for each.

## Compute

Replays about 68 CPU-minutes by the source's figures; this lane's own programs within
about one CPU-hour; controls within about 20 CPU-minutes. At most two processes at a
time.

## Order of Work

1. Freeze this plan, `controls-plan.json` and the two issue snapshots (commit).
2. Write this lane's programs and self-tests, run the self-tests on synthetic fields,
   freeze them (commit). Nothing of the subjects decided before this point beyond D1's
   reader being tried on the files' structure.
3. Start the replays; read the rest of r1185 for A1; run D1, D2, S1, S2 and the controls.
4. Freeze the findings (commit), then read the packages' programs, replay what is cheap
   and has no network access, compare, and write the reviews.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
