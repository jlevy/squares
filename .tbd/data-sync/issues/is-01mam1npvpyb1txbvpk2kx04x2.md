---
type: is
id: is-01mam1npvpyb1txbvpk2kx04x2
title: Correct asymptotic history, attribution, and errata citations
kind: bug
status: closed
priority: 2
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-remediate-1339
labels:
  - review
dependencies: []
parent_id: is-01mam1m6918gybpavj6t2q00x9
hold: null
hold_until: null
review: null
created_at: 2026-12-24T12:51:02.133Z
updated_at: 2026-12-24T18:24:22.204Z
started_at: 2026-12-24T16:41:48.902Z
closed_at: 2026-12-24T18:24:22.204Z
close_reason: "Remediated A-007, A-029 (McClenagan 2024 thesis / Feb 2026 arXiv), Figure 2 Montgomery +epsilon and arXiv dating convention, E-003 (Göbel earliest printed source), E-005 (s(10) Steps 3-4 + T-470), and E-008 (D-304 inequality-direction contradiction + D-514/D-515) across Layers 1-4 (258695df48, 783c87c8f4, 7f6a750618, a272395159); verified green across Stack #1339 hosted CI."
resolution: null
duplicate_of: null
---
Acknowledge McClenagan's 2024 thesis and the 2026 arXiv date in Figure 2 and the tutorial, and fix A-029's joint 2025 attribution. Restore Montgomery's +epsilon. E-003 should call Göbel the earliest printed source identified for the phantom constant. E-008 should cite D-304 for McClenagan's sign issue. Specify in E-005 that the Steps 3–4 repair concerns s(10). See think-10om's chronology, source links, and historical-backfill notes.
