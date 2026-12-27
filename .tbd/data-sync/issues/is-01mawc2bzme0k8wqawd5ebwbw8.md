---
type: is
id: is-01mawc2bzme0k8wqawd5ebwbw8
title: The adoption writer's held-certificate sentence says "confirmed here" without naming the confirmation
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T18:26:38.196Z
updated_at: 2026-12-27T18:26:38.196Z
---
Found by lane AE (27 December 2026) while fixing review A8 of jlevy/squares#1475. A8's sentence, the staged house's "is confirmed here", now names its confirmation through check_results.confirmation_code, and its comma is paired. The held-certificate template in packing/devtools/adopt_houses.py (about line 7267, "confirmed here and accepted by ...") has the same defect in the case records that render it. Fix it the same way, at the template, and refresh the affected counts with adopt_houses --refresh. Counts that refuse a refresh because a later lower layer exists are edited by hand to the writer's words, as 126 and 267 were. A wording-only change in rendered case records: check release impact.
