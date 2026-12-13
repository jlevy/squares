---
type: is
id: is-01m9pr6ryknk7ktv56g20jxqch
title: "Import Joost de Winter: s(199) <= 14.613209875632, 1.48e-3 below T-285, an arrangement apparently new (#1218)"
kind: task
status: in_progress
priority: 2
version: 9
delegate: intake-2026-12-13
labels:
  - result-import
dependencies: []
parent_id: is-01m9pr5dtw637pszqr5yva7z0k
hold: null
hold_until: null
created_at: 2026-12-13T03:47:37.043Z
updated_at: 2026-12-13T10:40:50.386Z
started_at: 2026-12-13T03:49:10.217Z
---
Issue 1218 (account JoostdeWinter, 2026-12-12T07:14Z). attachments/upper-199.zip. Source JoostdeWinter/square-packing, head 97eaa74bf7f18730136682ca3f39b1ca7aecb27d at the 2026-12-13 sweep. Triage pending (stage 1), epic think-gvta.

## Notes

2026-12-13 lane t1213e (intake pass think-gvta, stage 1 triage of #1218, read-only; nothing of the source executed)

**Pin.** JoostdeWinter/square-packing at 97eaa74bf7f18730136682ca3f39b1ca7aecb27d (head at this read). attachments/upper-199.zip first committed in 6cf4004fd0134c38809ec2080f0bc08d8da4ddbc (2026-12-12T07:10:52Z, 3 min 15 s before the issue at 07:14:07Z), unchanged through the head. Zip: Git blob 1ef4daa975f0605018375393972e4ab94cae79a9, 103,028 bytes, SHA-256 0b33180f6f05cd8bd71261af43420074743bdf9199e91792da7957ee933f93e8 (= attachments/SHA256SUMS). 30 members plus SHA256SUMS; all 30 lines match. Key members (bytes, SHA-256):
- rational/n199.cert 73,957, 5907f8c6b2a086ddafe7961e67e834c9586885ecba37e26ce42e0ecf7bd63293
- witnesses/n-199.yaml 107,619, 0addbdd5707545c6eb18b7692e43aa14cff2ac932329a1a85c9c58c861c864db (Witness/v2 with envelope, id W-de-winter-n199-diagonal)
- algebraic/n199.json 18,547, 78c5a6f029da8d1976fcfb716dc37388fa35227c94574eca8371ece7acf6cf45
- side-polynomial.json 7,475, e08d3a6431cc4401e56f07a9cc47a2e7b63d3294da03d3e29d2dac10fe3126f2 (89 coefficients, degree 88)
- compare.py 3,582, b8bba19dd02916dba495a2c4d559db6de881f16b2cd7e6081c86358be68e7e7c; minimal.py 3,775, a4395db6cac2b34893bce594b9fcb5a85c2b05a320d423bf5a27ee754cc472e7
- verify_cert.py, verify_cert2.py, check.py, freecheck.py, system261.py: byte-identical to #1214's n210 copies (think-ujbp)
- inputs/n199.yaml = main's packing/witnesses/known-best/n-199.yaml byte for byte (blob 863843639c932c4a60d78f891b1effa416850f85); inputs/witness.schema.yaml = main's witness schema byte for byte; inputs/kaggle199.json 329, 5036aa50…c986; inputs/donors.json 56,665, 84c66817…daed; inputs/comparison.json 665, 6b087d61…bae4 (T-285 first-contact factor 1)
- LICENSE (repo) MIT, Joost de Winter; LICENSE-Evan-Daniel.txt MIT notice.

**Claims.** (1) n199-rational-certificate: s(199) <= 14.613209875632 (24 places 14.613209875631443615196639), 0.00147998 below T-285 and below T-285 contracted to first contact. (2) n199-algebraic-degree-88: an algebraic packing slightly below the rational side, 17 equations of degree <= 5 with an isolating box; its side the unique root in (14.61320987563144361, 14.61320987563144362) of an irreducible degree-88 polynomial; no separate bound claimed. Statements, not claims: 2.785854E-12 below the archived Kaggle figure 14.613209875634229… (team OigaZhDn), "consistent with a refinement of the same arrangement"; no optimality, no leaderboard rank, no priority for the arrangement; keep T-285's credits (Daniel, Özden, de Winter); GPT-6.3 Astra (OpenAI). Commit trailer names Claude Opus 5.5.

**Register map (exact arithmetic on stated sides).** 199: both lanes T-285 exact (denominator 10^110), 14.6146898532835806 / 14.614689853284; house since 2026-11-21; nothing pending below. New side (denominator 10^84) is 1.47997765213696e-3 below T-285 exact; 12- and 24-place ceilings equal the issue's prints. 12-place prints differ, so think-fwa9 restatement ruling does not reach it. Option D: T-285's own margin 0 at 199 (de-winter-s199-upper-bound-2026-11-09 measure/contraction-n199-own.json) and 1.361469e-99 through its L step (contraction-n172-base-own.json); gain is ~1.09e96 times the larger. New result under option D whatever measure_identity says. Orientation tally of the two witness files (decides nothing): house 143 axis-parallel + 56 turned (classes 32, 8, 16 singles); #1218 144 + 55 (39, 2, 14 singles), which points to a different arrangement, not a re-solve. Algebraic interval ends 1.5613e-73 below the rational side.

**Report order at 199 (devtools.intake_ledger reasoning).** Start at main 0c7c343063: T-285 in both lanes; no Göbel member (n <= 324). Open reports with an upper bound at 199: #1218 only. #1223 (09:53:36Z, think-1jzh): local minimality, no frontier change requested; its 199 input (local-minima-22.zip main/algebraic/n199.json) is #1218's algebraic/n199.json byte for byte and its n199-206/n199.json has the same 89 coefficients, so its 199 claim is about #1218's algebraic configuration (not T-285's quintic one) and depends on this import. Kaggle OigaZhDn: #938 comment 6751180855 (kenaznia-doga, 2026-11-09T20:53:05Z) prints 14.6132098756, no packing; the record holds that print as information (#938 notes, T-284, upper-bounds-938-20261109/sources.yaml). The 50-place 14.61320987563422946923132169163935433368544896605341 is the author's inputs/kaggle199.json ("dec10-baselines.json … earlier search"); its first 20 decimals match the Kaggle per-puzzle table (notebook v28, retrieved 2026-11-11, submitted 2026-10-31 15:51:55 UTC) retained in packing/resources/web/ono-issue984-2026-11-14/source/runs/2026-11-11_fable-5.2/evidence/kaggle_per_puzzle_check.md. Claim is 2.7858540347e-12 below the 50-place figure and 3.144e-11 above the 10-place print (undecided at that print). Side-only, no packing: no report (as the ledgers of #938, #1005 at 292 and #1015-#1020 at 127 read such entries). Ledger verdict: #1218 recorded against T-285; other_items: the OigaZhDn entry (no report, context) and #1223 (no new upper bound). No owner question from report order.

**Priced validation plan.**
- Stage 2 retain (~1 agent-hour): packet of the zip's data members (cert, witness, algebraic system, polynomial, inputs, README/ISSUE/PROOF, SHA256SUMS, licences); programs retained (MIT) or pinned by digest.
- Clean-room decision without the author's code: the frozen r1214 checker, packing/resources/web/de-winter-1214-review-2026-12-12/programs/r1214_check.py (stdlib, `TANGENT_CERT CENTRE_BASIS_YAML EXPECTED_N OUT DECIMAL...`), 18 s at 210; r1214_controls.py 184 s. About 4 CPU-minutes at 199.
- Maintained routes (stage 4 replay): packing-witness verify / sqpack rational witness verifier and the independent rational corner checker, positive plus duplicate and outside controls, and sharp controls. T-285's equivalent replay: 35.39 route CPU s for 3 jobs. About 1-2 CPU-minutes.
- devtools.measure_identity against T-285 (seconds): re-certification or new arrangement (the tally says new).
- devtools.contraction_margin: not needed to decide option D (existing receipts bound T-285's margin at 0 and 1.361469e-99 against a 1.48e-3 gain). If the packet wants its own receipt: `--n 199 'T-285=packet:de-winter-s199-upper-bound-2026-11-09' --against '#1218=…'` ~33 CPU s (as contraction-n199.json) and the new certificate's own margin ~26 s; about 1 CPU-minute. An l-base comparison is undefined unless #1218 is itself an L step on a 172 base.
- Algebraic claim: devtools.check_exact_side_minpoly `irreducible` and `isolate --rational` on side-polynomial.json (degree 88; seconds), independent of the author's SymPy. That its root is the side of a feasible packing needs algebraic/n199.json decided: the author's check.py/freecheck.py (the #1214 review replayed the same programs in about 8 s for six runs) or a maintained Krawczyk route (sqpack.promote.krawczyk) adapted to the system261 format, a W7 slice if wanted. The rational bound does not rest on it.
- Adoption (house rule, stage 5): if registered and validated, it is the new house at 199 and both strong generators' regularization runs in the adopting PR; unpriced here (T-285's adoption on 21 November ran them at 199).
- Total CPU for a complete stage 4 replay: under 10 CPU-minutes, well under any cap; no validation bead needed.

**Draft significance.** S3: a new best bound at 199, 1.48e-3 below the house, by what the witness structure suggests is a different arrangement; in line with T-284 (2.88e-3, S3), T-317 (1.79e-3 at 210, S3) and T-390 (>1e-3, S3). Not S4: no new technique, no lower bound or optimum. A side-only Kaggle score at the same value since 31 October is not a report and does not change the score, but the owner may weigh it.

**Open for the owner / author.** (a) Which donor seeded the packing (donors.json at 199: the record's T-285 witness at 65d677ee, alexchilton, busyaprime, GeiserX, malyshevdanil, kirilltym), and so whether T-285's credits carry as the issue asks or the arrangement is credited afresh; (b) the bead title says "refinement of the same arrangement": the issue means the Kaggle OigaZhDn arrangement, not T-285's; (c) the OigaZhDn team as possible earlier finder of the same side (no packing): the record's rule gives it no credit; the owner may want it mentioned.

Acknowledgement draft (stage 1, not posted; post after the triage PR merges):

Thank you for this report. I've recorded the filing: an upper bound from an exact rational packing, $s(199) \le 14.613209875632$, with Joost de Winter named as author of the optimization and verification and GPT-6.3 Astra assistance as disclosed. It is pinned at `JoostdeWinter/square-packing@97eaa74`, where `attachments/upper-199.zip` was first committed in `6cf4004` and has not changed since: 103,028 bytes, SHA-256 `0b33180f…93e8`, as `attachments/SHA256SUMS` lists. Inside it are `rational/n199.cert` (73,957 bytes, `5907f8c6…3293`), `witnesses/n-199.yaml` (107,619 bytes, `0addbdd5…64db`), `algebraic/n199.json` (18,547 bytes, `78c5a6f0…cf45`) and `side-polynomial.json` (7,475 bytes, `e08d3a64…26f2`), with `compare.py` (`b8bba19d…7e7c`) and the other checkers. All 30 lines of the folder's `SHA256SUMS` match.

At 199 the register holds `T-285` at 14.6146898532835806 as both its reported and its verified upper bound. The side in your certificate is about 1.480e-3 below T-285's exact side, as you say, and the T-285 values you quote match the register. T-285's certificate contracts by 0 on its own and by about 1.4e-99 through its L step, so the decrease is far larger than any padding the earlier packing carries. No other open report states an upper bound at 199. The algebraic packing is recorded as you state it, slightly below the rational side, with its side of degree 88 and no separate bound claimed. The local-minimality claim at 199 in #1223 uses this same algebraic file, so it will follow this import.

On the Kaggle comparison: the comment on #938 gives the team OigaZhDn entry as 14.6132098756 with no coordinates, and the 50-place figure comes from your `inputs/kaggle199.json`. This record does not count a side without a packing as a report, so the entry is noted for context and does not change the order of reports at 199.

One question would help with credit. The issue asks to keep T-285's credits, but the README describes a donor bank that also holds public Kaggle and GeiserX layouts, and the witness file's tilted squares, 39 of them sharing one orientation, are not grouped as T-285's are. Which packing did this search start from?

Nothing has been checked here yet. None of the programs has been run, the files were read only to pin them and compare the stated sides, and the bound is not in the register. The import is tracked on think-8u9i. A mathematical review comes first: an exact check of the certificate in both of its forms with this project's own checkers, a comparison with T-285 square by square, and a check of the degree-88 polynomial and its root. I'll follow up here when it reports.

[Intake record](https://github.com/jlevy/squares/blob/main/packing/campaign/result-requests.yaml)


---
_Generated by [Claude Code](https://claude.ai/code)_

Stage 4 review (lane r1218, 2026-12-13): bound ACCEPTED, ten findings all notes, S3 confirmed. Clean-room decision of both data forms (19,701 pairs by two methods; wall slack exactly 1e-74). measure_identity: a NEW arrangement (no symmetry match with T-285, T-284, T-174, T-127, T-116, T-098, T-056; nearest T-116/T-127 at 5.21); option D does not arise. Degree-88 polynomial irreducible, one root in the interval. Review PR #1232. Owner questions: credit for the arrangement; option D settled by identity?; rungs given the shared system family (Claude co-author trailer on 6cf4004); does a filing from JoostdeWinter bear on the #1198/#1214 account question; record the algebraic side like T-371?; retention (MIT root, Evan Daniel's MIT verifiers). Draft follow-up reply to the author (post after #1232 merges): scratchpad replies/1218-review.md, three questions (start packing, Kaggle 50 places, tools).

2026-12-13 ~08:30Z: author answered the #1218 review (issuecomment-7668974791): donors T-285 and malyshevdanil's Kaggle notebook; no unique donor; withdraws the request to keep T-285 credits automatically and leaves classification to the record; 50-place OigaZhDn figure sourced to the ccjjllt/squares bcf08841 leaderboard snapshot. Recorded in result-requests.yaml notes. Owner still decides credit/classification.
