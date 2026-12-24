---
type: is
id: is-01mam1nky3hytaaz9ffcpbzp1f
title: Fix Figure 3 envelopes, finite winners, and Hosono crossover
kind: bug
status: closed
priority: 1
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
created_at: 2026-12-24T12:50:59.138Z
updated_at: 2026-12-24T18:24:14.290Z
started_at: 2026-12-24T16:41:47.061Z
closed_at: 2026-12-24T18:24:14.290Z
close_reason: "Remediated Hosono A-024 global crossovers (143,917 first tie / 144,454 first strict lead / 145,265 permanent strict lead vs Daniel-only 143,652), Fang A-020 endpoints (144,318/144,856), and Figure 3 (verified finite ceilings k=10..18, A-041/A-042 fixed-deficit floor, muted dotted sub-7 A-011, straight log-log segments note) across Layers 2-4 (783c87c8f4, 7f6a750618, a272395159); verified green across Stack #1339 hosted CI."
resolution: null
duplicate_of: null
---
Figure 3 calls selected Ryu lower-bound values exact c*, labels curves as best while omitting the A-042 fixed-deficit floor and verified atlas ceilings at k=10,11,18, and treats the competitor-specific crossover at 143652 as the first global one. Use the actual envelope where advertised or label the selected comparisons and interpolated segments. The first global tie is 143917, first strict lead 144454, and permanent strict lead starts at 145265. Clarify last Fang wins and ties in the A-024 comparison. Keep strict and weak Ryu projections and breakpoint tests intact. See the verified enumerations and source links in think-10om.
