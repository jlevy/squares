---
type: is
id: is-01mahs9hpm88yecnsgfj9f92ct
title: Render real packing thumbnails for n=325..1024 rows in Finite Frontier table
kind: task
status: open
priority: 2
version: 1
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
created_at: 2026-12-23T15:46:06.161Z
updated_at: 2026-12-23T15:46:06.161Z
---
In packing/devtools/overview/table.js, buildExtendedRow() currently inserts a generic placeholder icon via buildThumbSvg(doc, item.isGrid) for n=325..1024 rows even though atlas-data/poses-325-1024.bin and meta.json are already served and cases/325..1024.html render real SVGs. Wire real lazy thumbnails (e.g. via SiteAtlasCanvas.drawCaseToCanvas + IntersectionObserver or compact SVG/canvas rendering) so Finite Frontier rows n>=325 display their actual packings.
