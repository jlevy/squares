# Stage 4 Review of jlevy/squares#1552 at `4dac0f8`: Programs and Receipts

Lane `lane-r1552` (bead `think-ffk2`, 2 January 2027). This packet holds the programs
and receipts of the stage 4 review of issue 1552, “Explicit 12.5 x^(3/5) waste bound,
rational two-angle 20 k^(2/3) bound, and 1,000-packing Lean 4 archive”, by Don Yin and
Shengyuan Cai, at
[Don-Yin/squares-in-squares@4dac0f86](https://github.com/Don-Yin/squares-in-squares/tree/4dac0f862c094fe36a9da6ce227bb060007c2956).
The review is
[review-2027-01-02-yin-cai-1552-waste-bounds-and-archive.md](../../../../docs/project/reviews/review-2027-01-02-yin-cai-1552-waste-bounds-and-archive.md).

**No file of the source and no build product is kept here**: no packing, no Lean file,
no table of the source.
The source’s `LICENSE-CODE` is Apache-2.0 for code and Lean, and its `LICENSE-DATA` is
CC BY 4.0 for data “except where external baseline rows are explicitly attributed to
their original public authors in `data/PROVENANCE.csv`”; 672 of the 1,000 packings are
such rows. Retaining any of it belongs to stage 2. The receipts hold the SHA-256 of each
of the source’s 1,081 files, exact sides, verdicts and printed statements, and the
programs are this lane’s own.

## Source and Pins

| Item | Value |
| --- | --- |
| Source | `https://github.com/Don-Yin/squares-in-squares`, commit `4dac0f862c094fe36a9da6ce227bb060007c2956` (tag `v1.0.0`), tree `5fed92b8c09b38cdac655fb311ec565279504c0b`, no parent, 2027-01-02T01:30:18Z |
| Files | 1,081, listed in `receipts/source-files.sha256.gz`; the unpacked listing has SHA-256 `9d8607f6e0be96da446e259b55de981bc00003e19210f99c7976ffdf6a88d7f7`, and every file was checked against it again after the last Lean run and was identical |
| Later commit | `00a0cf44a210dfdc50a3e62af7d01a21b3e70642` (tag `v1.0.1`, 02:41:44Z), read as a diff; its one changed Lean file was built and the pin restored (`receipts/v101-run.log`) |
| Toolchain | `leanprover/lean4:v4.37.0-rc1` (commit `0b77e12952ad39077d80d8bd6b66d601f225c321`), Lake 5.0.0, elan 4.5.0 (tarball SHA-256 `797beeb1244d07a6887942f85b32b5c03339c5a69adbb24ffa6ca747eb6bd5e4`) |
| Mathlib | `31ce06eaadf4a200c0e1407c5f10953cf606b8f8`, with its prebuilt cache (9,133 files); eight more packages at the revisions of the source’s `lake-manifest.json` (`receipts/setup.log`) |
| Definitions compared | `evand/square-packing` at `9f54954265a209a6abab9463cccd459252ea8108`: `lean/Sqpack/Spec.lean` (SHA-256 `e0d7e506…d564a0`) and `lean/Sqpack/Conjectures.lean` (`51eb4edc…bd5b95`) |
| This repository | `main` at `8ca0098690`; the published partition `corpus/n-325-1024/witnesses/v1`, manifest SHA-256 `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`, 749,613 bytes, fetched 2027-01-02T03:52:41Z |
| Hosts used | `github.com`, `releases.lean-lang.org` and Mathlib’s cache for the build; `storage.googleapis.com` for the manifest; `api.github.com` for the issue of this repository; `doi.org`, once, answered HTTP 429 from `zenodo.org` and not repeated |

## What Ran

Lean steps ran offline (`unshare -n`, `env -i`) on two cores after one network phase.
The Python programs ran from `packing/` with the project interpreter and `-I`.

| Program | What it does | Receipt |
| --- | --- | --- |
| `r1552_setup.sh` | network phase: elan, the toolchain, the nine packages, Mathlib’s cache | `setup.log` |
| `r1552_build.sh` | `lake --wfail build` of one package, offline | `build-lean.log`, `build-lean-asymptotic.log`, `build-run-*.log` |
| `r1552_probe.sh` | runs the Lean probes, the controls and `leanchecker` on every module | `probe-*.log`, `replay.txt`, `replay-core.txt` |
| `r1552_axioms.lean` | axioms of 81 named theorems | `axioms.txt` |
| `r1552_all_axioms.lean`, `r1552_all_axioms_core.lean` | every constant of each package: counts by module, flags, union of axioms | `all-axioms.txt`, `all-axioms-core.txt` |
| `r1552_statements.lean` | 40 statements, 12 again with numeral types shown, 42 definitions | `statements.txt` |
| `r1552_instances.lean` | 17 theorems of this review derived from the source’s | `instances.txt` |
| `r1552_control_sorry.lean`, `r1552_control_witness.lean` | the Lean controls and the bisection for the least accepted side at 72 | `control-sorry.txt`, `control-witness-*.txt` |
| `r1552_v101.lean`, `r1552_v101.sh` | the one changed file of `00a0cf4`: build, statements, replay, restore | `v101-run.log`, `v101-build.log`, `v101-restore-build.log`, `v101-statements.txt` |
| `r1552_archive_read.py` | all 1,000 packings through the `kaggle-csv` adapter: digests, exact side, the table’s row | `archive-read.jsonl.gz` |
| `r1552_against_main.py` | each exact side beside the case record, the partition, the register, the dated rows and the queued claims | `against-main.json.gz` |
| `r1552_check.py`, `r1552_queue.sh` | one count decided on both exact routes, with gross and sharp controls; a worker that takes a list | `runs/nNNNN.jsonl` |
| `r1552_lean_witnesses.py` | the 30 tile lists read from the Lean files as text and decided on both exact routes | `lean-witnesses-checked.json` |
| `r1552_summarize.py` | collects the above | `summary.json`, `below-main.tsv`, `exact-checks.tsv`, `tables.md` |
| `r1552_arithmetic.py` | the strip’s gain and the thresholds, in exact rationals | `arithmetic.txt` |

## Reading the Receipts

- **`runs/nNNNN.jsonl`**: the first line is the reading (digest of the aggregate file,
  digest of the count’s rows, the exact side as a fraction and rounded up at 12 places).
  Each later line is one job: `positive`, a gross control, or a sharp control with its
  verdict at contact and $10^{-30}$ past it.
  `exact_verify_passed` and `independent_passed` are the two routes.
  The first sharp lines at 72, 229 and 266, which cut each rational at 44 characters,
  are in `superseded/`; the reruns in `runs/` carry the values as floats too.
- **`below-main.tsv`**: every count at which the archive’s exact side is below what this
  checkout holds: the tier the table gives, both sides, the margin, the holder on
  `main`, the least side a queued claim states, and whether the count was decided here.
- **`against-main.json.gz`**: all 1,000 rows, with the relation to `main` and how
  `main`’s side was read.
  A side that `main` holds in algebraic form is read at its decimal value, with the
  width of that reading; no archive side lies within a width.
- **`archive-read.jsonl.gz`**: per count, the SHA-256 of the JSON file and of the
  count’s CSV rows. No coordinate is kept.
- **Paths** in the logs are rewritten: `$S` is the lane’s scratch directory.

## Cost

| Part | CPU |
| --- | ---: |
| Toolchain, packages and Mathlib’s cache | 120 s |
| The two builds at the pin | 630 s |
| Kernel replay of 45 modules | 323 s |
| Probes, instances and Lean controls | about 120 s |
| The one file of `00a0cf4`, built and restored | 290 s |
| Reading 1,000 packings and comparing with `main` | about 80 s |
| The 30 Lean tile lists on the exact routes, run twice | 372 s |
| The exact checks and controls of the archive | 4,653 s |
| The first runs of the sharp controls, superseded | 306 s |
| **Total** | **6,894 s, 1.9 CPU-hours** |

## Reproduction

```bash
S=/path/to/scratch; P=$PWD/packing/resources/web/yin-cai-1552-review-2027-01-02/programs
git clone --no-checkout https://github.com/Don-Yin/squares-in-squares $S/clone/repo
mkdir -p $S/clone/pin $S/work/src
git -C $S/clone/repo archive 4dac0f862c094fe36a9da6ce227bb060007c2956 | tar x -C $S/clone/pin
cp -r $S/clone/pin/. $S/work/src/
bash $P/r1552_setup.sh $S/work                      # network
bash $P/r1552_build.sh $S/work lean                 # offline from here
bash $P/r1552_build.sh $S/work lean-asymptotic
bash $P/r1552_probe.sh $S/work $P $S/out axioms statements instances control-sorry \
  control-witness replay core
bash $P/r1552_v101.sh $S/work $S/clone/repo $P $S/out

cd packing
D=$S/clone/pin/data
.venv/bin/python -I $P/r1552_archive_read.py $D $S/out/archive-read.jsonl
.venv/bin/python -I $P/r1552_against_main.py $S/out/archive-read.jsonl MANIFEST_JSON \
  $S/out/against-main.json
.venv/bin/python -I $P/r1552_check.py $D/packings_1_to_1000.csv $S/out/runs positive 229 238
.venv/bin/python -I $P/r1552_lean_witnesses.py \
  $S/clone/pin/lean-asymptotic/SquarePackingAsymptotic $S/out/against-main.json \
  $S/out/lean-witnesses-checked.json check
.venv/bin/python -I $P/r1552_summarize.py $S/out/against-main.json $S/out/runs \
  $S/out/lean-witnesses-checked.json $S/out/sum
.venv/bin/python -I $P/r1552_arithmetic.py
```

`MANIFEST_JSON` is the manifest of the published partition
`corpus/n-325-1024/witnesses/v1`, which `r1552_against_main.py` checks against its
pinned digest. A positive check costs about 0.6 ms of CPU per pair of squares on both
routes together: 15 s at 229, two minutes at 626, five at 1,000.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
