# Lane r1228: Plan and Controls, Written Before Any Program of the Source Was Read

Blind stage 4 review of jlevy/squares issue 1228 (“improved lower bound s(37) > 6.5 and
a general result”, filed 2026-12-12T21:58:30Z by the account `Hakkush-07`, Hakan
Karakuş), import bead `think-rm6v`, intake epic `think-gvta`. Source:
`Hakkush-07/square-packing` at `f87a04859c27c63857464c8253254f3d59316ed0`.

Written at 2026-12-13 about 04:45 UTC, on `main` at `0c7c343063`.

## What Was Read Before This Plan

- The lane’s brief; `AGENTS.md`; `packing/campaign/result-import.md`, stage 4;
  `epistemics.md`, “Every Run’s Code Is Kept”, “Review Records” and “Significance and
  Novelty”.
- Issue 1228’s body (no comments at the read), retained beside this plan as
  `issue-1228.json`; issue 1222’s body, retained in the packet of its own review.
- The triage of both issues: their entries in `packing/campaign/result-requests.yaml` of
  the triage worktree, and the notes of beads `think-rm6v` and `think-5rod`.
- On `main`: the review of issue 1214 and its packet layout (the precedent this lane
  copies in shape); the packet of the review of issue 1185 in full (README, `plan.md`,
  `r1185_common.py`, `r1185_decide.py`, `r1185_bnb.c`, `r1185_cover.py`, the receipts’
  costs) and its entry `V-de-winter-1185-review-slit-bnb` in `verifiers.yaml`; the
  frontmatter of `packing/frontier/n-027.md`, `n-115.md`, `n-116.md` and `n-163.md`;
  the rows of T-375’s `claims-final.csv` at the counts of the two issues.
- From the source at the pin, as data and prose only: the paper
  `papers/how-little-can-half-a-unit-cost.tex` in full; `README.md`, `PROVENANCE.md` and
  `inputs.txt` of `verification/external/square-packing/`; the shapes, headers and first
  rows of the fifteen measures and of `field8.txt`, `field16.txt` and `survey.csv`, and
  the wall array of `field8.txt`; the Lean files `verification/Signatures.lean` (to line
  80) and `SquarePacking/Finite/Measure.lean`, `Periodic.lean`, `Envelope.lean`,
  `Clamping.lean`, `HalfIntegers.lean` and `Rectangles.lean`.

**Not read:** `coverage.cpp`, `wall.cpp`, `periodic.py`, `finite.py`, `geometry.py`,
`verify.py`, `verify.sh`, the workflow `.github/workflows/verify.yml`, and every other
program of the source. They stay unread until the findings are frozen.

**Facts already visible as data.** A clone made without a checkout gives the 53 files
the triage pinned, and all 53 match its blob ids, sizes and SHA-256 digests (the bead
note says 56; its own enumeration counts 53). The fifteen measure files have one header
`n F total` and rows of five rationals; `field8.txt` has 42 rows of 42 entries then 42
rows of 8, and `field16.txt` 116 rows of 116 then 116 of 16.

## The Claims and What Each Rests On

The issue’s claims, by the triage’s keys:

1. `n37-strict`: $s(37) > 13/2$.
2. `finite-strict-bounds`: $s(n) > L$ at fourteen further counts from local measures.
3. `half-integer-theorem`: $s(k^2 + k - 5) > k + 1/2$ for every $k \ge 6$; for
   $6 \le k \le 11$ by six of the measures, for $k \ge 12$ by `field8.txt`.
4. `half-integer-gain`: $s(k^2 + k - 5) > L + 1/(84L)$, $L = k + 1/2$, $k \ge 16$, by
   `field16.txt` and the wall envelope.
5. `deletion-entries` and `border-entries`: twenty bounds by monotonicity and by the
   integer border of issue 1222.

The release-only keys (rectangles, $7/16$ and $W(9.9)$, the grid threshold, the slicing
estimate, the Goebel obstruction) are read; only the rectangle statement shares the
periodic argument, and the others are noted, not decided.

For a finite measure the bound $s(n) > L$ follows from these hypotheses:

- **M1.** The file read is the file at the pin.
- **M2.** It parses strictly: header `n F total`, rows `x0 y0 x1 y1 m` with
  $0 \le x_0 < x_1 \le F$, $0 \le y_0 < y_1 \le F$, $m > 0$.
- **M3.** The density is $\sum_{\text{rows}} \sum_{g \in D_4} (m/8)\,\mathbf 1_{gR}/\lvert R\rvert$
  on the frame $[0, F]^2$, zero outside; its total is the sum of the row masses.
- **M4.** That total equals the header and is below $n$.
- **M5.** The board $[(F - L)/2, (F + L)/2]^2$ is concentric with the frame.
- **M6.** Every closed unit square inside the board, at any angle, has mass at least 1.

Then $n$ tiles with disjoint interiors would carry mass at least $n$ in a board whose
mass is at most the total, so $P(L) < n$, and attainment gives $s(n) > L$.

For $k \ge 12$ the paper’s chain is:

- **P1.** The arrays: nonnegative integers in units of $10^{-10}$; the corner array is
  symmetric; each wall row is invariant under reversal; one wall period has mass exactly
  $T$; the corner sum is the tabulated one; $\sigma = 4(T^2 - m_C - R^2\beta)$ is the
  tabulated saving; $\sigma_8 > 21/4$, $\sigma_{16} > 23/4$.
- **P2.** The assembled density on an $a \times b$ board has total $ab - \sigma$.
- **P3.** Every legal tile meets no band, one band, or two adjacent bands, and the
  corner and wall tests bound the assembled density from below in their regions.
- **P4.** The corner test: every tile with centre in $[H(u), T + 3/4]^2$ has mass at
  least 1 under the corner, its two walls, unit density beyond and one supplement.
- **P5.** The wall test, by branch and bound for $q \ge 0.0075$ and by the first-moment
  inequality of Section 5 for $0 \le q \le 1/100$, with $E_i \ge 0$ at every row and
  the last row, or three rows, of the wall array at least 1.
- **P6.** Integrality: $N < ab - 21/4$ gives the stated counts.
- **P7.** For the gain: the clamping, the shift count, the envelope bound
  $B = 649050539567/32000000000$, and the final inequality.

## What This Lane Will Decide With Its Own Programs

All programs are written in this lane, run under CPython 3.14.7 (`packing/.venv`) with
`-I`, and read the source’s files as data from copies outside the clone.

- **`r1228_data.py`** (exact, standard library): M1 to M5 for the fifteen measures (row
  counts against the paper’s table, totals against the headers, $n$ minus total, the
  frame against the excluded side from the paper and from `inputs.txt`); P1 for both
  fields; $E_i$ at every row and which rows are zero; which wall rows are at least 1;
  the envelope $B$ recomputed from the paper’s definition and compared exactly; P6 and
  P7 as exact arithmetic, the shift count $1 + (L + d - 1)/0.977 < 1.025L$ for every
  $L \ge 16.5$, and every claimed bound of the issue from its rule.
- **`r1228_assemble.py`**: the density of P2 built from the arrays on concrete boards
  (field8 at $12.5^2$, $13.5^2$ and $12.5 \times 13.5$; field16 at $16.5^2$ and
  $16.5 \times 17.5$) as exact rectangles; its total against $ab - \sigma$ and its
  central density, exactly. Then **probes**, which decide nothing: tile masses by float
  quadrature at random poses and after local descent, and the lowest evaluated exactly
  by polygon clipping. A probe below 1 would be a counterexample; none above 1 proves
  anything.
- **The finite measures through the r1185 checker** (`V-de-winter-1185-review-slit-bnb`,
  clean-room with respect to de Winter’s `gram.cpp`, from which the source’s
  `coverage.cpp` is adapted). Its four programs are copied byte for byte into this
  packet. `r1228_r1185_adapt.py` writes each measure as an r1185 field on the frame
  $[0, F]^2$; for $F = L$ the r1185 driver runs unchanged, for $F < L$ (42, 65, 83, 105)
  with its own `--pad (L - F)/2`, and for $F > L$ (67) a crop to the board, the one new
  code path, in `r1228_r1185_adapt.py`. Run at 37 first and timed; the others run if the
  total stays within about one CPU-hour of this lane’s own checks, on at most two
  workers; otherwise they are priced in a validation block.
- **`r1228_register.py`**: the issue’s 39 entries and the six uncounted deletion
  consequences against both lower lanes and the verified upper lane on `main`.
- **`r1228_selftest.py`**: tests on synthetic arrays and measures, run before the
  checker freeze.

## Not Planned, and Why

A clean-room checker of the corner and wall tests (P4, P5) is a branch and bound over a
density of about 1,600 rectangles (field8) and 21,000 (field16) on centre domains of
30 and 56 square units, and a clean-room replay of Section 5 is a three-parameter branch
and bound per row. Neither has a checker on `main`. This lane prices them and does not
build them unless the finite route leaves room under the cap. The Lean part needs
`releases.lean-lang.org` and `cache.mathlib.org`, which this session cannot reach: not
run.

## The Source’s Replay, After the Findings Freeze

`bash verification/external/square-packing/verify.sh finite --n 37 --workers 2` from a
fresh export of the pin, timed; then the full set if the first run is minutes. The
runner is read before it runs; anything that reaches the network is replaced.

## Controls and Expected Outcomes

`controls-plan.json` lists them. Each is stated with its expected outcome before it
runs.

## Order of Work

1. Freeze this plan, the controls and the issue body.
2. Write and self-test the programs; freeze them.
3. Run them on the subject; freeze the findings.
4. Read the source’s programs; replay; compare; write the review.

Nothing here registers anything or touches the register, the frontier, the claims, the
witnesses, the results or the requests record.
