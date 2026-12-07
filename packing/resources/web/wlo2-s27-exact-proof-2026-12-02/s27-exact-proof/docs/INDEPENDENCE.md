# Independence record of the programs

For each program that decides something in this repository: who wrote it, what its author read, what it shares
with the others, and whether it was written clean-room. The labels are those of the tracker:
`same-implementation`, `shared-components`, `independent-implementation`. Statements about the upstream programs
are taken from the upstream record (`docs/INDEPENDENCE.md` of
[packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares) at commit
62c2534d67872d16757482f12a92a4a87c42ed75) and were not checked again here.

## Who wrote what

Every program, proof and document of this repository that is not upstream was written by Claude models (Anthropic)
working as agents in Claude Code under the owner's direction (`docs/AI_ASSISTANCE.md`), over several sessions. The second
implementation was written by the same session that wrote the replay drivers, not by a separate agent with
separate instructions, so the diversity of authorship is low and a misreading of the problem that is natural for this model family could be shared by all
programs below. No human and no outside party has reviewed any of them.

## Programs of record and what they share

| program | decides | written by | read when writing | label |
|---|---|---|---|---|
| `engine.cpp`, `s27_search.py` (generator) | nothing; produces every certificate | upstream engine; the 27-square driver is ours | upstream engine | the generator of everything below |
| `e1check` (stock) | exclusion certificates | upstream's agent e1, from the written specification, without reading the first checker | upstream record | `independent-implementation` of the first checker of s(26) |
| `sqcheck` (Lean, upstream `SqCheck.checkCertFast`) | exclusion certificates | upstream's agent L3b; soundness `checkCertFast_sound` proved upstream by another agent | the specification and the sources of the other checkers (upstream record: not clean-room) | `independent-implementation` of the code; not clean-room. Used here unchanged (ten files, digests in `lean_checker/README.md`) |
| `check` (`e1check.cpp` with `s27_opposite.patch`) and `s27_opposite.py` | projection trees, corner test | this repository (same author for both) | `e1check.cpp` | `same-implementation` with `e1check` for the cut rules (a patch of it); the corner test has one Python implementation |
| `sqproj` (Lean: `lean_checker/SqProj.lean`, `SqLeaf27*.lean`) | projection certificates | this repository, one session | the upstream Lean tree walk (`TreeFast`, `Tree`), `s27_opposite.py`, `S27Endpoint.lean` | `shared-components` with `sqcheck`: the cut, split and `E` rules are the same upstream code; `independent-implementation` of `e1check`'s code; the leaf test `leafOk27` is a re-implementation of the Python corner test by an author who had read it (roles selected differently, four corners by reflections), with its soundness proved in Lean |
| `sqhead` (Lean: `lean_checker/SqHead.lean`) | the header of the exclusion certificates | this repository | `SqCli.lean` (the parser of `sqcheck`), `SqLeaf27Header.lean` | `shared-components` with `sqcheck` (the same parser) and with `sqproj` (the same function `rackHeaderOk`, proved sound in Lean) |
| `s27_sample_check.py`, `s27_spot_projections.py` | cut and split rules of exclusion and projection certificates (all 92 projection certificates, 24 random exclusion certificates), pose enclosures at leaves `G` | this repository, one session | `e1check.cpp` (the author had read it), `docs/SPEC.md` | no code shared; not clean-room. Justifies 300 random cuts per certificate from first principles; applies, but does not re-implement, the corner test |
| `s27_cover_check.py` | the mark property of the rack | this repository | not recorded | `independent-implementation` of `cover6.py` of the squaremath project (its header says it shares no code with it); the Lean kernel check `Sq27.cp_27` is a third check (61 bins) of the same fact with the upstream checker `CPCheck.binOKt` |
| `s27_verify_all.py`, `s27_feasibility.py`, `data/recount.py` | the census (201,376 sets, 50,449 classes) and the cover | this repository | each other (the first two share the census and the reflections); `data/recount.py` reads no project script | `data/recount.py` recounts from plain data (`data/boards.json`, the support lists) and agrees; the Lean cover `Sq27.cover27` is a fourth recount, checked by the Lean kernel (bit rows and a test written for it, `lean27/Sq27/Cover.lean`) |

## What the programs share

* The certificates themselves: the search program generated every certificate, and `e1check`, `check`, `sqcheck`,
  `sqproj` and the second implementation all run on the regenerated files (each held to its SHA-256).
  The checkers cannot find a certificate that the generator did not produce.
* The specification `docs/SPEC.md` of packing-26-unit-squares for the cut rules, the splits and the empty-tile leaf.
* The mark property and the reduction from packings to vacancy classes (`lean27/Sq27/Core.lean`, derived from upstream
  `Sq26Lean/Class/SideGE.lean`) are common to every claim; the Lean proofs of them are not independent of the
  statement they prove.
* The corner test and its geometry: one Python implementation (`s27_opposite.py`), one Lean implementation
  (`SqLeaf27.lean`, proved sound against `S27Endpoint.lean`). `S27Endpoint.lean` was written for this work and
  is read by nobody but the Lean kernel.

## Not done

* No clean-room second implementation of the cut rules for the projection trees exists beyond the Python second
  implementation, whose author read `e1check.cpp`.
* No second implementation of the corner test that was written without seeing `s27_opposite.py`.
* No human and no outside review of any program, proof or document.
