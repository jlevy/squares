# Why PASS is a proof

This file explains the checker in `checker/`. It covers the 37,489 ordinary cases of the lower bound for 41 unit squares. The other 37 cases and the exact value of the side are treated in the folder `gpt/` and run by `exceptional.py`.

## 1. The cases

The board is the square of side 6.9267 around the origin. There are 45 fixed marks (the first 45 lines of `trees.txt`, in units of 1/4,000,000).

Take a unit square with centre c and a point p. Let dist(p) be the larger of the two distances from c to p, measured along the sides of the square. The point p lies inside the square when dist(p) < 1/2. The program `cover.py` proves that every unit square on the board has a mark with dist ≤ 0.494301.

Now take a packing of 41 unit squares on the board. Give every square its nearest mark in this sense. That mark lies inside the square, so two squares never get the same mark, and exactly 4 marks stay empty. There are 148,995 possible sets of 4 empty marks. The set of marks is symmetric in both axes, which leaves 37,526 classes. The program `cases.py` shows that the trees treat 37,489 of them, and which 37 are left.

## 2. What must hold for one square

Let mark m have a square. Write y for the centre of that square minus m, and t for its angle, between 0° and 90°. Then:

1. Wall: the centre is at least (cos t + sin t)/2 away from every wall.
2. Own mark: dist(m) ≤ 0.494301.
3. Occupied marks: dist(p) ≥ 1/2 for every other occupied mark p, because p lies inside another square.
4. Other marks: dist(p) ≥ dist(m) for every other mark p.
5. Other squares: two squares with centres c and c' that do not overlap have a separating direction v. This is a side direction of one of the two, with v·(c − c') ≥ 1/2 + (half the width of the other square along v).

The angles are divided into 160 bins (320 for the tight cases). For every occupied mark and every bin the program keeps a convex polygon with at most 8 corners that contains all possible y. When a polygon becomes empty, its bin is dropped. When a square has no bins left, the case is impossible.

## 3. From all angles in a bin to its two ends

The ends of a bin are two directions e and e', taken here as unit vectors. Let h be half of the angle between them.

**Lemma 1.** A unit vector v between e and e' equals a·e + b·e' with a, b ≥ 0 and 1 ≤ a + b ≤ 1/cos h. For q ≥ 0 this gives:

- v·z ≥ q implies e·z ≥ q·cos h or e'·z ≥ q·cos h,
- v·z ≤ q implies e·z ≤ q or e'·z ≤ q.

Everything that turns with the square (side directions, corners, sums and differences of these) is the same combination a, b of its positions at the two ends. So conditions 2 to 4 become: y lies in at least one of a few half planes that are fixed for the bin.

- Own mark, for each side direction: f·y ≤ 0.494301, with f that direction at one of the two ends.
- Occupied mark at position d from m: f·(y − d) ≥ (cos h)/2, with f one of the 4 side directions at one of the two ends.
- Other mark at position d, for each side direction v: (f − v)·y ≥ f·d, with f and v at the same end.

**Two squares.** Let the sender have its angle in bin l and its centre q in the polygon of that bin. Let the receiver have its angle in bin k and its centre at p. Write w(e) for the smallest half width of a square along e over all angles in its bin. If e is an end of that bin itself, take (cos h)/2 for w(e). If the two squares do not overlap, then at least one of these holds:

- first kind: e·p ≥ A(e) + (cos h)/2 for a side direction e at an end of the receiver's bin k, where A(e) is the smallest value of e·q + w(e) over all bins and corners of the sender,
- second kind: e·p ≥ S(e) + (half width of the receiver along e) for a side direction e at an end of a bin of the sender, where S(e) is the smallest value of e·q + (cos h)/2 over the corners in the sender's bins that end at e.

Proof. Let v be a side direction of the receiver that separates the squares. If l differs from k, no side direction of the sender lies strictly inside bin k. The half width of the sender along v is then v·r with the same corner r for the whole bin, so v·(p − q − r) ≥ 1/2, and lemma 1 gives the first kind. If l = k, the half width of the sender is at least 1/2, so v·(p − q) ≥ 1, and lemma 1 gives e·(p − q) ≥ cos h, which is again the first kind. If v belongs to the sender, the same reasoning with exchanged roles gives the second kind, or the first kind when l = k.

**Lemma 2 (a few directions are enough).** Let e = u·e1 + (1 − u)·e2 lie between two bin ends e1 and e2, all written as (1, s) or all as (s, 1). Let the receiver have no side direction strictly between e1 and e2. If S(e) ≥ u·S(e1) + (1 − u)·S(e2), then every p that satisfies the condition of the second kind for e also satisfies it for e1 or for e2.

Proof. The half width of the receiver is e·r for one corner r in all directions between e1 and e2. If p fails for e1 and e2, then e1·(p − r) < S(e1) and e2·(p − r) < S(e2). So e·(p − r) < u·S(e1) + (1 − u)·S(e2) ≤ S(e), and p fails for e as well.

So the sender only sends a few directions, close to the corners of the lower convex envelope of S. The program first lowers all values of S by 0.0003, which lets it leave out more directions. For the receiver it uses w(e), the smallest half width in the bin, which makes the half planes larger and is therefore safe. If the receiver has its own bin k between e1 and e2, the range is split there: one part runs from e1 to the lower end of bin k and one part from the upper end of bin k to e2. The value at these two ends is chosen as large as lemma 2 allows (`TL` and `TR` in the program), and it is never larger than A.

A(e) is computed at every fourth direction. In between, e·q plus the half width is linear for every sender without a side direction in that range, so the interpolated minima are valid lower bounds. Senders with a side direction in that range are computed directly.

A direction is skipped for a group of 16 bins when its half plane does not reach the bounding box of the polygons in that group.

## 4. Cutting a polygon

The centre lies in a polygon P and in at least one of the half planes H1, H2, … . Call a corner of P bad if it lies outside all of them. If all corners are bad, all of P lies outside every half plane, because the outside of a half plane is convex. The bin is then dropped.

Otherwise let the bad corners form one run. On the edge from the last bad corner to the next good corner, take the first point that one of the half planes reaches. Do the same on the other side of the run. The line through these two points cuts off a piece whose corners all lie outside every half plane or on its border. So the whole piece can go. If the bad corners form two separate runs, P is left as it is.

If this gives nine corners, two neighbours of one edge are prolonged until they meet. The resulting polygon has eight corners and contains the one with nine.

## 5. Rounding

The corners are stored in single precision, relative to the square's own mark, so they are smaller than 0.7. They stand for an exact convex polygon that contains y. A new corner a + u·(b − a) stands for the exact point with the same number u on the exact edge. Its distance to the stored corner is at most that of a and b plus the rounding of one step, which is below 0.00000016 per coordinate. A polygon is frozen after 200 cuts, so the distance stays below 0.000032 per coordinate.

All half planes are enlarged by 0.000133 (`SLACK`). This covers the distances of the sender's and the receiver's corners (4 × 0.000032) and all roundings in the bounds and the comparisons (0.000005 is allowed, they add up to less than 0.000003). The conditions on one square have an allowance of the same kind. A new corner that falls within 0.00000006 of an old one is not stored. The exact old corner then takes its place, since it also lies outside the true half planes. So the exact corners of a piece that is cut off lie outside the true half planes, and section 4 holds for the exact polygon.

For the step with nine corners the program checks that the exact corners lie inside the new polygon, wherever they are within their distance from the stored ones.

## 6. Trees

A tree divides a case into parts: a mark is occupied or empty, or a centre lies on one side of a line or on the other. A line belongs to both sides, so nothing falls in between. PASS is printed only when every end case of the tree has led to a contradiction. An end case that does not close at once is halved up to 8 more times. The number of steps and the stopping rules decide how much work is done and have no influence on what counts as a contradiction.

`run.py` compares every PASS line with the count that `cases.py` makes on its own: the number of the tree, its marks, nodes, end cases and skipped sets.

## 7. Tests

- `tests/packings.cpp` follows real packings (the known packing of 41 squares and many variants, with squares pushed until they touch) through the steps of the checker: bounds between squares, splits, marks that turn out to be occupied, and halving. None may ever be excluded.
- `tests/pairs.cpp` takes two squares that touch exactly and checks that the second one satisfies at least one of the bounds sent by the first. It also tests positions exactly at the limit of the conditions on one square, and the step with nine corners.

Both also run with the rounding allowance almost switched off, so that small errors in a step become visible. No position has ever been cut off, with or without the allowance.

`tests/faults.py` puts 24 deliberate errors into the program, one at a time. The tests notice 23 of them. They miss a bounding box test that is too strict by 0.001. The same error with 0.01 is noticed.

The output is the same with g++ and clang++, and with AVX-512, AVX2 and plain C++ instructions.

## 8. What this does not cover

The 37 exceptional cases and the exact value of the side are checked by the programs in `gpt/`. The folder `second_check/` checks 21 of these cases again with the checker described here, on a board of side 6.9266931. The other 16 cases and the exact side have no second, separately written check. `packing.py` confirms the packing itself with 80 decimals. The checker has been tested, and the argument above has been worked out by hand. A verification in a proof assistant does not exist.
