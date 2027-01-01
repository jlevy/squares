---
type: is
id: is-01mb8s265w8w1wrbg5dv874w3c
title: "Import Hakan Karakuş: s_d(k^d - c) = k for large k in every fixed dimension d >= 2, the transfer c_d*(k) >= 1 + floor(a_d c_2*(k)), and rectangle deficiency eventually constant at fixed height, in Lean; asks to split Q-026 (Hakkush-07/square-packing da42491d5415) (#1544)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2027-01-01T14:04:36.923Z
updated_at: 2027-01-01T14:04:36.923Z
---
Import bead for jlevy/squares issue 1544 (opened 13:41:25Z on 1 January 2027 by Hakkush-07, Hakan Karakuş): "Split Q-026 and record the fixed-deletion proof for cubes". Unclaimed. Entered in packing/campaign/result-requests.yaml at triage pending; nothing is registered, retained, built or run here, and every statement below is as the source states it, read and not checked.

The issue is two things. A request about the record's structure: split Q-026 into two entries, as in section 8 of Evan Daniel's problem list, and have the cube entry "link the following proof as an external Lean formalization", since "higher-dimensional packing is outside the project's usual verification scope". And results, which it reports as proved. The split is the owner's to decide and is not decided by this bead's opening.

Source pin, as the issue gives it: Hakkush-07/square-packing at da42491d5415c590f08bab2ddeb1d154b51b87f9. The cube files are older than that commit: SquarePacking/HypercubePacking.lean last changed at f87a048 (12 December 2026) and HypercubePacking/OneDeletion.lean at 04a7ec6 (10 December); the manuscript papers/from-square-packing-to-hypercube-packing.pdf last changed at fb09846. The rectangle files (SquarePacking/Deficiency/Rectangle.lean and Rectangle/, 44 files) are new in da42491.

Claims:
1. Cubes, fixed deletions: for every fixed d >= 2 and c >= 0 there is K(d,c) with s_d(k^d - c) = k for every integer k >= K(d,c) (Lean minimumSide_pow_sub_eventually; manuscript "Theorem 2 and Corollary 15" as the issue cites them). The issue says d = 3 answers Daniel's cube question (CubesGridOptimal in vendor/evand/Sqpack/Conjectures.lean) and that for c = 1 it holds for every integer side at least two (minimumSide_pow_sub_one).
2. Transfer: c_d*(k) >= 1 + floor(a_d c_2*(k)) for k >= 2, a_d > 0 depending only on d (Lean cStar_transfer), and with the planar lower bound c_d*(k) = Omega_d(k^(3/8)) (Lean cStar_three_eighths in HypercubePacking, from Deficiency.cStar_three_eighths). "This settles the fixed-deletion question while leaving the sharp growth rate open for d >= 3." "The fixed-deletion theorem uses no external orientation certificates."
3. Rectangles: under Daniel's rectangle convention (gridOptimalRect_iff in Deficiency/Rectangle/Daniel.lean), for each fixed positive integer b the sequence a -> c_rect*(a,b) eventually becomes constant (Lean rectangleDeficiency_stabilizes, cStarRect_stabilizes). "Whether it is nondecreasing from the start remains open." "The rectangle monotonicity conjecture remains open."

Not in any issue, and held here until stage 1 says whether it is an import of its own: the same commit's new manuscript papers/sharp-grid-deficiency-in-rectangles (working manuscript, "AI-assisted manuscript") and 44 Lean files state that the rectangle deficiency is asymptotic to kappa m^(3/8), m = min(a,b), kappa = 32/18^(3/8) = 10.824872479..., uniformly in the aspect ratio; that shortening one side of a k x k grid costs asymptotically half of shortening both; and which side shortens first. By the source's own documents the sharp lower bound is in Lean, the matching upper limit takes one band of Hosono's construction as a hypothesis (HosonoBand), the two ratios also take the square upper estimate as one, and the order Theta(m^(3/8)) is in Lean without those inputs (rectangleDeficiency_three_eighths_theta, cStarRect_three_eighths_theta, upper constant 18000 for m >= 10000^8).

What main holds: Q-026 (open-questions.yaml, open_conjecture, attributed to Evan Daniel, problems.html section 8) is one entry with both questions; its current state already names this source's c_d*(k) >= 1 + floor(a_d c_2*(k)) and s_d(k^d - 1) = k as "unreviewed external commits" (79e7a2e) and s_3(k^3 - 7) = k for k >= 5 (a0a6adb), and says cubes and hypercubes are "outside this 2D repository's verification scope". G-024 / T-427 gives c*(a,b) >= 6 for integers a, b >= 14 under the strict-both-sides definition. A-014 is the planar c*(k) >= c k^(3/8) the transfer rests on. The watch reads of this repository at 74e4523, 04a7ec6, 79e7a2e and f87a048 described the hypercube work for the owner and imported none of it.

The issue's own statements: "Please credit Hakan Karakuş. I used ChatGPT and Codex in developing the arguments and formalizing them in Lean. Independent review is welcome."

Owed: stage 1 triage, and the owner's decisions: whether Q-026 is split; whether a cube result outside the record's scope is linked, registered or left; how the rectangle half of Q-026 is revised. The class, the rung and the credit are the owner's.
