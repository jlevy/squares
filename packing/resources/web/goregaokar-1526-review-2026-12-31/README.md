# Issue #1526, $s(57) \ge 2027/256$ by a Measure of Shifted Directional Selectors (Stage 4 Review, 31 December 2026)

Programs, receipts, digests and the acquisition record of the stage 4 review
[`docs/project/reviews/review-2026-12-31-goregaokar-1526-s57-selector.md`](../../../../docs/project/reviews/review-2026-12-31-goregaokar-1526-s57-selector.md).

Subject: issue [#1526](https://github.com/jlevy/squares/issues/1526) by `Manishearth`
(credit name Manish Goregaokar), which reports $s(57) \ge 2027/256$ with a witness of
991 rows, a Rust verifier and a Lean reduction, all in
[Manishearth/agentic-math](https://github.com/Manishearth/agentic-math) at commit
`28c6d3c7f0f28f16fb181078a300288c382da24d`, Apache-2.0.

**The source was cloned, read and run, and none of it is retained here.** This packet
holds this lane’s programs and their output, the issue as read, and the digests that
identify what was read.
Whether the source is retained is one of the review’s questions for the owner.
[To Repeat](#to-repeat) gives the commands that fetch it again.

## The Material

| Object | Identity |
| --- | --- |
| Commit | `28c6d3c7f0f28f16fb181078a300288c382da24d`, tree `9e385ebb1a3b038aca7ad200fcac77d9f68847d8`, 2026-12-31T02:16:53Z, the 38th commit; 88 files |
| Head when cloned | `f63d0413e87a7ee6a2fdeb72b6c923cfaf3ccc43`, two commits later, no file of the claim changed |
| Witness | `squares/lower/n57/witness.json`, 333,019 bytes, SHA-256 `6f9862483d0e5cf11093898376039d4f41f186eb01339c0859153b32ea0ae9dd`, Git blob `4cbd4d9c26099600da355d6e1daecf171d1ec5c1`, CRLF line ends |
| Verifier | `squares/rust/selector-verify/`, tree `77ecd7fc5c125e317952ce10832a0b6c01b1e2c0`, six source files of 2,741 lines |
| Lean | `squares/lean/Squares/Lower/Selector.lean` and `Squares/Geometry.lean`; `leanprover/lean4:v4.37.0`; Mathlib `b19a33db3379b26e9dd8e640ee93c4f0548fca0a` |
| The binary built here | 994,936 bytes, SHA-256 `65207a0ba614d05031e82b8d442fea9eb53ddf046bc89bc7d68c7ae3b975cfdd`, `rustc 1.100.1`; not retained |

`acquisition/identity.txt` has every file’s size and SHA-256, the trees, the result of
the source’s own `SHA256SUMS`, and Git’s view of the working tree.
`acquisition/claim-files.sha256` holds the digests of the 19 files in the form
`sha256sum -c` reads, with paths from the repository’s root.

## Acquisition

- **The issue.** `acquisition/issue-1526.json` is the title, state, labels, author,
  times and body of the GitHub REST response read on 31 December 2026 at 03:35Z, and the
  list of comments, which was empty.
  The body’s SHA-256 as UTF-8 is
  `15426531f480fd2e471021c1eecba2db0b525466325eac373f7944665df7cb6d`.
- **The source.** `git clone --no-checkout`, then the pin, into a directory made for it;
  `programs/r1526_fetch.sh` does this and prints `identity.txt`. Nothing of the clone
  was run before it was read.
- **The crates.** One `cargo fetch --locked` into a private `CARGO_HOME` fetched the 22
  crates of `Cargo.lock` from crates.io by checksum.
  The build and every run after it had no network interface.
- **Lean.** `elan` 4.5.0 from its GitHub release (archive SHA-256 beginning `797beeb1`),
  toolchain `v4.37.0` from `releases.lean-lang.org`, and Mathlib’s build cache by
  `lake exe cache get`, 9,211 files.
  The build had no network interface.
- **Karakuş’s checkers of #1333**, for comparison only: a partial clone of
  `Hakkush-07/square-packing` at `27aca0cc4a750ae5af757594885c0ef335f905af`, folder
  `verification/external/seven-deletions`. `selectors.cpp`, `lines.cpp`, `verify.sh` and
  `check.py` have the SHA-256 that `packing/frontier/verifiers.yaml` records under
  `V-karakus-1333-source-verify`; `93/verify.cpp` has
  `d9c4ffaddcade18a6d9ed2304f0759cdeb4d52de3354e96ff2ffc5b50f5aeb8c`. They were read for
  their input formats and not run.
- **De Winter’s `s58_proof`**, as `main` retains it under
  `packing/resources/web/de-winter-s58-s93-s217-selectors-2026-12-28/`; read and not
  run.
- **Refused and not routed around.** `elan`’s check for an update of itself, a request
  to the GitHub API, was answered 403; nothing depended on it.
  Nothing this review needed was refused.
- **Left out on purpose.** The source’s commits carry an e-mail address; it is in no
  file of this packet.
- **The record.** `main` at `c6da1605b0` when the work began, merged with `main` at
  `d9aa435ddd` before the push.
- **Machine.** Linux x86-64, four cores of which two were used; `rustc` and `cargo`
  1.100.1; Lean 4.37.0; CPython 3.14.7 with `-I`, with the project’s NumPy and SciPy for
  the search and `mpmath` for one check.

## Programs

All are this lane’s. None imports or includes anything of the source.
`r1526_claim.py` and the programs built on it were written after `PROOF.md` and the Rust
source had been read, and say so.

- `programs/r1526_fetch.sh`: custody, as above.
- `programs/r1526_build.sh`, `programs/r1526_run.sh`, `programs/r1526_test.sh`: build
  the unmodified verifier with `--release --locked --offline`, run it on a witness, and
  run the source’s 12 tests; each under `unshare -n env -i`, on two cores.
- `programs/r1526_mass.py`: the table by exact rationals, standard library only.
  Header, row counts, ranges, the mass of the rows, eight times it, $57 - M$,
  $2027/256 - 3957/500$, and what kind of shift the rows carry.
- `programs/r1526_claim.py`: the clean-room evaluator.
  The claim of one tile from the definition: eight images by explicit maps, the shift by
  locating a direction among the rays, the interval of each row from 18 directions;
  exact with `fractions.Fraction` for a tile given by $x$, $y$ and
  $s = \tan(\text{angle}/2)$, and in binary64 with NumPy for searching.
- `programs/r1526_selftest.py`: four tests of the evaluator against things it does not
  use.
- `programs/r1526_scan.py`: the search for a tile of least claim: random tiles,
  Nelder–Mead descents from the lowest, exact evaluation of the ends.
- `programs/r1526_tight.py`: reads the verifier’s log of a refused control, takes the
  boxes it could not certify, and evaluates and descends from each with the evaluator.
- `programs/r1526_local.py`: a closer search from the distinct ends of the earlier
  descents: 24 descents of varied scale from each, in the coordinates of Step 6 where
  the tilt is below $1/128$, and the least end of each evaluated exactly.
- `programs/r1526_boxes.sh`, `programs/r1526_boxes.py`: the verifier’s box bounds
  against the claim inside the boxes.
  The shell script runs the unmodified verifier on the witness with a raised threshold
  at depth limits from 0 to 20, so that it prints large boxes with its lower bound for
  each, at most eight for each range of tilt; the Python program writes the two
  threshold copies (`make`) and evaluates the claim at 40 tiles inside every printed box
  (`check`).
- `programs/r1526_bounds.py`: numerical checks of three inequalities of `PROOF.md` that
  the reading settled by algebra only in part: the curvature bound of the ray half
  widths, with a Lipschitz margin over the region not settled by algebra, and the two
  elementary bounds of Step 6.
- `programs/r1526_mutate.py`: writes the altered witnesses and, for those that damage
  coverage, finds with the evaluator a tile in the domain whose exact claim is below the
  threshold.
- `programs/r1526_controls.sh`: runs the verifier on every altered witness and writes
  one log each and a summary.
- `programs/r1526_lean_scan.sh`: counts escape tokens in the two Lean files.
- `programs/r1526_lean_build.sh`, `programs/r1526_axioms.lean`: build
  `Squares.Lower.Selector` in a staged copy of the source’s Lean project with no
  network, print the master theorem’s statement and the axioms of six statements, and
  run `leanchecker`.

## Receipts

Under `out/`, each a program’s output:

| Receipt | Program |
| --- | --- |
| `build.log` | `r1526_build.sh` |
| `replay-original.log` | `r1526_run.sh` on the witness |
| `cargo-test.log` | `r1526_test.sh` |
| `mass.txt` | `r1526_mass.py` |
| `selftest.txt` | `r1526_selftest.py` |
| `scan.txt`, `scan.json` | `r1526_scan.py WITNESS 1000000 400 1526` |
| `scan-trial.json` | the same with 4,000 tiles and 8 descents, run first |
| `tight-sharp.txt`, `tight-sharp.json`, `tight-raised.txt`, `tight-raised.json` | `r1526_tight.py` on the logs of the controls `threshold-sharp` and `threshold-raised` |
| `local.txt`, `local.json` | `r1526_local.py WITNESS OUT 24` on `tight-sharp.json`, `tight-raised.json` and `scan.json` |
| `boxes-runs.txt`, `boxes/*.log` | `r1526_boxes.sh`: eleven runs of the verifier |
| `boxes.txt`, `boxes.json` | `r1526_boxes.py check` on those logs |
| `bounds.txt` | `r1526_bounds.py` |
| `mutate.txt`, `controls.json` | `r1526_mutate.py`: each altered witness, its SHA-256, why it must be refused, and the deficient tile |
| `controls/summary.txt`, `controls/*.log` | `r1526_controls.sh` |
| `lean-scan.txt` | `r1526_lean_scan.sh` |
| `lean-cache-get.log`, `lean-build.log`, `lean-leanchecker.log` | `lake exe cache get`; `r1526_lean_build.sh`; its last step, run apart |

The altered witnesses themselves, 333 kB each, are rebuilt by `r1526_mutate.py` from the
witness, `scan.json` and `local.json` and are not kept (`OR-18`); `controls.json` has
their digests. Paths in the receipts are of this lane’s scratch directory.

The receipts are of one pass, with three things to know.
`r1526_mutate.py` was run twice: once before the controls, and once more with
`local.json` to add the control `tightest`; the second run wrote the same bytes for the
22 earlier copies, by their digests.
The first schedule of `r1526_boxes.sh` was stopped by this lane during its fifth run,
whose log was discarded, and the rest was run on the shorter schedule the script now
has; `boxes-runs.txt` is the two parts joined.
`lean-leanchecker.log` is the last step of `r1526_lean_build.sh`, run apart from the
build.

## To Repeat

From `packing/`, with `P=resources/web/goregaokar-1526-review-2026-12-31`, a scratch
directory `W` that holds nothing else, and the project’s `.venv`:

```bash
$P/programs/r1526_fetch.sh $W/src > $W/identity.txt
(cd $W/src && sha256sum -c "$OLDPWD/$P/acquisition/claim-files.sha256")
crate=$W/src/squares/rust/selector-verify; wit=$W/src/squares/lower/n57/witness.json
CARGO_HOME=$W/cargo-home cargo fetch --locked --manifest-path $crate/Cargo.toml
$P/programs/r1526_build.sh $crate $W/cargo-home $W/target
$P/programs/r1526_run.sh $W/target/release/selector-verify $wit
$P/programs/r1526_test.sh $crate $W/cargo-home $W/target
.venv/bin/python3 -I $P/programs/r1526_mass.py $wit
.venv/bin/python3 -I $P/programs/r1526_selftest.py $wit
.venv/bin/python3 -I $P/programs/r1526_scan.py $wit 1000000 400 1526 $W/scan.json 2
.venv/bin/python3 -I $P/programs/r1526_bounds.py
.venv/bin/python3 -I $P/programs/r1526_mutate.py $wit $W/scan.json $W/mutants
$P/programs/r1526_controls.sh $W/target/release/selector-verify $W/mutants $W/controls
.venv/bin/python3 -I $P/programs/r1526_tight.py $wit $W/controls/threshold-sharp.log $W/tight.json
.venv/bin/python3 -I $P/programs/r1526_local.py $wit $W/local.json 24 $W/tight.json $W/scan.json
.venv/bin/python3 -I $P/programs/r1526_mutate.py $wit $W/scan.json $W/mutants $W/local.json
$P/programs/r1526_controls.sh $W/target/release/selector-verify $W/mutants $W/controls tightest
.venv/bin/python3 -I $P/programs/r1526_boxes.py make $wit $W/mutants
$P/programs/r1526_boxes.sh $W/target/release/selector-verify $W/mutants $W/boxes
.venv/bin/python3 -I $P/programs/r1526_boxes.py check $wit $W/boxes $W/boxes.json 40
```

The Lean build needs `elan` in a private `ELAN_HOME`, a directory holding the source’s
`lakefile.toml`, `lake-manifest.json`, `lean-toolchain`, `Squares/Geometry.lean` and
`Squares/Lower/Selector.lean`, one `lake exe cache get` there with the network, and then
`r1526_lean_build.sh DIR ELAN_HOME $P/programs/r1526_axioms.lean`.

One pass took about an hour and a half of wall time and 2.4 CPU-hours here, half of it
the controls.
The receipts’ closer search also started from `tight-raised.json`, the same
program on the log of `threshold-raised`. The repository can be changed or deleted by
its owner: if the pin is gone, the digests above are all that identifies what this
review read.

## What Is Not Here

- The witness, the verifier, the proof text and the Lean files.
- The built verifier, the crates, the Lean toolchain and Mathlib’s cache.
- The altered witnesses.
- Any plan frozen before the runs.
  The controls the coordinator’s brief named were fixed before any run; the per-range
  controls, the two thresholds, the control on the tightest tile and the comparison of
  the verifier’s box bounds with the evaluator were added as the work went, and the
  review says which.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
