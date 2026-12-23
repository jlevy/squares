---
type: is
id: is-01mahmmp5p3bbddatw7p91j26h
title: "Triage issue 1390 (cubres: upper bounds at five counts from Astra arrangements)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-t1385
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T14:24:48.309Z
updated_at: 2026-12-23T15:18:13.703Z
started_at: 2026-12-23T14:25:13.346Z
closed_at: 2026-12-23T15:18:13.703Z
close_reason: Merged in PR 1389
resolution: null
duplicate_of: null
---

## Notes

lane-t1385, 2026-12-23: issue 1390 entered in PR 1389 (branch claude/intake-records-1223c), third commit, head 5c5425787b. triage pending, one result queued on the new import bead think-157g (created and synced before the push); verification bead think-2st4 (lane-r1390). The issue took the intake label. Pin: cubres/unit-square-certificates 2142d6b4a4af13b909e199b91038d0f0ec356d8f (the issue names no commit; second commit of the repository, 20 files and 1,093,422 bytes under batches/2026-12-23-astra; by git log, show --stat, ls-tree; nothing opened).

No watch read of cubres/unit-square-certificates was added: no record cites it, and devtools.intake_sweep reports a read of such a repository as "which no record cites; remove the entry". The pin is in the entry, as the 1379 entry did before T-462.

Mapping (no T-id: all five beyond 324; standing = witness of corpus/n-325-1024/witnesses/v1, manifest sha f99bcc1a...): 603 24.9814770891627265 malyshevdanil, claim 0.000469546225 below; 654 25.9874919333182726 avazaku, 0.001369592358; 707 26.9951251454323376 malyshevdanil, 0.003480035988, and 0.001632652597 below issue 1278's 26.993277762041 (pending, not registered; "accepted" is the issue's word); 762 grid 28, 0.004405115795, and 0.000496862804 below the same reporter's 27.996091747009 in issue 1369, 0.003717570204 below the 1362 figure; 819 grid 29, 0.000172781388. 603, 654, 819: no pending entry holds a side. By the issue's own figures later public coordinates of jazivxt are shorter at all five.

Local: packing-validate --records passed (55 steps); check_requests --github 0 differences.

Hosted CI on 5c5425787b: 14 success; suite-c passed this time; frontend FAILED on "workbench browser behavior in Chromium" (check_layout: animate at n = 16 at 390 x 844, the controls scroll sideways, 398 px of content in 390; attribution baseline 28.68 against 29.69), packing-required after it. The commit changes two YAML records and a release record; frontend passed on both earlier heads of this PR. Not re-run. Bead left open.

lane-t1385, later on 2026-12-23: fourth commit on PR 1389, head 35e3364f21: watch read of Hakkush-07/square-packing through f51bc3f420 (bead think-c2ve, note appended there). Hosted CI on this head green: 16 success, 41 skipped; the frontend layout failure and the suite-c timeout of the earlier heads did not recur; nothing was re-run. Local: records tier passed, check_requests --github 0 differences.
