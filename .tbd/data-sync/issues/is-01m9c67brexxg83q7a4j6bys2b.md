---
type: is
id: is-01m9c67brexxg83q7a4j6bys2b
title: "Phase 4: Scale packages/workbench/ to n = 1024 (sharded corpus, procedural grids, cached matching, Canvas StageRenderer, sparse relationships)"
kind: task
status: closed
priority: 2
version: 3
spec_path: docs/project/specs/active/plan-2026-12-08-expand-coverage-to-1024.md
delegate: gemini-lane14-workbench-agid01m9
labels: []
dependencies: []
parent_id: is-01m9c5q1syydhfw6v4yw5hx290
hold: null
hold_until: null
review: null
created_at: 2026-12-09T01:20:57.609Z
updated_at: 2026-12-09T23:16:43.587Z
started_at: 2026-12-09T22:18:53.842Z
closed_at: 2026-12-09T23:16:43.587Z
close_reason: "Scaled packages/workbench/ to n=1024 in commit f24b3560bf: lifted ceilings to 1024, sparse CSR/Group relation adjacency, Canvas 2D StageRenderer with lossless SVG export, sharded corpus + procedural exact-grid frames, and deterministic Hungarian MatchCache; full browser floor (227/227 workbench Node, 167/167 repo Node, 57/57 liveness) and 467/467 pytest pass."
resolution: null
duplicate_of: null
---
Scale packages/workbench/ cleanly to n = 1024: split monolithic corpus.json into corpus-index.json plus chunked row/range shards with procedural exact-grid frames; cache per-pair Hungarian match results by witness hash in build_candidate.py; add a Canvas 2D StageRenderer behind PaintedSceneFrame for 60fps playback at n = 1024 (preserving SVG export); replace dense Uint8Array(n*n) relatedMask and REL_EDGE_CAP = 60000 with sparse adjacency; lift N_MAX, MAX_ANIMATION_SQUARES, and MAX_COUNT.
