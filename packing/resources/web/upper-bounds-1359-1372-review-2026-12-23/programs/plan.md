# Blind Stage 4 Review Plan: Upper Bounds of Issues 1359, 1365, 1366, 1367, 1369, 1370, 1371 and 1372

**Lane:** `lane-rub` (bead `think-zgzp`). **Frozen:** 2026-12-23 UTC, before cloning
either source repository and before opening any file of either.

## 1. What Was Read Before This Freeze

- The titles and bodies of the eight issues (no comments on any when read), kept as
  `programs/issues-as-read.json`.
- `git ls-remote` of `https://github.com/JoostdeWinter/square-packing` (`main` at
  `c2621e8b51b328610b5322ca800105b0b1b5cdc6`) and of
  `https://github.com/cubres/unit-square-certificates` (`main` at
  `d0551b8ae0ff71aa44204c25301cb3b13e2f30d6`, the commit issue 1369 names). Refs only;
  no object of either was fetched.
- This repository on `main` at `08087d5372`: `AGENTS.md`, the review of issue 1318 with
  its packet (README, plan, control plan, `r1318_run.py`, the docstring and function
  list of `r1318_exact.py`), the head of the review of issue 1332, the docstring of
  `devtools/contraction_margin.py`, and the decision bead `think-b0w5`.
- `manifest.json` and `_receipt.json` of the published partition
  `corpus/n-325-1024/witnesses/v1`, fetched over HTTPS. These are this repository's
  record, not the source.

Not read: any file of either source repository, and any other review of these issues
(none is on `main`, on a pushed branch or in an open pull request when checked).

## 2. Claims Under Review

Twenty-eight packings of unit squares, one per count, each stated with its side rounded
upward at 12 places (`D12`):

| Issue | Filed by (account) | Filed (UTC) | Counts and `D12` |
| --- | --- | --- | --- |
| 1359 | `JoostdeWinter` | 2026-12-21T08:51:18Z | 548 `23.870793243329`; 693 `26.792544383367` |
| 1365 | `JoostdeWinter641` | 2026-12-22T06:24:35Z | 593 `24.815407554092`; 735 `27.596043116632`; 924 `30.841618468929`; 925 `30.854303993129` |
| 1366 | `JoostdeWinter641` | 2026-12-22T06:32:35Z | 464 `21.976800836198`; 509 `22.985368650718`; 817 `28.983614747965` |
| 1367 | `JoostdeWinter` | 2026-12-22T08:42:01Z | 861 `29.795414630711` |
| 1369 | `cubres` | 2026-12-22T15:19:23Z | 461 `21.930562608129`; 636 `25.727251868562`; 653 `25.978486112956`; 762 `27.996091747009`; 799 `28.753897829464`; 801 `28.778968181870`; 806 `28.841212606012`; 812 `28.917539686330`; 860 `29.788369482698`; 866 `29.866004552863`; 904 `30.550277584101`; 911 `30.661172113762`; 912 `30.687510516320`; 923 `30.829085339785`; 986 `31.841110341743` |
| 1370 | `JoostdeWinter` | 2026-12-22T17:21:29Z | 862 `29.812086455883` |
| 1371 | `JoostdeWinter` | 2026-12-22T18:16:25Z | 932 `30.932447667953` |
| 1372 | `JoostdeWinter` | 2026-12-22T21:06:22Z | 110 `10.994566127503` |

`JoostdeWinter641` is a different account name from `JoostdeWinter`. The review records
that as a fact and does not decide whether the two are one person.

## 3. Order of Work

1. Freeze this plan, `controls-plan.json` and the issue text; commit and push.
2. Clone each source with `git clone --no-checkout` into a fresh directory and extract
   the folders the issues name with `git archive` into empty directories. Nothing of
   either source is run at any point of this review, its verifiers included.
3. Read the directory listings, READMEs and data files only. Write the driver
   (`rub_run.py`) and the bookkeeping program (`rub_bookkeeping.py`). The clean-room
   verifier is `r1318_exact.py` of the 1318 packet, reused unchanged in place and pinned
   by SHA-256; it was frozen on 17 December before that review opened its source's
   programs, and this lane has read only its docstring and function list. Freeze the
   driver and bookkeeping with digests; commit and push before any program of a source
   is opened. No program of a source is needed for the verdict, and the lane does not
   plan to open any.
4. Run both routes, the controls, the standing comparison and the measurements. Freeze
   receipts and findings; commit.
5. Write the review document, the packet README, and the `document-map.yaml` and
   `SYNOPSIS.md` rows.

## 4. What Is Decided, per Count

- **Pin.** Repository, commit, path, byte length and SHA-256 of each witness and each
  integer certificate, the licence file found, and the AI-assistance statement as
  written in the issue and in the folder. An attachment or file that cannot be fetched
  is recorded as not checked; the lane does not route around a refusal.
- **Route 1.** `sqpack.witness.load_yaml`, `validate_witness_document` against this
  repository's schema, then `exact_verify(rational_backend="gmp")` over all pairs, on
  the `Witness/v2` file as submitted.
- **Route 2.** `r1318_exact.decide` on the same `Witness/v2` file, read with `json`
  where the file is JSON-compatible and otherwise parsed with PyYAML and handed over as
  a mapping (said in the receipt). Where the folder documents its integer certificate's
  format in prose, a parser written before any source program is opened reads it and
  Route 2 decides it too; a format documented only in a program is recorded as not
  checked.
- **Agreement.** The two routes must agree exactly on the side, the least wall
  clearance and the least pair gap. The issue's `D12` must be the exact 12-place
  ceiling of the side; a difference is a finding, and the bound proved is the exact
  side.
- **Controls.** As `controls-plan.json`: each route must refuse the witness scaled down
  by `1e-9` and each planted overlap.
- **Standing value.** For counts 325 to 1024, the file `n-NNNN.yaml` of the partition,
  held to the digest its `_receipt.json` lists and decided on both routes; holder and
  source from `manifest.json`. For 110, the `n <= 324` register: the standing `T-` row
  of `packing/frontier/results.yaml` and the witness file it names. The exact gain is
  the standing side less the new side, as a fraction.
- **Option D (`think-b0w5`).** `devtools.contraction_margin --no-routes`, standing
  witness against the new one, on exact sides: `within_margin` true is a restatement of
  the standing arrangement, false a result beyond its first-contact floor.
  `devtools.measure_identity` is run as a measurement of whether the arrangement is the
  standing one. Whether a count is a new arrangement or a refinement stays the owner's.
- **Parents and licences.** The parent packing and the licence each author states, as
  read. No Kaggle data is fetched. Attribution is listed as an owner question.
- **Overlaps.** Counts reported in more than one of the eight issues, in issues 1358,
  1362, 1279, 1281 or 1278, or already improved on `main`: values and dates as facts.

## 5. Budget and Stops

Three CPU-hours for the lane, no single computation past 30 minutes; a count that hits
the stop is recorded undecided. No registry, witness, request or watch file is edited
and nothing is adopted.
