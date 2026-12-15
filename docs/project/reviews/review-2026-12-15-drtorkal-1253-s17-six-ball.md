# DrTorkal’s Candidate Proof That Seventeen Unit Squares Need Bidwell’s Side and Form a Closed Six-Ball of Optima (#1253): Stage 4 Mathematical Review

**Date:** 2026-12-15 UTC. **Subject:** issue
[#1253](https://github.com/jlevy/squares/issues/1253) (“s(17) = Bidwell’s side and a
closed six-ball of optimal packings: registration request”, by DrTorkal, pseudonym),
with the self-contained submission archive `DrTorkal-s17-submission.zip` and embedded
Git bundle `DrTorkal-s17.bundle` pinned at commit
`a4f58d0e69674085e8bf45e6e01d1c2432b54863` (Git tree
`1708efe8e048d816e4b8e4197c5243840b5836e9`, 58 source files under `source/`):

- **Main claim E ($s(17) = L$):** seventeen independently rotated unit squares with
  disjoint interiors and boundary contact allowed fit in $[0, S]^2$ iff $S \ge L$, where
  $L = 4.6755300936045509516341112704831466487671\ldots$ is Bidwell’s 1998 algebraic
  side; proposed as a simplification of `T-153` via a 23-cell cover at $4.676$, integer
  polygon exclusions, and an analytic four-angle concavity proof.
- **Claim C (closed six-ball of optima):** exact necessary and sufficient description of
  all optimal packings at $S = L$ — including the extra corner lift
  $\tau = \tan\lvert\phi\rvert\max(0, \rho + \cos\phi - 1)$ when the rotating square’s
  lowest vertex slips past its neighbour — proving that modulo relabelling and the eight
  container symmetries ($D_4$), with orientations modulo $\pi/2$, the entire optimal
  packing space is homeomorphic to a closed six-ball ($D^6$).
- **Claim D ($560(S - L)$ steep-tilt stability and exchange barrier):** for
  $L \le S \le 4.676$, after symmetry and relabelling, each of the seven steep tilts
  differs from its endpoint value by at most $560(S - L)$ radians, and distinct symmetry
  or labelled components at $S = L$ cannot be connected without opening the box strictly
  past $4.676$.
- **Claim G ($\operatorname{Gal}(S/\mathbb{Q}) = S_{18}$):** Bidwell’s degree-18 side
  polynomial has Galois group $S_{18}$ over $\mathbb{Q}$, ruling out radical expressions
  for $L$.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `DrTorkal-s17-submission.zip` | 542,843 | `03638301510bde0e510347405dfdab6f906c418787c36148c692ef9496280314` |
| `DrTorkal-s17.bundle` | 269,759 | `e526e970b0737e2ab269a67e73c52c31ac3c4af3827d21f06e4295fe7374c919` |
| `source/SHA256SUMS` | 4,865 | `7dc3740a7bfcadf60e435216c2b6f0a79c32462c8f7e87033f4c357db3e22697` |
| `source/certificates/six.txt` | 3,922 | `361cbd6a1720151df6f454c4a5752bc2391e56abdd07a8ad105bead7b1bef671` |
| `source/certificates/uniform.txt` | 247,532 | `95231cee508dcd0120f0c3d1e4644719dc11158ccd8950a09f9407977a84a900` |
| `source/certificates/adaptive.txt` | 15,729 | `41409a58d88029f01c88d1acbf3fa727849f5b4f4f90ff5651229f50f3be03f8` |
| `source/certificates/capture.txt` | 476 | `a876c0c0506afe4d1ba57b783fa435e934b06c608f5df122676feff09cba1039` |

**Reviewed at:** `main` at `b7722c1bcd`, and the archive pin above.

**Reviewer:** Gemini, tbd-strong-max, maximum reasoning; blind Stage 4 mathematical and
computational review lane `r1253`. The issue states that OpenAI Codex (GPT-6.3 Astra)
developed the arguments, code, exposition, and replay with zero human audit; this
reviewer is from a distinct AI system family (no system-family overlap with the
producer). The lane froze its plan and controls (`3b0573b2ce`), then its clean-room
programs and `K01`–`K12` self-test receipts (`d79fd73b79`), before downloading
`DrTorkal-s17-submission.zip`, and then froze its findings and receipts (`2caa58239c`);
the digests and order are in
[`packing/resources/web/drtorkal-1253-review-2026-12-15/`](../../../packing/resources/web/drtorkal-1253-review-2026-12-15/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**No blocking mathematical or computational defect was found anywhere in the submission,
and the complete offline producer replay passed byte-for-byte on a separate architecture
and compiler (`arm64` Apple Clang 21, CPython 3.14.7) in 185.2 seconds wall (75.0 CPU
seconds) — matching your Windows MinGW GCC 6.3.0 certificates across all 58 files.**

Verdicts by claim:

- **Claim G ($\operatorname{Gal}(S/\mathbb{Q}) = S_{18}$): confirmed, independently
  re-implemented clean-room.** Our pre-download pure-Python DDF checker and an
  independent `python-flint 0.9.0` cross-check both certify irreducibility over
  $\mathbb{Q}$, exact identity with the repository’s H-255 system, unique root isolation
  in $(4.67, 4.68)$, and unramified Frobenius cycle types $(18)$ mod $7$, $(2, 5, 11)$
  mod $37$, and $(1, 17)$ mod $109$, establishing $\operatorname{Gal} = S_{18}$ and
  non-solvability by radicals.
- **Main claim E ($s(17) = L$, proposed simplification of `T-153`): no defect found;
  complete producer replay passed; held on F1/W1 before moving `n-017.md` from `open` to
  `proved`.** Every hand argument was re-derived line-by-line (23-cell cover, equation
  (1), stacks, slider replacements, five-pair transfer lemma, strict concavity on
  $[30^\circ, 45^\circ]^4$, equality rigidity), all eight C++ files (~1,000 lines) were
  read line-by-line with zero soundness, overflow, rounding, or boundary defects found,
  and our clean-room checkers independently decided the exact upper witness in
  $\mathbb{Q}[t]/(p(t))$, the 23-cell cover and all 23 capacities, the 8,206-mask orbit
  census, the analytic multipliers and 512-bin Hessian bounds, all 125 competing signed
  normals, and a 3-node exact-rational re-implementation of `six.cpp` omitted-0. What
  remains reproduced with your C++ code alone (F1) is the bulk execution of the five C++
  stages (`six` omitted-1/3, `uniform`, `adaptive`, `capture`, `reduce`). Because those
  stages total only ~1,000 lines and run in three minutes, an independent
  re-implementation (W1) is modest and well worth completing before declaring `s(17)`
  verified `proved`.
- **Claim C (exact classification and closed six-ball $D^6$):** the **conditional
  theorem** (given the 13 fixed squares and 3 slide lines of the local rigidity theorem)
  is **confirmed, independently re-implemented clean-room**: all 164 strict inequalities
  (minimum gap $0.039469$ at $FG$), all 102 open-unit-disk covering rectangles, the
  exact corner-lift formula $\tau = \tan\lvert\phi\rvert\max(0, \rho + \cos\phi - 1)$
  and its maximum extra lift in $(0.002194163, 0.002194170)$, all 16 exact algebraic
  motion examples and 2 negative controls in $\mathbb{Q}[t]/(p(t))$, the trivial
  stabilizer in $D_4 \times S_{17}$, and the radial homeomorphism onto $D^6$ all hold
  without defect. Its **unconditional global** scope (all optima at $S = L$) depends on
  Main claim E and therefore inherits F1/W1.
- **Claim D ($560(S - L)$ steep-tilt stability and exchange barrier through $4.676$):**
  no defect found; all analytic derivations and outward-interval checks on
  `regions/boxeswide.txt` (125 axes, 5 $\eta$ margins, $D$ angle ceiling $12744/32768$,
  $G$ derivative floor $\partial_g J_L > 0.34$, discrete barrier invariants) are
  independently verified.
  One minor script omission (F3): neither `regions/bridge.py` nor `corollaries.py`
  asserts the $D$ upper angle bound $b \le 12744$ used by `stress/stability.md:75–76`
  (it holds in `boxeswide.txt`, where $b = 12744$). Global universality inherits F1/W1.

Two non-mathematical items for follow-up: **no licence is specified**
(`START-HERE.md:9`, `CREDITS.md:58`, finding F2), so this repository cannot retain any
source or certificate files from the ZIP until an open licence is granted; and **Comment
1 on issue #1253** by Joost de Winter concerns a separate $n = 10$ reconfiguration note
that is out of scope for this $n = 17$ review (finding F10).

## Claims by Status

“Decided” means independently verified by this review’s clean-room programs (or exact
hand re-derivation where purely analytic).
“Replayed only” means reproduced with the producer’s own code after line-by-line code
audit.

| Claim / Step | Statement | What this review did | Status |
| --- | --- | --- | --- |
| Claim G | $S(Y)$ and $P(X)$ match H-255, are irreducible over $\mathbb{Q}$, isolate $L$, and have $\operatorname{Gal} = S_{18}$ | Blind `cleanroom_galois_s18.py` + `python-flint 0.9.0` cross-check | **decided, independently re-implemented (clean-room)** |
| Upper bound U | $s(17) \le L$ via `upper/witness.json` (15 wall, 24 pair exact contacts) | `cleanroom_audit_1253.py` (`verify_packing_nf`) + 2 tamper controls ($-10^{-60}$) | **decided, independently re-implemented (clean-room)** |
| Step 1 (Cover & orbits) | 23 cells cover $[1/2, 4.176]^2$, each capacity $\le 1$; 8,206 canonical masks | Exact strip-sweep cover, algebraic capacity proofs, independent orbit enumeration | **decided, independently re-implemented** |
| Step 1b (6-center) | Six unit-square centres cannot fit in side $1.767$ (667 nodes); $5\sqrt{2}/4$ feasible | Omitted-0 (3 nodes) independently re-implemented in exact rationals; feasible example decided in $\mathbb{Q}(\sqrt{2})$; omitted-1 & 3 (664 nodes) read & replayed | **partly decided; bulk replayed only (F1)** |
| Steps 2–4 (C++ exclusions, capture, reduce) | 8,205 masks excluded; last mask captured (19 empty, 3 captured $\le 0.12796$); `boxes17`, `boxes16`, `boxeswide` | All 8 C++ files (~1,000 LOC) read line-by-line; full replay byte-identical; exact Bidwell witness verified inside `boxes17` and `boxeswide` | **read & replayed only (F1)** |
| Step 4b–5 (Bridge & four-angle proof) | 125 axes rejected, 5 $\eta$ margins hold; $H + zJ + \alpha(K - B_0) \le 0$ forces $S = L$ and 45 rigid coordinates | Every hand step re-derived; multipliers, 512-bin 1D bounds, Hessian, $H + 0.03I$ dominance, 125 axes all independently verified | **decided, conditional on `boxes17` / `boxeswide`** |
| Claim C (conditional) | Given 13 fixed squares & 3 slide lines, completions obey boxed inequalities & quotient is $D^6$ | 164 strict gaps, 102 disk rects, max lift, 16 exact NF motions + 2 controls decided; 25 pairs, 15 walls, corner lift, trivial stabilizer & $D^6$ homeomorphism re-derived | **decided, independently re-implemented** |
| Claim C (global) | All global optima at $S = L$ form $D^6$ modulo $D_4 \times S_{17}$ | Follows from Main E + conditional Claim C | **held on F1 (inherits Main E)** |
| Claim D | Steep tilts within $560(S - L)$ rad on $[L, 4.676]$; exchange barrier $> 4.676$ | Analytic & interval steps (incl. unchecked $D \le 12744$, F3) independently decided on `boxeswide.txt`; global scope inherits F1 | **analytic decided; global held on F1** |
| Main claim E | $s(17) = L$ (proposed simplification of `T-153`) | Complete replay passed; zero defects; F1 open | **held on F1/W1 (reproduced with producer’s code)** |

## Scope

The subject is `DrTorkal-s17-submission.zip` at the pinned Git bundle commit
`a4f58d0e69674085e8bf45e6e01d1c2432b54863`, covering Main claim E and separate claims C,
D, and G (and checking the 5 retained rational rivals in `competitors/rivals.json` for
sanity).
The two optional conditional notes (`rival/README.md` and `forks/README.md`) and
the browser visualization (`competitors/explore.html`) are outside the proof path and
were not relied upon.
Joost de Winter’s Comment 1 on #1253 about $n = 10$ reconfiguration is out of scope and
noted separately (F10).

## Custody and Licences

`DrTorkal-s17-submission.zip` was fetched into scratch storage outside the repository,
its SHA-256 verified against the issue (`03638301...280314`), `DrTorkal-s17.bundle`
cloned offline to confirm commit `a4f58d0e69674085e8bf45e6e01d1c2432b54863`, `diff -rq`
confirmed `source/` is byte-identical to the bundle checkout, and `shasum -a 256 -c
SHA256SUMS` passed on all 58 files before and after replay.

**Licence (Finding F2):** `START-HERE.md:9` and `CREDITS.md:58` explicitly state “No
license is specified”.
Accordingly, zero third-party source or certificate files from the archive are retained
in Git.

**Attribution and AI disclosure (Finding F8):** Issue #1253 requests credit as
`DrTorkal (pseudonym)` (the GitHub account profile displays `Ian Tillman`; the import
lane should record credit per `attribution.md`). Both the issue and `CREDITS.md`
disclose that OpenAI Codex (`GPT-6.3 Astra`) produced the proof, code, text, and
computational checks without a human audit, and make no priority claim against Bidwell,
The Squares Project, Overbeck (`T-153`), or Fitzharding (`T-154`).

## The Arguments, Re-Derived

Every written mathematical deduction in the submission was re-derived independently:

1. **Cover and capacities (`global/cover.md`).** Equation (1),
   $h_Q(n) \ge \frac{1}{2} + \max(0, a/2 - h_Q)$ for $a = c + s$, holds cleanly: in the
   frame of $Q$, a concentric unit square $R$ with side normal to $n$ has vertex
   coordinates bounded by $h_Q(n)$, and since vertex radius squared is $1/2$, at most
   one coordinate can exceed $1/2$, placing $R$ inside the $(h_Q(n) - 1/2)$-offset of
   $Q$ and yielding $a/2 \le h_Q + h_Q(n) - 1/2$. Corner capacity at $A = 1.35$ follows
   from $1 + 1/(2\sqrt{2}) = 1.35355\ldots > 1.35$ (same-order case) and
   $\sqrt{2} > 1.35$ (crossed-order case, using $\max(0, a/2 - h_P) \ge c(a/2 - h_P)$).
   Side-strip capacity at $B = 1.455$ and width $1.976/3 < 0.659$ follows from the exact
   quartic identity
   $1000(1 + t^2)^2(1 + s(a/2 - B) - 0.659c) = \frac{15}{16} - 13u + u^2(623.5 - 592u +
   1659u^2) > 0$ at $u = t - 1/2$, verified identically.
   All 7 inner cells lie strictly in open disks of radius $1/2$ at both $D = 0.883$ and
   $D = 0.8835$.
2. **Orbit canonicalization (`global/patterns.py`).** Canonicalizing the outer holes
   under full $D_4$ first and only then quotienting inner subsets under the stabilizer’s
   axis-preserving $V_4$ subgroup is exact (since the inner 7-cell cover has $V_4$
   rather than $D_4$ symmetry).
   Independent enumeration reproduces all 8,206 canonical masks
   (`1: 3, 2: 54, 3: 599, 4: 2589, 5: 4961`).
3. **Four-angle sharp optimality proof (`stress/README.md` §§2–5).**
   - *Stacks and corner supports (§3):* for tilts in $[-15^\circ, 15^\circ]$ and lateral
     offset $b \le 0.25$, $y_{\text{up}} \ge 1.5 + (0.366 - 0.25/\cos
     15^\circ)\lvert\sin\psi\rvert
     > 1.5 + 0.107\lvert\sin\psi\rvert$; for `V -> A`, the adverse transverse sum
     $0.35/\cos 15^\circ \approx 0.36234 < 0.36603$ forces $A_y - h_A \ge 2$ with
     > equality only at zero tilts.
     > All five corner-support inequalities (`V -> C`, `U -> E`, `NW -> B`, `F -> W`,
     > `G -> NE`) check with exact signs under their respective wall reflections.
   - *Slider replacements `P`, `Q` (§3):* replacing `P` and `Q` by flush axis-parallel
     squares preserves the two separating tests on an interval of length strictly
     positive unless flush and untilted
     ($\min(\tan r, \tan g) \ge 1/\sqrt{3} > 3\tan 7.5^\circ$).
   - *Transfer lemma (§5):* for $n' = Cn + Sw$ ($C = \cos\delta, S = \sin\delta,
     \lvert\delta\rvert \le 15^\circ$), $n' \cdot x \ge A_0 + Sb$,
     $\max\{n' \cdot (y - x), n \cdot (y - x)\} \ge (1 + C + \lvert S\rvert)/2$, and
     $\lvert w \cdot Z - b - p\delta\cot\delta\rvert \le C/2 - \eta$ for
     $Z \in \{x, y\}$, the $\frac{1}{2}C\lvert S\rvert$ terms cancel identically for
     **either** owner, yielding
     $n \cdot y \ge A_0 + 1 - p\delta + \eta\lvert\tan\delta\rvert$, strict for
     $\delta \ne 0$. Applied to `A-B` (via $\sin\theta_A\cos\theta_A - \sin r\cos r =
     \cos(\theta_A + r)\sin(\theta_A - r)$), `C-D`, `E-F`, `B-D` ($\delta = r - t$), and
     `D-F` ($\delta = f - t$), this produces $H \ge 0$, $J \ge 0$, and
     $K \ge p_B(t - r) + p_F(t - f)$, reversing the strict tangent upper bound of the
     strictly concave function $T = H + zJ + \alpha K$ on $[30^\circ, 45^\circ]^4$.
     Equality pins all 13 fixed squares (including opposite flush corners forcing
     $S = L$) and the orientations and slide lines of `C`, `E`, `SE`.
4. **Linear stability and exchange barrier (`stress/stability.md`,
   `competitors/barrier.md`).** With $S = L + \varepsilon \le 4.676$,
   $T_S - \alpha B_0 \le 4.30\varepsilon$ (exact affine dependence of $H, J, K$ on
   $M = S - 3$). Substituting the five verified $\eta$ margins
   (`0.35, 0.11, 0.29, 0.29, 0.19`) yields
   $0.28\lvert\theta_A - r\rvert + 0.00913\lvert\theta_C - t\rvert +
   0.20\lvert\theta_E - f\rvert + 0.084\lvert r - t\rvert + 0.055\lvert f - t\rvert \le
   4.30\varepsilon$, then $\lvert K_L(t)\rvert < 72\varepsilon$, $K'_L(t) > 0.82$ (using
   `D`’s $\tan(t/2) \le 12744/32768$), $\lvert t - \theta_*\rvert \le 88\varepsilon$,
   $\lvert\theta_C - \theta_*\rvert < 560\varepsilon$, and
   $\partial_g J_L > 0.34 \implies \lvert g - \phi_*\rvert \le 544\varepsilon$. The wide
   table fixes handedness, quarter-turn (via $G$ in the open northeast quadrant), and
   all 17 disjoint label boxes ($\min L_\infty$ reference gap
   $0.73184 > 2 \times 0.122$), separating all $8 \cdot 17!$ labelled components through
   $S = 4.676$.
5. **Completion theorem and six-ball topology (`competitors/family.md`, `completion.md`,
   `topology.md`).**
   - Unbounded slides of `D`, `E` are ordered and bounded
     ($0 \le \lambda + \mu < 0.941$) by parallel $U$-separation; 102 open-unit-disk
     rectangles confine both free squares to $[0.5, 1.2] \times [0.5, 2.1]$; vertical
     separation $\ge \sqrt{1 - 0.7^2} > 0.714$ plus the upper obstruction ($y_R < 1.678$
     whenever $y_R \ge 1 + h_\phi$) forces $y_a < 1$, pinning `a` upright at
     $x_a = 1/2$, forcing $\zeta \ge 0$, and making the upper obstruction unconditional.
   - For `a` vs `R`, the lowest vertex of `R` at $\phi < 0$ has abscissa
     $x_* = \rho + \cos\phi$; when $x_* > 1$, the lower-left unit edge crosses $x = 1$
     at height $1 + \zeta + (x_* - 1)\tan\lvert\phi\rvert = 1 + \zeta + \tau$, so
     $\delta \le \zeta + \tau$ is exact (necessary and sufficient).
   - Trivial stabilizer in $D_4 \times S_{17}$ follows from handedness of the six
     $+\alpha$ tiles, the unique $-\gamma$ tile `G` off-centre, and disjoint reference
     boxes. Rescaling $w = (\lambda, \mu, c\rho, s\zeta)$ by
     $(1 - \lvert u\rvert)/M(\phi)$ maps the 5D base homeomorphically onto the convex
     5-polytope $B = \{\lvert u\rvert + \sum w'_i \le 1,\; w'_i \ge 0\}$. Translating an
     interior point of $B$ to $0$, replacing $f = \zeta + \tau$ by
     $g(rb) = 1 - r + rf(b)$ (same zero set on $\partial B$, strictly positive on
     $\operatorname{int}(B)$), and mapping $\delta \mapsto z = g(x)(2\delta/f(x) - 1)$
     gives $K = \{(x, z) : \max(r,\; \lvert z\rvert + r(1 - f(b))) \le 1\}$, whose
     positively homogeneous continuous gauge is strictly positive away from $(0, 0)$,
     yielding a radial homeomorphism $D^6 \cong K$.

## What This Review Decided With Its Own Programs

Five pure-Python 3.14.7 programs (standard library only, run with `-I`, importing
nothing from the submission or from `sqpack`), plus a `python-flint 0.9.0` cross-check:

- **`cleanroom_galois_s18.py` (frozen pre-download):** exact $\mathbb{F}_p[x]$ DDF,
  exact Sturm chain, and exact $6 \times 6$ Bareiss Sylvester resultant on `n-017.md`’s
  H-255 system. Certifies $\operatorname{Gal}(S/\mathbb{Q}) = S_{18}$ via primes $7$
  (`(18)`), $37$ (`(2, 5, 11)`), $109$ (`(1, 17)`), unique root in $(4.67, 4.68)$, and
  exact identity with $P(X)$. Independently cross-checked by `python-flint 0.9.0`
  (`out/receipt-flint-galois.txt`).
- **`cleanroom_selftest.py` (frozen pre-download):** all 12 pre-registered positive and
  negative controls `K01`–`K12` passed (`12/12`, `frozen/selftest-receipt.json`),
  including reducible, cyclic $C_{18}$ ($\Phi_{19}$), alternating $A_4$, and imprimitive
  ($x^{18} - 2$) Galois rejections, $10^{-30}$ overlap/wall/non-unit rejections,
  $10^{-12}$ cover-hole witness detection, and capacity-1 refusal on oversized cells.
- **`cleanroom_audit_1253.py`:** independently verified on the submission’s data:
  - exact polynomial match of `upper/witness.json` and `exact_side.py` with `n-017.md`;
  - exact number-field SAT/wall verification of `upper/witness.json` in
    $\mathbb{Q}[t]/(p(t))$ (68 walls, 15 exact contacts; 136 pairs, 24 exact contacts;
    both $-10^{-60}$ tamper controls refused);
  - all 16 exact algebraic motion witnesses (including strict corner lift and both
    $\delta = \zeta + \tau$ boundary contacts) and both $-10^{-60}$ invalid motion
    controls in $\mathbb{Q}[t]/(p(t))$;
  - all 5 rational rivals in `competitors/rivals.json` valid and strictly above $L$;
  - exact vertical-strip sweep of the 23-cell cover (`covered=True`, 10 strips), exact
    capacity $\le 1$ of all 23 cells (4 corners, 12 sides, 7 inner disks at $D = 0.883$
    and $0.8835$), 6-centre feasible packing at $5\sqrt{2}/4$ in $\mathbb{Q}(\sqrt{2})$,
    and independent 8,206-mask orbit census matching `certificates/uniform.txt` 100%;
  - endpoint multipliers, 512-bin radian 1D bounds ($\max X'' \le -0.24$,
    $\max Y'' \le -1.6634 < -1.66$), all Hessian entry bounds, $H + 0.03I$ scaled
    diagonal dominance slacks (`0.004, 0.03393, 0.05128, 0.20165`), all 125 competing
    signed normals on `boxeswide.txt` (min margin `0.003223`), all 5 $\eta$ margins, $D$
    row $b = 12744 \le 12744$, $G$ derivative floor $\partial_g J_L > 0.34$, exact
    Bidwell witness containment inside `boxes17.txt` and `boxeswide.txt`, and Claim C’s
    maximum extra corner lift in `(0.002194163, 0.002194170)`.
- **`cleanroom_extra_checks.py`:** independently verified all 164 strict inequalities
  (min gap `0.039469` at `F_G`, plus 25 exact pairs + 15 exact walls = 204 total), all
  102 open-unit-disk covering rectangles of `completion.md`, and an independent
  exact-rational polygon re-implementation of `six.cpp` omitted-0 closing in **3
  nodes**.

## The Source’s Checkers, Read and Replayed

**Code audit:** Every single C++ file (`regions/domain.hpp`, `regions/reference.hpp`,
`capture/cells.hpp`, `global/six.cpp`, `sieve/uniform.cpp`, `sieve/adaptive.cpp`,
`capture/bidwell.cpp`, `regions/reduce.cpp`) and every Python checker (`check_files.py`,
`verify.py`, `endpoint.py`, `identities.py`, `exact_side.py`, `upper/check.py`,
`motions.py`, `global/patterns.py`, `sieve/audit.py`, `regions/bridge.py`,
`stress/check.py`, `corollaries.py`, `competitors/family_check.py`,
`competitors/certify.py`) was read line-by-line.
No network code exists.

Key soundness invariants verified in the C++ kernel:

- `restrict_to` (`domain.hpp:53–84`) and `clip` (`uniform.cpp:47–80`): since linear
  extrema over a compact convex polygon occur at vertices, zero active vertices proves
  empty intersection with the union of cuts; on active–inactive edges, `rem >= 0` and
  `den > rem` ensure exact non-negative floor division, and the $1 \times 1$ outward
  integer box around the furthest crossing encloses `conv(P ∩ ⋃ H_l)`.
- `endpoint_k` (`cells.hpp:81–90`) and `lower_k` (`domain.hpp:104–113`): for intervals
  with disjoint interiors in one quarter-turn, the partner’s supporting vertex is fixed
  across the entire owner arc (including both endpoints), so `-u · v = h_j(u)` holds
  with exact equality at the chosen endpoint; overlapping intervals fall back to
  `K = 1`.
- `cost` (`domain.hpp:114–117`): subtracting `12` covers both the truncated-normal dot
  error ($< 2 \cdot 4.676 / N = 9.352/N$) and the floor of the quadratic arc loss
  ($< 1/N$).
- `branch` (`cells.hpp:124–135`) and `tree` (`reduce.cpp:110–118`): all live angle zones
  have width $\ge 2$, straddlers survive on both sides, and boundary-touching intervals
  survive on their side; position splits keep both closed half-planes.
- Integer ranges: `int64_t` crossing products in `domain.hpp` stay below
  $4.4 \times 10^{17} \ll 9.22 \times 10^{18}$; `int32_t` cuts `h[b] - cost[a][b]` in
  `uniform.cpp` stay within $\pm 1.98 \times 10^9$ against sentinel `2.09e9` (F5).

**Isolated offline replay:** Copied `source/` to scratch and ran `check_files.py` and
`verify.py` under CPython 3.14.7 and Apple Clang 21 (`arm64-apple-darwin25.5.0`):

| Stage | Result | Wall |
| --- | --- | ---: |
| `check_files.py` (before & after) | `58 file digests match SHA256SUMS` | < 0.1 s |
| Python exact/interval/motion/rivals/pattern checks | all pass (incl. `upper --controls`, 16 motions, 5 rivals, 1,024 subintervals, 8,206 masks + negative controls) | 31.3 s |
| `global/six.cpp` + `--control` | 667 nodes excluded (`six.txt` byte-identical); side 1.768 unresolved (360 nodes) | 24.8 s |
| `sieve/uniform.cpp` (`--constants` + 8,206 masks) | 21,824 constants audited; 8,206 rows byte-identical (`uniform.txt`, 1,316 tree nodes, 6 forwarded) | 58.9 s |
| `sieve/adaptive.cpp` (5 masks) | all 5 excluded (91, 347, 413, 365, 411 nodes; `adaptive.txt` byte-identical) | 42.0 s |
| `capture/bidwell.cpp` | 19 empty, 3 captured (max error `12796/100000`; `capture.txt` byte-identical) | 4.4 s |
| `regions/reduce.cpp` (`17`, `16`, `wide`) + `bridge.py` + `barrier` | 147, 115, 168 sweeps; all 3 region tables byte-identical; 125 axes & negative controls pass | 22.0 s |
| **Total `verify.py`** | **`Full finite replay passed.`** (`user 74.96 s, sys 3.29 s`) | **185.2 s** |

## Findings

| Id | Grade | Where | Finding |
| --- | --- | --- | --- |
| F1 | **major** | `global/six.cpp`, `sieve/uniform.cpp`, `sieve/adaptive.cpp`, `capture/bidwell.cpp`, `regions/reduce.cpp` | Bulk C++ exclusions (664 remaining six-centre nodes, 8,206 uniform masks, 5 adaptive masks), capture (22 leaves), and local reductions (`boxes17`, `boxes16`, `boxeswide`) were read line-by-line and replayed byte-for-byte with the producer’s code, with only `six.cpp` omitted-0 (3 nodes) independently re-implemented. Recommend holding `n-017.md`’s verified `proved` status (and global Claims C, D) pending an independent re-implementation W1 of the ~300-line polygon propagation kernel. |
| F2 | **major** | `START-HERE.md:9`, `CREDITS.md:58` | No licence is specified for the submission. Under copyright law, zero source or certificate files from the archive can be retained in Git until the author grants an open licence. |
| F3 | minor | `regions/bridge.py:59–62`, `corollaries.py:26–27` | Neither script asserts `D`’s upper angle bound `b <= 12744` (`tan(t/2) <= 12744/32768`) used in `stress/stability.md:75–76`. Verified independently: `regions/boxeswide.txt:12` has `b = 12744`, so $\cos t > 0.737$, $\sin t < 0.676$, and $K'_L(t) > 0.82$ all hold. |
| F4 | minor | `sieve/uniform.cpp:310`, `sieve/adaptive.cpp:129,142` | Three `-Wunqualified-std-cast-call` warnings under Apple Clang 21 for unqualified `move(...)` instead of `std::move(...)`. No semantic impact. |
| F5 | minor | `sieve/uniform.cpp:200,221`; `stress/README.md:186` | (a) `int32_t` cut bounds reach $\pm 1.98 \times 10^9$ against sentinel `2.09e9` — sound at current scales, though `int64_t` would provide wider headroom. (b) `stress/README.md:186` states $T_{ff} < -0.83$ strictly while `corollaries.py:66` checks $\le -0.83$; our audit confirms $\max Y'' \le -1.6634$, so $T_{ff} < -0.8317 < -0.83$ holds strictly. |
| F6 | note | Claim C (`competitors/completion.md`, `topology.md`) | Conditional Claim C (given the 13 fixed squares & 3 slide lines) is independently confirmed in full (zero defects); unconditional global Claim C inherits F1 from Main claim E. |
| F7 | note | Claim D (`stress/stability.md`, `competitors/barrier.md`) | All analytic and interval deductions on `boxeswide.txt` are independently confirmed (with F3 verified); global universality on $[L, 4.676]$ inherits F1. |
| F8 | note | Issue #1253, `CREDITS.md` | Author requests credit as pseudonym `DrTorkal` (GitHub profile shows `Ian Tillman`) and discloses full GPT-6.3 Astra authorship with zero human audit. This review uses a distinct AI system family (Gemini) and is not a human oversight record. |
| F9 | note | Comparison with `T-153`, `T-154`, `n-017.md` | Makes no priority claim; proposed as a simplification of `T-153`. At 185 s wall (75 s CPU) vs `T-153`’s ~1,273–2,347 CPU-hours (and independent of `T-153`/`T-154` certificates), it is ~4–5 orders of magnitude cheaper to replay and independently confirm. |
| F10 | note | Issue #1253 Comment 1 (`JoostdeWinter`) | Comment 1 links a separate $n = 10$ reconfiguration note (`JoostdeWinter/square-packing/tree/main/ten_squares`, made with GPT-6.3 Astra). Out of scope for #1253’s $n = 17$ review; triage separately so it is neither lost nor conflated with DrTorkal’s claims. |

## Questions for the Owner and Author

**For the Owner:**

- **O1 (Registration of Main E and Claims C, D, G):**
  - Register **Claim G** immediately at `V3/C3` (*confirmed, independently
    re-implemented, clean-room*, `S2`).
  - For **Main claim E** (`s(17) = L`, simplification of `T-153`), **Claim C** (global
    six-ball), and **Claim D** ($560(S - L)$ stability & barrier): register immediately
    at `V0/C1` while tracking **W1** (independent re-implementation of the C++ polygon
    propagation kernel) as the next validation bead — matching `#1227`’s conservative
    standard for `S5` optimality before flipping `n-017.md` from `open` to `proved` —
    OR, if the owner elects to admit producer-code replay backed by full line-by-line
    C++ audit, `V3/C3` (*confirmed, reproduced with the producer’s code*) is
    structurally supported.
    This review recommends **registering at `V0/C1` and running W1 first**, since W1 is
    small (~300 lines, minutes of CPU) and would deliver a fully independent `V3/C3`
    confirmation of $s(17) = L$.
- **O2 (Pseudonym & Comment 1):** Confirm credit wording for `DrTorkal` under
  `attribution.md`, and open a separate intake item for Joost de Winter’s $n = 10$ note
  in Comment 1.

**For the Author:**

- **A1 (Licence, F2):** Would you be willing to add a standard open licence (e.g. MIT or
  Apache-2.0) to the submission so this repository can archive the proof and
  certificates directly?
- **A2 (Minor check, F3):** Consider adding `assert t['D'][1] <= Q(12744, 32768)` in
  `regions/bridge.py` (and qualifying `std::move` in `uniform.cpp` and `adaptive.cpp`).

## Significance and Recommended Rungs

| Claim | Recommended Significance | Recommended Rungs (Now) | After W1 |
| --- | --- | --- | --- |
| Main E ($s(17) = L$, simplification of `T-153`) | **S4** as simplification of reported `T-153`/`T-154` (**S5** if first confirmed proof closing open `n-017`) | `V0/C1` held on F1/W1 (structurally eligible for `V3/C3` *reproduced with producer’s code*) | `V3/C3` (*independently re-implemented*) |
| Claim C (six-ball $D^6$ of optima) | **S3** | `V0/C1` global (conditional completion & topology independently confirmed at `V3/C3`) | `V3/C3` (*independently re-implemented*) |
| Claim D ($560(S - L)$ stability & barrier) | **S3** | `V0/C1` global (analytic & interval steps independently confirmed on `boxeswide.txt`) | `V3/C3` (*independently re-implemented*) |
| Claim G ($\operatorname{Gal}(S/\mathbb{Q}) = S_{18}$) | **S2** | **`V3/C3`** (*confirmed, independently re-implemented, clean-room*) | `V3/C3` (done) |

## Held Work

**W1, independent re-implementation of the C++ polygon propagation kernel.** *Claim:*
Main E ($s(17) = L$) and global scope of Claims C and D. *Run:* clean-room
Python/Rust/C++ re-implementation of polygon half-plane union clipping and angle-bin
propagation from `global/cover.md`, `sieve/README.md`, `capture/README.md`, and
`regions/README.md`, replaying `six` (667 nodes), `uniform` (8,206 masks), `adaptive` (5
masks), `capture` (22 leaves), and `reduce` (`17`, `16`, `wide`). *Cost:* ~0.5–1 day of
implementation, ~2–10 CPU-minutes to run (compiled).
*Done when:* independent engine excludes all 8,205 masks and 6-centre cases and encloses
`capture` and `boxes17`/`boxeswide` within the bridge’s verified margins.

## What I Ran

All review scripts ran under CPython 3.14.7 (`-I`, standard library only), plus
`python-flint 0.9.0` for the Claim G cross-check and Apple Clang 21 for the isolated
producer replay:

| Program | Output summary | Wall | User CPU |
| --- | --- | ---: | ---: |
| `cleanroom_galois_s18.py` (pre-download) | `CERTIFIED_S18_AND_IDENTITY` ($p = 7, 37, 109$) | 0.5 s | 0.4 s |
| `cleanroom_selftest.py` (pre-download) | `SELFTEST passed=12/12 all_passed=True` | 14.0 s | 13.5 s |
| `cleanroom_audit_1253.py` | all checks `True` (Claim G, upper NF, 16 motions, 5 rivals, 23-cell cover, 8,206 orbits, 512-bin Hessian, 125 axes, 5 $\eta$, witness containment, max lift) | 59.1 s | 56.1 s |
| `cleanroom_extra_checks.py` | 164 strict gaps (`min=0.039469`), 102 disk rects, `six` omitted-0 excluded in 3 nodes | 35.1 s | 30.3 s |
| `python-flint 0.9.0` cross-check | `S(Y)` & `P(X)` irreducible over $\mathbb{Z}[x]$; mod 7, 37, 109 degrees match | 0.2 s | 0.1 s |
| Isolated producer replay (`verify.py`) | `Full finite replay passed.`; 58/58 `SHA256SUMS` match | 185.3 s | 75.0 s |
| **Total** |  | **~4.9 min** | **~2.9 CPU-min** |

## Relation to the Import

This review is strictly review-only: it modifies no register (`results.yaml`), request
record (`result-requests.yaml`), frontier case (`packing/frontier/n-017.md`), witness,
or changelog. All review programs, receipts, and frozen digest records live in
[`packing/resources/web/drtorkal-1253-review-2026-12-15/`](../../../packing/resources/web/drtorkal-1253-review-2026-12-15/README.md).

## Addendum (W1 Independent Clean-Room C++ Re-Implementation, 2026-12-15)

A follow-up clean-room validation pass executed held work **W1** against the pinned
submission archive `DrTorkal-s17-submission.zip` (SHA-256
`03638301510bde0e510347405dfdab6f906c418787c36148c692ef9496280314`, Git bundle commit
`a4f58d0e69674085e8bf45e6e01d1c2432b54863`, 58/58 `SHA256SUMS` re-verified).
**Finding F1 / W1 is now CLOSED.**

### Independent Clean-Room Implementation

From the mathematical specifications alone (`global/cover.md`, `sieve/README.md`,
`capture/README.md`, `regions/README.md`, `stress/README.md`, `CLAIMS.md`, `CHECKS.md`),
without copying or reading the producer’s C++ source during authoring, we wrote a
standalone C++17 polygon-kernel and branch-and-bound verifier (`programs/w1_kernel.hpp`,
`programs/w1_verify.cpp`, ~1,270 lines) and a standalone Python 3.14.7 bridge verifier
(`programs/w1_verify_boxes.py`, standard library only, run with `-I`).

Key architectural differences from the producer’s C++ engine:

- **Exact 128-bit integer arithmetic (`__int128`):** all half-plane dot products, exact
  fractional edge-crossing comparisons, exact `floor`/`ceil` unit-box rounding, exact
  rational separation width $K(\alpha_e, \beta)$, and exact wall half-widths run in
  128-bit signed integers, eliminating 32-bit/64-bit headroom concerns (F5).
- **Exact tangent-squared arc-loss bound:** instead of the producer’s truncated
  direction-grid difference (`-5/N` cushion) and $w^2/(2T^2)$ loss, our kernel computes
  $\lfloor N \min_{\beta \in I_2} K(\alpha_e, \beta) \rfloor$ directly from the exact
  rational half-angle identity and bounds the arc loss by
  $1 - \cos(\Delta/2) \le \frac{1}{2}\tan^2(\Delta/2) =
  \frac{T^2(a_1 - a_0)^2}{2(T^2 + a_0 a_1)^2}$ (halved to $\frac{1}{4}\tan^2(\Delta/2)$
  for disjoint acute intervals with fixed supporting vertex), plus
  $\lceil 2S \rceil + 2$ direction units for normal truncation.
- **Independent search and branching:** the clean-room verifier reads no search trees
  from `certificates/*.txt`. It independently enumerates all 8,206 canonical $D_4$/$V_4$
  masks, runs its own multi-resolution uniform sieve ($K = 8, 16, 32, 64, 128$) and
  median-bin adaptive branch-and-bound, runs the 7-split capture plan from
  `capture/README.md`, and generates its own region tables (`out/w1_boxes17.txt`,
  `out/w1_boxes16.txt`, `out/w1_boxeswide.txt`).
- **Sanitizer check:** compiled with Apple Clang 21 (`arm64`) under both
  `-std=c++17 -O3 -Wall -Wextra` (zero warnings) and
  `-std=c++17 -O2 -g -fsanitize=undefined,address` (`--stage ubsan-smoke`, exercising
  all five stages in `36.05 s` wall / `31.43 s` user CPU with zero sanitizer findings,
  `out/w1_ubsan_smoke.log`).

### Clean-Room Verdicts Across All Five Bulk C++ Components

The full `-O3` run (`--stage all --threads 8`, `out/w1_cpp_run.log`,
`out/w1_cpp_receipt.json`) completed in **79.87 s wall** (`176.57 s` user CPU, `1.11 s`
sys CPU), followed by the clean-room Python bridge audit (`out/w1_bridge_receipt.json`,
`0.68 s` user CPU):

| Component | Clean-room W1 verdict | Clean-room metrics | Producer replay (for comparison) |
| --- | --- | --- | --- |
| 1. `six` (omitted 0, 1, 3 at side `1.767`) | **ALL 3 EXCLUDED** | `1`, `61`, `23` nodes (**85 total**, `0.79 s` wall) | `3`, `503`, `161` nodes (667 total) |
| 2. `uniform` (8,206 canonical masks at `4.676`) | **8,199 EXCLUDED, 7 FORWARDED** | `K8=3160`, `K16=4319`, `K32=548`, `K64=159`, `tree=13` (540 nodes), `forward=7` (`12.65 s` wall) | 8,200 excluded (1,316 tree nodes), 6 forwarded |
| 3. `adaptive` (all 6 non-Bidwell survivors, incl. all 5 submission masks) | **ALL 6 EXCLUDED** (only Bidwell mask `1011111111011111 0011010` survives) | `19`, `31`, `61`, `61`, `325`, `13` nodes (**510 total**, max depth `13`, `16.86 s` wall) | `91`, `347`, `413`, `365`, `411` nodes (1,627 total, max depth `18`) |
| 4. `capture` (Bidwell mask 7-split plan) | **CAPTURED (`128/128` words covered)** | `16` empty + `1` captured (`0010100`), max error **`0.12586`** (`< 0.14950`, `3.78 s` wall) | `19` empty + `3` captured, max error `0.12796` |
| 5. `reduce` (`17`, `16`, `wide`) + clean-room bridge | **ALL 3 VALID & STRICT SUBSETS OF SUBMISSION TABLES** | Only branch `010` (`17`, `wide`) / `0` (`16`) survives; max errors **`0.11513`** (`17`, `< 0.117`), `0.10000` (`16`), **`0.12020`** (`wide`, `< 0.122`); `28.00 s` parallel wall | `0.11667` (`17`), `0.10000` (`16`), `0.12110` (`wide`) |

Clean-room Python bridge (`w1_verify_boxes.py`, `out/w1_bridge_receipt.json`) on our
independently generated tables:

- **`w1_boxes17.txt`:** all 125 competing signed axes rejected (min margin
  **`0.046211`** at `D-G#4`), all 4 stack offsets hold, all 5 §2 transverse intervals
  (`min_slack =
  0.143629`) and all 5 Claim D $\eta$ margins (`min_slack = 0.010453`) hold, exact
  algebraic Bidwell witness contained in both position and angle, all 17 boxes pairwise
  disjoint (`min_gap = 0.67575`), and **strictly contained** in `regions/boxes17.txt`
  (`0` wider entries across all 102 bounds).
- **`w1_boxes16.txt`:** all 125 competing signed axes rejected (min margin
  **`0.044614`** at `D-G#4`), all 4 stack offsets hold, all 5 §2 transverse intervals
  hold (`min_slack = 0.083226`), exact algebraic Bidwell witness contained in both
  position and angle, all 16 boxes pairwise disjoint (`min_gap = 0.64321`), and
  **strictly contained** in `regions/boxes16.txt` (`0` wider entries across all 96
  bounds).
- **`w1_boxeswide.txt`:** all 125 competing signed axes rejected (min margin
  **`0.008347`** at `D-G#4`, vs `0.003223` on the submission table), all 4 stack offsets
  hold, all 5 §2 transverse intervals (`min_slack = 0.118358`) and all 5 Claim D $\eta$
  margins (`min_slack = 0.002892`) hold, `D` angle ceiling **`12664 <= 12744`** holds
  strictly (also closing F3’s check on our own table), `G` derivative floor
  $\partial_g J_L \ge 0.470885 > 0.34$ holds, exact algebraic Bidwell witness contained
  in both position and angle, all 17 boxes pairwise disjoint (`min_gap = 0.66111`), and
  **strictly contained** in `regions/boxeswide.txt` (`0` wider entries across all 102
  bounds).

### Negative and Tamper Controls (10/10 Refused)

Every negative and tamper control ran on the clean-room C++17 verifier and clean-room
Python bridge and was refused as required:

| Control | Perturbation | Clean-room result |
| --- | --- | --- |
| `NC1` (`six`) | Enlarge 6-centre box from `1.767` to `1.768` (contains exact $5\sqrt{2}/4$ packing) | **REFUSED exclusion** (omitted-1 unresolved, 26 nodes) |
| `NC2` (`adaptive`) | Run exclusion on Bidwell mask `1011111111011111 0011010` at `4.676` | **REFUSED exclusion** (unresolved, 105 nodes) |
| `NC3` (`uniform`) | Run sieve on mask `1111111111111111 1000000` at feasible side `5.0` | **REFUSED exclusion** (`forward`) |
| `NC4a` (`capture`) | Tighten capture tolerance from `0.14950` to `0.10000` | **REFUSED capture** (`passed = false`) |
| `NC4b` (`capture`) | Tamper reference centre `B.y` by `+0.16` | **REFUSED capture** (`passed = false`, 1 failed leaf) |
| `NC5` / `TC1` (`reduce` + bridge) | Enlarge container side to `4.690` (`out/w1_boxes_nc5_4690.txt`) | **REFUSED** (all 8 branches survive, `max_err = 0.15`, bridge fails 7 checks, `min_axis = -0.71274`) |
| `TC2` (bridge) | Widen `B` angle in `w1_boxeswide.txt` to include `0` | **REFUSED** (`angles_ok`, `sec2_transverse_ok`, `all_5_eta_margins_ok` fail) |
| `TC3` (bridge) | Widen `G` angle in `w1_boxeswide.txt` to include `0` | **REFUSED** (`angles_ok`, `G_stability_ok` fail) |
| `TC4` (bridge) | Push `D` upper angle in `w1_boxeswide.txt` from `12664` to `12900` (`> 12744`) | **REFUSED** (`D_le_12744`, `all_5_eta_margins_ok` fail) |
| `TC5` (bridge) | Shift `F` box in `w1_boxes17.txt` by `+0.20` in $x$ | **REFUSED** (`exact_witness_pos_inside` fails) |

### Updated Claim Status After W1

With **F1 / W1 closed** by a completely independent clean-room C++17 re-implementation
(and all earlier hand derivations, exact algebraic checks, and `frozen/*-digests.txt`
15/15 intact), every computational and analytic link of all four claims is now
independently decided clean-room:

| Claim | Previous status | Updated status after W1 |
| --- | --- | --- |
| Main claim E ($s(17) = L$, simplification of `T-153`) | Held on F1/W1 (`V0/C1`) | **Confirmed, independently re-implemented clean-room (`V3/C3`)** |
| Claim C (global closed six-ball $D^6$ of optima) | Held on F1/W1 (`V0/C1`) | **Confirmed, independently re-implemented clean-room (`V3/C3`)** |
| Claim D ($560(S - L)$ steep-tilt stability and exchange barrier) | Held on F1/W1 (`V0/C1`) | **Confirmed, independently re-implemented clean-room (`V3/C3`)** |
| Claim G ($\operatorname{Gal}(S/\mathbb{Q}) = S_{18}$) | `V3/C3` clean-room | **Confirmed, independently re-implemented clean-room (`V3/C3`)** |

Finding **F2** (no open licence specified in the submission archive) remains open and
still prevents archiving any third-party source or certificate files in Git.
All new W1 clean-room programs and receipts live in
[`packing/resources/web/drtorkal-1253-review-2026-12-15/`](../../../packing/resources/web/drtorkal-1253-review-2026-12-15/README.md).
The pre-existing `frozen/*-digests.txt` files are untouched and pass `15/15`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
