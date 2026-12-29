---
type: is
id: is-01mb0bm4km20nmxtfd8acgzaad
title: test_upper_bound_reports leaks a private repository root across tests on one xdist worker
kind: bug
status: open
priority: 2
version: 1
labels: []
dependencies: []
created_at: 2026-12-29T07:35:49.619Z
updated_at: 2026-12-29T07:35:49.619Z
---
Observed 2026-12-29 (coordinator of PR 1495), on a local run, not in hosted CI: `pytest -n 4 tests/test_upper_bound_reports.py` from packing/ fails 4 of 434, varying with which tests share an xdist worker (test_an_algebraic_house_is_compared_exactly[side0-below] and [side1-above], test_an_algebraic_house_admits_its_side_rounded_up[17.704232790737], test_the_register_plan_states_each_bound_as_check_standing_reads_it[mishapolk-kkt-refinements-2026-10-14]). Each passes alone and on a clean tree. The errors name paths under another test's private root, e.g. ReportError: /tmp/pytest-of-root/.../popen-gw0/test_n183_house_reader_keeps_s0/private/packing/resources/web/evand-exact-cur-2026-10-16/acquisition/upstream-subtree.sha256: retained evidence must be a pr..., and ValueError: '.../resources/web/pingyou-pr574-certificates-2026-10-13/acquisition/sources.json' is not in the subpath of '.../private'. So state set while the `private` fixture (tests/test_upper_bound_reports.py:406) had reports.REPO, reports.WEB and kernel.REPO patched outlives that test. Leading hypothesis, not confirmed: a functools.cache in devtools/upper_bound_reports.py keyed on a packet name rather than its resolved path (_algebraic_witness at line 2276, possibly _sides at 1782) or a cache in devtools.algebraic_witness_reports, filled while the root was patched. Fix direction: key the caches on the resolved path, or clear them in the fixture's teardown. Neither file is touched by PR 1495; hosted shard C has passed the file on every run seen.
