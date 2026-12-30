---
type: is
id: is-01mb2g9vhfqm565pjy2fbqex83
title: "Intake #1506: three-phase bounds c max(k^(3/8), k^(6/11) delta^(3/11), k^(3/5) delta^(2/5)) <= W_2(k - delta) <= C max(...) with explicit constants (Xingchen Li, lixc21/square-packing 4070f3c, Lean 4); Q-004, Q-005, Q-010"
kind: task
status: in_progress
priority: 2
version: 8
delegate: coord-agy-1230
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
child_order_hints:
  - is-01mb2mxhwe1n5kxr93cj9tnj4d
hold: null
hold_until: null
created_at: 2026-12-30T03:36:04.399Z
updated_at: 2026-12-30T05:19:47.343Z
started_at: 2026-12-30T03:36:29.598Z
---

## Notes

2026-12-30 (coord-1225, from lane-bo-1230's proposal). The coordinator dropped b919db5654 before the merge: result-import.md removes a watch read once a packet pins that commit, and li-1506-2026-12-30 pins 4070f3c, the repository's only commit (owner question 9 is answered by the runbook). The lane's commits are now bbc9c6a444 and 41eb9dff52 (the release record, b75e060884 before the drop), merged into claude/determined-rubin-yjfy2a as 88dfacafba over main's PR 1507 merge 8341927b10. The coordinator opened the Stage 4 review bead think-o8tz, as think-is5b for #1505 (owner question 2's review half); 333d4f5270 names it in A-051 to A-054, #1506's entry, Q-004, Q-005 and Q-010. Owner question 8 (Q-010's "If both hold") was fixed by PR 1507 (B5). The build of the Lean library stays here and waits on the owner's go-ahead, since it runs the source's programs. The acknowledgement (bo-ack-1506.md) waits on this slice's merge.

## What was done

Lane BO of the intake pass of 30 December 2026 (lane-bo-1230, under think-sy2r and
coord-1225) triaged jlevy/squares#1506 (Xingchen Li, "Three-phase bounds for
W_2(k - delta) across (0, 1/2] with explicit constants (Q-004, Q-005, Q-010, and
intermediate phase): registration request", opened 2026-12-30T02:53:36Z, labelled intake,
no comments when read) on branch `lane-bo-1230`, from 7bd814c602 (draft PR 1507's head):

- bbc9c6a444 intake(think-ihae): retain #1506 at 4070f3c and hold it as pending intake
  A-051 to A-054
- b919db5654 intake-watch: read lixc21/square-packing through 4070f3c (think-ihae)
- b75e060884 intake(think-ihae): the no-public-change record for #1506's entry

Results in packing/campaign/result-requests.yaml, none registered, all queued on
think-ihae:

- `three-phase-theorem-lean`: c_lb G(k, delta) <= W(k - delta) <= C_ub G(k, delta) for
  every k >= 2 and 0 < delta <= 1/2, G = max(k^{3/8}, k^{6/11} delta^{3/11},
  k^{3/5} delta^{2/5}), c_lb = 8.2251e-171, C_ub = 2e24. Pending intake A-051.
- `three-phase-theorem-manuscript`: the same with c = 10^-20 and C = 10^6, not in Lean.
  A-051.
- `intermediate-phase`: Theta(k^{6/11} delta^{3/11}) on [k^{-5/8}, k^{-3/7}], Karakuş's
  proposed profile. A reading of A-051.
- `q004-half-integer-lower`: W(k + 1/2) >= 2^{-2/5} c_lb k^{3/5} for every k >= 1
  (manuscript 10^-20). Pending intake A-052.
- `q005-three-fifths-upper`: W(x) <= 10^6 x^{3/5} for every x >= 1 (manuscript only);
  Lean W(k - delta) <= C_ub k^{3/5} for 0 < delta <= 1/2. Pending intake A-053.
- `q010-three-eighths-deficiency-lower`: W(k - delta) >= c_phase1 k^{3/8}, c_phase1 =
  2.5248e-93, and the manuscript's c*(k) >= 5e-19 k^{3/8}. Pending intake A-054.

Packet: packing/resources/web/li-1506-2026-12-30/ (31 files, 3,318,793 bytes, every file
at the pin but .gitignore, plus receipts/lean-closure.json). Bibliography key
`[Li three-phase wasted area Lean 2026-12-30]`, its README entry and one unresolved census
span. Q-004, Q-005 and Q-010 note the rows; no status changed.

## The Lean statements, read only

Nothing from the repository was built or run.

- `Packing L`: a Finset of `UnitSquare` (centre, real angle), each open region inside
  [0, L]^2, pairwise disjoint. `wastedArea P = L^2 - card`, `minWastedArea L = sInf` over
  packings (docstring "W₂(L)"). This is the record's unrestricted W and A-024's model.
  The record's W_2 is two-orientation waste (A-045, A-048), so the source's W_2 is the
  record's W.
- `main_three_phase_theorem (k : ℕ) (hk : 2 ≤ k) (δ : ℝ) (hδ0 : 0 < δ) (hδ1 : δ ≤ 1/2)`:
  `c_lb * threePhaseEnvelope k δ ≤ minWastedArea (k - δ) ∧ minWastedArea (k - δ) ≤ C_ub * threePhaseEnvelope k δ`.
  `main_three_phase_packing_theorem` states it per packing (∀ P lower, ∃ P upper), so
  the lower half does not rest on the sInf convention.
- Constants, computed exactly here from a transcription of their definitions:
  `c_lb = min(c_phase1/3, c_phase2, c_phase3) = c_phase3 = c_phase1/K0_phase3 ≈ 8.22509e-171`;
  `c_phase1 = 1/(1600 C_sob/c_floor + 256 C_def C_con + 1) ≈ 2.52485e-93`;
  `c_phase2 ≈ 4.51991e-117`; `K0_phase3 = 1/(16 C_AS c_phase1) ≈ 3.06969e77`;
  `C_ub = 2 * 10^24`. These match the issue. The Lean's intermediate constants differ
  from the manuscript's (C_loc = 5e7 and K1 = 84 against 2e7 and 4.1).
- Q-004: `minWastedArea_three_fifths_lb` at k + 1 and δ = 1/2 gives
  W(k + 1/2) >= 2^{-2/5} c_lb (k + 1)^{3/5} >= 2^{-2/5} c_lb k^{3/5} for every k >= 1;
  2^{-2/5} c_lb ≈ 6.23345e-171 is the best uniform constant the statements give (the
  ratio tends to it from above), and no more.
- Q-005: `explicit_three_fifths_ub` covers only δ ∈ (0, 1/2], so x ∈ [k - 1/2, k). The
  manuscript's W(x) <= 10^6 x^{3/5} for all x >= 1 is not stated in Lean. For k < 10^24
  the Lean upper bound uses the (k - 1)^2 grid; the grid meets C_ub G for every k up to
  about 10^38.
- Q-010: no Lean statement mentions c*(k), a deficiency or a limit. The manuscript's
  c*(k) := max{m : N(k - 0+) <= k^2 - m} = lim W(k - δ) is the record's D(k) = c*(k) + 1.
  The step, by reading: if k^2 - m squares fit below side k, they fit at some k - δ with
  δ <= 1/2, so k^2 - m <= (k - δ)^2 - c_phase1 k^{3/8} < k^2 - c_phase1 k^{3/8}; hence
  D(k) > c_phase1 k^{3/8} and c*(k) >= floor(c_phase1 k^{3/8}). With A-036's c*(k) >= 1
  (k >= 2), c*(k) >= (c_phase1/2) k^{3/8} for every k >= 2. floor(c_phase1 k^{3/8})
  reaches 1 at k ≈ 10^246.93 and 3 at 10^248.20.
- The manuscript's Corollary A.1(2), W(k + 1/2) >= 10^-20 k^{3/5} for every k >= 1, does
  not follow from c = 10^-20 alone: that gives 2^{-2/5} 10^-20 (k + 1)^{3/5}, whose ratio
  to 10^-20 k^{3/5} is 0.967 at k = 2 and tends to 0.758. It follows from the Phase III
  constant c_3 = c_1 k_0^{-9/40} ≈ 5.39e-20 (c_1 >= 5e-19, k_0 = 19,926), but the table
  states only c_3 >= 10^-20. Asked of the author in the draft.
- `devtools.lean_closure` (Git objects, root `SquarePacking`): 23 modules, 33,798 lines,
  2,448,249 bytes, Mathlib the only external root, nothing missing, no kernel-escape
  token. A text search finds no admit, #eval, elab, macro or opaque; the only options are
  maxHeartbeats (800,000 to 2,400,000). The library is two import chains (the lower
  bound's 15 modules and the upper bound's 5) that meet at Main; the longest path holds
  26,495 lines.
- The repository has no axioms file or verification script; the axiom list and the
  `lake build --wfail` outcome (5,798 jobs) are the issue's report.
- Provenance: 4070f3c is the repository's only commit (author date 01:26:56Z, committer
  03:15:06Z), 22 minutes after the issue opened at 02:53:36Z, yet the body names it. The
  REST API shows no edit history. Asked of the author.

## Validation

- Claim: the Lean 4.36.0 library at 4070f3c builds with `lake build --wfail SquarePacking`,
  `#print axioms` of main_three_phase_theorem, main_three_phase_packing_theorem,
  minWastedArea_three_fifths_lb, phase_I_lower_bound, explicit_three_fifths_ub and
  minWastedArea_three_fifths_ub gives [propext, Classical.choice, Quot.sound], and their
  statements are what A-051 to A-054 say.
- Run: in a clean container, toolchain `leanprover/lean4:v4.36.0`, `lake exe cache get`
  (Mathlib fc4f59e577feb1a4956671bc04ac18aaaf8cd842 by lake-manifest.json), then
  `lake build --wfail SquarePacking`, and a scratch file outside the package that imports
  `SquarePacking` and runs `#print axioms` on the six names above. Retain the build log
  and the axioms output in the packet or a review packet.
- Cost, an estimate: nothing was run. The issue reports 774 s wall for the 23 modules from
  a cached Mathlib on 12 logical cores with LEAN_NUM_THREADS=2 and `-j 2` in the
  lakefile. With at most two modules building at once (two chains), that is about 13 to
  52 CPU-minutes, and about the issue's 13 minutes wall if a core here is as fast, plus
  the toolchain install and the Mathlib cache fetch (several GB on disk). The issue's 14 GB
  is a virtual-memory limit per process, not a resident size.
- Budget status: held. The replay is above this lane's 30 CPU-minute cap and is a build
  of a source's Lean project, which an intake lane does not do; it is far inside the
  owner's 40 CPU-hour item cap.
- Done when: the build and axioms receipts are retained and A-051 to A-054 cite them; the
  stage 4 review is separate.

## Questions for the owner

1. **Registration.** Should A-051 to A-054 get results.yaml entries? This is the open
   think-kqi1 decision, as for A-047 to A-050; until then they stay pending intake.
2. **Review and build beads.** Should a stage 4 review bead (manuscript and statement
   audit, including the Corollary A.1(2) constant and the c*(k) step) and a build bead
   (the Validation block above) be opened? The lane opened neither.
3. **Credit and a profile.** The issue asks credit for Xingchen Li, with an affiliation
   (omitted by attribution.md) and an ORCID. There is no contributor profile, so the rows
   carry `authors` only. Should a profile be made, and should `credited_names` print him
   in full, as for Michael Lingzhi Li, since `Can Li: Li` already maps the bare surname
   and Jiamin Li is a T-496 author?
4. **Lineage.** The bibliography key is entered as `credits-project`, because the
   manuscript cites this project's Asymptotic Frontier page and frames its bounds against
   Q-004, Q-005 and Q-010. `independent` is the other reading. Which?
5. **Karakuş's proposed profile.** The record holds Karakuş's three-phase proposal only
   in his retained notes (docs/wasted-space.md, "Estimates under review", at 67b915f and
   5debee2), with no row. Should it get a row, and how should a registered intermediate
   phase share credit between the proposal and Li's proof?
6. **Q-010's effective half.** If A-054 holds, the explicit constant c_phase1/2 with
   k_0 = 2 answers Q-010's first half; the statement asks for an explicit c and k_0, and
   this is one, though vanishingly small. Should Q-010's status or wording change after
   review (no status was changed here)?
7. **Gerko's preprint.** The issue credits Gerko's 2611.01452v1, which #1470's entry pins
   and the record does not hold. Should it be imported?
8. **Q-010's existing sentence (review B5 of PR 1507).** "If both hold, the
   limiting-ratio part is answered" follows A-049 and A-050 but names the wrong pair; it
   should be A-049 and A-024. Left as lane BK wrote it.
9. **The watch read (commit b919db5654).** The brief asked for it, but
   result-import.md says a read naming a bead "is removed once a packet pins that
   commit", and li-1506-2026-12-30 pins 4070f3c in commit bbc9c6a444. The sweep's
   `_pinned_read_note` would report it removable at once. Drop the commit, or keep it?
10. **The acknowledgement.** The draft at
    /tmp/claude-0/s/284238112650/scratchpad/pass-1230/bo-ack-1506.md asks the author three
    questions for information only: the pin's timing, the Corollary A.1(2) constant, and
    build and axioms logs. Should they be kept?

blocked_on: owner

2026-12-30 05:2xZ (coord-1225): claim handed back. coord-agy-1230 claimed this bead at 04:56:44Z; coord-1225's notes update at 05:01:55Z, made before a sync, set the delegate back to coord-1225 without seeing that claim. This restores coord-agy-1230 and records where coord-1225's work stands, so one coordinator owns it. coord-1225's lane BO work (bbc9c6a444 and 41eb9dff52, merged as 88dfacafba), the review-bead naming 333d4f5270 (think-o8tz), and lane BQ's PR 1507 stage 7 records (2c1ada7794, acbfa9f558, 65a82ec1b9) are on branch claude/determined-rubin-yjfy2a over main 8341927b10, with no PR opened. One known defect: test_results_register.py::test_a_sources_credit_and_lineage_agree fails on bbc9c6a444's bibliography entry [Li three-phase wasted area Lean 2026-12-30] (lineage credits-project with no credit naming Levy). coord-1225 posts nothing on #1506 and opens no PR for it until the owner says which session takes it.
