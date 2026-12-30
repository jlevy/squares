# Karakuş: Replay Here of the Lean Build for Issue 1144 (T-386), 30 December 2026

This packet holds the receipts of a complete build, on this project's machine, of Hakan
Karakuş's Lean 4 formalization of the strip-measure lower bound (T-083) and of
`s(k² − 1) = k` (T-084), at the commit
[issue 1144](https://github.com/jlevy/squares/issues/1144) pins and T-386 registers.
It is the local build that the
[stage 4 review of 7 December 2026](../../../../docs/project/reviews/review-2026-12-07-karakus-1144-strip-measure.md)
left open. It also retains, as data, the logs of a third party's run of the same commit
that Joost de Winter reported on the issue the same day, and compares the two.

The theorems and their proofs are Hakan Karakuş's. Nothing here is a new result.
**The packet changes no rung.** T-386 stays at `V0`/`C1` until a records change cites an
evidence entry for this run; who does that, and by which steps, is in
[result-import.md → Stage 4](../../../campaign/result-import.md#stage-4-validate).
Bead `think-ty1k` owns the replay.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/Hakkush-07/square-packing> |
| Revision | [`07ca71838f80616c9dafb20c8385cfc28ef3f78a`](https://github.com/Hakkush-07/square-packing/tree/07ca71838f80616c9dafb20c8385cfc28ef3f78a), tree `29b6fd57bb88abc606ed2e78b2d53a1f446f96b0`, “add s(k^2-1)=k paper and formalization”, 2026-11-29T17:50:58Z, by Hakkush-07 |
| Retrieved | 2026-12-30, a full clone made without a checkout, then `git archive` of the pin into an empty directory: 123 files, 103 of them `.lean` (102 under `SquarePacking.lean` and `SquarePacking/`, and `verification/Axioms.lean`), 17,006 Lean lines |
| Source listing | [`receipts/source-files.sha256`](receipts/source-files.sha256), SHA-256 of every file; the listing's own SHA-256 is `e119addfd95ea4acbd63e7b0c07e69df5413c476086e849ace446cda684a2f32`. It was re-derived after the last run and was unchanged |
| Licence | Apache-2.0 for the Lean source, verification scripts and build configuration; CC BY 4.0 for papers, README and figures. None of the source is copied here |
| Toolchain | `lean-toolchain`: `leanprover/lean4:v4.36.0`; installed as Lean 4.36.0, commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`, Lake 5.0.0-src+611c117, by elan 4.5.0 |
| Mathlib | `lake-manifest.json`: `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (input revision `v4.36.0`); the nine packages Lake checked out are at the manifest's revisions, [`receipts/packages.txt`](receipts/packages.txt) |

## What Ran

Two phases, each one script, both read here before anything ran, as were `lakefile.toml`,
`lean-toolchain`, `lake-manifest.json`, `.github/workflows/verify.yml`,
`verification/replay.sh` and `verification/Axioms.lean`.
`replay.sh` runs Lean's `LeanChecker.replayFromImports` on each of the 102 project
modules in a fresh process and fetches nothing.

1. **Network phase**, [`programs/r1144_setup.sh`](programs/r1144_setup.sh): elan from
   GitHub's release download, the pinned toolchain from `releases.lean-lang.org`, and
   `lake exe cache get`, which checked out the nine packages from GitHub and downloaded
   Mathlib's 9,117 prebuilt files from `cache.mathlib.org`. Its environment was emptied
   to `HOME`, `PATH`, `ELAN_HOME`, the session's proxy address and its CA bundle; it
   carried no credential. Each host was tried once and none was refused, except elan's
   own self-update check, which got HTTP 403 and is not needed.
2. **Offline phase**, [`programs/r1144_build.sh`](programs/r1144_build.sh): every Lean
   command ran under `unshare -n env -i` with `HOME`, `PATH` and `ELAN_HOME` only, so
   with no network and no credential.

| Step | Command, from the source tree | Result | Receipt |
| --- | --- | --- | --- |
| Build | `lake build` | exit 0, “Build completed successfully (6136 jobs)”; 102 lines `Built SquarePacking…`, one for each project module; no warning and no error line | [`receipts/build.log`](receipts/build.log) |
| The source's axiom check | `lake env lean verification/Axioms.lean` | exit 0 with no output: all 11 `#guard_msgs` assertions hold, six of them on `StripMeasure` theorems | [`receipts/axioms-source.log`](receipts/axioms-source.log) |
| This lane's axiom print | `lake env lean programs/r1144_axioms.lean` | exit 0; output below | [`receipts/axioms-probe.log`](receipts/axioms-probe.log) |
| The source's kernel replay | `lake env bash verification/replay.sh` | exit 0; 102 lines `Replaying …`, nothing else | [`receipts/replay.log`](receipts/replay.log) |
| Instances | `lake env lean programs/r1144_instances.lean` | exit 0: `minimumSide 3 = 2`, `minimumSide 8 = 3` and `minimumSide 323 = 18` follow from `minimumSide_sq_sub_one` | [`receipts/instances.log`](receipts/instances.log) |
| Control: a `sorry` under the source's guard form | `lake env lean programs/r1144_control_sorry.lean` | exit 1, as it must: the guard reports `sorryAx` | [`receipts/control-sorry.log`](receipts/control-sorry.log) |
| Control: the replay routine on a module that does not exist | the body of `replay.sh` with `SQPACK_REPLAY_MODULE=SquarePacking.NoSuchModule` | exit 1, as it must | [`receipts/control-replay-missing.log`](receipts/control-replay-missing.log) |

Exit codes and times are in [`receipts/run.log`](receipts/run.log) and at the foot of
each log; `$WORK` in a receipt stands for the scratch directory.

| Phase | Wall | CPU (user + system) |
| --- | --- | --- |
| Packages and Mathlib cache | 61 s | 124 s |
| `lake build` | 129 s | 334 s |
| `Axioms.lean`, and the axiom print | 3 s each | 3 s each |
| `replay.sh` | 200 s | 198 s |

About 11 CPU-minutes in all on four cores, the toolchain download and the three small
runs included.

## The Theorems of Record

`#print axioms`, exactly as printed:

```text
'SquarePacking.StripMeasure.rectangle_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
'SquarePacking.StripMeasure.rectangle_bound_symmetric' depends on axioms: [propext, Classical.choice, Quot.sound]
'SquarePacking.StripMeasure.minimumSide_lower' depends on axioms: [propext, Classical.choice, Quot.sound]
'SquarePacking.StripMeasure.minimumSide_sq_sub_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'SquarePacking.StripMeasure.stripMeasure_univ' depends on axioms: [propext, Classical.choice, Quot.sound]
'SquarePacking.StripMeasure.Tile.one_lt_measure' depends on axioms: [propext, Classical.choice, Quot.sound]
```

The statements, as `#check` prints them from the built library:

```text
@SquarePacking.StripMeasure.rectangle_bound : ∀ {n : ℕ} {a b a' b' : ℝ} (P : SquarePacking.Packing (Fin n) a' b'),
  2 ≤ a → 3 ≤ b → a' < a → b' < b → ↑n < a * (b - 1) + ↑(⌈a⌉₊ - 1)
@SquarePacking.StripMeasure.minimumSide_lower : ∀ {N : ℕ},
  8 ≤ N →
    ¬IsSquare N →
      have t := 1 / 2 + √(↑N - ↑⌊√↑N⌋₊ + 1 / 4);
      t ≤ SquarePacking.minimumSide N ∧ √↑N < t
@SquarePacking.StripMeasure.minimumSide_sq_sub_one : ∀ {k : ℕ}, 2 ≤ k → SquarePacking.minimumSide (k ^ 2 - 1) = ↑k
```

with `minimumSide n = sInf {x | 0 ≤ x ∧ Nonempty (Packing (Fin n) x x)}`, a `Packing` a
family of unit squares (a centre and an angle each) whose closed tiles lie in
`[0, a] × [0, b]` and whose open tiles are pairwise disjoint; the printed definitions are
in the same receipt.

Against the register, read here and not re-derived:

- **T-083** is registered as `s(N) ≥ 1/2 + √(N − ⌊√N⌋ + 1/4)`, strictly above `√N`, for
  every nonsquare `8 ≤ N ≤ 324`. `minimumSide_lower` states both halves for every
  nonsquare `N ≥ 8`, which contains that range.
- **T-084** is registered as `s(k² − 1) = k` for every integer `k ≥ 3`, with `k = 3` to
  `18` the cases held. `minimumSide_sq_sub_one` states it for every `k ≥ 2`, which
  contains them and adds `s(3) = 2`.

That the Lean definitions of a packing mean what the register means by `s(n)` is the
finding of the reviews of issues 1117 and 1144, not of this run.

## The Scan

[`receipts/escape-scan.txt`](receipts/escape-scan.txt): over all 103 `.lean` files, zero
whole-word matches of `sorry`, `axiom`, `native_decide`, `unsafe`, `implemented_by`,
`opaque`, `extern`, `reduceBool`, `ofReduceBool`, `sorryAx`, `csimp`, `macro`, `elab`,
`syntax`, `run_cmd` and `set_option`, and none of `#eval` or `debug.skipKernelTC`.
`partial` matches four lines, each inside a doc comment (“partial derivatives”, “partial
edges”). The eight `StripMeasure` files total 1,046 lines, the review's figure.

## The Third Party's Run

On 30 December 2026 at 14:41:48Z Joost de Winter commented on issue 1144
(`issuecomment-8224397660`) that the build passes on another computer at the same
commit, and linked logs at
[JoostdeWinter/square-packing `22820b4`](https://github.com/JoostdeWinter/square-packing/tree/22820b4e3cd93b8add5eefdf805ba7b38e9d84ef/karakus_1144_run_logs).
The comment and the folder's README both say that the theorem and proof are Karakuş's,
that de Winter claims no part of them, and that an AI system did the run.
The folder's eight files are retained under
[`third-party/karakus_1144_run_logs/`](third-party/karakus_1144_run_logs/) with the
repository's MIT licence; its `SHA256SUMS` checks against all seven files it lists.
They were read from a blobless clone made without a checkout. They are a report: nothing
in them was run here, and they say what their author's machine printed.

| | This run | The third party's logs |
| --- | --- | --- |
| Commit | `07ca7183…`, by `git archive` | `07ca7183…`, printed in `build.log` |
| Lean | 4.36.0, commit `611c117b…` | the same line |
| Mathlib | `fc4f59e5…`, prebuilt from the cache | `fc4f59e577fe` by its README, “already compiled and … not checked again” |
| `lake build` | exit 0, 6,136 jobs, 102 project modules | exit 0, 6,136 jobs, the same 102 module names |
| `Axioms.lean` | exit 0, no output | exit 0, no output |
| `replay.sh` | exit 0, 102 modules | exit 0, the same 102 lines in the same order |
| Axioms of `minimumSide_sq_sub_one`, `minimumSide_lower`, `rectangle_bound` | `[propext, Classical.choice, Quot.sound]` | the same |
| Statements of the two corollaries | as above | the same, printed under `open SquarePacking` |
| Machine and time | 4 cores; build 129 s wall, replay 200 s | 2 cores, 8 GB; build 318 s wall, replay 223 s |

No difference was found beyond machine, timing, and what each side printed in addition:
this run prints `rectangle_bound`'s statement and three more axiom lines, and adds the
scan and two controls; theirs prints the three definitions and proves the instances at 8
and 323, which this run repeats with 3.

## Trust Boundary

Computationally verified here: Lean 4.36.0's elaborator and kernel accepted all 102
project modules built from source at the pin, and `LeanChecker` re-checked each module's
declarations in the kernel. Mathlib and the other eight packages were not rebuilt: their
compiled files came from Mathlib's public cache for the pinned revision and are trusted
as that cache serves them, as in the replay of issue 1117. The elan and Lean downloads
were not checked against a published digest; the Lean binary reports the commit the
toolchain file names. A single run on one machine; no second proof checker ran.
