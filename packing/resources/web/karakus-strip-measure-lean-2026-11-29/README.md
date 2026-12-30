# Karakuş’s Strip-Measure Formalization in Lean, Pinned 2026-11-29

This packet retains the source of Hakan Karakuş’s (Hakkush-07) Lean 4 formalization of the
strip-measure lower bound (`T-083`) and of $s(k^2 - 1) = k$ (`T-084`), at the commit
[jlevy/squares#1144](https://github.com/jlevy/squares/issues/1144) pins and `T-386`
registers. It is the source that the replay of 30 December 2026 built, whose receipts are
in [`../karakus-1144-replay-2026-12-30/`](../karakus-1144-replay-2026-12-30/README.md), and
that the verifier registry names as `V-karakus-strip-measure-lean`.

The theorems and their proofs are Hakan Karakuş’s. Nothing here was run: the files were
copied as data from a checkout at the pin. Bead `think-ga8d` owns the retention.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/Hakkush-07/square-packing> |
| Revision | `07ca71838f80616c9dafb20c8385cfc28ef3f78a`, tree `29b6fd57bb88abc606ed2e78b2d53a1f446f96b0`: “add s(k^2-1)=k paper and formalization” |
| Committed | 2026-11-29T17:50:58Z (20:50:58 `+03:00`), by Hakan Karakuş (`Hakkush-07`), one commit after the issue 1117 pin `258736fca644fadeb8b562fccb0b3fea76d844e6` |
| Licence | Apache-2.0 for Lean source, scripts and build configuration (`LICENSE`); CC BY 4.0 for manuscripts, README, proof overview and figures (`LICENSE-CC-BY-4.0`) |
| Retrieved | 2026-12-30T15:48Z, a full clone made without a checkout, then checked out at the pin |
| Pinned subtree | 123 files, 4,689,032 bytes, 103 of them `.lean`, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | 20 files, 92,036 bytes, byte-identical under [`square-packing/`](square-packing/) |
| Retained in the issue 1117 packet | 100 files unchanged since `258736fc`, 93 of them Lean modules, each named with its byte-identical copy under [`../karakus-asymptotic-lean-2026-11-29/square-packing/`](../karakus-asymptotic-lean-2026-11-29/square-packing/) |
| Pinned only | 3 files: `papers/strip-measure.pdf` (349,007 bytes) and the two README animations `docs/assets/packing-sweep.gif` (2,009,062 bytes) and `docs/assets/shrinking-square.gif` (321,169 bytes) |

The manifest is byte for byte the listing the replay made of the tree it built,
[`../karakus-1144-replay-2026-12-30/receipts/source-files.sha256`](../karakus-1144-replay-2026-12-30/receipts/source-files.sha256):
both have SHA-256 `e119addfd95ea4acbd63e7b0c07e69df5413c476086e849ace446cda684a2f32`. The
replay’s tree came from `git archive` of the pin and this packet’s from a checkout of it,
each in a directory of its own.

## Credit and AI Assistance, as the Source States Them

`square-packing/README.md` attributes the papers and the Lean formalization to Hakan
Karakuş and states: “ChatGPT assisted in developing the mathematical argument. Codex
assisted with the Lean formalization.”

## What Is Retained

Retained byte-identical at their upstream paths under `square-packing/` are the files that
define the build and the files the commit added or changed:

- **the strip-measure development**: `SquarePacking/StripMeasure.lean`, which states
  `minimumSide_lower` and `minimumSide_sq_sub_one`, and the seven modules under
  `SquarePacking/StripMeasure/` (`Profile`, `CapArea`, `TileMass`, `Sections`, `Measure`,
  `Rectangle`, `SmallBox`): 1,046 lines in the eight files;
- **the root module and the verification scripts**: `SquarePacking.lean`, which imports
  the three groups of results, `verification/Axioms.lean` with its eleven `#guard_msgs`
  assertions, six of them on `StripMeasure` theorems, and `verification/replay.sh`;
- **the build pins**: `lean-toolchain` (`leanprover/lean4:v4.36.0`), `lakefile.toml`
  (Mathlib `v4.36.0`), `lake-manifest.json` (Mathlib
  `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`) and `.github/workflows/verify.yml`; and
- **metadata and licences**: `README.md`, `CITATION.cff`, `papers/citations.bib`, `LICENSE`
  (Apache-2.0) and `LICENSE-CC-BY-4.0` (CC BY 4.0).

The other 93 Lean modules (`SquarePacking/Deficiency.lean`, `SquarePacking/WastedSpace.lean`
and everything under `Deficiency/`, `Fourier/`, `Geometry/`, `Transport/` and
`WastedSpace/`), the two earlier manuscripts, `docs/wasted-space.md`,
`docs/assets/four-copy-seam.png` and `.gitignore` are unchanged from the issue 1117 pin.
They are not copied a second time: [`acquisition/sources.json`](acquisition/sources.json)
lists each with its size, its SHA-256 and the path of the copy the issue 1117 packet
retains, and the acquisition compared the bytes. The source at this pin is therefore this
packet’s 20 files together with those 100.

`papers/strip-measure.pdf` is the author’s manuscript of the strip-measure paper as this
commit adds it. It is no part of the Lean build and is pinned by digest. The paper’s arXiv
preprint, 2609.37410v1, is archived at
[`../../papers/karakus-2026-counterexample-nagamochi-scoring-lemma.pdf`](../../papers/karakus-2026-counterexample-nagamochi-scoring-lemma.pdf);
the two files were not compared.

From `packing/`,
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source karakus-strip-measure-lean-2026-11-29 --check`
re-derives the packet against its declaration without a checkout, the named copies
included.

## Review and Replay

- The stage 4 review of 7 December 2026,
  [`docs/project/reviews/review-2026-12-07-karakus-1144-strip-measure.md`](../../../../docs/project/reviews/review-2026-12-07-karakus-1144-strip-measure.md),
  read the eight `StripMeasure` modules line by line and found no blocking defect.
- The replay of 30 December 2026 built all 102 project modules from this pin under Lean
  4.36.0 with Mathlib from its public cache, ran `verification/Axioms.lean` and
  `verification/replay.sh`, and kept its programs, receipts and two controls in
  [`../karakus-1144-replay-2026-12-30/`](../karakus-1144-replay-2026-12-30/README.md).
