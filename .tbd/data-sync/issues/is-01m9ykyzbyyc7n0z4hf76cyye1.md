---
type: is
id: is-01m9ykyzbyyc7n0z4hf76cyye1
title: "Import Joost de Winter: ten unit squares at side 3 + 1/sqrt 2, a five-parameter component of optimal packings separated from the two-corner family up to 10^-6 (JoostdeWinter/square-packing 26cae56, ten_squares/; linked on #1253) (no issue)"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T05:07:22.622Z
updated_at: 2026-12-16T05:20:11.729Z
---
Found by lane w1216a on the watch read of 2026-12-16 (sweep of 04:55Z, think-lg43). NOT imported, NOT reviewed, nothing checked, nothing run: this bead only gives the item an owner. No issue of its own reports it. The author linked it in two comments on jlevy/squares#1253 (issuecomment-7729078947 and -7734025765, 15 December), and that issue's review lists it as finding F10, out of scope, "triage separately"; result-requests.yaml says of it "tracked separately", and no bead owned it before this one.

Source: JoostdeWinter/square-packing commit 26cae561 ("Add note on ten squares", committed 2026-12-15T08:48:15Z), folder ten_squares/ (README.md, Ten-Squares.pdf of 7 pages, Ten-Squares.html), unchanged at the head 56662d3998ed55f216c1bca5cd948a8f9b0f4e1a. Author Joost de Winter; "Made with GPT-6.3 Astra". The repository's root licence is MIT.

The claim as the source states it (ten_squares/README.md and the author's comment), which it calls a candidate proof for review:
1. One connected component of the space of optimal packings of ten unit squares in a square of side 3 + 1/sqrt 2, the family with a single diamond and five sliding squares, is described by five parameters (a five-dimensional convex polytope, in the comment's words).
2. That component stays separated from the family with two freely turning corner squares for every container side up to 3 + 1/sqrt 2 + 10^-6, after forgetting labels and identifying the eight symmetries of the box, with arbitrary rotations allowed.
3. An explicit path joins the two families with extra room (sqrt 5 - 2)/2.
The comment says the argument uses no computation, that the exact minimum enlargement and the number of components remain open, that the arrangements appear in Stromquist's Figure 1, and that David Ellsworth's Goebel-strip catalogue already notes the two packings are not connected at the optimal side. It changes no value of s(10); it is a statement about the set of optimal packings, the kind T-418 records at n = 17.

File pins (path, git blob, SHA-256):
- ten_squares/README.md 0d9dd1d99dcd18d9ecc244df8f8f833e43f36f59 0547599d09263657d97aadc62067ba5d692fa20d40ea94a79b91f55146e86a7d
- ten_squares/Ten-Squares.pdf db3894a9f849a9e702ba5ce8e398a0088228d085 13d85becdf821299af0fc6cd3b3b971aaa58c735276b841bb51747628711514b
- ten_squares/Ten-Squares.html 8e71fac76b3edc7f53d4e844011f0631b3ea0fc0 c9dc83a581ce1bb5b75fd01995a9c6cd4531d99b535abf97cb69ecf8ed0e6424

Owner questions: does a statement about the components of the optimal set at n = 10 belong in the register (and at what kind), or in the case page's notes only; and does it get an issue of its own or stand on the #1253 comments.

blocked_on: none
