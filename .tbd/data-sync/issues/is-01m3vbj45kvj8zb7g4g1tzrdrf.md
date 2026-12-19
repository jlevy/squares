---
type: is
id: is-01m3vbj45kvj8zb7g4g1tzrdrf
title: Represent infinite theorem families explicitly in result and evidence schemas
kind: task
status: open
priority: 2
version: 7
spec_path: packing/campaign/result-import.md
labels: []
dependencies: []
parent_id: is-01m3v9vq36ykk2jdzce75req44
child_order_hints:
  - is-01m5fxr6nyj5hvxpgf0rwfftjp
created_at: 2026-10-01T09:08:38.700Z
updated_at: 2026-12-19T15:00:19.852Z
---
Current Result and Evidence scopes accept finite n_values or intervals only; Oct1 evand claim s(k^2-3)=k for all integers k>=6 is recorded with finite projection n<=324 and explicit universal statement. Design a schema/checker representation for parameterized families without conflating finite case coverage and universal proof. Preserve generated per-case consequences and assurance of premise/reduction separately.

## Notes

2026-12-19 antigravity-asymptotics (think-zxxr, branch feat/asymptotics-phase4-profiles-kqi1): established the two-register cross-index contract for universal asymptotic and general theorems. Stable A-NNN and G-NNN IDs in packing/frontier/asymptotic-waste-bounds.yaml and packing/frontier/general-theorems.yaml record theorem-wide statements, verification/confirmation rungs, contributor slugs, and result_ids links back to finite T-NNN projections in results.yaml. Contributor Profiles (devtools/render_contributors.py) read those pure-YAML registers directly without importing cases.asymptotic (preserving hosted shard A's boundary) and link each entry to asymptotics.html#<id>. Finite results.yaml and evidence.yaml scopes remain strictly finite projections so finite case coverage and universal proof assurance are never conflated; universal evidence-entry design inside evidence.yaml remains the sole open scope of this bead.
