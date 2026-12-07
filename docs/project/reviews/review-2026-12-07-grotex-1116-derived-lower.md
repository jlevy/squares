# Jiahao He’s Eight Derived Lower Bounds (#1116): Stage 4 Mathematical Review

**Date:** 2026-12-07. **Subject:** eight derived rational lower bounds for freely
rotatable unit squares packed in a square, submitted by Jiahao He (`Grotex`) in
[issue #1116](https://github.com/jlevy/squares/issues/1116) (opened
`2026-11-28T23:42:24Z`):

- **Claim 1 (`n = 110, 111, 112`):**
  $s(n) \ge 1700799526134255846599/159999384348528500000 = 10.630037940829732\ldots$ by
  monotonicity from `T-327`;
- **Claim 2 (`n = 122`):** $s(122) \ge 281/25 = 11.24$ by the contrapositive of the
  one-layer L-extension applied to `T-179` ($s(145) \ge 306/25$);
- **Claim 3 (`n = 123, 124, 125, 126`):** $s(n) \ge 281/25 = 11.24$ by monotonicity from
  $n = 122$ (and equivalently by direct L-extension contrapositive from `T-179` on
  $n + 23 \in \{146, 147, 148, 149\}$).

Bead `think-2tyt`.

**Reviewer:** Gemini (AI review), strong tier, medium reasoning, blind Stage 4 review
lane (`r1116-1207`), separately prompted.
It read issue #1116 and its attachment as data, re-derived both theorems from first
principles, wrote and ran an independent standard-library-only exact-rational verifier
(`verify_1116.py`) with six negative controls, and audited the full `n = 1..324` corpus
closure. It is not a human oversight record.

## Summary and Verdict

**Verdict: mathematically sound; fully verified on the derivation layer (`6/6` negative
controls refused), ready for `V3/C3` registration (confirmed, reproduced with the
producer’s code, inheriting `T-327` and `T-179`).** No finding is blocking or major.
Two findings are minor (F1: the issue attributes `T-327`’s certificate to $n = 109$
rather than $n = 108$; F2: the issue invokes Kingbird’s $U(122) < 12$, which is
mathematically unnecessary because the L-extension requires only the unconditional area
bound $s(122) \ge \sqrt{122} > 11$, and is in any case verified internally on
`n-122.md`); five are notes.

| `n` | Derived bound | Decimal (12 dp, floor) | Verified lower on `main` | Gain over verified | Reported lower on `main` | Raises reported on `main`? | Source premise |
| ---: | --- | ---: | ---: | ---: | ---: | --- | --- |
| 110 | `>= 1700799526134255846599/159999384348528500000` | 10.630037940829 | 10.5124921972 (`T-083`) | +0.117545743629 | 10.600000000000 (`T-180`) | yes (+0.030037940829) | `T-327` (`V3/C3`) |
| 111 | `>= 1700799526134255846599/159999384348528500000` | 10.630037940829 | 10.5623058987 (`T-083`) | +0.067732042129 | 10.654002473631 (`T-180`) | no | `T-327` (`V3/C3`) |
| 112 | `>= 1700799526134255846599/159999384348528500000` | 10.630037940829 | 10.6118742080 (`T-083`) | +0.018163732829 | 10.711734195583 (`T-180`) | no | `T-327` (`V3/C3`) |
| 122 | `>= 281/25` | 11.240000000000 | 11.0475115548 (`T-083`) | +0.192488445200 | 11.22928087555 (Green DS7) | yes (+0.01071912445) | `T-179` (`V3/C3`) |
| 123 | `>= 281/25` | 11.240000000000 | 11.0948100502 (`T-083`) | +0.145189949800 | 11.22928087555 (Green DS7) | yes (+0.01071912445) | `T-179` (`V3/C3`) |
| 124 | `>= 281/25` | 11.240000000000 | 11.1418983268 (`T-083`) | +0.098101673200 | 11.22928087555 (Green DS7) | yes (+0.01071912445) | `T-179` (`V3/C3`) |
| 125 | `>= 281/25` | 11.240000000000 | 11.1887791632 (`T-083`) | +0.051220836800 | 11.22928087555 (Green DS7) | yes (+0.01071912445) | `T-179` (`V3/C3`) |
| 126 | `>= 281/25` | 11.240000000000 | 11.2354552767 (`T-083`) | +0.004544723300 | 11.313323850997 (`T-180`) | no | `T-179` (`V3/C3`) |

- **Zero dependency on unverified premises (`T-180`, `T-144`, `T-217`, or Kingbird).**
  Every load-bearing premise is already verified at `V3/C3` on `main`: `T-327`
  (`E-de-winter-1018-n108-sqverify-fast-replay`) and `T-179`
  (`E-wand125-linear-n145-1224-source-replay`). Neither relies on Kingbird.
- **Exhaustive across `n = 1..324`.** Iterating deletion monotonicity, arbitrary
  $t$-layer L-extension contrapositives ($t \ge 1$), and $q$-fold square-tiling
  contrapositives ($q \ge 2$) to a fixed point across all 324 case records on `main`
  moves **precisely these eight counts** on the verified lower lane and zero others.
- **Zero replay compute cost.** No new geometric certificate requires replay; the
  clean-room exact verification completes in under one second.
- **Pending stronger reports on `main`.** Unreplayed register entries `T-217`
  ($s(110) \ge 1073/100$, `V0/C0`) and `T-144` ($s(122\text{–}126) \ge 563/50$, `V0/C0`,
  accepted in a Stage 4 review awaiting replay registration) sit above these bounds; if
  confirmed and adopted later, they will supersede these derived entries on the affected
  counts without changing this review’s mathematical verdict.

## Custody, Verbatim Source, and Attachment

- **Issue body:** fetched verbatim from GitHub on 2026-12-07 via both GraphQL
  (`gh issue view 1116`) and REST (`gh api repos/jlevy/squares/issues/1116`). Both
  return identical LF-delimited text of `1,482` UTF-8 bytes:
  - Raw body UTF-8 SHA-256 (1,482 bytes, no trailing newline):
    `7bbf6773d457a1c505478f4df49fec3df37c77fadd43c4264ec2af5fc8fe1ee8`
  - Body plus single trailing LF (1,483 bytes, as emitted by `jq -r .body`):
    `5e3b8b2883644b78098df9998c88f90c5296053fa8c98ef845f2ffe114595d10` — matches the
    digest recorded in
    [`packing/campaign/result-requests.yaml`](../../../packing/campaign/result-requests.yaml)
    during the 2 December triage session.
- **Attachment `sm_lower_improvements.csv`:**
  `https://github.com/user-attachments/files/35559717/sm_lower_improvements.csv`.
  Although the 2 December triage session encountered HTTP 403, the URL resolved cleanly
  on 2026-12-07 (HTTP 302 to Azure Blob Storage, HTTP 200, `text/csv`,
  `last-modified: Sat, 28 Nov 2026 23:42:06 GMT`, `915` bytes, CRLF endings):
  - SHA-256: `178fd6166782be77c6ec2210d7debc60b50cdcdd38b92555f64207c2d2e78486`
  - Base64 MD5: `b5ehAFEjt6utPIHq/jE5wg==` (matches the server `x-ms-blob-content-md5`
    header).
  - Every one of the eight CSV rows (`n = 110..112, 122..126`) passes exact decimal
    arithmetic checks (`gain = improved_lower - published_verified_lower`,
    `gap_before = verified_upper - published_verified_lower`,
    `gap_after = verified_upper - improved_lower`), matches the published verified lower
    bounds on `main` verbatim, and matches `main`’s verified upper ceilings rounded to
    12 decimal places.
- **Licence:** no licence is stated on issue #1116 or inside the CSV attachment.
  Because no licence is declared, the raw CSV bytes are not redistributed in the review
  packet; the receipt records the verified hashes and audited numerical comparisons
  only.

## Mathematical Audit

### Deduction 1: Monotonicity from `T-327` (`n = 110, 111, 112`)

**Theorem (Deletion monotonicity).** For all integers $1 \le m \le n$, $s(m) \le s(n)$.

*Proof.* By compactness of the configuration space of $n$ rigid unit squares inside a
compact container, $s(n)$ is attained by some valid packing $\mathcal{P}_n$ of $n$ unit
squares with pairwise disjoint open interiors in $[0, s(n)]^2$. Deleting any $n - m$
squares from $\mathcal{P}_n$ yields a valid packing of $m$ unit squares in
$[0, s(n)]^2$, whence $s(m) \le s(n)$. $\square$

**Premise verification (`T-327`).** On `main`, `T-327` (`V3/C3`, confirmed, reproduced
with the producer’s code via `E-de-winter-1018-n108-sqverify-fast-replay`) proves at
$n = 108$:
$$s(108) \ge S_{327} = \frac{1700799526134255846599}{159999384348528500000} = 10.6300379408297324\ldots$$
Our clean-room verifier independently recomputed $S_{327}$ from `T-327`’s exact rational
enlargement parameters ($L = 1063/100$, $B = 12487/12500$, $D = 83/80000$, $z_0 = D/2$,
$w(z_0) = (1 + 2z_0 - z_0^2)/(2(1 + z_0^2))$,
$u = 2 B w(z_0) = 319998768697057/320000086112500$, $h = 707107/10^6 > 1/\sqrt{2}$,
$S = 2h + (L - 2h)/u = S_{327}$), confirming exact rational equality and confirming that
the 12-decimal print `10.630037940829` truncates strictly downward.

Note that `T-327`’s underlying rectangle measure has total mass $10799999/100000 < 108$,
so `T-327` actually establishes the strict inequality $s(n) > S_{327}$ for every
$n \ge 108$ directly (as well as by deletion monotonicity
$s(n) \ge s(109) \ge s(108) \ge S_{327}$). Issue #1116 states the non-strict inequality
$s(n) \ge S_{327}$ for $n = 110, 111, 112$, which is sound.

**Exact comparison against `main` (`n = 110..113`).** On `main`, the verified lower lane
holds Karakuş’s strip bound
$K(n) = \frac{1}{2} + \sqrt{n - \lfloor \sqrt{n} \rfloor + \frac{1}{4}}$ (`T-083`,
`V3/C3`). For any rational $b > \frac{1}{2}$,
$$b > K(n) \iff \left(b - \frac{1}{2}\right)^2 > n - \lfloor \sqrt{n} \rfloor + \frac{1}{4} \iff b^2 - b > n - \lfloor \sqrt{n} \rfloor.$$
In exact rational arithmetic,
$$S_{327}^2 - S_{327} = \frac{2620592151016759292136118972646634648366801}{25599802991908146734360115312250000000000} = 102.367668682650\ldots$$
Because $n - \lfloor \sqrt{n} \rfloor$ equals $100, 101, 102$ for $n = 110, 111, 112$
and $103$ for $n = 113$, $S_{327}$ strictly beats $K(n)$ at $n = 110, 111, 112$ and
stops strictly below $K(113)$. On `main`’s reported lower lane (`T-180` closed-form
values), exact rational comparison confirms $S_{327} > 10.60$ at $n = 110$, whereas
$S_{327}$ lies below `T-180`’s reported bounds at $n = 111$ (`10.654002473631`) and
$n = 112$ (`10.711734195583`). At all three counts, $S_{327}$ lies well below `main`’s
verified upper ceilings (`10.9967833966315916396`, `11`, `11`).

### Deductions 2 and 3: L-Extension Contrapositive from `T-179` (`n = 122..126`)

**Theorem (One-layer L-extension inequality).** Let $n \ge 1$ and $k \ge 0$ be integers.
If $s(n) \ge k$, then $$s(n + 2k + 1) \le s(n) + 1.$$

*Proof.* Put $S = s(n) \ge k$. By compactness, there exists a valid packing
$\mathcal{P}_n$ of $n$ unit squares with pairwise disjoint open interiors in $[0, S]^2$.
Inside $[0, S + 1]^2$, adjoin $2k + 1$ axis-aligned unit squares:

- **Right strip ($k$ squares):** $R_i = [S, S + 1] \times [i, i + 1]$ for
  $i = 0, 1, \dots, k - 1$. Since $k \le S$, every $R_i$ satisfies
  $i + 1 \le k \le S < S + 1$, so
  $R_i \subset [S, S + 1] \times [0, S] \subset [0, S + 1]^2$.
- **Top strip ($k$ squares):** $T_j = [j, j + 1] \times [S, S + 1]$ for
  $j = 0, 1, \dots, k - 1$. Since $k \le S$, every
  $T_j \subset [0, S] \times [S, S + 1] \subset [0, S + 1]^2$.
- **Corner ($1$ square):** $C = [S, S + 1] \times [S, S + 1] \subset [0, S + 1]^2$.

The four open coordinate regions $(0, S)^2$, $(S, S + 1) \times (0, S)$,
$(0, S) \times (S, S + 1)$, and $(S, S + 1)^2$ are pairwise disjoint, and within each
strip the open intervals $(i, i + 1)$ are pairwise disjoint.
Hence all $n + 2k + 1$ unit squares have pairwise disjoint open interiors inside
$[0, S + 1]^2$, proving $s(n + 2k + 1) \le S + 1 = s(n) + 1$. $\square$

*(This is the single-layer $t = 1$ specialization of the L-border lemma already used for
upper-bound recipes in
[`packing/devtools/construction_checker.py`](../../../packing/devtools/construction_checker.py).)*

**Corollary (Unconditional contrapositive).** For every integer $n \ge 1$ and every
integer $k \ge 0$ with $s(n) \ge k$, $$s(n) \ge s(n + 2k + 1) - 1.$$ In particular,
since area gives $s(n)^2 \ge n$ and therefore $s(n) \ge \lfloor \sqrt{n} \rfloor$, the
choice $k = \lfloor \sqrt{n} \rfloor$ holds **unconditionally** with no upper-bound
premise on $s(n)$.

**Application to `n = 122..126` via `T-179`.**

1. **Precondition without upper bounds:** for $n = 122$ (and every
   $n \in \{122, \dots, 126\}$), $n > 121 = 11^2$, so $s(n) \ge \sqrt{n} > 11$. Hence
   $k = 11$ satisfies $s(n) \ge k$ unconditionally.
   *(Issue #1116 additionally invokes Kingbird’s $U(122) < 12$ to assert
   $\lfloor s(122) \rfloor = 11$; see F2 below.
   Even if one wanted $\lfloor s(122) \rfloor = 11$ literally, `n-122.md` already
   certifies
   $s(122) \le 46142135623730950488016887242097 / 4\times 10^{30} = 11.5355339059327376\ldots < 12$
   via `E-regularized-bounds-2026-10-12-exact-decision`, `V3/C3`, without Kingbird.)*
2. **Premise (`T-179`):** on `main`, `T-179` (`V3/C3`, confirmed, reproduced with the
   producer’s code via `E-wand125-linear-n145-1224-source-replay`, scope
   $\{145, 146, 147, 148, 149\}$) establishes $s(145) \ge 306/25 = 12.24$ (and strictly
   $> 306/25$, since its total mass is $14499999/100000 < 145$).
3. **Deduction at `n = 122`:** since $122 + 2 \cdot 11 + 1 = 145$, the contrapositive
   gives $$s(122) \ge s(145) - 1 \ge \frac{306}{25} - 1 = \frac{281}{25} = 11.24.$$
4. **Deduction at `n = 123, 124, 125, 126`:** follows by two equivalent routes:
   - *Route A (Claim 3, monotonicity):* $s(n) \ge s(122) \ge 281/25$;
   - *Route B (direct L-extension contrapositive):*
     $n + 23 \in \{146, 147, 148, 149\} \subset \mathrm{scope}(\text{T-179})$, giving
     $s(n) \ge s(n + 23) - 1 \ge 306/25 - 1 = 281/25$ directly.

**Exact comparison against `main` (`n = 122..127`).**

- *Against Karakuş (`T-083`, verified lower lane):* in exact rational arithmetic,
  $$(281/25)^2 - 281/25 = \frac{71936}{625} = 115.0976.$$ Comparing with
  $n - 11 \in \{111, 112, 113, 114, 115\}$ for $n = 122\text{–}126$ and $116$ for
  $n = 127$ proves $281/25 > K(n)$ strictly for $n = 122\text{–}126$ and
  $281/25 < K(127)$.
- *Against Green’s DS7 Theorem 9 (`n = 122..125`, reported lower lane):* `main` holds
  $G_{11} = \frac{5\sqrt{22}}{61} + 2\sqrt{2} + \frac{489}{61} \approx 11.22928087555$.
  Putting $A = \frac{281}{25} - \frac{489}{61} = \frac{4916}{1525} > 0$ and
  $B = A^2 - \frac{30318}{3721} > 0$, exact `Fraction` squaring confirms
  $B^2 - \frac{17600}{3721} \approx +0.304859547691 > 0$, proving $281/25 > G_{11}$
  strictly by $+0.01071912445\ldots$. Thus $281/25$ raises `main`’s stored reported
  lower bound at $n = 122, 123, 124, 125$.
- *Against `T-180` (`n = 126`, reported lower lane):* `main` holds `11.313323850997`
  (`11313323850997974097849202861841 / 10^30`) $> 281/25$, so `n = 126` moves on the
  verified lower lane only.

## Clean-Room Verification, Corpus Closure, and Negative Controls

All checks live in the standalone Python 3.14 standard-library program
[`programs/verify_1116.py`](../../../packing/resources/web/grotex-1116-review-2026-12-07/programs/verify_1116.py)
with receipt
[`out/verify-1116-receipt.json`](../../../packing/resources/web/grotex-1116-review-2026-12-07/out/verify-1116-receipt.json)
(packet overview:
[`README.md`](../../../packing/resources/web/grotex-1116-review-2026-12-07/README.md)).
It imports nothing from this repository and passes `ruff check`, `ruff format --check`,
and `basedpyright` at zero findings.

| Check | Scope | Result |
| --- | --- | --- |
| Custody and attachment audit | Issue #1116 body SHA-256 (raw LF and trailing-LF), `sm_lower_improvements.csv` SHA-256/MD5, and all 8 CSV rows against `main` | PASS (8/8 rows exact) |
| `T-327` exact provenance and Claim 1 | Exact `Fraction` re-derivation of $S_{327}$; exact quadratic comparison against $K(110..112)$ and reported/upper bounds | PASS (3/3 counts) |
| L-border exact geometry (`k = 11`, 23 border squares, 253 pairs) | Tested at $S = 11$, $S = 281/25$, $S = U_{122}^{\mathrm{ver}}$, and $S = 25/2 > 12$ (confirming $S < 12$ is unneeded) | PASS (4/4 exact) |
| Claims 2 and 3 exact comparisons | Direct L-extension + monotonicity at `n = 122..126`; exact `Fraction` comparisons against $K(n)$, Green’s $G_{11}$, and `T-180` | PASS (5/5 counts) |
| Full `n = 1..324` corpus closure | Fixed-point iteration of monotonicity, $t$-layer L-extensions ($t \ge 1$), and $q$-fold square tilings ($q \ge 2$) across all 324 cases on `main` | PASS: **exact 8 counts** (`110..112, 122..126`), 0 extra counts |
| NC-1: invalid `k = 12` at `n = 122` ($S = U_{122}^{\mathrm{ver}} < 12$) | Exact L-border geometry checker | REFUSED (3 exact overlaps: $R_{11}\cap C$ and $T_{11}\cap C$ of area $0.464466\ldots$, $R_{11}\cap T_{11}$ of area $0.215729\ldots$) |
| NC-2: false L-extension contrapositive at `n = 121`, `k = 12` | Precondition gate + exact contradiction against $s(121) = 11$ ($281/25 = 11.24 > 11$) | REFUSED |
| NC-3: unverified premises (`T-180` at `n = 149`, `T-144` at `n = 122`, `T-217` at `n = 110`) | Epistemic premise gate (`assurance == verified`, `V >= 3`, `C >= 3`) | REFUSED (3/3) |
| NC-4: boundary overshoots (`n = 113` for $S_{327}$, `n = 127` for $281/25$) | Exact algebraic comparison vs $K(n)$ | REFUSED (2/2; squared-form margins $-0.6323$ and $-0.9024$) |
| NC-5: reversed monotonicity (`n = 107` from `T-327`) | Monotonicity direction gate ($n_{\mathrm{target}} \ge n_{\mathrm{source}}$) | REFUSED |
| NC-6: sub-threshold side $S = 11 - 10^{-12}$ with `k = 11` | Exact L-border geometry checker | REFUSED (3 exact overlaps: $10^{-12}$, $10^{-12}$, and $10^{-24}$) |

## Epistemic Rung, Significance, Novelty, and Credit

Under [`epistemics.md`](../../../epistemics.md):

- **Verification and confirmation rungs: `V3/C3` (confirmed, reproduced with the
  producer’s code).** A derived claim takes the minimum rung and the confirmation level
  closest to the producer’s code across its inputs and derivation steps.
  - Both `T-327` (`E-de-winter-1018-n108-sqverify-fast-replay`) and `T-179`
    (`E-wand125-linear-n145-1224-source-replay`) stand at `V3/C3`, **confirmed,
    reproduced with the producer’s code**
    (`relationship_to_generator: same-implementation`). (`T-327` also has an unreviewed
    clean-room decider standing beside its census replay that sets no rung; `T-179` has
    no second implementation beside its source replay.)
  - Both derivation steps (deletion monotonicity and the one-layer L-extension
    contrapositive) are elementary exact theorems independently checked in exact
    rational arithmetic here (`verify_1116.py`), adding no unverified link and requiring
    no further certificate replay.
  - Therefore, once registered with this review and receipt, both derived bounds stand
    immediately at **`V3/C3`, confirmed, reproduced with the producer’s code**, and
    never above their premises’ rungs or independence level.
- **Significance recommendation: `S3` for the `n = 122..126` L-extension contrapositive
  (and `S3` if all eight counts are registered as one grouped entry); `S2` or `S3` for
  `n = 110..112` if split.**
  - Register precedent (`T-002`, `T-016`, and `T-063`, settled in
    `review-2026-10-11-significance-scores.md`) assigns **`S3`** to derived corollaries
    of `S3` premises that move open case frontiers, because significance scores the
    claim and the movement it establishes while the derivation’s simplicity is recorded
    in `composition` and `next_rung`.
  - Here, `n = 122..126` raises the verified lower bound at five open counts (by up to
    $+0.1925$), raises the stored reported lower bound at four counts (`n = 122..125`,
    passing Green’s DS7 Theorem 9 by $+0.0107$), and introduces the L-extension
    contrapositive as a lower-bound transfer in the register for the first time: clearly
    **`S3`**.
  - For `n = 110..112`, if registered as a separate entry, **`S3`** matches
    `T-002`/`T-016` (moving three verified lower bounds by up to $+0.1175$ and
    `n = 110`’s reported lower bound by $+0.0300$), whereas **`S2`** is defensible if
    the owner treats it strictly as extending `T-327`’s omitted monotone reach (since
    `T-327`’s own measure mass $107.99999 < 108$ already refutes $n = 110, 111, 112$
    directly).
- **Novelty:** `previously-published` (from issue #1116, dated `2026-11-28`). The two
  underlying inequalities (monotonicity and the one-layer L-border bound) are standard
  (`common-knowledge`), while their contrapositive application to `T-179` for
  $s(122\text{–}126) \ge 281/25$ and the identification of the `T-327` monotone gap at
  $n = 110\text{–}112$ are first recorded here from issue #1116.
- **Credit and registration policy (owner decision):**
  - Credit **Jiahao He (`Grotex`)** for the reported deductions in issue #1116
    (2026-11-28), with lineage `builds-on-project` referencing `T-327` (Joost de Winter
    after Hosono, Tokoharu, and Levy) and `T-179` (Hosono after Tokoharu and Levy).
  - As noted in the owner’s 2 December comment, two clean registration shapes fit the
    record:
    1. **Two derived entries (recommended) or one grouped entry** covering all eight
       counts (`kind: lower-bound`, `V3/C3`, citing `T-327`’s and `T-179`’s verified
       evidence plus this review/receipt), updating the verified lower lane on all eight
       case records and the reported lower lane on the five counts where `main` sits
       below (`n = 110, 122, 123, 124, 125`); or
    2. **Extend `T-327`’s scope** to `108..112` (crediting Jiahao He in `T-327`’s notes
       for identifying the omitted monotone reach, matching how `T-179` already includes
       `145..149`) and register a **single new derived entry for `n = 122..126`** (`S3`,
       `V3/C3`) for the genuinely non-monotone L-extension contrapositive from `T-179`.

## Findings

No finding is blocking or major.

- **F1 (minor, source attribution in issue #1116).** Issue #1116 writes that `T-327`
  claimed $s(109) \ge S_{327}$ and deduces $n = 110\text{–}112$ from $s(109)$. In fact
  `T-327`’s certificate proves the bound at $n = 108$ (measure mass
  $10799999/100000 < 108$) and obtains $n = 109$ itself by monotonicity.
  Because $n = 109$ is in `T-327`’s verified scope, the chain
  $s(110\text{–}112) \ge s(109) \ge s(108) \ge S_{327}$ is mathematically intact.
- **F2 (minor, unnecessary Kingbird upper-bound premise).** Issue #1116 invokes
  Kingbird’s $U(122) < 12$ to obtain $\lfloor s(122) \rfloor = 11$ before applying the
  L-extension. The upper bound $< 12$ is logically redundant: the one-layer L-border
  construction requires only $s(122) \ge 11$, which follows unconditionally from area
  ($s(122) \ge \sqrt{122} > 11$). Removing the upper-bound premise eliminates every
  external-catalogue dependency.
  Moreover, `n-122.md` already holds an exact verified upper ceiling below $12$
  (`11.5355339059327376...`, `T-155`), so even the stronger statement
  $\lfloor s(122) \rfloor = 11$ holds without Kingbird.
- **F3 (note, strict inequalities).** Because `T-327`’s measure mass is $< 108$ and
  `T-179`’s measure mass is $< 145$, both premises actually prove strict inequalities
  ($s(108) > S_{327}$ and $s(145) > 306/25$), which carry through to
  $s(110\text{–}112) > S_{327}$ and $s(122\text{–}126) > 281/25$. Issue #1116’s
  non-strict `>=` claims are conservative and match the register entries `T-327` and
  `T-179`.
- **F4 (note, reported-lane impact and pending `T-144` / `T-217`).** Beyond raising the
  verified lower lane on all eight counts, these bounds also raise `main`’s stored
  reported lower lane on five counts (`n = 110` over `T-180`’s `10.60`, and
  `n = 122..125` over Green’s `11.22928087555`). Unreplayed register entries `T-217`
  (`10.73` at `n = 110`) and `T-144` (`11.26` at `n = 122..126`), currently pending
  replay/adoption at `V0/C0`, would supersede these bounds if confirmed later.
- **F5 (note, corpus-wide completeness).** Our closure scan over all 324 cases
  `n = 1..324` confirms that monotonicity plus arbitrary $t$-layer L-extension and
  $q$-fold tiling contrapositives produce zero additional verified lower-bound
  improvements beyond these eight counts on `main`.
- **F6 (note, attachment accessibility and licence).** `sm_lower_improvements.csv` was
  reachable at HTTP 200 on 2026-12-07 (SHA-256 `178fd616...`, 915 bytes) and matches
  `main` on all eight rows, resolving the 2 December HTTP 403 triage note.
  No licence is declared on issue #1116 or the CSV.
- **F7 (note, dual proof route for `n = 123..126`).** Claim 3
  ($s(123\text{–}126) \ge 281/25$) holds both by monotonicity from `n = 122` and
  directly by the L-extension contrapositive from `T-179`’s scope
  $\{146, 147, 148, 149\}$.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
