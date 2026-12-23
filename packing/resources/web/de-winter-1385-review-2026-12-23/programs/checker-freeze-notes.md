# Lane r1385: Notes for the Checker Freeze

Written on 23 December 2026, after the plan freeze (`frozen/plan-frozen-digests.txt`,
commit 729ab0b2bd) and before any program of the source was opened or run.

## What Was Read Between the Two Freezes

The source is JoostdeWinter/square-packing at commit
`f6ec49eba0703723670319d6638c524e2d33e554` (the head of `main` when cloned; the issue
links `blob/main` and names no commit). Its `attachments/exact-sides-30.zip` (git blob
`2b4aa960ae1a0f9305ca24ed292aa4fb03856d43`, 3,201,036 bytes, SHA-256
`adeb0fed762b70f1116187611df4e6ce9267aa89791064979a03ade65c8cb643`, as the upstream
`attachments/SHA256SUMS` lists it) was unpacked into a fresh directory.

Read, as data and prose: `README.md`, `PROOF.md`, `FORMULAS.md`, `CREDITS.md`,
`sides.csv`, and the data files (`systems/root*.json` and `.txt`, `systems/formulas.json`
keys, `earlier/systems/root*.json`, `three/root*.json`, `three/equations*.txt`,
`three/reduction.json` keys, `earlier/pinwheels/root*.json` and `equations*.txt`,
`earlier/bands/n*.json` and `n*-full.txt`). The `.txt` files of the pinwheel and band
rows carry the output lines of the source's own programs (PASS lines and intervals);
those lines were seen and are not used.

Not opened: every `.py` file of the archive (`check.py`, `second_check.py`, `quick/`,
`systems/`, `three/check.py`, `earlier/bands/`, `earlier/pinwheels/check.py`) and the
`quick/trial*.json` suggested inverses.

## What This Freeze Adds

- `r1385_source.py`: the adapters. `coords` computes every square from the source's
  stored solution by the formulas of `PROOF.md` and (S1) compares it with the house
  witness under the eight symmetries, then (S2) hands it to the frozen
  `r1385_rebuild.analyse`, so the contact system is rebuilt by this lane from the
  source's configuration alone. `system` (S3) runs the frozen Krawczyk test on the
  source's own equations and stated box, (S4) evaluates the printed formula in intervals
  and (S5) encloses the multipliers of the side system. `pins` reports the derivatives
  of the side with respect to the coordinates the rebuilt system holds fixed.
- `r1385_coverage.py` (S6): the audit of the counts below 325 on `main`.
- `run-source.sh`: the sweep.

The five pinwheel formulas are transcribed by hand from the LaTeX of `FORMULAS.md` into
`PINWHEEL_FORMULAS`; the other 24 are parsed from its `N =`, `D =` and `u =` lines. The
two band rows (127, 299) are left in determinant form by the source and their formulas
are not evaluated here. The scale of the multipliers stored at 306 is not stated in the
notes; the adapter takes the power of ten at which the stored point is a near zero of
the equations, and the Krawczyk test then decides.

## Development Runs Before This Freeze

The adapters were run on the source's data while they were written (31 rows, about 9
CPU-minutes). Those runs fixed three reading errors: the trailing `= 0` of the pinwheel
equations, the unstored tangent `T0 = 0`, and the working precision at 132, whose box
radius is 1e-330. The receipts in `receipts/` are from runs made after this freeze.

## What Changes After the Source's Programs Are Read

Nothing in `programs/`. The replay of the source's programs is recorded under
`receipts/source-replay/`, and anything learned from reading them is written in the
review as read, not as a check of this lane.
