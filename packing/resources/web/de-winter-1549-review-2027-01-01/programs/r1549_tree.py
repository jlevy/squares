"""The source's list of boxes (tree188.bin), read as a structure and nothing more.

The file is a sequence of marks of two bits, four to a byte, low bits first: 0, 1 and 2
say "halve this box along x, y or the slope", 3 says "this box is a last box". The
source's program reads them in the order of a walk that takes the first half before the
second, one tree for each starting box. This program checks, without any geometry, that
the marks are exactly that: a whole number of complete trees, as many as there are
starting boxes, with at most three marks of padding after the last; and it counts the
last boxes, the halvings along each axis and the greatest depth.

That the last boxes of a tree fill its starting box then follows from halving alone.
Whether the starting boxes cover every tile is not decided here: r1549_table.py recounts
them, and the review reads how the source makes them.

Run: python3 -I r1549_tree.py TREE.bin STARTING_BOXES [STATED_LAST_BOXES]
"""

from __future__ import annotations

import hashlib
import sys

import numpy as np


def main() -> int:
    raw = open(sys.argv[1], "rb").read()
    starts = int(sys.argv[2])
    print("sha256", hashlib.sha256(raw).hexdigest(), " bytes", len(raw))
    b = np.frombuffer(raw, dtype=np.uint8)
    marks = np.empty(4 * len(b), dtype=np.int8)
    for i in range(4):
        marks[i::4] = (b >> (2 * i)) & 3
    step = np.where(marks == 3, -1, 1).astype(np.int64)
    open_boxes = np.cumsum(step)  # boxes still to be read, less the trees finished, less one
    done = np.flatnonzero(open_boxes == -starts)
    if len(done) == 0:
        print("the marks do not hold", starts, "complete trees; trees completed:", int(-open_boxes.min()))
        return 1
    end = int(done[0]) + 1
    lowest = np.minimum(np.minimum.accumulate(open_boxes[:end]), 0)  # a new low is the end of a tree
    complete = bool((np.diff(lowest) >= -1).all())  # trees end one at a time
    used = marks[:end]
    leaves = int((used == 3).sum())
    splits = [int((used == k).sum()) for k in range(3)]
    print("marks", len(marks), " used by", starts, "trees:", end, " left over:", len(marks) - end, "(at most 3 allowed)")
    print("last boxes", leaves, " halvings along x, y, slope:", splits, " total", sum(splits))
    print("last boxes = halvings + trees:", leaves == sum(splits) + starts)
    # depth: within a tree the number of open boxes above the tree's floor is not the depth, so walk a stack
    # over the run-length of each tree instead; done on a sample of the largest trees to keep this short
    ends = np.flatnonzero(np.diff(np.concatenate(([0], lowest))) < 0)
    sizes = np.diff(np.concatenate(([-1], ends)))
    if len(ends) != starts:
        print("trees counted", len(ends), "against", starts)
        return 1
    print("trees:", len(ends), " of one box:", int((sizes == 1).sum()), " largest tree, in marks:", int(sizes.max()))
    deepest = 0
    first = np.concatenate(([0], ends[:-1] + 1))
    for k in np.argsort(sizes)[-200:]:
        depth_stack = [0]
        top = 0
        for m in used[first[k] : ends[k] + 1].tolist():
            d = depth_stack.pop()
            if m != 3:
                depth_stack.append(d + 1)
                depth_stack.append(d + 1)
                top = max(top, d + 1)
        deepest = max(deepest, top)
        if depth_stack:
            print("tree", int(k), "is not complete")
            return 1
    print("greatest depth among the 200 largest trees:", deepest)
    ok = complete and len(marks) - end <= 3 and leaves == sum(splits) + starts
    if len(sys.argv) > 3:
        stated = int(sys.argv[3])
        print("stated last boxes", stated, ":", leaves == stated)
        ok = ok and leaves == stated
    print("the marks are", starts, "complete trees and nothing else:", ok)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
