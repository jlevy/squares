"""Compare two receipts of the kind builds-agree.txt: r1549_cover on the same root boxes of every range.

Each receipt holds, for every range of slope, the output of the build with -O2 and of the build with
-O3 -march=native on the same root boxes, with the times removed. This program prints, for every
range, whether the two builds of the second receipt give the same output, and whether the -O3 build of
the second receipt gives the same output as the -O3 build of the first. It is how the review shows
that the change of the width measure (change 6 in the head of r1549_cover.cpp) alters the search only
on the range that reaches slope 0.

Run: python3 -I r1549_samecounts.py FIRST.txt SECOND.txt
"""

import re
import sys


def parse(path):
    out, cur = {}, None
    for line in open(path, encoding="ascii"):
        m = re.match(r"== slab (\d) roots (\d+ \d+) build (\S+)", line)
        if m:
            cur = (int(m.group(1)), m.group(3))
            out[cur] = [m.group(2)]
        elif cur is not None and not line.startswith("runstat:"):
            out[cur].append(re.sub(r" \| [0-9.]+ s$", "", line.rstrip()))
    return out


def main() -> int:
    first, second = parse(sys.argv[1]), parse(sys.argv[2])
    bad = 0
    for k in range(8):
        a, b, f = second[(k, "r1549_cover")], second[(k, "r1549_cover_o3")], first[(k, "r1549_cover_o3")]
        counts = [line.strip() for line in b if "[PASS]" in line or "[FAIL]" in line][0]
        same_builds, same_first = a == b, b == f
        bad += not same_builds
        print("range %d, roots %s: the second receipt's two builds agree: %s; its -O3 build gives what the first receipt's did: %s" % (k, b[0], same_builds, same_first))
        print("    " + counts)
    print("ranges on which the second receipt's two builds differ:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
