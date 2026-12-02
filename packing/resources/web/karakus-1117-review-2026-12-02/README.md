# Blind Stage 4 Review of jlevy/squares#1117: Programs and Receipts

Lane r1117 of the intake pass of 2 December 2026 (bead `think-xmjq`). This packet holds
the plan, the frozen statement audit, the Lean probes, bridge and controls, the
receipts of the build and of the source's own checks, and a small program that tests
the manuscripts' elementary steps, for a blind stage 4 review of Hakan Karakuş's two
asymptotic lower bounds: $W(k + \tfrac12) = \Omega(k^{3/5})$ and
$c^*(k) = \Omega(k^{3/8})$, each a Lean 4 theorem. The review itself is
`docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md`.

The source is read as data at
[Hakkush-07/square-packing `258736fc`](https://github.com/Hakkush-07/square-packing/tree/258736fca644fadeb8b562fccb0b3fea76d844e6).
None of its files is copied here: retention is the import lane's. Its Lean source is
Apache-2.0 and its manuscripts CC BY 4.0, by its README; the frozen audit and the review
quote the two theorem statements and name its definitions, with this attribution.
`programs/source-tree.txt` is `git ls-tree -r` at the pin and
`programs/source-files.sha256` the SHA-256 of its 114 files.
`programs/issue-1117.json` and `programs/issue-1117-comments.json` are the issue and
its one comment as the REST API returned them at 09:08 UTC on 2 December.

## Programs

Every program is this lane's own. The Lean files import the source's library and are
compiled against a build of it; the Python program imports nothing but the standard
library.

| Program | Frozen with | What it does | Decides |
| --- | --- | --- | --- |
| `programs/review-plan.md` | the plan | the two claims in the record's definitions, the checks, the verdict vocabulary | nothing |
| `programs/lean/Probe.lean` | the findings | `#check` of both theorems as written, with numeric types, and with every implicit argument; `#print` of the twelve definitions in their statements; `#print axioms` of the two theorems and of three more | the axiom receipt |
| `programs/lean/Bridge.lean` | the findings | defines a packing with no definition of the source and derives claims A and B for it from the source's theorems | that the claims hold for packings as the record defines them, given the source's theorems |
| `programs/lean/BridgeConverse.lean` | after the findings | the converse: `Packs n x` holds exactly when a `Packing (Fin n) x x` of the source exists, and the `k × k` grid is a `Packs` | that the review's definition is equivalent to the source's and not empty |
| `programs/lean/ProbeTilted.lean` | the findings | one square at $45°$ as a packing of the source's definition in side 2 | that rotation is not excluded |
| `programs/lean/ControlTwin.lean` | the findings | both statements restated and closed by the theorems' terms; must compile | nothing: the twin of the controls |
| `programs/lean/ControlAExponent.lean`, `ControlASide.lean`, `ControlBExponent.lean`, `ControlBQuantity.lean` | the findings | one mutation each; must be refused as a type mismatch | nothing: controls |
| `programs/lean/ControlSorry.lean` | the findings | both statements by `sorry`; must print `sorryAx` | nothing: a control of the acceptance rule |
| `programs/r1117_lean_replay.sh` | the findings | the Lean replay as one script: clone, toolchain, cache, build, probes, the source's checks | nothing by itself; consolidated after the runs and not re-run as a whole |
| `programs/r1117_manuscript_checks.py` | the findings | tests M1 to M6 of the manuscripts' elementary steps, with four controls | nothing about the theorems |

## Receipts

| File | What it is |
| --- | --- |
| `receipts/setup.log`, `receipts/cache-get.log` | elan, the toolchain, Lake's fetch of the nine packages, and the Mathlib cache step (9,116 archives already on the machine, none downloaded) |
| `receipts/packages.txt` | each package's checkout against the manifest and against Mathlib's own manifest |
| `receipts/build.log` | `lake build`: 94 project modules, exit 0, with wall and CPU time |
| `receipts/probe.out` | the elaborated statements, the definitions and the axiom lists |
| `receipts/Bridge.out`, `receipts/BridgeConverse.out`, `receipts/ProbeTilted.out` | the bridge's two statements and their axioms; the converse's axioms; the tilted probe's axioms |
| `receipts/Control*.out` | each control's output |
| `receipts/source-checks.log` | the source's `verification/Axioms.lean` and `verification/replay.sh`, as published |
| `receipts/lean-closure-summary.txt` | the totals of `devtools.lean_closure` at the pin for the two theorem modules, and the digest of the full receipt, which is not committed (see the file) |
| `out/manuscript-checks.json` | the Python program's output |

In the receipts, `$WORK` stands for the scratch directory of the toolchain and the
build, `$PACKET` for this directory and `$SCRATCH` for the session's scratch root; the
paths were replaced after the runs and nothing else was edited.

## Freeze Protocol

1. The plan was written from the issue's text alone and pushed with its digest
   (`frozen/plan-frozen-digest.txt`, 09:09:24Z) before the source was cloned.
2. The statement audit (`frozen/statement-audit.md`) read the build files, the two
   theorem files and the two files holding every definition in their statements, and
   was frozen and pushed (`frozen/statement-audit-frozen-digest.txt`, 09:13:59Z) before
   any proof file, manuscript or README was opened. It miscounts the Lean files as 100;
   there are 95.
3. The build, the probes, the controls and the source's checks ran, and both
   manuscripts were read.
4. The findings were frozen with every receipt
   (`frozen/review-2026-12-02-karakus-1117-asymptotic.frozen.md` and
   `frozen/findings-frozen-digests.txt`, 09:42:17Z) before the review document was
   written.
5. After that freeze one file was added and run, `programs/lean/BridgeConverse.lean`
   with `receipts/BridgeConverse.out` (`frozen/after-freeze-digests.txt`). No frozen
   file was changed, so `r1117_lean_replay.sh` does not name it; it runs like the other
   Lean files, `lake env lean $R/programs/lean/BridgeConverse.lean` from the built tree.
6. One file the findings freeze lists was then removed: `receipts/lean-closure.json`.
   The hosted test `tests/test_lean_closure.py` binds every committed closure receipt
   under `resources/web/*/receipts/` to modules retained under `resources/web`, and this
   review retains none of the source. Its digest stays in the freeze list, the tool
   reproduces its bytes, and `receipts/lean-closure-summary.txt` holds its totals.

Verify a freeze from this directory:

```bash
cd packing/resources/web/karakus-1117-review-2026-12-02
sha256sum -c --ignore-missing frozen/plan-frozen-digest.txt \
  frozen/statement-audit-frozen-digest.txt frozen/findings-frozen-digests.txt \
  frozen/after-freeze-digests.txt
```

## Reproduction

From the repository root, with an empty scratch directory `$W` outside any repository
(about 11 GB) and network access to github.com, releases.lean-lang.org and
cache.mathlib.org:

```bash
R=$PWD/packing/resources/web/karakus-1117-review-2026-12-02
sh $R/programs/r1117_lean_replay.sh $W $R      # about 15 CPU-minutes on two CPUs
packing/.venv/bin/python3 -I $R/programs/r1117_manuscript_checks.py \
  > $R/out/manuscript-checks.json
cd packing && uv run --frozen --all-extras --group dev python -m devtools.lean_closure \
  $W/repo --commit 258736fca644fadeb8b562fccb0b3fea76d844e6 --root . \
  SquarePacking.WastedSpace SquarePacking.Deficiency \
  --source-url https://github.com/Hakkush-07/square-packing \
  --json $W/lean-closure.json      # SHA-256 8cfa6df8…90f5b7, not committed
```

Expected: `lake build` exits 0 over 94 project modules; `Probe.lean` prints
`[propext, Classical.choice, Quot.sound]` five times and once more for
`minimumWaste_integer`; `Bridge.lean`, `BridgeConverse.lean` and `ProbeTilted.lean` exit 0 with the same
three axioms; the four mutation controls exit 1 with `Type mismatch`; `ControlSorry.lean`
exits 0 and lists `sorryAx`; the source's two checks exit 0.
