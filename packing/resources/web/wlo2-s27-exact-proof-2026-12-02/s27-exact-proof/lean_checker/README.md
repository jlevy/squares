# sqcheck and sqproj, the Lean checkers

`sqcheck` is the executable of the checker `SqCheck.checkCertFast` of
[packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares) (MIT licence),
commit 62c2534d67872d16757482f12a92a4a87c42ed75.  Its soundness theorem
`Sq26.checkCertFast_sound` is proved there in Lean for any board, marks and tiles, and is used
by `../lean27/Sq27/Run.lean`.  Only `Main.lean` (a two-line entry point), the lakefile and the files
of `sqproj` and `sqhead` below are ours; the ten source files are copied unchanged from the commit above (their
SHA-256 digests; the git blob hashes are those of the commit's tree):

```
c0aafa93d0c8ece9ef18c09b3b5aac25b4bc9c1741ac9468f0f10693db15a3a5  SqCheck.lean
10c9d18d24b9c2aaf6d0308f1ad12986cf6aa3df6724c90f8431f0646ab7f7f5  SqCli.lean
f20cd9a6d8057453495b422d856e922f861cbdb7410bfd2435bc28c4239b1dac  SqCheck/Core.lean
bebf409bca1a47a9182e275924c27757101deaeb5644735bf5e1fe02ae96c55a  SqCheck/Ref.lean
ba6127ad629b2e6a29e3f0883add72fb9ac7a55057db9f16f4c720b98352859b  SqCheck/Fast.lean
d2397b9f9acb8d9358c9fdf7353cb22cac561219fe36e03ce0d7765e32b2d759  SqCheck/Boards.lean
bce0fbefa5d1ffca8e571853e15a1e327f5b20a081dbeba586a210949e1c5b26  SqCheck/Tree.lean
040c82b4cf2ee1bebb5a3d9fbed2a8f91d48428104b3dcfde72642b67d30b1d8  SqCheck/LeafCore.lean
2039b92dc04dc23c049306667251da89b384ac7bd9f91fda6b37423807e9fcdc  SqCheck/TreeCheck.lean
4aabc040429441561b7770fb8b25f0acc774d3094fb6c8534ccaf6e3208a892e  SqCheck/TreeFast.lean
```

(`LeafCore`, `TreeCheck` and `TreeFast` are the s(26) leaf checker and the tree walk; `sqcheck` does
not use them, `sqproj` uses `treeRunFastG` of `TreeFast` and nothing of the s(26) leaf test.)

Build: `./build_sqcheck.sh /path/to/packing-26-unit-squares/lean`.  Usage:
`ELAN_TOOLCHAIN=leanprover/lean4:v4.36.0 sqcheck [--ref | --fast | --both] FILE.cert`.  It accepts
exclusion certificates (leaves `E`).  It rejects the leaves `G` and `P` of the projection
trees of this repository; those are checked by `sqproj`.

`../s27_lean_replay.py` regenerates each exclusion certificate from its recipe, holds it to its
SHA-256, runs `sqcheck` and writes one line per certificate to a progress file.

## sqproj, the Lean checker for the projection trees

`sqproj SUPPORT FILE.cert` checks one projection certificate for the class whose occupied marks are
the bits of `SUPPORT`.  It runs `SqLeaf27.projRun27` (`SqLeaf27Check.lean`):

1. `rackHeaderOk` (`SqLeaf27Header.lean`): the board is 71339/12500, the core half-side 9999/20000,
   the 32 marks are those of the rack (`../lean27/Sq27/Marks.lean`), and every assigned mark lies in
   the support;
2. upstream's cached tree walk `treeRunFastG` (`SqCheck/TreeFast.lean`: `stepCutF`, `splitTile`, the
   `E` leaf; unchanged upstream code), with the leaf test `leafOk27` (`SqLeaf27State.lean`) at every
   projection leaf `G`: for every tile it takes from the state of the node the box of the centre
   and the range of min(sin, cos) of the side angle (units of 1/100000, rounded outwards), and
   applies the rational corner test (`SqLeaf27.lean`: `leafTest`) of `../s27_opposite.py` for each of
   the four corners.

`SqProj.lean` only parses the certificate (the header lines `L`, `RHO`, `MARKS`, `GRID`, `TILES`,
`ASSIGNED`, and the proof lines `C`, `S`, `E`, `G`; the leaf `P`, a `G` with an argument and the header
lines `RHALF` and `RBINS` are rejected) and prints one `ACCEPT PROJECTION` line.  Exit code 0 only if
`projRun27` accepts.

**What is proved.**  `Sq27.projRun27_sound` (`../lean27/Sq27/Proj.lean`): if `projRun27 m c steps = .ok ()`
then every family of unit squares with the class conditions for the support `m` has side at least
`H = 5 + sqrt 2 / 2`, in every container (`SideGEH B27 marks27 rho27 (maskSet m)`).  The proof uses
upstream's tree induction (a copy of `runT_sound`, `tf_runG`, `treeNeeds_tileFam`) and
`Sq27.leafOk27_sound` (the soundness of the leaf test).  `../lean27/Sq27/Final.lean` takes
`ExternalProj27 projA27`: the 92 classes each have a certificate that `projRun27` accepts.
Axioms: propext, Classical.choice, Quot.sound.

**What is not.**  That the executable computes `projRun27` as Lean defines it (it is compiled code, so
this trusts the Lean compiler), and the few lines of `processProj` that print `ACCEPT` only on `.ok` and print
back the support.  The parser (`SqProj.lean`) and the origin of the file do not matter for soundness:
`ExternalProj27` asks only that some certificate exist that `projRun27` accepts, and the parsed value is one.  `sqproj` uses the same cut rules as `sqcheck`: it is not an
independent implementation of them.

```
ff83c03804eafd807d61573b18694a5e55df05f4c0bd5846f7e6f7b078475c70  SqProj.lean
fa12bd00940c0c5f5d5d9e7a67426313bbf350b67380ba31f7bd41e48d1629e1  ProjMain.lean
b85b7ff3ab649f02165c795196bf81c21a2f3991da43d4410bdbf0e54f19f7ad  SqLeaf27.lean
a3e4982a280f9dab651ef2bb210c8db206f282ba8443769ccf3253dd2bf58563  SqLeaf27State.lean
c4e46c094adefe3f3d9ef003ff8872a2545e184ed2e5a852ad61a11e82f64896  SqLeaf27Header.lean
a31c0e0cebc5f6bd8877d59528fb8d42a59276e2b264b763a417d0bee1abb44d  SqLeaf27Check.lean
```

Tested on 2 December 2026 (before the full run, which started the same day at 15:52 and ended at 22:20: 92 of 92 accepted, none rejected, 47,249,592 cuts,
233 `E` leaves, 197 `G` leaves, 44.1 hours of checker time, at most 409 MB for one checker; `../s27_lean_projections.receipt`):

* The stored certificate of the attained class 7,11,13,20,24 (456,602 cuts, two `E` leaves, one `G` leaf)
  is accepted, with the support 4277131135: 1,423 s wall (1,278 s of CPU, on a machine at load 20 to
  30), 196 MB peak memory.  This is the first run of `leafOk27` on boxes computed from a real tree.
* A changed board side, a changed first mark, an assigned mark outside the support and a wrong
  support are each rejected at the header (2 s, before the walk).
* The earlier pass-through `sqproj` rejected nine mutations of the proof lines (cuts of reasons 0, 1
  and 2 pushed deeper than the reason supports, the `G` leaf replaced by `E 0`, by `P`, given an
  argument).  `s27_lean_projections.py --control 5,6,8,19,20` repeated those mutations with the new
  checker, and header mutations: all 12 were rejected, each for the expected reason
  (`../s27_lean_projection_controls.receipt`).

## sqhead, the header check of the exclusion certificates

`sqcheck` runs the checker on whatever header the file has.  The statement `ExternalRun27`
(`../lean27/Sq27/Run.lean`) needs a certificate whose header is the rack and which `checkCertFast` accepts.
`sqhead SUPPORT FILE.cert` (`SqHead.lean`, `HeadMain.lean`) parses the file with the parser of `sqcheck`
(`Parse.parseCert` of `SqCli.lean`, unchanged) and checks `SqLeaf27.rackHeaderOk SUPPORT` on the result (the
same function as in `sqproj`: board 71339/12500, core half-side 9999/20000, the 32 marks, every assigned mark in
the support).  It does not run the checker.  On success it prints `HEADER-OK` with the counts that `sqcheck`
prints for the same file (`steps`, `cuts`, `pair`, `leaves`, `splits`, `tiles`).
`../s27_lean_headers.py` regenerates each of the 7,479 exclusion certificates, requires the SHA-256 to equal the
recipe's and the one recorded when `sqcheck` accepted it, runs `sqhead` with the support, and requires the counts
to equal those of `sqcheck`: the same bytes, the same parser, the same parsed certificate.
`Sq27.externalRun27_of_checks` (`../lean27/Sq27/Proj.lean`) turns the two acceptances into `ExternalRun27`,
using `Sq27.rackHeaderOk_sound`.

```
3bf9d1bc47c5911af0bcf185d8536c5c60b8b6aa5859b99f778753ae0a12afc3  SqHead.lean
a205ba210805fc3afefb1824ae6f86d1b8f6d6e10c47606498a2c669fe9d151e  HeadMain.lean
```

What is not proved: that the two runs are on the same bytes, so that the header check and the run of `sqcheck`
concern one certificate (checked by the driver through SHA-256 and the counts, not in Lean; the parser is the same pure
function in both).  Whether the parser reads the file as the file says does not matter for soundness.

