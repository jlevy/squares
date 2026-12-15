# Gold14526’s Lower Bound s(28) > 35913/6250 and Ellsworth Packing Local Isolation (#1260): Stage 4 Mathematical Review

**Date:** 2026-12-15 UTC. **Subject:** the two separate claims of issue
[#1260](https://github.com/jlevy/squares/issues/1260) (“s(28) > 5.74608 by an integer
rectangle measure, plus local isolation of the Ellsworth packing: registration request”,
filed 2026-12-15T13:22:38Z by `Gold14526`), attaching two GitHub user-attachment files:

- `squares28-proof.zip` (200,854 bytes, SHA-256
  `57a3a0b09ea1de3113eb4d18f977b99ef7b0db490d2c07545cdbcac1de083415`, exact match to the
  issue body), containing 39 member files and `n28/SHA256SUMS`, including:
  - **Claim A (unrestricted lower bound):** $s(28) > 35913/6250 = 5.74608$ for 28 unit
    squares with independent rotations, disjoint interiors, and boundary contact
    allowed, via `n28/lower/rectangles.txt` (174,297 bytes, SHA-256
    `b4356e88712c71b77677a7bf20fa42c3714c05d900059d95c72734547bac2dc9`, 3,074 input rows
    completing under $D_4$ to 7,068 distinct rectangles of total mass
    $27.9999756056808 < 28$ on $[-0.00054, 5.74554]^2$) and two fixed-point
    C++17/`__int128` checkers (`lower/verify.py` + `cover.cpp`, `lower/cross.py` +
    `cross.cpp`);
  - **Claim B (separate local-isolation claim):** exact algebraic reconstruction of
    David Ellsworth’s 2025 packing at $L_* = 5.8244446166740592969\ldots$ (root of
    $s^6 - 24s^5 + 212s^4 - 812s^3 + 1025s^2 + 882s - 1615 = 0$) and a
    simultaneous-motion local-isolation proof at fixed side $L_*$ across five explicit
    neighbourhoods (including $\lvert v_{ix}\rvert, \lvert v_{iy}\rvert \le 0.030$ and
    $\lvert\tan\delta_i\rvert \le 0.020$ modulo quarter turns) via `local-proof.md`,
    `dual.json`, `exact28.py`, and `local.py`;
  - supplementary material: an exact 70-digit rational upper witness (`rational.json`,
    `upper28.py`), a restricted-family optimality and uniqueness proof
    (`restricted28.md`, `unique28.py`), and three verified search witnesses
    (`search/gen.rational`, `search/c2.rational`, `search/c4.rational`);
- `squares28.pdf` (842,883 bytes, SHA-256
  `c85f3d047d9e3463004f8cd30a3c82c4699e8a4f0e897a41b63092d1fcb6e83d`, no digest stated
  in the issue), a two-page Chinese summary.

On `main` (`9571c6cbfa`), `packing/frontier/n-028.md` holds `T-142`
($2297/400 = 5.7425$) on the verified lower lane and `T-388`
($11490681/2000000 = 5.7453405$) on the reported lower lane.
Claim A stands $+179/50000 = +0.00358$ above `T-142`, $+1479/2000000 = +0.0007395$ above
`T-388`, $+27/25000 = +0.00108$ above Hiroaki Hosono’s `T-192` ($5.745$), and
$+49/100000 = +0.00049$ above Joost de Winter’s `#1246` (`B28_5.74559`,
$574559/100000 = 5.74559$, reviewed on `main` in
[`review-2026-12-14-de-winter-1246-220-lower-bounds.md`](review-2026-12-14-de-winter-1246-220-lower-bounds.md)).

**Reviewed at:** `main` at `9571c6cbfa`, and the two downloaded attachments above
(retrieved 2026-12-15 at HTTP 200).

**Reviewer:** Gemini, tbd-strong-max, maximum reasoning, run as blind Stage 4
mathematical and computational review lane `r1260`. The issue states that OpenAI
ChatGPT/Codex developed the modified measure, local argument, verification programs,
computations, and submission at `Gold14526`’s request; this reviewer is a distinct
system family (F7). The freeze order, clean-room programs, controls, and receipts live
in
[`packing/resources/web/gold14526-1260-review-2026-12-15/`](../../../packing/resources/web/gold14526-1260-review-2026-12-15/README.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: no mathematical or computational gap found in either claim.**

- **Claim A — Unrestricted lower bound $s(28) > 35913/6250 = 5.74608$ (confirmed,
  independently re-implemented and reproduced with the producer’s code).** Before
  downloading `squares28-proof.zip` or reading any `.py` or `.cpp` file, this review
  froze an exact `Fraction` $D_4$-completion and premise checker (`r1260_premises.py`)
  and an independent signed `__int128` C++17 whole-board verifier (`r1260_cover.cpp`).
  The unmodified frozen clean-room verifier accepted the entire continuous pose domain
  for `rectangles.txt` at side $35913/6250$ in one uninterrupted pass (4,096 intervals,
  242,661,643 nodes, 121,240,921 leaves, max depth 46) and refused every negative and
  tamper control (`K1`–`K4`). Post-clean-room line-by-line audit of `cover.cpp`,
  `verify.py`, `cross.cpp`, `cross.py`, `orbit.py`, `rebuild.py`, and `controls.py`
  found no soundness or overflow defects, and isolated offline replays (`env -i`, `-EB`)
  reproduced `lower/replay.txt` (both normal and full `--sanitize` UBSan) and
  `lower/crosscheck.log` byte for byte.
- **Claim B — Local isolation of David Ellsworth’s $n = 28$ packing at fixed side $L_*$
  (confirmed, independently re-implemented and reproduced with the producer’s code).**
  Every inequality in `local-proof.md` — the separating-axis persistence bound
  $2\sqrt{2}\,r + (\sqrt{2}+1)\,b < 0.136$, the material-point rotation expansion with
  exact operator norm
  $\lVert R_\delta - I - zJ\rVert_{\text{op}} = \sqrt{1+z^2}-1 \le z^2/2$ and
  nonpositive self-rotation drop, the parallel-contact owner-max bound without assuming
  parallelism persists, and the finite-round $\lambda$-contraction contradiction — was
  re-derived from first principles and independently checked in exact rational interval
  and `Fraction` arithmetic (`r1260_local_verify.py`) before reading `local.py` or
  `exact28.py`. All 112 wall tests, 378 pair tests, 116 exact contact rows, 168
  nonnegative dual multiplier rows (worst exact $\ell_1$ residual
  $6.970 \times 10^{-11} \le 10^{-6}$), and all five claimed neighbourhoods (matching
  every round count: 19, 11, 5, 3, and 10) passed, all four negative controls
  (`K6a`–`K6d`) were refused, and offline replay of `local.py` matched `local.log` byte
  for byte.

| Claim | Clean-room blind check | Producer offline replay | Negative controls |
| --- | --- | --- | --- |
| Claim A: $s(28) > 35913/6250$ | `PASS`, 4,096 intervals, 242,661,643 nodes (`r1260_cover.cpp`) | `verify.py` (normal + UBSan): 124,635,773 nodes; `cross.py`: 130,163,530 nodes (both byte-for-byte) | `K1`–`K4` all refused |
| Claim B: Ellsworth local isolation (5 boxes) | `PASS`, 112 walls, 378 pairs, 116 contacts, 168 dual rows, 19/11/5/3/10 rounds (`r1260_local_verify.py`) | `local.py` exact byte-for-byte match to `local.log` | `K6a`–`K6d` all refused |

Seven findings, all notes (zero blocking, zero major, zero minor).
There are three [questions for the owner](#questions-for-the-owner) and three
[questions for the author](#questions-for-the-author).

## Claims by Status

| Claim of the issue | Status | Result |
| --- | --- | --- |
| Claim A: $s(28) > 35913/6250 = 5.74608$ (unrestricted) | independently re-implemented & replayed | holds; 3,074 rows $\to$ 7,068 $D_4$ rects, mass $27.9999756056808 < 28$; clean-room + both producer checkers `PASS` |
| Claim A primary replay (`verify.py -j 4`, normal + `--sanitize`) | replayed | reproduced byte for byte (`124,635,773` nodes, `62,317,928` mass leaves, 0 UB) |
| Claim A cross-check replay (`cross.py`, `pad=540000`) | replayed | reproduced byte for byte (`130,163,530` nodes, `65,080,408` leaves) |
| Claim A provenance (`rebuild.py` from `hosono.json.gz`) | replayed & digest-matched | `PASS`; decompressed SHA-256 matches archived `T-192` `candidate.json` byte for byte |
| Claim B: Ellsworth $n = 28$ packing exact reconstruction at $L_*$ | independently re-implemented & replayed | holds; $L_*$ matches degree-6 minimal polynomial to $< 7 \times 10^{-66}$ and `W-known-best-n028` to $5.18 \times 10^{-58}$; 112 walls, 378 pairs pass |
| Claim B: simultaneous local isolation on 5 neighbourhoods (incl. $0.030/0.020$) | independently re-implemented & replayed | holds; worst non-tight axis gap $-0.136529 < -0.136$; worst dual $\ell_1$ residual $6.970 \times 10^{-11}$; exact rounds 19, 11, 5, 3, 10 match `local.log` |
| Supplementary: `rational.json`, `restricted28.md` + `unique28.py`, `search/*.rational` | independently checked & replayed | all sound (`rational.json` feasible at $L_* + 2.632 \times 10^{-75}$; symbolic identities verified; `unique28.py` 110 cells exact match; 3 search witnesses verified) |
| AI assistance: OpenAI ChatGPT/Codex developed measure, local proof, code, runs, submission | read only | recorded as stated (F7) |

## Scope

- **Before Plan Freeze (`8d95187464`):** read only `gh issue view 1260` (saved to
  `programs/issue-1260.json`), `packing/campaign/result-import.md`,
  `packing/frontier/n-028.md`, `packing/witnesses/known-best/n-028.yaml`,
  `review-2026-12-13-park-1226-n30-lower.md`, and `#1246`’s `n = 28` record
  (`B28_5.74559`). Neither `squares28-proof.zip` nor `squares28.pdf` was downloaded.
- **Before Checker Freeze (`6cfbcea2ff`):** wrote `r1260_premises.py`,
  `r1260_cover.cpp`, `r1260_cover.py`, `r1260_local.py`, and `r1260_selftest.py`, and
  passed synthetic self-tests `K0a`–`K0f` (`out/selftest.json`), still without
  downloading `squares28-proof.zip` or `squares28.pdf`.
- **Between Checker Freeze and Source Reading:** downloaded both attachments, verified
  all SHA-256 digests and `n28/SHA256SUMS`, read only prose `.md` files,
  `squares28.pdf`, and the JSON/table data formats (`rectangles.txt`, `dual.json`,
  `rational.json`). Ran the unmodified Commit-2 `r1260_premises.py` and
  `r1260_cover.cpp` on Claim A (plus `K1`–`K5` controls) and wrote/ran
  `r1260_local_verify.py` on Claim B (plus `K6a`–`K6d` controls).
  Zero producer `.py`, `.cpp`, or `.log` files were opened during this phase.
- **After Clean-Room Verification Was Complete (Before Findings Freeze `93cf65952f`):**
  audited every producer `.py` and `.cpp` file line by line, verified `hosono.json.gz`
  against this repository’s archived `T-192` `candidate.json`, checked
  `restricted28.md`’s symbolic identities, and ran isolated offline (`env -i`, `-EB`)
  replays of all producer commands on a fresh copy outside the unpacked directory
  (`out/source-*.log`).

## Custody and Licences

- Both GitHub user-attachment URLs returned HTTP 200 on 2026-12-15 and were unpacked
  into an isolated scratch directory outside this repository after verifying zero
  absolute paths, zero `..` traversals, and zero symlinks.
- `squares28-proof.zip`: 200,854 bytes, SHA-256
  `57a3a0b09ea1de3113eb4d18f977b99ef7b0db490d2c07545cdbcac1de083415` (exact match to the
  issue body); 39 member files, every line of `n28/SHA256SUMS` verified.
- `squares28.pdf`: 842,883 bytes, SHA-256
  `c85f3d047d9e3463004f8cd30a3c82c4699e8a4f0e897a41b63092d1fcb6e83d` (no digest stated
  in the issue).
- `n28/lower/rectangles.txt`: 174,297 bytes, SHA-256
  `b4356e88712c71b77677a7bf20fa42c3714c05d900059d95c72734547bac2dc9` (exact match to the
  issue body).
- `n28/lower/hosono.json.gz` decompresses to SHA-256
  `a2e47a39e310c695fafeb8d1c744f930a561b3be7d71bbdb359e362eaebacb8d`, matching this
  repository’s archived `T-192` `candidate.json`
  (`packing/resources/web/wand125-continuous-n28-2026-10-15/.../candidate.json`) byte
  for byte.
- `n28/lower/LICENSE-Hosono.txt` carries Hiroaki Hosono’s MIT licence for the starting
  rectangle table, while no licence file in the archive covers `Gold14526`’s own newly
  authored code and data files (F3). Both attachments are hosted only as GitHub user
  attachments rather than in a pinned public Git repository.
- This review packet retains none of the submission’s files;
  `programs/source-files.json` records the member names, byte sizes, and SHA-256 digests
  only.

## The Arguments, Re-Derived

### Claim A: Unrestricted Lower Bound $s(28) > 35913/6250$

1. **Mass contradiction and strict inequality.** Let $\mu$ be the sum of uniform
   densities over the 7,068 distinct $D_4$-symmetric positive-area rectangles inside
   $[-0.00054, 5.74554]^2$ (side $L = 35913/6250 = 5.74608$), with exact total mass
   $M = 34{,}999{,}969{,}507{,}101 / 1{,}250{,}000{,}000{,}000 = 27.9999756056808 < 28$.
   Since $\mu$ is absolutely continuous with respect to 2D Lebesgue measure, square
   edges have measure zero, so 28 interior-disjoint unit squares in
   $[-0.00054, 5.74554]^2$ satisfy $\sum_{i=1}^{28} \mu(T_i) \le M < 28$. Showing
   $\mu(T) \ge 1$ for every contained unit square $T$ rules out side $L$; compactness of
   the space of valid packings in $[0, 6]^2$ yields attainment of $s(28)$ and hence
   strict inequality $s(28) > L$.
2. **$D_4$ reduction and continuous pose domain.** Reflecting a single test square’s
   center into the upper-right quadrant $[L/2, L]^2$ (shifted to $[0, L]^2$), reducing
   its angle modulo $\pi/2$ into $[0, \pi/2)$, and swapping $(x, y)$ if $\theta > \pi/4$
   puts every pose in $[L/2, L - h(t)]^2 \times [0, \sqrt{2}-1]$ where
   $t = \tan(\theta/2)$ and $h(t) = (1 + 2t - t^2)/(2(1 + t^2))$ is strictly increasing
   on $[0, \sqrt{2}-1]$. Over any closed interval $[t_0, t_1]$ with
   $t_1 \le 414213563/10^9$ (exact check: $(10^9 + 414213563)^2 > 2 \cdot 10^{18}$),
   containment implies $c_x, c_y \le L - h(t_0)$. (In the producer checkers, evaluating
   only the 3,074 listed rows is conservative because omitted $D_4$ images have
   nonnegative density; our clean-room checker sums all 7,068 completed rectangles.)
3. **Common inner rectangle and exact four-half-plane cut losses.** In our clean-room
   verifier `r1260_cover.cpp`, for each box
   $[x_0, x_1] \times [y_0, y_1] \times [t_0, t_1]$, we pick integers $(c_n, s_n)$ with
   $c_n^2 + s_n^2 \ge D^2$ ($D = 2^{22}$), bound
   $\max_{\theta \in [2\arctan t_0, 2\arctan t_1]} \lvert\sin(\theta - \hat{\theta}_0)\rvert$
   at the two endpoints $t_0, t_1$ in exact `__int128` rational arithmetic (zero float
   trig), and form the shrunken rotated rectangle
   $K(B) = \{\lvert\tilde{U}\rvert \le H_u, \lvert\tilde{V}\rvert \le H_v\} \subseteq T$
   valid for all $(c_x, c_y, t) \in B$. Clipping each active rectangle $R$ to
   $R' = R \cap \mathrm{AABB}(K(B))$ preserves $R \cap K(B)$ identically while making
   the four exterior half-plane cut regions pairwise disjoint, so subtracting exact
   integer upper bounds on the four half-plane cut fractions $\Phi(s; A, B)$ yields a
   tight, provably conservative lower bound with zero double-counting.
   Startup guards enforce $L_{\text{int}} \le 2^{34}$, $S_x \le 2^{33}$, and total mass
   $\le 2^{56}$, making signed `__int128` overflow mathematically impossible (max
   intermediate product $< 2^{116}$).
4. **Producer checkers (`cover.cpp` and `cross.cpp`).** Line-by-line audit confirmed
   both producer checkers are likewise sound: `cover.cpp` floors $c, s$ to $1/N$,
   subtracts $\Delta + 5/N$ (verified against the $\le 1.002/N$ projection error),
   rounds $z$ up and $w, h$ down before applying `lost`, and subdivides double-cut
   rectangles with floored mass splits; `cross.cpp` rounds $c, s$ to nearest $1/N$,
   subtracts $\Delta + 10/N$, rounds cut inputs to $1/(2N)$, and keeps all products in
   signed `__int128` below $10^{32}$.

### Claim B: Simultaneous Local Isolation of Ellsworth’s Packing

1. **Exact algebraic reconstruction.** Let $t_* \in (0.27, 0.271)$ be the unique root of
   $f(t) = t^6 + 8t^5 - 13t^4 - 4t^3 + 3t^2 - 4t + 1$ ($f'(t) < 0$ on $[0.27, 0.271]$).
   Setting $c = (1 - t_*^2)/(1 + t_*^2)$, $s = 2t_*/(1 + t_*^2)$, and
   $L_* = G(t_*) = 2(t_*^4 + 3t_*^3 - 4t_*^2 - t_* + 3)/(1 - t_*^2)^2$ satisfies
   Ellsworth’s degree-6 minimal polynomial
   $s^6 - 24s^5 + 212s^4 - 812s^3 + 1025s^2 + 882s - 1615 = 0$ identically mod $f(t)$,
   and places the 28 squares (four $90^\circ$-rotated groups of 7) in $[0, L_*]^2$ with
   112 valid wall constraints (20 active) and 378 valid pair constraints (52 active).
2. **Separating-axis persistence.** Each active pair used in the proof has all tight
   (gap $= 0$) edge normals pointing in one common unit direction $n$ and every other
   directed edge normal having nominal gap $< -0.136$ (worst observed across all used
   pairs: $-0.136529$). Under simultaneous perturbations
   $\lvert v_{ix}\rvert, \lvert v_{iy}\rvert \le r$ and
   $\lvert z_i\rvert = \lvert\tan\delta_i\rvert \le b$ ($\delta_i \in [-\pi/4, \pi/4]$),
   center distance $\le \sqrt{2}$,
   $\lVert R_{\delta_i} n' - n'\rVert_2 \le \lvert\delta_i\rvert \le b$, and the
   $1/2$-Lipschitz half-width function $(|\cos\alpha| + |\sin\alpha|)/2$ bound any
   non-tight gap increase by $2\sqrt{2}\,r + (\sqrt{2} + 1)\,b < 2.83r + 2.42b < 0.136$
   for all five boxes in `local-proof.md`. Every perturbed pair must therefore still be
   separated by one of its nominal tight normals (and for parallel contacts, both owners
   are allowed without assuming parallelism persists).
3. **Material-point inequality and quadratic remainder.** At any contact vertex $p$
   belonging to both nominal squares $i, j$ ($u_k = p - c_k^*$), separation along
   $R_{\delta_i} n = (n + z_i J n)/\sqrt{1 + z_i^2}$ implies
   $(n + z_i J n) \cdot ((v_j - v_i) + (R_{\delta_j} - I) u_j - (R_{\delta_i} - I) u_i) \ge 0$.
   Because $(n + z_i J n) \cdot R_{\delta_i} u_i = \sqrt{1 + z_i^2}(n \cdot u_i)$ and
   $n \cdot u_i = 1/2$, square $i$’s self-rotation contributes
   $-(\sqrt{1 + z_i^2} - 1)/2 \le 0$, which drops out for free.
   Writing $R_{\delta_j} - I = z_j J + E_j$ yields exact operator norm
   $\lVert E_j\rVert_{\text{op}} = \sqrt{1 + z_j^2} - 1 \le z_j^2/2$ and hence
   $A_p q \ge -\lvert z_i\rvert\,\lvert J n \cdot (v_j - v_i)\rvert - 0.72(\lvert z_i z_j\rvert + z_j^2/2)$
   for $\lvert z_i\rvert \le 0.030$ (since
   $\sqrt{1 + 0.030^2}/\sqrt{2} < 0.7075 < 0.72$). Parallel contacts take the maximum of
   the $i$-owner and $j$-owner error bounds; wall contacts satisfy
   $-n \cdot (v_i + z_i J u_i) \ge -0.4 z_i^2$ (since $1/(2\sqrt{2}) < 0.4$).
4. **Finite-round $\lambda$-contraction (zero tail gap).** Suppose a nonzero feasible
   displacement $q \ne 0$ satisfies $\lvert q_k\rvert \le K_k^0$, and set
   $\lambda = \max_k \lvert q_k\rvert / K_k^0 \in (0, 1]$. By degree-2 homogeneity of
   $B(K)$, $\lvert q\rvert \le \lambda K$ implies $A q \ge -\lambda^2 B(K)$. Multiplying
   by the 168 nonnegative rows of $Y$ (verified to satisfy
   $\lVert(Y A)_r - (\pm e_k)\rVert_1 \le 10^{-6}$) and using $\lambda^2 \le \lambda$
   yields
   $\lvert q_k\rvert \le \lambda(\max\{(Y B(K))_k, (Y B(K))_{84+k}\} + 10^{-6}\lVert K\rVert_\infty)$.
   Once finitely many rounds make every coordinate $K_k^{(m)} < K_k^0$ strictly,
   evaluating at the attaining coordinate $k^*$ gives
   $\lambda K_{k^*}^0 < \lambda K_{k^*}^0$, a contradiction.
   Thus $q = 0$ is unique.

## What This Review Decided With Its Own Programs

### Claim A Clean-Room Receipts

| Check | Side | Input / $D_4$ rects | $28 - M$ | Status | Nodes / Leaves | Wall / CPU (s) |
| --- | --- | ---: | --- | --- | ---: | ---: |
| `r1260_premises.py` + `K5` probe | $35913/6250$ | 3,074 / 7,068 | $2.4394 \times 10^{-5}$ | `ok` (0/138 $< 1$, min $1.001009$) | — | ~2 / ~2 |
| `r1260_cover.cpp` (4,096 intervals, Commit-2 frozen) | $35913/6250$ | 7,068 (all exact) | $2.4394 \times 10^{-5}$ | `PASS` (max depth 46) | 242,661,643 / 121,240,921 | 288.0 / 1,259.5 |

### Claim B Clean-Room Receipts (`r1260_local_verify.py`)

| Neighbourhood $(r, b)$ | Axis shift UB ($< 0.136529$) | Clean-room exact rounds | Claimed rounds | Final $\max_k K_k/K_k^0$ | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| $(0.022, 0.022)$ | $0.115338$ | 19 | 19 | $0.8319$ | `PASS` |
| $(0.030, 0.020)$ | $0.133137$ | 11 | 11 | $0.8605$ | `PASS` |
| $(0.035, 0.015)$ | $0.135208$ | 5 | 5 | $0.8001$ | `PASS` |
| $(0.040, 0.005)$ | $0.125208$ | 3 | 3 | $0.1740$ | `PASS` |
| $(0.010, 0.025)$ | $0.088640$ | 10 | 10 | $0.8924$ | `PASS` |

## The Replays

All producer replays ran offline in a fresh copy outside the unpacked source tree with
`env -i` and `-EB`, after all clean-room verifications and controls had completed:

| Replay | Result | Count / Scope | Matches bundled log | Wall (s) | CPU (s) |
| --- | --- | --- | --- | ---: | ---: |
| `lower/verify.py -j 4` | `PASS` | 83 slabs, 124,635,773 nodes, 62,317,928 mass leaves | exact byte for byte (`lower/replay.txt`) | 56.52 | 198.43 |
| `lower/verify.py -j 4 --sanitize` (UBSan) | `PASS` | 83 slabs, 124,635,773 nodes, 0 UB findings | exact byte for byte (`lower/replay.txt`) | 106.44 | 291.58 |
| `lower/cross.py lower/rectangles.txt 540000 -j 4` | `PASS` | 60 slabs, 130,163,530 nodes, 65,080,408 leaves | exact byte for byte (`lower/crosscheck.log`) | 129.25 | 198.27 |
| `lower/rebuild.py` | `PASS` | reconstructs `rectangles.txt` from `hosono.json.gz` | — | 0.23 | 0.20 |
| `lower/controls.py` | `PASS` | 3/3 negative controls rejected | — | 3.56 | 1.36 |
| `local.py` | `PASS` | 112 walls, 378 pairs, 168 dual rows, 5 boxes | exact byte for byte (`local.log`) | 2.29 | 0.91 |
| `unique28.py` | `PASS` | 110 cells + $C_1$ lower corner | exact byte for byte (`unique.log`) | 1.20 | 0.31 |
| `search/check.py` (`gen`/`c2`/`c4.rational`) | `PASS` | 3/3 exact rational witnesses verified | — | 0.94 | 0.26 |

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| `K0a`–`K0f` (synthetic self-tests before Commit 2) | all pass; `K0e` 200/200 sound | all pass (`out/selftest.json`); `K0e` 0 violations |
| `K1`: scale Claim A masses by $99/100$ and $998/1000$ | refused by `r1260_cover.cpp`; exact corner capture $< 1$ | both refused (2,671 and 670 nodes); exact corner capture $0.999007 < 1$ |
| `K2`: open Claim A board side by $+0.005$ and $+0.001$ | refused by `r1260_cover.cpp` | both refused (589,234 and 1,124,150 nodes) |
| `K3`, `K3b`: drop highest-mass rect (overall & upper-right quadrant) | refused by `r1260_cover.cpp` | both refused (7,020,006 and 6,166,484 nodes) |
| `K4`, `K4b`: bump weight so total mass $\ge 28$ (single-row & orbit-consistent) | refused (`TOTAL_MASS_GE_N`) | both refused (`K4b` returns `["TOTAL_MASS_GE_N"]` cleanly) |
| `K5`: exact `Fraction` probe on 138 poses | zero below 1 | 0 below 1; least found $1.00100888771702$ at $(5.24554, 5.24554, t=0)$ |
| `K6a`–`K6d`: Claim B tamper controls (negated multiplier, zeroed dual row, $10^{-6}$ pose shift, oversized $(0.050, 0.050)$ box) | all four refused | all four refused (`out/cleanroom-local.json`) |
| `K7`: Claim B separating-axis persistence & tail-to-zero gap audit | verify `< -0.136` margin and contraction proof | worst non-tight gap $-0.136529 < -0.136$; finite-round $\lambda$-proof leaves zero tail gap |

## Trust Boundaries

- **What is independently re-implemented.** `r1260_premises.py`, `r1260_cover.cpp`,
  `r1260_cover.py`, `r1260_local.py`, and `r1260_local_verify.py` were written
  clean-room before reading any `.py` or `.cpp` file in `squares28-proof.zip` and share
  zero source code with `verify.py`, `cover.cpp`, `cross.py`, `cross.cpp`, `orbit.py`,
  `exact28.py`, or `local.py`.
- **What is shared.** For Claim A, our clean-room `r1260_cover.cpp` and the producer’s
  `cover.cpp` and `cross.cpp` all verify the same `rectangles.txt` certificate via the
  uniform-rectangle $D_4$-measure, half-angle tangent, and four-half-plane cut-loss
  theorem (differing in $\mathrm{AABB}(K)$ clipping vs rectangle subdivision, exact
  endpoint $|\sin(\theta - \hat{\theta}_0)|$ bounds vs $\Delta$-margin rounding, and
  angle partition). No method-distinct checker (such as `sqverify-fast` or a
  Brunn–Minkowski octagon checker) was run.
  For Claim B, `r1260_local_verify.py` and `local.py` verify the same `dual.json`
  multiplier matrix under the same material-point $\lambda$-contraction theorem.
- **What is trusted.** Python 3.14’s `fractions.Fraction`, Apple Clang C++17 signed
  `__int128` arithmetic, and the mathematical proofs re-derived above.

## Findings

Each finding is graded blocking, major, minor, or note.
None is blocking, major, or minor.

**F1 (note): Claim A ($s(28) > 35913/6250 = 5.74608$) holds without gap.** Independently
confirmed by our unmodified Commit-2 clean-room `__int128` verifier (`r1260_cover.cpp`,
242,661,643 nodes) and reproduced byte for byte by both producer checkers
(`verify.py`/`cover.cpp` normal and UBSan, `cross.py`/`cross.cpp`). Strictly improves
`T-142` ($+0.00358$), `T-388` ($+0.0007395$), `T-192` ($+0.00108$), and `#1246`’s
`B28_5.74559` ($+0.00049$).

**F2 (note): Claim B (Ellsworth packing local isolation) holds without gap.**
Independently confirmed by exact algebraic/interval reconstruction and exact `Fraction`
$\lambda$-contraction across all five claimed neighbourhoods (including $0.030/0.020$ in
11 rounds), and reproduced byte for byte by `local.py`. Because any axis-aligned box of
side $L \le L_*$ embeds by translation in $[0, L_*]^2$, isolation at fixed side $L_*$
also rules out any strictly smaller packing inside each neighbourhood; it does not alter
the upper bound or settle global optimality.

**F3 (note): custody and licence gaps.** `n28/lower/LICENSE-Hosono.txt` covers only
Hiroaki Hosono’s MIT starting data; no licence file covers `Gold14526`’s own newly
authored code and data files.
Both attachments are currently hosted only as GitHub user attachments rather than in a
pinned public Git repository, and `squares28.pdf` had no SHA-256 stated in the issue
(measured here as `c85f3d047d9e3463004f8cd30a3c82c4699e8a4f0e897a41b63092d1fcb6e83d`).

**F4 (note): confirmation relation and shared theorem for Claim A.** Claim A is
confirmed by a blind clean-room independent re-implementation (`r1260_cover.cpp` +
`r1260_premises.py`) and complete offline reproductions of both producer checkers
(normal and UBSan). All three checkers implement the same half-angle / four-half-plane
cut-loss theorem on `rectangles.txt`; a method-distinct checker was not run.

**F5 (note): supplementary archive results are sound and separate.** `rational.json`
(verified feasible at $L_* + 2.632 \times 10^{-75}$), `restricted28.md` + `unique28.py`
(symbolic identities verified; 110-cell disk cover reproduced byte for byte), and
`search/{gen,c2,c4}.rational` (all three verified above $L_*$) are sound and do not
enter Claim A or Claim B.

**F6 (note): bundled PDF/README comparison baseline.** `n28/README.md` (line 10) and
`squares28.pdf` (page 1) compare $5.74608$ only against `T-142` ($5.7425$) and `T-388`
($5.7453405$); the issue body supplies the comparison against Joost de Winter’s `#1246`
(`B28_5.74559`, $+0.00049$).

**F7 (note): distinct AI system family from the submission.** The issue discloses that
OpenAI ChatGPT/Codex developed the modified measure, local argument, verification
programs, computations, and submission at `Gold14526`’s request; this review was
conducted by Gemini, a distinct system family.

## Things That Did Not Go to Plan

- **Depth ceiling on 96-interval clean-room diagnostic run.** The initial clean-room run
  of `r1260_cover.cpp` with `--intervals 96` (`out/cleanroom-cover.json`, 11.96M nodes,
  4.57 s) hit `MAX_DEPTH = 48` on a tight right-wall box (width
  $\approx 3 \times 10^{-6}$, $\text{lb} = 0.99999909$, exact center capture
  $1.0000756$). Running the exact same unmodified Commit-2 binary with
  `--intervals 4096` (`out/cleanroom-cover-4096.json`) provided five additional starting
  levels of angular resolution and passed the entire domain cleanly with
  `max_depth = 46 < 48`.
- **Exact `Fraction` denominator growth in `r1260_local_verify.py`.** The first run of
  `r1260_local_verify.py` let `Fraction` denominators square across 11–19 contraction
  rounds and stalled past 180 s. Adding conservative upward rounding of each round’s
  upper bound to $2^{-80}$ preserved strict soundness and completed all five
  neighbourhoods plus all four `K6` controls in under 5 seconds.

## Questions for the Owner

This review decides none of these.

1. **Retention and licence.** Both attachments were retrieved cleanly from GitHub user
   attachments and verified by SHA-256 here, with no licence file covering `Gold14526`’s
   newly authored files (F3). Should the import lane retain `squares28-proof.zip` under
   the submitter-presumption rule (with a licence follow-up bead) or wait for a licensed
   public repository?
2. **Claim B registration.** Should Claim B (simultaneous local isolation of Ellsworth’s
   $n = 28$ packing across five explicit neighbourhoods) be registered as a separate
   local-rigidity/isolation entry alongside Claim A, or recorded as a note on
   `packing/frontier/n-028.md` (matching how `#1223`’s local-minimality certificates are
   handled)?
3. **Significance rung (`S`).** Is `S2` or `S3` the right significance rung for Claim A
   ($s(28) > 35913/6250$, $+0.00358$ over `main` verified `T-142` and $+0.00049$ over
   `#1246`’s `B28_5.74559`), and `S2` for Claim B?

## Questions for the Author

1. Would you publish `squares28-proof.zip` (or its contents) in a pinned public Git
   repository with an explicit open licence covering your newly authored code and data
   files, and confirm the SHA-256 of `squares28.pdf` (F3)?
2. Is “Gold14526 (with OpenAI ChatGPT/Codex developing the modified measure, local
   argument, verification programs, computations, and submission at the author’s
   request), building on Hiroaki Hosono (`T-192`) and Joost de Winter (`#1060`)” the
   exact credit and AI disclosure you want recorded?
3. Would you like `restricted28.md` / `unique28.py` (restricted-family optimality and
   uniqueness) noted separately as a supplementary result alongside Claim A and Claim B?

## Verdict

- **Claim A ($s(28) > 35913/6250 = 5.74608$): confirmed without gap.** Independently
  re-implemented blind in exact `Fraction` + signed `__int128` C++17
  (`r1260_premises.py`
  + `r1260_cover.cpp`, passing all 4,096 intervals in 242,661,643 nodes and refusing
    `K1`–`K4`) and reproduced byte for byte with both producer checkers (`verify.py`
    normal and full UBSan, `cross.py`).
- **Claim B (Ellsworth $n = 28$ packing local isolation at fixed side $L_*$): confirmed
  without gap.** Independently re-implemented blind in exact rational interval and
  `Fraction` arithmetic (`r1260_local.py` + `r1260_local_verify.py`, verifying all 112
  walls, 378 pairs, 116 contacts, 168 nonnegative dual rows, and all five neighbourhoods
  including $0.030/0.020$, and refusing `K6a`–`K6d`) and reproduced byte for byte with
  `local.py`.

## After the Freeze

Written after the findings freeze (`93cf65952f`).

- **No earlier review to compare.** `main` at `9571c6cbfa` holds no earlier review of
  `#1260`.
- **No changes to verdicts or findings after `93cf65952f`.** All measurements, receipts,
  and graded findings above were frozen in `frozen/findings.txt` prior to drafting this
  document.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze.
This section recommends and decides nothing; the choices are the owner’s.

- **Claim A — Unrestricted lower bound ($s(28) > 35913/6250 = 5.74608$):**
  - **Verification (`V`):** self-contained integer certificate replaying completely from
    scratch with exact premises and negative controls, supporting **`V3`**.
  - **Confirmation (`C`):** confirmed by a complete, blind, clean-room **independent
    re-implementation** (`r1260_premises.py` + `r1260_cover.cpp`) AND complete offline
    **reproduction with the producer’s code** (`verify.py` normal and UBSan,
    `cross.py`), with a distinct reviewer system family (Gemini vs OpenAI), supporting
    **`C3`** (a method-distinct verifier such as `sqverify-fast` has not been run, and
    there is no retained human oversight record for `C4`).
  - **Significance (`S`):** **`S3`** relative to `main` ($+0.00358$ over verified
    `T-142`, closing $4.37\%$ of the $0.08194$ gap to $L_*$; or **`S2`** incremental
    relative to `#1246`’s `B28_5.74559`, $+0.00049$, closing $0.62\%$ of the remaining
    gap).
  - **Novelty:** strictly above both `main` lower lanes (`T-142` and `T-388`) and
    strictly above Joost de Winter’s `#1246` (`B28_5.74559`) by $+0.00049$.
- **Claim B — Local isolation of Ellsworth’s $n = 28$ packing at fixed side $L_*$:**
  - **Verification (`V`):** self-contained exact algebraic + rational/integer dual
    certificate passing all premises and negative controls, supporting **`V3`**.
  - **Confirmation (`C`):** confirmed by a blind clean-room **independent
    re-implementation** (`r1260_local.py` + `r1260_local_verify.py`) AND byte-for-byte
    **reproduction with the producer’s code** (`local.py`), supporting **`C3`**.
  - **Significance (`S`):** **`S2`** — resolves local isolation/rigidity of the best
    known $n = 28$ packing with explicit simultaneous-motion radii (moving `rigidity`
    past the translation-only screen on `n-028.md`), without moving either frontier
    bound.
- **Credit and AI disclosure as stated:** `Gold14526`, with OpenAI ChatGPT/Codex
  developing the modified measure, local argument, verification programs, computations,
  and submission at the author’s request; lineage to Hiroaki Hosono (`T-192`, MIT) and
  Joost de Winter (`#1060`, concentric enlargement), and David Ellsworth (2025 packing)
  for Claim B.

## What I Ran

Host: 10-core Apple Silicon macOS (arm64), Apple Clang C++17, project Python 3.14.7
(`.venv/bin/python3`).

| Run | Result | Wall (s) | CPU (s) |
| --- | --- | ---: | ---: |
| Synthetic self-tests (`r1260_selftest.py`, `K0a`–`K0f`) | all `PASS` | ~2 | ~2 |
| Clean-room Claim A premises + 138-pose exact probe (`r1260_premises.py`) | `ok`, 0/138 $< 1$ | ~2 | ~2 |
| Clean-room Claim A full cover (`r1260_cover.cpp`, 4,096 intervals, 8 threads) | `PASS`, 242,661,643 nodes | 288.03 | 1,259.50 |
| Clean-room Claim A negative controls (`K1`–`K4b`) | all refused | ~11.8 | ~18.0 |
| Clean-room Claim B exact verifier + `K6a`–`K6d` (`r1260_local_verify.py`) | `PASS`, 5/5 boxes, 4/4 controls refused | ~5 | ~5 |
| Isolated offline producer replay `lower/verify.py -j 4` | `PASS`, 124,635,773 nodes (exact match) | 56.52 | 198.43 |
| Isolated offline producer replay `lower/verify.py -j 4 --sanitize` (UBSan) | `PASS`, 124,635,773 nodes, 0 UB (exact match) | 106.44 | 291.58 |
| Isolated offline producer replay `lower/cross.py lower/rectangles.txt 540000 -j 4` | `PASS`, 130,163,530 nodes (exact match) | 129.25 | 198.27 |
| Five isolated offline quick replays (`rebuild.py`, `controls.py`, `local.py`, `unique28.py`, `search/check.py`) | all `PASS` (exact log matches) | 8.22 | 3.04 |
| Retained 96-interval diagnostic clean-room run (`out/cleanroom-cover.json`) | hit `MAX_DEPTH = 48` at 11.96M nodes | 4.57 | 17.73 |

Deciding clean-room passes, premises, controls, Claim B verification, and all isolated
offline producer replays (including full UBSan): **~1,978 CPU-seconds (~0.55
CPU-hours)** across ~605 s wall time (~1,998 CPU-seconds / ~0.56 CPU-hours including the
96-interval diagnostic run and synthetic self-tests).

## Relation to the Import

This review is strictly review-only and modifies no register, frontier case, witness,
claim, or campaign file.

- **For the import lane:** `squares28-proof.zip` (`57a3a0b0...`), `squares28.pdf`
  (`c85f3d04...`), and `n28/lower/rectangles.txt` (`b4356e88...`) are verified by
  SHA-256 above; no third-party files were copied into this repository.
  The deciding clean-room receipts are `out/premises-and-probe.json`,
  `out/cleanroom-cover-4096.json`, `out/controls-claim-a.json`,
  `out/controls-claim-a-extra.json`, and `out/cleanroom-local.json`, alongside isolated
  offline producer replay logs `out/source-replay-verify.log`,
  `out/source-replay-verify-sanitize.log`, `out/source-replay-cross.log`, and
  `out/source-quick-replays.log`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
