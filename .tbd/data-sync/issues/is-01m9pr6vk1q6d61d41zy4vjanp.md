---
type: is
id: is-01m9pr6vk1q6d61d41zy4vjanp
title: "Import Joost de Winter: local minimality certificates for 22 algebraic packings below 325 (#1223)"
kind: task
status: in_progress
priority: 2
version: 8
delegate: intake-2026-12-13
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
created_at: 2026-12-13T03:47:39.745Z
updated_at: 2026-12-13T10:40:51.711Z
started_at: 2026-12-13T03:49:09.867Z
---
Issue 1223 (2026-12-12T09:53Z). attachments/local-minima-22.zip. Local statements; no frontier change requested. Source JoostdeWinter/square-packing, head 97eaa74bf7f18730136682ca3f39b1ca7aecb27d at the 2026-12-13 sweep. Triage pending (stage 1), epic think-gvta.

## Notes

2026-12-13T04:00Z, lane t1213d (stage 1 triage of #1223). Entered pending in result-requests.yaml at b336103975 on worktree-agent-a8dd02a077fc26044; nothing executed or reviewed.

Pin: JoostdeWinter/square-packing 97eaa74bf7f18730136682ca3f39b1ca7aecb27d; attachments/local-minima-22.zip = Git blob bd6483e49b84b8f1348ae7bcb7f5de605566b60e, 781,744 bytes, SHA-256 f27e99f8bcb9a23663fbc1c10ce1cd89a052edeb238549129e9973a60af23860, added by b09cd76 (09:50:34Z, 3 min 2 s before the issue), unchanged since; attachments/SHA256SUMS line 30 matches. 129 files, 2,550,519 bytes extracted; the archive's SHA256SUMS (11,131 bytes, cd18bda5...8781) lists 128, all match. Replay files: verify.py (2,946, 1b81ac7f...53e2), results.csv (2,240, 73f3208a...6a8c), main/lift.py, check.py, optimum.py, freecheck.py, 22 main/algebraic/nN.json (734,280 bytes), main/seeds, main/normal, n206/unrestricted206.py (8,614, fe18e714...6a26a) with n206/model206.json (= main/algebraic/n206.json), PROOF.md, PROOF175.md, n206/UNRESTRICTED206.md. No licence member; repository MIT.

Claims (result keys): local-minima-22 (body); n206-explicit-neighbourhood (body; 1e-9 centre, 1e-11 half-angle tangent); not in the issue, source: archive -> n55-n71-n304-side-polynomials (degree <= 318,176 / 41,984 / 121,776, unexpanded, not minimal), n55-six-function-minimax (|z - z*|_inf <= 9e-5, max >= S* + |z - z*|^2/40, model only), five-minimal-polynomials-rederived (175 d9, 262 d7 #1061; 199 d88 #1218; 206 d56 #1127; 267 d41 #639; no priority claimed). ISSUE-polynomials.md is an unfiled draft issue for the polynomials.

House map (results.csv 24-place upward side vs exact rational house on main 0c7c343063):
- Side equals the house (18): 127 T-341, 154 T-222, 175 T-267, 183 T-220, 211 T-188, 236 T-218, 241 T-182, 267 T-134 (house above print by 1.18e-19..1.68e-19, ~1e-20 relative); 298 T-390 (8.29e-19); 260 T-369 (~2.16e-21); 130, 270, 304, 307 T-369, 147 T-314, 262 T-319, 206 and 306 T-174 (agree within 1e-24). Side identity only: the inputs are contact models without coordinates, and none is a blob of either repository or a member of another source attachment.
- 199: input byte-identical to upper-199.zip's upper-199/algebraic/n199.json (6cf4004) = #1218's packing (14.613209875632), >= 1.4800e-3 below house T-285. #1218 is another lane's issue this pass.
- 210: input byte-identical to n210/algebraic/n210.json at 4336db05 (blob 72e42abd) = #1214's algebraic packing, 2.9771e-8 below T-370; pending on think-ujbp.
- 261: >= 1.8127e-11 below house T-351 (Evan Daniel, #1135); README: "a refinement in the lineage of issue 1135". No issue reports it.
- 303: >= 3.4816e-12 below house T-278 (Doğa Özden, #930); README silent. No issue reports it.
The archive's geometry replay reports 261 and 303 feasible, so both imply sides below the house; the issue requests no frontier change. Owner/import question: an upper bound, a restatement under the re-certification rule (devtools.contraction_margin against T-351's and T-278's certificates shrunk to first contact), or neither.

How the record holds it: restricted-optimality entries, no frontier move. T-364 (V3/C3, S2; f077f87 exact-sides-11.zip n261.zip, read 2026-12-06) = Xu's 261 at (15 + sqrt 337)/2, a different configuration. T-261 (V3/C1, S2, Evan Daniel's 233, matched-index) scope includes 127, 147, 175, 183, 260, 261, 267, 298 (configurations not compared). T-124 (V0/C0, S2) includes 183. Proposed register action: one new restricted-optimality entry with a scope over the counts it certifies, 206's neighbourhood stated in it; 199/210 after #1218/#1214's imports; 261/303 after the question above. Polynomials: evidence update on T-363 (55, 71 hold multivariate realizations only) or exact-side entries; 304 house (T-369) has no polynomial in the record.

Validation plan:
- `python3 -B verify.py` (all 22) and `python3 -B n206/unrestricted206.py`: Python >= 3.11 with assertions, standard library only. Source states no time: price with a timed `verify.py 175 206 261` at stage 4; expected minutes (estimate).
- `verify.py --all`: adds SymPy, NumPy, Node.js >= 18 (root_check.js), the 55/71/304 constructions; unpriced.
- Independent: nothing here decides these without the source's code. V-evand-gradec-py handles number fields of degree <= 4 under the matched-index convention; T-364's review checker is specific to Xu's 261. Clean-room = W7 slice: an exact/interval second-order sufficiency checker allowing contacts to open and independent rotations (including the lift from the reduced model), and an interval check of 206's explicit box.
- Blind stage 4 review of PROOF.md, PROOF175.md, UNRESTRICTED206.md (the author asks for review of the geometric reduction and the arithmetic checks).
Draft significance: S2 (as T-364, T-261, T-124); S3 arguable for 22 counts plus the explicit 206 box.

Acknowledgement draft (stage 1, not posted; post after the triage PR merges):

Thank you for this submission. I've recorded the filing: proofs that 22 algebraic packings, at 127, 130, 147, 154, 175, 183, 199, 206, 210, 211, 236, 241, 260, 261, 262, 267, 270, 298, 303, 304, 306 and 307, are local minima of the side when every square moves and rotates independently, with the explicit neighbourhood at 206, and GPT-6.3 Astra assistance as disclosed. It is pinned at `JoostdeWinter/square-packing@97eaa74`, `attachments/local-minima-22.zip` (781,744 bytes, SHA-256 `f27e99f8…3c60`), which matches the repository's `SHA256SUMS`, and all 128 lines of the archive's own `SHA256SUMS` match. The record also lists, as you state them, what the archive holds beyond the issue: the polynomials at 55, 71 and 304, the six-function bound at 55 and the five rederived minimal polynomials.

Against the register, by the sides in `results.csv`: at 18 of the counts the side agrees with the current best packing's to about 1e-19 or closer, so these are the packings on the case pages, and their credits stay as they are. Four are not: 199 and 210 are the packings of #1218 and #1214, which are still pending here, and at 261 and 303 the configurations lie about 1.8e-11 and 3.5e-12 below the current best packings, Evan Daniel's at 261 and Doğa Özden's at 303. You ask for no frontier change, and the record reads no bound into those two; it leaves them to the maintainer. It would help to know where the 261 and 303 configurations come from, and whether you mean either as an upper bound.

What will be checked: `verify.py` on all 22 and `n206/unrestricted206.py`, then a mathematical review of `PROOF.md`, `PROOF175.md` and `n206/UNRESTRICTED206.md`, with the geometric reduction and the arithmetic checks as you ask. The record holds local results like these as local-optimality entries that change no frontier value, as it did your proof for 261 of 2 December.

Nothing has been checked or run here yet, and nothing is in the register. The import is tracked on think-1jzh, and I'll follow up here when the review reports.

[Intake record](https://github.com/jlevy/squares/blob/main/packing/campaign/result-requests.yaml)

---
_Generated by [Claude Code](https://claude.ai/code)_

2026-12-13, lane r1223 (blind Stage 4 review of #1223) reported. Review: docs/project/reviews/review-2026-12-13-de-winter-1223-local-minima.md; packet packing/resources/web/de-winter-1223-review-2026-12-13/. Nothing found against the argument; 13 notes; S2 confirmed. Local minimality decided independently at 147, 154, 175, 183, 199, 206, 211, 241, 262, 306; eleven counts rest on the second-order argument (think-3yut); the 206 box is read and replayed (think-k9ui); 304 replayed only (think-usu0). F8: at 261 and 303 the configurations are below the registered best (T-351 by 1.8127e-11; T-278 by 3.4816e-12, only 7.96e-14 at first contact), with valid rational packings (certs/r1223-n261.cert, r1223-n303.cert) and one-to-one measure_identity refinements; within_margin false. The issue claims neither; recording and credit are the owner's decision after the author answers. Owner questions: record 261/303 and credit; V/C rungs for decided vs replayed counts; state the split in the restricted-optimality entry; a separate import for the polynomial claims (ISSUE-polynomials.md); retain inputs under MIT or pin only; accept S2. Reply draft: scratchpad replies/1223-review.md.

2026-12-13 08:19Z (edited 08:32Z): author answered the #1223 review (issuecomment-7668847129): asks to record 261 and 303 as refinements; 261 credit Evan Daniel's arrangement (T-351) refined by Joost de Winter; 303 keep T-278 credits (Daniel, Ozden) with refinement by de Winter, numerical start Alex Chilton's Kaggle notebook fault-line-dp-basin-hopping-lb-22-2620. 127's dropped lift.py edges carry zero load. Only 206 has an explicit neighbourhood. ISSUE-polynomials.md may be filed later. Recording is the owner's decision.
