# Review Plan for Issue 1402 (Frozen Before Any Checker Was Written)

Lane `lane-r1402`, bead `think-35ta`. Frozen 2026-12-23 UTC, about 23:05.

## What Is Under Review, and What Is Missing

Issue 1402 (`Tessera868`, 2026-12-23T22:37:37Z) claims four strict lower bounds,
$s(1012) > 31.863002$, $s(1013) > 31.890696$, $s(1014) > 31.918333$ and
$s(1015) > 31.945913$, and a uniform comparison of two parameter choices.
Its material is one GitHub attachment, `Tessera_Contraction_Proofs.zip` (stated SHA-256
`0fb6767b…fdb3c`). The session proxy refused it (HTTP 403) on the one attempt made, and
no other route is tried. **No file of the source has been read and none will be in this
review.** The subject is therefore the claim as the issue's text states it, measured
against what `main` holds. The four bounds rest on three changes to de Winter's
construction that the issue describes in one sentence each; without the notes none of the
three can be audited, so the four bounds cannot be verified here. The plan below is what
can be decided without the source.

## Inputs, All on `main`

- `T-443` (`V3/C3`): the periodic measure of mass $k^2 - \sigma$, $k \ge 22$.
- The inequality of Section 7 of de Winter's note behind `T-458` (`V3/C2`), as the 1379
  review states it: for integer $k \ge 29$, $w > 0$ with $2a_0 + 2w \le k$ ($a_0 = 10.72$),
  $0 < e \le 0.015$, $0 < \beta \le 0.014$ and
  $\beta > 0.0325/w + e(0.13 + 0.208\beta)$, the inequality $2eC - e^2D > d - \sigma$
  implies $s(k^2 - d) > k - eM$, with $C$, $D$, $M$, $W$ as written there.
- The line reserve $J_0 = 31.06575 + (k - 29)G_0$, confirmed from the board by the 1379
  review (`T-462`).
- `T-180` (`V3/C3` in `results.yaml`; bead `think-d68y` records that
  `devtools.assemble_n1024_lower_bounds` still labels it `V0/C1`).
- The published manifest of `corpus/n-325-1024/witnesses/v1` (SHA-256 `f99bcc1a…44e5`).
- The 1379 and 1352 packets' receipts, as comparison values only.

Neither input is re-audited.

## Checks

| Id | Question | Method |
| --- | --- | --- |
| K1 | The four counts and what `main` holds at each | $1012..1015 = 32^2 - 12..9$. Lower bounds: `T-180`'s $a(n)$ from the assembler; `T-458`'s family value $k - (d - \sigma)/(2(k - 14))$ where $d \le 10$; `T-462`'s row a and its general statement at the best $x$, where $x \le 0.103344$ allows it; each computed exactly or to 30 places with a stated rounding direction. Exact gain of each claim over the largest. Upper bounds from the manifest. |
| K2 | The issue's own comparison figures | The `T-180` column against the assembler. The two "fixed-parameter full `T-458`" values ($31.918073813363$, $31.945726213147$): find which $(w, \beta, J_0)$ of `T-458` or `T-462` reproduces them by solving $2eC - e^2D = d - \sigma$ for the smaller root. The sentence that `T-462`'s range does not reach 1012 or 1013. |
| K3 | How far `main`'s inequality reaches at $k = 32$, $d = 9..12$, inside its audited domain | A float search along the guard boundary over $w$, then an exact `Fraction` certificate of a six-place side. If a claim is at or below the reach, it is certified here outright from `main`'s inputs. If it is above, the difference is what the three unaudited changes must supply. Also the necessary condition for $d = 12$ and $d = 11$: the largest $x = eM$ the domain allows at $k = 32$. |
| K4 | Change (a), the trapezoid integral | Derived by the reviewer: with $h$ the unit trapezoid on $[a_0, k - a_0]$ with ramps $w$, and $F' = 1 - b - eh$, $\int h = W$, $\int h^2 = W - w/3$ and $\int h \circ F^{-1} = (1 - b - e)W + ew/3$. Checked symbolically (SymPy) and at rational sample points. Size of the largest gain this can give at the four counts, under the reviewer's reading that it replaces $W$ in the term $0.13 \cdot 1.015\,(W + 1 + 0.51/w)$. |
| K5 | Change (b), the inset $10.75$ and $e \le 0.05$ | Necessary condition from the 1352 review's Section 2: a preimage whose centre has $h > 0$ must lie in the central strip, which needs $(1/\sqrt2)/(1 - b - e) < a_0 - 10$. Exact thresholds for $a_0 = 10.72$ and $10.75$. Then a list, by reading the 1352 and 1379 reviews, of every other constant that depends on $e \le 0.015$ or on $a_0$; each is something the source must re-derive. Not a proof that the widened domain is sound. |
| K6 | Change (c), the matched-angle rule | Cannot be audited. State what the rule must satisfy, from Section 3 as the 1352 review has it: the rule is the prover's choice of an inscribed unit tile $Q$ for each packed tile $U$, so it must be defined and proved for every orientation $\phi \in [0, \pi/4]$ and every pair of ramp values at the centre, and every later use of $\phi - \theta$ (turning flux, chord shortening, shortened-chord midpoint, line mass) must be re-derived for the new rule. |
| K7 | Claim (d), the uniform comparison | With $B_p(k, x) = 2(x/M_p)C_p - (x/M_p)^2 D_p$ for $p = (w, \beta)$, under `main`'s inequality and the reserve $31.06575$: is $B_{(8,\,0.0061)} > B_{(4,\,0.0103)}$ for every integer $k \ge 42$ and $0 < x \le 0.015(1.0061k - 29.44)$? $B_8 - B_4 = x\,(P(k) - xQ(k))$ is linear in $x$ after division by $x$, so it suffices that $P(k) \ge 0$ and $P(k) - XQ(k) > 0$ at $X = 0.015M_8$; cleared of the positive denominators these are polynomials in $k$, decided for all real $k \ge 42$ by a Taylor shift with nonnegative coefficients or by exact real-root isolation. Also against `T-462`'s stated budget $2(k - 13.864)x - x^2$. Hypotheses of the inequality for $(8, 0.0061)$. Direct evaluation for $k = 42..400$. Where the comparison first holds (is 42 tight?). The source's "full budget" may be its own modified one; that reading cannot be tested. |
| K8 | A plausibility bracket for the four claims | Lower end: K3. Upper end: the same inequality with every rotation cost deleted (the turning-flux term, the chord-shortening line term and the $e$-part of the guard), $a_0 = 10.75$ and $e \le 0.05$: no change of the kind the issue describes can exceed it. A claim above the upper end would contradict the issue's own description; a claim inside the bracket is neither confirmed nor refuted. |
| K9 | Consistency | Each claim strictly below every standing upper bound at a count $m \ge n$ in the partition (monotonicity of $s$). Each claim above $\sqrt n$ and above `T-180`. The four claims increasing. The relation to issue 1399 ($s(k^2 - 8) = k$ for $k \ge 24$, pending): stated only. |

## Order

1. This plan, the controls and the issue as read are frozen with SHA-256 digests and
   pushed.
2. The checker `r1402_check.py` is written from the inequality as the 1379 review states
   it, without importing the 1379 packet's program, and frozen with its receipts.
3. Findings are frozen, then the review is written.

There is no source file to open at any step. If the attachment becomes readable by some
later lane, the items a with-source review must add are listed in the review.

## What Would Change the Verdict

- K3: a claim at or below the reach of `main`'s inequality is **verified here**.
- K8: a claim above the optimistic ceiling is a **finding against the claim**.
- K9: a claim at or above an upper bound is a **contradiction**.
- K7: a counterexample pair $(k, x)$ in the stated range **refutes** (d) in that reading.
- Otherwise the four bounds are **not checked**, and the review says what is needed.

## Budget

3 CPU-hours for the lane, no computation past 30 CPU-minutes, one core.
