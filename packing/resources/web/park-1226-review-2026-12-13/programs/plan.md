# Blind Stage 4 Review Plan: Issue #1226 (David Park, `s(30) > 5.8945` and Revision 2 `s(30) > 7369/1250 = 5.8952`)

**Lane:** `r1226` (bead `think-kk7y`).
**Frozen:** 2026-12-13 UTC, before opening any `.py`, `.c`, `.cpp`, `.log`, or `.csv` file in either submission archive.

## 1. Subjects and Pre-Freeze Reading

Two GitHub user-attachment archives were downloaded at HTTP 200 into an isolated directory outside this repository (`/Volumes/spud-ext3/tmp/park-1226-src/`), checked for safe zip paths and symlinks (none found), unpacked outside the repository, and hashed:

1. `Thirty-Squares-Public.zip` (528,621 bytes, SHA-256 `fd80ed4ba1dc24e2024cdb5dc07bf12cc14a929d41e58da1ab8584511ecb8d7b`, matching the issue body).
2. `Frontier-30-58952.zip` (235,112 bytes, SHA-256 `7864ad7a0a9b37a3ed670387b8bed65f879f3082610e670c2f1d9edbbdac6f38`, no digest stated in the issue comment).

Every member in `bound/SHA256SUMS`, `fast/SHA256SUMS`, and `Frontier-30-58952.zip`'s `SHA256SUMS` matched on extraction. Exact member lists and SHA-256 digests are recorded in `programs/source-files.json`.

**What was read before this plan freeze:**
- Issue #1226 body and comments (`programs/issue-1226.json`), `packing/campaign/result-requests.yaml` entry for #1226, and `packing/frontier/n-030.md`.
- Repository Stage 4 procedure (`packing/campaign/result-import.md`) and review template (`docs/project/reviews/review-2026-12-13-de-winter-1225-n38-lower.md`).
- Prose documentation and notices in both archives: `zip1/README.md`, `zip1/bound/README.md`, `zip1/fast/README.md`, `zip1/Projection-Note.md`, `zip1/public/Explainer.md`, `zip2/README.md`, `notices/*`, and the three mathematical PDF notes (`zip1/bound/Thirty-Squares-Note.pdf`, `zip1/fast/Thirty-Squares-Two-Results.pdf`, `zip2/Frontier-30-58952.pdf`).
- Top-level JSON structure (keys and sample first elements only) of `measure.json`, `angles.json`, `charges.json`, and `limit/obstruction.json`.

**What was NOT read before this plan freeze:**
- Zero executable source files (`.py`, `.cpp`), zero logs (`.log`), and zero CSV search histories (`audit.csv`) in either archive.
- Zero earlier reviews of #1226 (none exist on `main`).

## 2. Claims Under Review

1. **Primary Claim 1 (Revision 1, `zip1/bound/`):** $s(30) > 11789/2000 = 5.8945$ for unrestricted rotations of 30 unit squares with disjoint interiors, certified by `bound/measure.json` (477 rows) and `bound/angles.json` (3,423 intervals).
2. **Primary Claim 2 (Revision 2, `zip2/`):** $s(30) > 7369/1250 = 5.8952$ for unrestricted rotations of 30 unit squares, superseding Revision 1 by $7/10000$ and improving T-375 ($5.89339001$) by $180999/100000000$, certified by `measure.json` (481 rows) and `angles.json` (4,473 intervals).
3. **Supplementary Claim 1 (`zip1/fast/`, Theorem 1):** Restricted optimum $s_{\text{restricted}}(30) = 6$ when every tile is either axis-parallel ($0^\circ$) or tilted by at least $\arccos(5/7)$ from the nearest board axis (via axis-parallel $1\times 1$ squares and diamonds $|x|+|y| \le 0.7$, certified by `fast/charges.json`, 545 marks, 10 weight rounds).
4. **Supplementary Claim 2 (`zip1/fast/`, Theorem 2):** Single-measure barrier $B = 5 + 2\sqrt{2}/3$: on any board of side $> B$, any nonnegative measure giving mass $\ge 1$ to every closed unit square at $0^\circ$ and $45^\circ$ has total mass $\ge 30$ (via a 180-copy multiset of 132 straight + 48 diagonal unit squares with maximum interior depth 6).
5. **Supplementary Claim 3 (`zip1/Projection-Note.md`):** Invalid 30-square layout on side $5.79$ where all 435 pairs pass a corrected four-direction projection test and center-distance $> 1$, yet 61 pairs overlap.
6. **Supplementary Claim 4 (`zip2/limit/`):** Restricted reweighting obstruction at side $5.896$ (`limit/obstruction.json`: 623 orbits, 170 weighted legal poses) showing no nonnegative reweighting of total mass $\le 30$ with positive increase $\le 0.7396$ over the baseline weights can assign mass $\ge 1$ to all 170 test poses.

## 3. Clean-Room Verification Architecture (Frozen in Commit 2)

All clean-room programs will be written from the mathematical specifications in the PDFs and prose READMEs ONLY, BEFORE reading any `.py` or `.cpp` source file in either archive, and self-tested on synthetic data before running on the real submissions:

- `programs/r1226_premises.py`: Exact `fractions.Fraction` checker for `measure.json` and `angles.json`:
  - Checks side $L$, positive widths/heights/masses, strict containment $[0, L]^2$, exact total mass $M < 30$, exact 8-fold dihedral symmetry expansion and coalescing, and exact quadrant-discard distance justification.
  - Checks `angles.json` contiguity ($a_0 = 0$, $a_{i+1} = b_i$), final coverage $(1 + b_{\text{last}})^2 \ge 2$, monotonicity of $h(t) = (1 + 2t - t^2)/(2(1+t^2))$ on $[0, \sqrt{2}-1]$, exact midpoint unit vector, and exact angular half-width bound $\delta_{\max} \le (b-a)/(1+a^2)$.
- `programs/r1226_exact.py`: Exact `Fraction` Sutherland–Hodgman polygon clipper for arbitrary rational rectangles against both exact unit squares and exact common octagons $|u| + \varepsilon|v| \le 1/2$, $|v| + \varepsilon|u| \le 1/2$; plus a floating-point minimum-capture search whose candidate weak poses are evaluated exactly in `Fraction`.
- `programs/r1226_decide.c` + `programs/r1226_decide.py`: Clean-room independent whole-domain branch-and-bound decider:
  - Uses exact `__int128` arithmetic for every decision: outward-rounded rectangle containment test, inner-lattice-vertex verification against all 4 inward rectangle edges and all 8 exact `__int128` octagon half-planes, exact integer convex hull + shoelace area, exact floored integer density, exact integer `isqrt` floor for Brunn–Minkowski corner vectors $v_R$, and exact `__int128` evaluation of the PSD supporting-plane bound $2 S \min_i (H Z)_i - Z^T H Z$.
  - Floating-point is used strictly as an untrusted oracle to propose inner lattice vertices and trial vectors $z$; any floating-point error can only decrease the certified lower bound.
  - Runtime `__int128` overflow bounds checked explicitly before execution.
  - Runs across all 3,423 intervals of Revision 1 and all 4,473 intervals of Revision 2 using multi-process workers under a strict compute cap (expected ~10–30 CPU-minutes total; cap: abort any single run exceeding 2 CPU-hours and switch to bounded sample + cost accounting).
- `programs/r1226_supp.py`: Clean-room exact checkers for all four supplementary claims:
  - Theorem 1: rebuilds all 2,500 straight + 4,324 diamond cells directly from the PDF specification, verifies all 10 elimination/scoring rounds in exact integer arithmetic, verifies $D_4$ symmetry closure, and verifies explicit pairwise conflict against every low cell (not relying on the min-max shortcut alone).
  - Theorem 2: rebuilds the 180-copy multiset directly from page 4 of the PDF in exact $\mathbb{Q}(\sqrt{2})$ arithmetic, checks board containment, and computes exact maximum interior depth by exact vertical-slab sweep over all edge-line crossings.
  - Projection-Note example: builds the 30-square layout in exact `Fraction` arithmetic, checks containment in $[0, 5.79]^2$, verifies all 435 pairs against the corrected 4-direction test and squared center distance $> 1$, and counts exact overlapping pairs.
  - Zip 2 `limit/obstruction.json`: verifies exact baseline match against `zip2/measure.json`, exact endpoint shift $\in [0, 0.0008]$, exact containment of all 170 test poses in $[0, 5.896]^2$, exact rational polygon-clipping capture fraction $a_i$ for every orbit, and the exact linear upper bound $< 1$.
- `programs/r1226_selftest.py`: Synthetic self-tests (K0a–K0h) executed before Commit 2 (Checker Freeze) on synthetic inputs only.
- `programs/r1226_controls.py`: Subject positive and negative controls (K1–K8) defined in `programs/controls-plan.json`, executed after Commit 2.

## 4. Post-Clean-Room Source Audit and Isolated Replay (Step 5)

ONLY after the clean-room checkers and controls complete on the real submissions:
1. Read all `.py` and `.cpp` source files in both archives line-by-line, checking for soundness bugs, overflow hazards, rounding direction errors, off-by-one boundaries, hidden inputs, or network/filesystem side effects.
2. Compare `reference/gram.cpp` against de Winter's archived `gram.cpp` SHA-256 (`97ba749fb59c0fb967244c6969c7e30fd1746d409a193ce1b8231aff1d37022a`) and inspect `reference/batch.cpp`.
3. Run isolated, offline (`env -i`), bounded source replays in fresh copies outside the source tree:
   - Zip 1 `bound/controls.py`, `bound/verify.py`, `fast/run_all.py`, `projection_test.py`.
   - Zip 2 `controls.py`, `verify.py`, `audit.py --inputs`, `limit/check_limit.py`, `limit/reverse.py`, and (if within compute cap) `audit.py`.
4. Freeze all machine receipts and `frozen/findings.txt` in Commit 3 (`frozen/findings-frozen-digests.txt`) BEFORE writing the final review prose, verdict, and rung discussion in Commit 4.

## 5. Compute Budget

Owner compute cap: never run a multi-hundred-CPU-hour replay. Target total compute for the entire lane (clean-room full verifications + controls + isolated source replays) is well under 2 CPU-hours. If any full run projects > 2 CPU-hours (5+ CPU-hours hard stop), abort cleanly, record exact rate and projected cost, and run exact premises + controls + bounded sample.
