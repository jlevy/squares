# Blind Stage 4 Review Plan: Issue 1278 (Joost de Winter, Eleven Upper Bounds at n = 343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000)

**Lane:** `lane-r1278` (bead `think-uq5s`). **Frozen:** 2026-12-16 UTC, before cloning
`JoostdeWinter/square-packing` and before opening any file of it.

## 1. What Was Read Before This Freeze

- Issue 1278's title, body and comment count (zero comments), kept as
  `programs/issue-1278.json`.
- `git ls-remote` of `https://github.com/JoostdeWinter/square-packing`: `main` is at
  `52aabe548c21d02b9b0641a447d71b437c7c0aca`. No object of the repository was fetched.
- This repository on `main` at `22987ee03e`: `AGENTS.md`, the stage 4 section of
  `packing/campaign/result-import.md`, `packing/witnesses/witness.schema.yaml`,
  `sqpack.witness.exact_verify` and `check_witness_semantics`, the docstring of
  `devtools.contraction_margin`, `packing/storage/published-partitions.yaml`, the reviews
  of 15 December 2026 of issues 1269, 1270 and 1271 with the README of the 1271 packet,
  and the frozen plan of the 1243 packet with the first 60 lines of its `r1243_exact.py`
  (imports, a token pattern and a `Square` dataclass). No other earlier checker was read.

Not read: any file of the source repository, its checkers (`verify.py`, `check.py`), its
witnesses, its READMEs, and any other review of issue 1278 (none exists on `main` or on a
pushed branch).

## 2. Claims Under Review

Issue 1278 asks for eleven upper bounds, stated as 12-place values rounded upward, and
compares them with "the SquareMath values of 16 December 2026":

| n | Issue "current bound" | Issue "new bound" | Issue decrease |
| ---: | ---: | ---: | ---: |
| 343 | 18.975591643489 | 18.973352742316 | 0.002238901173 |
| 421 | 20.972343395807 | 20.969502679609 | 0.002840716198 |
| 556 | 23.995464334033 | 23.991916564342 | 0.003547769691 |
| 707 | 26.995125145432 | 26.993335579635 | 0.001789565798 |
| 735 | 27.600242285315 | 27.598709869299 | 0.001532416016 |
| 876 | 29.993357709440 | 29.989275671722 | 0.004082037718 |
| 912 | 30.691901097052 | 30.687995153017 | 0.003905944036 |
| 937 | 30.999751329243 | 30.993109385810 | 0.006641943434 |
| 978 | 31.750669548138 | 31.748913583427 | 0.001755964712 |
| 999 | 31.995043162713 | 31.994506042776 | 0.000537119937 |
| 1000 | 31.996998725105 | 31.996913641177 | 0.000085083929 |

Stated sources: folders `pinwheels_dec16` (343, 421, 556, 707, 876, 937, 999, 1000) and
`n735_n912_n978` (735, 912, 978), with `Witness/v2` files under `witnesses/`. Stated
derivations and credits are recorded as read and decided by nobody in this lane.

## 3. Hypotheses, Decided in Exact Rational Arithmetic

For each count `n`, the file proves `s(n) <= S` iff all of:

- **H1 (custody).** The bytes are those of the pinned commit; byte length and SHA-256
  recorded. The issue states no digests, so this pins and compares nothing.
- **H2 (shape and count).** The document is a `Witness/v2` with rational scalars; `n`
  equals the count named by the issue and the number of entries of `squares`; ids are
  unique.
- **H3 (unit squares).** Each square is an exact unit square: for `corners`, four edges
  of squared length 1, consecutive edges orthogonal, closed, nonzero orientation; for
  `center-basis`, `c^2 + s^2 = 1` exactly, corners `centre +/- u/2 +/- v/2`.
- **H4 (containment).** Every corner lies in `[0, S]^2` (`lower-left` origin) exactly.
- **H5 (disjoint interiors).** Every unordered pair has disjoint interiors, decided by
  two predicates that share only the corners: Method A, the separating-axis test on the
  four edge normals of the pair; Method B, exact Sutherland-Hodgman clipping and exact
  twice-area of the intersection. A pair is skipped only when its exact axis-aligned
  bounding boxes are separated along x or y, which is itself an exact separating axis.
  Zero disagreements required.
- **H6 (the stated value).** `S <= D12`, `D12` the issue's "new bound"; also whether
  `D12` is the exact 12-place ceiling of `S`.
- **H7 (against the register).** `S < R_n` exactly, `R_n` the exact side of the standing
  witness of the published partition pinned on `main`
  (`corpus/n-325-1024/witnesses/v1`, `tree_sha256 c1f5c787...`), each standing witness
  held to its `_receipt.json` digest and itself verified by Route 1. The margin
  `R_n - S` is reported exactly, and `ceil12(R_n)` is compared with the issue's "current
  bound" column. Where `packing/frontier/source-coverage.yaml` holds a
  beyond-horizon row at the count, it is reported beside it.

Route 1 is this repository's `sqpack.witness.load_witness` and
`exact_verify(..., rational_backend="gmp")` over all pairs. Route 2 is this lane's
clean-room `programs/r1278_exact.py` (standard library only, PyYAML excepted for
parsing), frozen with its self-tests before any object of the source is fetched. The two
must agree exactly on `S`, the least wall clearance and the least pair gap.

Option D (`think-b0w5`): `devtools.contraction_margin --no-routes` on each standing
witness `--against` the new one, reporting `within_margin`. `devtools.measure_identity`
against the standing witness where time allows. These are measurements; the lane decides
no kind and no credit.

## 4. Controls (`programs/controls-plan.json`)

Synthetic self-tests `K0a`-`K0g` run before the freeze of the checker. Subject controls
`K1`-`K4` run on all eleven witnesses on Route 2 and on Route 1, each required to be
refused by both: tightest pair pushed `1e-30` past contact; box shrunk `1e-30` below the
greatest corner extent; one corner moved by `1e-30`; last square replaced by a copy of
the first.

## 5. Not Done by Design

- The author's checkers are read after Route 2 has decided, and are not run: the brief
  of this lane forbids running anything of the clone.
- No registry, `result-requests.yaml` or `intake-watch.yaml` is edited; nothing is
  registered; credit, licence acceptability and kind are listed as owner questions.
- Side-only Kaggle leaderboard figures quoted by the issue are read only.

## 6. Budget

Two hours wall. Route 1 at `n = 1000` tests 499,500 pairs; the 1271 review measured 53 s
at `n = 908`. Whole lane expected under one CPU-hour, far under the 40 CPU-hour cap.
