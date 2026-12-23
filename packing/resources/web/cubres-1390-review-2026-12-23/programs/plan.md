# Blind Stage 4 Review Plan: Five Upper Bounds of Issue 1390

**Lane:** `lane-r1390` (bead `think-2st4`). **Frozen:** 2026-12-23 UTC, before any
object of the source repository was fetched and before any file of it was opened.

## 1. What Was Read Before This Freeze

- The title and body of issue 1390, filed by the account `cubres` at
  2026-12-23T13:57:28Z, with no comment when read (14:25Z); kept as
  `programs/issue-as-read.json`. The label `intake` was added at 14:26:57Z by this
  repository's triage.
- `git ls-remote` of `https://github.com/cubres/unit-square-certificates`: `main` at
  `2142d6b4a4af13b909e199b91038d0f0ec356d8f`. Refs only; no object was fetched. The
  issue links the branch, not a commit, so the pin is this lane's.
- This repository on `main` at `11fee112f7`: `AGENTS.md`, the review of issues 1359 to
  1372 of this morning with its packet (README, plan, control plan, `rub_run.py`,
  `rub_bookkeeping.py`, receipts for 762), the custody and Route 1 receipts of the
  review of issue 1278 for count 707, the docstrings of `devtools/contraction_margin.py`
  and `devtools/measure_identity.py`, and the entries of
  `packing/campaign/result-requests.yaml` for issues 1278, 1279, 1281, 1362 and 1369.
- `manifest.json` and `_receipt.json` of the published partition
  `corpus/n-325-1024/witnesses/v1`, fetched over HTTPS. These are this repository's
  record, not the source.

Not read: any file of the source repository at any commit, and any other review of this
issue (none is on `main`, on a pushed branch or in an open pull request when checked;
pull request 1389 is a triage lane's and holds no review).

## 2. Claims Under Review

Five packings of unit squares, each stated with its side rounded upward at 12 places
(`D12`), with the certificate at
`batches/2026-12-23-astra/certificates/n0NNN.pin` of the source:

| $n$ | `D12` | The issue's "Verified bound" | The issue's "Below it by" |
| ---: | --- | --- | --- |
| 603 | `24.981007542938` | `24.98147708916273` | `0.0004695462` |
| 654 | `25.986122340960` | `25.98749193331828` | `0.0013695924` |
| 707 | `26.991645109444` | `26.99512514543234` | `0.0034800360` |
| 762 | `27.995594884205` | `28` | `0.0044051158` |
| 819 | `28.999827218612` | `29` | `0.0001727814` |

Further statements of the issue that this review checks or records:

- "The 762 certificate improves our earlier #1369 certificate", whose exact side this
  morning's review decided as `27.996091747008558488561942`.
- "At 707 it is also below the accepted bound in #1278", whose latest version the review
  of issue 1278 decided at exact 12-place ceiling `26.993277762041`.
- Both checkers "passed all five exact rational certificates, checking 1,269,517 pairs".
- The credit line, the notebook version, the shorter public sides it lists and the
  licences are recorded as stated; no Kaggle data is fetched.

## 3. Order of Work

1. Freeze this plan, `controls-plan.json` and the issue text; commit and push.
2. Clone the source with `git clone --no-checkout` into a fresh directory and extract
   the batch folder with `git archive` into an empty directory. Nothing of the source is
   run at any point, its verifiers included.
3. Read the directory listing, READMEs, notices and data files only. The driver is
   `rub_run.py` and the bookkeeping program `rub_bookkeeping.py` of this morning's
   packet, and the clean-room verifier `r1318_exact.py` of the 1318 packet, all reused
   in place, unchanged and pinned by SHA-256. If the batch's layout or a file format
   differs from what those programs read, and the format is documented in prose, an
   adapter is written before any source program is opened and frozen with the rest; a
   format documented only in a program is recorded as not checked. Freeze
   `subjects.json`, any adapter and the self-test receipt with digests; commit and push
   before any program of the source is opened. No program of the source is needed for
   the verdict and the lane does not plan to open any.
4. Run both routes, the controls, the standing comparison and the measurements. Freeze
   receipts and findings; commit.
5. Write the review document, the packet README, and the `document-map.yaml` and
   `SYNOPSIS.md` rows.

## 4. What Is Decided, per Count

- **Pin.** Repository, commit, path, byte length and SHA-256 of each certificate and of
  each `Witness/v2` file if the batch holds one, the licence file found, and the
  AI-assistance statement as written.
- **Route 1.** `sqpack.witness.load_yaml`, `validate_witness_document` against this
  repository's schema, then `exact_verify(rational_backend="gmp")` over all pairs, on
  the `Witness/v2` data as submitted.
- **Route 2.** `r1318_exact.decide` on the integer certificate, which it parses itself,
  and again on the `Witness/v2` data.
- **Agreement.** The two routes must agree exactly on the side, the least wall
  clearance and the least pair gap. The issue's `D12` must be the exact 12-place
  ceiling of the side; a difference is a finding, and the bound proved is the exact
  side.
- **Padding of the certificate.** The least pair gap and least wall clearance, and the
  certificate's own exact contraction margin by `devtools.contraction_margin`. This
  morning's review found the same reporter's fifteen certificates padded by about
  `1e-12`.
- **Controls.** As `controls-plan.json`, the five of this morning's review: both routes
  must accept the unchanged rewriting and refuse each perturbed document.
- **Standing value.** The file `n-NNNN.yaml` of the partition, held to the digest its
  `_receipt.json` lists and decided on both routes; holder and source from
  `manifest.json`; whether a `T-` entry of `packing/frontier/results.yaml` holds the
  count. The exact gain is the standing side less the new side, as a fraction, and the
  issue's "Verified bound" and "Below it by" columns are compared with it.
- **Option D (`think-b0w5`).** `devtools.contraction_margin --no-routes`, the standing
  witness against the new one, on exact sides: `within_margin` true is a restatement,
  false a result beyond the standing packing's first-contact floor. The same measurement
  is made against each earlier pending certificate of a count that the record on `main`
  names and that can be read at a pinned commit: at 762 the certificate of issue 1369
  (source commit `d0551b8ae0ff71aa44204c25301cb3b13e2f30d6`, held to the SHA-256 this
  morning's review pinned), and at 707 the latest certificate of issue 1278
  (`JoostdeWinter/square-packing`, `pinwheels_dec16/witnesses/n0707.yaml`, held to the
  SHA-256 the 1278 review's second pass pinned). A pointer whose coordinates are an
  attachment or a Kaggle file (issues 1279, 1281's comment and 1362) is recorded as not
  compared.
- **Identity.** `devtools.measure_identity` of each new packing against the standing
  one, and at 762 and 707 against the two earlier certificates above, with the pairing
  under the box's eight symmetries as the tool reports it. Whether a count is a new
  arrangement or a refinement stays the owner's.
- **Neighbours.** Whether a new side moves a neighbouring count, from the manifest's
  sides.
- **Overlaps.** The five counts in the entries of `result-requests.yaml` on `main`:
  values and dates as facts. The report-order rule is the owner's to apply.

## 5. Budget and Stops

Two CPU-hours for the lane, no single computation past 30 CPU-minutes, at most one core
while the machine's load is above 3; a count that hits the stop is recorded undecided.
No registry, witness, request or watch file is edited, nothing is registered and nothing
is adopted. Credit, report order, registration and adoption are listed as owner
questions and not decided.
