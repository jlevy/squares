---
type: is
id: is-01majpvpvam7nmca27vdnx1b7t
title: Review whether SYNOPSIS.md and its maintenance ceremony are still justified
kind: task
status: closed
priority: 2
version: 5
delegate: gemini-synopsis-review
labels:
  - process
  - docs
dependencies: []
child_order_hints:
  - is-01makr92x1483jvmtsxtfa0nqg
  - is-01makr93ggzn0svr07m31496v2
hold: null
hold_until: null
review: null
created_at: 2026-12-24T00:22:49.961Z
updated_at: 2026-12-24T13:55:25.515Z
started_at: 2026-12-24T09:19:21.452Z
closed_at: 2026-12-24T13:55:25.515Z
close_reason: "Merged PR #1425 (stack/1-glob-document-map) and PR #1426 (stack/2-retire-synopsis) into main at 27e7b19 via gh stack merge (both 31/31 hosted CI green): document-map.yaml converted to glob collections, Aug-Oct 2026 SYNOPSIS chronicle archived, 3 live reference sections relocated, SYNOPSIS.md & check_synopsis.py retired with 19 MOVED_PAGES forwarders."
resolution: null
duplicate_of: null
---
Evaluate whether SYNOPSIS.md (currently 8,899 lines, last dated 2026-10-01) and the surrounding maintenance/gating process are still justified or have become needless historic ceremony that burns engineering and CI time better spent on high-value work.

Scope to review:
1. Inventory what essential, non-redundant information still lives only in SYNOPSIS.md vs. what is already authoritatively published in the live site (squaremath.org), frontier/results.yaml, README.md, TUTORIAL.md, development.md, conventions.md, defects.md, and docs/project/.
2. Audit the maintenance and CI overhead tied to SYNOPSIS.md and docs/project/document-map.yaml:
   - packing/devtools/check_synopsis.py
   - packing/devtools/render_document_map.py and packing/devtools/check_documentation.py (which require registering every new spec/review in document-map.yaml and re-rendering SYNOPSIS.md, plus inflating the published synopsis page ~750 KB)
   - .github/workflows/pages.yml and .github/workflows/packing-validation.yml gates and renderers (site_documents.py, render_overview.py, check_prose_ceremony.py, etc.)
3. Decide and propose a concrete disposition:
   - Keep only genuinely essential content that has no better home;
   - Replace hand-maintained or heavy document-map ceremony with a faster, systematic, or auto-generated mechanism where an index/summary is actually useful;
   - Archive or retire stale narrative sections and drop redundant checks/gates that add friction without protecting real invariants (per OR-14 and OR-15: outcome over ceremony).
