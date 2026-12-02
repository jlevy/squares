---
type: is
id: is-01m8v5f2zw9s22prjrxsvd96v7
title: "Drawing follow-up at 264: T-346's house draws the axis view after the T-343 grid-slack view lapsed (light 6 to 32, uneven 28 to 139, near-axis 0 to 4)"
kind: task
status: open
priority: 2
version: 2
labels:
  - regularization
  - drawing-follow-up
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-02T10:40:36.860Z
updated_at: 2026-12-02T10:41:07.119Z
---
The adoption of T-346 at 264 on 2 December 2026 (think-5wwa, lane i264) replaced T-343's witness, and the grid-slack view drawn for T-343 (run grid-slack-adopt-2026-11-23-n264-grid-deg1, think-w0ca) lapsed with it. Both strong generators ran on the new witness in the adoption's pull request and drew nothing, so the count is settled decided-no-better on the axis tool's view (default_drawings.SETTLED[264]; receipts in packing/cases/regularized_drawings/think-5wwa-2026-12-02/).

The drawing lost six goals of the improvement rule against the picture published until the adoption:

| Measure | T-343's grid-slack view (drawn until 2 December) | T-346's axis view (drawn now) |
| --- | ---: | ---: |
| light squares | 6 | 32 |
| uneven squares | 28 | 139 |
| near-axis squares | 0 | 4 |
| angle classes | 25 | 30 |
| hues | 19 | 19 |
| full sides, house | 707 | 514 |
| full sides, stage | 741 | 621 |

Why each candidate was held: grid-slack at 0.5, 1 and 5 degrees finds no view on T-346 because the relaxed rows overlap at this side (12 to 61 selected separation rows violated per row set); T-346 is jammed at contraction margin exactly 0 (squares 1 and 6 touch), so the straightened rows have no room. Evan Daniel's driver at 675a5ea reports "not jammed" from its smooth-contact solve and "solve failed" on its force-kkt and dps-100 retries, so it writes no view. The T-343 view itself cannot be carried: its side is T-343's, 5.02e-12 above the new U, and a view above U is not drawn.

What would restore it: T-346 is T-343's arrangement with every orientation kept, 200 squares within 1.19e-10 and 64 loose squares slid left or down by up to 0.25. A view of T-346 with the straightened rows of the lapsed view, re-solved at or below the new side, would likely restore most of the goals; the residual-grid review (docs/project/guides/regularization-process.md, "Review Residual Grid Unevenness") and think-1po1's diagnosis of failed grid-slack rows are the route. Related settled counts with the same refusal: 232 (T-340), 268 (T-331), 305 history.

Done when: 264 draws a view no worse than the lapsed one on the improvement rule's goals at a side at most U, or the owner decides the axis view stands.
