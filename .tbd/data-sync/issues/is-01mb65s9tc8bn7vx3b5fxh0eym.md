---
type: is
id: is-01mb65s9tc8bn7vx3b5fxh0eym
title: "Import Hakan Karakuş: covering a square with unit squares, C(L) = Theta(L^(3/5) Delta^(2/5)) and three ranges below an integer, sharp coefficient 20/3^(3/5), strict enlargement of order k^(3/5), and C ~ W away from integers, in Lean; bears on Q-008 and G-021 (Hakkush-07/square-packing 098ae007992d; owner decides import or read) (no issue)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-31T13:49:13.932Z
updated_at: 2026-12-31T13:49:13.932Z
---
Import bead for what Hakan Karakuş's watched repository Hakkush-07/square-packing holds at 098ae007992d0569d616e00ca7e20a57f3987fcb (12:57:14Z on 31 December 2026, "square covering", one commit past the 6628225 read; 396 files, +44,436/-193) that no issue reports. Found by lane-w098 on the watch read of 31 December 2026 (think-layt, under think-pinx). Unclaimed. Nothing here is registered, retained, built or run; every statement below is as the source states it, read and not checked.

Why a bead and not a read alone: the subject is covering a square with unit squares, not packing, but the record holds that problem as an adjacent one, in G-021 (general-theorems.yaml: best valid bound C(x) <= (16 sqrt 2 + 38) x^{5/8}, Wang-Dong-Li 2016, "no valid O(x^{3/5}) proof for covering waste C(x) is on record") and in the open question Q-008 (open-questions.yaml: is C(x) = O(x^{3/5}) for all x, and is C(x) = Theta(W(x)) away from integers, for instance at k + 1/2). The source cites "The Squares Project, Asymptotic Frontier, Q-008 and A-051" and "A-047 and Q-008", and claims both halves of Q-008 with Lean proofs. If the claims stand, G-021's statement and Q-008's status are out of date.

Claims at the head (papers/covering-a-square-with-unit-squares.tex, papers/the-leading-cost-of-covering-a-square.tex, both "working manuscript", each "prepared with AI assistance"; 335 new Lean files, SquarePacking/SquareCovering.lean and 334 under SquarePacking/SquareCovering/). N(L) is the fewest closed unit squares covering [0,L]^2 (free rotation, overlap and overhang allowed), C(L) = N(L) - L^2, Delta = ceil(L) - L:
1. Covering, order (paper 1, Theorem 1; Lean profile_theta): uniformly for large nonintegral L, C(L) is of order L Delta for Delta <= L^{-5/8}, L^{6/11} Delta^{3/11} for L^{-5/8} <= Delta <= L^{-3/7}, and L^{3/5} Delta^{2/5} for L^{-3/7} <= Delta < 1.
2. Covering, three orientations (paper 1, Theorem 2; Lean three_orientation_upper, excess_three_fifths_upper): C(L) <= C^(3)(L) << min{L Delta, max(sqrt L, L^{3/5} Delta^{2/5})}; in Lean C_b(L) <= 614400 L^{3/5} for every L >= 1 and every budget of at least three orientations. This is Q-008's first half. C(k + 1/2) and Pi(k) - k^2 are of order k^{3/5}, where Pi(k) = min over eps > 0 of N(k + eps); the source says this "rules out the square-root prediction of Karabash and Soifer" (Lean extra_not_sqrt).
3. Covering, sharp coefficient (paper 2, Theorem "Sharp excess"; Lean sharp_upper, sharp_lower, sharp_relative, sharp_additive): C(L) = K L^{3/5} Delta^{2/5} + o(L^{3/5}) with K = 20/3^{3/5} = 10.345637..., and C(L)/(L^{3/5} Delta^{2/5}) -> K when Delta L^{3/7} -> infinity; in Lean C(L) <= K L^{3/5} Delta^{2/5} + 10^13 L^{11/20} for every L >= 1.
4. Covering, inverse law (paper 2, Theorem "Inverse law"; Lean side_additive, deletion_bounds, few_deletions): S(n), the largest side n tiles cover, has sqrt n - S(n) = min{r, (K/2) t} + o(n^{-1/5}); S(n) = k iff k^2 <= n < Pi(k); with k^2 - m tiles, k^{3/8} <= m <= k, the unused area is of order max{(km)^{3/11}, k^{1/5} m^{2/5}}.
5. Covering against packing (paper 2, section 8; Lean excess_le_waste, waste_le_excess, half_integer_comparison, fraction_comparison, relative_comparison, inverse_square_contrast, grid_thresholds, extra_equivalent_area): C and W are within constant factors away from integers (Q-008's second half); W(k + r_k) ~ C(k + r_k) ~ K (1 - r)^{2/5} k^{3/5} for r_k -> r in (0,1); W(L) ~ min{2 k r_k + r_k^2, C(L)} when (1 - r_k) k^{3/7} -> infinity; at L = k + k^{-2} the waste is 2/k + k^{-4} while C(L) ~ K k^{3/5}; Pi(k) - k^2 ~ K k^{3/5} ~ 2k (s(k^2+1) - k) ~ s(k^2+m)^2 - k^2 for every eventually positive m = o(k^{3/5}).

What is about packing, and what main holds: the packing halves of item 5 are not new. s(k^2+1) - k ~ A k^{-2/5} with A = 10/3^{3/5} = K/2 is a consequence listed in A-047 (issue 1491, review-audited, pin 67b915f), and s(k^2+1)^2 - k^2 ~ 2A k^{3/5} = (20/3^{3/5}) k^{3/5} is that statement times s(k^2+1) + k ~ 2k. The source proves it by citing its own earlier paper The first extra square and the waste transition and its Lean first_extra_limit and critical_count_limit (SquarePacking/WastedSpace/Transition.lean, not changed by this commit); the review of issue 1491 on main names first_extra_limit, sublinear_extra_limit and critical_count_limit. W(k + r) ~ K (1 - r)^{2/5} k^{3/5} is A-047's fixed-fraction limit. The commit states no new or changed bound on s(n), W(x) or c*(k).

Also in the commit: two Python checks under verification/external/square-covering/ (three_angles.py, blocks.py), which the source's README says "cannot certify a complete cover, a whole range of parameters or a lower bound"; and 34 changed Lean files under SquarePacking/WastedSpace/SharpWaste/ (+422/-189), generalized so the covering proof can reuse them. The watch read of 098ae00 in packing/campaign/intake-watch.yaml says what changed there and why no pinned statement moves.

Owed: the owner's disposition. Either an import (a packet at 098ae00, a stage 4 review of the two manuscripts, and then G-021 and Q-008 revised), or a read only, if covering results stay outside what the record imports. Overlaps: think-mbrl (67b915f's unreported claims, which include "bounded savings for square covering measures", a different sense of covering: weights on tiles in a packing), think-hxer (the Lean build behind A-047, whose statements item 5 uses), think-6eev and think-is5b (issue 1505).
