# Stage 4 Review R2: De Winter’s Derived Lower Bounds in Issue #1042 (`n = 137, 161, 188, 189, 217, 218`)

**Date:** 2026-12-07. **Subject:** The six derived lower bounds of Joost de Winter’s
[issue #1042](https://github.com/jlevy/squares/issues/1042) (body at
`JoostdeWinter/square-packing` commit `21d944c43098e2261ab7d713cd10f02a5eb13f3d` and
comment `7020627554` at `n = 161`, MIT licence): repeated-strip extensions
(`188, 189, 218`, plus superseded strip `137`), four-region envelope transfers
(`137, 138, 162`, and `161` in comment `7020627554`), and corner-reweighting transfer
(`217`). Bead `think-bgi2`, covering `T-374`.

**Reviewer:** OpenAI Codex / Squares Project Stage 4 R2 independent derived-bounds
review lane (AI review, continuing the frozen `think-bgi2` custody checkpoint in
[`de-winter-1042-r2-review-2026-11-20`](../../../packing/resources/web/de-winter-1042-r2-review-2026-11-20/README.md)).
It is not a human oversight record.

## Verdict

**Verdict: accepted (`C2 + C3 + C6 + C7` complete, zero blocking or major findings).**
All repeated-strip, four-region envelope, and corner-trim transfers hold under exact
arithmetic and verified anchor coverage, supporting `T-374` at `V3/C3` (with `C2` and
`C3` independently decided by the frozen R2 checker, and `C6`/`C7` verifying anchor `D0`
identity and replaying the `240`-direction local corner repair with the producer’s
code).

## Compiler Disclosure for C3

The frozen R2 recipe specified GNU `g++ 13.3.0` (`-O2 -std=c++17`) for
`rr2_envelope.cpp`. On 7 December 2026, `C3` and the R2 self-test ran on macOS arm64
(`arm64-apple-darwin`) under **Apple clang 21.0.0** (`clang-2100.1.1.101`) with
`-O2 -std=c++17`, where `long double` is IEEE-754 binary64 (64-bit) rather than 80-bit
x87 extended precision.
To verify soundness under that substitution before touching source inputs,
`rr2_selftest.py` ran verbatim under Apple clang 21.0.0
([`r2-selftest-clang.json`](../../../packing/resources/web/de-winter-lower-bounds-2026-11-19/receipts/wave-b-2026-12-07/r2-selftest-clang.json),
SHA-256 `97175389…`): `failed: []`, all uniform, disk-stress, and random cases passed
with tight brackets overlapping brute-force bounds, and both negative controls
(`r_707106_refused` and `seam_violating_fit_refused`) were refused.

## Retained Check Summary (`C2`, `C3`, `C6`, `C7`)

| Check | Scope | Result | Retained receipt |
| --- | --- | --- | --- |
| `C2` (strips & corner arithmetic) | `137` (strip), `188, 189, 218`, `217` corner arithmetic + 6 controls | `STRIP_AND_CORNER_CLAIMS_DECIDED`; `6/6` controls refused (confirmed on `main`) | [`c2.json`](../../../packing/resources/web/de-winter-1042-r2-review-2026-11-20/out/resume-2026-11-21/c2-confirmed/c2.json) (`dcf90c4b…`) |
| `C3` (four-region envelopes) | `K137e`, `K138e`, `K162e`, `K161f` + `T = S - 1` cross-check + 6 controls | `REGION_CLAIMS_DECIDED`; `ALL_CONTROLS_REFUSED`; `cross_check_T_equals_S_minus_1.contains = true` (`61.24 CPU-s`) | [`r2-c3-clang.json`](../../../packing/resources/web/de-winter-lower-bounds-2026-11-19/receipts/wave-b-2026-12-07/r2-c3-clang.json) (`61af7045…`) |
| `C6` (anchor `D0` identity & domain) | All 4 anchors (`A161a`, `A162a`, `A162b`, `A161b`) + envelope anchor identity + `corner_trim_local` | `4/4` anchors pass all digest, quadrant-cover, and gap-free angle checks; `envelopes_anchor_manifest_identical_to_A162a = true`; `corner_trim_local` covers all 240 directions | [`r2-c6-c7.json`](../../../packing/resources/web/de-winter-lower-bounds-2026-11-19/receipts/wave-b-2026-12-07/r2-c6-c7.json) (`5af5d95b…`) |
| `C7` (local corner replay & mutations) | `240`-direction local corner replay + 6 mutated controls (`M1`–`M6`) | `LOCAL_CORNER_REPLAY_PASS 240` (`exit 0`, `36.745 CPU-s`); `6/6` mutations refused | [`r2-c6-c7.json`](../../../packing/resources/web/de-winter-lower-bounds-2026-11-19/receipts/wave-b-2026-12-07/r2-c6-c7.json) (`5af5d95b…`) |

### C3 Envelope Measurements

| Claim | $n$ | Exact side | Disk | `mass_upper` (approx) | `stated_mass` (approx) | Bracket width | Verdict |
| --- | ---: | --- | --- | ---: | ---: | ---: | --- |
| `K137e` | 137 | `59406523/5000000` | no | `136.9975556248` | `136.9998178579` | `5.82e-10` | decided |
| `K138e` | 138 | `59410049/5000000` | yes | `137.9976881739` | `137.9999963103` | `5.83e-10` | decided |
| `K162e` | 162 | `2576221/200000` | yes | `161.9970393928` | `161.9996361334` | `7.64e-10` | decided |
| `K161f` | 161 | `8036307/625000` | no | `160.9973298253` | `160.9996820972` | `5.16e-10` | decided |

Every `C3` negative control was refused (`r = 707106/1000000`, `seam = 1/2`, and all
four `side + 1/1000` bumps).

### C6/C7 Anchor Audit and Mutations

All four anchor certificates (`A161a` 363 dirs, `A162a` 234 dirs, `A162b` 128 dirs,
`A161b` 247 dirs) were replayed in full inside Wave B1 `p1-batch1a-current-anchors-het`
with zero coverage refusals and 100% archive match.
All six `C7` mutations were refused: `M1` (`band_rect_moved_1e-8`), `M2`
(`K138e_mass_num_minus_1`), `M3` (`K217_multiplier_halved`), `M4` (`K188_n_187`), `M5`
(`K161f_q_half`), and `M6` (`K162e_side_plus_1e-6`).

## Note on Report Order

All six counts reviewed here (`137, 161, 188, 189, 217, 218`) are later superseded on
`main` by `T-375` (`#1060`). This review settles their mathematical soundness in report
order under `T-374`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
