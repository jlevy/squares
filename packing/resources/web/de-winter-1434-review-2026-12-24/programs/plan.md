# Plan of the Stage 4 Review of Issue 1434, Frozen Before the Source Was Cloned

**Lane:** `lane-r1434`, bead `think-nbqv`, 24 December 2026 UTC. **Subject:** issue 1434
of `jlevy/squares` by `JoostdeWinter`, filed 2026-12-24T12:51:09Z, with no comment and no
label when read, as stored beside this file (`issue-1434.json`,
`issue-1434-comments.json`). **Claim:** at 457 counts from 442 to 1000 the lower bound of
issue 1290 (folder `lower_bounds_dec16` of `JoostdeWinter/square-packing`, table
`best.csv`) is larger than every registered lower bound, by 0.0055 to 0.1101 with median
0.048; example $s(800) > 28.364130123$ against T-180’s 28.32011576. Stated check:
`python3 -B verify.py --replay best --fast --jobs 8`, expected
`PASS 310 shared certificates`, 58 CPU-minutes.

## What Was Read Before This Plan

- The issue, as data, and the body of issue 1290.
- On `main` at `f3f7cc0ae2`: entry 1290 of `result-requests.yaml`; the review of issue
  1290 and its packet README; the review of issue 1344 (T-454); the register entries
  T-425, T-426, T-441, T-442, T-443, T-454, T-458, T-462 and the receipts of the reviews
  of issues 1330 and 1344.
- Not read by this lane: any file of `JoostdeWinter/square-packing`. Known through the
  review of issue 1290 only: that the folder held 2,682 files at
  `9547af042c557afe7f5e7bd24967bef62097a892`, that its class-B certificates are area
  densities in the formats of issue 1246, in nine families (`tiny`, `shifted`, `mid`,
  `micro`, `period`, `chord`, `core`, `grid`, `strict`), and that the full replay was
  not run there because its programs had not been read.

## What Entry 1290 Left

Entry 1290 registered T-425, T-426 and T-429 and closed the result
`lower-bounds-796-open-counts-to-1000` with `queued: false`: “unreviewed beyond-horizon
Class B rows (above 324, other than clean-room spot-check s(326) > 18.19873847) are
closed without further replay”. Its review decided two class-B rows with its own
programs (106 and 326), checked the tables over every row, and ran none of the folder’s
replay (its F1). Nothing above 326 was decided there.

## The Table From `main` Alone

`r1434_standing.py`, run before this freeze, writes `out/standing-325-1000.csv`: for each
count 325 to 1000 the two lanes of `devtools.assemble_n1024_lower_bounds` (T-083 and
T-180 at general counts), every other registered value at the count (T-441, T-442,
T-443, T-454, T-458, T-462, read from `results.yaml` and from the receipts of their
reviews), the monotone floor from smaller counts, and the standing upper bounds.
It stops if `results.yaml` holds a result reaching the range that it cannot read.

Its result at the 457 counts of the issue: no result other than T-083 and T-180 names
any of them; T-180 is the best registered bound at 449; at eight (457, 458, 459, 630,
631, 632, 734, 735) the bound T-454 holds at a smaller count (455, 628, 731) is larger
than T-180 at the count itself and is carried up by monotonicity.
No registered lower bound exceeds an upper bound of `main`.

## What Must Hold (Written Blind)

- **B1, identity.** The folder resolves at a commit; the head is recorded, with whether
  `lower_bounds_dec16` differs from the tree entry 1290 pinned (`9547af04`), by
  `git diff --stat` between the two.
- **B2, the claim as a table.** `best.csv` has a strict row at each of the 457 counts.
  Each bound is strictly above `best_registered` of the frozen table (the larger of the
  count’s own registered values and the monotone floor) and not above the standing side
  or the grid. The gain is recomputed two ways, against the count’s own registered
  values and against `best_registered`; least, greatest and median are compared with the
  issue’s 0.0055, 0.1101 and 0.048, and the issue’s rule for its exclusions is
  reconstructed: every count of 442 to 1000 outside the 457 is classified (closed on
  `main`; covered by T-441, T-454, T-458, T-462; a count of issues 1399, 1405, 1416 or
  1421; no row in `best.csv`; row not above `main`).
- **B3, what each bound rests on.** For every one of the 457 rows: the certificate it
  names, the family, whether the certificate is for the count itself or reaches it by a
  transfer (deletion or borders), and for a transfer the inequality that carries it.
  Strictness: an absolutely continuous density with mass below $n$ and every unit square
  at least 1 gives a strict bound by compactness; a measure with singular parts gives a
  non-strict one. Which kind each family is must be read from the certificate, not from
  the table.
- **B4, exactness.** The inequalities are decided in exact or outward-rounded integer
  arithmetic, with no floating-point comparison deciding a leaf.
- **B5, dependence.** Whether any of the 457 rests on a result registered or filed since
  16 December (the line weights of issue 1330, the family of issue 1399, T-443’s periodic
  measure), which the pinned tree’s date and the folder’s sources decide.
- **B6, the replay.** The stated command with `--jobs 2`, offline, ends
  `PASS 310 shared certificates`; what the 310 are and which of the 457 rows each one
  serves is tabulated, so that “the replay passed” is a statement about named rows.
- **B7, independence.** A program of this lane, written from the folder’s prose and data
  formats before any program of the folder is opened, checks the sampled certificates
  end to end in exact arithmetic.

## The Sample, Fixed Now

The counts 442, 800 and 1000; the count of greatest gain and the count of least gain
against `best_registered`; and the first claimed count at or above $450 + 50j$ for
$j = 0, \dots, 10$. If the folder’s prose shows a proof family among the 457 rows that
this sample does not reach, the first claimed count of that family is added and labelled
as added after reading. If the format makes an independent check of every certificate
cheap, all are checked and the sample is the minimum.

## Order of Work

1. This plan, the controls and the table are frozen by digest and pushed.
2. The repository is cloned without checkout into a fresh directory; the head is pinned;
   the folder is written out of Git objects at the head into a directory holding no
   program of this lane. The folder at `9547af04` is compared by `git diff --stat`.
3. Prose and data only: README, proof notes, format descriptions, `best.csv`,
   `comparison.csv`, manifests. `r1434_claim.py` (the comparison of B2) is written when
   the columns of `best.csv` are known and is labelled so.
4. The clean-room checker is written from the prose and the data, run on the sample, and
   frozen by digest with its first receipts. Only then is a program of the folder opened.
5. `verify.py` and everything `--replay best --fast` reaches are read before anything is
   run. The replay runs with `--jobs 2` under `env -i`, Python `-I -B`, in a network
   namespace with no interface.
6. Controls.
7. Findings are frozen before the review document is written.

## Handling

The source is untrusted: no checkout, files written out of Git objects, this lane’s
programs kept elsewhere, Python with `-I`, an empty environment, no network when
anything of the folder runs, every program read before it is compiled or run.
Under OR-18 no file of the source is kept; digests and receipts are.

## Limits

5 CPU-hours for the lane and at most two cores.
20 CPU-minutes for one computation, with one exception set by the coordinator: the full
replay, up to 150 CPU-minutes.
The lane’s tree stays under 2 GB. No registry record; `result-requests.yaml` is not
touched. No rung is proposed and no owner question is decided.

## Disclosure

The reviewer is Claude Fable 5.2 (Anthropic).
The issue says GPT-6.3 Astra made the proofs and Claude Opus 5.6 made the comparison:
the comparison shares a model family with the reviewer, the proofs by that statement do
not. The review of issue 1290 found that the two source commits it read carry
`Co-Authored-By: Claude Opus 5.5` trailers and that the folder’s README names OpenAI
ChatGPT and Codex (its F6). That review, on which this plan leans for the description of
the folder, is by the same reviewer model family.
