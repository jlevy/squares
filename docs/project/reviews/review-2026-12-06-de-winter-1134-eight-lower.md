# De Winter’s Eight Cut-and-Insert Lower Bounds (#1134): Stage 4 Mathematical Review

**Date:** 2026-12-06. **Subject:** eight strict rational lower bounds for freely
rotatable unit squares packed in a square, submitted by Joost de Winter in
[issue #1134](https://github.com/jlevy/squares/issues/1134) at
[JoostdeWinter/square-packing@8f472738](https://github.com/JoostdeWinter/square-packing/tree/8f472738aecd880d0e93445145a970d343331477/attachments):

- `n58-registration.zip`: $s(58) > 7951759/1000000$;
- `cut-lower-bounds.zip`: $s(53) > 76379974997/10000000000$,
  $s(55) > 7746685803/1000000000$, and $s(56) > 78210490767/10000000000$;
- `SquareMath-57-93-132-133-standalone.zip`: $s(57) > 78873343113/10000000000$,
  $s(93) > 49468504101/5000000000$, $s(132) > 116518905809/10000000000$, and
  $s(133) > 116841231317/10000000000$.

Bead `think-qat9`.

**Reviewer:** Gemini (AI review), strong tier, medium reasoning, Wave 2 Lane D
(`r1134-1206`), separately prompted.
It read the source archives as data, re-derived the cut-and-insert theorem and the
integer kernel from first principles, wrote and ran its own exact-rational and C++17
checking programs, and timed a calibrated end-to-end replay on one count (`n = 93`) to
price full `C3` confirmation.
It is not a human oversight record.

## Summary and Verdict

**Verdict: mathematically sound; partially verified (full exact premises on all 8
counts, 40/40 clean-room independent interval decisions, 6/6 negative controls refused,
and full end-to-end replay confirmed, reproduced with the producer’s code, on
`n = 93`).** No finding is blocking or major.
Two findings are minor (F1 on issue wording for `n = 53`’s two-stage cut; F2 on
defensive overflow guards in `gram.cpp`); five are notes.

| `n` | Claimed strict bound | Decimal | Verified house on `main` | Reported house on `main` | Gain over verified house | Stages | Verdict |
| ---: | --- | ---: | --- | --- | ---: | ---: | --- |
| 53 | `> 76379974997/10000000000` | 7.6379974997 | 7.6275 (`3051/400`) | 7.6275 | +0.0104974997 | 2 | sound; premises + sample |
| 55 | `> 7746685803/1000000000` | 7.7466858030 | 7.728 (`966/125`) | 7.728 | +0.0186858030 | 1 | sound; premises + sample |
| 56 | `> 78210490767/10000000000` | 7.8210490767 | 7.8025 (`3121/400`) | 7.8025 | +0.0185490767 | 1 | sound; premises + sample |
| 57 | `> 78873343113/10000000000` | 7.8873343113 | 7.8725 (`3149/400`) | 7.8725 | +0.0148343113 | 2 | sound; premises + sample |
| 58 | `> 7951759/1000000` | 7.9517590000 | 7.935 (`1587/200`) | 7.935 | +0.0167590000 | 1 | sound; premises + sample |
| 93 | `> 49468504101/5000000000` | 9.8937008202 | 9.88 (`247/25`) | 9.88 | +0.0137008202 | 1 | sound; full replay passed |
| 132 | `> 116518905809/10000000000` | 11.6518905809 | 11.5113577727 (Karakus) | 11.6000000000 (`T-180`) | +0.1405328082 | 1 | sound; base+bnd 100%, cut sample |
| 133 | `> 116841231317/10000000000` | 11.6841231317 | 11.5566721937 (Karakus) | 11.6380876641 (`T-180`) | +0.1274591235 | 1 | sound; premises + sample |

- **Zero dependency on `T-180`.** None of the eight certificates uses Hosono’s
  unverified 34-interval closed-form measure (`T-180`, `V0/C1`). Counts 53, 55, and 56
  build on Hosono’s October 3–4, 2026 mixed rectangle measures already verified at
  `V3/C3` in this repository (byte-identical SHA-256 matches confirmed); count 58 uses
  an enclosed standalone 686-rectangle seed; counts 57, 93, 132, and 133 use enclosed
  standalone full-board `octagon-gram` certificates replayed from scratch.
- **Full `C3` replay is fast.** Calibrated against an end-to-end replay of `n = 93`
  (100.4 s wall on 4 workers, 203.2 CPU-s = 0.056 CPU-h), full `C3` replay of all eight
  counts on this Apple Silicon host is priced at **1.48 CPU-hours** (conservative upper
  bound **2.0 CPU-hours**), or about 25–30 minutes wall time on 4 workers.
- **Significance recommendation: `S4` for the cut-and-insert reduction family (or `S3`
  for individual count entries if split per count).** The symmetric cut-and-insert
  empty-strip reduction is a clean, composable post-processing theorem applicable to any
  $D_4$-symmetric rectangle-density certificate, demonstrated across eight counts and
  three distinct base-certificate lineages.

## Custody, Archive Sizes, and Licence

Checked directly against the pinned clone at `8f472738aecd880d0e93445145a970d343331477`
(`premises-audit.json`):

| Archive | Bytes | SHA-256 | Matches `SHA256SUMS` |
| --- | ---: | --- | --- |
| `n58-registration.zip` | 99,968 | `8dcb5658097047322945db59e24ec24c90f6f886b8096f1749fef7bd74cbaae1` | yes |
| `cut-lower-bounds.zip` | 370,847 | `6f65cee4c7f7835b06074eae91a326193ff6641b8dc285e03f10a251aa62595a` | yes |
| `SquareMath-57-93-132-133-standalone.zip` | 633,095 | `543b3335f09885a29c144a6b765df09bd6523203d0f23cc10578b808b66ce0de` | yes |

- **Total size:** `1,103,910` bytes (~1.05 MiB). Under `OR-18`, the three ZIP archives
  should remain external artifacts referenced by commit and SHA-256 rather than
  committed to Git.
- **Licence:** the repository root `LICENSE` (`324f918c…`) is the MIT License, copyright
  2026 Joost de Winter.
  None of the three ZIPs contains an inner licence file.
- **Shared kernel identity:** `gram.cpp` (`97ba749f…`), `kernel.py` (`375c51df…`),
  `seven_strips.py` (`6542c6e6…`), `four_weighted_cuts.py` (`21980829…`), and
  `INTEGER_CHECKER.md` (`80b3fa96…`) are byte-for-byte identical across all three ZIPs.
- **Manifest and digest bindings:** every `parent_sha256`, `claim_sha256`,
  `seed_sha256`, `source_digest`, `opening_cut_digest`, `field_sha256` /
  `seed_field_digest`, and rational bound matches its manifest and the table in issue
  #1134 exactly.

## Mathematical Audit of the Cut-and-Insert Reduction

### First-Principles Derivation

Let $\mu_0$ be a $D_4$-symmetric nonnegative measure on $[0, L_0]^2$ given by a finite
sum of rectangles of constant rational density (no point atoms), with total mass
$\mu_0([0, L_0]^2) = M_{\mathrm{tot}} < n$, such that every unit square
$Q \subset [0, L_0]^2$ at any center and orientation $\theta \in [0, \pi/2)$ satisfies
$\mu_0(Q) \ge 1$.

Choose symmetric cut coordinates $0 < c_1 < c_2 < \dots < c_m < L_0$ with
$c_{m+1-i} = L_0 - c_i$, and symmetric positive strip widths $w_1, \dots, w_m > 0$ with
$w_{m+1-i} = w_i$. Put $L_1 = L_0 + \sum_{i=1}^m w_i$. Define the piecewise-translation
map $\phi : [0, L_0] \to [0, L_1]$ on each interval $[c_{i-1}, c_i]$ (with $c_0 = 0$,
$c_{m+1} = L_0$) by $\phi(u) = u + \sum_{j < i} w_j$, leaving open empty strips
$G_i = (a_i, b_i)$ where $a_i = c_i + \sum_{j < i} w_j$ and $b_i = a_i + w_i$. Define
$\mu_1 = (\phi \times \phi)_* \mu_0$ on $[0, L_1]^2$.

1. **Symmetry preservation.** For $u \in (c_{i-1}, c_i)$, we have
   $L_0 - u \in (c_{m+1-i}, c_{m+2-i})$ and
   $\phi(u) + \phi(L_0 - u) = L_0 + \sum_{j < i} w_j + \sum_{j \le m+1-i} w_j = L_0 + \sum_{j=1}^m w_j = L_1$,
   using $w_{m+1-k} = w_k$. Because $\phi$ acts identically on both axes,
   $\phi \times \phi$ commutes with every element of $D_4$. Splitting primitive
   rectangles before $D_4$ symmetrization therefore equals splitting after
   symmetrization, preserves density on every piece, and preserves total mass
   $\mu_1([0, L_1]^2) = M_{\mathrm{tot}} < n$.
2. **Symmetry folding to the upper-right quadrant and $\theta \in [0, \pi/4]$.** Given
   any unit square $Q \subset [0, L_1]^2$ with center $(p_x, p_y)$ and angle
   $\theta \in [0, \pi/2)$, reflecting across $x = L_1/2$ if $p_x < L_1/2$ and across
   $y = L_1/2$ if $p_y < L_1/2$ places the center in $[L_1/2, L_1]^2$; if the resulting
   angle lies in $(\pi/4, \pi/2)$, transposing $(x, y) \mapsto (y, x)$ keeps the center
   in $[L_1/2, L_1]^2$ and sends $\theta \mapsto \pi/2 - \theta \in (0, \pi/4)$.
   Crucially, the checker does *not* simultaneously assume $p_x \ge p_y$: it verifies
   both `axis = 0` and `axis = 1` over the full folded quadrant
   $[L_1/2, L_1 - h(\theta)]^2$, where
   $h(\theta) = (\cos\theta + \sin\theta)/2 = (1 + 2t - t^2)/(2(1+t^2))$ for
   $t = \tan(\theta/2) \in [0, \sqrt{2}-1]$.
3. **Strip-avoiding squares.** Suppose $Q$ avoids the open interior of every vertical
   strip $G_i \times [0, L_1]$ and every horizontal strip $[0, L_1] \times G_k$. Because
   the axis projections $[p_x - h(\theta), p_x + h(\theta)]$ and
   $[p_y - h(\theta), p_y + h(\theta)]$ are connected, each lies inside a single closed
   slab $[b_{i-1}, a_i]$ and $[b_{k-1}, a_k]$. Translating $Q$ by
   $(-\sum_{j < i} w_j, -\sum_{j < k} w_j)$ maps $Q$ rigidly into
   $[c_{i-1}, c_i] \times [c_{k-1}, c_k] \subseteq [0, L_0]^2$. On that product slab
   $\mu_1$ is the exact translate of $\mu_0$, so $\mu_1(Q) = \mu_0(Q') \ge 1$.
4. **Strip-crossing domain coverage.** Conversely, if $Q$ (already folded to
   $p_x, p_y \ge L_1/2$ and $\theta \in [0, \pi/4]$) meets the open interior of some
   strip $G_g = (a_g, b_g)$ on `axis` $\in \{0, 1\}$, then
   $(p_{\mathrm{axis}} - h(\theta), p_{\mathrm{axis}} + h(\theta)) \cap (a_g, b_g) \ne \emptyset$,
   which implies $a_g - h(\theta) < p_{\mathrm{axis}} < b_g + h(\theta)$.
   - *Gap skip condition:* since $h(\theta) \le \sqrt{2}/2 < 707107/10^6$, any strip
     with $b_g + 707107/10^6 < L_1/2$ satisfies
     $b_g + h(\theta) < L_1/2 \le p_{\mathrm{axis}}$ and can never be met by any folded
     square. Across all eight counts, every skipped gap clears $L_1/2 - \sqrt{2}/2$ by at
     least $+0.1599$ (`n = 55`, gap 2).
   - *Per-bin box bounds:* on an angular bin $[t_{\mathrm{lo}}, t_{\mathrm{hi}}]$ with
     $h(\theta)$ strictly increasing on $[0, \sqrt{2}-1]$, we have
     $h(t_{\mathrm{lo}}) \le h(\theta) \le h_{\max} = \min(\text{half}(t_{\mathrm{hi}}), 707107/10^6)$.
     The checker verifies
     $[\max(\lfloor G L_1/2 \rfloor, \lfloor G(a_g - h_{\max})\rfloor), \, \min(\lceil G(L_1 - h(t_{\mathrm{lo}}))\rceil, \lceil G(b_g + h_{\max})\rceil)]$
     on `axis`, and
     $[\lfloor G L_1/2 \rfloor, \lceil G(L_1 - h(t_{\mathrm{lo}}))\rceil]$ on the other
     axis. This encloses 100% of folded strip-crossing poses in the bin.
5. **Strict inequality by compactness.** Because $\mu_1$ has no point atoms, square
   boundaries have $\mu_1$-measure zero.
   Disjoint interiors in $[0, L_1]^2$ would give
   $n \le \sum_{i=1}^n \mu_1(Q_i) \le \mu_1([0, L_1]^2) < n$, a contradiction.
   Compactness of the packing space guarantees $s(n)$ is attained, so $s(n) > L_1$.

### Audit of Two-Stage Cut Composition (`n = 57` and `n = 53`)

Both `n = 57` and `n = 53` apply the reduction twice in succession
(`composed-interior-cuts`):

- **`n = 57`:**
  - *Stage 0:* $78834943113/10^{10} \to 78846943113/10^{10}$ ($\Delta L = 3/2500$), cuts
    at $2$ and $L_0 - 2$, strip width $3/5000 = 0.0006$. Gap 0 is $[2, 2.0006]$
    (skipped, clearance $+1.2346$); gap 1 is $[5.8840943113, 5.8846943113]$ (checked on
    both axes: 674 and 670 intervals).
  - *Stage 1:* $78846943113/10^{10} \to 78873343113/10^{10}$ ($\Delta L = 33/12500$),
    cuts at $2, 3, L_1 - 3, L_1 - 2$, strip width $33/50000 = 0.00066$. Notice that
    cutting $\mu_1$ at $2$ and $L_1 - 2$ places the new Stage-1 strips immediately
    adjacent to the shifted Stage-0 strips ($[2, 2.00066]$ beside $[2.00066, 2.00126]$
    at the bottom, and $[5.8860743113, 5.8866743113]$ beside
    $[5.8866743113, 5.8873343113]$ at the top, forming combined zero-density bands of
    width $0.00126$). This introduces no double counting and no boundary gap: Stage 0
    establishes $\mu_1(Q') \ge 1$ for *every* unit square $Q' \subset [0, L_1]^2$
    (including squares meeting the Stage-0 strips), and Stage 1 applies the theorem
    cleanly to $\mu_1$, directly checking every square meeting a Stage-1 strip against
    $\mu_2$ (in which both Stage-0 and Stage-1 strips carry zero density) while every
    square avoiding all Stage-1 strips translates rigidly into $[0, L_1]^2$.
- **`n = 53`:** Stage 0 cuts at $41/40$ ($7.6334624997 \to 7.6360124997$, width
  $0.001275$); Stage 1 cuts at $7/4$ and $9/4$ ($7.6360124997 \to 7.6379974997$, width
  $0.00049625$), strictly separated from Stage 0’s strips.
  Every stage transition matches `opening-cut.json` and `changed()` identically.

### Audit of Pre-Cut Layers (`registered_transfer`, Boundary Extension, Patches)

- **Registered angular transfer (`n = 53, 55, 56`):** `registered_transfer.py` converts
  201 fixed-direction $B$-core certificates ($B = 9977/10000$, step $D = 83/40000$) into
  a continuous-orientation certificate on side $S = (L - 2m)/u$ by inscribing a
  $B$-square at a neighbor net angle $\theta_j$ inside a $u$-square at arbitrary
  $\theta$ and bounding the inward shift $r \le (u - 2 B v(z)) / (4 v(\tau))$. Our
  independent exact-rational re-implementation in `audit_premises.py` verified all three
  transfers (808 subdivisions, max depth 35, positive slack $1.00 \times 10^{-13}$).
- **Boundary extension and patches (`n = 53, 55, 56, 57, 93, 132, 133`):** `boundary.py`
  and `boundary_frontier_seven.py` embed $[0, S]^2$ concentrically inside $[0, T]^2$ and
  verify all squares escaping each previous certified anchor side `anchor` via
  $p_{\mathrm{axis}} \ge \lfloor G((S + \text{anchor})/2 - h_{\max}) \rfloor$. Every
  mass-rescaling and edge-patch step satisfies `scale >= 1` pointwise everywhere (exact
  scales verified in `premises-audit.json`: `patches: []` at 53, 55, 93; one symmetric
  nonnegative strip patch `[3/8, 5/8] x [0, 1]` with `scale > 1` at 56), so previously
  certified anchor boards remain certified without re-checking their interiors.

## Code and Arithmetic Soundness Audit (`gram.cpp` and `kernel.py`)

We audited every line of `gram.cpp` (187 lines, C++17, `int64_t` + signed `__int128_t`)
and `kernel.py` (124 lines):

- **Octagon containment.** For rational half-angle tangent $t = a/b$, Pythagorean triple
  $(C, H, E) = (b^2-a^2, 2ab, a^2+b^2)$, and integer tolerance
  $\text{num} \in (0, 5\times 10^5]$, `gram.cpp` defines
  $\mathcal{O}(\theta_0, \delta) = \{(u, v) : \lvert u\rvert + \delta \lvert v\rvert \le 1/2, \, \lvert v\rvert + \delta \lvert u\rvert \le 1/2\}$
  with $\delta = \text{num}/10^7$. Because $2\arctan$ has decreasing derivative
  $2/(1+u^2)$ on $[0, \infty)$, `kernel.py`’s
  $\text{num} = \lceil 10^7 (d + 2\lvert t - t_{\mathrm{orig}}\rvert)/(1 + \min(t, t_{\mathrm{left}})^2)\rceil$
  strictly upper-bounds
  $\max_{\tau \in \text{bin}} \lvert \theta(\tau) - \theta_0\rvert$ even when
  `limit_denominator(1800000)` activates for $E > 10^{13}$, guaranteeing
  $\mathcal{O}(\theta_0, \delta) \subseteq Q(\theta)$ throughout the bin.
- **Conservative rounding and floating-point isolation.** Each rectangle is rounded
  inward (`ceil/floor`) for partial clipping and outward (`floor/ceil`) for full
  enclosure; density is floored at $2^{-32}$ and mass at $2^{-48}$. Floating-point
  Sutherland–Hodgman clipping only proposes candidate lattice vertices; every vertex is
  accepted only after exact `__int128_t` tests in `within()`. Andrew’s monotone chain
  and exact cross products give $2\,\mathrm{Area}(\mathrm{hull})$ in units $G^{-2}$,
  divided by exact $2 G^2 / (M / DS) = 2^{45}$ (truncating downward).
- **Gram-matrix Brunn–Minkowski bound.** `Triangle::accumulate` skips any rectangle with
  a zero corner value, then sums rank-1 PSD matrices $v_r v_r^T$ where
  $v_{r,j} = \lfloor \sqrt{\mathrm{val}_j}\rfloor$. For any nonnegative barycentric
  vector $z/q$ ($q = 65536$), positive semidefiniteness gives
  $\lambda^T H \lambda \ge 2\min_r (H z/q)_r - (z/q)^T H (z/q)$, computed in
  `__int128_t` and floored.
  Both triangulations `(0,1,3)+(0,2,3)` and `(0,1,2)+(1,2,3)` partition the closed box
  `b`, and `decide` requires both triangles of one triangulation to reach $M$.
- **Bit-width and overflow audit (empirical across all 8 counts).**
  - Exact `__int128_t` octagon inner products satisfy
    $\lvert nx_k x + ny_k y \rvert \le 2(1.05\times 10^7)(10^{13})(20 \cdot 2^{30}) \approx 4.5\times 10^{30} \ll 2^{127} \approx 1.7\times 10^{38}$.
  - Across all eight final expanded rectangle tables (`premises-audit.json`):
    - expanded rectangles: 2,928 (`n = 55`) to 20,004 (`n = 133`), zero empty inward
      rectangles;
    - $\max(\text{rect2}\cdot r.\text{den})$: **91–92 bits** across all eight counts (35
      bits below $2^{127}-1$);
    - $\text{total} = \sum r.m$: **54–56 bits** across all eight counts (at most 33.3%
      of $400 M$, 7 bits below $2^{63}-1$);
    - $\max E$: **41–44 bits** ($\le 10^{13}$); $\max \text{num} = 6{,}485$ (1.3% of
      $AQ/20 = 500{,}000$).
  - See F2 for two defensive-check ordering notes in `gram.cpp`’s input loop.
- **Batched execution (`kernel.compile_batch`).** Verified that every mutable global in
  `gram.cpp` (`nodes`, `leaves`, `clips`, `maxdepth`, `least`, `cache`, `nx`, `ny`,
  `fx`, `fy`, `ocap`, `C`, `H`, `E`, `c`, `s`, `side`, `threshold`) is reset or
  overwritten on every iteration of the batch loop; zero cross-direction state leakage.

## Clean-Room Independent Verification and Negative Controls

All clean-room programs and receipts are staged in
[`packing/resources/web/de-winter-1134-review-2026-12-06/README.md`](../../../packing/resources/web/de-winter-1134-review-2026-12-06/README.md).
Nothing from the producer’s code or this repository was imported.

| Check | Implementation | Result | Receipt |
| --- | --- | --- | --- |
| Full premises, custody, transfers, cut symmetry, angular covers, overflow margins (all 8 counts) | `audit_premises.py` (pure Python `Fraction`) | 8/8 counts PASS; 0 T-180 hits; all angular covers contiguous through $\pi/4$ | `premises-audit.json` |
| Synthetic geometry self-test | `clean_verify_and_controls.py` (`Fraction`) | 144/144 exact octagon-containment checks pass (incl. `limit_denominator`); $\delta=0$ mutant caught; rotated 3-4-5 unit area $= 1$; half-clip $= 1/2$ | `clean-verify-and-controls.json` |
| Independent clean-room interval decisions (40 intervals across all 8 counts, incl. both stages of 53 & 57) | `clean_decider.cpp` (4-corner affine Brunn–Minkowski, no Gram matrix) vs unmodified `gram.cpp` + pure `Fraction` midpoint check | 40/40 PASS on both checkers; 40/40 exact `Fraction` midpoint masses $\ge$ both checkers’ certified lower bounds | `clean-verify-and-controls.json` |
| Negative controls: `n = 58` at infeasible sides `7.953` and `7.96` | `clean_decider.cpp`, `gram.cpp`, exact `Fraction` true-square mass | Both checkers return `UNDECIDED` at both sides; at `7.96`, explicit pose `(201233/37500, 17259/3250, t=1/5)` has exact true-square mass `0.99869064 < 1`; at `7.953` fine bin `(50000, 0)`, exact octagon mass drops to `1.00000077` at unresolved depth-62 leaf | `clean-verify-and-controls.json`, `n93-calibrated-replay.json` |
| Negative control: `n = 57` Stage 1 inflated to `7.90` | `clean_decider.cpp`, `gram.cpp`, exact `Fraction` | Both return `UNDECIDED`; explicit pose `(367540829339/80000000000, 275669019/58569800, t=207/500)` has exact true-square mass `0.99969257 < 1` | `clean-verify-and-controls.json` |
| Negative controls: density weights scaled to 99% (`n = 58`, `n = 57` Stage 1, `n = 132`) | `clean_decider.cpp`, `gram.cpp` | 3/3 refused (`UNDECIDED`) by both checkers | `clean-verify-and-controls.json` |
| Calibration replays (producer’s exact kernel) | `price_replay.py`, `sm/verify.py --counts 93 --workers 4` | **100% end-to-end replay of `n = 93` PASS** (`PASS s(93) > 49468504101/5000000000`, 100.4 s wall, 203.2 CPU-s); **100% of `n = 132` base proof** (`1,225,355` nodes exact match); **100% of filed boundary certificates** on all 7 non-58 counts | `replay-pricing.json`, `n93-calibrated-replay.json` |

## Compute Pricing for Full `C3` Replay

Host: Apple Silicon arm64 (10 cores), Apple clang 21.0.0 (`-O3 -std=c++17`), CPython
3.14.7. Every cut stage across all eight counts was benchmarked with a stratified
1-in-35 sample in `price_replay.py`, combined with measured pre-cut layers (100% of
filed boundaries on all seven non-58 counts, 100% of `n = 132` base proof, 1-in-5 of
`n = 57, 93, 133` base proofs, 1-in-10 of `n = 53, 55, 56` registered directions, and
1-in-25 of `n = 58` seed).

The end-to-end replay of `n = 93` took **203.2 CPU-s** versus the stratified batch
estimate of **172.5 CPU-s**, giving an empirical calibration factor of **1.178×**
(accounting for Python JSON/Fraction overhead, C++ compilation, and per-direction
startup in `replay.py`).

| `n` | Pre-cut est. (CPU-s) | Cut-stage est. (CPU-s) | Stratified total (CPU-min) | Calibrated (`1.18×`) total (CPU-min) | Calibrated (CPU-h) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 53 | 73.1 | 301.8 | 6.25 | 7.36 | 0.123 |
| 55 | 36.6 | 546.2 | 9.71 | 11.44 | 0.191 |
| 56 | 59.5 | 731.3 | 13.18 | 15.53 | 0.259 |
| 57 | 55.5 | 590.6 | 10.77 | 12.69 | 0.211 |
| 58 | 490.8 | 784.8 | 21.26 | 25.04 | 0.417 |
| 93 | 38.0 | 134.5 | 2.87 | **3.39 (measured)** | **0.056 (measured)** |
| 132 | 91.9 | 222.2 | 5.24 | 6.17 | 0.103 |
| 133 | 106.8 | 254.9 | 6.03 | 7.10 | 0.118 |
| **All 8** | **952.2** | **3,566.3** | **75.3** | **88.7** | **1.48** |

- **Local `C3` budget for the validation bead (all 8 counts, reproduced with the
  producer’s code):** central estimate **1.5 CPU-hours**, conservative upper end **2.0
  CPU-hours** (about 25–30 minutes wall time at `--workers 4` on this host, or ~1.42
  CPU-hours for the 7 counts not yet replayed end-to-end).
- **2-core Linux CI runner estimate:** roughly **3–5 CPU-hours** (1.5–2.5 hours wall),
  consistent with the author’s “within an hour on two cores” per count.
- **Total compute spent by this review:** ~17.5 CPU-minutes across premises audit,
  clean-room verification and controls, pricing benchmarks, and the full `n = 93`
  calibration replay.

## Significance Assessment (`S3` vs `S4`)

Under [`epistemics.md`](../../../epistemics.md#significance-and-novelty), `S3` is *“A
substantive case result or machine audit”* and `S4` is *“A reusable technique, bound
family, or resolved disputed value.”*

The **cut-and-insert-empty-strips reduction** merits **`S4`** as a reusable technique /
bound family:

1. **Generality:** it applies verbatim to *any* $D_4$-symmetric rectangle-density
   certificate without re-solving the underlying density LP, reducing full-quadrant
   verification to narrow strip-crossing bands.
2. **Composability and unequal widths:** the mechanism composes cleanly across multiple
   stages (`n = 53` and `n = 57`) and supports unequal proportional strip widths
   (`n = 58`), extending across three distinct base-certificate lineages in this batch
   alone.
3. **Frontier impact:** it raises verified lower bounds by $+0.0105$ to $+0.1405$ across
   all eight counts, lifting `n = 132` and `n = 133` cleanly past both the verified
   Karakus bounds and unverified `T-180` (`+0.0519` and `+0.0460`) with zero `T-180`
   dependency.

If the records lane registers issue #1134 as one grouped family entry (or one method
entry plus per-count entries), **`S4`** fits the grouped/method entry and **`S3`** fits
individual single-count entries.

## Findings

No finding is blocking or major.

- **F1 (minor, for the author and records lane).** Issue #1134 states “The proof for 57
  uses two successive cut stages” without noting that **`n = 53` also uses two
  successive cut stages** (`composed-interior-cuts`: Stage 0 at `41/40`, Stage 1 at
  `7/4, 9/4`). Both two-stage proofs pass every mathematical and premise check
  identically.
- **F2 (minor, defensive coding in `gram.cpp`).** `gram.cpp` relies on Python callers
  (`kernel.py`, `bm.py`) for two overflow preconditions rather than checking them before
  arithmetic: `rect2 * r.den` (line 168) is guarded as `< 2^126` in Python before
  invocation, and `total += r.m` (line 169) checks `total > 400*M` after the loop rather
  than inside it. Measured across all eight certificates, `rect2 * r.den` peaks at 92
  bits and `total` at 56 bits, so neither can overflow on these inputs.
  Adding pre-multiply and in-loop guards (as in our `clean_decider.cpp`) would make
  `gram.cpp` self-guarding against adversarial inputs.
- **F3 (note, custody & OR-18).** All three ZIPs match `attachments/SHA256SUMS` at
  commit `8f472738…` (`1,103,910` bytes total) under root MIT `LICENSE`; none carries an
  inner licence file. Under `OR-18`, keep the ZIPs external rather than committed to Git.
- **F4 (note, zero `T-180` dependency).** Confirmed zero dependency on `T-180` (`V0/C1`)
  across all eight counts.
- **F5 (note, method label).** `manifest.json` labels `n = 55, 93, 132, 133` as
  `unequal-strip-widths`, though their `shares` vectors are uniform (`[1, 1, 1]` and
  `[1]`); only `n = 58` (`[3/2, 3]`) uses genuinely unequal strip widths.
- **F6 (note, `n = 58` non-pass controls).** Confirmed `UNDECIDED` at both `7.953` and
  `7.96` on both checkers, with an explicit exact mass `< 1` pose (`0.99869064`) at
  `7.96` and a depth-62 unresolved leaf (exact octagon mass `1.00000077`) at `7.953`.
- **F7 (note, replay performance).** `cut/verify.py` cross-checks every boundary step
  with both batched and single-process `gram.cpp` (~2× boundary time, good defensive
  check), and `boundary_frontier_seven.py` line 377 hardcodes `--workers 2` for
  `replay.py`.

## Epistemic Rung Support

- **Immediate (on this review alone):** supports **`V0/C1`** across all eight counts
  (read and mathematical/premise audit), and supports **`V3/C3` (confirmed, reproduced
  with the producer’s code)** for **`n = 93`** once the full `n = 93` replay receipt
  (`n93-calibrated-replay.json`) is registered.
- **Next step for all eight counts:** run the remaining seven end-to-end replays (~1.42
  CPU-hours total on this host) in the validation lane to lift all eight counts to
  **`V3/C3` (confirmed, reproduced with the producer’s code)**; optionally run
  `clean_decider.cpp` across all intervals of a target count if full *independently
  re-implemented* `C3` confirmation is desired.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
