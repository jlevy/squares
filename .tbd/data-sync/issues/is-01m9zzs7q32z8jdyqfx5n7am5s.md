---
type: is
id: is-01m9zzs7q32z8jdyqfx5n7am5s
title: "Fourth pass of the stage-4 review of issue 1278: pinwheels 876 and 937 replaced again (author comment 2026-12-16T17:44:49Z)"
kind: task
status: closed
priority: 2
version: 5
delegate: lane-r1302
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T17:53:11.906Z
updated_at: 2026-12-16T18:34:09.282Z
started_at: 2026-12-16T17:53:19.180Z
closed_at: 2026-12-16T18:34:09.282Z
close_reason: PR 1305 merged
resolution: null
duplicate_of: null
---

## Notes

lane-r1302, 2026-12-16: fourth pass done, draft PR 1305 (branch claude/intake-2026-12-16-review-1278-pass4, head 4915bd52f8). Source pin 4d837b7774be62fbf86707f1e17df99a9ce4fee7; 5 of the 31 reviewed paths changed since 8a6dbbf6 (README, two .pin, two witnesses at 876 and 937).
Verdict pass at both. 876: side 29.989254462591215976125860595707538426151118230717326, ceiling 29.989254462592 exact, below third version by 3.483e-11, margin against standing 0.004103246848429. 937: side 30.9931081527223210636602866265999577329863891750450142, ceiling 30.993108152723 exact, below second version by 9.448e-11, margin 0.006643176520891. Routes agree exactly; 8 of 8 controls refused by both; .pin equals witness; within_margin false against standing and against the previous version; both pair one to one with the previous version.
Findings F23 (minor, no claim block) to F28; F24: the comment's decrease at 937 is 1e-12 below the rounded exact margin. Owner question 9 added (which version an import reads). Frozen at fed4eaf4bf. Local: --edit 71 steps passed, --records 55 steps passed.
