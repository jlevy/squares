# Blind Stage 4 Review Plan: Ender Bailey’s Packing of 72 (Issue 1467)

**Lane:** `lane-v-1227` (bead `think-ej2q`, epic `think-sy2r`, coordinator `coord-1225`).
**Frozen:** 2026-12-27 UTC, before any route, control or measurement of this review ran.

## 1. What Was Read Before This Freeze

- `AGENTS.md`, the pass’s common brief, and this lane’s brief.
- The bead `think-ej2q` through `tbd show`. That command also printed the notes of its
  parent, the import bead `think-307l`, which summarize the import lane’s replay: both
  maintained routes accept, 2,556 pairs, wall clearance 0, least gap about
  $6.76 \times 10^{-41}$, eleven sharp-control rows as expected, and the clean-room
  verifier valid on the pin form. This is a breach of blindness, recorded here before
  any number of this review exists.
- Issue 1467, its four comments and its events through the REST API at 02:41:05Z on 27
  December, kept as `programs/issue-as-read.json`.
- The import packet `packing/resources/web/bailey-1467-n72-upper-2026-12-26/`: its
  `source/` (the certificate, the `Witness/v2` copy, the README, both licences and the
  Lean files, read as text) and `acquisition/`. Not its `receipts/`, its `replay/` or
  its own README.
- In `packing/campaign/result-requests.yaml`, the `source` lines of the #1467 entry. A
  search for them printed eight further fragments of that entry’s text, among them that
  the replay accepted the source’s witness as retained and that the source’s format kept
  the certify and sharp-control commands from running. A second breach, recorded the
  same way.
- On `origin/main` at `8df48af792`: `packing/frontier/n-072.md` (both upper lanes at 9,
  the grid; `conjectured_optimum: integer`), the upper lanes of `n-070.md`, `n-071.md`,
  `n-073.md` and `n-074.md`, and the register’s entries scoped to 72 (none is an upper
  bound). Main’s intake record holds no earlier upper-bound report at 72.
- The register entries `T-338` and `T-460`; the house witnesses
  `packing/witnesses/known-best/n-072.yaml` (72 upright unit squares at side 9) and
  `n-090.yaml` (`T-338`’s side).
- The precedents: the reviews of 23 December (#1359 to #1372) and 24 December (#1418)
  with their packets; the #1318 packet’s `r1318_exact.py` (its digest matches the frozen
  `41bc8cff…5e03`); `rub_run.py` of the 23 December packet; `r1278_runmod.py`;
  `r1395_parent.py` and `r1418_parent_tilted.py`; the docstrings of
  `devtools.contraction_margin`, `devtools.measure_identity`,
  `devtools.upper_bound_sharp_controls`, `devtools.check_rational_witness_independent`
  and the adapters of `devtools.upper_bound_reports`; `sqpack.witness`’s
  `validate_witness_document` and `exact_verify` signatures and the witness schema.

Not read before the verdict: the import packet’s `receipts/`, `replay/` and README,
`think-307l`’s notes beyond what `tbd show` printed, `T-532` and its evidence entries,
the new text of `n-072.md`, and the rest of the #1467 intake entry.

## 2. The Claim Under Review

72 unit squares fit in a square of side
$S = 89995628635800467964949993500516855554773/10^{40}$, stated upward at 12 places as
`8.999562863581`, below the grid’s 9. An upper bound only. Certificate
`n072/n072.cert.json` (`square-packing-certificate/1`: rational centres and
$t = \tan(\theta/2)$) and its `Witness/v2` copy `n072/n072_witness.yaml` (rational
corners), at `ender-bailey/square-packing-results@50b18cdae2e1aac9221c0ec362d213eafeb172c5`
(MIT), the same blobs as at the issue’s `7780952924a2`, as retained by the import lane.

## 3. Order of Work

1. Freeze this plan, `controls-plan.json` and the issue text (commit).
2. Write the driver `v1467_run.py`, which reuses `rub_run.py`’s `route1`, `same`,
   `corners_document` and `mutants` and `r1318_exact.py`, both unchanged and in place.
   Freeze it with the digests of everything it calls (commit) before it runs.
3. Run the driver, the third route, the option-D and identity measurements and the
   lineage programs. Freeze receipts and findings (commit).
4. Write the review, the packet README, and the document-map and SYNOPSIS rows. Only
   then read the import lane’s replay and the register entry and list every
   disagreement in the review.

No program of the source is opened or run, `witness.py` and `packing_to_lean.py`
included, and the Lean project is not built.

## 4. What Is Decided

- **Custody.** Every retained source file against `acquisition/upstream-subtree.sha256`.
- **The certificate, parsed here.** `json` and `Fraction` only: format, count, side, and
  each square exactly `x`, `y`, `t` as rational strings. Written as a pin, `n H D` and
  `x y t` with $D$ the least common denominator, which is the #1318 format exactly:
  centre $(x/D, y/D)$, direction $((D^2 - t^2)/(D^2 + t^2), 2Dt/(D^2 + t^2))$.
- **Route 1.** `sqpack.witness` on the `Witness/v2` file: first as submitted, validated
  as if beside this repository’s schema; then, if the loader refuses it, on an admitted
  copy whose corner strings are byte-for-byte the source’s and whose only changes are
  named in the receipt. `exact_verify(rational_backend="gmp")` over all pairs.
- **Route 2.** `r1318_exact.decide` on the pin, on the witness as submitted (PyYAML
  mapping) and on the admitted copy (read with `json`).
- **Agreement.** Exact equality of side, least wall clearance and least pair gap across
  the routes; the pin and the witness must give the same four corners for every square
  in file order, and the same side.
- **Third route, supplementary.** `devtools.check_rational_witness_independent`, which
  the issue names, on the file as submitted and on one control.
- **Ceiling and margin.** The 12-place ceiling of $S$ must be `8.999562863581`; the exact
  $9 - S$ is reported.
- **The standing packing.** `W-known-best-n072` decided by both routes; 9 is the standing
  upper bound at 72 on `main` in both lanes.
- **Option D (`think-b0w5`).** `devtools.contraction_margin --n 72` with the house grid
  against a centre-basis copy of the certificate, with both maintained routes on; and
  the certificate’s own margin.
- **Identity.** `devtools.measure_identity --n 72` against the grid. Against `T-338`’s 90
  the maintained tool compares one count only, so its refusal is recorded, and the
  cross-count measurement of the 24 December precedent is run: `r1395_parent.py`
  (frozen digest `821318f4…c3b9`) and `r1418_parent_tilted.py` (`a7e8a282…beda`),
  unchanged, with the grid calibration. Whether the 72 is a new arrangement stays the
  owner’s question.
- **Credit, AI statement and licences** as the issue and the README give them, quoted.

## 5. Budget and Stops

Under one CPU-minute for the routes and controls, minutes for the measurements; any
step past 30 minutes is stopped and recorded undecided. The register is changed only if
the verdict accepts, and then only as the brief allows.
