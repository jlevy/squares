---
type: is
id: is-01m9z4vjaa9hzm0dca2zqcey5d
title: "Import and review DrTorkal's update on issue 1253: MIT licence statement for commits a4f58d0e and 6dee19da, DrTorkal-s17-update.zip said to address F3 to F5 (T-417 to T-420) (#1253)"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T10:02:36.746Z
updated_at: 2026-12-25T06:52:53.317Z
---
Found by the records pass of 16 December 2026 (lane rec1216, think-xyjd) on the sweep row for issue 1253. The issue is closed and its four claims are registered (T-417 to T-420); no open bead owned it (the entry's beads list was empty). NOT imported, NOT reviewed, nothing downloaded, nothing unpacked, nothing run.

Source: the comment of account DrTorkal of 2026-12-16T08:57:30Z, https://github.com/jlevy/squares/issues/1253#issuecomment-7764795851. As the comment states, none of it checked:
- It licenses the author's contributions to the original submission (commit a4f58d0e69674085e8bf45e6e01d1c2432b54863) and to "this update" (commit 6dee19da90ca265eafdce3ad45cc5c09d7455eef) under the MIT License, "including the code, proof text, diagrams and certificates", and says "Please feel free to archive both".
- It says the code was written by Astra 6.3 and that the author has not personally audited it.
- It attaches DrTorkal-s17-update.zip (https://github.com/user-attachments/files/36424960/DrTorkal-s17-update.zip), said to address findings F3 to F5 of docs/project/reviews/review-2026-12-15-drtorkal-1253-s17-six-ball.md; it says the full replay passed with the same certificates and tables and that the claims are unchanged.

Facts of the record at main a6bf72dca8: the review's F2 (no licence in the archive, so no third-party byte retained) is the finding the licence statement answers; F3 to F5 are minor (a missing assertion of D's angle bound, three compiler warnings, int32 headroom and a strict-versus-weak inequality in a README). The archive of the update has no measured size or digest here, and commit 6dee19da is known only from the comment (the submission was a zip with an embedded Git bundle, not a public repository).

For this bead's owner, with the project owner deciding each question:
1. Whether the comment's licence statement is enough to retain the submission archive and the update in Git (F2), and under which notice; the statement is on GitHub only, not in a file of either archive as far as this read knows.
2. Whether the update is retained and reviewed: fetch the zip into an empty directory, measure bytes and SHA-256, confirm the embedded commit, diff it against a4f58d0e, and say whether F3 to F5 are answered and whether any certificate or table changed. Whether that is a stage 4 addendum by the original reviewer's lane or a fresh one.
3. Whether T-417 to T-420 gain evidence, a new source pin or retention notes from it. No rung is expected to move by the comment's own account (claims unchanged).
4. The reply on the issue (it is closed; the sweep will list a follow-up as owed once the comment is read into the entry).

## Notes

2026-12-25 lane-c-1225 (think-omsn, intake pass think-sy2r; read against main 7bbc704904, deployment 8829560214 checked): posted the follow-up on #1253 (https://github.com/jlevy/squares/issues/1253#issuecomment-8058802257) that the author's comment of 16 December owed: T-417 to T-420 at V3/C3, confirmed, and the update acknowledged and not imported, its retention (finding F2) and review the owner's here; recorded in lane/c commit 4026772e5e. check_bead_tree --before-close finds no record naming this bead, but it still owns that decision and the update's import and review, so left open.
