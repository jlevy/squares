# cyanseek’s Six Lower Bounds at 832 to 953 and a Wider Contraction Range for $k^2 - d$ (#1379): Stage 4 Mathematical Review

**Date:** 2026-12-23 UTC. **Subject:** issue
[#1379](https://github.com/jlevy/squares/issues/1379) (“Six strict lower bounds
including s(832) > 28.9340142 and a wider contraction range for k² − d: registration
request”), filed 2026-12-23T07:29:26Z by the GitHub account `cyanseek`, with no comment
when read. Its credit line is “cyanseek, after Joost de Winter and Poojan Vachharajani”.

**Source:**
[cyanseek/square-contraction-bounds](https://github.com/cyanseek/square-contraction-bounds/tree/89fe5c63d4ce3cc1a78efbaeb4272b9ee59dd4de)
at commit `89fe5c63d4ce3cc1a78efbaeb4272b9ee59dd4de`, which the issue names: five files,
16,053 bytes (`proof.md`, `bounds.csv`, `check.py`, `board_check.py`, `README.md`). A
second commit, `5ee4e41406d1ab39dd6e3eb5ea10294ce7fcd809`, adds `LICENSE` and
`NOTICE.md` and leaves the five files byte-identical.

**Reviewer:** `lane-r1379`, Claude (Anthropic), working blind: the plan and controls
were pushed before any file of the source was opened, and the checkers before the
source’s proof or programs were read.
The source states that OpenAI’s Codex assisted it.

The issue makes two claims for unit squares with free rotations and disjoint interiors:

- **Claim 1, six strict lower bounds:** $s(832) > 28.9340142$, $s(833) > 28.9676771$,
  $s(891) > 29.9385699$, $s(892) > 29.9698862$, $s(952) > 30.9424512$ and
  $s(953) > 30.9717737$. These are the counts $k^2 - 9$ and $k^2 - 8$ at
  $k = 29, 30, 31$.
- **Claim 2, a general statement:** with
  $\sigma = 2197817169088645079/312500000000000000$, for every integer $k \ge 32$ and
  every $0 < x \le 0.015(1.0103k - 25.44)$,
  $$d \le \sigma + 2(k - 13.864)x - x^2 \quad\Longrightarrow\quad s(k^2 - d) > k - x.$$
  Two corollary rows follow from it: $s(k^2 - d) > k - (d - \sigma)/(2(k - a))$ for
  $8 \le d \le 7 + \lfloor (k - a)/r \rfloor$, with $(k \ge 32,\ a = 13.92,\ r = 5)$
  (row a) and with $(k \ge 42,\ a = 13.99,\ r = 2)$ (row b).

## Verdict

**Both claims follow, by exact rational arithmetic, from two results `main` already
holds, and that arithmetic was verified here.** No blocking finding.
This review does not re-audit the two inputs, so the claims are as strong as the weaker
of them:

| Input | What it supplies | Held on `main` as |
| --- | --- | --- |
| Vachharajani’s periodic measure | a measure on $[0, k]^2$ of mass $k^2 - \sigma$ giving every unit square mass at least 1, for $k \ge 22$ | `T-443`, `V3/C3` |
| de Winter’s contraction inequality | for parameters in a stated domain, $2eC - e^2D > d - \sigma$ implies $s(k^2 - d) > k - eM$ | the audited Sections 2 to 7 of the note behind `T-458`, `V3/C2` |

| Claim | Verdict | How |
| --- | --- | --- |
| 1, six bounds | **verified here**, given the inputs | each row of `bounds.csv` meets every hypothesis and has positive exact margin, by a checker frozen before the source was opened |
| 2, general statement | **verified here**, given the inputs | two affine inequalities and one guard, derived by the reviewer before the source’s proof was read |
| 2, rows a and b | **verified here**, given the inputs | two sufficient inequalities for every $k$, and 51,827 pairs $(k, d)$ evaluated directly to $k = 400$ |
| The two inputs | **not checked** here | taken from `T-443` and from the 1352 review of `T-458` |

Three things the owner and the author should know before the detail:

- **The six bounds are at the reach of the method.** Five of them raise `T-458`’s bounds
  by $3.7 \times 10^{-6}$ to $2.0 \times 10^{-5}$, with the same measure and the same
  inequality and other parameters.
  A search along the edge of the parameter domain finds nothing above them by more than
  one unit in the seventh decimal place (finding F2).
- **All six need a stronger line reserve than `T-458` used.** The note behind `T-458`
  states the stronger value and its own formula does not use it.
  It was confirmed here from the board (finding F1).
- **Row b’s range to $k/2$ is true and only partly new.** Beyond $d$ of about $0.31k$,
  Hosono’s closed form (`T-180`, `V3/C3`) already gives a larger bound than row b
  (finding F7).

Credit, the evidence class and whether the general statement is recorded as a family are
the owner’s decisions and are listed under
[Questions for the Owner](#questions-for-the-owner).

## Pins, Licence and AI Statement

All of this section is **verified here** from a clone made with `--no-checkout`, except
where a statement of the source is quoted.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `proof.md` | 4,608 | `63e35b081f0a31995cefaefdd220010e448da6842e662cc607b47c7596dbf7e5` |
| `bounds.csv` | 322 | `ec972380a1752d1c8d9e14a241da3419efb54db6bf622b83cf9064fcdba2ed7d` |
| `check.py` | 3,351 | `4dd23a978ea18100bde1286450d5718421c10028183a3d19d1af1e567f4fd96c` |
| `board_check.py` | 4,583 | `a1121c1a52a27b9ec3d764d7e471fbf0afe1f5a3fa69ab62ee07b51f750abace` |
| `README.md` | 3,189 | `c4de97e0ef8ec3aeafd3d6883a1ee12c30306623f9211969bfb67c9e9e568f61` |
| `LICENSE` (second commit) | 1,065 | `8749358c153b28bc8c46c563a9cce95069e319a756bf265a7991634e6740b17d` |
| `NOTICE.md` (second commit) | 1,628 | `07e1f204bc36cd33d250bf36854e2d582b9d86116b74ab0ef4f7ad067e8a37b5` |

- **Commits.** The repository has one branch, no tag and two commits, both authored as
  `cyanseek` with a GitHub no-reply address: the first at 2026-12-23T15:27:53+08:00, 93
  seconds before the issue, and the second at 16:09:36+08:00. The five files are the
  same Git blobs in both trees (trees `d44fd3fd2e55` and `6e268d1faef9`).
- **Licence.** The first commit has no licence file.
  The second adds the MIT licence, “Copyright (c) 2026 cyanseek”.
  `NOTICE.md` says it covers “the original cyanseek material in this repository,
  including the original text, code and compilation of the witness table as first
  published in revision 89fe5c6”, and that the board and the cited papers stay under
  their own terms.
- **AI assistance.** The issue says “AI assisted the derivations, code, testing and
  writing”, and its addendum and `NOTICE.md` name OpenAI’s Codex.
  Neither commit carries a trailer.
- **What is retained.** None of the source’s files
  ([OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)).
  The packet keeps the issue as read, the six rows of `bounds.csv` transcribed as
  strings, and what the two programs printed here.

## What the Proof Imports

**Verified by reading** `proof.md` against the note it cites; the rungs are read from
`packing/frontier/results.yaml`.

The proof uses nothing beyond these two results, and both are on `main`:

- **`T-443`** (Poojan Vachharajani, #1331, `V3/C3`): the measure, its mass
  $k^2 - \sigma$, and the board it is built from.
- **`T-458`** (Joost de Winter after Vachharajani, #1352, `V3/C2`): the cost inequality
  of Section 7 of the note `SquareMath-Eight-Deletions.tex`, with its strictness
  argument and the line data of Section 6. The note was read here at the bytes the 1352
  custody pins (SHA-256 `ee5673298a37…fc41`).

With $a_0 = 10.72$, the note’s hypotheses are: integer $k \ge 29$; $w > 0$ with
$2a_0 + 2w \le k$; $0 < e \le 0.015$; $0 < \beta \le 0.014$; and the guard
$\beta > 0.0325/w + e(0.13 + 0.208\beta)$. With $W = k - 21.44 - w$ and
$M = W + \beta k$, it defines

$$
\begin{aligned}
C &= \beta(A + J_0) + WS - 0.354\beta V - 0.13 \cdot 1.015\,(W + 1 + 0.51/w) + G_0\bigl[W - \tfrac12(W + \tfrac12 + \tfrac{1}{2w})\bigr],\\
D &= \beta^2 A + 2\beta WS + W^2 + 2(0.708\beta)^2 V,
\end{aligned}
$$

and concludes that $2eC - e^2D > d - \sigma$ implies $s(k^2 - d) > k - eM$. Here $A$,
$V$, $S$ and $G_0$ are aggregates of the board, and $J_0$ is any lower bound of a line
integral.

Two points about how the proof stands on `T-458`:

- **The inequality itself is the input, not a registered statement.** `T-458`’s record
  states consequences of the inequality: a family for $k \ge 32$ and five bounds.
  The 1352 review audited Sections 2 to 7 for the whole parameter domain above, and both
  claims here stay inside that domain.
  Under the composition rule a bound resting on it stands no higher than `V3/C2`; the
  class itself is the owner’s (finding F6, question 2).
- **The line reserve.** The note takes $J_0 = 31 + (k - 29)G_0$ and adds that at
  $k = 29$ the integral exceeds $31.06575$. The source uses
  $J_0 = 31.06575 + (k - 29)G_0$. Since $J_0$ enters only as a lower bound on unused
  mass, with a nonnegative multiplier, any true lower bound may be used.
  This one is true (next section).

## Board Aggregates, Recomputed

**Verified here.** `r1379_board.py` rebuilds the measure on $[0, k]^2$ from
Vachharajani’s board (112,724 bytes, SHA-256 `923dac7316257cad…c3e8`, the digest in the
1331 and 1352 custody) for $k = 29$ to $34$, $42$ and $52$, and computes each aggregate
in exact arithmetic.
The side-23 decoding is `load_board_independent` of the 1331 packet’s
`cleanroom_1331.py` (SHA-256 `b94dc6e0ef48cfa8…5082`), used in place; the extension to
side $k$ is this lane’s, written twice in different ways, and the two readings agree
entry by entry. 76 of 76 checks pass:

- **Mass.** The total mass is $k^2 - \sigma$ at every side, and a $\sigma$ one unit in
  the 18th decimal place away is refused.
- **Area data.** $A$, $V$ and $S$ equal the note’s formulas, and $G_0 = 1.175961869$.
- **Line integral.** At $k = 29$ it is
  $1213506207533991391/39062500000000000 = 31.0657589128\ldots$, the value the 1352
  review records, and it grows by exactly $G_0$ per unit of $k$. So
  $31.06575 + (k - 29)G_0$ is a valid reserve, with $8.9 \times 10^{-6}$ to spare.

## Standing Values on `main` and the Gain of Each Claim

**Verified here** (`r1379_followup.py standing`), from `results.yaml`,
`devtools.assemble_n1024_lower_bounds` and the published manifest of
`corpus/n-325-1024/witnesses/v1` (SHA-256 `f99bcc1a120e67de…44e5`).

| $n$ | Standing lower bound on `main` | Claimed | Exact gain | Standing upper bound | Gap left |
| ---: | --- | ---: | ---: | --- | ---: |
| 832 | $a(832) = 28.896296516031\ldots$ (`T-180`, Hosono) | 28.9340142 | $0.037717683968\ldots$ | 29 (integer grid) | 0.0659858 |
| 833 | $2896767/100000 = 28.96767$ (`T-458`) | 28.9676771 | $71/10^7$ | 29 (integer grid) | 0.0323229 |
| 891 | $598771/20000 = 29.93855$ (`T-458`) | 29.9385699 | $199/10^7$ | 30 (integer grid) | 0.0614301 |
| 892 | $749247/25000 = 29.96988$ (`T-458`) | 29.9698862 | $62/10^7$ | 30 (integer grid) | 0.0301138 |
| 952 | $773561/25000 = 30.94244$ (`T-458`) | 30.9424512 | $112/10^7$ | 31 (integer grid) | 0.0575488 |
| 953 | $3097177/100000 = 30.97177$ (`T-458`) | 30.9717737 | $37/10^7$ | 31 (integer grid) | 0.0282263 |

- **Holders.** `T-458` credits Joost de Winter after Poojan Vachharajani.
  `T-180` is Hiroaki Hosono’s closed form, at `V3/C3`. The six upper bounds are the
  manifest’s integer-grid witnesses; `T-443` gives $s(k^2 - 7) = k$ at these $k$, and
  the manifest holds no packing below $k$ at any of the six counts.
- **Every claim is strictly below its upper bound and strictly above the standing lower
  bound.**
- **The issue’s “previous” column, as facts.** At 833, 891, 892, 952 and 953 it is
  `T-458`’s value, and the stated increases are the exact differences.
  At 832 it is $28.931751402$, a row of the table of #1290
  (`lower_bounds_dec16/best.csv` at `c2621e8`, read here).
  `main` holds no such row: #1290’s rows beyond the corpus were closed without replay.
  Against that row the increase is $0.002262798$ as stated; against what `main` holds it
  is $0.0377$. `NOTICE.md` at the second commit states both baselines and cites pull
  request #1381, the triage of this issue (finding F3).
- **`T-441`** also holds $28.9674$ at 833; `T-458`’s value is the larger.

## The General Statement, Re-Derived

**Verified here.** The derivation below was written into the frozen plan before
`proof.md` was opened, and `r1379_theorem.py` checks it in `Fraction` arithmetic.

Take $w = 4$ and $\beta = 0.0103$. Then $W = k - 25.44$ and $M = 1.0103k - 25.44$, so
$x = eM$ runs over $0 < x \le 0.015(1.0103k - 25.44)$ exactly when $0 < e \le 0.015$.
The claim follows from the note’s implication if, for every integer $k \ge 32$,

$$T_1(k) = C - (k - 13.864)M > 0 \qquad\text{and}\qquad T_2(k) = M^2 - D \ge 0,$$

because then $2eC - e^2D > 2(k - 13.864)x - x^2 \ge d - \sigma$.

- **Both are affine in $k$.** In $T_1$ the $(1 + \beta)k^2$ terms of $\beta A + WS$ and
  of $(k - 13.864)M$ cancel.
  In $T_2$, $M^2 - D = 2\beta W(k - S) + \beta^2(k^2 - A) - 2(0.708\beta)^2V$, where
  $k - S$ is constant and $k^2 - A$ and $V$ are affine.
  The checker confirms a zero second difference for each.
- **Values at $k = 32$ and slopes.** With the note’s reserve ($J_0$ intercept 31),
  $T_1(32) = 68221060008195566943/(3.125 \times 10^{22}) = 0.0021830739\ldots$, with
  slope $0.3188739713\ldots$. With intercept $31.06575$, $T_1(32) = 0.0028602989\ldots$.
  $T_2(32) = 1.9387444051\ldots$, with slope $0.2879491564\ldots$. So the general
  statement holds with either reserve.
- **The guard** at $e = 0.015$ needs $\beta > 0.010107136$; $\beta = 0.0103$ leaves
  $6027/31250000$. The other hypotheses hold from $k = 32$: $2a_0 + 2w = 29.44$.
- **Strictness.** $T_1 > 0$ is strict and $e > 0$, so equality is allowed in
  $d \le \sigma + 2(k - 13.864)x - x^2$, and $x$ may equal its upper limit because the
  note allows $e = 0.015$. The strict conclusion is the note’s: lower $e$ slightly and
  dilate the centres.

**The source’s proof is the same derivation** (verified by reading).
It writes $P = 2C$, so its first slack is $2T_1$; `check.py` prints
$89384341258195566943/15625000000000000000000$ for it, exactly twice the value above,
and the same $T_2$. It also checks three guards the note does not state.
Two follow from $e \le 0.015$ and $\beta \le 0.014$, and the third, $W > (1 + 1/w)/2$,
is not needed (finding F4).

**Boundary cases, evaluated directly against the note’s inequality:**

| Case | Result |
| --- | --- |
| $k = 32$, $x$ at its limit $0.103344$ | largest $d$ allowed is 10; margin positive |
| $x$ at its limit, $k = 32$ to $400$ | largest $d$ is 21 at $k = 42$, 201 at $k = 100$, 4,361 at $k = 400$; least margin $0.229$, at $k = 55$ |
| $k = 31$ in place of 32 | **rejected**: $T_1(31) = -0.3160$ |
| $13.863$ in place of $13.864$ | **rejected**: $T_1(32) = -0.0040$ |
| $\beta = 0.0101$ | **rejected**: the guard fails at $e = 0.015$ |

So $k \ge 32$ and $13.864$ are tight for this choice of $w$ and $\beta$: the slack at
$k = 32$ is $0.002$.

### The Two Rows

**Verified here.** With $x = (d - \sigma)/(2(k - a))$ the hypothesis of the general
statement is equivalent to $d - \sigma \le 4(a - 13.864)(k - a)$. Since $\sigma > 7$,
the range gives $d - \sigma < (k - a)/r$, so $1/r \le 4(a - 13.864)$ suffices.
The range condition follows from $x < 1/(2r)$ once $0.015M \ge 1/(2r)$ at the first $k$.

| Row | $1/r \le 4(a - 13.864)$ | $0.015M(k_0) \ge 1/(2r)$ | Pairs to $k = 400$ | Failures |
| --- | --- | --- | ---: | ---: |
| a ($k_0 = 32$) | $1/5 \le 28/125$ | $0.103344 \ge 0.1$ | 14,760 | 0 |
| b ($k_0 = 42$) | $1/2 \le 63/125$ | $0.254889 \ge 0.25$ | 37,067 | 0 |

Ends of the ranges, against `T-458`’s bound $k - (d - \sigma)/(2(k - 14))$:

| $k$ | Row | $d$ | $x$ | Limit on $x$ | Bound | `T-458`’s bound | `T-458`’s largest $d$ |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 | a | 8 | 0.026742 | 0.103344 | 31.973258157 | 31.973139304 | 10 |
| 32 | a | 10 | 0.082052 | 0.103344 | 31.917948422 | 31.917583748 | 10 |
| 34 | a | 11 | 0.098780 | 0.133653 | 33.901220492 | outside its range | 10 |
| 42 | b | 8 | 0.017261 | 0.254889 | 41.982738574 | 41.982732410 | 11 |
| 42 | b | 21 | 0.249321 | 0.254889 | 41.750678596 | outside its range | 11 |
| 100 | b | 50 | 0.249779 | 1.133850 | 99.750220991 | outside its range | 21 |

- **Against `T-458`.** On the common range each row’s bound is strictly larger, since
  $a < 14$. Row a’s range equals `T-458`’s at $k = 32$ and $33$ and is wider from
  $k = 34$. Row b reaches $d = 21$ at $k = 42$, where `T-458` stops at 11.
- **Inside the corpus.** Only $k = 32$ is below 1,024: row a gives
  $s(1016) > 31.973258\ldots$, $s(1015) > 31.945603\ldots$ and
  $s(1014) > 31.917948\ldots$.
- **Negative controls on the rows:** row b from $k = 41$ is **rejected** at $d = 20$
  ($x = 0.24004$ against a limit of $0.23973$); row a with $r = 4$ is **rejected** at
  $k = 32$, $d = 11$; row b with $a = 13.98$ is **rejected** at $k = 42$, $d = 21$.

## The Six Bounds

**Verified here.** `r1379_theorem.py witness` takes each row of `bounds.csv`, sets
$e = (k - L)/M$, tests every hypothesis of the note and evaluates
$2eC - e^2D - (d - \sigma)$ exactly.

| $n$ | $k$ | $d$ | $w$ | $\beta$ | $L$ | $e$ | Guard slack | Margin $\times 10^9$ | Margin with reserve 31 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 832 | 29 | 9 | 3.01 | 0.012578 | 28.9340142 | 0.013426 | $1.5 \times 10^{-7}$ | 3,069 | $-1.9 \times 10^{-5}$ |
| 833 | 29 | 8 | 3.20 | 0.011070 | 28.9676771 | 0.006905 | $1.9 \times 10^{-7}$ | 1,708 | $-8.3 \times 10^{-6}$ |
| 891 | 30 | 9 | 3.43 | 0.010964 | 29.9385699 | 0.011253 | $2.1 \times 10^{-7}$ | 3,233 | $-1.3 \times 10^{-5}$ |
| 892 | 30 | 8 | 3.62 | 0.009738 | 29.9698862 | 0.005756 | $2.2 \times 10^{-7}$ | 2,171 | $-5.2 \times 10^{-6}$ |
| 952 | 31 | 9 | 3.86 | 0.009686 | 30.9424512 | 0.009591 | $1.5 \times 10^{-7}$ | 3,749 | $-8.5 \times 10^{-6}$ |
| 953 | 31 | 8 | 4.02 | 0.008725 | 30.9717737 | 0.004858 | $8.9 \times 10^{-8}$ | 1,670 | $-3.9 \times 10^{-6}$ |

- **All six are certified** with the reserve $31.06575 + (k - 29)G_0$, and the six
  margins are the ones `proof.md` and `check.py` state, to the unit.
- **Decimals.** Each decimal in the issue is the rational witness itself:
  $144670071/5000000$, $289676771/10^7$, $299385699/10^7$, $149849431/5000000$,
  $2417379/78125$ and $309717737/10^7$. Nothing is rounded, so there is no direction to
  get wrong, and the strict inequality is proved at exactly the stated value.
- **Control.** Each side raised by $10^{-5}$ is **rejected**, six of six, with margins
  near $-3 \times 10^{-4}$. A row with $w = 3.79$ at $k = 29$ is **rejected** by
  $2a_0 + 2w \le k$.
- **The uncollected budget.** The source’s second program sums the costs of Sections 4
  to 7 before collecting coefficients, with the exact line integral.
  Recomputed from this packet’s aggregates, the six margins $\times 10^9$ are 3,072,
  1,709, 3,235, 2,172, 3,750 and 1,671, equal to what it prints.

## The Source’s Programs

**Verified by reading, then run.** Both were read in full before anything ran: each
reads `bounds.csv` beside it, and `board_check.py` reads the board given as an argument;
neither opens a network connection or writes a file.
They were run from the extracted first commit under `env -i` with CPython 3.14.7,
`-I -B`, no credentials.

| Program | Exit | Wall | Last line |
| --- | ---: | ---: | --- |
| `check.py` | 0 | 0.10 s | `PASS six endpoints and uniform arithmetic` |
| `board_check.py` | 0 | 0.45 s | `PASS reference totals for k=29..34 and six direct budgets` |

The printed slacks equal this lane’s frozen receipt as exact fractions, and the twelve
printed margins equal this lane’s to the unit (`out/source-comparison.json`). The issue
is right that the two programs share authorship, formulas and witnesses.
They are not independent of each other; this lane’s checkers are independent of both.

## Findings

None is blocking. The weightiest first.

**F7, note: row b is only partly above what `main` holds.** The frozen plan compared the
claims with `T-458` and not with `T-180`, Hosono’s closed form $a(N)$ for every
non-square $N \ge 49$. A comparison made after the findings were frozen, with this
repository’s evaluator of $a(N)$, for $k \le 400$:

| Statement | Pairs $(k, d)$ | Above $a(k^2 - d)$ | Where it stops being above |
| --- | ---: | ---: | --- |
| row a | 14,760 | 14,760 | nowhere in the range |
| row b | 37,067 | 22,430 | $d = 15$ of 21 at $k = 42$; 33 of 50 at $k = 100$; 124 of 200 at $k = 400$ |
| general statement, best $x$ | 554,058 | 22,592 | about $d = 0.31k$; past $d$ of about $k/2$ it is below $\sqrt{n}$ too |

“From $k/6$ to $k/2$” is true of the inequality.
As a description of what is new it overstates: the contraction bound is the best one
`main` would hold only up to $d$ of about $0.31k$. Row a, and `T-458`’s own range inside
it, stay above `T-180` throughout.

The other findings:

- **F1, note: the six bounds need the reserve $31.06575$.** With the note’s 31 every row
  fails, and the largest seven-place sides this lane’s searches certify are 28.9340135,
  28.9676768, 29.9385695, 29.9698860, 30.9424510 and 30.9717735, each below its claim.
  That is a float search, not a proof that no parameters exist.
  The stronger reserve is sound (see
  [Board Aggregates, Recomputed](#board-aggregates-recomputed)).
- **F2, note: the claims sit at the reach of the inequality.** Along the guard boundary,
  with $31.06575$, the largest seven-place sides found are 28.9340143, 28.9676771,
  29.9385700, 29.9698862, 30.9424513 and 30.9717737: the claim itself at 833, 892 and
  953, and one unit above it at 832, 891 and 952.
- **F3, note: two baselines at 832**, as set out under
  [Standing Values](#standing-values-on-main-and-the-gain-of-each-claim).
- **F6, note: the input is the inequality, which `T-458`’s record does not state.** Both
  claims use it for parameters `T-458` did not use, inside the hypotheses the 1352
  review audited.
- **F4, minor: an unneeded guard.** The source requires $W > (1 + 1/w)/2$. The term it
  protects is a valid lower bound of either sign, so the note does not need it.
  Every row meets it.
- **F5, minor, outside this issue:** `devtools.assemble_n1024_lower_bounds` still labels
  `T-180` as `V0/C1`; `results.yaml` has it at `V3/C3`.

## Controls and Things That Did Not Go to Plan

**Controls.** Every planned control behaved as planned (`out/theorem.json`,
`out/witness.json`, `out/board-aggregates.json`):

- **`T-458` reproduced.** Given `T-458`’s parameters ($w = 4$, $\beta = 0.010$, reserve
  31), the checker returns the three exact fractions of the 1352 receipt for
  $P(32) \approx 121.5508$, $\Delta P \approx 97.0713$ and $\Delta^2 P \approx 20.2829$;
  the five margins of the note’s table (147, 124, 70, 292 and 177 $\times 10^{-6}$); and
  no failure on the 12,270 pairs of `T-458`’s range to $k = 400$.
- **Nine negative controls rejected**, as quoted in the sections above.
- **One exploratory control:** with $0.99x^2$ in place of $x^2$ the direct evaluation
  still passes to $k = 2000$, so the coefficient 1 is not tight.
  No finding.

**Deviations** (`frozen/findings.txt`, `frozen/findings-addendum.txt`):

- **D1.** The blind prediction: this lane’s frozen grid search reached the claim at four
  counts, passed it by one unit at 891, and stopped three units of the seventh place
  short at 952. The claim at 952 was investigated before it was accepted: the source’s
  row is certified exactly, and a boundary search written afterwards reaches 30.9424513.
- **D2.** `r1379_followup.py` was written after the checkers were frozen.
  Its first run looped without bound and was stopped after about 10 CPU-minutes.
- **D3.** The direct evaluation of the two rows used the weaker reserve, 31.
- **D4.** `r1379_t180.py` and finding F7 came after the findings were frozen, and are
  kept in an addendum with their own digests.

**Cost:** about 17 CPU-minutes in all, against a budget of 2 CPU-hours.
No computation reached the 30-minute stop.

## What Was Not Checked

- **The two inputs.** Sections 2 to 8 of de Winter’s note were not re-audited, and the
  side-23 enumeration behind `T-443` was not rerun.
  A defect in either would carry to every claim here.
- **A search for better parameters is not a proof of optimality.** F1 and F2 report what
  two float searches found.
- **$k > 400$ by direct evaluation.** Every $k$ is covered by the affine argument; the
  direct evaluations are a cross-check to $k = 400$ ($k = 2000$ for one control).
- **`T-180` beyond 1,024.** F7 uses this repository’s evaluator of the closed form at
  counts above the range it is used for elsewhere; the closed form is stated for every
  non-square $N \ge 49$.
- **Who `cyanseek` is.** The account gives no other name.

## Questions for the Owner

1. **Credit.** The source asks for “cyanseek, after Joost de Winter and Poojan
   Vachharajani”. `T-458` is credited to de Winter after Vachharajani.
   How is a three-name line recorded, for an account that gives no other name?
2. **Evidence class.** The arithmetic is exact and was replayed by independent checkers.
   The inequality it rests on is a prose proof audited once (`T-458`, `V3/C2`). Do the
   new statements take `V3/C2` by inheritance, and what counts as their confirmation?
3. **Is the general statement recorded as a family?** As a result of its own, as an
   extension beside `T-458`, or not at all?
   If it is, F7 bears on its scope: row a, row b, or row b cut where it stops exceeding
   `T-180`.
4. **Are the five small gains recorded?** They are $3.7 \times 10^{-6}$ to
   $2.0 \times 10^{-5}$ over `T-458`, from the same measure and inequality with other
   parameters. The report-order rule records a later report that is stronger than the
   last; whether a gain of this size, at the reach of the method, is a result of its own
   is not decided here.
5. **The bound at 832.** It is new against `main` by $0.0377$ and against the unreplayed
   row of #1290 by $0.0023$. Which comparison does the record state?
6. **The input inequality.** Two reports now rest on Section 7 of the note beyond
   `T-458`’s registered consequences.
   Should the inequality be stated on the record in its own right?

## Custody and Packet

The packet is
[`packing/resources/web/cyanseek-1379-review-2026-12-23/`](../../../packing/resources/web/cyanseek-1379-review-2026-12-23/README.md):
the frozen plan and controls, three programs, the receipts and the digests of each
freeze. Inputs it pins and does not keep:

- **de Winter’s note:** `eight_deletions_dec20/SquareMath-Eight-Deletions.tex` at
  `JoostdeWinter/square-packing@f3e1105391d6`, SHA-256
  `ee5673298a370d37a50c21318c471f1757e743cf6e8b7319972a4c8829d0fc41`.
- **Vachharajani’s board:** `k2minus7-family/board/incumbent.board.json` at
  `pj-mathematician/square-packing-proofs@e544dcb0c196`, SHA-256
  `923dac7316257cad3248797fb6646a9b252202c57d8a1011e7e0d46c343fc3e8`.
- **Reused from `main`, in place:** `cleanroom_1331.py` of the 1331 packet, SHA-256
  `b94dc6e0ef48cfa8cb27f64b39dc5c432fb9900da4248c2d1daafe4014c55082`, for the side-23
  decoding only; and `out/cleanroom_audit.json` of the 1352 packet, SHA-256
  `48445524c86fe3183507d48f77f3e9062c0bed2f54fb4f0c14deba1a2ad92253`, for the three
  fractions of `T-458`’s quadratic.
  The 1351 and 1344 packets’ checkers address other methods and were not used.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
