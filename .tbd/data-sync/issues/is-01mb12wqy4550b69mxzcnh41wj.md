---
type: is
id: is-01mb12wqy4550b69mxzcnh41wj
title: "Intake of #1501: s(n)^2 >= min{(k+1)^2, n + 5} for k = 21..31 and 22 raised lower bounds to n = 1000 (de Winter, after Karakus)"
kind: task
status: closed
priority: 1
version: 9
delegate: lane-au-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T14:22:28.804Z
updated_at: 2026-12-30T02:28:19.945Z
started_at: 2026-12-29T14:22:44.496Z
closed_at: 2026-12-30T02:28:19.945Z
close_reason: "PR 1504 merged as 6bccd857cf on 30 December; stage 7 posted at 02:26-02:28Z after the site check (11,589 of 11,589): the #1500 and #1501 replies and closes of 29 December are recorded in the requests record by this PR (lane BD)."
resolution: null
duplicate_of: null
---
Issue #1501 by JoostdeWinter, opened 2026-12-29T13:38:03Z: for every k from 6 to 31, a square of side at most sqrt(k^2 + 6) holds at most k^2 unit squares; more strongly s(n)^2 >= min{(k + 1)^2, n + 5} for k^2 < n < (k + 1)^2. Karakus (Five units above the area bound, Corollary 2) proved k = 6..20 and k >= 610; the cases k = 21..31 are new. Of the 24 values Karakus's method leaves open there, 5 rest on earlier lower bounds (#1290, #1325, #1344, #1399, #1405, #1416, #1461, #1494, per PROOF.md) and 19 on new cell-and-segment tables, which also raise 22 lower bounds up to n = 1000. Files: JoostdeWinter/square-packing tree/main/five_units_dec29, added by c94cd76 (13:25:37Z). Stages 1-3 on a branch from PR 1502's head, opened with #1500's slice once PR 1502 merges.

## Notes

## Stage 1 triage, lane-au-1229, 2026-12-29T15:10Z

Source pinned: JoostdeWinter/square-packing c94cd7679ba1e71d93152e3f64fc8ed097516d4b
(committed 2026-12-29T13:25:37Z, "Add proofs on unused area up to side 32 and of s(1590) =
40", Co-Authored-By trailer), the only commit that touches five_units_dec29/ (git log with
that path, full clone at 14:27Z). Head by git ls-remote at 14:27Z: 07982abaf876, which
changes only s1590_proof/README.md (lane AT's folder). The issue links tree/main and names
no commit. 152 files, 3,853,934 bytes; all 151 lines of the folder's SHA256SUMS pass and it
lists every file but itself. The issue had no comment and no label when read (REST,
comments 0, updated_at = created_at 13:38:03Z).

Claim map:
1. For 21 <= k <= 31 and k^2 < n < (k+1)^2, s(n)^2 >= min{(k+1)^2, n+5}, and if s(n) < k+1
   then s(n)^2 > n+5; so P(sqrt(k^2+6)) = k^2 for 6 <= k <= 31 (k = 6..20 credited to
   Karakus's unregistered "Five units above the area bound", Corollary 2, and earlier
   results). New entry (one bound family, scope the 572 nonsquares 442..1023). The headline
   capacity statement needs only s(k^2+1) > sqrt(k^2+6) at the eleven counts k^2+1, which
   the tables at 442, 485, 530, 577, 626, 730, 785, 842, 901, 962 give directly and 730's
   gives at 677 by the border step.
2. 22 raised strict lower bounds, 442..965: 19 tables at their own counts and 531, 677, 902
   by one border step from 578, 730, 963. New entry (bounds of one kind at several counts).
3. s(k^2+1) > k + 0.1 for 1 <= k <= 31 from 962's table by border steps: a consequence;
   the closure of the record with the 19 tables under G-006 and G-007 raises nothing beyond
   the 22, so no entry.
4. family.csv states whole-period extensions of #1461's covers at 1001..1015 (15 periods),
   beyond T-550's scope (to 1000); at 1001, 1002, 1007, 1008, 1012, 1013 they exceed the
   record by 0.016..0.029. Not claimed by the release as results (improvements.csv covers
   this folder's tables only). Open question for the owner; not registered here.
5. pending.csv's accounting of #1434's 457 counts: data about #1290's unregistered values.

Checks made (programs in the packet's checks/, none of the source run):
- mass.py: all 19 totals rebuilt cell by cell over the whole board in exact integers, all
  densities nonnegative integers, S = 1e9 and D = 1e10 as stated, header n and V/S equal to
  the file names, totals equal to prices.csv and to the logs, each strictly below n
  (n - M from 1.0214e-6 to 1.0471e-6); L^2 - n - 5 as PROOF.md states at all 19 rows.
  Controls: #1290's G106_10.588294 and G326_18.198655 at 9547af04 give the totals the
  #1290 stage 4 review recorded; 114 of 114 altered copies refused.
- transcripts.py: 12 trap replays (2 threads) and 7 original checks, 6,132 roots, 0
  unresolved, minima >= 2^48, digests the released tables'. 4,812 logged seconds (80.2
  min), wall time for the trap replays; no log states CPU time; the README's 24 minutes and
  158 s a table and the issue's 25 minutes are statements, not logs.
- record_1501.py: all 22 raise the record. The record's largest there: T-584's B(n) at 15,
  T-585 at 5 (531, 787, 844, 903, 965, equal to the issue's #1494 column), T-454 at 731
  less 3 by G-007 at 578 (24.145). At 17 the issue's column (#1290, unregistered) is above
  the record.
- Case split k = 21..31 (572 nonsquares): T-584's formula alone leaves 301 below
  min{K, sqrt(n+5)}, not 24; the 24 are what Karakus's five.py tests leave. The record
  before #1501 leaves 24 in the strict form: 21 of the issue's 24 (the 19, and 578, 843,
  whose #1290 values are unregistered but whose new tables also settle them) and 1002,
  1008, 1013, where family.csv uses #1461 covers extended by 15 periods beyond T-550's
  scope (weak form held there by T-584's B(n) = sqrt(n+5)); 627, 678, 731 are T-454
  (V3/C3) with G-007. PROOF.md's sources: 88 near-grid counts #1399/#1405/#1416 (T-540,
  T-542, T-541, V3/C2), 453 #1461 covers (record holds 450: T-550 242, T-585 202, others
  6), 12 individual (#1290 2 unregistered, #1344 3 = T-454 V3/C3, #1494 7 = T-585 V0/C0),
  19 new tables.
- checker_diffs.py: all 14 engine files byte-identical to lower_bounds_dec16 at 9547af04
  (#1290) and lower_bounds_dec26_walls at d195a287 (#1461, T-550's verify.py and
  check.cpp). The area engine (accelerated/check.cpp with split.cpp, spatial.h, group.h,
  1,200 lines) shares no code with #1496's or #1498's verify.c beyond six trivial lines.

Validation plan (think-cq12): audit of the area engine (no review here has read
accelerated/check.cpp; #1290's review read its notes only) and of proofcheck.py's
windowing; replay of the 19 tables with controls, about 25 CPU-minutes by the issue, 80
wall-minutes on two threads by the logs; an independent route exists: the clean room of
the #1246 review, which the #1290 review pointed at the same grid format
(r1290_grid_cleanroom.py), at several CPU-hours for these sides; check of the case split
against the record (done here) and of the whole-period masses at 1002, 1008, 1013.
## Stages 2 and 3, lane-au-1229, 2026-12-29T16:20Z

Commits on lane-au-1229 (local, from 2a5341cc61, not pushed):
- e18e8e5af1 retain: packet packing/resources/web/de-winter-five-units-2026-12-29/ by
  acquire_source at c94cd767 (153 pinned, 86 retained, 2,213,945 bytes; 67 pinned
  identical to copies other packets retain; SquarePacking.pdf retained per finding A4),
  checks/ (mass.py, transcripts.py, record_1501.py, checker_diffs.py with outputs), keys
  [de Winter five units 2026-12-29] and [de Winter 22 lower bounds 2026-12-29], census
  spans unresolved.
- aa9146d6fc register: T-591 (rows 21..31 of the five-unit statement, 572 counts, V0/C0,
  S3 drafted) and T-592 (22 lower bounds 442..965, V0/C0, S3 drafted), evidence
  E-de-winter-1501-five-units-report and E-de-winter-1501-22-lower-report, coverage
  de-winter-1501-five-units-2026-12-29 and de-winter-1501-22-lower-2026-12-29, #1501's
  request entry at triage done (validation think-cq12; rows 6..20 and P(k + 0.10) = k^2
  not registered), views regenerated, no-public-change record
  2026-12-29-lane-au-1229-register-t591-t592 (explainer register count 589 -> 591 only).
  Positions: both current. No case record changes.
- aa62a48649 re-pin DATA_REVISION to aa9146d6 (release_pin --check passes).

Known: T-590 is lane AT's (#1500), so this branch alone fails check_results' contiguity
(the only register problem) and the seven tests that assert check_results exits 0;
it clears when lane AT's register merges. Drafts (not posted):
scratchpad/pass-1229/ack-1501.md and news-1501.yaml. Open for the owner: whether to
register family.csv's 15-period extensions at 1001..1015 (six exceed the record), and
think-cq12's description (pin, table format, unregistered inputs, price).

2026-12-29 (coord-1225, from lane BD, lane-bb-1229, slice 2, not yet on main): Stage 7 recorded (01dc475e97). #1501's entry is now closed, dated 2026-12-29. It records the final reply, issuecomment-8197537845 (jlevy, 19:37:33Z), which states T-591 and T-592 at V0/C0, recorded and current, mentions the three results not registered (five-units-rows-6-to-20, capacity-k-plus-one-tenth, fifteen-period-extensions-1001-to-1013) and names think-cq12. read_through moves to that reply. The notes add the deploy as for #1500 (t-591.html and t-592.html 200 at V0/C0) and the close (completed, 19:37:34Z). They also record the reply's two owner decisions: whether T-591's scope takes in rows 6 to 20, and whether to register the six extensions. They record its two questions, which are for information only: whether the 15-period extensions are part of #1461's claim, and whether the one-core logs can be added. Neither question is under awaiting_author, since the reply says nothing waits on either. `check_requests --report` now shows #1501 closed with no reply due. #1501's optional News item (news-1501.yaml) is held for the owner and was not added.
