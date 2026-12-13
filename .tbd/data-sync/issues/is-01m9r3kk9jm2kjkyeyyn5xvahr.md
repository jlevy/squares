---
type: is
id: is-01m9r3kk9jm2kjkyeyyn5xvahr
title: Add short DATA_REVISION stamp to 1024 PDF and consolidate PDF credits on PosterCredits/v1
kind: task
status: closed
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: coord-credits-hash
labels: []
dependencies: []
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-13T16:26:05.990Z
updated_at: 2026-12-13T16:53:30.564Z
started_at: 2026-12-13T16:26:20.855Z
closed_at: 2026-12-13T16:53:30.564Z
close_reason: "Added 6-char DATA_REVISION stamp (December 13, 2026 · 12d814) to render_poster_n1024.py (SVG/PDF/PNG metadata, receipt, --revision CLI), consolidated PosterCredits/v1 printed vs acknowledgment standing matching credit-attributions.json, wired build_known_best_atlas.py to share PosterCredits/v1 on successor cuts while keeping v0.7.0 1..100/1..324 untouched, rebuilt & synced GCS posters/n-1-1024/v8, opened v8 PDF in Preview, merged origin/main c864f80dba, updated Draft PR #1204, and passed 31/31 hosted CI checks on 822efacea6."
resolution: null
duplicate_of: null
---
1. Replace date-only stamp on n=1..1024 poster (render_poster_n1024.py) with '<Date> · <6-char DATA_REVISION>' (with optional --revision override, recorded & verified in SVG/PDF/PNG metadata and poster-receipt.json), while keeping existing layout on 1..100 and 1..324. 2. Consolidate credit inclusion policy across all credit-bearing PDFs via PosterCredits/v1: add standing (printed | acknowledgment) to poster-credits.schema.yaml/poster-credits.yaml so metadata-only acknowledgments match credit-attributions.json without leaking into printed lines, add bidirectional consistency check in poster_credits.py, and wire build_known_best_atlas.py to share poster_credits for post-v0.7.0 draws while keeping committed v0.7.0 1..100/1..324 assets untouched. Rebuild v8, sync to GCS, refresh preview, open in Preview, and pass CI on Draft PR #1204.
