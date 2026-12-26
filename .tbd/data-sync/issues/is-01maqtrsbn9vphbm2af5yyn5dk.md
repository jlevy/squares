---
type: is
id: is-01maqtrsbn9vphbm2af5yyn5dk
title: "#1279: triage done in the record, but its not_registered says Triage is pending (carried by draft PR 1437)"
kind: task
status: open
priority: 3
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-26T00:07:20.693Z
updated_at: 2026-12-26T00:07:20.693Z
---
Review B3 of jlevy/squares PR 1456 (26 December 2026) found that #1279's entry in packing/campaign/result-requests.yaml has triage: done while its not_registered says "Triage is pending", the same pair PR 1456 resolved on #1318. #1279's entry and its unread comment 8033503601 are carried by draft PR 1437 (claude/intake-records-1224g), which this pass does not touch, so the fix belongs with that PR or after it: make the field and the sentence agree, by what the entry's own history says triage reached.
