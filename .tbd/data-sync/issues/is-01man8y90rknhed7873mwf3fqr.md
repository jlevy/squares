---
type: is
id: is-01man8y90rknhed7873mwf3fqr
title: "PR #1338 E26 (L5): Contributor profile credits omit role, reuse 343-652 char pending claims as link text, append (refuted) on correctors, duplicate TeX converter"
kind: bug
status: closed
priority: 2
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-review-e-1339
labels: []
dependencies: []
parent_id: is-01man8xg1d64c7tpb5c54hmvr3
hold: null
hold_until: null
review: null
created_at: 2026-12-25T00:17:17.335Z
updated_at: 2026-12-25T12:24:01.231Z
started_at: 2026-12-25T00:17:18.400Z
closed_at: 2026-12-25T12:24:01.231Z
close_reason: "Addressed in Stack #1339 (L2 `722b2dd3f1`, L3 `85177770f4`, L5 `67a16138bd`; CI 5/5 CLEAN at 67a16138bd): Fixed (code & credits; new profile biographies deferred). Extracted shared pure-stdlib `devtools/tex_plain.py` (deleting the ~170-line duplicate in `render_contributors.py`); added YAML `contributor_roles` rendering `Formalization of`, `Verification of`, `Correction to` and `(erratum correction)`; switched pending claims to neutral `short_label` headlines marked `(unreviewed)` on both `asymptotics.html` and profiles. Creating new contributor biography files for McClenagan, Bian, Greg Martin, and Mohsen Karimi requires archived biography sources under `packing/contributors/people/` and is left to a dedicated contributor-profile pass."
resolution: null
duplicate_of: null
---
Review E finding E26 (L5) from https://github.com/jlevy/squares/pull/1338#pullrequestreview-6502002167. Contributor profile credits omit role, reuse 343-652 char pending claims as link text, append (refuted) on correctors, duplicate TeX converter
