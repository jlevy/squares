---
type: is
id: is-01maqdhkm1penp4vpzx28x36rm
title: Set the plain-text mathematics in the asymptotic register's regimes and scopes
kind: task
status: open
priority: 3
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
created_at: 2026-12-25T20:16:13.952Z
updated_at: 2026-12-26T18:55:50.567Z
---
Regime and scope strings still print ASCII such as a(a - floor(a)) > 1/6 (A-008), k >= 4.62*10^12 (A-010, A-021 to A-023) and alpha_i * delta (G-002) on asymptotics.html. PR #1338 sets powers, subscripts and Greek letters on profiles only. Left from review E, finding E7, of PR #1336.

## Notes

26 December (think-23sr): the independent review found the same ASCII mathematics in the profile credits of G-002, G-008, A-010, A-017, A-021 to A-023 and A-038, and 58 think- ids in the notes on asymptotics.html.
