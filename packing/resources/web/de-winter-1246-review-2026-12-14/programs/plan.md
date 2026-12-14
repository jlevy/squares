# Blind Stage 4 Mathematical Review Plan — Issue #1246 (Lane `r1246`)

**Date:** 2026-12-14 UTC
**Baseline:** `main` at `30d54c2f91` (which includes `T-392` through `T-397` merged in PR #1244).
**Subject:** GitHub issue [#1246](https://github.com/jlevy/squares/issues/1246) ("Strict lower bounds for 220 counts below 325", filed 2026-12-14T07:45:17Z by `JoostdeWinter`).
**Reviewer:** Gemini, `tbd-strong-max`, maximum reasoning (strictly blind Stage 4 review lane `r1246`; distinct system family from the issue's stated producer tool, GPT 6.3 Astra).

## 1. Information Read Before Plan Freeze

Before freezing this plan, this lane read ONLY:
- Issue #1246 JSON (body and comment #1 from `jlevy`) fetched via `gh issue view 1246`;
- `packing/campaign/result-import.md` (Stage 4 procedure) and `epistemics.md` (`V`, `C`, `S` ladders and independence policy);
- Recent Stage 4 lower-bound reviews on `main` (`review-2026-12-13-de-winter-1224-eight-lower.md`, `review-2026-12-13-karakus-1228-half-integer.md`, `review-2026-12-13-park-1226-n30-lower.md`, `review-2026-12-13-de-winter-1222-derived-lower.md`) and `T-392`..`T-397` summaries in `packing/frontier/results.yaml`.

This lane has **NOT** downloaded, cloned, listed, or inspected `SquarePacking-LowerBounds.zip`, `JoostdeWinter/square-packing`, `SquarePacking.pdf`, `results.csv`, or any `.py`/`.cpp`/`.c` file of the submission.

## 2. Claims to Verify

From the issue body alone:
1. Strict lower bounds $s(n) > L$ for 220 open counts $n < 325$, with every endpoint $L$ an exact terminating decimal.
2. Largest gain at $n = 126$, from `11.313323851` to `11.472815` (note: check both against the author's baseline and against current `main` `30d54c2f91`, which already holds `T-392`–`T-396`).
3. Two verification modes stated by the author:
   - `python3 verify.py` (quick consistency/metadata check, few seconds);
   - `python3 verify.py --replay standalone --workers 2` (~30–50 CPU-min, proving an improvement at every count);
   - `python3 verify.py --replay best --whole` (~127 CPU-min, checking all strongest endpoints in `results.csv`).
4. Lineage and credit claims: builds on Hiroaki Hosono, Hakan Karakuş (#1228), Joost de Winter (#1222, #1224), and David Park (field for $n = 30$), with searches and proofs made with GPT 6.3 Astra.

## 3. Clean-Room Verification Architecture (Frozen Before Reading Author Code)

In Commit 2 (`checkers`), still before downloading or opening the archive, we will build and self-test:
1. `r1246_exact.py`: Clean-room exact `fractions.Fraction` mathematical verification library covering:
   - Strict parsing of terminating decimals and rational strings;
   - Symmetric rectangle-measure premises ($0 \le x_0 < x_1 \le F$, $0 \le y_0 < y_1 \le F$, $m > 0$, exact total mass $M < n$, exact $D_4$ expansion with multiplicity and invariance check);
   - Exact Sutherland–Hodgman polygon clipping in `Fraction` for rotated unit squares ($t = \tan(\theta/2) \in [0, \sqrt{2}-1]$), inscribed square cores ($B = 1 - 2z$), and common octagons ($\lvert u\rvert + \varepsilon \lvert v\rvert \le 1/2$, $\lvert v\rvert + \varepsilon \lvert u\rvert \le 1/2$);
   - Exact derivation rules: deletion monotonicity ($m \le n$), $t$-layer integer borders ($k = \lfloor \sqrt{n} \rfloor$, $m \le n + (k+t)^2 - k^2$, strictness preserved by compactness/attainment), and $q$-fold tiling ($s(q^2 n) \le q\,s(n)$);
   - Exact periodic corner-and-wall density premise checker (symmetry, reversal invariance, strip mass, saving $\sigma$, row sums $E_i \ge 0$, wall envelope) in case periodic constructions appear.
2. `r1246_decide_core.c` and `r1246_decide_core.py`: Clean-room exact-`__int128` C whole-board branch-and-bound decider for general $D_4$-symmetric rectangle measures on $[0, L]^2$, using exact `__int128` edge-line intersections on common octagons and exact `__int128` 2D Brunn–Minkowski triangle Gram + PSD supporting-plane certification (zero floating-point polygon clipping; explicit bit-width overflow assertions).
3. `r1246_frontier.py`: Clean-room exact comparison engine reading `packing/frontier/n-*.md` at `main` (`30d54c2f91`) to compare every claimed bound against verified lower, reported lower, and verified upper bounds in exact rationals / exact quadratic surds / rigorous intervals, identifying exact overlaps with `T-392`–`T-396`.
4. `r1246_selftest.py`: Synthetic self-test suite (`K0a`–`K0i`) run on synthetic measures and derivations before touching the submission.

## 4. Execution & Audit Sequence (Commit 3)

1. Pin the commit of `JoostdeWinter/square-packing` containing `attachments/SquarePacking-LowerBounds.zip` via `git ls-remote` / shallow metadata fetch, download the archive to `/Volumes/spud-ext3/tmp/review-1246/`, verify zip safety (no `..`, no absolute paths, no symlinks) and SHA-256, and record full member manifest (`programs/source-files.json`).
2. Read ONLY prose (`README`, `SquarePacking.pdf` metadata/text, `results.csv`, data-file schemas) first—NOT `.py`/`.cpp`/`.c` files. Write a thin, disclosed data-format adapter (if needed) connecting the archive's certificate files to our frozen clean-room checkers.
3. Run clean-room exact premise checks on ALL certificates and ALL 220 claims (every standalone measure, every derived/border/deletion/periodic/slit step).
4. Run clean-room exact `Fraction` pose probes + clean-room whole-board C decider (`r1246_decide_core.c`) on a stratified sample of standalone measure certificates (including `n = 126`, smallest and largest standalone counts, tightest margins, and edge cases such as $n = 30$ if present).
5. Run pre-registered negative/tamper controls (`K1`–`K7`) against both our clean-room checkers and (after auditing it) the author's verifier.
6. Run `r1246_frontier.py` on all 220 rows of `results.csv` against `main` (`30d54c2f91`), explicitly classifying strict improvements over verified and reported lanes, ties, and counts already met or surpassed by `T-392`–`T-396` or earlier entries.
7. Audit every `.py`, `.cpp`, `.c`, and `.h` file in the archive line by line for mathematical soundness, directed rounding, integer overflow, coverage completeness, assertions, and absence of network/destructive calls.
8. Run isolated offline (`env -i`, `-EB`, fresh copy in `/Volumes/spud-ext3/tmp/review-1246/run-replay/`) full author-packaged replays:
   - `verify.py` (quick check);
   - `verify.py --replay best --whole --workers 6` (full ~127 CPU-min replay, ~25–30 min wall on 6 of 10 cores to leave headroom for sibling lanes);
   - `verify.py --replay standalone --workers 6` if distinct from `--replay best --whole` (check whether `--replay best --whole` already subsumes standalone or if both are needed).
9. Freeze all receipts, logs, timing measurements, and graded findings in Commit 3 (`findings`).

## 5. Decision Criteria

- **Blocking defect:** any invalid mathematical step, unclosed pose-space gap, unsound rounding or integer overflow in a load-bearing checker, a certificate with an exact unit square capturing $< 1$, total mass $\ge n$, invalid derivation premise/index, or failure of a negative control (a tampered certificate accepted).
- **Major defect:** missing certificate or unreplayable claim among the 220 stated bounds, discrepancy between `results.csv` and verified certificates, or unverified hidden premise.
- **Minor / Note:** custody/pinning issues (branch link vs commit pin), licence omissions, AI-disclosure inconsistencies, overlap with already-merged `T-392`–`T-396`, or non-load-bearing documentation mismatches.
- **Confirmation assessment:** distinguish explicitly between (a) full reproduction with the producer's code (`same-implementation`), (b) clean-room exact premise + derivation verification across all 220 counts, and (c) clean-room whole-board independent re-implementation on the stratified sample (or all standalone counts if feasible within compute budget).

## 6. Compute Budget

- Host: 10-core Apple Silicon macOS (`arm64`), project CPython 3.14.7.
- Worker cap: 6 workers (leaving 4 cores free for sibling subagents).
- Budget: ~2.1 CPU-h for full `--replay best --whole` (~25 min wall on 6 cores) plus ~0.5–1.5 CPU-h for clean-room stratified whole-board checks, premises, probes, and negative controls. Total target: ~3–4 CPU-h (~40–50 min wall).
