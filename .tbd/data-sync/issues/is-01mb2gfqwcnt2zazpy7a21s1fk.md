---
type: is
id: is-01mb2gfqwcnt2zazpy7a21s1fk
title: "Stage 4 review of #1505 (Karakuş): liminf D(k)/k^(3/8) >= 64/18^(3/8) and the limit under Hosono's Theorem 2, in Lean (Hakkush-07/square-packing fb09846; A-049 and A-050 pending intake, not registered)"
kind: task
status: closed
priority: 2
version: 3
delegate: lane-r1505-1230
labels:
  - intake
  - review
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
review: null
created_at: 2026-12-30T03:39:17.259Z
updated_at: 2026-12-30T08:09:27.555Z
started_at: 2026-12-30T04:56:42.391Z
closed_at: 2026-12-30T08:09:27.555Z
close_reason: "Completed blind Stage 4 mathematical and static Lean 4 reviews, promoted A-032/A-047..A-054 (subsuming A-045) to review_audited on squaremath.org/asymptotics.html (PR #1508 merged ea06805727, Pages deploy 8952613064 verified 11,594/11,594), and posted/recorded all Stage 7 replies and S4 News coverage (PR #1511 merged 57f524a7e9). Local Lean 4 builds remain tracked on think-hxer, think-6eev, and think-wi9d."
resolution: null
duplicate_of: null
---
Stage 4 mathematical review owed for jlevy/squares#1505 (Hakan Karakuş, Hakkush-07/square-packing at fb09846), entered by lane-bk-1230 (30 December 2026 intake pass, think-sy2r) as pending intake A-049 and A-050, not registered. Opened from review A of PR 1507 (finding A3), as think-5u5y, think-9mpy and think-hd1g were for #1491 to #1493.

Claim: liminf D(k)/k^{3/8} >= 64/18^{3/8} = 64 (sqrt 2/6)^{3/4} = 21.6497... (A-049, no hypothesis), and, taking the limsup bound that the source derives from the eventual form of Hosono's Theorem 2 (A-024) as a hypothesis, lim D(k)/k^{3/8} = 64/18^{3/8} (A-050).

Read: the issue, the manuscript, and the retained statements in SquarePacking/Deficiency/WallSequence.lean, SharpLimit.lean, SharpLimit/Bounds.lean and verification/Signatures.lean, all in packing/resources/web/karakus-1505-2026-12-29/. Audit that the statements say what the issue says (the definitions of D(k) and gridRatio, the liminf and limit forms, the hypothesis `upper` and `grid_limsup_of_hosono`), the axioms, and the proof's lower-bound step. Blind to the import lane's notes until the review's own verdict is written. A Lean build or replay runs the source's programs and waits on the owner's go-ahead (think-6eev, owner question 2); this bead is the reading.

Done when: a review record under docs/project/reviews/ gives a verdict on the statements and proof, and A-049's and A-050's status follow it.
