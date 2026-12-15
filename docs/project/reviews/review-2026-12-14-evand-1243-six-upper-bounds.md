# Evan Daniel’s Six Upper Bounds at 155, 206, 271, 292, 306, and 308 (#1243): Stage 4 Mathematical Review

**Date:** 2026-12-14 UTC. **Subject:** the claims of issue
[#1243](https://github.com/jlevy/squares/issues/1243) (“155, 206, 271, 292, 306, 308:
registration request”, filed 2026-12-13T20:51:24Z by Evan Daniel, `@evand`), with twelve
exact rational `.cert` files under `search/packer/candidates/` in
[evand/square-packing](https://github.com/evand/square-packing/tree/d9f827b14804c6d5a673d00d898c116389ceb789/search/packer/candidates)
at commit `d9f827b14804c6d5a673d00d898c116389ceb789`:

- six new upper bounds ($s(155) \le 12.951440609832$, $s(206) \le 14.860133426996$,
  $s(271) \le 16.947786891164$, $s(292) \le 17.589053943332$,
  $s(306) \le 17.962897960649$, and $s(308) \le 17.993415893337$), each the exact
  rational side rounded up at 12 decimal places, with no claim of global optimality;
- at each count, both an exact KKT rational certificate (`s<n>_1213.cert`) and a
  regularized display view at the identical exact side (`s<n>_1213_regularized.cert`),
  all twelve passing `search/exact/verify_cert.py` and `search/exact/verify_cert2.py`;
- all six are new packings rather than refinements of the standing register houses
  (`T-197`, `T-174`, `T-352`, `T-323`, `T-174`, `T-354`), with start packings credited
  to Francisco Couzo at 206 and 306 and to Joost de Winter / Mishapolk at 292, and
  from-scratch uneven-arm pinwheel constructions at 271 and 308;
- 80-digit numerical local-optimality diagnostics (explicitly labelled numerical
  evidence, not interval proofs) and disclosure of Kaggle side-only leaderboard entries.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `s155_1213.cert` | 26,145 | `c32cd335a2b914bad617c247d01c2d04c8875b12f6049b65b6baaf34edcb5514` |
| `s155_1213_regularized.cert` | 25,721 | `2f65d5a2e00c5f872f53dcfb1aa37bb6f40eb59093f30249dc3c9c799b812bea` |
| `s206_1213.cert` | 29,607 | `bdb24242753dfb17db8b4fa75f54205a0dbb1cf3b69fe11291185b9a75da20b7` |
| `s206_1213_regularized.cert` | 28,702 | `7ee08b0eac6397ec0366d6b4db8ff48a7163dff159e968cf86b7da615a3ae094` |
| `s271_1213.cert` | 43,919 | `cbc4a34dbb1dd7fed7e2bb1c5db763b5e68c57a2c5eaaf09ba38f08740a72631` |
| `s271_1213_regularized.cert` | 43,118 | `91016585e82d7001a52dd2e27eb7b6cbc2dcf7340149d11afc574d37d276c9c3` |
| `s292_1213.cert` | 44,840 | `dd1b9f3818b1b2e22027d5e52f85b102760d48e774d84a1feda3da2b318e8287` |
| `s292_1213_regularized.cert` | 40,097 | `1296ea1f8ee5435b3b8e585fae430779144a8eb0e25a610415c75e761404065e` |
| `s306_1213.cert` | 50,167 | `2f10bf52be0f358a2ba71483ef8069a36a10e9fe486fc5a1c08088e303a8a3c7` |
| `s306_1213_regularized.cert` | 49,390 | `8202064fa8321274d2b1e85b11925d632b1107cfa1a4655e5d9843bb9cbd6cf0` |
| `s308_1213.cert` | 51,076 | `d381208c9f4c5e58e8758a5dcae597cfdfc887b900dbe11e6d5d1eb896ebb100` |
| `s308_1213_regularized.cert` | 51,072 | `a0998028fb7bd7dc489045a7ec8ee6690a38b1f7c5f4bd8f25da8239d0975e4d` |

**Reviewed at:** `main` at `30d54c2f91`, and commit
`d9f827b14804c6d5a673d00d898c116389ceb789` above.

**Reviewer:** Gemini, tbd-strong-max, maximum reasoning, run as the blind Stage 4
mathematical and computational review lane `r1243`. The issue discloses that the search,
checks, and request were done with Claude (Claude Code) under Evan Daniel’s direction,
and the pinned commit carries `Co-Authored-By: Claude Fable 5.2` (Anthropic); this
reviewer belongs to a distinct AI system family (finding F9). The lane froze its plan
and controls (`290691b67d`), then its clean-room programs and synthetic self-tests
(`abd5982e2d`), before cloning `evand/square-packing` or opening any submission file,
and froze its findings (`bcdbe20711`) after independent verification and isolated source
replay; digests and receipts live in
[`packing/resources/web/evand-1243-review-2026-12-14/`](../../../packing/resources/web/evand-1243-review-2026-12-14/README.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: all six upper bounds are accepted.
All twelve certificate files (six primary KKT certificates and six regularized views)
verify in exact rational arithmetic under two independent clean-room deciders, with zero
blocking, major, or minor findings.**

| $n$ | Exact side $S$ (terminating decimal, equals issue $S'$) | 12-place ceiling | Register before (`T-NNN`) | Exact improvement $R - S$ | Pairs (all strict) | Least pair gap | Verdict |
| ---: | --- | ---: | --- | ---: | ---: | --- | --- |
| 155 | `12.951440609831853747347862751882` | `12.951440609832` | `12.952260944651` (`T-197`) | $8.203348 \times 10^{-4}$ | 11,935 | $1.000 \times 10^{-20}$ (2, 24) | accept |
| 206 | `14.86013342699576400606212711558` | `14.860133426996` | `14.860158663392` (`T-174`) | $2.523640 \times 10^{-5}$ | 21,115 | $1.000 \times 10^{-20}$ (24, 25) | accept |
| 271 | `16.947786891163543611171899281043` | `16.947786891164` | `16.948940028372` (`T-352`) | $1.153137 \times 10^{-3}$ | 36,585 | $1.000 \times 10^{-20}$ (28, 37) | accept |
| 292 | `17.589053943331050005706866253627` | `17.589053943332` | `17.590016439231` (`T-323`) | $9.624959 \times 10^{-4}$ | 42,486 | $1.000 \times 10^{-20}$ (252, 255) | accept |
| 306 | `17.96289796064818884026321684209` | `17.962897960649` | `17.963433717492` (`T-174`) | $5.357568 \times 10^{-4}$ | 46,665 | $1.000 \times 10^{-20}$ (25, 44) | accept |
| 308 | `17.993415893336004502687748598964` | `17.993415893337` | `17.995554047369` (`T-354`) | $2.138154 \times 10^{-3}$ | 47,278 | $1.000 \times 10^{-20}$ (9, 17) | accept |

Square indices above are 0-based in the order of your `.cert` files, matching
`verify_cert.py`.

- **Clean-room exact decision.** Before cloning your repository or opening any source
  file, this lane wrote and froze `r1243_exact.py` in Python 3.14 `fractions.Fraction`
  (standard library only).
  Every one of the twelve `.cert` files matched its stated SHA-256 byte for byte, parsed
  strictly with exact cardinality, produced exact unit squares, lay strictly inside
  $(0, S)^2$ with least wall clearance $5 \times 10^{-21}$, and passed both independent
  pairwise deciders (Method A: separating edge normals; Method B: exact bounding-box
  separation plus exact Sutherland–Hodgman polygon clipping) with zero overlaps, zero
  touching pairs, and zero disagreements.
- **Ceilings and register deltas.** Each exact rational side $S$ terminates at 29 or 30
  decimal places and equals your printed `S'` exactly.
  Every 12-place ceiling and three-significant-figure improvement in your table
  reproduces exactly against `main`.
- **Controls.** All 22 synthetic self-tests (`K0a`–`K0f`, including 400 random and
  adversarial pairs tested differentially between Methods A and B) passed before the
  checker freeze. On the six submissions, all 120 subject controls (`K1`–`K9`, 20 per
  count) came out as expected: moving the tightest pair $10^{-30}$ past contact,
  shrinking $S$ by $10^{-30}$ below extent, contracting past $\lambda^*$ by $10^{-30}$,
  duplicating or dropping a square, scaling a square by $1 \pm 10^{-30}$, skewing one
  corner by $10^{-30}$, and negating all tilted tangents are all refused.
- **Identity and Option D.** `devtools.measure_identity` confirms all six are genuinely
  new arrangements relative to `main`’s standing houses (zero shared tilt angles within
  $10^{-4}$ degrees, no one-to-one nearest-centre pairing under any box symmetry, and
  between 33 and 173 squares displaced by more than $0.1$).
  `devtools.contraction_margin` confirms `within_margin: false` on all six counts, with
  gains exceeding house padding by $10^{10}$ to $10^{16}\times$ (or strictly improving
  houses that already have zero padding at 206 and 306).
- **Isolated source replay.** After clean-room decisions finished, your `verify_cert.py`
  and `verify_cert2.py` were read line by line and replayed offline (`env -i`, `-I -B`)
  on all twelve files: 12/12 `VALID` on both programs, reproducing the exact least wall
  square and least pair $(i, j)$ found by `r1243_exact.py` on every file.

Nine findings, all notes (F1–F9); zero blocking, major, or minor findings.

## Claims by Status

*Decided* means decided independently by this review’s frozen clean-room
exact-arithmetic program.
*Replayed only* means the author’s own verifier ran offline here and printed the claimed
verdict. *Measured* means a maintained repository measurement that decides credit or
padding rather than packing validity.
*Read only* means read in the issue or JSON reports without independent exact proof.

| Claim of issue #1243 | Status | Result |
| --- | --- | --- |
| Twelve `.cert` files at commit `d9f827b1` match the stated SHA-256 digests | decided | true (12/12 exact byte match) |
| All six primary KKT certificates prove $s(n) \le S$ for $n \in \{155, 206, 271, 292, 306, 308\}$ | decided | true (Method A and Method B, 0 disagreements) |
| All six regularized certificates are valid packings at the identical exact side $S$ | decided | true (6/6 identical $S$, all valid; see F3 for $n = 292$) |
| Stated 12-place bounds are exact ceilings of $S$, and $S$ equals printed $S'$ | decided | true (all 6 exact) |
| Register-before 12-place ceilings and improvements against `main` | decided | true (all 6 exact against `main` @ `30d54c2f91`) |
| All six are new arrangements (not refinements, no shared tilt angle, $\ge 21$ squares moved $> 0.1$) | measured | confirmed by `devtools.measure_identity` (33–173 squares moved $> 0.1$, 0 shared tilts) |
| All six beat the standing houses shrunk to first contact (Option D) | measured | confirmed by `devtools.contraction_margin` (`within_margin: false` on all 6) |
| `verify_cert.py` and `verify_cert2.py` report `VALID` on all twelve files | replayed only | reproduced offline (24/24 runs `VALID`) |
| 80-digit KKT local-optimality diagnostics ($S^*$, flat motions, rattlers, MILP) | read only | numerical evidence as stated, not proved (F5) |
| Kaggle per-puzzle side-only leaderboard entries | read only | side-only claims carry no coordinates and cannot be checked (F6) |
| Search lineage (starts at 206, 292, 306; from-scratch pinwheels at 271, 308; 155 parent) | read only | consistent with identity measurements; search code unpublished (F8) |
| AI assistance (Claude Code under Evan Daniel’s direction) | read / checked | consistent with commit trailer `Co-Authored-By: Claude Fable 5.2` (F9) |

## Scope

**Read before the plan freeze (`290691b67d`):** GitHub issue #1243 body and comments
(`programs/issue-1243.json`); `packing/campaign/result-import.md`;
`packing/devtools/measure_identity.py` and `contraction_margin.py` docstrings; recent
Stage 4 reviews on `main` (`review-2026-12-11-evand-1194-n209-exact.md`,
`review-2026-12-13-de-winter-1218-n199-upper.md`,
`review-2026-12-13-park-1226-n30-lower.md`); standing frontier case headers
`packing/frontier/n-{155,206,271,292,306,308}.md`; and the first six lines of an earlier
retained `.cert` data file on `main`
(`evand-n155-explorer-2026-10-17/.../s155_ex2.cert`) for the published `.cert` text
schema.

**Written and frozen before cloning the submission (`abd5982e2d`):** `r1243_exact.py`,
`r1243_selftest.py`, and `r1243_controls.py`, tested on synthetic inputs only
(`out/selftest.json`, 22/22 passed).

**Read and run before opening any source `.py` file:** `git clone --no-checkout` of
`evand/square-packing` into `/Volumes/spud-ext3/tmp/review-1243/evand-repo/`; extraction
of the twelve `.cert` files as data only; full clean-room verification and K1–K9
controls via `r1243_controls_v2.py` (calling frozen `r1243_exact.py` byte for byte); and
maintained `devtools.measure_identity` and `devtools.contraction_margin` runs against
`main`’s house witnesses.

**Read after clean-room decisions completed:** commit `d9f827b1` metadata and trailers;
repository `LICENSE`; `search/exact/verify_cert.py` and `search/exact/verify_cert2.py`
in full; and `s<n>_1213_vs_prior.json` summaries for cross-checking issue figures.

**Not read:** `exactsolve.py`, the regularizer, `pk.py`, `lineage.py`, and the
population-search code.

## Custody and Licences

- Source repository: `https://github.com/evand/square-packing`, cloned with
  `--no-checkout --filter=blob:none` outside this repository; pinned commit
  `d9f827b14804c6d5a673d00d898c116389ceb789`, authored and committed by
  `Evan Daniel <evanbd@gmail.com>` on `2026-12-13T20:18:53Z` (32 minutes before issue
  #1243 was filed at `2026-12-13T20:51:24Z`).
- Commit trailer: `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- Repository `LICENSE` at the pin (SHA-256
  `c51886c0f7e6724a7d89fc22cb237a1688ba1bbff04cb21a13b8e1a01fb15578`): MIT License,
  `Copyright (c) 2026 Evan Daniel`.
- `search/exact/verify_cert.py` (SHA-256
  `3299ca0c0f02f7c221deeea69a9a85b5a90db6bc410b20727fdff211c92bed52`) and
  `search/exact/verify_cert2.py` (SHA-256
  `55140a35d95d9eaa64a14c3b044641efbcda94ebfc3b12b7dec9fa52692e31d3`) are byte-identical
  to the copies already retained in `evand-square-packing-2026-10-05`.
- This review packet retains none of the source’s files; only this lane’s programs,
  frozen manifests, and machine receipts are committed.

## The Claim, Re-Derived

Each row `x y t` of a `.cert` file specifies exact rationals $x, y, t \in \mathbb{Q}$,
defining unit vector $u = ((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$, orthogonal unit vector
$v = (-u_y, u_x)$, and the closed unit square
$\{(x, y) + a\,u + b\,v : \lvert a \rvert, \lvert b \rvert \le 1/2\}$ inside $[0, S]^2$.
The bound $s(n) \le S$ follows from six exact hypotheses checked in `r1243_exact.py`:

- **H1 (Custody):** Extracted bytes match the issue’s SHA-256 digest.
- **H2 (Strict parsing & cardinality):** Header declares exactly `n` and exact rational
  $S > 0$, followed by strictly `n` three-token rational rows with no trailing data.
- **H3 (Exact unit squares):** Built corners form a counter-clockwise parallelogram with
  perpendicular edges of exact squared length $1$ and unit cross product.
- **H4 (Box containment):** All $4n$ exact corner coordinate inequalities
  $0 \le x \le S$ and $0 \le y \le S$ hold.
- **H5 (Pairwise interior disjointness):** Checked by two independent methods sharing
  only the exact corners:
  - *Method A (Separating Axis Theorem):* Any pair with $\lvert c_i^x - c_j^x \rvert \ge
    3/2$ or $\lvert c_i^y - c_j^y \rvert \ge 3/2$ has centre distance squared $\ge 9/4 >
    2$ and therefore disjoint circumdiscs of radius $\sqrt{2}/2$ (and gap $> 1/12$,
    verified against the observed minimum gap).
    Every remaining pair is projected onto all four unit edge normals derived from the
    corners; interiors are disjoint iff the maximum axis gap is $\ge 0$.
  - *Method B (Bounding-box filter + exact Sutherland–Hodgman clipping):* Pairs whose
    exact axis-aligned bounding boxes have disjoint interiors are interior-disjoint;
    every remaining pair is clipped in exact `Fraction` arithmetic against all four
    directed edges of square $i$, and twice the shoelace area of $A \cap B$ must equal
    $0$.
- **H6 (Bound arithmetic):** Primary and regularized certificates carry identical exact
  $S$; each 12-place ceiling $D_{12}$ satisfies $D_{12} - 10^{-12} < S \le D_{12}$; and
  $S < R_n$ strictly against `main`’s verified house bound $R_n$.

## What This Review Decided With Its Own Programs

All twelve files returned `verdict: VALID` with `unit_squares_ok: true`, zero wall
violations, zero wall contacts, zero pair overlaps, zero touching pairs, and zero
disagreements between Method A and Method B (`out/decisions.json`).

| $n$ | Exact rational side $S$ | Max corner den. digits | KKT axis / tilted (classes) | Reg. axis / tilted (classes) | Method A evaluated / Method B clipped (KKT) | KKT uniform-contraction margin |
| ---: | --- | ---: | --- | --- | --- | ---: |
| 155 | `6475720304915926873673931375941 / 5e29` | 106 | 96 / 59 (17) | 98 / 57 (15) | 504 / 154 | $1.295144 \times 10^{-19}$ |
| 206 | `743006671349788200303106355779 / 5e28` | 106 | 161 / 45 (19) | 167 / 39 (7) | 695 / 100 | $1.486013 \times 10^{-19}$ |
| 271 | `16947786891163543611171899281043 / 1e30` | 106 | 164 / 107 (25) | 164 / 107 (18) | 914 / 308 | $1.694779 \times 10^{-19}$ |
| 292 | `17589053943331050005706866253627 / 1e30` | 106 | 211 / 81 (42) | 233 / 59 (6) | 1,022 / 167 | $1.758905 \times 10^{-19}$ |
| 306 | `1796289796064818884026321684209 / 1e29` | 106 | 196 / 110 (31) | 199 / 107 (22) | 1,096 / 298 | $1.796290 \times 10^{-19}$ |
| 308 | `4498353973334001125671937149741 / 2.5e29` | 106 | 173 / 135 (31) | 174 / 134 (26) | 1,094 / 383 | $1.799342 \times 10^{-19}$ |

**Certificate structure (F1).** Every one of the twelve certificates uses the same
uniform padding scheme: least wall slack is exactly $5 \times 10^{-21} = 1/(2 \times
10^{20})$, least pair gap is $10^{-20}$ (within $10^{-34}$), and uniform contraction
about the origin removes $S \times 10^{-20}$, landing on the issue’s 80-digit KKT side
$S^*$ to 21 decimal places on all six counts (for example, at $n = 155$, contracted side
`12.951440609831853747218348345782` vs.
reported $S^* = 12.951440609831853747218\ldots$).

## Controls

Before the checker freeze (`abd5982e2d`), `r1243_selftest.py` passed **22/22** synthetic
controls (`K0a`–`K0f`, `out/selftest.json`, 0.09 s), including 400 random and
adversarial rational pairs (131 overlapping, 35 touching, 234 strict, including
$10^{-30}$ perturbations) with zero disagreements between Method A and Method B.

On the submission (`out/controls.json`, 60.9 s wall / 56.8 s CPU), all **120/120**
planned subject controls (`H1`, `H2_H5`, and `K1`–`K9`, 20 per count across all six
counts) came out as expected (`unexpected = 0`):

| Control | Mutation / check (repeated on all 6 counts) | Outcome (6/6 counts) |
| --- | --- | --- |
| `H1` / `H2_H5` | SHA-256 match and clean-room exact validity of both primary and regularized `.cert` | All 12 exact digest matches, all 12 `VALID` |
| `K1_contact` | Shift square $j$ of tightest pair by exact `min_gap` along its separating normal | Accepted, $\ge 1$ exact touching pair |
| `K1_overlap` | Shift square $j$ of tightest pair by `min_gap` $+ 10^{-30}$ | Refused by both Method A and Method B, naming pair $(i, j)$, 0 disagreements |
| `K2_wall_exact` | Lower $S$ to exact max corner extent ($\sim 5 \times 10^{-21}$ below $S$) | Accepted with exact wall contact |
| `K2_wall_fail` | Lower $S$ to extent $- 10^{-30}$; shift all squares left by min $x$-clearance $+ 10^{-30}$ | Both refused on walls alone (pairs stay valid) |
| `K2_contract` | Contract uniformly by exact $\lambda^*$ (accept) and $\lambda^* - 10^{-30}$ (refuse) | Accepted at $\lambda^*$ with touching pair; refused at $\lambda^* - 10^{-30}$ by both methods |
| `K3_count_dup` | Overwrite last square with first; drop last row; append duplicate row | All three refused (overlap / strict cardinality) |
| `K4_shape` | Scale corners of square 0 and first turned square by $1 \pm 10^{-30}$; skew one corner by $10^{-30}$ | All refused as non-unit or non-parallelogram |
| `K5_orient` | Negate $t \to -t$ on all turned squares; restate 3 turned squares with $(1+t)/(1-t)$ and $-1/t$ | All-negated refused by overlap; quarter-turn reparametrization accepted with identical exact `min_gap` |
| `K6_symmetry` | Reflect horizontally, quarter-turn, reverse square list | All accepted with identical exact `min_gap` |
| `K7_regularized_pair` | Compare `s<n>_1213_regularized.cert` against `s<n>_1213.cert` | Identical exact $S$, both `VALID` |
| `K8_ceilings` | Exact 12-place ceiling $D_{12}$, $D_{12} - 10^{-12} < S \le D_{12}$, and $S = S'$ | Exact on all 6 counts |
| `K9_register_delta` | Strict $S < R_n$ against `main` frontier `exact_form` and 3-sf improvement match | Exact on all 6 counts |

## The Source’s Checkers, Read and Replayed

Read only after clean-room decisions and `K1`–`K9` controls finished.

- **`search/exact/verify_cert.py`** (77 lines, standard library `fractions.Fraction`):
  checks $c^2 + s^2 = 1$, strict containment in $(0, S)^2$ using axis half-extent
  $(\lvert c \rvert + \lvert s \rvert)/2$, circumdisc skip $(x_j - x_i)^2 + (y_j -
  y_i)^2 > 2$, and strict separation on at least one of the four face normals.
  Sound.
- **`search/exact/verify_cert2.py`** (72 lines, standard library `fractions.Fraction`):
  builds exact CCW corners, checks every corner strictly in $(0, S)^2$, applies the same
  exact circumdisc skip, and verifies no vertex lies in the closed other polygon and no
  two closed edges intersect.
  Sound.
- **Minor parsing and print notes (F7):** both programs slice `rows[1:n + 1]`, which
  would silently ignore trailing rows past `n` (none exist in any of the twelve pinned
  files, confirmed by our strict parser), and both print `float(S):.20g` (binary64),
  which drifts at the 16th–17th digit while the exact rational `S` is authoritative.

**Isolated offline replay (`out/source-replay.log`).** Both verifiers ran under `env -i`
with `-I -B` on CPython 3.14.7 across all twelve extracted `.cert` files (24 runs, 81 s
wall): all 24 exited 0 with `VALID`, and `verify_cert.py` reported the exact same least
wall square and least pair $(i, j)$ as `r1243_exact.py` on all twelve files.

## Against the Register

Facts for the import; this review touches no register, frontier, or witness file.

**Arrangement identity (`devtools.measure_identity`, `out/identity-n<n>.json`).** Every
primary certificate `#1243-kkt` was measured against `main`’s standing house witness
(`witnesses/known-best/n-<n>.yaml`), the house’s regularized view (for $n \in \{155,
206, 271, 292, 306\}$; at $n = 308$, `n-308-regularized.yaml.gz` uses `representation:
corners` and is not accepted by `witness-center-basis:`), and the submission’s own
`#1243-reg` view.

| $n$ | Against `main` house (`T-NNN`) | One to one | Moved $> 0.1$ / $> 0.01$ (opt. assign.) | Largest move | Largest turn | Shared tilts ($\le 10^{-4\circ}$) | Centred $L^2$ (best / runner-up) | `#1243-kkt` vs. `#1243-reg` |
| ---: | --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 155 | `T-197` (Daniel) | no | 33 / 41 | 0.952 | $44.47^\circ$ | 0 | 6.49 / 8.99 | 1-to-1 (`max = 0.383`, 5 $> 0.1$) |
| 206 | `T-174` (Couzo / Daniel / PingYou) | no | 37 / 73 | 0.875 | $44.73^\circ$ | 0 | 11.39 / 11.79 | 1-to-1 (`max = 0.046`, 0 $> 0.1$) |
| 271 | `T-352` (Daniel) | no | 173 / 199 | 1.101 | $38.62^\circ$ | 0 | 66.74 / 66.81 | 1-to-1 (`max = 0.043`, 0 $> 0.1$) |
| 292 | `T-323` (de Winter / Mishapolk) | no | 94 / 124 | 1.002 | $43.57^\circ$ | 0 | 24.61 / 27.82 | not 1-to-1 (`max = 0.589`, 22 $> 0.1$, F3) |
| 306 | `T-174` (Couzo / PingYou) | no | 57 / 135 | 0.854 | $39.90^\circ$ | 0 | 10.23 / 13.16 | 1-to-1 (`max = 0.537`, 7 $> 0.1$) |
| 308 | `T-354` (Daniel) | no | 114 / 144 | 0.996 | $22.63^\circ$ | 0 | 24.68 / 24.68 | 1-to-1 (`max = 0.354`, 2 $> 0.1$) |

The issue’s comparison table reports slightly smaller move counts (`> 0.1`: 31, 21, 164,
30, 60, 111) because it compares regularized views on load-bearing squares only, whereas
`devtools.measure_identity` matches all $n$ squares including rattlers.
Both measurements agree unconditionally: **all six are genuinely new arrangements**, not
refinements.

**Option D contraction margin (`devtools.contraction_margin`,
`out/contraction-n<n>.json`).** Because all six are new arrangements, Option D’s
restatement rule does not trigger; we ran `devtools.contraction_margin` on every
standing house `--against` the new certificate regardless, confirming every improvement
clears the standing house’s padding decisively:

| $n$ | Standing house (`T-NNN`) | House margin | Binding pair | Gain $R - S$ | Gain / margin | `within_margin` | Routes checked |
| ---: | --- | ---: | --- | ---: | ---: | --- | --- |
| 155 | `T-197` | $1.295226 \times 10^{-19}$ | (9, 10) | $8.203348 \times 10^{-4}$ | $6.33 \times 10^{15}$ | `false` | both routes |
| 206 | `T-174` | `0` | (190, 206) | $2.523640 \times 10^{-5}$ | $\infty$ | `false` | both routes |
| 271 | `T-352` | $1.694894 \times 10^{-19}$ | (11, 12) | $1.153137 \times 10^{-3}$ | $6.80 \times 10^{15}$ | `false` | both routes |
| 292 | `T-323` | $7.030684 \times 10^{-14}$ | (196, 209) | $9.624959 \times 10^{-4}$ | $1.37 \times 10^{10}$ | `false` | both routes |
| 306 | `T-174` | `0` | (260, 266) | $5.357568 \times 10^{-4}$ | $\infty$ | `false` | `--no-routes` (exact checks) |
| 308 | `T-354` | $1.799555 \times 10^{-19}$ | (84, 86) | $2.138154 \times 10^{-3}$ | $1.19 \times 10^{16}$ | `false` | `--no-routes` (exact checks) |

No catalogued conjectured optimum exists on `main` at any of the six counts.

## Trust Boundaries

- **This review’s clean-room checker (`r1243_exact.py`):** trusts CPython 3.14.7’s
  arbitrary-precision integer and `fractions.Fraction` arithmetic and its own 450-line
  implementation, validated by 22 synthetic self-tests (400 random/adversarial pairs)
  and 120 subject controls.
  Methods A and B share only the exact corner tuples.
- **With the source:** zero shared code.
  `r1243_exact.py` was written and frozen before cloning `evand/square-packing` or
  opening `verify_cert.py` or `verify_cert2.py`.
- **With this repository:** zero shared code in the decider; `devtools.measure_identity`
  and `devtools.contraction_margin` ran separately for credit and Option D measurements.
- **System family:** producer commit names `Claude Fable 5.2` (Anthropic) and issue
  discloses Claude Code; this review lane is Gemini.
  Independent implementation AND distinct AI system family (F9).

## Findings

All nine findings are graded **note**; zero blocking, zero major, zero minor.

- **F1 (note, geometry):** All twelve certificates are uniformly padded by
  $\sim 10^{-20}$ (least wall clearance $5 \times 10^{-21}$, least pair separation
  $\sim 10^{-20}$, zero exact contacts), so uniform contraction recovers the reported
  80-digit KKT side $S^*$ to 21 places on all six counts.
- **F2 (note, identity & Option D):** All six packings are new arrangements relative to
  `main`’s standing houses (`one_to_one: false`, zero shared tilt angles, 33–173 squares
  moved $> 0.1$) and satisfy `within_margin: false` by $10^{10}$–$10^{16}\times$ (or
  against zero-margin houses).
- **F3 (note, regularized view at 292):** At 155, 206, 271, 306, and 308, the
  regularized certificate matches the primary KKT certificate one to one at the same
  exact side $S$. At $n = 292$, where the KKT point has 39 rattlers and 144 flat
  motions, regularizing straightens 22 tilted squares (81 tilted in 42 angle classes
  down to 59 in 6 classes; axis-parallel 211 up to 233) and moves 22 squares by more
  than $0.1$ (max $0.589$), making nearest-centre matching non-1-to-1 between
  `s292_1213.cert` and `s292_1213_regularized.cert`. Both are independently verified
  valid packings at the identical side $S$; the import lane should adopt the primary KKT
  certificate as the house witness and run the standard regularization pipeline (or note
  which view is retained).
- **F4 (note, commit message):** Commit `d9f827b1` says `(seven records, one issue)` in
  its body while staging six counts (`155, 206, 271, 292, 306, 308`). Harmless wording
  leftover; no seventh count is claimed or present in the commit’s candidate files.
- **F5 (note, local optimality):** The issue’s local-optimality diagnostics ($S^*$, flat
  motions, corner–corner contacts, rattlers, MILP $\mathrm{d}S$, including $n = 306$’s
  float-noise $-3.3 \times 10^{-17}$) match `s<n>_1213_vs_prior.json` and are explicitly
  described as 80-digit numerical evidence rather than interval proofs.
  None of the six upper bounds depends on them.
- **F6 (note, Kaggle side-only claims):** The issue transparently discloses earlier
  side-only Kaggle leaderboard entries near the claimed sides at 155, 206, 271, and 292,
  and lower side-only entries at 271 ($4.7 \times 10^{-3}$ lower), 306 ($1.9 \times
  10^{-3}$ lower), and 308 ($1.7 \times 10^{-4}$ lower).
  Side-only entries publish no coordinates and are not checkable packings.
- **F7 (note, source verifiers):** `verify_cert.py` and `verify_cert2.py` slice
  `rows[1:n + 1]` without refusing extra trailing lines and print binary64 `float(S)`.
  All twelve pinned files have exact cardinality $n$ (verified strictly by
  `r1243_exact.py`) and exact rational $S$.
- **F8 (note, attribution & lineage):** Because all six are new arrangements, Evan
  Daniel is the finder of all six packings under the project’s attribution policy.
  The issue explicitly credits Francisco Couzo’s packing as the search start at 206 and
  306 and Joost de Winter / Mishapolk’s packing as the start at 292, notes an unlogged
  2026-11-28 internal ancestor at 155 (replacing `T-197`), and reports from-scratch
  uneven-arm pinwheel constructions at 271 and 308 (replacing `T-352` and `T-354`).
- **F9 (note, AI disclosure & independence):** The issue discloses Claude (Claude Code)
  for search, checks, and drafting under Evan Daniel’s direction, matching commit
  `d9f827b1`’s `Co-Authored-By: Claude Fable 5.2` trailer.
  Because this blind Stage 4 review ran on Gemini with zero shared code, it provides
  independent verification across distinct AI system families.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze (`bcdbe20711`); recommendations only, as the owner and
import lane decide the registered fields.

- **Verification (`V`):** **`V3`** across all six counts — exact rational machine
  certificates replayed cleanly with both standard-library source checkers.
- **Confirmation (`C`):** **`C3`** across all six counts — independently decided in
  exact rational arithmetic by a clean-room implementation (`r1243_exact.py`, two
  independent pairwise deciders, 0 disagreements, 22 synthetic self-tests and 120
  subject controls) authored by a distinct AI system family (Gemini vs.
  producer’s Claude). Not `C4`, as this review is not a human oversight record.
- **Significance (`S1`–`S5`):**
  - **`S3`** for `155`, `271`, `292`, `306`, and `308`: each establishes a new verified
    record via a genuinely new arrangement (`one_to_one: false`, 0 shared tilts) with
    gains of $5.36 \times 10^{-4}$ to $2.14 \times 10^{-3}$, squarely matching `T-197`,
    `T-347`–`T-354`, `T-317`, and `T-390`.
  - **`S3` (with `S2`/`S3` boundary note)** for `206`: genuinely new non-1-to-1
    arrangement (37 squares moved $> 0.1$, max move $0.875$, max turn $44.73^\circ$, 0
    shared tilts, beating zero-margin `T-174`), consistent with `T-352`’s `S3` in the
    #1135 batch; if scored purely by magnitude ($2.52 \times 10^{-5}$) as a standalone
    entry, it sits near the `S2`/`S3` boundary.
  - **Not `S4`:** no conjectured optimum refuted, no lower bound or exact optimum, and
    the population-search method remains unpublished.
- **Novelty & credit:** All six establish new verified best-known packings in the
  register (and first public packings at the listed leaderboard sides for 155, 206, 271,
  and 292). Finder credit: Evan Daniel on all six, recording lineage starts in notes
  (Francisco Couzo at 206 and 306; Joost de Winter / Mishapolk at 292).

## Things That Did Not Go to Plan

- **Minimal post-freeze fix to the controls driver (`r1243_controls_v2.py`).** Frozen
  `r1243_exact.py` ran untouched byte for byte (`363cca85…`). On its first run, frozen
  `r1243_controls.py` had two driver-only bugs: its `_rec(...)` calls omitted the `n`
  argument, and its stdlib YAML frontmatter reader did not handle the block-wrapped
  multi-line `exact_form:` in `packing/frontier/n-206.md`. Both were fixed in
  `r1243_controls_v2.py` while leaving Commit 2’s frozen files untouched; all 120/120
  controls then ran cleanly.
- **`n-308-regularized.yaml.gz` format.** `devtools.measure_identity` rejected
  `atlas/known-best/regularized/n-308-regularized.yaml.gz` under `witness-center-basis:`
  because that file uses `representation: corners`. The standing house witness
  `witnesses/known-best/n-308.yaml` was measured directly (`out/identity-n308.json`).
- **`contraction_margin --no-routes` at 306 and 308.** Full two-route contraction
  verification ran cleanly at 155, 206, 271, and 292, but on `n = 306` (whose PingYou
  house witness has 531-digit denominators) pure-Python route 2 exceeded 7 minutes and
  was cancelled. Both `n = 306` and `n = 308` completed cleanly with `--no-routes` (which
  retains exact rational wall and pair checks), confirming `margin = 0` at 306 and
  `margin = 1.800e-19` at 308 (`within_margin: false` on both).

## Questions for the Owner

1. **Significance at $n = 206$:** Confirm `S3` across the six-count batch (matching
   `T-352`’s batch precedent) or score `206` at `S2` standalone on its $2.52 \times
   10^{-5}$ gain?
2. **Lineage notes:** Record Evan Daniel’s start credits (Couzo at 206 and 306; de
   Winter / Mishapolk at 292) in provenance notes while keeping Evan Daniel as sole
   finder of these six new arrangements?

## Questions for the Author

1. Commit `d9f827b1` mentions `(seven records, one issue)` while staging six counts —
   was a seventh count intentionally held back for a later request?
2. At $n = 292$, `s292_1213_regularized.cert` moves 22 squares by more than $0.1$ and
   straightens 22 tilted rattlers/flat-motion squares relative to `s292_1213.cert`; do
   you prefer `s292_1213.cert` as the primary house witness for adoption?

## Verdict

**All six upper bounds are accepted (`VALID`, `V3` / `C3` recommended).** Each of
`s155_1213.cert`, `s206_1213.cert`, `s271_1213.cert`, `s292_1213.cert`,
`s306_1213.cert`, and `s308_1213.cert` — together with all six `_regularized.cert` views
at the identical exact sides — is independently proved feasible in exact rational
arithmetic by two distinct clean-room methods, passes all 120 subject controls,
reproduces on both source verifiers in offline isolation, constitutes a genuinely new
arrangement relative to `main`’s standing house, and clears Option D decisively.

## What I Ran

All programs ran under CPython 3.14.7 (`packing/.venv/bin/python3`); clean-room checkers
and source replays ran under `env -i` with `-I -B` on the standard library alone.

| Program / step | Output | Wall / CPU |
| --- | --- | ---: |
| `r1243_selftest.py` | `SELFTEST 22/22 all_passed=True` | 0.1 s / 0.1 s |
| `r1243_controls_v2.py` (all 12 certs + 120 controls) | `12/12 VALID`, `CONTROLS 120/120`, `unexpected=0` | 61.0 s / 56.8 s |
| `devtools.measure_identity` (all 6 counts) | 6 receipts (`out/identity-n*.json`), all new arrangements | ~15 s / ~14 s |
| `devtools.contraction_margin` (155, 206, 271, 292 full; 306, 308 `--no-routes`) | 6 receipts (`out/contraction-n*.json`), all `within_margin: false` | ~270 s / ~260 s |
| Isolated `verify_cert.py` + `verify_cert2.py` (24 runs) | `24/24 VALID` (`out/source-replay.log`) | 81.0 s / ~80 s |

Total deciding compute: ~7.1 wall-minutes (~6.8 CPU-minutes), excluding the cancelled
7.6-minute full-route `contraction_margin` attempt on 531-digit `n = 306`.

## Relation to the Import

This review modifies no register, frontier, witness, atlas, or changelog record.

- **Retained certificate recommendation:** retain `s<n>_1213.cert` at commit `d9f827b1`
  as the primary certificate for each of the six counts (with `_regularized.cert`
  optionally kept as display reference), and run the project’s standard adoption and
  regularization pipeline (`adopt_houses` + strong regularization runs) in the import
  pull request.
- **Receipts ready for reuse:** `out/identity-n{155,206,271,292,306,308}.json` and
  `out/contraction-n{155,206,271,292,306,308}.json` in this review’s packet.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
