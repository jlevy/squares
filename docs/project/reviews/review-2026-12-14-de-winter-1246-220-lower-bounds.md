# Joost de Winter’s 220 Strict Lower Bounds Below 325 (#1246): Stage 4 Mathematical Review

**Date:** 2026-12-15 UTC. **Subject:** the 220 claims of issue
[#1246](https://github.com/jlevy/squares/issues/1246) (“Strict lower bounds for 220
counts below 325”, filed 2026-12-14T07:45:17Z by the account `JoostdeWinter`), with the
archive `attachments/SquarePacking-LowerBounds.zip` (6,086,138 bytes, SHA-256
`33bee8cb8d91aa5c032b39d0514a01fc3aa553f99817270ab8afe078d9291b00`, 1,287 members) in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/284c9ff0e939c6b0ef180048f1b8eb0e6d02d604)
at commit `284c9ff0e939c6b0ef180048f1b8eb0e6d02d604` (unchanged at `main` head
`2ee1f4d07709e93d91789fa3e2fbe31f39694b8d`). For each of the 220 open counts $n < 325$
listed in `results.csv`, the archive claims a strict lower bound $s(n) > L$ where every
$L$ is an exact terminating decimal: $n$ independently rotatable unit squares with
disjoint interiors do not fit in the closed square $[0, L]^2$.

**Reviewed at:** `main` at `30d54c2f91` (verified zero frontier bound changes through
`b7722c1bcd`), and the upstream pin above.

**Reviewer:** Gemini, `tbd-strong-max`, maximum reasoning, run as the strictly blind
Stage 4 mathematical and computational review lane `r1246`. The issue names GPT 6.3
Astra for the searches and proofs, and the archive names OpenAI ChatGPT and Codex (F5);
this reviewer is of a distinct system family.
The lane froze its plan and negative controls (`9d13eb6130`), then its clean-room
checkers and synthetic self-tests (`a265afcc5d`), before downloading or opening the
archive, and froze its findings and receipts (`bfd68ea860`) before drafting this review;
the digests and order are in
[`packing/resources/web/de-winter-1246-review-2026-12-14/`](../../../packing/resources/web/de-winter-1246-review-2026-12-14/README.md).
This review is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: accepted; no blocking, major, or minor defect found.
All 220 claimed strict lower bounds $s(n) > L$ hold.** The 220 rows of `results.csv` are
backed by **219 distinct direct whole-board measure certificates** (`200` symmetric
tensor grids `G*`, `10` JSON rectangle fields `B*`, and `9` extended finite fields `F*`:
`8` finite `.txt` fields plus `F58_7.951825` as a JSON field) together with **one
1-square deletion transfer** (`n = 112`, $s(112) \ge s(111) >
10.815511$ from `G111_10.815511`, as `README.md` line 66 notes).

| Verification layer | Coverage | Code relation | Outcome | Cost |
| --- | --- | --- | --- | --- |
| Exact premises, $D_4$ symmetry, total mass $< n$, decimal endpoints, transfers | 220/220 claims, 219/219 direct certificates | independent clean-room (`r1246_exact.py`) | PASS (min $n - M = 10^{-10}$ at `B19_4.827925`) | 9.0 s wall |
| Frontier standing vs `main` (`30d54c2f91` / `b7722c1bcd`) | 220/220 claims | independent clean-room (`r1246_frontier.py`) | 220/220 open, strictly above verified and reported lower bounds, strictly below verified upper | < 1 s |
| Exact `Fraction` unit-square pose probes (`K6`) | 29 stratified certificates (`10` B, `9` F, `10` G; 1,218 poses) | independent clean-room (`r1246_exact.py`) | 0 poses below 1 (min excess $+1.98 \times 10^{-4}$ at `B19_4.827925`) | ~15 s wall |
| Independent whole-board `__int128` C branch-and-bound decider | 4 major grids covering 5 counts (`111, 112, 126, 130, 149`) | independent clean-room (`r1246_decide_core.c` v1, `r1246_decide_core_v2.c`) | 4/4 DECIDED (45,619,788 nodes in v2) | 1,270.1 s wall (v2) + 62.0 s (v1) |
| Full offline producer whole-board replay (`verify.py --replay best --whole --workers 6`) | 219/219 direct certificates (all 84 root bins each) | same-implementation (`quick.cpp`) | 219/219 PASS; 1,419,066,696 nodes; 219/219 exact `nodes` and `least` matches to bundled receipts | 6,610.65 CPU-s (6,387.65 s elapsed) |
| Reference checker under UBSan (`--reference --sanitize`) | 3 cross-format certificates (`B30_5.89525`, `F37_6.50009`, `G126_11.472815`) | same-implementation, unmodified `upstream/coverage.cpp` | 3/3 PASS, zero sanitizer traps | 452.47 CPU-s (426.63 s elapsed) |
| Quick audits, UBSan geometry controls, 10,075 local clipping checks, 6 join crosschecks | full archive + 10,075 exact area comparisons | same-implementation (`verify.py`, `controls.py`, `local_check.py`, `crosscheck.py`) | all PASS | 9.10 CPU-s (23.5 s wall) |
| Negative / tamper controls (`K0a`–`K0i`, `K1`–`K5`, `T1`–`T4`) | 9 synthetic + 5 clean-room tamper families + 4 author-verifier tampers | both clean-room and producer | 100% refused as expected | < 20 s wall |

Key points for the author:

- **Full 219-proof whole-board reproduction matches bit for bit.** Running `verify.py
  --replay best --whole --workers 6` offline under `env -i` on macOS `arm64` (CPython
  3.14.7) passed all 219 direct proofs in 6,610.65 CPU-seconds (6,387.65 s elapsed),
  matching the archive’s bundled receipts on every certificate’s exact node count
  (`0.0%` discrepancy across 1,419,066,696 nodes) and exact integer `least` value
  (minimum `281,474,976,710,723` $= 2^{48} + 67$, excess $2.38 \times 10^{-13}$, at
  `G239_15.614`).
- **Four major grid proofs are independently re-implemented and decided clean-room.**
  Before reading any `.py` or `.cpp` file in the archive, this review built its own
  exact-`__int128` C whole-board decider (`r1246_decide_core.c` and
  `r1246_decide_core_v2.c`) and decided `G130_11.615` (`n = 130`), `G126_11.472815`
  (`n = 126`, largest gain over reported bounds), `G111_10.815511` (`n = 111` and
  derived `n = 112`), and `G149_12.43738` (`n = 149`, second-largest gain over reported
  bounds) independently across the full reduced pose space.
- **Line-by-line code audit of `quick.cpp` and Python drivers found no soundness flaw.**
  Every accepted bound is an exact integer lower bound, with directed inward/outward
  rounding, verified `__int128` octagon feasibility and strict convexity checks in
  `fill_edges`, verified single-cut error budget $K = (G/2 - 4)G$ in `short_clip` for
  displacements within $[-2G, 2G]^2$, verified `__int128` PSD affine minorants in
  `Triangle::bound`, and explicit runtime input range checks in `main`.
- **All 220 bounds strictly improve current `main` in both lanes.** Even after the Wave
  2A registrations (`T-392`–`T-396`), all 220 counts are open and strictly improve both
  verified and reported lower bounds on `main` (`30d54c2f91` and `b7722c1bcd`). Against
  the *reported* lower lane, $n = 126$ is the largest gain (`+0.159491`, from
  `11.313323851` to `11.472815`); against the *verified* lower lane on `main`, $n = 150$
  is larger (`+0.208123`, from `12.2673` via `T-396` to `12.475423`).

Seven findings, all graded **note** (zero blocking, zero major, zero minor).
There are three [questions for the author](#questions-for-the-author).

## Claims by Status

*Decided* means decided by this review’s own clean-room programs in exact arithmetic.
*Replayed* means the submission’s checker (`quick.cpp`, or unmodified
`upstream/coverage.cpp` where noted) was compiled and run offline here after
line-by-line audit and printed `PASS`. *Measured* means an exact evaluation that probes
without deciding the full continuum.

| Claim of the issue | Status | Result |
| --- | --- | --- |
| $s(n) > L$ for `n = 111, 112, 126, 130, 149` (4 grids + 1 deletion) | decided clean-room; replayed (`quick.cpp`); `n = 126` also replayed (`upstream/coverage.cpp`, UBSan) | holds; confirmed both independently re-implemented and reproduced with the producer’s code |
| $s(30) > 5.89525$ (`B30_5.89525`) and $s(37) > 6.50009$ (`F37_6.50009`) | premises decided clean-room; replayed (`quick.cpp` and `upstream/coverage.cpp`, UBSan); exact poses measured | holds; confirmed, reproduced with the producer’s code (both fast and reference engines) |
| Remaining 213 strict lower bounds in `results.csv` | premises and decimal endpoints decided clean-room; replayed whole-board (`quick.cpp`); stratified exact poses measured | holds; confirmed, reproduced with the producer’s code, matching bundled receipts node for node |
| Every claimed endpoint $L$ is an exact terminating decimal | decided clean-room (`r1246_exact.py`) | true, 220 of 220 |
| All 220 counts strictly improve open counts below 325 on `main` | decided clean-room (`r1246_frontier.py`) | true, 220 of 220 against both verified and reported lower lanes on `30d54c2f91` and `b7722c1bcd` |
| Largest gain at $n = 126$, `11.313323851` to `11.472815` (`+0.159491`) | decided clean-room (`r1246_frontier.py`) | true against the reported lower lane; against the verified lower lane on `main`, $n = 150$ is largest (`+0.208123`, F3) |
| Lineages and credits (Hosono, Karakuş #1228, de Winter #1222/#1224, Park #1226 for $n = 30$) | verified against `SOURCES.md`, notices, and `main` | consistent; notices preserved inside archive (F6) |
| AI assistance (issue: GPT 6.3 Astra; archive: OpenAI ChatGPT and Codex) | read and compared | naming differs between issue and archive; PDF author metadata omits human author (F5) |

## Scope

**Read before the plan freeze (`9d13eb6130`).** Only issue #1246 JSON
(`programs/issue-1246.json`, body and comment #1), `packing/campaign/result-import.md`,
`epistemics.md`, recent Stage 4 lower-bound reviews on `main` (`#1222`, `#1224`,
`#1226`, `#1228`), and `T-392`–`T-397` entries in `packing/frontier/results.yaml`. No
file of `SquarePacking-LowerBounds.zip` or `JoostdeWinter/square-packing` was
downloaded, listed, or inspected.

**Read between the plan freeze (`9d13eb6130`) and the checker freeze (`a265afcc5d`).**
Nothing of the submission.
All four frozen clean-room modules (`r1246_exact.py`, `r1246_decide_core.c`,
`r1246_decide_core.py`, `r1246_frontier.py`) and the synthetic self-test suite
(`r1246_selftest.py`, `K0a`–`K0i`) were written and passed before downloading the
archive.

**Read between the checker freeze (`a265afcc5d`) and the findings freeze
(`bfd68ea860`).** First, strictly prose and data schemas only (`README.md`, `PROOF.md`,
`ARITHMETIC.md`, `FAMILIES.md`, `SOURCES.md`, `SPEED.md`, `paper/proof.typ`, CSV/data
headers): while still 100% blind to every `.py` and `.cpp` file in the archive, this
lane wrote the disclosed data adapter (`r1246_run_cleanroom.py`) and the algorithmic v2
clean-room decider (`r1246_decide_core_v2.c`, `r1246_decide_core_v2.py`), and ran all
clean-room premises (`out/premises-all-219.json`), frontier comparisons
(`out/frontier-comparison.json`), exact probes (`out/exact-probes-k6.json`), clean-room
whole-board decisions (`out/cleanroom-decide-grids7.json`,
`out/cleanroom-decide-v2-*.json`), and clean-room tamper controls
(`out/controls-cleanroom.json`). Second, after all clean-room runs finished, this lane
audited the archive’s code (`verify.py`, `replay.py`, `gridverify.py`, `extension.py`,
`quick.cpp`, `upstream/geometry.py`, and supporting scripts) line by line and ran all
isolated offline producer replays (`out/source-quick-checks.log`,
`out/source-replay-best-whole.log`, `out/source-replay-ref-ubsan-30-37-126.log`,
`out/controls-author-verifier.json`, `out/replay-comparison.json`), then froze
`frozen/findings.txt` and `frozen/findings-frozen-digests.txt` in `bfd68ea860`.

**Read after the findings freeze (`bfd68ea860`).** `origin/main` commits
`30d54c2f91..b7722c1bcd` to confirm no earlier review of #1246 exists and no frontier
lower or upper bound changed since baseline `30d54c2f91`.

## Custody and Licences

- **Upstream pin and zip integrity (K7).** Issue #1246 links to the mutable branch path
  `blob/main/attachments/SquarePacking-LowerBounds.zip` (F4). The commit introducing the
  zip is `284c9ff0e939c6b0ef180048f1b8eb0e6d02d604` (2026-12-14T07:43:28Z, authored and
  SSH-signed by Joost de Winter, message “Add lower bounds for 220 counts and exact
  polynomials for 206, 240 and 292”); the zip is unchanged at `main` head
  `2ee1f4d07709e93d91789fa3e2fbe31f39694b8d`. Its size is 6,086,138 bytes and its
  SHA-256 is `33bee8cb8d91aa5c032b39d0514a01fc3aa553f99817270ab8afe078d9291b00`.
  `attachments/SHA256SUMS` at `2ee1f4d07709` does not yet include an entry for
  `SquarePacking-LowerBounds.zip` (F4).
- **Safe extraction and internal manifests.** All 1,287 zip members reside under
  `SquarePacking-LowerBounds/` with zero path-traversal entries, absolute paths, or
  symlinks (`programs/source-files.json`). All three internal SHA-256 manifests
  (`source.sha256`, `fields.sha256`, `SHA256SUMS`) verified 100%
  (`out/source-quick-checks.log`).
- **Licences.** The upstream repository root holds the MIT License (Copyright 2026 Joost
  de Winter). Inside the archive, third-party notices are preserved cleanly:
  `notices/Park-LICENSE.txt` (MIT, Copyright 2026 David Park, for `fields/30.json.gz`),
  `upstream/LICENSE` (Apache 2.0) and `upstream/LICENSE-CC-BY-4.0` (for Hakan Karakuş’s
  `upstream/` package pinned at `f87a04859c27c63857464c8253254f3d59316ed0`), plus
  `upstream/licenses/HOSONO_LICENSE.txt`, `LICENSE-de-Winter.txt`, and
  `SQUARES_PROJECT_LICENSE.txt`. The zip itself omits a top-level `LICENSE` for its new
  root files (`quick.cpp` and `hull.cpp` are also Apache-2.0 derivatives of
  `upstream/coverage.cpp`, F6).
- **Packet hygiene.** The retained review packet holds only this review’s programs,
  frozen plans/digests, manifest metadata (`programs/source-files.json`), and receipts;
  no archive certificate file is duplicated into the repository.

## The Argument, Re-Derived

1. **Mass obstruction and compactness.** Let $f \ge 0$ be a finite sum of constant
   densities on closed rectangles in $\mathbb{R}^2$ (vanishing outside its frame), with
   total integral $M = \int_{\mathbb{R}^2} f\,dA < n$. Suppose every closed unit square
   $Q \subseteq [0, L]^2$ satisfies $\int_Q f\,dA \ge 1$. Because boundaries have
   Lebesgue measure zero, any packing of $n$ interior-disjoint unit squares in
   $[0, L]^2$ would satisfy
   $n \le \sum_{i=1}^n \int_{Q_i} f\,dA \le \int_{[0, L]^2} f\,dA \le M < n$, a
   contradiction. By compactness of centre-and-angle configurations and closedness of
   containment and interior-disjointness, the infimum $s(n)$ is attained; hence
   $s(n) > L$. Discarding nonnegative density terms during coverage checks (such as
   cells outside the reachable quadrant or partial rectangles failing an enclosure test)
   can only decrease the lower bound on $\int_Q f\,dA$.
2. **$D_4$ symmetry reduction.** Every certificate is invariant under horizontal and
   vertical midline reflections and coordinate transposition: for `G*` grids, the mesh
   satisfies $z_i + z_{N-i} = V$ and $c_{ij} = c_{\min(i, N-1-i), \min(j, N-1-j)}$
   sorted by index; for `B*` and `F*` orbit lists, every orbit row puts $m/8$ on each of
   the eight $D_4$ images with multiplicity.
   Reflections move any square’s centre into one quadrant ($[0, L/2]^2$ in the
   producer’s lower-left convention, or $[L/2, L]^2$ in our clean-room upper-right
   convention), and quarter-turns plus transposition reduce the orientation to
   $\theta \in [0, \pi/4]$, i.e., $t = \tan(\theta/2) \in [0, \sqrt{2} - 1]$. For
   $t \in [0, \sqrt{2} - 1]$, the axis half-extent $h(t) = (1 + 2t - t^2)/(2(1 + t^2))$
   is strictly increasing, so for any bin $t \in [t_{\mathrm{lo}}, t_{\mathrm{hi}}]$
   every legal centre lies in $[h(t_{\mathrm{lo}}), L/2]^2$ (in the lower-left quadrant,
   shifted by $(S - L)/2$ when an archived field on frame $S$ is tested concentrically
   on a wider board $L > S$).
3. **Common inscribed octagon on an angular bin.** For an angular bin centred at
   $t_0 = a/b$ with $(\cos \theta_0, \sin \theta_0) = ((b^2 - a^2)/(b^2 + a^2),
   2ab/(b^2 + a^2))$ and half-width $\lvert t - t_0 \rvert \le 1/(2b)$, the derivative
   $\frac{d}{dt}(2\arctan t) = 2/(1 + t^2) \le 2$ gives $\lvert \theta - \theta_0 \rvert
   \le 1/b \le \varepsilon = \lceil 10^7/b \rceil / 10^7$. In rotated coordinates
   $(u, v)$ relative to $\theta_0$, a point belongs to the unit square at angle
   $\theta_0 + \delta$ iff $\lvert u \cos \delta + v \sin \delta \rvert \le 1/2$ and
   $\lvert -u \sin \delta + v \cos \delta \rvert \le 1/2$. Since
   $\lvert \cos \delta \rvert \le 1$ and
   $\lvert \sin \delta \rvert \le \lvert \delta \rvert
   \le \varepsilon$, every tile in the bin contains the common octagon
   $P = \{(u, v) : \lvert u \rvert + \varepsilon \lvert v \rvert \le 1/2,\;
   \lvert v \rvert + \varepsilon \lvert u \rvert \le 1/2\}$. The 84 root bins
   $a = 0, \dots, 83$, $b = 200$ cover $[0, 167/400]$, and
   $(167 + 400)^2 = 321{,}489 > 320{,}000 = 2 \cdot 400^2$, so $167/400 > \sqrt{2} - 1$.
   Exact trisection $(3a - 1, 3a, 3a + 1)$ over $3b$ preserves coverage of
   $[0, \sqrt{2} - 1]$.
4. **Planar Brunn–Minkowski and PSD affine minorant.** For a fixed convex rectangle $R$
   and convex inner polygon $P$, and any triangle of centres $x_0, x_1, x_2$ with
   barycentric weights $\lambda_i \ge 0$, $\sum_i \lambda_i = 1$, convexity gives
   $\sum_i \lambda_i (R \cap (x_i + P)) \subseteq R \cap (\sum_i \lambda_i x_i + P)$.
   Whenever all three vertex areas are positive, planar Brunn–Minkowski yields
   $\sqrt{\lvert R \cap (\sum_i \lambda_i x_i + P) \rvert} \ge \sum_i \lambda_i
   \sqrt{\lvert R \cap (x_i + P) \rvert}$. Summing rank-one outer products $v_R v_R^T$
   of rounded-down vertex square-root masses over all rectangles positive at all three
   vertices yields a positive semidefinite $3 \times 3$ integer Gram matrix $H$, so
   captured mass is at least $\lambda^T H \lambda$. For any vector $z$ with
   $\sum_i z_i = 1$, $(\lambda - z)^T H
   (\lambda - z) \ge 0$ gives the exact affine minorant
   $\lambda^T H \lambda \ge 2 \min_i (Hz)_i - z^T H z$. Checking both triangles across a
   diagonal of a centre box certifies the entire closed box.
5. **Deletion transfer (`n = 112` from `n = 111`).** Deleting any one square from a
   packing of 112 unit squares in $[0, L]^2$ yields a packing of 111 unit squares in
   $[0, L]^2$, so $s(112) \ge s(111) > 10.815511$. Every other row of `results.csv` is a
   direct whole-board proof (`border_width = 0`, `deleted = 0`).

## What This Review Decided With Its Own Programs

All clean-room programs ran under project CPython 3.14.7 (`fractions.Fraction` and exact
`__int128` C compiled with Apple clang `-O2 -std=c11 -Wall -Wextra -Werror`) and were
written before reading any `.py` or `.cpp` file in the archive.

### Exact Premises and Transfers (All 220 Claims, All 219 Direct Certificates)

`r1246_exact.py` via `r1246_run_cleanroom.py premises` (`out/premises-all-219.json`,
9.013 s wall):

- **219/219 direct certificates pass** (`200` `G*` grids, `10` `B*` JSON fields, `9`
  `F*` fields = `8` `finite_txt` + `1` `json_field` `F58_7.951825`): exact mesh
  monotonicity and mirror symmetry, positive masses, all rectangles within frame, $D_4$
  symmetry verified, and exact total mass strictly below $n$. The tightest mass surplus
  is $n - M = 10^{-10}$ at `B19_4.827925` (the renormalized boundary fields carry
  $10^{-10}$ surplus by design).
- **220/220 rows of `results.csv` pass**: every claimed side is an exact terminating
  decimal (`0` errors), 219 are direct (`deleted = 0`, `border_width = 0`), and
  `n = 112` passes exact deletion transfer from `G111_10.815511` (`deleted = 1`,
  `border_width = 0`).
- **220/220 rows of `standalone.csv` pass** exact transfer checks (`120` direct
  whole-board proofs with border/deletion transfers).

### Frontier Comparison Against `main` (`30d54c2f91` and `b7722c1bcd`)

`r1246_frontier.py` (`out/frontier-comparison.json`):

- **220/220 counts are open** on `main` (`0` closed cases claimed), **220/220 strictly
  exceed the verified lower bound**, **220/220 strictly exceed the reported lower
  bound**, and **220/220 lie strictly below the verified upper bound**.
- **Wave 2A overlap (`T-392`–`T-396`):** every overlapping count is strictly improved:
  `T-392` (1 count: `38`, `+1.2e-6`), `T-393` (all 8 counts:
  `53, 55–58, 161, 188, 217`), `T-394` (1 count: `30`, `5.8952` to `5.89525`, `+5.0e-5`,
  reusing Park’s field), `T-395` (39 counts in `reported_lower`), and `T-396` (3 counts
  `126, 149, 150` in `verified_lower`).
- **Largest gains:** over the *reported* lower lane, $n = 126$ leads (`+0.159491`, from
  `11.313323851` to `11.472815`), followed by $n = 149$ (`+0.156953`), $n = 173$
  (`+0.148683`), and $n = 150$ (`+0.142553`). Over the *verified* lower lane on `main`,
  $n = 150$ leads (`+0.208123`, from `12.2673` to `12.475423`), followed by $n = 170$
  (`+0.205064`), $n = 171$ (`+0.201980`), and $n = 197$ (`+0.200014`), with $n = 126$
  tenth (`+0.188115`, from `11.2847`).
- **Smallest gains:** `n = 38` (`+1.2e-6`), `n = 42` (`+1.5e-6`), `n = 43` (`+3.0e-6`),
  `n = 39` and `n = 67` (`+5.0e-6`).

### Exact `Fraction` Pose Probes (`K6`)

`out/exact-probes-k6.json` evaluated 42 exact rotated unit squares (axis-parallel
corner, wall midpoints, board centre, $45^\circ$ corner/wall, and deterministic random
poses) on each of 29 stratified certificates (`10` B, `9` F, `10` G; $n = 19$ through
$n = 318$): **1,218 exact poses checked, 0 below 1.** The smallest exact capture
observed is $1.00019769$ (excess $+1.98 \times 10^{-4}$, `axis_corner`) on
`B19_4.827925`; on the four grids decided clean-room below, the smallest probed captures
are $1.00218$ (`n = 126`) to $1.00375$ (`n = 130`).

### Clean-Room Independent Whole-Board Decisions

Before reading any producer code, this review decided four major grid certificates
(backing **5 claimed counts**, including #1 and #2 reported gains and the deletion pair
`111 -> 112`) end to end over the full reduced pose space using our own exact-`__int128`
C decider (`r1246_decide_core.c` v1 and `r1246_decide_core_v2.c`, which differs from the
producer’s `quick.cpp` in using upper-right quadrant reduction, binary angular bisection
from 128/256 initial bins, explicit exact-`__int128` edge-line intersection +
convex-hull shoelace area without `short_clip` or Green’s theorem, and $Z = 2^{24}$
trial vectors):

| Certificate | Counts backed | Engine | Nodes | Leaves | Angular splits | Least accepted excess | Wall time (s) | Status |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: | --- |
| `G130_11.615` | 130 | clean-room v1 (`grids7`) | 7,518,706 | 3,759,124 | 37 (293 bins) | $2.81 \times 10^{-9}$ | 62.0 | DECIDED |
| `G130_11.615` | 130 | clean-room v2 (`grids4`) | 4,940,488 | 2,470,308 | 393,816 | $2.32 \times 10^{-9}$ | 94.5 | DECIDED |
| `G126_11.472815` | 126 | clean-room v2 (`grids4`) | 10,872,210 | 5,436,169 | 1,017,244 | $3.31 \times 10^{-10}$ | 293.7 | DECIDED |
| `G111_10.815511` | 111, 112 | clean-room v2 (`grids4`) | 15,068,598 | 7,534,363 | 1,456,006 | $3.55 \times 10^{-10}$ | 357.4 | DECIDED |
| `G149_12.43738` | 149 | clean-room v2 (`grids4`) | 14,738,492 | 7,369,310 | 1,432,643 | $3.93 \times 10^{-11}$ | 518.9 | DECIDED |

Two additional v2 parameter-tuning runs on `G130_11.615`
(`out/cleanroom-decide-v2-sample12.json` and `out/cleanroom-decide-v2-sample7.json`)
also returned `DECIDED` (3,219,906 and 3,779,717 nodes).

## The Replays

After auditing the archive’s Python and C++ source code, all producer runs executed
offline (`env -i`, Python 3.14.7 `-EB`, fresh extracted copies under external scratch):

- **Quick audits and sanitizer checks (`out/source-quick-checks.log`):**
  - `verify.py`: `PASS` on all three hash manifests, all 430 exact masses, 220
    conservative comparisons, 40,572 archived root entries (`0` aggregate-only), `best`
    (220 from 219), `economy` (220 from 119), `standalone` (220 from 120), and 1,354
    implications (`4.77 s` wall, `2.42 s` CPU).
  - `controls.py --geometry` (UBSan): `PASS` on exact reference mass, negative density,
    asymmetric grid, excess mass, missing angle bin, insufficient coverage, deletion and
    border conditions, and single-tile sanitizer tests (`3.73 s` wall, `1.96 s` CPU).
  - `local_check.py --count 10000` (UBSan): `PASS exact area comparisons 10075`
    (`11.97 s` wall, `4.03 s` CPU).
  - `crosscheck.py` (6 historical periodic joins) and `check.py` (historical 19): both
    `PASS` (`3.06 s` wall combined).
- **Full whole-board replay (`verify.py --replay best --whole --workers 6`,
  `out/source-replay-best-whole.log`, `out/replay-comparison.json`):**
  - **219/219 selected proofs passed**, every proof checking all 84 root angle bins over
    the whole board (never using incremental strip premises).
  - **Total nodes:** `1,419,066,696`.
  - **Exact match to bundled receipts:** `219/219` exact `nodes` matches
    (`max_node_diff_pct = 0.0%`) and `219/219` exact `least` integer matches.
  - **Minimum accepted bound:** `least = 281,474,976,710,723` $= 2^{48} + 67$ (excess
    $2.38 \times 10^{-13}$) on `G239_15.614` (`71.06` CPU-s, `15,599,498` nodes).
  - **Cost:** `6,610.65` CPU-seconds (`1.836` CPU-hours; `6,388.54 s` user + `224.89 s`
    sys), `6,387.65 s` elapsed (`6,409.16 s` wall, ~106.8 min on a shared host), faster
    than the archive’s bundled CPU sum (`7,536.31` CPU-s). Single-proof CPU ranged from
    `3.941 s` (`G65_8.37261`) to `106.935 s` (`G275_16.71701`).
- **Unmodified reference-checker UBSan replay (`verify.py --replay best --whole
  --reference --sanitize --case 30 37 126`,
  `out/source-replay-ref-ubsan-30-37-126.log`):**
  - Compiles `upstream/coverage.cpp` (Karakuş’s unmodified reference checker, bypassing
    `quick.cpp`’s `short_clip` and `green_clip` completely) with
    `-fsanitize=undefined -fno-sanitize-recover=all`.
  - All three cross-format certificates passed with zero UBSan traps: `B30_5.89525`
    (`202.046` CPU-s, `2,648,895` nodes), `F37_6.50009` (`161.27` CPU-s, `2,723,324`
    nodes), and `G126_11.472815` (`89.156` CPU-s, `3,499,439` nodes); total `452.47`
    CPU-s (`426.63 s` elapsed).

## Source Code Audit

Every load-bearing file (`verify.py`, `replay.py`, `gridverify.py`, `extension.py`,
`upstream/geometry.py`, `quick.cpp`) was read line by line:

- **No network or side effects.** None of the verification scripts imports a network
  library or touches files outside `ROOT` and `tempfile.TemporaryDirectory()`. Every
  Python entry point checks `if not __debug__: raise SystemExit(...)` so `-O` cannot
  disable assertions.
- **Hints cannot approve a bin.** `verify.py:146-160` reads optional refinement depths
  (`1 <= d <= 8`) from bundled logs; `replay.py:52-64` always starts each root bin at
  angle 0 and requires an independent `PASS` with `nodes >= leaves > 0` and
  `lower >= 2^48` for all 84 root bins (`assert [x[:2] for x in rows_out] == ...`).
- **Grid and field loading.** `gridverify.py:9-35` checks integer monotonicity, exact
  mirror symmetry $z_i + z_{N-i} = V$, nonnegativity of all $f(f+1)/2$ independent
  numerators, and exact integer total $< n S^2 D$, discarding only cells past
  $L/2 + 3/4$ during coverage (strictly conservative).
  `extension.py:19-102` expands all eight $D_4$ images with multiplicity, verifies
  `0 < total < n`, and constructs the outward-rounded concentric centre box for `full`
  mode.
- **Directed rounding in `upstream/geometry.py:22-35`.** `write_grid` rounds
  partial-clip rectangles strictly inward (`ceil` lower, `floor` upper), enclosure
  rectangles strictly outward (`floor` lower, `ceil` upper), densities strictly down
  (`floor`), and whole-cell masses strictly down (`floor`), enforcing
  `max(outer) < 12*G` and `2*(X1-X0)*(Y1-Y0)*density < 2^126`.
- **`quick.cpp` soundness and overflow bounds:**
  - `enclosed` (lines 53–65): tests outward rectangle `[X0, X1] x [Y0, Y1]` against box
    `p` only when displacements lie in `[-G, G]^2`, with `K = (G/2 - 4)*G` easily
    covering the at-most-$2G$ coefficient rounding error of nearest-integer
    `(a0, b0, e0, f0)`.
  - `short_clip` (lines 175–210) and `twice` (lines 162–174): restricts to inward
    rectangles within `[-2G, 2G]^2` (coefficient error $\le 4G$, paid by
    `K = (G/2 - 4)*G`), falls back to `green_clip` whenever `cuts > 1` or the
    absolute-value linear form straddles zero, and computes the single affine cut in
    `__int128` with floor division.
    Every 64-bit intermediate (`A*w`, `B*h`, `z`) is bounded by $4.7 G^2 < 2^{63}$.
  - `fill_edges` (lines 77–114) and `green_clip` (lines 115–152): checks every truncated
    octagon vertex against the exact `__int128` supporting half-planes `nx, ny, ocap`
    (`std::abort()` on violation) and verifies strict counterclockwise convexity against
    all six non-incident vertices (`std::abort()` on violation); `green_clip` integrates
    in `__int128`, flooring positive summands and ceiling negative magnitudes, clamping
    at 0, and aborting if `sum > 2*(x1-x0)*(y1-y0)`.
  - `Triangle::bound` (lines 240–298): uses floating point solely to propose `(s, t)`,
    clamps `(u, v)` to integer weights over $q = 65536$, and evaluates
    $2 q \min_i (Hz)_i - z^T H z$ purely in `__int128` with floor division by $q^2$.
  - `main` (lines 454–516): enforces all range preconditions at runtime
    (`r.X1, r.Y1 <= 12*G`, `total <= 400*M`, `E <= 10^13`, `num <= AQ/20`, exact
    Pythagorean identity $C^2 + H^2 = E^2$, F7).

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| `K0a`–`K0i` (`out/selftest.json`, frozen before download) | 9/9 synthetic self-tests pass, including 200/200 conservative Brunn–Minkowski PSD audits | 9/9 PASS (`K0h`: 200/200 conservative) |
| `K1` (`out/controls-cleanroom.json`): scale masses by $99/100$ on `G126_11.472815`, `B30_5.89525`, `F37_6.50009` | refused by clean-room C decider; exact unit square $< 1$ exhibited | 3/3 `NOT_DECIDED`; exact captures `0.9922`, `0.9903`, `0.9903` |
| `K2` (`out/controls-cleanroom.json`): raise mass so total $= n$ on the same 3 certificates | refused by clean-room premise checker | 3/3 refused (`TOTAL_MASS_GE_N`) |
| `K3` (`out/controls-cleanroom.json`): out-of-frame rectangle and negative mass on the same 3 certificates | refused by clean-room premise checker | 6/6 refused (`RECT_OUT_OF_FRAME:0`, `NONPOSITIVE_MASS:0`) |
| `K4` (`out/controls-cleanroom.json`): enlarge board side by $+0.05$ on the same 3 certificates | refused by clean-room C decider; exact unit square $< 1$ exhibited | 3/3 `NOT_DECIDED`; exact captures `0.0059`, `0.0`, `0.0` |
| `K5` (`out/controls-cleanroom.json`): invalid border count and $+10^{-9}$ inflated deletion | refused by clean-room derivation checker | 2/2 refused (`BORDER_COUNT_EXCEEDS_MAX`, `CLAIMED_EXCEEDS_PREMISE`) |
| `K6` (`out/exact-probes-k6.json`): 1,218 exact `Fraction` poses on 29 certificates | 0 poses below 1 | 0/1,218 below 1 (min `1.000198`) |
| `K7` (`programs/source-files.json`, `out/source-quick-checks.log`): zip safety and SHA-256 manifests | 0 unsafe paths, 100% digest match | PASS (`1,287` members, 0 unsafe, all 3 manifests match) |
| `T1`–`T4` (`out/controls-author-verifier.json`): author verifier on deflated mass, padded board, excess mass (`G126`), corrupted `results.csv` | 4/4 refused by author’s `verify.py` / `quick.cpp` | 4/4 refused (`UNDECIDED`, `UNDECIDED`, `AssertionError`, `AssertionError: results.csv`) |
| Author’s `controls.py --geometry` & `local_check.py --count 10000` (UBSan) | all pass with zero sanitizer traps | PASS (`10,075` exact area comparisons) |

## Trust Boundaries

| Component | Decided independently here | Rests on |
| --- | --- | --- |
| Exact premises, $D_4$ symmetry, total mass $< n$, decimal endpoints, transfers (all 220 claims) | yes, exact (`r1246_exact.py`, `r1246_run_cleanroom.py`) | CPython 3.14 `fractions.Fraction` and our parser |
| Frontier comparison vs `main` (all 220 claims) | yes, exact (`r1246_frontier.py`) | `packing/frontier/n-*.md` at `30d54c2f91` / `b7722c1bcd` |
| Whole-board continuum coverage for `n = 111, 112, 126, 130, 149` (4 grids) | yes, clean-room exact `__int128` C (`r1246_decide_core.c` v1/v2) | Apple clang C11 compiler + our clean-room decider |
| Whole-board continuum coverage for all 219 direct certificates | replayed (`quick.cpp`); audited line by line; 3 cross-format counts also replayed on unmodified `upstream/coverage.cpp` under UBSan | Apple clang C++17 compiler + audited `quick.cpp` / `replay.py` / `upstream/geometry.py` |
| Exact `Fraction` pose probes (29 certificates, 1,218 poses) | measured only | `r1246_exact.py` Sutherland–Hodgman clipping |

Our clean-room programs share zero code with the archive; they share only the
mathematical theorem and the data formats read from the archive’s prose documentation.
For the full 219-certificate replay, the deciding engine is the producer’s audited
`quick.cpp` (`same-implementation`), reinforced by independent clean-room whole-board
decisions on 4 major grids (5 counts) and unmodified `upstream/coverage.cpp` UBSan
replays on 3 cross-format certificates.

## Findings

Each finding is graded blocking, major, minor, or note.
**Zero blocking, zero major, zero minor findings; seven notes.**

**F1 (note): confirmation relation and verification diversity.** The full 219-proof
replay is `same-implementation` (reproduced with the producer’s code, `quick.cpp`,
matching the archive’s bundled receipts node for node across 1,419,066,696 nodes).
Independent evidence beyond that replay consists of: (a) clean-room exact premise and
transfer verification across all 220 claims, (b) clean-room independent whole-board
`__int128` C decisions on 4 major grids backing 5 counts (`111, 112, 126, 130, 149`),
(c) UBSan replay through unmodified `upstream/coverage.cpp` on 3 cross-format counts
(`30, 37, 126`), and (d) 1,218 exact `Fraction` pose probes across 29 certificates.

**F2 (note): 220 bounds from 219 direct proofs (`n = 112` derived by deletion).**
`results.csv` lists 220 strict lower bounds using 219 distinct direct whole-board
certificates: `n = 112` (`s(112) > 10.815511`) is derived from `G111_10.815511` with
`deleted = 1` and `border_width = 0`. A weaker direct certificate for `n = 112`
(`10.807921`) is also present in `catalog.csv`, and `README.md` line 66 explains this
explicitly. Sound.

**F3 (note): largest-gain framing against `main`.** All 220 counts strictly exceed both
verified and reported lower bounds on `main` (`30d54c2f91` and `b7722c1bcd`), including
every overlapping count from `T-392`–`T-396`. The issue’s statement that $n = 126$ has
the largest gain (`11.313323851` to `11.472815`, `+0.159491`) holds against the
*reported* lower lane (`E-wand125-closed-form-report`). Against the *verified* lower
lane on `main`, $n = 150$ gains more (`+0.208123`, from `12.2673` via `T-396` to
`12.475423`), with $n = 126$ tenth (`+0.188115`).

**F4 (note): custody and pinning.** Issue #1246 links to the mutable `blob/main/` URL
rather than commit `284c9ff0e939c6b0ef180048f1b8eb0e6d02d604`, and
`attachments/SHA256SUMS` in `JoostdeWinter/square-packing` at `2ee1f4d07709` does not
yet include `SquarePacking-LowerBounds.zip`. Registration should pin the commit and the
archive SHA-256 `33bee8cb8d91aa5c032b39d0514a01fc3aa553f99817270ab8afe078d9291b00`.

**F5 (note): AI-assistance disclosure and PDF author metadata.** Issue #1246 states “The
searches and proofs were made with GPT 6.3 Astra.”
Inside the archive, `SOURCES.md` line 17, `FAMILIES.md` line 23, and `quick.cpp` line 2
name “OpenAI ChatGPT and Codex” / “OpenAI ChatGPT/Codex”, and `paper/proof.typ` line 1
sets the PDF metadata author field to `"OpenAI ChatGPT and Codex"` rather than Joost de
Winter. Commit `284c9ff0e939` itself carries no AI co-author trailer.
This reviewer (Gemini) is of a distinct system family from the stated producer tools.

**F6 (note): archive-internal root licence.** Third-party notices
(`notices/Park-LICENSE.txt`, `upstream/LICENSE`, `upstream/LICENSE-CC-BY-4.0`,
`upstream/licenses/*`) are cleanly preserved, and the upstream repository root carries
the MIT License (Copyright 2026 Joost de Winter), but the zip itself contains no
top-level `LICENSE` for its new root files (`quick.cpp` and `hull.cpp` also modify
Apache-2.0 `upstream/coverage.cpp`).

**F7 (note): platform note and runtime bounds.** `README.md` line 11 specifies Linux,
whereas the suite builds and reproduces all 219 node counts identically on macOS
`arm64`. Unlike `r1185_bnb.c` (F3 of the #1224 review), `quick.cpp` lines 468–504
enforce every geometric and integer range precondition at runtime.

## Things That Did Not Go to Plan

- **Three post-checker-freeze clean-room files.** After Commit 2 (`a265afcc5d`), while
  still 100% blind to every `.py` and `.cpp` file in the archive, this lane wrote
  `r1246_run_cleanroom.py` (the data-format adapter parsing `grids/`, `fields/`, and
  `upstream/data/finite/` from prose specs) and `r1246_decide_core_v2.c` /
  `r1246_decide_core_v2.py` (adding enclosed-rectangle mass inheritance and local
  unresolved-sub-box angular bisection so larger 4,000-rectangle grids like `n = 126`
  and `n = 149` finish in 5–9 minutes rather than stalling at global bin splits).
  All three are hash-bound in `frozen/findings-frozen-digests.txt`.
- **Wall time on a shared host.** Running `verify.py --replay best --whole --workers 6`
  beside sibling lanes produced `6,387.65 s` elapsed (~106.8 min) for `6,610.65` CPU-s,
  near 1x concurrency rather than 6x, because other jobs shared the machine.
  The CPU cost itself (`1.836` CPU-h) was well under the author’s `~127` CPU-min
  estimate.
- **Session resumption.** An overnight network interruption occurred right after all
  computations and receipts completed on disk; the review resumed from the exact saved
  worktree and untouched receipts without re-running the 106-minute replay.

## Questions for the Owner

1. **Registration structure.** All 220 bounds are confirmed (219 direct whole-board
   replays + 1 deletion transfer), all strictly improve `main`, and the recommended
   significance is `S4` (which owes a News item after merge).
   Confirm whether to register all 220 bounds as one `T-NNN` family entry with two
   confirming evidence entries: a `full` `same-implementation` replay
   (`verify.py --replay best --whole`) plus a `sample` `independent-implementation`
   clean-room entry (`4` of `219` direct certificates / `5` of `220` counts), and
   whether to record the `3`-certificate `upstream/coverage.cpp` UBSan run alongside.
2. **AI disclosure wording.** Confirm whether to record “GPT 6.3 Astra (issue) / OpenAI
   ChatGPT and Codex (archive)” in the entry’s notes pending author clarification (F5).

## Questions for the Author

1. **AI tool label (F5).** The issue names “GPT 6.3 Astra”, while `SOURCES.md`,
   `FAMILIES.md`, `quick.cpp`, and the PDF author metadata (`paper/proof.typ` line 1)
   name “OpenAI ChatGPT and Codex”.
   Which exact wording should the project record carry, and was omitting your own name
   from the PDF author metadata intentional?
2. **Archive SHA-256 manifest and top-level licence (F4, F6).** Would you like to add
   `SquarePacking-LowerBounds.zip` to `attachments/SHA256SUMS` in
   `JoostdeWinter/square-packing`, and confirm that the new root files in the archive
   follow the repository’s MIT licence (with Apache 2.0 terms respected on `quick.cpp`
   and `hull.cpp` derived from `upstream/coverage.cpp`)?
3. **Standalone vs best table.** Since `--replay best --whole` already passed all 219
   strongest direct proofs cleanly in 110 CPU-minutes here, do you anticipate any
   further revisions to `results.csv` before registration?

## Verdict

- **All 220 claims in `results.csv` hold: no blocking, major, or minor defect found.**
- **Confirmation:** all 220 claims are confirmed, **reproduced with the producer’s
  code** (`verify.py --replay best --whole`, 219/219 direct whole-board proofs matching
  bundled receipts node for node, plus 1 exact deletion transfer at `n = 112`), with all
  220 premises and transfers **independently re-implemented** in exact `Fraction`
  arithmetic, **4 major grids (5 counts: `111, 112, 126, 130, 149`) independently
  re-implemented and decided** end to end by this review’s clean-room exact-`__int128` C
  decider, and **3 cross-format counts (`30, 37, 126`) replayed** through unmodified
  `upstream/coverage.cpp` under UBSan.

## After the Freeze

Checked after Commit 3 (`bfd68ea860`): `origin/main` at `b7722c1bcd` holds no earlier
review of issue #1246, and `git diff 30d54c2f91..b7722c1bcd -- packing/frontier/`
confirms that zero frontier case bounds changed between our baseline `30d54c2f91` and
`b7722c1bcd` (only schema files changed).
No verdict, count, or finding grade changed.

## Rungs, Significance, Novelty, and Credit

Advisory assessment; the owner decides at registration.

- **Kind:** `lower-bound` (220 open counts below 325).
- **Verification (`V`):** `V3` (complete machine-checkable certificates with passing
  replays; `V4` requires a second distinct adversarial AI review and a retained human
  oversight record).
- **Confirmation (`C`):** `C3` across all 220 counts (complete offline confirming replay
  of all 219 direct whole-board proofs plus exact transfer check at `n = 112` and
  retained negative controls; `relationship_to_generator: same-implementation` on the
  full 219-certificate replay, supplemented by an `independent-implementation`
  clean-room sample of `4` of `219` direct certificates / `5` of `220` counts and `3`
  UBSan reference replays; reviewer family Gemini is distinct from producer family
  OpenAI).
- **Significance (`S`):** `S4`, confirmed.
  The submission advances every remaining non-reported-proved open count below 325 (220
  counts in one coherent family), pairs 200 newly searched cutting-plane symmetric
  tensor-grid witnesses with a reusable fast exact integer verifier (`quick.cpp`), and
  delivers gains up to `+0.208` over verified bounds (`+0.159` over reported bounds).
  By `result-import.md`, registering at `S4` owes a News item after merge.
- **Novelty (`N`):** `apparently-novel` (220/220 strictly above both verified and
  reported lower bounds on `main` `b7722c1bcd`).
- **Credit as the source states it:** Joost de Winter, building on Hiroaki Hosono, Hakan
  Karakuş (#1228), and David Park (#1226, supplying the `n = 30` field), with AI
  assistance stated as GPT 6.3 Astra (issue) / OpenAI ChatGPT and Codex (archive, F5).

## Cost Summary

| Phase | CPU time | Wall time |
| --- | ---: | ---: |
| Clean-room synthetic self-tests `K0a`–`K0i` + premises + frontier + probes `K6` + controls `K1`–`K5` | ~30 s | ~35 s |
| Clean-room whole-board decider v1 (`G130_11.615`) | ~220 s | 62.4 s |
| Clean-room whole-board decider v2 (`G130`, `G126`, `G111`, `G149` + 2 parameter checks) | ~4,200 s (est. on 6w) | 1,653.8 s |
| Source quick checks (`verify.py`, `controls.py`, `local_check.py`, `crosscheck.py`, `check.py`) | 9.1 s | 23.5 s |
| Full producer replay (`verify.py --replay best --whole --workers 6`, 219 proofs) | 6,610.65 s (1.836 CPU-h) | 6,409.2 s (106.8 min) |
| Reference-checker UBSan replay (`--reference --sanitize`, 3 proofs) | 452.47 s | 447.0 s |
| Author-verifier tamper controls (`T1`–`T4`) | ~15 s | ~15 s |
| **Total measured compute** | **~3.2 CPU-h (measured replay + UBSan = 1.96 CPU-h)** | **~144 min** |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
