---
type: is
id: is-01m8tja9a6pf753eb1pvf6drvv
title: "Import Michael Lingzhi Li: s(26) = (7 + 3 sqrt 2)/2 exact value, with s(26) >= 28/5, 279/50 and 1113/200 (issue 1114)"
kind: task
status: open
priority: 1
version: 4
delegate: null
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: blocked
hold_until: null
created_at: 2026-12-02T05:05:56.549Z
updated_at: 2026-12-25T06:41:53.613Z
started_at: 2026-12-10T21:36:45.178Z
---
Stage 1-2 triage of jlevy/squares issue 1114 (MichaelLLi, opened 2026-11-27, one author comment of 2026-11-27T19:39:50Z). Facts only; no verdict.

**Kind.** Exact value (a new lower half) and three lower bounds, all at n = 26.

**Claim map (the issue's four claims).**
1. s(26) = (7 + 3 sqrt 2)/2, about 5.62132: new lower half; the upper half is Friedman's packing of 1997, which the record holds.
2. s(26) >= 28/5, proved in strict form.
3. s(26) >= 279/50, proved in strict form.
4. s(26) >= 1113/200, proved in strict form.
Claims 2 to 4 are by a simpler argument and do not depend on claim 1, by the issue.
Method: thirty marks on a board [0, L]^2, every unit square having a mark within 99999/200000 of its centre in its own frame's maximum norm; four marks unowned; 13,755 cases for 27,405 sets up to the half turn. Claims 2 to 4: every case excluded on the board of side L. Claim 1: board of side 28107/5000; 13,704 cases excluded, 51 handled by a lemma on 15 squares of the known packing (docs/LEMMA.md) and a monotonicity lemma (docs/EXACT_VALUE.md).

**Source pin.** MichaelLLi/packing-26-unit-squares at 62c2534d67872d16757482f12a92a4a87c42ed75 (tag claim-2026-11-26), which the comment says stays the claim's pin. The comment of 27 November names tag replay-complete-2026-11-27, which resolves to commit 00d2fe1acda53e1fc4da3621fb60673efae3a2f0 (tag object 8d8669ec). The head on 2026-12-02 was 23f8aac3dac08d53ded8e7d563c2901c3f3829a0, six commits after the pin; the two after the replay tag add a manuscript, "The smallest square containing 26 unit squares" (45333fb), and a statement on human review (23f8aac). Other tags: facts-complete-2026-11-27 (24beace), trees-complete-2026-11-27.

**Licence.** MIT (LICENSE at the pin, copyright 2026 Michael Lingzhi Li).

**Registered results it refines or depends on.**
- T-233: s(26) >= 1111/200 = 5.555, Hosono's fine-net certificate, the verified lower bound at 26 (V3/C3). All four claims are above it.
- The upper bound (7 + 3 sqrt 2)/2 at 26, Friedman's, held by the case record (frontier/n-026.md).
- Earlier lower bounds at 26: T-105, T-068.

**What the author's comment adds (read into the entry).** All 13,704 exclusion facts and 51 tree facts compiled in Lean, none failed; s26 and packs_26_iff with no hypothesis; axioms propext, Classical.choice, Quot.sound and 14,113 native_decide axioms; the replay command passed for 13,704 excluded cases and 51 side cases; three defects of the replay command corrected, none in a certificate or a checker by the comment.

**What stage 3-4 needs.**
- Retain: the repository at the claim pin and at the replay-complete commit. Not in the repository: the exclusion certificates (regenerated, about 50 GB per board, compared by SHA-256 with data/cases_<board>.csv), the tree certificates of nine cases (several GB; the author offers a data release), and the compiled Lean fact files (about 84 GB).
- Replay costs by the issue: claims 2 to 4, scripts/reproduce_board.sh s565, s558, s560 at 28.0, 29.7 and 69.6 CPU-hours; claim 1, scripts/reproduce_exact_value.py --all at about 82 CPU-hours; the Lean project without the facts builds in 43 minutes on two threads; tests/negative_control.py for the controls. The cost of compiling the 13,755 facts is not stated.
- Review: the lemma (docs/LEMMA.md), the monotonicity lemma, the piece rule (docs/PIECES_SPEC.md, six cases), the mark property, the case reduction, and the Lean statements in lean/Final/S26.lean. The issue's own "Not done": no human check; native_decide trusts the Lean compiler; checker_fast has a known defect and is not counted; all programs by models of one family; two side propositions of the lemma file have gaps and are not used.
- Estimated compute: about 209 CPU-hours for the four boards together; two of the four runs (69.6 and about 82 CPU-hours) are each above the 40 CPU-hour item cap.
- The stage 4 blind review is think-i6g0 (another lane's).

**Owner questions visible at triage (not decided here).**
- Budget: the claim 1 replay and the 28/5 board each exceed the 40 CPU-hour item cap.
- Which revision is retained and cited: the filing pin, the replay-complete tag, or both; and whether the manuscript added afterwards enters.
- Whether claims 2 to 4 are recorded as results of their own beside the exact value.
- Whether to ask the author for the data release of the nine tree certificates and the compiled facts.
- What a third-party rebuild of 14,113 native_decide facts would take, and whether it is required for the rungs.

Request entry: packing/campaign/result-requests.yaml, issue 1114, triage pending.

## Notes

2 December 2026, lane tri1202. Stage 1 triage recorded: the request entry for issue 1114 is in draft pull request 1118 (branch claude/intake-2026-12-02-triage, eb3400bb2f) with triage pending. Nothing is retained, replayed or registered yet. An acknowledgement is drafted, not posted, for the coordinator. Next: stage 2 retention at the pin named above.

2026-12-25 lane-d-1225 (think-x8t4, stalled-bead dispositions of the intake pass of 25 December 2026, epic think-sy2r; read against main 7bbc704904): Waits on the owner: #1114's ask of 11 December 2026 (issuecomment-7627651359), whether the two-stage producer build earns T-384's exact value V3 under the rule for producer builds, queued for the owner since the re-review of 11 December. The review of 16 December (think-h94p) lists the owner's other questions on it. Checked today: no answer from the owner on GitHub (no comment but the project's own since then) or in the record. Listed in lane d's owner-decision list for the coordinator. Nothing here runs until then. The claim of antigravity-coordinator, an ended coordinator session of an earlier pass (no update since 10 December), is released and the bead held, so it names no one acting while it waits.
