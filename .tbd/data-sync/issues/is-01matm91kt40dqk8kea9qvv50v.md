---
type: is
id: is-01matm91kt40dqk8kea9qvv50v
title: "Import Hakkush-07: c*(k) <= min{k - 4, ceil(25 k^(3/8)) - 2} for every k >= 24 from a 556-tile certificate below side 24, a Lean D(k) <= 18000 k^(3/8) for k >= 10^32 with c*(k) = Theta(k^(3/8)), and the limit points of D(k)/k^(3/8) a closed interval without hypothesis (5debee2; owner decides import or read) (no issue)"
kind: task
status: in_progress
priority: 2
version: 4
delegate: lane-u-1227
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T02:11:36.698Z
updated_at: 2026-12-27T02:14:50.426Z
started_at: 2026-12-27T02:11:40.268Z
---
A result in a watched repository with no issue, found by the sweep of 27 December 2026 (main 8df48af792) and opened by lane-u-1227 under think-sy2r (the 27 December intake pass). The runbook's disposition is an import bead, then a packet at the head, or a read if the owner decides there is nothing to import (Intake Sources, watched repositories; stage 0). Nothing on GitHub reports it. Nothing has been retained, built, checked or run. The watch read in packing/campaign/intake-watch.yaml names this bead.

Source: Hakkush-07/square-packing at 5debee2a3b81029fbfd02e76bcaa2fa7701f902f (13:47:40Z on 26 December 2026, "reorganization", by Hakkush-07, that is Hakan Karakuş). It is one commit past the eded2dc read (#1447, think-qpaz), and `git ls-remote` still showed it as the head at 01:59:28Z on 27 December. It changes 141 files, adding 7,295 lines and removing 2,170. It splits results/square-packing.md into docs/square-packing.md, finite-square-packing.md, grid-deficiency.md and adding-squares.md, and moves the other results pages to docs/. Most of its text restates results this source showed by eded2dc, which think-c2ve (6e51f3b to e00f2f5), think-unl7, think-s786, think-6vw5 and think-qpaz hold. Licences, by the README: Apache-2.0 for the Lean source and scripts, CC BY 4.0 for the papers and documents. The grid-deficiency certificates adapt the Squares Project atlas under CC BY 4.0, and their README credits the atlas data to the squares project. AI statement, by the README: "ChatGPT assisted in developing the mathematical arguments. Codex assisted with the Lean formalization."

New in 5debee2, as the source states it and not checked:

1. A Lean upper bound of order k^(3/8) for unrestricted packings, and the two-sided growth law. The new file SquarePacking/Deficiency/Asymptotics.lean (blob 23c53eac, 2,758 bytes) has two theorems. `packingDeficiency_three_eighths_upper` states D(k) <= 18000 k^(3/8) for 10000^8 <= k, that is k >= 10^32. `cStar_three_eighths_theta` states c*(k) =Theta(k^(3/8)), pairing that bound with Karakuş's lower half (A-014). The bound 18000 k^(3/8) for four-orientation packings was already in results/orientations.md at eded2dc, line 422 (`CompressionAngles.four_witness`, from 6e51f3b, think-c2ve). What is new is its statement for D(k) through D(k) <= k^2 - n, and the Theta theorem. docs/grid-deficiency.md, line 151: "Lean proves both directions of the growth law c*(k)=Theta(k^{3/8})". verification/Axioms.lean lists propext, Classical.choice and Quot.sound for both theorems.
2. The limit points of D(k)/k^(3/8) form exactly the closed interval [liminf, limsup], with no hypothesis (`Coefficients.normalized_deficiency_limit_points`). At eded2dc the interval theorem of e00f2f5 (think-c2ve) took the upper bound as a hypothesis: "given boundedness above from Ryu" (results/square-packing.md, line 172). 5debee2 supplies that hypothesis from 1 (docs/grid-deficiency.md, lines 223 and 233).
3. A linear upper bound that holds for every k >= 24. docs/grid-deficiency.md, lines 93 to 98: "556 tiles below side 24 give D(24) <= 20. The reusable corner then gives c*(k) <= F(k) <= 20+k-24 for k >= 24. Together with Hosono's uniform upper bound, Theorem 1, this gives c*(k) <= min{k-4, ceil(25k^{3/8})-2} (k >= 24)". The page calls the linear part "Lean and computation". It rests on two things. The corner envelope c*(k+r) - c*(k) <= F(r+1) (Steps/Envelope.lean, from e00f2f5, think-c2ve) takes geometric hypotheses that Z3 checks. verification/external/grid-deficiency/data/556.txt (blob 230eae5b, 556 lines) is a rational certificate that 556 tiles fit strictly below side 24, checked by the source's integer Python checker. It is adapted from malyshevdanil's packing as the Squares Project atlas draws it.

Compiled from results cited elsewhere and from the record's own values, with no new value at any count:
- Tables of c*(k) for k = 1 to 25 and of K(d), the least side from which s(k^2 - d) = k always holds, for d = 1 to 13. They link squaremath.org case pages and issues 1142, 1368, 1399, 1405, 1416, 1444 and 1450. Four rows are marked as resting on reported equalities at 12, 30, 43 and 248 (line 76). K(d) <= ceil((23/2) d^(8/3)) restates A-046's deletion bound.
- verification/external/grid-deficiency/data/ adds rational certificates at 344, 382, 465, 510, 556 and 604. Each claims only that n tiles fit strictly below k = 19, 20, 22, 23, 24 and 25 respectively. They regularize the project's own house drawings: five by Sergio Fernández Rubio and the 556 by malyshevdanil. The project's hosted witness manifest (corpus/n-325-1024/witnesses/v1, manifest.json sha256 f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5, fetched 27 December) gives the standing sides 18.990734035766387, 19.986581714338037, 21.990521508335807, 22.997127694778307, 23.995464334032818 and 24.991476561092. Each certificate's k is above its standing side, so none is an upper bound below the register and none is a routine import.
- The rows c*(k) >= 9 for k >= 32 and K(9) <= 32 cite asa.jp's squares-k2-minus-9 at fe374ed5898e. The source's docs/verification.md calls that a 26 December revision "starting at 32, improving on 34 in the original announcement (#1450)". That is #1450's subject (think-o9hf, owner decision 22), and the unread comment of 26 December on #1450 may report the same revision.
- Not for import here: cube results (s3(k^3 - 9) = k for k >= 11, s3(k^3 - 10) = k for k >= 16, s3(k^3 - 11) = k for k >= 32, each given cited planar inputs, and an unconditional cubic c*_3(k) = O(k^(11/8))). Cubes are outside the 2D record, as the wand125 read of 11 December and Q-026 say.

Against the record on main 8df48af792 (the registers of PRs 1335 to 1338):
- asymptotic-waste-bounds.yaml would hold 1 and 3, in deficiency_upper_bounds or pending_intake. Those rows hold Fang (A-017, A-020), Ryu (A-018, A-021 to A-023), Daniel (A-019, and the Lean O(k^(2/5)) bound pending as A-034) and Hosono (A-024, ceil(25 K^(3/8)) - 2 for every K >= 2, smaller than 18000 k^(3/8) everywhere). A-046 (think-c2ve) holds e00f2f5's coefficient bounds as manuscript claims, the upper one included, and the explicit deletion bound. No row holds 2, a Lean statement of the order k^(3/8) upper bound, or c*(k) <= k - 4. The lower half of 1 is A-014. By the register's formulas at k = 24, A-019 gives 4 ceil(sqrt 41) - 1 = 27 and A-020 gives ceil(sqrt 768) = 28, against k - 4 = 20. Against A-017 (k - 1 - F(k)), k - 4 is smaller exactly where Fang's F(k) < 3. Triage should fix where 3 leads among A-017 to A-024.
- general-theorems.yaml holds none of the three. G-009 (Arslanov, T-517) is a composition law whose note gives c*(k) <= k - 1 for k >= 12, and G-007 is the L-border step, which gives c*(k + 1) <= c*(k) + 2. Bound 3 is of the first kind, and the corner envelope it uses of the second.
- open-questions.yaml: Q-010 asks whether c*(k)/k^(3/8) converges, and 2 is the structure the source proves toward it. The page's own open questions match Q-010 to Q-012, and its question on s(58) matches Q-014.

Questions for the owner, none decided:
- Kind: import 1 to 3 as new rows, as evidence on rows the registers hold (A-014, A-024, A-046, G-009), or as a read only. 1 and 2 are Lean corollaries of results that think-c2ve holds unreviewed, so they may follow its disposition.
- Rung: nothing is built here. Each theorem depends on the four-orientation construction (6e51f3b) or on the envelope (e00f2f5), and both are held unreviewed. 3 also rests on a Z3 check and a Python check outside Lean, which is close to owner decision 20's question about coverage checkers.
- Credit: Hakan Karakuş, with ChatGPT and Codex disclosed. The 556 packing is malyshevdanil's, and the atlas data is credited to the Squares Project. Hosono for the min with A-024.
- Licence: Apache-2.0 and CC BY 4.0. The certificates are CC BY 4.0 adaptations of the project's own atlas.
- The asymptotics register's scope: does a Lean bound with a threshold of 10^32 and a constant above Hosono's earn a deficiency_upper_bounds row? Does a bound from k = 24 belong there or in general-theorems.yaml?

blocked_on: none

## Notes

2026-12-27 02:14Z (lane-u-1227): stage 0 only. Watch read committed on the local branch lane-u-1227 as 362fe29ccf (packing/campaign/intake-watch.yaml, read_through 5debee2a3b81, bead think-kp2d); not pushed, the coordinator merges. No triage entry, as there is no issue; no packet, no registration. From packing/ on that branch: packing-validate --records passed (54 of 54 steps of the tier, 101.5 s wall), check_requests and check_bead_tree exit 0. Owed: the owner's disposition (import rows, evidence, or a read only) and then a packet at 5debee2 if imported. Items 1 and 2 may follow think-c2ve, which lane-r-1227 holds today.
