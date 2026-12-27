---
type: is
id: is-01mawdvmsm7s69e0jpjksrc2yr
title: intake_sweep reads "holds" in a not_registered sentence as a wait on the beads it cites
kind: bug
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T18:57:54.996Z
updated_at: 2026-12-27T18:57:54.996Z
---
Found by the slice's senior review (27 December 2026, suggestion A11). The sweep's waiting-word pattern (packing/devtools/intake_sweep.py, about lines 184-186) includes holds?, so a present-tense sentence like "the record already holds one" that cites a closed bead reads as a wait on that bead, and the sweep lists a resolved blocker. #1470's fourth result did this on 27 December, and lane AG fixed the prose ("has one") rather than the pattern. Drop holds? from the waiting words, or require the waiting word to govern the cited bead, and add a test with #1470's original sentence. A queued item can always state its wait with an explicit blocked_on.
