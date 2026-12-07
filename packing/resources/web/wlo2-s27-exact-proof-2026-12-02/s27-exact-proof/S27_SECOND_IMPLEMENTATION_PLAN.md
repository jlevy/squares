# Second implementation on all projection trees: plan and pending text

Status: run on 2 December 2026 (15:40 to 16:31 on 8 workers): 77 of 77 trees passed, 86 of 86 covered; receipt `s27_portable_projection_all.receipt`. The pending text below has been applied to `SUBMISSION_DRAFT.md` and `S27_PROOF_STATUS.md` (counts: 48,864,540 cuts and 34,800 justified in all, with the 24 exclusion certificates).

## What the run does

`s27_spot_projections.py ENGINE_DIR --all` takes every row of every projection manifest in
`recipes_portable/` (86 trees). Nine are already covered by `s27_portable_projection_spot.receipt`,
so 77 are run, each in the same way as those nine:

1. regenerate the tree with the portable engine and require the recorded SHA-256;
2. run the patched checker `check`, which prints the pose enclosure of each tile at every `G` leaf;
3. replay the whole tree in `s27_sample_check.py` (exact Fractions, no shared code with `e1check.cpp`):
   every cut and split is applied to the pose polygons, 300 random cuts per tree are justified from
   first principles, every `E` leaf must have an empty tile, the whole tree must be consumed;
4. recompute the pose enclosure of every tile at every `G` leaf and require it to equal what the
   patched checker printed.

A tree that fails is recorded (`progress.jsonl`) and the run goes on. The receipt is written only
when all 86 trees are covered. A rerun skips the trees that passed.

The six attained certificates were already run through the same replay
(`s27_portable_sample_check.receipt`), so the run completes the second implementation's coverage of
the 92 classes outside the exclusions.

Tested on 2 December 2026 with one tree (5,6,8,19,20), the other 85 covered by a stand-in receipt:
the tree passed (424,640 cuts, 300 justified, leaf enclosures equal), the receipt was written with
86 of 86 covered, a rerun skipped the passed tree and rewrote the receipt, and a wrong digest was
recorded as a failure instead of stopping the run.

## What it does not do

- The corner test (`s27_opposite.py::check_corner`) is applied once, by the patched-checker replay,
  to the poses printed by `check`. The second implementation confirms those poses but does not
  re-implement the corner test.
- Only 300 cuts per tree are justified from first principles; all cuts are applied.
- It is Python on Python-regenerated trees from the same engine: it checks the checker, not the
  search program.

## Cost

One small tree (5,6,8,19,20; 424,640 cuts, 3 leaves): 214 s of CPU, about 450 MB. The nine trees of
the earlier spot check had 0.4 to 1.0 million cuts. For 77 trees expect about 5 to 7 CPU-hours: with
3 workers about 2 hours, with 6 workers about 1 hour. Memory was measured only on the small tree
(about 450 MB); larger trees may need more, so 3 workers need about 1.5 to 3 GB in all.

## Command

```sh
python3 -B s27_spot_projections.py ENGINE_DIR --all --jobs 8 --receipt s27_portable_projection_all.receipt
```

`ENGINE_DIR` holds the portable engine and the stock and patched checkers (`s27_verify_all.py` describes the
build). The run keeps a progress file, skips the trees that already passed on a rerun, and writes the receipt
only when all 86 trees are covered; the nine trees of `s27_portable_projection_spot.receipt` are not rerun.
On 2 December 2026 it ran from a frozen copy of the scripts, with a local wrapper that could pause and resume it.

## Text to change when the run has passed (fill in the counts from the receipt)

`SUBMISSION_DRAFT.md`, table row of `s27_sample_check.py`: replace "a sample only: 24 random exclusion
certificates and 15 of the 92 projection certificates (the six attained and nine of the 86 trees),
about 10.5 million cuts replayed and 11,700 justified from first principles" by "24 random
exclusion certificates and all 92 projection certificates (the six attained and all 86 trees), [N]
million cuts replayed and [M] justified from first principles", and add
`s27_portable_projection_all.receipt` to the receipts named.

`SUBMISSION_DRAFT.md`, limitations: replace "and the second implementation covers 15 of the 92" by
"and the second implementation covers all 92 with the sampling described above; the corner test
itself has a single implementation".

`S27_PROOF_STATUS.md`: add after the paragraph on the second implementation and controls a paragraph
that the second implementation passed on all 86 regenerated projection trees ([N] cuts, [M]
justified, leaf enclosures equal to the patched checker's, receipt named), and in "Remaining
obligations" item 2 replace "a sample of a second implementation" by "a second implementation of the
tree replay".
