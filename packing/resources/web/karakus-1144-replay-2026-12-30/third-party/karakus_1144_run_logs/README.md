# Logs of a run of Hakan Karakuş's Lean proof (issue #1144)

**The theorem and its proof are the work of Hakan Karakuş (Boğaziçi University). Joost de Winter claims no part of them.** This folder holds only the logs of a run of his proof on another computer.

- His paper: H. Karakuş, *A counterexample to Nagamochi's scoring lemma and a new rectangle packing bound*, 2026, [arXiv:2609.37410](https://arxiv.org/abs/2609.37410)
- His Lean proof: [Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing)

Please cite his paper for the result and his repository for the Lean proof.

## What he proved

Remove one unit square from a k × k grid. The remaining k² − 1 squares still need a square of side k, even when they may be turned. For example, 8 unit squares need side 3, and 323 unit squares need side 18. Hiroshi Nagamochi stated this result in 2005. Karakuş showed that the published argument has a gap, gave a new proof, and wrote it out in Lean, a program that checks proofs step by step.

Issue [#1144](https://github.com/jlevy/squares/issues/1144) of the Squares Project asked for a run of his Lean proof.

## The run of 30 December 2026

**His proof passed every check.** His code was run unchanged at commit `07ca71838f80616c9dafb20c8385cfc28ef3f78a`.

| Step | Result | Log |
|---|---|---|
| `lake build` | Lean accepted all 102 files of his proof in 5 minutes 18 seconds. | [build.log](build.log) |
| `lake env lean verification/Axioms.lean` | His own check of the assumptions passed. | [axioms.log](axioms.log) |
| `lake env bash verification/replay.sh` | His own second check accepted all 102 files again in 3 minutes 43 seconds. | [replay.log](replay.log) |
| `lake env lean Print.lean` | This short file prints his theorems, definitions and assumptions, and applies his theorem to 8 and 323 squares. | [statements.log](statements.log) |

His theorems `minimumSide_sq_sub_one` and `minimumSide_lower` use only the three standard assumptions of Lean's mathematics library: `propext`, `Classical.choice` and `Quot.sound`.

The run used Lean 4.36.0 with Mathlib `fc4f59e577fe`, the versions that his proof asks for, on a cloud computer with two cores and 8 GB of memory. Mathlib was already compiled and was not checked again.

Claude Opus 5.6 (Anthropic) did the run and wrote `Print.lean`, at the request of Joost de Winter.

## Licence

Karakuş's Lean code is under the [Apache License 2.0](LICENSE-Karakus-Apache-2.0), which allows anyone to run it. None of his code files are copied here. The file `statements.log` shows a few lines from his code, namely the statements of two theorems and three definitions. These lines remain his and stay under the Apache License 2.0.
