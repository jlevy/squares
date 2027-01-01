---
type: is
id: is-01mb8s25dw217jeexsdhrwzbks
title: "Import Hakan Karakuş: two-sided rectangle waste, nu(a,b) < ab - K(Delta(a) + Delta(b)) for every fixed K and all large real a, b, and ab - nu(a,b) >= c min{T, T^(3/8)} for all a, b > 0, in Lean; claims Q-009 (Hakkush-07/square-packing da42491d5415) (#1543)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2027-01-01T14:04:36.156Z
updated_at: 2027-01-01T14:04:36.156Z
---
Import bead for jlevy/squares issue 1543 (opened 13:27:17Z on 1 January 2027 by Hakkush-07, Hakan Karakuş): "Two-sided rectangle waste without Nagamochi's Lemma 1 (Q-009)". Unclaimed. Entered in packing/campaign/result-requests.yaml at triage pending; nothing is registered, retained, built or run here, and every statement below is as the source states it, read and not checked.

Source pin, as the issue asks: Hakkush-07/square-packing at da42491d5415c590f08bab2ddeb1d154b51b87f9 ("rectangle waste and new findings", 13:00:45Z on 1 January 2027, one commit past 098ae00). Lean: SquarePacking/WastedSpace/TwoSided.lean (new in this commit, 207 lines), with SquarePacking/Deficiency/StrictRectangle.lean (new) for the strict count. Proof outline: docs/wasted-space.md, section "Two-sided rectangle waste". The issue gives no manuscript for this claim.

Definitions, as the issue gives them: nu(a,b) is the largest number of unit squares that fit, with arbitrary rotations, in some rectangle of width x < a and height y < b, both strict; Delta(t) = t + 1 - ceil(t), so Delta(k) = 1 at integers.

Claims:
1. Q-009, affirmatively: nu(a,b) < ab - Delta(a) - Delta(b) for all sufficiently large real a, b (Lean strict_rectangle_sum: there is B with the inequality for all a, b >= B). No numerical cutoff; "It leaves open whether K=1 works for every a,b >= 2."
2. Any fixed multiple: for every fixed K > 0, nu(a,b) < ab - K(Delta(a) + Delta(b)) for all sufficiently large real a, b, with no restriction on the aspect ratio (Lean strict_rectangle_arbitrary_multiple).
3. Uniform bound: for an absolute c > 0 and all real a, b > 0, ab - nu(a,b) >= c min{T, T^(3/8)}, T = max{b Delta(a), a Delta(b)} (Lean two_sided_rectangle_waste).
Also in the same Lean file and not in the issue: strict_width_waste (the one-direction bound, x < a and y <= b), strict_rectangle_integer_waste (at integer sides, c max(a,b)^(3/8)), strict_rectangle_small_defect (for T <= 1/2 the grid is optimal and the loss is exactly b Delta(a) + a Delta(b) - Delta(a) Delta(b)).

What main holds: Q-009 (open-questions.yaml, open_question, attributed to Hakan Karakuş 2026 section 7) asks exactly claim 1 and says "the general two-sided sum bound for real (a, b) remains open". G-001 / T-083: nu(a,b) < ab - max(Delta(a), Delta(b)) for a, b >= 3 (strip measure). G-024 / T-427: nu <= ab - 7 for integers a, b >= 14. E-001: Nagamochi's Lemma 1 is false (T-085), Theorem 1 at full strength (T-007) unproved. On the integer diagonal k^2 - nu(k,k) = c*(k) + 1, which A-014, A-049 and A-054 bound below by a multiple of k^(3/8).

The issue's own statements: "Please credit Hakan Karakuş. I used ChatGPT and Codex in developing the argument and formalizing it in Lean. Independent review is welcome." It says the producer's CI run 53142014397 covers theorem signatures and axiom checks; not read here.

Owed: stage 1 triage (class, claim map, priced validation), then retention at the pin and the owner's decision on how Q-009 is revised and whether an A-row, a general theorem or a register entry records it. The class, the rung and the credit are the owner's.
