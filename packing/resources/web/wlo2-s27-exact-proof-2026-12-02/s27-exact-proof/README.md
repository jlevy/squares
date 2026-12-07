# Packing 27 unit squares in the smallest square

A reviewer should start with [`REVIEW_GUIDE.md`](REVIEW_GUIDE.md), which states what is claimed, what each claim rests on,
where to attack first and what each check costs. The claims in checkable form are in [`claims.yaml`](claims.yaml).

This repository contains a computer-assisted proof that 27 unit squares with disjoint interiors do not fit in a square
of side below H = 5 + √2/2 = 5.70711, together with the programs, certificates' recipes, specifications, records and Lean
sources behind it. Here s(27) is the smallest side of a square that contains 27 unit squares with disjoint interiors.
The best known packing has side H (Göbel, 1979), so the result gives s(27) = 5 + √2/2. The lower bound recorded by the
tracker of the Squares Project before this work was 1131/200 = 5.655.

## Claims and status

| claim | status |
|---|---|
| s(27) ≥ 5 + √2/2 (not strict: six vacancy classes attain it) | all 50,449 vacancy classes of a 32-mark rack on the board of side 5.70712 are closed by exact checkers: 50,357 by 7,479 exclusion certificates, 92 by projection certificates (8 + 78 + 6 attained). Lean checkers: 7,479 of 7,479 exclusion certificates accepted; projection certificates 92 of 92 accepted |
| s(27) = 5 + √2/2 | the above and Göbel's packing |

The Lean theorem `Sq27.s27_lower_bound` (`lean27/Sq27/Final.lean`) is conditional on two families of finite facts, each of
the form "a certificate exists that a compiled Lean checker accepts, and the checker's soundness is proved in Lean":
`ExternalRun27 supports27` (the 7,479 exclusions) and `ExternalProj27 projA27` (the 92 projection classes).

## How the proof works

A board is the square [0, B]² with B = 71339/12500. Thirty-two marks are placed on it so that every unit square inside
the board has a mark within ρ = 9999/20000 of its centre, measured in the maximum norm of the square's own frame. In a
packing each square owns its nearest mark; since ρ < 1/2 no two squares own the same mark, so five marks are unowned.
A case is the set of the five unowned marks up to the four symmetries of the rack: 50,449 cases for 201,376 sets
(`data/recount.py`). For 50,357 cases a certificate (a tree of cuts of the pose polygons of the squares, checked in exact
arithmetic) proves that no packing has that case. For the other 92 a tree reduces the squares' poses to boxes, and a
rational corner test on the boxes, based on a lemma on nine squares of Göbel's packing (`S27Endpoint.lean`), shows that
the container has side at least H (`docs/PROJECTION_SPEC.md`). The method and the certificate format are those of
[packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares) (Michael Lingzhi Li).

## Checkers

* Exclusions: the stock `e1check` and the Lean checker `sqcheck` of packing-26-unit-squares (soundness proved there in Lean);
  the Lean program `sqhead` checks that each certificate's header is the rack's.
* Projection trees: `check` (`e1check.cpp` with `s27_opposite.patch`) with the Python corner test `s27_opposite.py`; the
  Lean checker `sqproj` (`lean_checker/`; acceptance proved in Lean to give the class bound, `Sq27.projRun27_sound`).
* A second implementation in exact `Fraction`s (`s27_sample_check.py`) of the cut and split rules.

`docs/INDEPENDENCE.md` records who wrote each program, what its author read and what the programs share.

## How to reproduce

Most certificates are not stored. The engine is deterministic when built with `-ffp-contract=off`, and
`recipes_portable/` holds the SHA-256 of every certificate. `docs/REPLAY.md` gives one command for each check and
its cost. Quick checks without a build:

    python3 -B data/recount.py          # recount the 50,449 classes and the cover from plain data (2 s)
    python3 -B s27_cover_check.py       # the mark property of the rack in exact rationals (30 s)

## Layout

* Documents: `REVIEW_GUIDE.md`, `claims.yaml`, `S27_PROOF_STATUS.md` (a dated log of the work, not a reader's guide),
  `SUBMISSION_DRAFT.md` (notes for filing), `S27_LEAN_PROJECTION_PLAN.md`, `S27_SECOND_IMPLEMENTATION_PLAN.md`, `LICENSE`,
  `THIRD_PARTY_NOTICES.md`.
* `docs/`: `PROJECTION_SPEC.md`, `PREMISES.md`, `INDEPENDENCE.md`, `REPLAY.md`, `AI_ASSISTANCE.md`, `ISSUE_FINAL.md`,
  `FILING_CHECKLIST.md`.
* `data/`: `boards.json` (the 32 marks, exact), `recount.py`. `s27_classes.csv`: one row for each of the 50,449 classes
  with its status, the recipe that covers it and the SHA-256 of that certificate.
* Search and verification: `s27_search.py`, `s27_feasibility.py`, `s27_verify_all.py`, `s27_rerecord.py`,
  `s27_neighbor_replay.py`, `s27_shared_exclusions.py`, `s27_class_table.py`, `s27_cover_check.py`. Digests:
  `recipes_portable/` (current) and `s27_pass*.recipes` (the first digests, kept as the source of the rows). Receipts:
  `s27_*.receipt`.
* Projection checkers and second implementation: `s27_opposite.py`, `s27_opposite.patch`, `s27_branches.py`,
  `s27_leaf_poses.py`, `s27_lean_projections.py`, `s27_sample_check.py`, `s27_spot_projections.py`.
* Lean checkers: `lean_checker/` (`sqcheck`, `sqhead` and `sqproj`; `build_sqcheck.sh`). Lean proofs: `lean27/` and
  `S27Endpoint.lean`, `S27Owner.lean` (`lean27/build_offline.py`, `lean27/build_offline.log`).
* Controls: `s27_negative_control.py`, `s27_positive_control.py`, `s27_lean_projections.py --control`,
  `s27_lean_headers.py --control` and their receipts (`s27_negative_control.receipt`,
  `s27_lean_projection_controls.receipt`, `s27_lean_header_controls.receipt`).
* Attained cases and endpoint studies: `s27_class_*.cert.gz` (the six attained certificates), `s27_endpoint*`,
  `s27_quadrant.*`, `s27_opposite.cert.gz`, `s27_southeast_three.py`, `s27_split_endpoint.py`, `s27_build_obstruction.py`.
* `s27_shared_exclusions.zip`: the 48 stored exclusion certificates. `portability/`: tests of the digests on other platforms.

## Credit and licences

Credit: wlo2. Suggested credit: **wlo2 after Li** (packing-26-unit-squares), with Göbel's packing as the upper bound.

Claude (Anthropic), working as an AI agent in Claude Code, did the research, devised the search and the projection
argument, wrote the programs, the checkers and the Lean proofs, ran the computations and drafted this repository, under
the author's direction. The author chose the problem and approved each step. The facts are in `docs/AI_ASSISTANCE.md`.

Code, Lean sources, certificates and data are under the MIT licence, documents, receipts and records under CC BY 4.0,
both held by wlo2 (`LICENSE`). The method, the certificate format, `e1check`, the Lean
checker `sqcheck` and the Lean framework are the work of Michael Lingzhi Li (packing-26-unit-squares, MIT licence, commit
62c2534d67872d16757482f12a92a4a87c42ed75); `THIRD_PARTY_NOTICES.md` reproduces the notice.

## Limitations

No human has reviewed any program, proof or document. All authors belong to one model family, so a shared misreading
of the problem cannot be excluded. The Lean theorem is conditional on the two families of certificate acceptances; the
`sqproj` run accepted all 92 projection certificates (`s27_lean_projections.receipt`); both families are premises of the theorem, not
facts inside Lean. They were established by running the Lean checkers as compiled executables, which trusts the Lean
compiler; the parsers and the origin of the files do not matter for soundness, since a premise asks only that some
accepted certificate exist, and for the exclusions the driver ties the runs of `sqhead` and `sqcheck` to the same bytes
(`docs/PREMISES.md`). The cover of the 201,376 sets is checked by the Lean kernel; the theorem uses only the axioms
`propext`, `Classical.choice` and `Quot.sound`. The search
program is floating point; the digests were reproduced on one machine and toolchain and on samples on Linux
(`portability/README.md`). A replay by an independent party has not been done.
