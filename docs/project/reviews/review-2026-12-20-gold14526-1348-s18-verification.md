# Gold14526’s Verification of $s(18) = (7 + \sqrt{7})/2$ (#1348): Stage 4 Mathematical Review

**Date:** 2026-12-20 UTC. **Subject:** issue
[#1348](https://github.com/jlevy/squares/issues/1348) (“Verifying s(18) = (7 + √7)/2
with a full replay, a coverage audit and a separate 185-orbit check”, filed
2026-12-20T02:18:52Z by Gold14526, requesting registration as a verification of Mira
Cult’s exact optimality theorem [#1050](https://github.com/jlevy/squares/issues/1050),
`T-383`, without claiming priority for the proof or for Pertti Hämäläinen’s 1980
construction).

The submission combines two custody-pinned inputs:

- Attachment `s18-exact.zip` (25 extracted files, 103,386 bytes, SHA-256
  `e4716a535abce48c74c082392fa5a63b9951b761df92a58d3134d9fcd8bdb863`; 24/24 internal
  `SHA256SUMS` verified).
  It contains no upstream Mira Cult source or certificate files; it supplies a rational
  domain-coverage checker (`replay/check_domains.py`), replay instructions and receipts
  (`replay/REPLAY.md`, `replay/verdict-digests.txt`, `replay/domains.log`,
  `replay/verification.log`), an exact $\mathbb{Z}[\sqrt{7}]$ vertical-sweep verifier
  for Hämäläinen’s eight-tilt packing (`alternate/upper/upper18.py`), and a separate
  C++17 integer-enclosure refuter and dual exact mark-cover suite
  (`alternate/decide.cpp`, `alternate/guard.h`, `alternate/verify.py`,
  `alternate/controls.py`, `alternate/marks/{18.json,geometric.py,verify_rack.py}`).
- Upstream `Mira-Cult/math`, subfolder `notes/geometry/unit-square-packing-18/`, pinned
  at commit `78bec6aacebf304d942a9225e16c2f18165778ff` (51 files at the pin;
  `replay/SHA256SUMS` SHA-256
  `13cd2c9363f0fc9647e66576dcc0cb8624d7de4efa75642e1a6090893f519fc3`, 45/45 replay files
  verified before and after execution).

**Reviewed at:** standing `main` commit `e5aac2b8498727f16a8c9dac95c5241c42b8f43a` and
the two pins above.

**Reviewer:** Gemini, blind Stage 4 mathematical review lane.
The original `#1050` certificate discloses GPT-6.2 Astra under Mira Cult’s direction,
`#1348` discloses ChatGPT/Codex assistance under Gold14526’s direction, and the earlier
Stage 4 review of 20 November 2026
(`docs/project/reviews/review-2026-11-20-mira-1050-n18.md`) was written by Claude; this
reviewer is of a distinct AI system family from all three.
This review is strictly read-only on `/Users/levy/wrk/github/squares` and retains
custody digests and independent receipts outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Verdict and Summary

**Verdict: accepted (`V3/C3` on `T-383`, closing open case `n = 18`).** No mathematical,
algorithmic, rounding, symmetry, or overflow defect was found in any checker, proof
step, or replay certificate.

- **Full 428-terminal upstream replay passed with 10/10 cross-platform digest parity.**
  Running the unmodified `verify_exact_18.py --workers 6` from a fresh checkout of
  `Mira-Cult/math` at `78bec6aa` on Apple M1 Pro (`arm64`, Apple clang 21.0.0, CPython
  3.14.7) verified the six-tilt $\mathbb{Q}(\sqrt{7})$ witness and all 187 symmetry
  orbits across 428 terminals (`324 empty`, `46 chord`, `58 two-face`) in **327.134 s
  wall** (**1,184.41 s CPU**, 0.3290 CPU-hours).
  All 45 upstream file digests matched before and after the run.
  All **10/10 ordered verdict SHA-256 digests** matched both Gold14526’s Linux/GCC 14.2
  replay (`916.080 s` wall) and the 2026-11-20 Claude Linux/GCC 13.3 replay (`2,860 s`
  wall).
- **Independent domain-coverage audit of all 428 terminals passed.**
  `replay/check_domains.py` verified in **0.21 s** (output byte-identical to archived
  `replay/domains.log`) that the 428 closed terminal boxes across all 187 orbits (3 of
  size 2, 37 of size 4, 147 of size 8; 1,330 selections total) cover $[0, 1]^{54}$
  modulo each orbit’s $D_4$ stabilizer via exact `Fraction` interval-sweep recursion,
  without trusting upstream cut trees or mirror-pair bookkeeping.
  It rejected all 6 built-in incomplete covers and 2 reviewer-crafted mutants (`R-M1a`
  manifest tamper; `R-M1b` a 1-unit gap of $1/4822876$ on Case 53 slab 1 with a
  re-signed manifest).
- **Independent $\mathbb{Z}[\sqrt{7}]$ upper-bound check passed.**
  `alternate/upper/upper18.py` verified Hämäläinen’s 1980 eight-tilt packing at
  $s(18) \le (7 + \sqrt{7})/2$ in **0.02 s** (byte-identical to `upper18.log`) across 29
  vertical strips and 269 common-strip pair checks, rejecting 3 built-in damaged
  witnesses and 2 reviewer-crafted mutants (`R-M4a`, `R-M4b`). Our clean-room exact
  $\mathbb{Q}(\sqrt{7})$ SAT checker independently confirmed both Hämäläinen’s
  eight-tilt packing (26 touching pairs, 28 vertex-wall contacts) and Mira Cult’s
  `six-tilt18.json` (24 touching pairs, 24 vertex-wall contacts).
- **Independent UBSan alternate-chart exclusion of 185/187 orbits passed.**
  `alternate/verify.py -j 6 --sanitize` compiled `decide.cpp` + `guard.h` with
  `-fsanitize=signed-integer-overflow -fno-sanitize-recover=all` and closed 185 of 187
  orbits (`1,320` of `1,330` selections, 99.25%) in **94.12 s wall** (**357.16 s CPU**)
  with zero sanitizer trips across **464 terminals** (`378 empty`, `82 two-face`,
  `4 chord`; `794` visits, `51` angular refinements, accounting identity
  $\text{visits} = 2 \cdot \text{leaves} - 1 + \text{refinements}$ satisfied on all 185
  rows). An uninstrumented parity run finished in **68.56 s wall** (**259.36 s CPU**).
  All **185/185 per-orbit count tuples** matched identically across Gold14526’s
  Linux/GCC 14.2 UBSan log, local macOS/Apple clang 21.0.0 UBSan, and local
  uninstrumented runs.
  All 5 built-in negative controls (`alternate/controls.py`, 2.83 s, byte-identical) and
  3 additional reviewer-crafted UBSan/cover mutants (`R-M2`, `R-M3`, `R-M5`) passed.
- **Unclaimed masks accurately mapped.** The two orbits intentionally left unclaimed in
  Gold14526’s alternate 21-mark chart (`1f7bdf`, size 2; `1febdf`, size 8) correspond
  combinatorially to Mira Cult’s Case 53 (the orbit holding both optimal packings,
  confirmed by our clean-room classifier) and Case 55, whereas Gold14526’s alternate
  kernel independently decides all 181 empty orbits and all four remaining guard orbits
  (`1fbddf` for Case 82, `1fbfcf` for Case 92, `1ff9df` for Case 115, `1ffbcf` for Case
  137). Because the two 21-mark sets differ in coordinates, cases cannot be substituted
  between charts; the complete optimality proof rests on Mira Cult’s audited
  428-terminal chart, while Gold14526’s alternate check independently confirms 185/187
  orbits and all guard mechanisms on a fresh chart.

## Custody and Licence Audit

All downloads, clones, logs, and receipts were staged under
`/Volumes/spud-ext3/squares-tmp/review-1348-s18/` with zero writes to
`/Users/levy/wrk/github/squares`. Complete per-file SHA-256 inventories live in
`custody.json`.

| Artifact | Pin / URL | Verified SHA-256 | Files checked | Licence status |
| --- | --- | --- | ---: | --- |
| `s18-exact.zip` | GitHub issue `#1348` attachment `36602553` | `e4716a535abce48c74c082392fa5a63b9951b761df92a58d3134d9fcd8bdb863` | 25 extracted (24/24 `SHA256SUMS` OK) | Unlicensed (no `LICENSE` file or SPDX notice in archive or issue) |
| `Mira-Cult/math` `notes/geometry/unit-square-packing-18/` | Commit `78bec6aacebf304d942a9225e16c2f18165778ff` | `replay/SHA256SUMS`: `13cd2c9363f0fc9647e66576dcc0cb8624d7de4efa75642e1a6090893f519fc3` | 51 total (45/45 `replay/SHA256SUMS` OK before and after run) | No `LICENSE` at `78bec6aa`; at HEAD `85b63806`, root `LICENSE.md` covers `.lean` (MIT) and prose/figures (CC BY 4.0) but explicitly excludes other software and machine tables without a specific licence; none exists in `unit-square-packing-18/` |

**Licence finding (F-N1).** `Mira-Cult/math` added a repository-root `LICENSE.md` after
`78bec6aa` (observed at HEAD `85b63806bb4c38a7615f8bb7b33cc95835236d92`), granting MIT
to original Lean files and CC BY 4.0 to original writing and figures, but explicitly
stating that *“Files outside these categories, such as other software and machine
tables, are not covered unless they have a specific license.”* No file-level or
folder-level licence exists under `notes/geometry/unit-square-packing-18/`. Likewise
`s18-exact.zip` has no `LICENSE` file.
Under OR-18, zero third-party source bytes from either source are committed in Git; only
custody digests, independent replay receipts, and this review are retained.

## Line-by-Line Mathematical and Source Audit

Every Python and C++ source file in `s18-exact/` was read line by line and cross-checked
against the pinned upstream scripts (`verify_exact_18.py`,
`verify_six_endpoint_classes.py`, `verify_full_endpoint_mask.py`,
`verify_second_endpoint_mask.py`, `verify_fork_mask.py`, `verify_residual_masks.py`,
`split_variant.py`, `angle_split_variant.py`, `six_tilt18.py`).

### 1. Domain Coverage Checker (`replay/check_domains.py`)

- **Manifest and rack verification.** Enforces exact SHA-256 of upstream `SHA256SUMS`
  and all 45 listed files, verifies `cap == 4822876/10^6`, reconstructs the 21 marks
  from `stabs18-endpoint-window.json`, builds the 8 permutations of $D_4$ via
  $R(x, y) = (y, 1 - x)$ and $H(x, y) = (x, 1 - y)$, and verifies the 1,330 triples
  partition into 187 orbits matching `n18-482-base.json` (3 of size 2, 37 of size 4, 147
  of size 8). Independently confirmed by our clean-room Burnside calculation ($187$).
- **Cut decoding fidelity.** Verified directly against upstream `split_variant.py` (line
  11\) and `angle_split_variant.py` (line 6): codes `0..5` decode to $x \le v/M$,
  $x \ge v/M$, $y \le v/M$, $y \ge v/M$, $t \le v/B$ (bins $0 \ldots v-1$), and
  $t \ge v/B$ (bins $v \ldots B-1$), where $M = 4822876$ and
  $t = \tan(\theta/2) \in [0, 1]$. For the 10 cases overridden in
  `verify_six_endpoint_classes.py` line 18, both the JSON file and the override carry
  the empty cut list `[]`, so the covered domain is identical.
  Case 53’s slab prefix `[5,3,low, 15,1,low, 5,0,side-low, 15,2,side-low, 5,2,high]`
  matches `verify_full_endpoint_mask.py` line 33 (with `low = 0` and `high = side`
  vacuous on $[0, 1]$), Case 55’s prefix `[9,1,low, 9,0,high]` matches
  `verify_second_endpoint_mask.py` line 12, and Cases 82, 92, 115 concatenate
  `inherited + path` matching `verify_residual_masks.py` line 27.
- **Exact $D_4$ box images.** In `symmetries`, each element applies $H$ (if reflected)
  followed by $R^k$. In `image(box, action)`, coordinate axes transform by
  $(x, y) \mapsto (x, 1-y)$ when reflected and then $k$ steps of
  $(x, y) \mapsto (y, 1-x)$, matching $R^k \circ H^r$ exactly.
  Modulo $\pi/2$, $R$ fixes $\theta$ (hence $t$), while $H$ sends $\theta$ to
  $\pi/2 - \theta$ and therefore sends $t$ to $(1 - t)/(1 + t)$, a strictly decreasing
  rational involution mapping closed $[a, b]$ to $[(1 - b)/(1 + b), (1 - a)/(1 + a)]$.
- **Soundness of `covers(boxes)`.** Recursively sweeps distinct exact `Fraction`
  endpoints (including $0$ and $1$) along a chosen coordinate.
  On each consecutive slab $[u, v]$ ($u < v$), only boxes with $a \le u$ and $v \le b$
  are retained; empty boxes ($a > b$) are never active.
  Because all boxes are closed, a projected cover on $[u, v]$ covers
  $[u, v] \times [0, 1]^{k-1}$ including both boundary hyperplanes $x_d = u$ and
  $x_d = v$. No open-vs-closed gap or rounding error is possible.

### 2. Exact Upper-Bound Checker (`alternate/upper/upper18.py`)

- Works in exact arbitrary-precision integer pairs $(a, b)$ representing $a + b\sqrt{7}$
  scaled by $16$, with $U = 16$ and container side $L = 56 + 8\sqrt{7}$, giving
  $L/16 = (7 + \sqrt{7})/2$.
- Sign testing of $a + b\sqrt{7}$ for opposite-signed nonzero integers uses exact
  comparison $a^2 > 7b^2$ (equality impossible by irrationality of $\sqrt{7}$).
- Verifies all 72 vertices lie in $[0, L]^2$, all 72 edge vectors satisfy
  $dx^2 + dy^2 = 256$, and consecutive edges form positive quarter turns.
- Vertical strip sweep sorts all distinct vertex abscissas $x_0 < \cdots < x_{29}$,
  checks that each tile meets each open strip $(l, r)$ in either 0 or 2 spanning edges,
  and checks exact linear interpolation at both endpoints $l$ and $r$ with strictly
  positive denominators $X - x > 0$. By affinity of edge heights on $[l, r]$, ordering
  at both endpoints implies disjoint interiors throughout $(l, r)$, allowing shared
  boundary edges and vertices.

### 3. Alternate 21-Mark Cover Suite (`alternate/marks/{geometric.py,verify_rack.py}`)

Both checkers prove independently, in exact rational arithmetic with zero floating-point
operations, that every unit square inside $[0, 4.822876]^2$ contains one of the 21 marks
in `18.json` even after concentric contraction to side $1 - 0.019 = 0.981$ (half-side
$\rho = 0.4905$).

- **`geometric.py`:** Triangulates the 12-gon convex hull of the 21 marks into 28
  positively oriented triangles, verifies every squared edge length is at most $4\rho^2$
  (forcing the three vertex-centered rotated squares of half-side $\rho$ to cover each
  triangle by the sign-flip convex-hull argument), verifies interior edge cancellation
  and hull convexity, and reduces $\partial W$ coverage to three exact inequalities
  along the top edge. We algebraically verified the degree-4 polynomial identity for
  $P(t)$ on the outer gap at 11 rational points (exact match) and confirmed the
  left-vs-right outer gap dominance $(C^2 - S^2)(d - a) \ge 0$ for $C \ge S$, $d > a$.
- **`verify_rack.py`:** Independently proves the same lemma by recursive bisection on
  $t = \tan(\theta/2) \in [0, 5/12] \supset [0, \sqrt{2}-1]$, contracting by
  $1/(1 + 5/N)$ on width-$5/N$ intervals (valid since
  $\mathrm{d}(2\arctan t)/\mathrm{d}t
  \le 2$), bounding centres via endpoint minimum of the concave half-width
  $(\cos\theta + \sin\theta)/2$, and sweeping exact integer rotated slabs with outward
  floor/ceiling rounding (`// C`, `+ C - 1 // C`) and $S > 0$ strictly at every
  midpoint.

### 4. Alternate Integer-Enclosure Kernel and Guards (`alternate/decide.cpp`, `alternate/guard.h`)

- **Scale and overflow safety.** Coordinates live in $[0, L]^2$ with
  $D = 2 \times 10^9$, $L = 9,645,752,000$, $\rho = 981,000,000$, and $B \le 2048$.
  `static_assert` verifies $2645752^2 > 7 \times 10^{12}$ so $U > (7 + \sqrt{7})/2$
  exactly. All intermediate cross-products and slack ratios use `__int128_t`. Every
  division in `decide.cpp` (`cross_box`, `wall`, `own`, `half`, `assign`) operates on
  strictly nonnegative numerators and positive denominators, rounding outward (floor on
  lower bounds, enclosing 4-corner integer box on polygon edge crossings).
- **Own-mark, occupied-mark, and nearest-mark constraints.**
  - Own mark: requires at least one bin endpoint per signed axis to satisfy
    $a \cdot (m - p) \le \rho$, sound because moving axes are nonnegative combinations
    of bin endpoints with weight sum at least $1$.
  - Occupied mark $z \ne i$: tile $z$ contains an open Euclidean disk of radius
    $\delta = 1/2 - \rho = 0.0095$ around mark $z$. Any tile $i$ with
    $\lVert p - z \rVert_\theta < 1/2 + 0.7\delta$ meets the open disk of radius
    $0.7\sqrt{2}\delta < \delta$, causing overlap.
    Rounding $(1/2 + 0.7\delta)\cos(\Delta/2)$ down via exact integer binary search
    (`own[j][k]`, 10-digit cosine lower bound) is sound.
  - Nearest mark: `a.n - b.n` compares each signed axis against all four signed axes at
    the same bin endpoint (identical denominators), preserving ties.
- **Pairwise moving-axis separation (`Bounds`, `reduce`, `keep`).** Covers both distinct
  bins ($I \ne J$, where partner support is linear across bin $I$ and bounded below by
  endpoint minimum `half[J][k]`) and identical bins ($I = J$, where total support is at
  least $1$, yielding $2\cos(\Delta/2)/2$ via `b.all[k] - own[j][i]`). In `keep`, every
  surviving vertex is kept and every crossing edge takes the farthest crossing parameter
  $aa/(aa + bb)$ in `__int128_t`, enclosing it in its 4-corner lattice box before taking
  the convex hull.
- **Extra symmetry cut on `1fbddf` (`decide.cpp` line 395).** For mask `0x1fbddf`, the
  omitted marks are indices $\{5, 9, 14\}$ at $(611500, 1388500)$, $(1000000, 712500)$,
  and $(1287500, 1000000)$ (scale $2 \times 10^6$). Reflection across the anti-diagonal
  $x + y = U$, namely $(x, y) \mapsto (U - y, U - x)$, maps $\{5, 9, 14\}$ onto itself
  and fixes mark 10 at $(1000000, 1000000)$, so assuming $x_{10} + y_{10} \ge U$ is an
  exact symmetry reduction.
- **Endpoint guards (`guard.h`).** Works in integer intervals scaled by $M = 10^7$
  ($D/M = 200$). Every division that can take negative numerators (`*`, `ratio`,
  `halfR`) widens by $\pm 1$ on both ends (`lo/M - 1, hi/M + 1`), guaranteeing strict
  outward enclosure despite C++ truncation toward zero.
  We verified from first principles:
  1. Componentwise endpoint interval enclosure of $(\cos\theta, \sin\theta)$ is valid on
     every bin (monotone on $[0, \pi/4]$, rotated to $[-\pi/4, 0]$ on $[\pi/4, \pi/2]$,
     and `narrow` excludes any bin with $c < 0.71$, rejecting any diagonal-straddling
     bin).
  2. Orientation parity `if (__builtin_parity(j)) f.u.y = -f.u.y` matches the
     near-horizontal axis sign under all 8 signed coordinate permutations
     $j \in \{0, \ldots, 7\}$.
  3. Because the open vertical chord of a narrow tile at
     $\xi \in (x - (c-\lvert s\rvert)/2,
     x + (c-\lvert s\rvert)/2)$ strictly contains $( \xi, y )$, strict centre ordering
     $y_i < y_{\text{id}}$ strictly orders the disjoint open chords below the terminal
     tile.
  4. All slope bounds (`pay`, `strong`, `weak`, `bonus`) for both $s > 0$ and $s < 0$
     round in the sound direction and stay below $2 \times 10^{15} \ll 2^{63}-1$.
  5. In `face`, $s = \operatorname{cross}(v, u) = u \cdot Jv$ gives $u = cv + sJv$ and
     $v = cu - sJu$; both separating-axis branches (`u` or `v`) match lines 158–159
     sign-for-sign, forcing $u \cdot (Q - P) \ge 2$ or $v \cdot (Q - P) \ge 2$.
  6. In `traverse`, both direct strip inclusion and the determinant criterion
     $2\min(\lvert\det(w, a)\rvert, \lvert\det(w, b)\rvert) + \lvert\det(u, w)\rvert
     < u \cdot w$ force a full open chord of length at least $1$ in each of two middle
     tiles, yielding $\lvert Q - P \rvert \ge 2$.
  7. In both guards, $2 \le (L - 3)a + (L - 4)b \le \sqrt{(L - 3)_+^2 + (L - 4)_+^2}$
     forces $2L^2 - 14L + 21 \ge 0$ for $L > 4$ (and is impossible for $L \le 4$),
     proving $L \ge (7 + \sqrt{7})/2$.

## Full Local Replay Results

All runs executed offline on Apple M1 Pro (macOS Darwin 25.5.0 `arm64`, 10 cores, Apple
clang 21.0.0, CPython 3.14.7). Full logs and machine receipts are in
`replay_receipts.json`.

| Check | Command | Wall (s) | CPU (s) | Outcome and Parity |
| --- | --- | ---: | ---: | --- |
| Domain coverage audit | `python3 -B replay/check_domains.py upstream-replay` | 0.21 | 0.20 | PASS 187/187 orbits, 428/428 terminals (`324 empty / 46 chord / 58 faces`), 6/6 built-in controls rejected; **byte-identical** to `replay/domains.log` |
| Eight-tilt upper witness | `python3 -B alternate/upper/upper18.py` | 0.02 | 0.01 | PASS 18 squares, 72 vertices, 29 strips, 269 checks, 3/3 damaged controls rejected; **byte-identical** to `alternate/upper/upper18.log` |
| Alternate built-in controls | `python3 -B alternate/controls.py` | 2.83 | 2.14 | PASS 5/5 controls rejected under UBSan; **byte-identical** to `alternate/controls.log` |
| Alternate 185-orbit UBSan | `python3 -B alternate/verify.py -j 6 --sanitize` | 94.12 | 357.16 | PASS 185/187 orbits (`378 empty / 82 two-face / 4 chord`, 464 leaves, 794 visits, 51 refinements), 0 UBSan trips; **185/185 exact match** to Gold14526 Linux/GCC log |
| Alternate 185-orbit plain | `python3 -B alternate/verify.py -j 6` | 68.56 | 259.36 | PASS 185/187 orbits; **185/185 exact match** to UBSan run |
| Full upstream replay | `python3 -S verify_exact_18.py --workers 6` | 327.134 | 1,184.41 | PASS six-tilt witness + 187 orbits / 428 terminals (`324 empty / 46 chord / 58 faces`); 45/45 pre/post hashes OK; **10/10 ordered verdict digests match** Gold14526 and Claude 2026-11-20 |

### Upstream Phase Breakdown and Ordered Verdict Digests

| Upstream script | Scope | Terminals | Local wall (s) | Ordered verdict SHA-256 (matches Gold14526 and Claude 2026-11-20) |
| --- | --- | ---: | ---: | --- |
| `six_tilt18.py` | Six-tilt $\mathbb{Q}(\sqrt{7})$ witness | — | < 1 | `PASS sqrt(7) witness: 18 tiles, 6 tilted, 72 walls, 153 genuine pairs.` |
| `verify_six_endpoint_classes.py` | 181 refuted orbits (4 batches) | 235 | 62.677 | `12e4dee3…`, `86e0b7ea…`, `6cfee18b…`, `e00a3441…` |
| `verify_full_endpoint_mask.py` | Case 53 (`43 empty / 42 chord / 29 faces`) | 114 | 86.360 | `c311c388630d7fd370a5728a471bcf110a3b21ac25c5530ae0fc405385bcdcbb` |
| `verify_second_endpoint_mask.py` | Case 55 (`8 empty / 4 chord / 3 faces`) | 15 | 36.860 | `e587ae8a2011431f18aae77b42c562e8fd322a5c4ae42246a1b6e127228c9a34` |
| `verify_fork_mask.py` | Case 137 (`6 faces`) | 6 | 34.983 | `a79288e709fd82664ea44d7a134e4e3e1e3b527ee92eb3467706bd4dc393c49d` |
| `verify_residual_masks.py 92` | Case 92 (`10 empty / 9 faces`) | 19 | 43.308 | `8fd18406d11ed3fa626056090572311eaf786e7d8083a9a00329b66255219df8` |
| `verify_residual_masks.py 82` | Case 82 (`14 empty / 6 faces`) | 20 | 32.781 | `c364e49a89d28afc97a06c7602b18788957ff1b6d1784b3e00cad3ff763aa5cb` |
| `verify_residual_masks.py 115` | Case 115 (`14 empty / 5 faces`) | 19 | 29.449 | `8fdb3c47841893079f872c620fd8151b847411ed73161f579861c820e79918f2` |

### Correspondence of Mira Cult’s Six Guard Orbits and Gold14526’s Alternate Chart

All 21 mark indices agree combinatorially between Mira Cult’s rack and Gold14526’s
alternate rack (maximum coordinate shift $< 0.01$ of box side).
Under Gold14526’s largest-mask canonicalization, Mira Cult’s six kept orbits map
one-to-one as follows:

| Mira Cult case | Mira mask | Gold14526 canonical mask | Orbit size | Status in `alternate/verify.py` |
| ---: | --- | --- | ---: | --- |
| 53 | `0x1efbef` | `1f7bdf` | 2 | Unclaimed (holds both six-tilt and eight-tilt optimal packings) |
| 55 | `0x1efbfe` | `1febdf` | 8 | Unclaimed |
| 82 | `0x1fb7ef` | `1fbddf` | 4 | Decided: 96 leaves (`23 empty / 69 two-face / 4 chord`), 205 visits, 14 refinements |
| 92 | `0x1fbfcf` | `1fbfcf` | 4 | Decided: 12 leaves (`8 empty / 4 two-face`), 23 visits |
| 115 | `0x1ff3ef` | `1ff9df` | 8 | Decided: 6 leaves (`5 empty / 1 two-face`), 11 visits |
| 137 | `0x1ffbcf` | `1ffbcf` | 4 | Decided: 26 leaves (`18 empty / 8 two-face`), 51 visits |

## Clean-Room Spot Checks and Independent Mutants

All 14 built-in controls (6 in `check_domains.py`, 3 in `upper18.py`, 5 in
`alternate/controls.py`) and all **7/7 independent reviewer-crafted mutants** passed.
Receipts are recorded in `mutants_receipt.json`.

- **Clean-room exact $\mathbb{Q}(\sqrt{7})$ SAT check:** Verified both Mira Cult’s
  `six-tilt18.json` (18 unit squares, 72 vertices inside $[0, H]^2$, 153 disjoint pairs,
  24 touching pairs, 24 vertex-wall contacts) and Hämäläinen’s eight-tilt layout from
  `upper18.py` (26 touching pairs, 28 vertex-wall contacts).
- **Clean-room Burnside count and witness classification:** Independently verified 187
  $D_4$ orbits of $\binom{21}{3} = 1,330$ triples, and classified both optimal packings
  under Gold14526’s alternate 21-mark chart: both packings satisfy $\lVert m - c
  \rVert_\theta \le 0.4905$ for all 18 squares and leave omitted indices `[4, 10, 16]`,
  landing exclusively in unclaimed witness orbit `1f7bdf`.

| Mutant | Target | Mutation | Expected | Actual outcome |
| --- | --- | --- | --- | --- |
| `R-M1a` | `check_domains.py` manifest check | Shift Case 53 slab 1 lower edge by $+1$ ($1/4822876$) without updating `SHA256SUMS` | Rejected | `ValueError: full-endpoint-mask-cases.json` |
| `R-M1b` | `check_domains.py` `covers()` | Same $+1$ slab gap with re-signed `SHA256SUMS` | Rejected | `ValueError: ('uncovered domain', 53)` |
| `R-M2` | `marks/{geometric,verify_rack}.py` | Tighten erosion from `0.019` to `0.030` | Both reject | `geometric.py`: `ValueError('triangle diameter')`; `verify_rack.py`: `False (0, 17)` |
| `R-M3` | `decide.cpp` (UBSan, guard off) | Run empty-only refuter on witness orbit `1f7bdf` (which holds exact packings) | `OPEN` | `0 0 1f7bdf OPEN 4 0 0 43` |
| `R-M4a` | `upper18.py` | Shrink container side `L` by $1/16$ to `(55, 8)` | Rejected | `ArithmeticError: ('overlap', 2, 14, ...)` |
| `R-M4b` | `upper18.py` | Shift tilted anchor `(33, 7)` to `(32, 7)` | Rejected | `ArithmeticError: overlap` |
| `R-M5` | `decide.cpp` + `guard.h` (UBSan) | Disable `proof::close()` on guard-dependent orbit `1fbfcf` at `plan.txt` parameters | `OPEN` | `0 0 1fbfcf OPEN 19 0 4 202` |

## Findings

No blocking or major defects were found.

- **F1 (minor): clang `-Wunqualified-std-cast-call` warnings.** Compiling
  `alternate/decide.cpp` with Apple clang 21.0.0 produces 6 benign warnings for
  unqualified `move(...)` calls under `using namespace std;` (upstream Mira Cult C++
  triggers the same clang warning).
  Zero functional or soundness impact; zero UBSan trips.
- **F2 (note): licence status of both sources.** Neither `s18-exact.zip` nor Mira Cult’s
  `notes/geometry/unit-square-packing-18/` carries an open-source software licence
  (including after `Mira-Cult/math`’s root `LICENSE.md` at HEAD `85b63806`). Under
  OR-18, zero third-party source bytes are committed in Git.
- **F3 (note): partial coverage of the alternate chart.** Gold14526’s
  `alternate/verify.py` decides 185/187 orbits (`1,320/1,330` selections) and explicitly
  leaves `1f7bdf` and `1febdf` unclaimed.
  Because the two mark sets differ, the 185-orbit run is a separate partial geometric
  cross-check and does not elevate the full 187-orbit lower bound from
  `same-implementation` to `independent-implementation`.
- **F4 (note): upstream README decimal typo unchanged at pin `78bec6aa`.** As noted in
  the 2026-11-20 review and in `replay/REPLAY.md`, Mira Cult’s README at `78bec6aa`
  prints `4.822875655286…` (fixed upstream at commit `9d5c99ff` on 2026-11-21); no
  program uses the decimal.
- **F5 (note): shared AI-system lineage between `#1050` and `#1348`.** Both Mira Cult’s
  proof (`GPT-6.2 Astra`) and Gold14526’s verification (`ChatGPT/Codex`) disclose
  assistance from the same model family; independent adversarial reviews have now been
  completed by two distinct other families (Claude on 2026-11-20 and Gemini on
  2026-12-20).

## Rubric and Policy Assessment

Applying `epistemics.md` and `packing/devtools/check_results.py` literally:

1. **Rung earned by `T-383`: `V3/C3` (closing open case `n = 18`).**
   - Under `epistemics.md` (Verification, Confirmation, The Independence Ladder) and
     `check_results.py` (`_machine_proof_shaped`, `_derive_confirmation`), `V3/C3`
     requires exact-algebraic confirming-origin evidence (`replayed-here` or
     `independently-external`) with a retained receipt, replay command, passing status,
     full (non-sampled) coverage of every load-bearing part, and at least one retained
     control path.
   - Confirmation level (`relationship_to_generator` via `confirmation_code`): the upper
     half (`s(18) <= (7 + sqrt(7))/2`) is confirmed, independently re-implemented
     (`E-lifted-q7-upper`, Claude’s `r1050_construction.py`, Gold14526’s `upper18.py`,
     and Gemini’s clean-room SAT check).
     The complete 428-terminal lower half is **confirmed, reproduced with the producer’s
     code (`same-implementation`)** across three distinct platforms/compilers with 10/10
     matching verdict digests, accompanied by independent exact domain-coverage
     verification of all 428/428 terminals (`check_domains.py`) and an independent UBSan
     alternate-chart cross-check of 185/187 orbits (`alternate/verify.py`, stated beside
     the result). Because an exact value takes the relation closest to the producer’s
     code, `T-383` stands at **`V3/C3` (`same-implementation`,
     `third_party_replayed: true`)**, directly parallel to `T-436` (closing `n = 19`),
     `T-445` (`#1287`), `T-446` (`#1314`), and `T-454` (`#1344`).
   - **Resolution of `T-383`’s two historical blockers:**
     - *Unlicensed upstream code:* Under OR-18 and standing precedent (`T-445` on
       `n-018.md` itself and `T-446` on `n-028.md`, both unlicensed Gold14526 archives
       at `V3/C3` with zero third-party bytes in Git), lack of an open-source software
       licence prevents committing third-party source into Git and prevents `C5`’s
       `open_review` clause, not `V3/C3` with pinned custody digests and retained
       independent receipts.
     - *Single-implementation lower bound:* `V3/C3` does not require a second
       implementation (`epistemics.md`, Independence Ladder item 1), and `#1348`
       independently verifies 428/428 domain coverage plus 185/187 orbits (including 4/6
       guard orbits) on a fresh 21-mark chart under UBSan, leaving only Cases 53 and 55
       solely on Mira Cult’s audited kernel (now three-way replayed with 10/10 digest
       agreement).
   - **Path to `V4/C4`:** `T-383` now has **two accepting adversarial AI reviews by
     distinct reviewers** (Claude 2026-11-20 and Gemini 2026-12-20). Under
     `epistemics.md` (No Blind Trust; Review Records) and `check_results.py`
     (`adversarially_reviewed`, `overseen`), neither AI review supplies human oversight;
     adding a retained human oversight record checking `trust-boundary`,
     `certificate-meaning`, and `ai-findings` will immediately elevate `T-383` to
     `V4/C4`. Completing Viktor Bystrov’s Lean 4 formalization (`T-451`, `#1293`)
     remains the path to `V5/C5`.

2. **Recommended registration structure (for the Stage 5 records lane):**
   - **Promote `T-383` from `V0/C1` to `V3/C3` (`S5`) and close
     `packing/frontier/n-018.md`** (`status: proved`,
     `verified_lower_bound: (7/2) + (1/2)sqrt(7)`, superseding `T-445` at `n = 18` while
     leaving `E-lifted-q7-upper` on the verified upper-bound lane).
     Cite:
     - `E-n018-mira-cult-1050-full-replay` (`origin: replayed-here`,
       `claim: exact-value`, `method: exact-algebraic`,
       `relationship_to_generator: same-implementation`, `coverage: full`, pointing to
       the OR-18 receipt packet
       `packing/resources/web/gold14526-1348-review-2026-12-20/out/SUMMARY.json` and
       controls `mutants_receipt.json`).
     - `E-n018-gold14526-1348-third-party-replay` (`origin: independently-external`,
       `performed_by: third-party`, `claim: exact-value`, `method: exact-algebraic`,
       `relationship_to_generator: same-implementation`, `coverage: full`), setting
       `third_party_replayed: true` and crediting Gold14526 on `T-383`.
     - Retain both the 2026-11-20 Claude review and this 2026-12-20 Gemini review in
       `T-383`’s `reviews:` list.
   - **Optional companion `T-455` (`kind: audit`, `V3/C3`, `S3`, crediting Gold14526)**
     paralleling `T-004` and `T-059`: records Gold14526’s independent 428-terminal
     domain coverage audit (`check_domains.py`), independent eight-tilt
     $\mathbb{Z}[\sqrt{7}]$ verification (`upper18.py`), and independent 185/187-orbit
     UBSan alternate-chart refutation (`E-n018-gold14526-1348-alt-185-check`,
     `claim: derived-structure`) as a dedicated non-bound audit entry without disturbing
     Mira Cult’s optimality credit on `T-383` or Hämäläinen’s 1980 upper-bound credit.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
