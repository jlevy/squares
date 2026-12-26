---
type: is
id: is-01mapr4a3hdbt56x1tyz9a6nzg
title: "Handoff: final correctness, clarity, relevance, and landing review of Stack #1339"
kind: task
status: closed
priority: 1
version: 6
definition:
  text: |
    # Handoff: Final Pre-Landing Review of Stack `#1339` (Asymptotics, General Theorems, Dual Frontier, and `n = 1..1,024`)

    ## Task

    Conduct a final, independent pre-landing review of formal GitHub Stack `#1339` (PRs `#1274`, `#1335`, `#1336`, `#1337`, `#1338`) focusing specifically on **mathematical/factual correctness**, **clarity and reader experience**, **relevance and scope discipline**, and **landing readiness** (upstream sync, merge gate, and stack integrity).

    ## Spec & References

    - **Active plan spec:** `docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md` (committed on L1 `#1274`)
    - **Prior review & remediation records (all closed and synced in `tbd`):**
      - `think-10om` / `think-lp4u` — Reviews A–D (all closed)
      - `think-gecy` (40/40 beads closed) — PR `#1338` Review E (`https://github.com/jlevy/squares/pull/1338#pullrequestreview-6502002167`), marked dispositions posted at `https://github.com/jlevy/squares/pull/1338#issuecomment-8065990222`
      - `think-b16c` (14/14 beads closed) — Round 5 parallel independent audit (browser visual, adversarial math/prose, and code/build)

    ## Stack Topology & Live Status (All 5 PRs `MERGEABLE` / `CLEAN`)

    Base trunk: `origin/main` at `7bbc704904dbac91db008bb9f50c8404a4c4f630` (84 files changed across stack, `+12,699 / -596`).
    Working tree on `feat/asymptotics-phase4-profiles-kqi1` (`224a51f68d`), clean, all 5 branches pushed and verified in remote stack API (`repos/jlevy/squares/stacks?pull_request=1338`).

    | Layer | PR | Branch | Head SHA | Files | Scope |
    | --- | --- | --- | --- | --- | --- |
    | L1 | `#1274` | `plan/asymptotics-and-theorem-frontier` | `c89006a2da68d64895c06e63eb13bd57dd514cfd` | 1 | Plan spec for dual knowledge frontier (Finite + Asymptotic), schemas, figures, tutorials, profiles |
    | L2 | `#1335` | `feat/asymptotics-phase1-registers` | `faa25259198d19930aeaaae99aed8258d490ddc7` (`DATA_REVISION` `879f16e39126`) | 12 | Enriched `asymptotic-waste-bounds.yaml`, new `general-theorems.yaml` & `open-questions.yaml` + schemas, `deficiency_family.py` (`HOSONO_TAIL`, `leader_summary()`), `validate_schemas.py` (`derive_row_rungs()`, `rigidity_claims`, verified rung guards), release record & tests |
    | L3 | `#1336` | `feat/asymptotics-phase2-site-page` | `946fee56dfa95ba55bc1edf93d34746e7a6dc8d6` | 57 | New `asymptotics.html` (`render_asymptotics.py`, `asymptotics-article.md`, 4 inline SVG figures, native row popovers), pure-stdlib `tex_plain.py`, dual-frontier nav (`Finite Frontier`, `Asymptotic Frontier`, `Results Table`, `Visual Atlas` default `n = 1..1,024`), `assemble_n1024_lower_bounds.py` (`112` proved / `588` open in `325..1,024`), `overview_data.py` & `result_overview.py` asymptotic links, `table.js`, `site.css` symmetric wide-block bleed, `site_urls.py` (`asymptotics.html` `1,038,427` / `1,100,000` B), release record & tests |
    | L4 | `#1337` | `docs/asymptotics-phase3-survey-tutorials` | `6be5a715cbd1fa633a1992457036fff2059c754f` | 11 | `README.md`, `TUTORIAL.md`, `TUTORIAL-ADVANCED.md`, 2026-08-22 research survey addendum, `packing/frontier/README.md`, site doc templates, `site_urls.py` (`tutorial-advanced.html` `1,031,370` / `1,100,000` B), `t007-consumer-audit.json`, release record |
    | L5 | `#1338` | `feat/asymptotics-phase4-profiles-kqi1` | `224a51f68db8c0a8d5727c1171e9ae3e138ff5ea` | 5 | Contributor profile credits (`render_contributors.py` sharing `tex_plain.py`, pure-YAML inputs, `contributor_roles` prefixes, `(erratum correction)` badge, neutral `(unreviewed)` pending labels, balanced-paren/initial-safe `_first_sentence()`), release record & tests |

    ## Resolved Owner Decisions (Context for Reviewer)

    1. **Finite Frontier & Visual Atlas horizon (`E7`):** Both default to `n = 1..1,024`. `packing/devtools/assemble_n1024_lower_bounds.py` covers `c = 0..7` (`k^2`, `T-084`, `T-086`, `T-064`, `T-426`/`T-427`, `T-437`/`T-439`/`T-442`/`T-443`) plus `T-180`/`T-456` (`V3/C3`), yielding `112` proved / `588` open in `325..1,024`, `FRONTIER_COUNTS["n=1..1024"] = (791, 786, 0)`, and 100% optimality parity against `results.yaml` (`test_extended_rows_agree_with_registered_results_yaml_scopes`).
    2. **`Q-021` bounded-orientation waste (`E6`):** `status: partially_resolved`. `m >= 2` is answered negatively (`W_2(k + beta) = O(k^{2/3})` via single-tilt band construction of width `b`, matching Kearney–Shiu §5); `m = 1`, sharp exponent per fixed `m`, and `OptimaNeedManyAngles` remain open.
    3. **Evidence rungs (`E8`):** `V/C/S` rungs are derived solely from load-bearing `result_ids` (`min V`, `min C`, `max S`); hand-typed `rungs` are rejected by schemas and `validate_schemas.py`; `alternate_result_ids` are separate; unregistered rows carry non-rung `evidence_class` labels (`Elementary`, `Analytic`, `Literature`, `Reviewed (unreg.)`, `Reported (unreg.)`) and prose must not print bare `V/C` rungs on unregistered entries.
    4. **Site navigation & design system:** Menu order is Visual Atlas, Finite Frontier, Asymptotic Frontier, Results Table, Verification, Report a Result. Square corners everywhere except semantic chips/buttons; no rounded-box-with-left-border callouts; light red/green upper/lower bound palette; symmetric wide-element bleed on wide viewports; native row popovers outside `<tbody>`.

    ## What to Focus On in the Final Review

    1. **Correctness (math, citations, schemas, code):**
       - Spot-check critical constants, domains, and attributions across L2–L4: `A-045` thresholds ($L \ge 4{,}000{,}000^3$ for $W_2$, $L \ge 2000^5$ for $W_3, W$), `A-010` ($k \ge 4.62\times 10^{12}$), `A-019`/`A-020`/`A-024` crossover endpoints vs `deficiency_family.py --summary`, `G-015` rigidity (`n = 5, 28` locally-rigid; `n = 40` flexes refused at second order, rigidity undetermined), `n_2` split (refereed $4 \le n_2 \le 43$, `T-395` $\ge 7$, Hajba/Ellsworth/Couzo `n1765.cert` $\le 42$ at `0.4877`), Göbel plateau $k = 8..24$ breaking at $k = 25, n = 626$, `G-017` ($2n - 2$ generic homothetic vs $2n - 1$ rotated existence), `G-019` ($\le 38200/9977 < s(11)$), `G-026` Karimi (`5,601` counts in `1182..9946`, not fixed-angle / not `X-049`), `A-046` Karakuş 24 Dec, `V4/C4` oversight vs journal refereeing, and `tex_plain.py` / `render_contributors.py` output.
       - Check that no stale or contradictory claims remain across L1–L5.
    2. **Clarity & relevance:**
       - Read `asymptotics.html`, `frontier.html` (`1..1,024`), `README.md`, `TUTORIAL.md`, `TUTORIAL-ADVANCED.md`, and representative contributor profiles (`david-r-maciver`, `hiroaki-hosono`, `hakan-karakus`, `hong-duc-bui`, `evan-daniel`) from a reader's perspective.
       - Check prose clarity, Practical Prose / de-slop quality, notation definitions, figure readability (Figures 1–4), table scannability, and whether any internal jargon or clutter slipped into reader-facing text.
       - Known minor items left for reviewer judgment (not blocking):
         - One plain `W_m` substring inside `Q-021.current_state` popover (`linear waste W_m(k + β) = Ω(k) is FALSE`).
         - Legacy `think-xxxx` / `W1` shorthand inside expandable YAML `note` popovers (not main article prose).
         - Four new contributor biographies (McClenagan, Bian, Greg Martin, Mohsen Karimi) intentionally deferred to a separate sourced-biography pass (`E26`).
         - Pre-existing 390px mobile `.kpress-toc-toggle` overlap with `"SQUARES"` in shared `site-nav.css` (affects all `toc=True` pages including `tutorial.html` on `main`; left untouched to avoid rippling changes into all 4 published paper manuscripts).
         - `assemble_n1024_lower_bounds.py` covers all universal optimality families (`100%` optimality parity in `325..1,024`); 4 non-universal open-case lower bounds (`T-441`, `T-454`, `T-458`, `T-462`) are not folded into the universal assembler (`render_frontier_page.py:1239` accurately labels them "verified universal lower bounds").
    3. **Landing readiness & upstream check:**
       - Check `git fetch origin +refs/heads/main:refs/remotes/origin/main` right before landing. Two open upstream PRs are currently `CLEAN`: `#1437` and `#1445` (2026-12-25 intake pass adding `T-530` $s(43)=7$ and `T-531` $s(248)=16$ at `V0/C0`).
       - If `#1445` lands on `main` first, rebase the stack (`gh stack sync` or sequential L1→L5 rebase) and check 4 touchpoints:
         1. `packing/src/sqpack/release.py` (`DATA_REVISION` — re-run `python -m devtools.release_pin --update` on L2).
         2. `packing/src/sqpack/cli/validate.py` (`FRONTIER_COUNTS["n=1..1024"]` — `786 -> 784` if `n-043.md` and `n-248.md` flip `reported_status: proved`).
         3. `packing/devtools/site_urls.py` & `docs/project/site-urls.md` (adjacent budget exception hunks).
         4. `packing/campaign/series/series-000-smoke-and-calibration/results/t007-consumer-audit.json` (L4; re-run `audit_t007_consumers --update` if needed) and `packing/devtools/suite_files.py` (check 10% unknown-file shard guard).
       - **Sequential push gotcha:** If any fixes are pushed to Stack `#1339`, push layers **sequentially** L1 → L2 → L3 → L4 → L5 (confirming each PR's `headRefOid` updates on GitHub before pushing the next) so GitHub Actions does not trigger a child PR with a stale `PACKING_RELEASE_BASE_REF` in `check_release_impact`.
       - **Landing:** Check `tbd policy show` (currently `github-merge: autonomous`, `github-stacked-prs: granted`, `github-editing: granted`, `github-workflows: granted`, `subagents: granted`). Merge method in this repo is merge commits (`development.md`, `gh stack merge 1338 --yes --merge`) once the review gate is green and the user authorizes landing. After merge, archive `plan-2026-12-15-asymptotics-and-theorem-frontier.md` to `docs/project/specs/done/`.

    ## Non-Obvious Setup

    - **Python 3.14:** Always use `packing/.venv/bin/python3` or `uv run --frozen ...` from `packing/`, never bare `python3` (PEP 758 `except A, B:` syntax).
    - **Git/tbd rerere:** Prefix git/tbd commands with `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=rerere.enabled GIT_CONFIG_VALUE_0=false` if needed.
    - **Local preview:** `http://127.0.0.1:8766/` was running from the prior session's daemon; if stopped, serve the already-built directory `/Users/levy/.gemini/antigravity/brain/d3fb0c99-e272-4cc0-8a70-a2e2eb8f67e5/scratch/site-preview` or rebuild via `cd packing && uv run --frozen --all-extras --group dev python -m devtools.preview_site --serve --port 8766`.
  source: inline
delegate: claude-final-review-1339
labels:
  - handoff
dependencies: []
child_order_hints:
  - is-01maqbyzq3zq4vdxe8rr364kqa
  - is-01mas9mnckt96h70t98r528ffc
hold: null
hold_until: null
review: null
created_at: 2026-12-25T14:01:58.128Z
updated_at: 2026-12-26T18:18:07.702Z
started_at: 2026-12-25T18:50:34.394Z
closed_at: 2026-12-26T18:18:07.702Z
close_reason: "Independent pre-merge audit, polish commits, green hosted CI across all five PRs, and atomic merge-commit landing of Stack #1339 completed at main 8df48af792"
resolution: null
duplicate_of: null
---
Complete handoff for final independent pre-landing review of formal GitHub Stack #1339 (PRs #1274, #1335, #1336, #1337, #1338 at 224a51f68d on main 7bbc704904).

## Notes

2026-12-25 final pre-landing review done at 224a51f68d. Verdict: not ready to land; no Blocker, no claim to withdraw. Reviews: #1274 D (6509938410), #1335 E (6509938510), #1336 E (6509938609), #1337 D (6509938694), #1338 F (6509938777, whole-stack assessment and landing steps). main moved to cc75b65483 (#1445, #1451): L2 and L3 conflict in release.py, validate.py, test_n1024_validation_readiness.py; reported-open counts resolve to 37/105/196/784. Trial merge (not pushed) passes the records tier and the affected tests. Open: rebase, dispositions for these reviews and for #1336 D1/D2 and the #1274 review C nit, CI on new heads. No merge without the user's confirmation.
