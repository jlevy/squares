# Joost de Winter’s Local-Minimality Certificates for 22 Algebraic Packings (#1223): Stage 4 Mathematical Review

**Date:** 2026-12-13 UTC. **Subject:** the claims of issue
[#1223](https://github.com/jlevy/squares/issues/1223) (“Local minimality certificates
for 22 algebraic square packings below 325”, filed 2026-12-12T09:53:36Z by the account
`JoostdeWinter`), with the archive `attachments/local-minima-22.zip` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/97eaa74bf7f18730136682ca3f39b1ca7aecb27d)
at commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d` (Git blob
`bd6483e49b84b8f1348ae7bcb7f5de605566b60e`, 781,744 bytes, SHA-256
`f27e99f8bcb9a23663fbc1c10ce1cd89a052edeb238549129e9973a60af23860`; its `SHA256SUMS`
lists the other 128 members, and all 128 match):

- for each of 22 algebraic configurations, at 127, 130, 147, 154, 175, 183, 199, 206,
  210, 211, 236, 241, 260, 261, 262, 267, 270, 298, 303, 304, 306 and 307, given by
  `main/algebraic/nN.json` with side $L_*$, every packing of the same unit squares in
  $[0, L]^2$ close enough to the configuration has $L \ge L_*$, with every square moving
  and turning on its own, contacts free to open, and motions at the same side allowed;
- at 206 the neighbourhood is explicit: every centre coordinate within $10^{-9}$ and
  every half-angle tangent within $10^{-11}$ of the configuration’s;
- `results.csv` gives each $L_*$ rounded up at 24 places, from
  `11.800793726614962238505096` at 127 to `17.979230960383883266825440` at 307;
- the results are local, no frontier change is requested, and the existing arrangement
  credits are to be kept.

| Member | Bytes | SHA-256 |
| --- | ---: | --- |
| `PROOF.md` | 17,238 | `da124a12401668718eb36f93125b8f70e8a6b7e6ed0eb0e83d7ec83fb4a0d86e` |
| `PROOF175.md` | 6,013 | `f4f9147007c3d665b1f101f8558c95f22a094e38614c4589ac0c04ac94a93d13` |
| `n206/UNRESTRICTED206.md` | 10,492 | `b26833b143137d8916b623c1023b4dadbf0df208a421b66354a16d4b13a6e6c5` |
| `verify.py` | 2,946 | `1b81ac7f8090f6919c77f78e50b662ceb23ec9f749fd6e27e320e181188053e2` |
| `results.csv` | 2,240 | `73f3208acc20f4b4fa0b54ce79fc57264da7342cad1689ddb8ea86b46f856a8c` |
| `main/lift.py` | 10,694 | `53040ca22beb8da4868d57e92f31fd1ec0c39c3c30bfa6417500b7daff4d01c4` |
| `main/optimum.py` | 7,649 | `c0ce384cd85e43792971430684a579368c448eebb6adc20ec8b014cae8b48b28` |
| `main/check.py` | 6,100 | `5c06203dd7d033cecdba3ba47efadce567917967a8c48f80e9d8b0450586bac6` |
| `main/freecheck.py` | 9,512 | `b065520ba9c909f52f8bf5c538628ffb5f0095d267dfc3e20898e6205b229954` |
| `n206/unrestricted206.py` | 8,614 | `fe18e714f1fb123a877c822c2eefce2e0040c40e2f32346ab54199513bc6a26a` |

**Reviewed at:** `main` at `0c7c343063`, and the pin above.

**Reviewer:** Claude, tbd-strong-max, maximum reasoning: an AI agent run as the blind
Stage 4 mathematical review lane `r1223` of the intake pass of 13 December 2026 (epic
`think-gvta`). The import bead is `think-1jzh`, with `think-guq9` for the configuration
at 261 and `think-lgv0` for the one at 303. The issue and the archive’s README name
GPT-6.3 Astra as the AI assistance, so the producer’s tools and this reviewer are not of
one system family (F13). The lane froze its plan and controls, then its programs, then
its findings, before it opened any program of the archive; the digests and the order are
in
[`packing/resources/web/de-winter-1223-review-2026-12-13/`](../../../packing/resources/web/de-winter-1223-review-2026-12-13/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: nothing found against your argument, and the local minimum is decided
independently at ten of the 22 counts.** At the other twelve it is not decided here: it
rests on your second-order argument, which I read and found sound, and on your programs,
which print exactly what your records say.

Squares are numbered from 0, as in your JSON files.

| Count | $L_*$ rounded up at 24 places | Configuration and packing | First order in my model | Local minimum, here |
| ---: | --- | --- | --- | --- |
| 127 | `11.800793726614962238505096` | decided | kernel of dimension 1 | read and replayed |
| 130 | `11.902430645982015739679323` | decided | kernel 2 | read and replayed |
| 147 | `12.651043553172632772258401` | decided | positive stress | **decided** |
| 154 | `12.921100940761680549727372` | decided | positive stress | **decided** |
| 175 | `13.764050051543175143782301` | decided, exactly in the degree-9 field | positive stress once squares 97 and 142 are eliminated | **decided** |
| 183 | `13.999580178736252501941476` | decided | positive stress | **decided** |
| 199 | `14.613209875631443615196639` | decided | positive stress | **decided** |
| 206 | `14.860158663391903236691650` | decided | positive stress | **decided**; your box read and replayed |
| 210 | `14.971210632445025053223527` | decided | kernel at most 4 | read and replayed |
| 211 | `14.993549626299421038785595` | decided | positive stress | **decided** |
| 236 | `15.861934390607358617085180` | decided | kernel 1 | read and replayed |
| 241 | `15.987117095150238758161887` | decided | positive stress | **decided** |
| 260 | `16.633520939839750616275671` | decided | kernel 2 | read and replayed |
| 261 | `16.671025212790095095141791` | decided | kernel at most 4 | read and replayed |
| 262 | `16.698115018699394428085086` | decided | positive stress | **decided** |
| 267 | `16.838815269948262260266094` | decided | kernel 1 | read and replayed |
| 270 | `16.927314216351701359370381` | decided | kernel 1 | read and replayed |
| 298 | `17.776880389305221166342819` | decided | kernel 1 | read and replayed |
| 303 | `17.901789273153008696718229` | decided | kernel 2 | read and replayed |
| 304 | `17.920944093340242061018813` | replayed only (F3) | not run | read and replayed |
| 306 | `17.963433717491425739414206` | decided | positive stress | **decided** |
| 307 | `17.979230960383883266825440` | decided | kernel 2 | read and replayed |

- **Clean-room decisions.** Programs of my own, frozen before any program of yours was
  opened, rebuilt each contact system from your `main/algebraic/nN.json` and decided, at
  21 counts: a unique exact solution in a box of radius $10^{-60}$ about your stored
  root, by a Krawczyk test in rational interval arithmetic; that it is a packing, with
  every contact exact; and that every 24-place side of `results.csv` and every 12-place
  side of `README.md` is the exact ceiling of the enclosed side.
- **Local minimality at ten counts,** by a first-order argument in a model of my own in
  which every square has its own centre and angle: positive weights on necessary
  inequalities balance the side exactly, and every coordinate they leave untouched is
  free. The theorem and its proof are in [My Decisions](#my-decisions).
  At 175 it needed the middle squares 97 and 142 eliminated through your endpoint
  inequality $\lVert d_j \rVert \ge 1$, used directly, with its equality at your
  configuration decided exactly in the degree-9 field of the side; `PROOF175.md` builds
  a virtual placement instead, which I also checked.
- **Your argument.** I read `PROOF.md`, `PROOF175.md` and `n206/UNRESTRICTED206.md` as
  mathematics and re-derived the joint certificate of section 4 (the injectivity, the
  bound (2), the absorption), the virtual placement at 175, and at 206 the guard, the
  chain sections, the affine lower bounds and the sign certificate.
  I found no gap.
- **Your programs reproduce.** Every program of the archive, `verify.py` for all 22,
  `n206/unrestricted206.py`, the four programs of `main/`, and the programs of the
  polynomial and minimal-polynomial folders, ran here in about two CPU-minutes in all.
  Each prints what your records hold, byte for byte.
  `main/optimum.py` has no record of its own; its lines match `records/local.txt` except
  the multiplier field at 175, 236 and 262, where it prints the seed weights’ bound and
  `main/lift.py` the joint one.
- **261 and 303.** Your configurations there are strictly below the registered best
  packings: by $1.8127 \times 10^{-11}$ against T-351 (Evan Daniel) and
  $3.4816 \times 10^{-12}$ against T-278 (Doğa Özden), decided exactly.
  Rational packings built from them, with positive clearance, are valid, and each lies
  below the registered packing even when that is shrunk to first contact.
  You claim neither; my [first question](#questions-for-the-author) asks whether you
  want them recorded.

Thirteen findings, all notes.
There are four [questions](#questions-for-the-author).

## Claims by Status

*Decided* means decided by this review’s own clean-room programs, in exact rational or
rational interval arithmetic.
*Replayed only* means the source’s program, or the project’s own, was run here and
printed what the source says.
*Measured* means a measurement that decides nothing.
*Read only* means the statement was read and nothing was run.

| Claim | Status | Result |
| --- | --- | --- |
| Each stored root encloses an exact solution of its contact system, stationary where the input says so | decided at 21 counts; replayed only at 304 | true at 21 (F3 for 304) |
| Each configuration is a packing in $[0, L_*]^2$ | decided at 21; replayed only at 304 | true at 21 |
| The 24-place sides of `results.csv` and the 12-place sides of `README.md` | decided at 21 | each is the exact ceiling (F12) |
| Local minimum under independent motion, contacts free to open | decided at 147, 154, 175, 183, 199, 206, 211, 241, 262 and 306; replayed only at the other twelve | true at ten (F1); the replay prints `records/local.txt` (F2) |
| The quadratic bound and the joint certificate (`PROOF.md` sections 2 and 4) | read; replayed only | sound as I read it |
| The middle squares at 175 (`PROOF175.md`) | read; a different route decided | sound; the elimination route decided (F1) |
| The explicit box at 206 (`n206/UNRESTRICTED206.md`) | read; replayed only | sound in outline; prints `records/explicit206.txt` (F7) |
| The nullity column of `README.md` | measured in my model | the same dimension at 18 counts; 0 at 175 after the elimination, where you print 1; at most 4 where you print 1 at 210 and 261 (F1, F2) |
| `main/freecheck.py`, the second geometry check | replayed only | prints `records/geometry-independent.txt` |
| Five previously known minimal polynomials (175, 199, 206, 262, 267) | decided at 175; replayed only at all five | at 175 the degree-9 polynomial vanishes at the side and equals `n175-262/coefficients.json` (F11) |
| The polynomials at 55, 71 and 304, and the minimax at 55 | replayed only | print their records; not reviewed (F11) |
| 261 and 303 below the registered best packings | decided; measured against the register | new under the rule for re-certifications (F8) |
| No frontier change requested; credits kept | read |  |
| Prepared with AI assistance from GPT-6.3 Astra | read only | (F13) |

## Scope

**Read before the plan was frozen.** The lane’s brief; `AGENTS.md`; stage 4 of
`result-import.md`; the review records, run-code and significance sections of
`epistemics.md`; the [review of #1214](review-2026-12-12-de-winter-1214-n210-upper.md)
with its packet README and the heads of its plan and findings, as the precedent; the
triage entry of #1223 on the triage commit `e7d74dc3e6`; the notes of `think-1jzh`, the
descriptions of `think-guq9` and `think-lgv0`; the draft acknowledgement of lane t1213d;
the body of #1223. Of the archive, as mathematics and data: `README.md`, `PROOF.md`,
`PROOF175.md`, `n206/UNRESTRICTED206.md`, `results.csv`, `records/local.txt`, the 22
inputs `main/algebraic/nN.json`, `n206/model206.json`, and the first fields of
`main/seeds/n175.json` and `main/normal/n175.json`. On `main`: the frontmatter of
`packing/frontier/n-261.md` and `n-303.md`, the head of the witness at 261, the help of
`devtools.measure_identity` and `devtools.contraction_margin`, and the `evand-cert`
adapter of `devtools.upper_bound_reports`.

**Read between the plan and the findings, as data.** `records/geometry-independent.txt`,
`records/explicit206.txt` and `n175-262/coefficients.json`; the house witnesses at 175,
206, 261 and 303.

**Read after the findings were frozen.** Every program of the archive, `ISSUE-local.md`
and `ISSUE-polynomials.md`, the remaining files of `records/`, and on `main` the entries
T-261, T-124, T-363 and T-364 and the data retained for T-261 (F10).

**Not read.** The reviews of T-261 (23 October), T-363 and T-364 (6 December), and
`attachments/exact-sides-11.zip`, which the archive cites for the earlier receipts at 55
and 71. The construction histories that the archive’s README links on squaremath.org
were not opened: this session’s network reaches GitHub and PyPI only, and no claim
reviewed here rests on them.

The polynomial claims at 55, 71 and 304, the minimax at 55 and the five minimal
polynomials are claims of the archive that the issue does not make.
They were priced and replayed here, not reviewed (F11).

## Custody and Licences

The archive was unpacked twice, for the data and for the replay, each time into a fresh
scratch directory outside the repository, and its `SHA256SUMS` was checked each time
(128 of 128). Every program of it ran under `-I -B`, started from outside its folder.
The archive has no licence member; by the triage record the source repository’s
`LICENSE` is MIT (Joost de Winter, 2026). `n206/model206.json` is
`main/algebraic/n206.json` byte for byte.

The packet retains none of the archive’s files: only digests, this lane’s programs and
receipts, and the output the archive’s programs printed here.

## The Claim, Re-Derived

A sound proof that a configuration $P_*$ with side $L_*$ is a local minimum needs:

- **H1, the configuration.** The stored root encloses an exact solution of the contact
  system (with the stationarity equations where the input says so), and $L_*$ is its
  first coordinate.
- **H2, feasibility.** $P_*$ is a packing: every square in $[0, L_*]^2$, every pair with
  disjoint interiors.
- **H3, the contact model.** Each inequality used is necessary for feasibility in a
  neighbourhood and smooth there: a unique separating axis for each non-parallel
  contact, sections that cross the faces they claim, exact wall constraints.
- **H4, first order.** Positive weights on those inequalities balance the side, in
  coordinates in which every square moves and turns on its own.
- **H5, degenerate directions.** What first order leaves free is either exactly free or
  covered by a second-order or special argument.
- **H6, the passage to the claim.** H1 to H5 imply $L \ge L_*$ in a neighbourhood, with
  contacts opening and motions at the same side allowed.
- **H7, at 206 only.** Every step holds uniformly in the stated box.

| Hypothesis | This review | The archive |
| --- | --- | --- |
| H1 | decided at 21 counts | `main/check.py`, `main/freecheck.py`; replayed |
| H2 | decided at 21 counts | the same; replayed |
| H3 | proved for my four kinds of inequality, and certified at each count | `PROOF.md` section 3; read |
| H4 | decided at ten counts | `main/lift.py`; replayed |
| H5 | exact freeness decided at ten counts; elimination at 175 | sections 2 and 4, `PROOF175.md`; read and replayed |
| H6 | proved here (the theorem below) | section 4; read and re-derived |
| H7 | not decided | `n206/UNRESTRICTED206.md`; read and replayed |

## My Decisions

### The Model

The coordinates are $y = (L, (a_i, b_i, \theta_i)_i)$: the side, and for every square
its centre $c_i = a_i u_i^* + b_i v_i^*$ in the fixed axes of its reference orientation,
and its angle. Every square moves and turns on its own.
Four kinds of inequality are used, each zero at the reference point $y^*$:

- **a wall corner:** $p_x \ge 0$ or $L - p_x \ge 0$ (and in $y$) for a touching corner
  $p$;
- **a corner on an edge,** for a non-parallel contact whose separating axis $n_a$ is
  forced: $n_a \cdot (p_b - c_a) - \tfrac12 \ge 0$, with $n_a$ turning with square $a$;
- **a section of a face contact,** for parallel squares $i$, $j$ in contact along $e_j$,
  at a rational offset $s$ strictly inside the overlap:
  $e_j \cdot (c_j - c_i) - s\, e_j \cdot f_i - \tfrac12 (1 + e_j \cdot e_i) \ge 0$;
- **an elimination,** at 175 only, for a middle square held by a corner $P$ and a corner
  $Q$ on opposite faces: $\lVert P - Q \rVert - 1 \ge 0$, the inequality
  $\lVert d_j \rVert \ge 1$ of `PROOF175.md`.

**Each is necessary near $y^*$.** A wall corner, always.
For a corner on an edge, the projections of the two squares on the other three edge
normals overlap with positive length at $y^*$, so by continuity they still overlap
nearby; two convex polygons with disjoint interiors are separated along an edge normal
of one of them, so here along $n_a$, and the order along $n_a$ cannot reverse nearby
without a jump of at least 2. Hence every corner of $b$, $p_b$ among them, satisfies the
inequality.
A section is the statement that the point $q = c_i + s f_i + \tfrac12 e_i$ of
square $i$’s face does not lie in the open square $j$: a point of a closed square never
lies in the interior of a square whose interior is disjoint from it.
With $s$ strictly inside the overlap, $q$ stays strictly within $j$’s transverse extent
nearby, so it must lie outside $j$’s longitudinal extent, and on the near side by
continuity: that is $e_j \cdot (c_j - q) \ge \tfrac12$, the inequality above.
Its derivatives at $y^*$ in the two angles are $s$ and $d - s$, with $d$ the transverse
offset of $j$ from $i$. The elimination adds the two forced contacts on opposite faces
of the middle square $M$, $n_M \cdot (P - c_M) \ge \tfrac12$ and
$-n_M \cdot (Q - c_M) \ge \tfrac12$, to get $n_M \cdot (P - Q) \ge 1$, hence
$\lVert P - Q \rVert \ge 1$; $M$ no longer appears.

### The Theorem

Let $h_k$, $k \in K$, be finitely many functions, twice continuously differentiable near
$y^*$, with $h_k(y^*) = 0$, and with a neighbourhood $U$ of $y^*$ in which every packing
satisfies every $h_k \ge 0$. Split the coordinates into a set $S$ and the rest $F$, and
suppose:

- **(B) balance:** there are $\lambda_k > 0$ with
  $\sum_k \lambda_k \nabla h_k(y^*) = e_L$;
- **(R) rank:** the matrix $G_S$ of the derivatives $\partial h_k / \partial y_s$ at
  $y^*$, for $k \in K$ and $s \in S$, has full column rank;
- **(E) exact freeness:** each $h_k$ has the form
  $h_k(y) = h_k(y_S, y_F^*) + \sum_{f \in F} c_{kf}(y_S)(y_f - y_f^*)$ with each
  $c_{kf}$ continuously differentiable and $c_{kf}(y_S^*) = 0$.

Then there are $\delta > 0$ and $c > 0$ such that every packing $y$ with
$\lVert y - y^* \rVert_\infty \le \delta$ has $L - L_* \ge c \lVert y_S - y_S^* \rVert$.

**Proof.** Write $d = y_S - y_S^*$ and $\rho = \lVert y_F - y_F^* \rVert$. By (E), the
derivatives of every $h_k$ in the coordinates of $F$ vanish at $y^*$, so (B) puts the
whole of $e_L$ on $S$; in particular $L \in S$ and $L - L_* = e_L \cdot d$. By Taylor’s
theorem and (E), on a compact neighbourhood of $y^*$, $h_k(y) = (G_S d)_k + r_k(y)$ with
$$
\lvert r_k(y) \rvert \le C(\lVert d \rVert^2 + \rho \lVert d \rVert),
$$
since $h_k(y^*) = 0$ and $\lvert c_{kf}(y_S) \rvert \le C' \lVert d \rVert$. Then (B)
gives
$$
L - L_* = \sum_k \lambda_k (G_S d)_k = \sum_k \lambda_k h_k(y) - \sum_k \lambda_k r_k(y).
$$
For a packing in $U$ every $h_k(y) \ge 0$, so, with $\sigma > 0$ the least singular
value of $G_S$ by (R),
$$
\sum_k \lambda_k h_k(y) \ge \lambda_{\min} \lVert h(y) \rVert_2 \ge \lambda_{\min} (\sigma \lVert d \rVert - \lVert r(y) \rVert_2).
$$
Hence
$$
L - L_* \ge \lambda_{\min} \sigma \lVert d \rVert - C''(\lVert d \rVert^2 + \rho \lVert d \rVert),
$$
which is at least $\tfrac12 \lambda_{\min} \sigma \lVert d \rVert$ once
$\lVert d \rVert$ and $\rho$ are below $\lambda_{\min} \sigma / (4 C'')$. Take $\delta$
so small that the box lies in $U$ and in the Taylor neighbourhood and makes
$\lVert d \rVert$ and $\rho$ that small.
$\square$

Contacts may open, since only $h_k \ge 0$ is used.
The bound vanishes only when $y_S = y_S^*$, that is, when only coordinates of $F$ move:
those are the motions at the same side that the claim allows.
The theorem gives no size for $\delta$, and the programs do not bound one.

### What the Programs Certify

For my four kinds of inequality, (E) holds with $F$ made of centre coordinates only: the
walls, corners and sections are affine in the centres with coefficients that are
trigonometric in angles, and the eliminations involve no coordinate of $F$. The
first-order checker `r1223_foc.py` certifies, from a support $K$ and weights proposed in
binary64 by `r1223_propose.py` (SciPy and HiGHS; it decides nothing):

- every $h_k(y^*) = 0$, from `r1223_geometry.py`’s exact contacts;
- (B): the weights off a basis fixed as positive rationals, the basis weights enclosed
  by a preconditioned interval solve over the whole Krawczyk box and strictly positive,
  for every matrix in the enclosure, the exact one included;
- (R): the basis matrix is square and nonsingular on the stressed coordinates, which the
  same solve proves;
- (E): every coordinate outside the stressed set is a centre coordinate whose entry is
  an exact zero in every used inequality, never an angle of a square in $K$, and never a
  coordinate of an elimination.

| Count | Support | Stressed coordinates | Least weight | Section offsets from the ends | Box radius |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 147 | 420 | 316 | $8.27 \times 10^{-7}$ | 1/1000 of the overlap | $10^{-60}$ |
| 154 | 536 | 380 | $2.19 \times 10^{-5}$ | 1/1000 | $10^{-60}$ |
| 175 | 378 | 275 | $2.21 \times 10^{-5}$ | 1/1000 | $10^{-60}$ |
| 183 | 691 | 520 | $4.3 \times 10^{-6}$ | 1/1000 | $10^{-60}$ |
| 199 | 693 | 456 | $1.39 \times 10^{-6}$ | 1/1000 | $10^{-60}$ |
| 206 | 509 | 374 | $2.52 \times 10^{-5}$ | 1/1000 | $10^{-60}$ |
| 211 | 659 | 499 | $5.33 \times 10^{-7}$ | $1/10^6$ | $10^{-60}$ |
| 241 | 866 | 670 | $1.35 \times 10^{-6}$ | $1/10^6$ | $10^{-60}$ |
| 262 | 666 | 469 | $1.76 \times 10^{-4}$ | 1/1000 | $10^{-60}$ |
| 306 | 1,037 | 861 | $1.51 \times 10^{-7}$ | $1/10^6$ | $10^{-100}$ |

At 175 the run eliminates squares 97 and 142, and `r1223_qalpha.py` decides in
$\mathbb{Q}(\alpha)$, $\alpha$ the root in the side’s box of the degree-9 polynomial
$L^9 - 78L^8 + 2642L^7 - 50884L^6 + 612504L^5 - 4765520L^4 + 23897398L^3 - 74268444L^2 + 129448767L - 96246690$,
that every reduced coordinate, as a stored polynomial in $\alpha$, makes all 14 rows and
the stationarity equation vanish identically modulo the polynomial, lies in the Krawczyk
box, and gives $\lVert P_* - Q_* \rVert = 1$ for both middle squares.
These are identities modulo the polynomial, so they hold at every root of it and need no
irreducibility; that the polynomial is irreducible over $\mathbb{Q}$ (SymPy’s
`factor_list` and `is_irreducible`) and equals `n175-262/coefficients.json` is a third
fact, used for nothing else.

### Where First Order Is Not Enough

At eleven counts my proposer finds a positive stress but the stressed matrix is singular
or near singular, and the checker refuses.
The binary64 kernel, read from the logs:

| Count | Kernel | Your nullity | What moves |
| ---: | ---: | ---: | --- |
| 127 | 1 | 1 | squares 110, 30, 26, 83, 20, 25 and 75 |
| 130 | 2 | 2 | the turn and slide of squares 105 and 36 |
| 210 | 4 | 1 | squares 170, 140, 176, 6, 178, 145 and 161 |
| 236 | 1 | 1 | the turn and slide of square 44 |
| 260 | 2 | 2 | square 73, with 15, 9, 8, 28 and 142 |
| 261 | 4 | 1 | squares 101, 92, 93, 100, 104, 200 and 90 |
| 267 | 1 | 1 | one turn of squares 227 to 240 together |
| 270 | 1 | 1 | squares 237, 67, 58, 57, 101, 70, 51 and 94 |
| 298 | 1 | 1 | the turn of square 253 |
| 303 | 2 | 2 | the turns and slides of squares 227 and 265 |
| 307 | 2 | 2 | one turn of squares 4, 221, 9, 162, 296 and 13 together |

At nine counts the dimension is your nullity.
At 210 and 261 your least multipliers, $4.4 \times 10^{-12}$ and $2.1 \times 10^{-9}$ in
`results.csv`, are below my proposer’s support threshold of $10^{-8}$, so my dimension
there is an upper bound only.
At these eleven counts local minimality needs more than first order, and this review
does not decide it (F2).

## The Author’s Argument, Read

**`PROOF.md`.** Section 1 encloses the root by a Krawczyk test with radius
$10^8/\text{scale}$ and checks the geometry with a guard of $10^4$ times that radius.
Section 2 proves, in the reduced coordinates $x$, that
$\Phi = L - L_* - \lambda^T g + \tfrac{M}{2} \lVert g \rVert^2$ has Hessian above
$10^{-k}$ on a certified ball, which gives inequality (1),
$L - L_* \ge \lambda^T g - \tfrac M2 \lVert g \rVert^2 + c \lVert x - x_* \rVert^2$; for
a feasible point with small $g \ge 0$ the first two terms are nonnegative.
Section 3 lifts to independent motion: the reduced variables $x$ are read from
representative squares, the departures of every other participating square are a vector
$z$, and the rest, $u$, is free; the primary inequalities $F$ and the sections $H$
satisfy $F(x, 0, u) = g(x)$ and $H(x, 0, u) = 0$ exactly.
Section 4 certifies positive $(\lambda, \mu)$ with $J^T \lambda = e_0$ and
$A^T \lambda + B^T \mu = 0$, and full row rank of $D$. I re-derived each step:
$z \mapsto (\Pi A z, B z)$ is injective because a kernel vector would give one of $D^T$;
$\Pi g(x) = O(\lVert d_x \rVert^2)$ because $\Pi J = 0$ and $g(x_*) = 0$; so (2),
$\lVert z \rVert \le C(\lVert F \rVert + \lVert H \rVert + \lVert d_x \rVert^2)$,
follows; with $\beta = \lambda - M g / 2$, the balance gives
$\beta^T F + \mu^T H = \beta^T g + o(\lVert z \rVert)$, the term
$(\beta - \lambda)^T A z$ being $O(\lVert g \rVert \lVert z \rVert)$; and (1) with (2)
absorbs the error. The argument is sound.
The sections of section 3 are the same kind of inequality as mine, written in the moving
frame.

**`PROOF175.md`.** Adding the two forced gaps of each middle square gives the necessary
inequality $\lVert d_j \rVert \ge 1$ for its two endpoint vertices.
The note then replaces squares 97 and 142 by virtual squares with the common axis
$u = d_1 / \lVert d_1 \rVert$, and adds to row 12 a correction that vanishes to second
order on the reduced parametrization, since $d_1 = d_2$ there.
I checked that on the virtual placement the corrected row equals
$D_-(2 \lVert d_2 \rVert - 2) \ge 0$, from the identity
$$
2u \cdot d_2 - 2 + \lVert d_2 \rVert \, \lVert u - d_2 / \lVert d_2 \rVert \rVert^2 = 2 \lVert d_2 \rVert - 2
$$
for a unit $u$, and that the correction leaves the first-order certificate unchanged.
The device is sound.
My route uses the same inequality $\lVert d_j \rVert \ge 1$ directly, as one of the
inequalities of the theorem, with no virtual placement (F1).

**`n206/UNRESTRICTED206.md`.** Section 1 keeps every non-parallel contact on its axis
with the guard $3 \cdot 10^{-9} + 11 \cdot 10^{-11} + 10^4 \rho$; section 2 replaces the
nearly upright chains by wall bounds through line sections; section 3 bounds a parallel
contact of tilted squares by two affine inequalities valid throughout the box, losing at
most $25(1 - C)$; section 4 shows, for every matrix of a $61 \times 61$ interval system,
a positive multiplier $\mu$ with $\mu A = e_L$, so that $L - L_0 = \mu G \ge 0$. I
re-derived the inequality $u_j - u_i - 1 - wD(t_j - t_i) \ge 0$ of section 3, the guard
constants and the sign certificate.
The argument is sound in outline; I did not check it line by line against the program
(F7).

## Controls

Each control was stated before it ran, in `programs/controls-plan.json`, and came out as
stated.

| Control | What was changed | Result |
| --- | --- | --- |
| K1 | the stored root at 206 moved by $10^{-20}$ in one coordinate | Krawczyk refuses, worst ratio $10^{40}$ |
| K2 | one pair row’s direction negated at 206 | refused, worst ratio $1.2 \times 10^{62}$ |
| K3 | a coordinate at 206 moved until two squares overlap | the pair (196, 197) refused |
| K4 | one coefficient of one stored polynomial at 175 changed by $10^{-12}$ | 13 equations and 12 rows not identically zero; a coordinate outside the box |
| K5 | every high-wall constraint in $x$ removed at 206 | the proposer finds no stress; the checker refuses a stress that does not balance |
| K6 | balance demanded against $-e_L$ | refused: least basis weight $-0.609$ |
| K7 | 175 without the elimination | rank 277 of 279, kernel in squares 97 and 142; refused |
| K8 (probe) | section offsets at 1/32 of the overlap at 206 | no stress; refused cleanly |
| K9 | the rational packings at 261 and 303 with the side $10^{-25}$ below the algebraic side | refused (566 and 420 refusals) |
| K10 | one square of each rational packing moved $10^{-30}$ past contact | refused |

The self-tests, 15 synthetic cases, pass on the frozen and on the amended programs.

## The Archive’s Programs, Read and Replayed

Every program was read after the findings were frozen and run from a fresh copy of the
archive, under CPython 3.14.7 with `-I -B`, from outside its folder; the few that read
files relative to their folder changed into it after start.

| Program | What it checks | Output against the record | User CPU |
| --- | --- | --- | ---: |
| `verify.py`, all 22 | `lift.prove` per count against `results.csv` | `records/local.txt`, byte for byte | 28 s |
| `main/check.py`, all 22 | root and geometry | the enclosures contain this review’s at 21 counts | 8 s |
| `main/optimum.py`, all 22 | the quadratic bound with the seed weights | the `PASS` lines of `records/local.txt`, except the multiplier field at 175, 236 and 262, which `lift.py` recomputes with the joint weights | 15 s |
| `main/lift.py`, all 22 | the joint certificate | `records/local.txt`, byte for byte | 29 s |
| `main/freecheck.py`, all 22 | a second root and geometry check (SymPy, NumPy) | `records/geometry-independent.txt`, byte for byte | 23 s |
| `n206/unrestricted206.py` | the explicit box | `records/explicit206.txt`, byte for byte | 1 s |
| `n175-262/minimal.py`, `n199-206/verify199.py`, `verify206.py`, `n267/side267.py` | five minimal polynomials | `records/minimal*.txt`, byte for byte | 9 s |
| `n55/proof.py`, `n71/fast71.py`, `elim71.py`, `n304/polynomial304.py`, `finite304.py`, `root_check.js` | the other claims | `n55/verified.txt` and the matching `records/`, byte for byte | 9 s |

All of it took 128 CPU-seconds.
The archive states no run time; the triage expected minutes.

What the code does, as read:

- `main/check.py` encloses the root by a Banach-type test with $K = 10^{22}$ and accepts
  a pair as an exact contact only when it is a listed row, or a same-frame pair with the
  same key and offsets differing by 2; any other pair must be separated by more than the
  guard.
- `main/optimum.py` checks the row span on a pivot minor, solves $J^T y = e_0$ with the
  stored weights, and certifies $H = M J^T J - \sum w \nabla^2 g$ positive definite
  after subtracting its error bound; at 270 it inverts the discarded block.
- `main/lift.py` builds the graph of exact face contacts, takes two sections per edge at
  $10^{-7}$ of the overlap from its ends (line 136), assembles the joint system and
  certifies positive multipliers with an exact residual; it drops two auxiliary edges at
  127 and one at 175, and checks the premises of `PROOF175.md` at 175 (F6).
- `main/system261.py` builds the rows for every program, and `main/relations304.py`
  proves 304’s two redundant relations inside `check.py`; `n206/` carries byte-identical
  copies of `check.py` and `system261.py`.
- `n206/unrestricted206.py` follows `UNRESTRICTED206.md` section by section (F7).

## Against the Register

Facts for the import; this review changes no record and decides nothing about one.

|  | 261 | 303 |
| --- | --- | --- |
| Registered best packing on `main` | T-351, Evan Daniel, `16.6710252128082223` | T-278, Doğa Özden’s further arrangement of Evan Daniel’s T-272, `17.9017892731564904` |
| Registered side less the algebraic side, exact | $1.8127148283 \times 10^{-11}$ | $3.4816346386 \times 10^{-12}$ |
| This review’s rational packing | `certs/r1223-n261.cert`, valid; least clearance $5 \times 10^{-31}$ at the walls, $10^{-30}$ between squares | `certs/r1223-n303.cert`, valid; the same clearances |
| Its side less the algebraic side | $1.7 \times 10^{-29}$ | $1.8 \times 10^{-29}$ |
| The registered packing’s contraction margin | $1.667 \times 10^{-19}$, binding pair (82, 84) | $3.402 \times 10^{-12}$, binding pair (269, 286) |
| Gain over that margin; `within_margin` | $1.087 \times 10^8$; false | 1.0234; false |
| Registered side at first contact less the rational packing’s | $1.8127 \times 10^{-11}$ | $7.96 \times 10^{-14}$ |
| Pairing with the registered packing (`devtools.measure_identity`) | one to one under the identity; largest move $3.25 \times 10^{-5}$, largest turn $0.0009^\circ$; 170 squares moved beyond $10^{-9}$ | one to one under the identity; largest move $2.95 \times 10^{-3}$, largest turn $0.083^\circ$; 4 squares beyond $10^{-3}$ |

The rational packings dilate the algebraic configuration by $1 + 10^{-30}$ about the
corner $(0, 0)$ and round every coordinate to 60 places; `r1223_inner.py` decides each
exactly, every corner inside and every pair apart along an edge normal.
The margins are `devtools.contraction_margin`’s, with both of its exact routes accepting
the registered certificates as given and at first contact.
So each configuration is the registered arrangement refined, not the registered packing
certified again, and under the rule for re-certifications each would be a new upper
bound. At 303 the call is thin: 2.3 per cent of a margin, $7.96 \times 10^{-14}$. The
issue claims neither (F8).

**175 and 206.** The registered packings there are above the algebraic sides, by
$1.376 \times 10^{-19}$ at 175 (T-267) and $1.158 \times 10^{-64}$ at 206 (T-174,
decided at box radius $10^{-150}$), as local minimality requires.

**199 and 210.** 199’s configuration is the one #1218 reports, and 210’s is #1214’s
algebraic packing; other lanes and the
[review of #1214](review-2026-12-12-de-winter-1214-n210-upper.md) hold them, and this
review notes them only (F9).

**The other 16 counts.** By the triage’s arithmetic on stated numbers, the registered
best side at each is at or above the printed side, by at most $8.3 \times 10^{-19}$;
this review did not re-measure them.

**Restricted-optimality entries on `main`.** T-261 (Evan Daniel’s grade-C roster, S2)
lists 127, 147, 175, 183, 260, 261, 267 and 298; at all eight its configuration is a
different one, its side above this archive’s by $4.2 \times 10^{-4}$ to
$2.3 \times 10^{-2}$ (F10). T-364 (S2) is the local optimality of Ryan Xu’s 261 at
$(15 + \sqrt{337})/2$, a different configuration.
T-363 holds de Winter’s exact realization at 206, of degree 56, the degree the archive
rederives here.

## Other Claims of the Archive

The archive also holds claims the issue does not make, entered by the triage as results
of their own: annihilating polynomials for the construction sides at 55, 71 and 304, of
degree at most 318,176, 41,984 and 121,776; a minimax bound for six rational side
functions at 55; and five rederived minimal polynomials, at 175, 199, 206, 262 and 267,
for which the archive claims no priority.
`ISSUE-polynomials.md` is the draft of an issue for the first two that has not been
filed.

**Price.** Each program runs in seconds, on the standard library, SymPy, NumPy or
Node.js: `n55/proof.py` in 0.5 s, `n71/fast71.py` and `elim71.py` in 1.2 and 2.2 s,
`n304/polynomial304.py` and `finite304.py` in 2.3 and 1.3 s, `root_check.js` in 1.2 s,
and the four programs for the five minimal polynomials in 9 s together.
None expands the large polynomials; the degree bounds come from block degrees and a
nonvanishing argument.
All print their records exactly.
This review did not examine any of the arguments.

**Recommendation.** Import them on their own, with `ISSUE-polynomials.md` as the claim,
after the author files it or confirms it: they are exact-side and model statements, not
local minimality, and a review of them is mathematics of a different kind
(multihomogeneous resultants, a finite quotient algebra, nested Sylvester determinants).
The five minimal polynomials can go with them as consistency checks.

## Trust Boundaries

- **This review’s deciders** (`r1223_model`, `r1223_root`, `r1223_geometry`,
  `r1223_qalpha`, `r1223_foc`, `r1223_inner`, `r1223_sides`) trust CPython’s integers
  and `fractions.Fraction`, and nothing else.
  They read the archive’s JSON inputs as the definition of the configurations, and share
  no code with the archive.
- **The proposer** uses NumPy, SciPy and HiGHS in binary64 and decides nothing: a wrong
  proposal is refused, as K5 to K8 show.
- **SymPy** enters only for the irreducibility of the degree-9 polynomial at 175, which
  no decision needs.
- **The project’s tools**, `devtools.measure_identity` and
  `devtools.contraction_margin`, measured the register question and share no code with
  the deciders.
- **With the source.** No code.
  The deciders were frozen at 05:44 UTC, amended at 06:09 UTC for options and a clean
  refusal, and the findings at 06:14 UTC, before any program of the archive was opened.
  The model was written after reading `PROOF.md` and `PROOF175.md`: the sections and the
  endpoint inequality $\lVert d_j \rVert \ge 1$ at 175 are the archive’s ideas, stated
  again; the theorem and the first-order route are not the archive’s.
- **The archive’s two root and geometry checkers,** `main/check.py` and
  `main/freecheck.py`, have one author and share the input format; their arithmetic and
  their pair tests are written separately.
- **System family.** The producer’s tools are GPT-6.3 Astra by the issue and the
  archive’s README; this reviewer is Claude (F13).

## Findings

Each finding is graded blocking, major, minor or note.
None is blocking, major or minor.

**F1 (note): local minimality decided independently at ten counts.** At 147, 154, 175,
183, 199, 206, 211, 241, 262 and 306 the theorem of [My Decisions](#my-decisions)
applies with certified balance, rank and exact freeness; at 175 after eliminating the
middle squares through your inequality $\lVert d_j \rVert \ge 1$, where `PROOF175.md`
places virtual squares instead.
Your nullity is 0 at the nine others and at 304, so there first order suffices in both
models, 304 aside. At 175 your nullity is 1, and the elimination makes my model
first-order rigid where your reduced model is not.

**F2 (note): eleven counts rest on your second-order argument.** At 127, 130, 210, 236,
260, 261, 267, 270, 298, 303 and 307 the configuration is not first-order rigid in my
model either ([the kernels](#where-first-order-is-not-enough)), so local minimality
there needs `PROOF.md` sections 2 and 4, which I read and found sound and whose programs
replay exactly, and is not decided here.
At 210 and 261 the least multipliers of `results.csv` are $4.4 \times 10^{-12}$ and
$2.1 \times 10^{-9}$, which is why my proposer sees a larger kernel there.

**F3 (note): 304 is not decided here.** `main/algebraic/n304.json` declares rows 14 and
19 redundant, polynomial and not linear consequences of the others, and my reader, which
allows only exact linear relations, finds 49 independent rows for 47 unknowns and stops.
The archive proves the two relations twice, in `main/relations304.py` (lines 5 to 25)
and, by its own elimination, in `main/freecheck.py` (lines 58 to 87); both were
replayed. At 304 even the configuration and the packing are replayed only.

**F4 (note): a section very near the end of an overlap.** At 211 the corner of square
134 presses on square 207 within $6 \times 10^{-5}$ of the end of the face overlap of
206 and 207, and at 241 the corner of square 210 presses on square 212 within
$1.2 \times 10^{-4}$ of the end of the overlap of 212 and 215. With sections at 1/1000
of the overlap from its ends the torque of the middle square cannot balance (the least
$\ell^1$ residual is $2.4 \times 10^{-5}$ at 211 and $2.1 \times 10^{-6}$ at 241, weight
times lever, and all of it on that square’s angle); at $1/10^6$ both certify, as 306
does. `main/lift.py` puts its sections at $10^{-7}$ of the overlap (line 136). My least
weights at 211, 241 and 306, $5.33 \times 10^{-7}$, $1.349 \times 10^{-6}$ and
$1.514 \times 10^{-7}$, are close to your auxiliary multiplier lower bounds
($5.348 \times 10^{-7}$, $1.354 \times 10^{-6}$, $1.514 \times 10^{-7}$): two methods
meet the same bottleneck.
The diagnostics are `programs/diag/` of the packet; they decide nothing.

**F5 (note): pairs held open by about $10^{-74}$ at 130 and 306.** The pairs (93, 96)
and (117, 120) at 130 are $2.0 \times 10^{-74}$ and $9.9 \times 10^{-75}$ apart, and
(202, 204), (279, 284) and (284, 289) at 306 are $1.0 \times 10^{-74}$,
$4.8 \times 10^{-75}$ and $5.2 \times 10^{-75}$ apart; the frozen findings say “1e-74 to
2e-74”, and the retained diagnostic corrects that to $4.8 \times 10^{-75}$ to
$2.0 \times 10^{-74}$. A box of radius $10^{-60}$ cannot separate them, so my geometry
ran at $10^{-100}$ at both counts; `main/check.py`’s guard there is $10^{4}$ times
$10^{8}/10^{150}$. They are not contacts, and neither argument uses them.

**F6 (note): the edits of `main/lift.py` at 127 and 175.** At 127 the checker drops two
auxiliary edges, (215, 227) and (142, 144), with the comment that they carry zero load
(lines 79 to 82); `PROOF.md` does not mention them.
At 175 it drops the edge from 98 to 308 (lines 83 to 86), as `PROOF175.md` says (line
9), and checks the premises of the virtual placement (lines 106 to 126). Dropping an
edge removes inequalities, and the certificate must still balance with what remains, so
the edits cannot make a false certificate pass; `PROOF.md` line 113 says as much in
general.

**F7 (note): the box at 206 is read and replayed, not decided.** The program encloses
the Jacobian with radius $2\rho$ on the centre coordinates and $\rho + 10^{-11}$ on the
tilts (`n206/unrestricted206.py`, line 148), not $10^{-9}$: correct, because every row
is affine in the non-tilt coordinates (checked at line 168) and the mean-value step
varies the tilts at the reference centres, as `UNRESTRICTED206.md` says (line 72). The
weighted error bound of the sign certificate is $1.01 \times 10^{-7}$ against $10^{-6}$.
A clean-room interval check of the box is the work left for H7.

**F8 (note): 261 and 303 are below the registered best packings, and the issue does not
say so.** See [Against the Register](#against-the-register).
Under the rule for re-certifications both would be new upper bounds, refinements of the
registered arrangements; the issue requests no frontier change, and the archive’s README
calls the 261 configuration a refinement in the lineage of #1135 and says nothing of
303\.

**F9 (note): 199 and 210 belong to other issues.** The inputs are byte for byte #1218’s
and #1214’s, by the triage.
The replay at 210 prints the same equations, residual, Lipschitz bound and pair counts
as the review of #1214 found, and the side interval printed here, at 92 places, lies
inside the one printed there at 79.

**F10 (note): T-261 holds other configurations.** At the eight counts T-261 shares with
this archive its configurations are of field degree at most 4, with sides
$2.2 \times 10^{-2}$, $5.8 \times 10^{-3}$, $1.4 \times 10^{-2}$, $4.2 \times 10^{-4}$,
$2.3 \times 10^{-2}$, $1.2 \times 10^{-2}$, $7.9 \times 10^{-3}$ and
$1.3 \times 10^{-3}$ above this archive’s at 127, 147, 175, 183, 260, 261, 267 and 298
(`replay/t261-sides.txt`). The triage left this open.

**F11 (note): the other claims were priced and replayed, not reviewed.** See
[Other Claims of the Archive](#other-claims-of-the-archive).
At 175 the degree-9 polynomial decided here equals `n175-262/coefficients.json`.

**F12 (note): the decimals are exact.** At 21 counts every 24-place side of
`results.csv` and every 12-place side of the README’s table is the ceiling of the
enclosed side (`receipts/sides.json`, `replay/readme-12-places.txt`).

**F13 (note): two system families.** The issue and the archive’s README name GPT-6.3
Astra; this reviewer is a Claude agent.

## Things That Did Not Go to Plan

- **The first-order checker raised `KeyError`** on a hint whose linear program was
  infeasible, at 211, 241 and 307 in the batch.
  It was amended at 06:09 UTC to refuse with a reason, before the findings.
- **The box radius at 130 and 306.** At $10^{-60}$ the geometry could not separate the
  pairs of F5; the amendment added `--radius-exp`, and both counts ran at $10^{-100}$.
- **The section offsets.** The plan named 1/1000 of the overlap; 211, 241 and 306 needed
  $1/10^6$ (F4), and 307 became feasible there but was refused for its kernel.
- **The rational packings dilate about the corner $(0, 0)$,** not about the box centre
  the plan named.
- **H1 at 175** was planned as an identity check of the rows; it also covers the
  stationarity equation, which `r1223_qalpha.py` checks as an identity.
- **304** was refused by the reader (F3), so H1 and H2 are 21 decisions, not 22.
- **The controls K1 to K8 were run again** on the amended programs, with the same
  outcomes; the receipts in the packet are those runs.
- **The findings’ clock time is approximate.** They say about 06:20 UTC; the commit that
  froze them is dated 06:14:31.
- **The machine was shared.** Its load stood near 11 on 4 cores, and two out-of-memory
  notices arrived during the batch; neither killed a process of this lane.
  Wall times in the logs overstate this lane’s CPU.

## Questions for the Owner

This review decides none of these.

1. **261 and 303.** Both configurations are below the registered best packings, and new
   under the rule for re-certifications; at 303 by 2.3 per cent of a margin.
   The issue does not claim them and requests no frontier change.
   Are they recorded as upper bounds, with which credit (refinements of Evan Daniel’s
   T-351, and of Doğa Özden’s T-278 of Evan Daniel’s T-272), and after the author
   answers?
2. **Rungs.** At ten counts the local minimum was decided by an independent
   re-implementation, by a different method; at the other twelve there is the producer’s
   replay and this reading.
   At T-261 a reviewer’s own checker was held as a second route beside the rung.
   Which `V` and `C` do these support?
3. **The entry.** The triage proposes one restricted-optimality entry listing the counts
   it certifies, with 206’s box in it, and 199 and 210 waiting on #1218 and #1214. Is
   the split between decided and replayed counts stated in it?
4. **The other claims.** Are the polynomials at 55, 71 and 304, the minimax at 55 and
   the five minimal polynomials imported separately, on the author’s filing of
   `ISSUE-polynomials.md`?
5. **Retention.** The archive has no licence member, and by the triage the source
   repository’s `LICENSE` is MIT (Joost de Winter, 2026). The archive is pinned, not
   retained. Does the import retain the inputs and the three proof notes under that
   licence, or keep the pin only?
6. **Significance.** Is S2 accepted, with the triage’s S3 alternative for 22 counts set
   aside for the reasons under [Significance](#significance)?

## Questions for the Author

1. Your configurations at 261 and 303 lie below the registered best packings, by
   $1.8127 \times 10^{-11}$ (T-351) and $3.4816 \times 10^{-12}$ (T-278), and a rational
   packing with clearance $10^{-30}$ from each is valid.
   Do you want them recorded as upper bounds, and how should they be credited?
2. At 127, `main/lift.py` drops the auxiliary edges (215, 227) and (142, 144) (lines 79
   to 82). Would you add the reason to `PROOF.md`, as `PROOF175.md` does for 175?
3. Does your argument give an explicit neighbourhood at other counts, or is the reduced
   radius exponent of `results.csv` a radius for the reduced model only?
4. Do you intend to file `ISSUE-polynomials.md` as its own issue?

## Verdict

**Local minimality is established at ten counts** (147, 154, 175, 183, 199, 206, 211,
241, 262 and 306), with every square moving and turning on its own, contacts free to
open and same-side motions allowed, by this review’s exact programs and the theorem
proved above. The confirmation is independently re-implemented, by a Claude agent, on
configurations the issue says were produced with GPT-6.3 Astra.
**At the other twelve counts the claim is supported, not decided here:** the archive’s
argument is sound as I read it, and its programs reproduce their records exactly; at 304
even the configuration is replayed only.
**The box at 206** is read and replayed, not decided.
At 21 counts the configurations and their printed sides are decided.
No finding is blocking, major or minor.
Nothing here bears on rigidity, strict minimality or global optimality.

## Significance

**S2 is confirmed** for the local-minimality results, as the triage drafted: a citable
local structure at 22 named configurations, short of rigidity and optimality, which is
the tier of T-261 (233 configurations under a matched-index convention) and T-364 (an
explicit neighbourhood at 261), both S2; the box at 206 is of T-364’s kind.
Twenty-two counts do not make it S3, since T-261 held 233 at S2.

**261 and 303 do not change it.** If the owner records them, they are upper bounds of
their own, refinements by $1.8 \times 10^{-11}$ and $3.5 \times 10^{-12}$, far below the
line T-278’s rationale draws between refinements of $1.15 \times 10^{-5}$ (S2) and
$1.88 \times 10^{-5}$ (S3); they would be S2 at most, and the import stays S2.

## What I Ran

All programs ran under CPython 3.14.7 (`packing/.venv/bin/python3`), this review’s own
with `-I`, with at most two at a time.

| Program | Output | CPU |
| --- | --- | ---: |
| `r1223_selftest.py`, frozen and amended | 15 of 15 | under 1 s |
| The batch: `r1223_root.py`, `r1223_geometry.py`, `r1223_propose.py` and `r1223_foc.py` per count, 28 logged runs, with 130 and 306 at radius $10^{-100}$ | Krawczyk passes and packings at 21 counts, 304 refused; ten certified, eleven refused | 2,017 s of logged wall time; the receipts record 141 s for the roots, 145 s for the geometry and 67 s for the first-order checks |
| `r1223_root.py` at 206, radius $10^{-150}$ | the comparison with T-174 | under 1 s |
| `r1223_qalpha.py`, 175 | decided | under 1 s |
| `r1223_inner.py`, 261 and 303 | valid rational packings | 1 s |
| `r1223_sides.py` | the 24-place ceilings and the register sides | under 1 s |
| Controls K1 to K10 | as stated | 4 s |
| `devtools.measure_identity`, twice | one to one with the registered packings | 4 s |
| `devtools.contraction_margin`, twice | `within_margin: false`, both routes accepting | 103 s |
| Diagnostics, `programs/diag/` | residuals, torques and pair gaps | under 2 min |
| The archive’s programs | as their records | 128 s |
| `readme12.py`, `t261_sides.py`, `cmp_sides.py` | F10, F12 and the enclosure comparison | under 1 s |

About 50 CPU-minutes for this lane’s own checks, development included, by the logged
wall times, which overstate it on the shared machine; two CPU-minutes for the replays.
No cap was set for the pass; nothing was held.

## Comparison With Earlier Reviews

No earlier review of this result exists.
The [review of #1214](review-2026-12-12-de-winter-1214-n210-upper.md), read before the
plan as the precedent, replayed `check.py` and `freecheck.py` on the configuration this
archive has at 210 and did not examine it; the replay here agrees with it (F9). The
reviews of T-261, T-363 and T-364 were not read: T-261 and T-364 concern other
configurations (F10), and T-363’s degree-56 realization at 206 has the degree the
archive rederives.

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness or
result.

- **For the import lane.** The subject is the archive at the pin, with the digests
  above. The decided counts, the replay-only counts and 304 are listed in the
  [summary](#summary-for-the-author); the receipts are under `receipts/` of the packet,
  and the replay outputs under `replay/`.
- **The register question.** The receipts are `receipts/register/` (identity and margin
  at 261 and 303) and the two certificates under `certs/`.
- **Work left for H7, for the eleven counts and for 304:** a clean-room interval check
  of the box at 206, a second-order checker over a model with independent motion, and a
  reader for 304’s polynomial relations; none is a replay held for compute.

## Validation Addendum (2026-12-13)

A follow-up validation pass resolved beads `think-k9ui` (H7 explicit neighbourhood at
206\) and `think-usu0` (polynomial relations, configuration, packing and first-order
local minimality at 304) against the pinned archive
`JoostdeWinter/square-packing@97eaa74bf7f18730136682ca3f39b1ca7aecb27d`
(`attachments/local-minima-22.zip`, SHA-256
`f27e99f8bcb9a23663fbc1c10ce1cd89a052edeb238549129e9973a60af23860`, 128 of 128
`SHA256SUMS` matching).
New programs and receipts live under
[`packing/resources/web/de-winter-1223-review-2026-12-13/`](../../../packing/resources/web/de-winter-1223-review-2026-12-13/README.md)
in `programs-validation-2026-12-13/` and `out-validation-2026-12-13/`; the frozen files
and digests of the initial review are untouched.

### Explicit neighbourhood at 206 (`think-k9ui`, H7)

`programs-validation-2026-12-13/val_n206_h7.py` verifies Sections 1–4 of
`n206/UNRESTRICTED206.md` directly from `n206/model206.json` as data (reading no code
from `n206/unrestricted206.py`), using 640-bit outward-rounded interval arithmetic
(`r1223_model.Iv`, `Poly`, `r1223_root`, `r1223_geometry`; SciPy/HiGHS is used only as
an untrusted proposer for the active square basis and preconditioner).

- **Claim certified:** every packing of 206 unit squares in $[0, L]^2$ whose centres lie
  within $\mathrm{DC} = 10^{-9}$ and half-angle tangents within $\mathrm{DT} = 10^{-11}$
  of the reference packing satisfies $L \ge L_0$.
- **Active system:** 65 inequalities in 65 variables (side $L$, 28 independent tilts, 36
  independent projected coordinates; 13 original contacts and 52 Section 3 affine bounds
  on parallel tilted pairs).
- **Section 1 (separating-axis persistence):** evaluated directly on the full
  $(\mathrm{DC}, \mathrm{DT})$ box; every alternative separating axis of all 12 active
  pair contacts is strictly negative across the box (worst upper bound
  $-4.60 \times 10^{-3}$), and all contact and trig signs persist.
- **Section 2 (upright chains):** all 10 upright chains (5 Case 1, 5 Case 2) verified in
  outward-rounded intervals; every line strictly cuts both opposite faces of every
  square in its chain, chain order persists, and in every Case 2 contact the replacement
  gain exceeds the half-width restoration cost by at least `0.1300`.
- **Section 3 (parallel tilted pairs):** exact reference identity $u_j^0 - u_i^0 = 1$
  and parametric trig/mean-value validity margin certified strictly positive across all
  52 affine bounds (minimum lower bound `1.794e-4`).
- **Section 4 (positive multiplier):** exact affinity in the non-tilt variables verified
  symbolically on all 65 polynomials; rational preconditioner $B$ has first row
  $\ell > 0$ ($\min \ell = 1.572 \times 10^{-3}$, $\max \ell = 0.1417$); outward-rounded
  interval residual $R = I - A_{\mathrm{iv}} B$ satisfies weighted contraction
  $\gamma = \max_j \sum_i \ell_i \lvert R_{ij} \rvert / \ell_j = 6.579 \times 10^{-7} < 1/2$,
  implying $\mu_j \ge 0.99999934\,\ell_j > 0$ for every matrix in the mean-value
  enclosure and hence $L - L_0 = \mu G(x) \ge 0$.
- **Negative controls (5 of 5 refused):** enlarged tilt box $\mathrm{DT} = 10^{-4}$
  (`K206-1`, Section 3 margin fails), enlarged centre box $\mathrm{DC} = 10^{-2}$
  (`K206-2`, Section 1 axis exclusion and Section 3 fail), reversed objective $-e_L$
  (`K206-3`), dropped wall row 0 (`K206-4`), and root perturbed by $10^{-20}$ (`K206-5`,
  Krawczyk fails).
- **Receipt and cost:** `out-validation-2026-12-13/n206-h7-validation.json`, 3.27 s user
  CPU including all five controls.

### Configuration, packing and first-order local minimality at 304 (`think-usu0`)

`programs-validation-2026-12-13/val_n304.py` decides the two polynomial relations at 304
and then runs the review’s H1, H2 and H4–H6 deciders on `main/algebraic/n304.json`:

- **Polynomial relations (exact in $\mathbb{Q}[x_0, \ldots, x_{46}]$):** with
  $A_{12} = (x_1 x_2 - x_1 + x_2 + 1)(x_1 x_2 + x_1 - x_2 + 1)$ and
  $A_{13} = (x_1 x_3 - x_1 + x_3 + 1)(x_1 x_3 + x_1 - x_3 + 1)$, two exact polynomial
  syzygies express $A_{12} A_{13}\, g_{19}$ (over 11 rows) and $2 x_2 A_{13}\, g_{14}$
  (over 13 rows) purely in terms of the 47 independent rows; both identities vanish
  identically as `Poly` objects over $\mathbb{Q}$.
- **H1 (configuration and printed sides):** 47×47 Krawczyk passes at radius $10^{-100}$
  (worst ratio $3.808 \times 10^{-13}$). On the enclosed box,
  $A_{12} A_{13} \approx 1.1461 > 0$ and $2 x_2 A_{13} \approx -0.4844 < 0$ are strictly
  nonzero, so $g_{14}$ and $g_{19}$—and by `Span` all 10 linearly dependent rows, hence
  all 59 rows—vanish identically at the unique exact solution.
  The 24-place ceiling `17.920944093340242061018813` matches `results.csv`, and the
  12-place ceiling `17.920944093341` matches `README.md`.
- **H2 (packing):** `r1223_geometry` certifies `verdict: "packing"` with 0 refusals at
  radius $10^{-100}$ (53 wall contacts, 48 corner-on-edge contacts, 493 face contacts).
  At radius $10^{-60}$, 16 close non-contact pairs were undecided; at $10^{-100}$ all 16
  are certified strictly separated, with gaps from $1.24 \times 10^{-94}$ to
  $1.35 \times 10^{-61}$ (same phenomenon as F5 at 130 and 306).
- **H3–H6 (first-order local minimality):** `r1223_foc.certify` certifies local
  minimality at section offset $1/1000$: support 1,115 constraints, 744 stressed
  coordinates (282 stressed squares, full column rank 744), contraction norm
  $6.77 \times 10^{-13}$, solve radius $7.41 \times 10^{-16}$, least basic weight
  $8.864 \times 10^{-8}$ and least non-basic weight $8.864 \times 10^{-8}$ (matching the
  archive’s `mu_lower` of $8.864 \times 10^{-8}$), with exact freeness on all unstressed
  coordinates.
- **Negative controls (6 of 6 refused):** root perturbed by $10^{-20}$ (`K304-1`), pair
  direction negated (`K304-2`), corrupted polynomial identity multiplier (`K304-3`),
  face-contact square shifted $10^{-3}$ into overlap (`K304-4`), balance against $-e_L$
  (`K304-5`), and all wall constraints dropped (`K304-6`).
- **Receipt and cost:** `out-validation-2026-12-13/n304-validation.json` and
  `n304-hint.json`, 39.83 s user CPU including all six controls.

With `think-k9ui` and `think-usu0` complete, configuration, packing and printed sides
are independently decided at **all 22 of 22 counts**, local minimality is independently
decided at **11 of 22 counts** (adding 304 to the ten above), and H7 (the explicit box
at 206) is independently certified.
Only the eleven second-order counts remain replayed-only.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
