---
type: is
id: is-01m9g3vc1ba6k6trf5124nk73j
title: "Import Hakan Karakuş: revised proof of W(k+1/2) = Omega(k^(3/5)) by a diagonal Fourier mode, statements unchanged (7390ca3; owner decides import or read) (no issue)"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-10T13:56:25.259Z
updated_at: 2026-12-10T13:56:44.771Z
---
Found by lane t1210c on the 13:52Z sweep of 2026-12-10 (watch read, triage bead named in intake-watch.yaml). NOT imported, NOT reviewed: this bead only gives the item an owner. Owner question: is a revised proof of rows the record already holds something to import (re-pin and review), or a read?

Source: Hakkush-07/square-packing commit 7390ca37b1c0784041ab6e2d7f7d315cca444eaf ("update wasted space proof", 2026-12-10T10:23:38Z), contained in head 04a7ec6d1499b53aa503dfcabdc40d2fb55f7227. Licence: Apache-2.0 code (LICENSE), CC BY 4.0 papers (LICENSE-CC-BY-4.0).

What it is: a revised proof of W(k + 1/2) = Omega(k^(3/5)) and of the rectangle bound, by the diagonal Fourier mode e^(2 pi i (x+y)) and a phase edge flux, replacing the two-phase Fejer-kernel argument. The public Lean statements keep their names and wording (SquarePacking.WastedSpace.halfInteger_three_fifths, uniformWaste_three_fifths, minimumWaste_fixed_fraction_three_fifths); only proofs change. 23 files: SquarePacking/WastedSpace.lean, 7 modified and 3 new modules under SquarePacking/Fourier/, 3 modified and 1 new under SquarePacking/Transport/, docs/wasted-space.md, both planar manuscripts (tex and pdf), README.md, SquarePacking.lean, verification/Axioms.lean. The deficiency paper (c*(k) = Omega(k^(3/8))) is revised to cite the new proof and, for two estimates, the November version at e12e545. No bound, exponent or count changes; no s(n) value.

What the record holds: both rows in packing/frontier/asymptotic-waste-bounds.yaml at V3/C3, from issue 1117, packet packing/resources/web/karakus-asymptotic-lean-2026-11-29/ pinned at 258736fc, blind review docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md. That pin and review are of the old proof and stand as they are.

File pins at 04a7ec6 (git blob, SHA-256):
- papers/the-cost-of-half-a-unit-in-square-packing.tex 0d99b886ac56854b7d0fbf1beadf274d4b66baba 7363220a506e71721e2bf043dcebd3376c1cf5f2df142be2106b8ebc7f07aafc
- papers/the-cost-of-half-a-unit-in-square-packing.pdf 47ca2753901f287fcf3d95743d84b57c23316b03 c68abee5ceb919b740ca026d31aac4d552ba6931bd4663007cf4d48292d82f48
- papers/the-cost-of-shrinking-a-perfectly-tiled-square.tex b1b6d5639e3b69245a1470e5350fef21d1352904 32e1825588db1757ee7a6f5091c3bea1e945de91b64289a6365bea98b93386ef
- papers/the-cost-of-shrinking-a-perfectly-tiled-square.pdf 55db3a096246b4748d43635fdffd320bb47ed8b4 383581800e429d954f122c6a134b2d0fcb81cba02eb62a8832d7bc32eead7407
- SquarePacking/WastedSpace.lean blob 0c8e10326087518912e85f785afa98a81de30cea
