---
type: is
id: is-01majh2dm5412tw7ykjxev7rxq
title: Add sorted contributor credits list (up to 16 + 'and N others') to activity chart bar tooltips
kind: feature
status: closed
priority: 2
version: 3
delegate: gemini-tooltip-credits
labels: []
dependencies: []
hold: null
hold_until: null
review: null
created_at: 2026-12-23T22:41:38.436Z
updated_at: 2026-12-24T00:21:44.870Z
started_at: 2026-12-23T22:41:39.278Z
closed_at: 2026-12-24T00:21:44.870Z
close_reason: "Merged PR #1404 (feat/activity-chart-tooltip-credits, 31/31 hosted CI checks green): sorted contributor credits list below bar tallies in Weekly and Daily activity chart tooltips (significance desc then time asc, respecting active type/significance filters, with muted xN counts and 16-contributor cap + muted 'and N other(s)')."
resolution: null
duplicate_of: null
---
Below the S5..S1 and per-type tallies in each activity chart bar tooltip (weekly and daily, respecting active Type/Significance filters), list the credited contributors for the items in that bar sorted by significance (S5->S1) then time order, capping at 16 with muted 'and N others'.
