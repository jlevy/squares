---
type: is
id: is-01maj8vkbqszenkcv2jf9x6m5a
title: Fix lopsided wide-screen bleed beside sticky left TOC rail
kind: bug
status: closed
priority: 1
version: 3
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
delegate: coord-asymptotics-polish-merge
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
hold: null
hold_until: null
review: null
created_at: 2026-12-23T20:18:06.313Z
updated_at: 2026-12-23T21:18:39.967Z
started_at: 2026-12-23T20:18:51.264Z
closed_at: 2026-12-23T21:18:39.967Z
close_reason: "Fixed lopsided wide-screen bleed and right-edge overflow beside sticky left TOC rail on Layer 3 (PR #1336, commit de28caa9d6): derived two-sided clamped-symmetric bleed from shared --site-toc-* grid tokens across .site-wide figures/tables and standalone .kpress-table-wrap[data-kpress-table-scale=wide] (plus nested .site-table-wrap reset), documented in paper-design.md, verified in Chrome across 390px-2560px (0 overflow, 0 clips, >=48px TOC gap, 0.0px centering on wide screens), and verified 31/31 green across PRs #1336-#1338 in hosted CI."
resolution: null
duplicate_of: null
---
On TOC-bearing pages at >=75rem, site.css centers the reading column in a 3-column grid (minmax(15rem, 1fr) col2 minmax(0, 1fr)) while wide blocks (.site-wide figures/tables and .kpress-table-wrap[data-kpress-table-scale=wide]) still anchor margin-inline: 0 and bleed right-only (leaving a wide unused gap between TOC and text and overflowing past the right viewport edge at 1600-2560px). Derive exact left/right bleed from the shared TOC grid tokens so wide blocks bleed into both margins as space opens right of the TOC and center symmetrically on the prose column once the left margin exceeds half the bleed, with zero TOC collision and zero horizontal overflow.
