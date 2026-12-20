# Joost de Winter’s Fast Alternative Verification of Hosono’s Closed-Form Lower Bound `T-180` (#1350): Stage 4 Mathematical Review

**Date:** 2026-12-20 UTC. **Subject:** issue
[#1350](https://github.com/jlevy/squares/issues/1350) (“Pointer: a fast alternative
verification of Hosono’s closed-form lower bound (T-180)”, filed 2026-12-20T07:43:06Z by
Joost de Winter, pointing to
[wand125/square-packing#23](https://github.com/wand125/square-packing/issues/23), filed
2026-12-13T13:01:20Z, with attachment `T180-alternative-verification.zip`). No new bound
is claimed; the theorem and its 34 measure families belong to Hiroaki Hosono (`wand125`,
release `closed-form-v1`, registered as `T-180`).

The custody-pinned attachment is:

- `T180-alternative-verification.zip` (**1,732,837 bytes**, SHA-256
  `d9d0a17071244d6ed8869789f666dce608a12f8b55401020df0eec5de91cdea4`; 173 extracted
  files under `T180-AI-handoff/`, with all three `SHA256SUMS` manifests verified:
  172/172 root, 80/80 in `T180-fast-verification-v2`, and 87/87 in
  `T180-review-edition`). It bundles two sibling editions sharing the same mathematical
  reductions, preparation scripts, and Hosono inputs:
  - `T180-fast-verification-v2/`: three specialized C++17+GMP kernels (`right.cpp`,
    `left.cpp`, `straddle.cpp`) compiled at `-O3 -march=native`.
  - `T180-review-edition/`: a compact, unified C++17+GMP checker (`check.cpp`,
    `model.hpp`, `integer.hpp`, `geometry.hpp`, `mass.hpp`, 667 lines total) compiled
    with
    `-O2 -march=native -fsanitize=signed-integer-overflow,shift -fno-sanitize-recover=all`,
    plus `crosscheck.py` comparing sorted candidate multisets against `fast-v2`.

**Reviewed at:** standing `main` commit `4f4819354ee1e03fd9ff04993d6ac1384550f954` and
the retained `T-180` source packets
`packing/resources/web/wand125-closed-form-2026-10-14/` and
`packing/resources/web/wand125-closed-form-source-hash-2026-10-14/`.

**Reviewer:** Gemini, blind Stage 4 mathematical review lane.
Hosono’s original `T-180` certificate discloses Claude and Codex assistance, the 14
October 2026 Stage 4 review
(`docs/project/reviews/review-2026-10-14-wand125-closed-form-lower-bound.md`) was
written by Claude, and Joost de Winter’s alternative verification discloses OpenAI
ChatGPT, Codex, and GPT-6.3 Astra assistance; this reviewer is of a distinct AI system
family from all three.
This review is strictly read-only on `/Users/levy/wrk/github/squares` and stages all
downloads, builds, logs, and receipts outside Git under
`/Volumes/spud-ext3/squares-tmp/review-1350-t180/` per
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict and Summary

**Verdict: accepted (`V3/C3` on `T-180`, confirmed, re-implemented sharing
`validate_family.py`, plus companion `T-456`, `kind: audit`, `V3/C3`, `S3`, crediting
Joost de Winter).** No mathematical, boundary, symmetry, rounding, shift, or
signed-overflow defect was found in either paper proof (`right/PROOF.md §7`,
`MOVING.md`), in the finite-contact and Bernstein reductions (`GLOBAL.md`, `LEFT.md`,
`STRADDLE.md`, `AREA.md`, `OPTIMIZATION.md`, `BATCH.md`, `ARITHMETIC.md`), or in any
Python or C++ source file.

- **Exact byte-for-byte parity with retained `T-180` inputs.** Across both editions in
  the ZIP, all 34 `right/fam/family_1..34.json` files match the `family_sha256` digests
  in the repository’s retained `intervals.json.gz` (34/34), and `right/intervals.json`,
  `right/replay.json`, `right/validate_family.py`, `right/LICENSE`, and `HOSONO_SPEC.md`
  (matching Hosono’s `0.1.1` update in `wand125-closed-form-source-hash-2026-10-14`) are
  byte-identical to our retained copies.
- **Both paper-proved steps audited from first principles and found airtight.**
  - **`right/PROOF.md §7` (rotation covering all 34 top regions and the upper left
    strip):** For $w \le x < 2.51$ and $2.71 \le y \le 3.8$, setting
    $m = \lceil y + 2.71 \rceil \in
    \{6, 7\}$ and $R(X, Y) = (m - Y, X)$ maps the square isometrically onto an
    admissible right-region square centered in $[2.71, 3.71) \times [w, 2.51)$ with both
    $Y$ and $m - Y$ strictly inside $(2.0028, 4.5072) \subset [2.001, 4.51]$. Beyond the
    prose wall-period derivation, `rotation.py` independently verifies exact rational
    jump-map equality of $R(F)$ and $T$ on $[l, h] \times [0, 3.22]$ for both $m = 6$
    and $m = 7$ across all 34 families (68/68 exact band identities), plus
    `max(y, Y) <= 2` on all `T` and `V` rows.
  - **`MOVING.md` (moving segments for left intervals 1 to 5, including Family 1’s
    reserved vertical mass transfer):** All three uniform lower-bound rules (`V` prefix
    $[x_l, 2 + d]$ and `T` overlap $[a + e, b + d]$; gap $[2 + d, 2 + e]$ at
    $\min(p, \text{rows}[y])$ with `.pop()` preventing double spending; endpoint minimum
    for paired vertical `T` segments) are mathematically sound.
    For Family 1 on $[0, 0.02]$, reserving density $0.03$ from all five vertical `T`
    pieces at $x = 2$ covering disjoint bands $[0.2, 0.4]$, $[0.6, 1.0]$, and
    $[1.4, 1.8]$ (leaving strictly positive residual density on every piece) pays for
    every possible overestimate $E_b \le 0.02 t$ on rows $b \in \{0.2, 0.8, 1.6\}$ via
    convexity from $(X + t, b)$ to the inscribed vertical diameter at $x \le 1.67$: the
    induced vertical segment at $X = 2 + \delta$ has length at least $0.5 t / 0.71$,
    reserved mass at least $(0.015 / 0.71) t > 0.0211 t > 0.02 t$, and height deviation
    at most $(1.21 \times 0.02) / 0.33 < 0.08 < 0.2$ (with $y_1 = y \ge w \ge 0.5 > 0.2$
    keeping the $b = 0.2$ band strictly inside $(0.2, 0.28) \subset [0.2, 0.4]$).
- **Full local replay passed across all four modes on macOS arm64 (Apple clang 21.0.0 +
  Homebrew GMP 6.3.0) with 100% cross-architecture parity against Linux/GCC 14.2.**
  - `bash run.sh evidence`: **PASS** (172/172 + 80/80 + 87/87 `SHA256SUMS`,
    `example.py`, `audit.py` on 7,587 constant-density intervals and 3,312 corner
    identities, `report.py`, `evaluate.py`, `compare.py`, `benchmark.py` all
    byte-identical).
  - `bash run.sh fast 8`: **PASS** in **138.958 s wall** (**390.58 s driver CPU**,
    0.1085 CPU-hours; **341.829 s geometry CPU**), 0 unresolved paths, 5,409 GMP
    retries, 19/19 built-in rejection controls, **47/47 exact hash and counter parity**
    with Joost de Winter’s Linux/GCC 14.2 logs.
  - `bash run.sh review 8` (UBSan `-fsanitize=signed-integer-overflow,shift
    -fno-sanitize-recover=all`): **PASS** in **920.015 s wall** (**5,448.122 s driver
    CPU**, 1.5134 CPU-hours; **5,414.765 s geometry CPU**), **0 UBSan trips**, 0
    unresolved paths, 83,251 GMP retries, **47/47 exact hash and counter parity** with
    both `v2` and Linux/GCC 14.2 `review`.
  - `bash run.sh vertices`: **PASS**, **byte-identical** to `receipts/vertices.csv`
    across all 47 jobs and all **5,218,494** mass-test candidates (including 4,197,343
    straddling candidates).
- **All 19 built-in controls and 9/9 independent reviewer controls and mutants passed**
  (`R-C1` host shift/UBSan liveness trap; `R-M1` through `R-M8` attacking
  `validate_family.py`, `rotation.py`, `MOVING.md` Family 1 fixed-only failure and
  vertical reserve guards, Family 5 unsplit failure at vertex 24,140 and `half16`
  attenuation, `RIGHT` attenuation and thin-cap guard, `STRADDLE` attenuation and
  `chord.py`, and `intervals.json` $\delta$ coverage).

## Custody and Licence Audit

All downloads, extracted files, builds, logs, and receipts were staged under
`/Volumes/spud-ext3/squares-tmp/review-1350-t180/` with zero writes to
`/Users/levy/wrk/github/squares`. Complete 173-file SHA-256 inventories live in
`custody.json`.

| Artifact | Source / Pin | Verified SHA-256 | Parity vs Repo `T-180` | Licence |
| --- | --- | --- | --- | --- |
| `T180-alternative-verification.zip` | GitHub attachment `36284312` (`wand125#23`, `#1350`) | `d9d0a17071244d6ed8869789f666dce608a12f8b55401020df0eec5de91cdea4` | 1,732,837 bytes; 173 extracted files; 172/172 + 80/80 + 87/87 `SHA256SUMS` OK | Mixed MIT (details below) |
| `right/fam/family_1..34.json` (both editions) | Hosono `closed-form-v1` (`9a28a84`) | 34 individual hashes in `custody.json` | **34/34 match** `family_sha256` in retained `intervals.json.gz` | MIT (`Copyright (c) 2026 wand125`) |
| `right/intervals.json` (both editions) | Hosono `9a28a84` | `a91b0b49988bc5bf8977d1e9f61e2930e2cb1be136bd4ff3140b5ee263591c0c` | **Byte-identical** to decompressed `intervals.json.gz` | MIT |
| `right/replay.json` (both editions) | Hosono `9a28a84` | `f86654130c3b9eb3c2ea0152673fd36ef6d74d85096fd4daddc02d44ef721c93` | **Byte-identical** to decompressed `receipts/replay.json.gz` | MIT |
| `right/validate_family.py` (both editions) | Hosono `9a28a84` | `22e55f17f29a0568f7def24f358d9ad15912c503b0c0af6b1104911543f21786` | **Byte-identical** to retained `structure/validate_family.py` | MIT |
| `right/LICENSE` (both editions) | Hosono `9a28a84` | `c0dd43e7892932c81335f74a2fdbf1a98f5977bab14c0c4c30e3abcc97c34904` | **Byte-identical** to retained `problems/closed-form/LICENSE` | MIT |
| `HOSONO_SPEC.md` (both editions) | Hosono `0.1.1` spec update | `1dfd5ac7b20646ea8514b40c3cf972e64d57598784f7d90e75b1c21a1d40c2fa` | **Byte-identical** to `wand125-closed-form-source-hash-2026-10-14/.../SPEC.md` | MIT |

**Licence audit.** Hosono’s files carry his MIT License in `right/LICENSE`. No
standalone `LICENSE` file for Joost de Winter’s own files is bundled inside the ZIP, but
Joost de Winter explicitly states in issue `#1350`: *“My own code and notes in the ZIP
are released under the MIT licence.
Hosono’s files keep their original terms.”* Under OR-18, zero third-party source bytes
from the ZIP are committed into Git; only custody digests, independent replay receipts,
and this review are retained.

## Adversarial Mathematical and Source-Code Audit

Every proof document (`GLOBAL.md`, `right/PROOF.md`, `LEFT.md`, `MOVING.md`,
`STRADDLE.md`, `AREA.md`, `OPTIMIZATION.md`, `BATCH.md`, `ARITHMETIC.md`, `REVIEW.md`),
every Python driver and diagnostic script, and all five C++17+GMP files of
`T180-review-edition` (`check.cpp`, `model.hpp`, `integer.hpp`, `geometry.hpp`,
`mass.hpp`) were audited line by line.

### 1. Paper Proof 1: `right/PROOF.md §7` and `rotation.py` (Top Regions and Upper Left Strip)

- **Geometric domain and admissibility.** For any family $i \in \{1, \dots, 34\}$, any
  allowed shift $\delta \in I_i$, and any admissible closed unit square $Q$ centered at
  $(x, y)$ in either the top rectangle $[1.67, 2.51 + d_1] \times [2.72, 3.8]$ or the
  upper left strip $[w, 1.67] \times [2.71, 3.8]$:
  - If $x \ge 2.51$: since $w = (\lvert\cos\theta\rvert + \lvert\sin\theta\rvert)/2 \le
    \sqrt{2}/2 < 0.70711 < 0.71$, every point $(X, Y) \in Q$ satisfies
    $X > 1.8028 > 1.8$ and $Y > 2.0028 > 1.8$ (and $X, Y < 4.5072 < 5.2 \le a - 1.8$ for
    every $k \ge 7$), so $Q \subset U$ and Lebesgue area alone gives $\mu(Q) \ge 1$.
  - If $w \le x < 2.51$: since $2.71 \le y \le 3.8$, we have
    $y + 2.71 \in [5.42, 6.51]$, hence $m = \lceil y + 2.71 \rceil \in \{6, 7\}$ and
    $2.71 \le m - y < 3.71$. The $+90^\circ$ isometry $R(X, Y) = (m - Y, X)$ preserves
    coordinate half-width $w$, so $R(Q)$ is a closed unit square centered at
    $(x', y') = (m - y, x) \in [2.71, 3.71)
    \times [w, 2.51) \subset [2.51, 3.8] \times [w, 3.8]$, strictly admissible for the
    right-region theorem.
- **Coordinate bands and measure identity.** Throughout $Q$, $X \in [0, 3.2172) \subset
  [0, 3.22]$ and $Y \in (2.0028, 4.5072] \subset [2.001, 4.51]$. Throughout $R(Q)$:
  - For $m = 6$ ($y \in [2.71, 3.29]$):
    $X' = 6 - Y \in (2.0028, 3.9972) \subset [2.001, 3.999]$.
  - For $m = 7$ ($y \in (3.29, 3.80]$):
    $X' = 7 - Y \in [2.4928, 4.4172) \subset [2.49, 4.51]$.
  - In both cases $Q \subset [0, 4.8]^2$, where `validate_family.py` check 4b verified
    equality of the global C4-symmetric measure $\mu_{k, \delta}$ with the local family
    $F + T_\delta + V_\delta + U$.
  - Because $Y > 2 > 1.8$ on $Q$ and $X' > 2 > 1.8$ on $R(Q)$,
    $\operatorname{Area}(Q \cap
    U) = \operatorname{Area}(Q \cap \{X \ge 1.8\}) = \operatorname{Area}(R(Q) \cap \{Y' \ge
    1.8\}) = \operatorname{Area}(R(Q) \cap U)$.
  - Every `T` and `V` segment is nonnegative (and our clean-room check plus
    `rotation.py` lines 26–27 confirm $\max(y, Y) \le 9/5 \le 2$ on all `T` and `V` rows
    across all 34 families, so they do not even intersect $Q$).
  - Finally, `rotation.py` does not rely solely on `PROOF.md §7`’s prose decomposition
    of wall period $P$: for every $j \in \{1, \dots, 34\}$ and both $m \in \{6, 7\}$, it
    explicitly maps every segment of `F` by $(X, Y) \mapsto (m - Y, X)$, clips both
    $R(F)$ and `T` to the exact box $[l, h] \times [0, 3.22]$ containing $R(Q)$ (with
    $l = \max(2.001, m - 4.51)$ and $h = \min(4.51, m - 2.001)$), and verifies exact
    rational equality of their 1D density jump maps (68/68 exact identities).
    Because 1D segment endpoints carry zero measure and $R(Q)$ lies strictly inside
    $(l, h) \times
    [0, 3.22)$, $\mu_F(Q) = \mu_{R(F)}(R(Q)) = \mu_T(R(Q))$ holds including for
    coincident axis-aligned edges.
    Hence $\mu_{\text{orig}}(Q) \ge \mu_{\text{right}}(R(Q)) \ge 1$.
- **Finding:** Zero gaps, zero hidden assumptions.

### 2. Paper Proof 2: `MOVING.md` and `stable.py` (Left Intervals 1 to 5)

In the lower-left rectangle $[w, 1.67] \times [w, 2.71]$ over a shift subinterval
$[d, e] \subseteq [d_0, d_1]$ (full interval for Families 1 to 4; $[0.16, 0.18] \cup
[0.18, 0.20]$ for Family 5, checked for exact partition in `groups.py` line 20):

- **Rule 1 (static subsets of `V` and horizontal `T`):** Every `V` row has
  $x_l \le 2 + d_0
  \le 2 + d$ (`stable.py` line 34, verified across all 34 families) and ends at
  $2 + \delta \ge 2 + d$, so $[x_l, 2 + d] \subseteq [x_l, 2 + \delta]$ always, leaving
  $[2 + d, 2 + \delta]$ unused at density `rows[y]`. Every horizontal `T` row spanning
  $[a, b]$ translates to $[a + \delta, b + \delta] \supseteq [a + e, b + d]$ whenever
  nonempty, leaving $[a + \delta, \min(a + e, b + \delta)]$ unused.
- **Rule 2 (filling $[2 + d, 2 + e]$):** When a horizontal `T` row starts at $a = 2$ and
  satisfies $b + d \ge 2 + e$, its unused left piece covers $[2 + \delta, 2 + e]$ at
  density $p$, while the unused `V` rows at height $y$ cover $[2 + d, 2 + \delta]$ at
  total density `rows[y]`. Their union covers $[2 + d, 2 + e]$ with density at least
  $\min(p, \text{rows}[y])$, meeting the static pieces only at single endpoints (measure
  zero). `rows.pop(y, Q(0))` (`stable.py` line 62) guarantees each row’s `V` density is
  spent at most once.
- **Rule 3 (paired vertical `T` segments):** For fixed $Q$, the signed vertical chord
  length $L(\xi)$ at abscissa $\xi = x + \delta$ is a minimum of affine upper bounds
  minus a maximum of affine lower bounds, hence concave in $\xi \in [x + d, x + e]$, so
  $\max(0, L(\xi)) \ge \min(\max(0, L(x + d)), \max(0, L(x + e)))$. Its positive support
  is the intersection of the two endpoint overlap regions, so the union of both endpoint
  contact arrangements suffices, and on that intersection $\min(L_1, L_2)$ remains
  concave. `check.cpp` lines 42–51 enforce strict adjacency, identical heights, order,
  and identical column weights on `pairTag == 2, 3`, and `mass.hpp` lines 225–234 take
  the coefficientwise Bernstein minimum once per pair before adding to `total`.
- **Family 1 reserved vertical mass transfer (`MOVING.md` lines 11–17, `stable.py` lines
  38–57, 63):** Here $[d, e] = [0, 0.02]$ and $X = 2 + \delta \in [2, 2.02]$.
  1. Our clean-room audit verified Family 1’s exact `V` row densities on the three
     target rows: $48953/5 \times 10^8 = 0.000097906$ at $b = 0.2$,
     $19989879/10^9 = 0.019989879$ at $b = 0.8$, and
     $1519151/2 \times 10^8 = 0.007595755$ at $b = 1.6$ — all strictly below $0.02$.
     `stable.py` line 42 pops each row from `rows`, preventing reuse in Rule 2.
  2. Our clean-room audit verified all five vertical `T` segments at $x = 2$ matching
     `need = {(1,2), (3,4), (4,5), (7,8), (8,9)}` (in fifths, i.e., $[0.2, 0.4]$,
     $[0.6, 1.0]$, $[1.4, 1.8]$): their exact densities are $0.20480957$, $0.167110075$,
     $0.264611525$, $0.171420445$, and $0.230784715$, every one exceeding $0.03$ by more
     than $0.137$. Deducting $0.03$ before emitting `pairTag == 2, 3` leaves density
     $0.03$ completely unspent on
     $\{X\} \times ([0.2, 0.4] \cup [0.6, 1.0] \cup [1.4, 1.8])$.
  3. On row $b$, the overestimate occurs only on $Q \cap ([X, 2.02] \times \{b\})$. If
     this intersection has positive length, let $P = (X + t, b) \in Q$ be its rightmost
     point; then $0 < t \le 2.02 - X \le 0.02$, the overestimated length is at most $t$,
     and the overestimated mass is $E_b \le 0.02 t$.
  4. Since $Q$ contains its inscribed disk of radius $0.5$ around $(x, y)$, $Q$ contains
     the vertical segment $\{x\} \times [y_1, y_2]$, taking $[y - 0.5, y + 0.5]$ for
     $b \in \{0.8, 1.6\}$ and $[y, y + 0.5]$ for $b = 0.2$ (length $L_0 \ge 0.5$).
     Because $x \le 1.67 < 2 \le X$, $X - x \ge 0.33$ and
     $X + t - x \le w \le \sqrt{2}/2
     < 0.71$. By convexity,
     $\operatorname{conv}(P, \{x\} \times [y_1, y_2]) \subseteq Q$ meets the line
     $\xi = X$ in the segment $\{X\} \times [u_1, u_2]$ with parameter
     $\lambda = t / (X + t - x) \in (0, 0.02 / 0.35] \subset (0, 0.02 / 0.33]$.
  5. Its length is $u_2 - u_1 = \lambda L_0 \ge 0.5 t / 0.71$, supplying reserved mass
     at least
     $0.03 \times (0.5 t / 0.71) = (0.015 / 0.71) t > 0.021126 t > 0.02 t \ge E_b$.
  6. Since $\lvert y - b \rvert \le w < 0.71$ and $\lvert y_i - y \rvert \le 0.5$, every
     endpoint satisfies $\lvert u_i - b \rvert = \lambda \lvert y_i - b \rvert \le
     (1.21 \times 0.02) / 0.33 = 0.07333\ldots < 0.08 < 0.2$. Thus $[u_1, u_2] \subset
     (0.72, 0.88) \subset [0.6, 1.0]$ for $b = 0.8$ and
     $(1.52, 1.68) \subset [1.4, 1.8]$ for $b = 1.6$. For $b = 0.2$, admissibility
     forces $y \ge w \ge 0.5 > 0.2$, so $u_1 = 0.2 + \lambda(y - 0.2) > 0.2$ and
     $u_2 < 0.28 < 0.4$, keeping $[u_1, u_2]$ strictly inside $[0.2, 0.4]$. Because the
     three bands are pairwise disjoint, all three payments hold simultaneously for every
     closed unit square $Q$ and every $\delta \in [0, 0.02]$.
- **Finding:** Airtight, zero defects.

### 3. Global Localization, Area Bounds, Contact Completeness, and Arithmetic Kernel

- **Global localization (`GLOBAL.md`, `groups.py`, `verify.py`):** Exact coverage of
  $(0, 1]$ by the 34 closed-right intervals with
  $\max_i \alpha_i = 1.749535\ldots < 7/2$ was verified in clean-room Python (matching
  the 2026-10-14 review).
  Every square in $[0, a/2]^2$ for $k \ge 7$ reduces by periodic shifts into the union
  of the four checked regions: `LEFT` ($x \in [w, 1.67], y \in [w, 2.71]$ plus §7 on
  $y \in [2.71, 3.8]$), `STRADDLE` ($x \in [1.67, 2.51 + d_1], y \in [w, 2.72]$), `TOP`
  ($y \in [2.72, 3.8]$, covered with $0.01$ overlap by §7), and `RIGHT`
  ($x - \delta \in [2.51, 3.8], y \in
  [w, 3.8]$; thin cap $y \in [179 + w, 180 + w)$ paid by checked $y = 180$ density
  $\ge 1/100$ on $[200, 451]$ in `check.cpp` lines 52–56 since horizontal chord offset
  $\le \sqrt{5000 - 49^2} = \sqrt{2599} < 51$).
- **Quadrant area formulas and Hessian concavity (`LEFT.md`, `AREA.md`, `mass.hpp`):**
  We re-derived from first principles all three piecewise quadratic formulas for
  $2cs A_+(x, y)$ across $z \in [0, 100s]$, $[100s, 100c]$, $[100c, 2w]$, the reflected
  formula for $\varepsilon = -1$, and the `strip` formula for $x \ge 180 + w$,
  confirming exact algebraic correspondence with `mass.hpp` lines 81–99 and 165–198
  (including the soundness of coefficientwise `min(above, below)` across sign-changing
  branch guards). We re-derived the Hessian bound $A_{xx} \le q''(z) + 1$,
  $A_{yy} \le q''(r) + 1$, $A_{xy} \in \{0, 1\}$ almost everywhere with continuous first
  derivatives, proving global concavity of $A - x^2 - y^2 - q(z) - q(r)$ on the partial
  rectangle.
- **Shallow-cut test (`AREA.md`, `chord.py`, `mass.hpp` lines 88–89, 249–250):**
  Verified both branches for $x, y \ge 180 + w - 0.01$: disjoint cuts ($x + y > 360 +
  100c$) have area loss $\le 0.01 \ell$ repaid by density $\ge 1/1000$ ($0.1 \ell$ in
  square hundredths); overlapping cuts ($x + y \le 360 + 100c$) force $s \le 0.0002$,
  chord length $\ge 50 - 0.01 = 49.99$ (mass $\ge 4.999$), $x, y \in [229.99, 230.02]$
  with `230` present in both grids (ordinary grid loss $\le 0.0008$), and total area
  plus grid loss $\le 2\sqrt{2} + 0.0008 < 2.83 < 4.999$. Verified `chord.py` checks
  every slope-0 vs slope-1 endpoint crossing plus all open midpoints on $[d_0, d_1]$
  (all `T` abscissae are $\ge 2$, confirmed across all 34 families, so no slope-1
  endpoint can cross $x = 1.80$).
- **Finite contact completeness and `STRADDLE` rank-3 enumeration (`geometry.hpp`,
  `OPTIMIZATION.md`, `layers.py`):** Verified every normal pair determinant among
  $\{(D, 0), (0, D), (D, D), (C, \varepsilon S), (-\varepsilon S, C)\}$ has constant
  sign on $0 < u < \sqrt{2} - 1$; verified `enumerate(-1, d0)`, `enumerate(-1, d1)`,
  `enumerate(0)`, and `enumerate(1)` exhaust all rank-3 vertices in $(x, t, y)$ by
  pigeonhole over Group 0 and Group 1; verified contact facet orientations
  (`geometry.hpp` line 87) and transverse contact offset signs (`geometry.hpp` line
  100); verified `layers.py` exact jump-map preservation; and verified
  upper-semicontinuity closure of closed-square mass over finitely many excluded
  boundary angles (including $u = 0$ and $u = \sqrt{2} - 1$).
- **Bernstein enclosure and arithmetic contract (`integer.hpp`, `mass.hpp`,
  `ARITHMETIC.md`):** Verified exact Bernstein conversion multipliers (`280`, `27720`,
  `720720` with exact divisibility checked in `Matrix`), exactness of `divide(P&)`
  cancelling $C - S$ only when all four coordinates divide with zero remainder,
  exactness of the inductive enclosure $[v, v + e]$ ($e = 0$ for $d \le 1$, $e = d$ for
  $d \ge 2$, $e = 0$ at leftmost index 0) under arithmetic floor right shift (confirmed
  directly on Apple clang 21.0.0 in `R-C1`), exactness of `units = 2` scaling between
  `H0` and `H = H0 * units`, and soundness of `floorWeight` even when individual
  Bernstein coefficients $e_j < 0$ (because at every $u$,
  $\tilde{\rho} E(u) \le 0 \le \rho \max(0, L(u))$ when $E(u) \le 0$, and
  $\tilde{\rho} E(u) \le \rho E(u) \le \rho \max(0, L(u))$ when $E(u) > 0$).

## Full Local Replay Results

All four modes of `run.sh` executed offline on Apple M1 Pro (macOS Darwin 25.5.0
`arm64`, 10 cores, Apple clang 21.0.0, Homebrew GMP 6.3.0, Python 3.13.7 for `run.sh`
and CPython 3.14.7 for clean-room and mutant harnesses).
Complete logs and per-job machine receipts live in `replay_receipts.json`.

| Mode | Command | Wall (s) | Driver CPU (s) | Geometry CPU (s) | Outcome and Cross-Platform Parity |
| --- | --- | ---: | ---: | ---: | --- |
| Evidence | `bash run.sh evidence` | < 10 | < 10 | — | PASS: 172/172 + 80/80 + 87/87 `SHA256SUMS`; `example.py`, `audit.py` (7,587 intervals, 3,312 identities), `report.py`, `evaluate.py`, `compare.py`, `benchmark.py` all byte-identical |
| Fast v2 (8 workers) | `bash run.sh fast 8` | 138.958 | 390.580 (0.1085 CPU-h) | 341.829 | PASS 34 families, 47/47 geometry jobs, 0 unresolved paths, 5,409 GMP retries, 19/19 built-in controls; **47/47 exact hash and counter parity** with Linux/GCC 14.2 |
| Review UBSan (8 workers) | `bash run.sh review 8` | 920.015 | 5,448.122 (1.5134 CPU-h) | 5,414.765 | PASS 34 families, 47/47 geometry jobs, **0 UBSan trips**, 0 unresolved paths, 83,251 GMP retries, 19/19 built-in controls; **47/47 exact hash and counter parity** with `v2` and Linux/GCC 14.2 |
| Vertex cross-check | `bash run.sh vertices` | ~150 | — | — | PASS **5,218,494/5,218,494** sorted mass-candidate records across 47/47 jobs; **byte-identical** to Linux/GCC 14.2 `receipts/vertices.csv` |

### 136-Record Coverage Table (34 Families by 4 Regions)

Every one of the $34 \times 4 = 136$ `(family, region)` records from Hosono’s
`replay.json` (187,183,108 original subdivision leaves; 4,294.08 CPU-hours) is accounted
for below with zero omissions and zero duplicates (Family 5’s left interval
$[0.16, 0.20]$ is split at $\delta = 0.18$ into `half16` and `half18`, whose original
leaf count is credited once):

| Job / Reduction | Region | Families covered | Records | Candidates | Review GMP retries | Review UBSan CPU (s) | Hosono original leaves |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `right` | right | 8–13, 15–19, 24–25, 27–32 (19) | 19 | 32,006 | 2,005 | 127.49 | 24,742,288 |
| `newright` | right | 1–7, 14, 20–23, 26, 33–34 (15) | 15 | 47,513 | 3,532 | 274.37 | 36,477,639 |
| `fine` | left | 8–11 (4) | 4 | 72,819 | 1,723 | 96.93 | 2,630,844 |
| `mid` | left | 12–13, 15–19, 24–25 (9) | 9 | 64,977 | 1,545 | 77.69 | 5,338,197 |
| `extra` | left | 27–32 (6) | 6 | 74,774 | 1,795 | 118.18 | 17,471,202 |
| `middle` | left | 14, 20–23, 26 (6) | 6 | 62,780 | 1,402 | 66.62 | 2,230,290 |
| `sides` | left | 6–7, 33–34 (4) | 4 | 86,338 | 2,148 | 184.76 | 22,162,045 |
| `refine1` | left | 1 (`[0, 0.02]`, `MOVING.md`) | 1 | 95,487 | 2,433 | 235.66 | 645,823 |
| `low2` | left | 2 (`MOVING.md`) | 1 | 97,838 | 2,471 | 229.89 | 970,602 |
| `low3` | left | 3 (`MOVING.md`) | 1 | 98,081 | 2,474 | 253.17 | 9,718,041 |
| `low4` | left | 4 (`MOVING.md`) | 1 | 98,882 | 2,415 | 263.59 | 7,389,594 |
| `half16` + `half18` | left | 5 (`[0.16, 0.18]`, `[0.18, 0.20]`) | 1 | 189,656 | 4,701 | 492.09 | 6,810,421 |
| `1` through `34` (34 jobs) | straddle | 1–34 (34 individual jobs) | 34 | 4,197,343 | 54,607 | 2,994.31 | 38,086,203 |
| `rotation` (`PROOF.md §7` + `rotation.py`) | top | 1–34 (68 exact band identities) | 34 | 0 | 0 | 0.00 | 12,509,919 |
| **Total** | **all 4** | **all 34 families** | **136** | **5,218,494** | **83,251** | **5,414.76** | **187,183,108** |

## Independent Controls and Negative Mutants

Alongside the package’s 19 built-in rejection controls (all 19 passed in both `fast` and
`review`), we executed **9 independent reviewer controls and negative mutants** staged
under `/Volumes/spud-ext3/squares-tmp/review-1350-t180/mutants/` (receipts in
`mutants_receipt.json`). Every mutant was strictly rejected:

| Control | Target | Mutation / Test | Expected | Observed outcome |
| --- | --- | --- | --- | --- |
| `R-C1` | Host clang 21 + UBSan | Test `sizeof(long) == 8`, arithmetic floor `__int128 >>`, and live UBSan trap on signed overflow | Floor shift OK; nonzero trap on overflow | `SHIFT_FLOOR_OK`; signed overflow trapped (`rc = -6`, `runtime error: signed integer overflow`) |
| `R-M1` | `validate_family.py` | Raise Family 1 certified slope $\alpha_1$ by $+10^{-9}$ | Rejected | `rc = 1`, `VALIDATE NG` |
| `R-M2` | `rotation.py` (`§7`) | Perturb one Family 1 `F` segment weight inside $Y \in (2.1, 4.4)$ by $+10^{-4}$ | Rejected | `rc = 1`, `ValueError: rotation identity failed` |
| `R-M3` | `check.cpp` (`LEFT` UBSan) | Feed Family 1 fixed-only measure (omitting `MOVING.md`, where $(1.67, 0.50)$ has mass $0.9966 < 1$) | Rejected (`rc = 1`) | `rc = 1`, `unresolved paths 1 at vertex 2 tilt 1` |
| `R-M4` | `stable.py` (Family 1) | `4a`: drop vertical `T` reserve on $[0.2, 0.4]$ to $0.029 < 0.03$; `4b`: raise `V` row $0.8$ to $0.021 > 0.02$ (manifest re-signed) | Both rejected | Both `rc = 1`, `ValueError: bad source family` |
| `R-M5` | `check.cpp` (`LEFT` UBSan) | `5a`: run Family 5 unsplit over $[0.16, 0.20]$; `5b`: attenuate `half16` densities by $\approx 0.5\%$ | `5b` rejected (confirm `5a` necessity) | `5a`: `rc = 1`, `unresolved paths 1 at vertex 24140 tilt 1`; `5b`: `rc = 1`, `unresolved paths 1 at vertex 1 tilt 1` |
| `R-M6` | `check.cpp` (`RIGHT` UBSan) | `6a`: attenuate Family 1 right densities by $\approx 1\%$; `6b`: remove $y = 180$ density on $[250, 251)$ | `6a` `rc = 1`; `6b` `rc = 2` | `6a`: `rc = 1`, `unresolved paths 1 at vertex 1 tilt 1`; `6b`: `rc = 2`, `invalid input or violated invariant` |
| `R-M7` | `check.cpp` (`STRADDLE`) + `chord.py` | `7a`: attenuate Family 24 straddle densities by $\approx 0.5\%$; `7b`: strip $y = 180$ horizontal segments from `chord.cap(24)` | `7a` `rc = 1`; `7b` `(True, False)` | `7a`: `rc = 1`, `unresolved paths 1 at vertex 2 tilt 1`; `7b`: `(True, False)` |
| `R-M8` | `verify.py` `checks()` | Shrink Family 10 upper endpoint $d_1$ by $-1/1000$ to create a $\delta$ gap in $(0, 1]$ | Rejected | `ValueError: intervals or slope` |

## Findings

No blocking or major defects were found.

- **F1 (note): Homebrew GMP header warnings under Apple clang 21.0.0.** Compiling with
  Apple clang 21.0.0 against Homebrew `gmpxx.h` (GMP 6.3.0) emits 3 benign
  `-Wdeprecated-literal-operator` warnings inside `/opt/homebrew/include/gmpxx.h` (none
  in the submission’s own C++ code).
  Zero soundness or runtime impact; 0 UBSan trips.
- **F2 (note): macOS Homebrew library search paths.** On macOS with Homebrew GMP,
  invoking `run.sh` requires
  `CPATH=/opt/homebrew/include LIBRARY_PATH=/opt/homebrew/lib` in the environment so
  `g++` locates `gmpxx.h` and `-lgmpxx -lgmp`.
- **F3 (note): Licence file placement.** Hosono’s MIT `LICENSE` is bundled in
  `right/LICENSE`, whereas Joost de Winter’s MIT grant for his own code and notes
  appears in issue `#1350` rather than a separate root `LICENSE` file inside the ZIP.
  Under OR-18 no third-party source bytes are committed to Git.
- **F4 (note): Shared AI-system lineage on the producer/verifier side.** Hosono’s
  `T-180` discloses Claude and Codex, and Joost de Winter’s package discloses
  ChatGPT/Codex and GPT-6.3 Astra; adversarial Stage 4 reviews have now been completed
  by two distinct other model families (Claude on 2026-10-14 and Gemini on 2026-12-20).

## Rubric and Policy Assessment

Applying `epistemics.md` and `packing/devtools/check_results.py` literally:

1. **Rung earned by `T-180`: `V3/C3` (`shared-components`,
   `third_party_replayed: true`).**
   - Under `epistemics.md` (Verification, Confirmation, Which Code Confirmed It) and
     `check_results.py` (`_machine_proof_shaped`, `_derive_confirmation`), `V3/C3`
     requires full-coverage, exact-algebraic confirming-origin evidence with a retained
     receipt, replay command, passing replay status, and retained control path.
   - Joost de Winter’s alternative verification eliminates the 4,294 CPU-hour bottleneck
     (bringing complete UBSan verification to 1.51 CPU-hours and fast verification to
     0.11 CPU-hours, well inside the repository’s 40 CPU-hour per-item cap) while
     deciding all 136 local mass inequalities with a fresh C++17+GMP finite-contact
     Bernstein verifier and exact rotation transfer.
     Because it reuses Hosono’s exact structure validator `validate_family.py` verbatim,
     its `relationship_to_generator` on `T-180` is **`shared-components`** (naming
     `validate_family.py` in `shared_components`).
   - **Frontier impact (`n = 49..324` vs `n > 324`):** Checking all 264 non-square case
     records in `packing/frontier/n-049.md` through `n-324.md` against `T-180`’s exact
     $a(n)$ shows **0 counts above**, **33 counts equal** (the proved exact counts
     $m^2 - 1, m^2 - 2, m^2 - 3$ for $m = 8 \ldots 18$), and **231 counts strictly
     below** standing verified lower bounds (`T-440`, `T-441`, etc.). Promoting `T-180`
     to `V3/C3` therefore leaves all `n <= 324` case-record `verified_lower_bound` lanes
     unchanged, while establishing `T-180` as the **verified general closed-form lower
     bound** $s(N) \ge a(N)$ for every non-square $N \ge 49$, binding broadly beyond the
     finite beyond-horizon pockets (`T-441`, `T-454`, especially for $N > 733$ and
     $N > 1000$) and superseding Nagamochi’s formula without Nagamochi’s false Lemma 1
     (`T-085`).
   - **Path to `V4/C4`:** `T-180` now has **two accepting adversarial AI reviews by
     distinct reviewers** (Claude on 2026-10-14 covering Hosono’s global reduction and
     structure check, and Gemini on 2026-12-20 auditing and replaying Joost de Winter’s
     complete 136-record alternative verification).
     Adding a single retained human oversight record checking `trust-boundary`,
     `certificate-meaning`, and `ai-findings` will elevate `T-180` to `V4/C4`.

2. **Recommended registration structure (matching the Wave 2E `T-383` + `T-455`
   pattern):**
   - **Promote `T-180` from `V0/C1` to `V3/C3` (`S4`, keeping Hiroaki Hosono’s theorem
     credit)** by attaching:
     - `E-t180-de-winter-1350-fast-replay` (`origin: replayed-here`, `performed_by:
       repository`, `claim: lower-bound`, `method: exact-algebraic`,
       `relationship_to_generator: shared-components`, `shared_components:
       ["validate_family.py"]`, `coverage: full`, pointing to the OR-18 receipt packet
       with `replay_receipts.json`, `SUMMARY.json`, and `mutants_receipt.json`).
     - `E-t180-de-winter-1350-third-party-replay` (`origin: independently-external`,
       `performed_by: third-party`, `claim: lower-bound`, `method: exact-algebraic`,
       `relationship_to_generator: shared-components`, `shared_components:
       ["validate_family.py"]`, `coverage: full`), setting `third_party_replayed: true`
       and crediting Joost de Winter’s Linux/GCC 14.2 replay alongside Hosono’s theorem.
     - Retain both the 2026-10-14 Claude review and this 2026-12-20 Gemini review in
       `T-180`’s `reviews:` list.
   - **Register companion `T-456` (`kind: audit`, `V3/C3`, `S3`, crediting Joost de
     Winter, MIT licence)** paralleling `T-455`: records Joost de Winter’s fast
     finite-contact + Bernstein alternative verification package (47 geometry jobs +
     exact rotation transfer covering all 136 records / 187,183,108 original leaves in
     0.11 CPU-h fast / 1.51 CPU-h UBSan, with 5,218,494-candidate multiset parity
     between the fast and UBSan review checkers) as a dedicated non-bound audit entry
     without disturbing Hiroaki Hosono’s priority on `T-180`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
