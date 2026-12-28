---
type: is
id: is-01mavxtwsbgwheer18n1pv7920
title: "Drawing follow-up at 72: T-533's house drawing is decided no better and is worse on uneven squares (3) than T-532's lapsed grid-slack view (2)"
kind: task
status: open
priority: 3
version: 3
delegate: null
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T14:17:53.195Z
updated_at: 2026-12-28T03:48:16.274Z
started_at: 2026-12-28T03:48:08.004Z
---
The adoption of T-532 as the house at 72 (think-307l, 27 December 2026) moved 72 off the 9 x 9 grid; the selected default is grid-slack's half-degree view, admitted at row 10 (packing/cases/regularized_drawings/think-307l-2026-12-27/). default_drawings --compare against main shows 72 losing two drawing goals against the grid: uneven squares 0 to 2, full shared sides 279 to 134. The strong generators (grid-slack at 0.5, 1 and 5 degrees, and the evand driver) ran and the selection decided. Raised as A4 by the senior review of the pass's next pull request, by result-import.md's Drawing follow-up rule. The registration of the evand view 3.684e-14 below the house (think-vaoh) will move the house again, and its regularization redecides the drawing; this bead closes when 72's default drawing meets the improvement rule's goals against the grid, or an owner decision or a settlement says why it cannot.

## Notes

28 December 2026 (coord-1225, review B8 of PR 1481): the title is history. PR 1481 adopts
T-533 at 72, so T-532's grid-slack view no longer applies. At 72 the case now draws
T-533's house drawing, rotated 90 and flipped (mirror left-right, by quadrants), settled
`decided-no-better` on the retained strong runs: 3 uneven squares, 0 near-axis, 134 full
shared sides. `default_drawings --compare` against origin/main reports this as worse on
uneven squares than the lapsed view (2 uneven, 0 near-axis, 134). That view sits at
T-532's side, above the new house, so it cannot be drawn. The follow-up this bead tracks
is now T-533's drawing: a regularized view at T-533's side with fewer uneven squares.
