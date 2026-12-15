# Blind Stage 4 Review Plan: Issue #1243 (Evan Daniel, Six Upper Bounds at n = 155, 206, 271, 292, 306, 308)

**Lane:** `r1243`.
**Frozen:** 2026-12-14 UTC, before cloning or fetching `evand/square-packing` at commit `d9f827b14804c6d5a673d00d898c116389ceb789` and before opening any file, witness, or verification script from the submission.

## 1. Subjects and Pre-Freeze Reading

**What was read before this plan freeze:**

- GitHub issue `#1243` metadata, body, and comments (`programs/issue-1243.json`), retrieved via `gh issue view 1243`.
- Standing repository Stage 4 runbook (`packing/campaign/result-import.md`), `packing/devtools/measure_identity.py` and `packing/devtools/contraction_margin.py` docstrings (for CLI invocation of maintained identity/contraction tools), and recent Stage 4 review records on `main` (`docs/project/reviews/review-2026-12-11-evand-1194-n209-exact.md`, `review-2026-12-13-de-winter-1218-n199-upper.md`, `review-2026-12-13-park-1226-n30-lower.md`, and `packing/resources/web/park-1226-review-2026-12-13/programs/plan.md`).
- Standing frontier case frontmatter on `main` (`30d54c2f91`) for `n = 155, 206, 271, 292, 306, 308` (`packing/frontier/n-{155,206,271,292,306,308}.md`).
- First 6 lines of an earlier retained `.cert` data file on `main` (`packing/resources/web/evand-n155-explorer-2026-10-17/source/search/packer/candidates/s155_ex2.cert`) to confirm the published `.cert` text schema (`# ...` comment lines, `<n> <S>`, then `n` lines of `<x> <y> <t>` rationals with `(c, s) = ((1-t^2)/(1+t^2), 2t/(1+t^2))`).

**What was NOT read before this plan freeze:**

- Nothing from `evand/square-packing` at commit `d9f827b14804c6d5a673d00d898c116389ceb789` (repository not yet cloned or fetched).
- Zero `.cert`, `.json`, `.txt`, or `.py` files from issue #1243's submission.
- Zero third-party verification scripts (`verify_cert.py`, `verify_cert2.py`, `exactsolve.py`, `lineage.py`, etc.).
- Zero earlier reviews of #1243 (none exist on `main`).

## 2. Claims Under Review

Issue #1243 (filed by Evan Daniel, `@evand`, 2026-12-13T20:51:24Z) claims six new rational upper bounds in `https://github.com/evand/square-packing` at commit `d9f827b14804c6d5a673d00d898c116389ceb789` under `search/packer/candidates/`, each provided as both an exact KKT rational certificate (`s<n>_1213.cert`) and a regularized display view at the same side (`s<n>_1213_regularized.cert`), for 12 certificate files in total:

| n | Claimed 12-place ceiling | Register on `main` (12-place ceiling) | Claimed improvement | Primary cert SHA-256 (stated) | Regularized cert SHA-256 (stated) |
| ---: | ---: | ---: | ---: | --- | --- |
| 155 | `12.951440609832` | `12.952260944651` | `8.20e-4` | `c32cd335a2b914bad617c247d01c2d04c8875b12f6049b65b6baaf34edcb5514` | `2f65d5a2e00c5f872f53dcfb1aa37bb6f40eb59093f30249dc3c9c799b812bea` |
| 206 | `14.860133426996` | `14.860158663392` | `2.52e-5` | `bdb24242753dfb17db8b4fa75f54205a0dbb1cf3b69fe11291185b9a75da20b7` | `7ee08b0eac6397ec0366d6b4db8ff48a7163dff159e968cf86b7da615a3ae094` |
| 271 | `16.947786891164` | `16.948940028372` | `1.15e-3` | `cbc4a34dbb1dd7fed7e2bb1c5db763b5e68c57a2c5eaaf09ba38f08740a72631` | `91016585e82d7001a52dd2e27eb7b6cbc2dcf7340149d11afc574d37d276c9c3` |
| 292 | `17.589053943332` | `17.590016439231` | `9.62e-4` | `dd1b9f3818b1b2e22027d5e52f85b102760d48e774d84a1feda3da2b318e8287` | `1296ea1f8ee5435b3b8e585fae430779144a8eb0e25a610415c75e761404065e` |
| 306 | `17.962897960649` | `17.963433717492` | `5.36e-4` | `2f10bf52be0f358a2ba71483ef8069a36a10e9fe486fc5a1c08088e303a8a3c7` | `8202064fa8321274d2b1e85b11925d632b1107cfa1a4655e5d9843bb9cbd6cf0` |
| 308 | `17.993415893337` | `17.995554047369` | `2.14e-3` | `d381208c9f4c5e58e8758a5dcae597cfdfc887b900dbe11e6d5d1eb896ebb100` | `a0998028fb7bd7dc489045a7ec8ee6690a38b1f7c5f4bd8f25da8239d0975e4d` |

Additional claims to check or classify:

- **Relationship to standing packings:** Issue claims all six are new packings (different local minima, no shared tilt angle, >= 21 squares displaced > 0.1 from the register's packing), not refinements; credits Francisco Couzo's packing as start at 206 and 306, and Joost de Winter / Mishapolk's packing as start at 292; states 155 replaces evand's own #669 from an unlogged parent (2026-11-28) and 271, 308 were built from scratch (uneven-arm pinwheel construction) replacing evand's own #1135.
- **Side-only Kaggle claims:** Noted as uncheckable side-only leaderboard entries without coordinates; cross-check against retained Kaggle data on `main` if present.
- **Local optimality:** Explicitly labelled in the issue as 80-digit numerical evidence, not interval proofs; out of scope for exact proof decision (note status clearly, do not claim proved).
- **AI assistance & licence:** Issue states Claude (Claude Code) assisted with search, checks, and request under Evan Daniel's direction; verify commit metadata/trailers and repository `LICENSE` after fetching.

## 3. Decision Criteria and Hypotheses

For each count $n \in \{155, 206, 271, 292, 306, 308\}$ and each of its two `.cert` files (12 files total), a rational certificate establishes $s(n) \le S$ iff all six hypotheses hold in exact arithmetic (`fractions.Fraction`, Python 3.14 standard library only):

- **H1 (Custody):** File bytes extracted from `evand/square-packing` at commit `d9f827b14804c6d5a673d00d898c116389ceb789` match the issue's stated SHA-256 digest byte for byte.
- **H2 (Strict parsing & cardinality):** File contains comment lines (`#...`) or blank lines, one header `<count> <S>` with `count == n` and exact rational $S > 0$, followed by strictly `n` data rows `<x> <y> <t>` of exact rationals (integers, `p/q`, or terminating decimals; no floats, NaNs, or trailing data).
- **H3 (Exact unit squares):** Setting $u = ((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$ and $v = (-u_y, u_x)$, the four corners $c \pm \tfrac{1}{2}u \pm \tfrac{1}{2}v$ are checked directly as an exact parallelogram with perpendicular edges of exact squared length $1$.
- **H4 (Exact containment in $[0, S]^2$):** Every corner $(x, y)$ of all $n$ squares satisfies $0 \le x \le S$ and $0 \le y \le S$ in exact `Fraction` arithmetic (recording exact wall slacks, touching walls, and any violations).
- **H5 (Exact pairwise interior disjointness by two independent methods):**
  - **Method A (Separating edge normals):** For every unordered pair $(i, j)$ ($0 \le i < j < n$), compute exact signed projections of all 4 corners of both squares onto all 4 edge normals ($u_i, v_i, u_j, v_j$); let $g_{\max}(i, j) = \max_k g_k$ where $g_k = \max(\min B - \max A,\ \min A - \max B)$ along normal $k$. By the Separating Axis Theorem for convex polygons with nonempty interiors, interiors are disjoint iff $g_{\max}(i, j) \ge 0$ (touching iff $g_{\max} = 0$, strict iff $g_{\max} > 0$, overlapping iff $g_{\max} < 0$).
  - **Method B (Exact bounding-box filter + Sutherland–Hodgman polygon clipping):** If the exact axis-parallel bounding boxes of squares $i$ and $j$ have disjoint interiors ($\max_x A \le \min_x B$ or $\max_x B \le \min_x A$ or $\max_y A \le \min_y B$ or $\max_y B \le \min_y A$), they are interior-disjoint. Otherwise, clip polygon $B$ against all 4 oriented half-planes of polygon $A$ in exact `Fraction` arithmetic and compute twice the shoelace area $2 \cdot \operatorname{Area}(A \cap B)$; interiors are disjoint iff $2 \cdot \operatorname{Area}(A \cap B) = 0$.
  - Require **zero disagreements** between Method A and Method B on every pair of every file.
- **H6 (Exact bound arithmetic):**
  - Both `s<n>_1213.cert` and `s<n>_1213_regularized.cert` have the identical exact rational side $S$.
  - The issue's 12-place bound $D_{12}$ is the exact 12-place ceiling of $S$: $D_{12} - 10^{-12} < S \le D_{12}$.
  - $S < R_n$ strictly, where $R_n$ is `main`'s verified upper bound `exact_form` in `packing/frontier/n-<n>.md`, and $R_n - S$ matches the issue's stated improvement.

## 4. Clean-Room Verification Architecture (Frozen in Commit 2)

All clean-room checkers will be written using Python 3.14 standard library only (`fractions.Fraction`, `math`, `hashlib`, `json`, `pathlib`), BEFORE cloning `evand/square-packing` or reading any third-party code:

- `programs/r1243_exact.py`: Strict `.cert` parser, exact corner constructor & unit-square geometry checker, Method A (all-pairs exact separating edge normals, with an exact distance/axis pre-check ONLY? No: Method A runs an exact bounding-box gap check where any bounding-box separation $\ge 0$ IS an exact separating axis? Wait: to keep Method A and Method B genuinely independent in code paths, Method A checks all 4 square edge normals directly — with an exact $L_\infty$ centre-distance pre-filter `max(|dx|, |dy|) >= sqrt(2)` checked via `|dx| >= 3/2` or `|dy| >= 3/2` ONLY for fast skip? Even better: compute exact `dx^2 + dy^2 > 2` in `Fraction` or check exact axis extents directly — actually, for $n \le 308$, $\binom{308}{2} = 47{,}278$ pairs, so checking all pairs with exact bounding-box separation in Method B and exact edge-normal separation (with exact `|dx| >= 2` or `|dy| >= 2` impossible to touch since unit square circumradius is $\sqrt{2}/2 < 1$, wait: $\sqrt{2} < 3/2$, so if $|dx| \ge 3/2$ or $|dy| \ge 3/2$ then $dx^2 + dy^2 \ge 9/4 > 2$ and the closed discs of radius $\sqrt{2}/2$ are strictly disjoint — AND we still want exact `least_pair_margin` over all close pairs, where any pair with $|dx| < 3/2$ and $|dy| < 3/2$ is evaluated on all 4 edge normals! In fact, computing `g_k` on all 4 edge normals for all close pairs takes ~1 second per packing in Python `Fraction`! To ensure zero possibility of missing a least margin, any pair skipped by `|dx| >= 3/2` or `|dy| >= 3/2` has gap at least $3/2 - \sqrt{2} > 0.085$, and we also record the exact count of skipped vs full-normal pairs and verify no skipped pair could be tighter than the observed least margin). Even better: on `r1243_exact.py`, Method A evaluates edge normals on every pair with `dx^2 + dy^2 <= 2` (or `max(|dx|, |dy|) < 3/2`, provably disjoint by `dx^2 + dy^2 >= 9/4 > 2` since circumradius is $\sqrt{2}/2$), while Method B uses exact axis-aligned bounding-box disjointness + exact Sutherland–Hodgman polygon clipping!
- `programs/r1243_selftest.py`: Synthetic self-tests (`K0a`–`K0f`), run BEFORE Commit 2 freeze, writing `out/selftest.json`.
- `programs/r1243_controls.py`: Subject positive & negative controls (`K1`–`K9`), specified in `programs/controls-plan.json`, run AFTER Commit 2 freeze on all 6 counts.

## 5. Post-Clean-Room Measurements, Audit, and Isolated Replay (Commit 3)

1. **Fetch & Custody:** `git clone --no-checkout` of `https://github.com/evand/square-packing` into `/Volumes/spud-ext3/tmp/review-1243/evand-repo/`, verify commit `d9f827b14804c6d5a673d00d898c116389ceb789`, extract only the 12 `.cert` files as data via `git show` into `/Volumes/spud-ext3/tmp/review-1243/certs/`, and verify all 12 SHA-256 digests against the issue.
2. **Clean-Room Exact Decisions & Controls (BEFORE opening any source `.py` file):**
   - Run `r1243_exact.py` on all 12 `.cert` files (6 primary KKT certificates + 6 regularized views).
   - Run `r1243_controls.py` (`K1`–`K9`) across all 6 counts.
3. **Maintained Repository Measurements (`K10`):**
   - Run `devtools.measure_identity` at each of `n = 155, 206, 271, 292, 306, 308` comparing the new primary certificate (and regularized view) against `main`'s house witness (`packing/witnesses/known-best/n-<n>.yaml`), regularized view if present, and any other retained packings at that count.
   - Run `devtools.contraction_margin` at each of the 6 counts on `main`'s house witness `--against` the new certificate (checking `within_margin` under Option D).
4. **Post-Clean-Room Source Audit & Isolated Replay:**
   - ONLY after clean-room decisions, controls, and identity/contraction measurements are complete: inspect commit `d9f827b1` metadata/author/trailers, `LICENSE`, accompanying `.json` summaries (`s<n>_1213.json`, `s<n>_1213_vs_prior.json`), and read `search/exact/verify_cert.py` and `search/exact/verify_cert2.py` line by line.
   - Replay `verify_cert.py` and `verify_cert2.py` offline in `env -i` isolation with `-I -B` on all 12 `.cert` files.
5. **Freeze Findings (Commit 3):** Commit all machine receipts in `out/`, `frozen/findings.txt`, and `frozen/findings-frozen-digests.txt` BEFORE writing the review prose in Commit 4.

## 6. Compute Budget

All 12 certificates have $n \le 308$ ($\le 47{,}278$ pairs each). Target total compute for the entire lane (clean-room decisions + controls + identity/contraction measurements + isolated source replays) is under 15 CPU-minutes, well below any multi-hour cap.
