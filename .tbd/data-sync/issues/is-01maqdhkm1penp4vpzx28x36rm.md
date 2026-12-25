---
type: is
id: is-01maqdhkm1penp4vpzx28x36rm
title: Set the plain-text mathematics in the asymptotic register's regimes and scopes
kind: task
status: open
priority: 3
version: 1
labels: []
dependencies: []
parent_id: is-01maqbyzq3zq4vdxe8rr364kqa
created_at: 2026-12-25T20:16:13.952Z
updated_at: 2026-12-25T20:16:13.952Z
---
Regime and scope strings still print ASCII such as a(a - floor(a)) > 1/6 (A-008), k >= 4.62*10^12 (A-010, A-021 to A-023) and alpha_i * delta (G-002) on asymptotics.html. PR #1338 sets powers, subscripts and Greek letters on profiles only. Left from review E, finding E7, of PR #1336.
