"""Which of the 37 exceptional cases of s41_proof the second check's trees name, read as data.

Reads the 45 marks (gpt/S41-Exact-Hard/m41.txt, rationals), the 37 cases (exceptional.txt, one hexadecimal set of
empty marks per line), the trees of second_check/ (trees.txt: per line the case's index in exceptional.txt counted
from 0, its set, then the tree, ending in ';') and the seven single cases of gpt/S41-Exact-Hard/nine/seven/data.txt
(its HARD lines). Cases are compared as classes under the four mirror images (x, y) -> (sx, ty) of the marks, the
classes exceptional.py and cases.py use; the nine single cases are those seven and the two binary trees' sets
4005080 and 40010440 that nine/README.md names. Two altered inputs are controls: a tree line given another
case's index, and a nine-case set that the trees do not name. Runs no program of the source and imports nothing
from it; exits 1 if a statement fails or a control is not refused.

    python -I second41.py M41 EXCEPTIONAL SECOND_TREES NINE_DATA
"""

import hashlib
import sys
from fractions import Fraction
from itertools import product

TWO_BINARY = ("4005080", "40010440")


def verdicts(marks: list[tuple[Fraction, ...]], cases: list[str], lines: list[str], hard: list[str]) -> dict:
    mirrors = [[marks.index((s * x, t * y)) for x, y in marks] for s, t in product((1, -1), repeat=2)]

    def bits(h: int) -> list[int]:
        return [i for i in range(45) if h >> i & 1]

    def first(h: int) -> int:
        return min(sum(1 << m[i] for i in bits(h)) for m in mirrors)

    classes = [first(int(c, 16)) for c in cases]
    named = [(int(line.split()[0]), line.split()[1]) for line in lines]
    second = {first(int(m, 16)) for _, m in named}
    single = {first(int(h, 16)) for h in [*hard, *TWO_BINARY]}
    return {
        "cases": len(cases),
        "case classes": len(set(classes)),
        "four marks each": all(len(bits(int(c, 16))) == 4 for c in cases),
        "tree lines": len(lines),
        "distinct indices": len({i for i, _ in named}),
        "lines end with ;": all(line.rstrip().endswith(";") for line in lines),
        "each set is exceptional.txt's at its index": all(0 <= i < len(cases) and cases[i] == m for i, m in named),
        "tree classes": len(second),
        "tree classes among the 37": second <= set(classes),
        "HARD sets": len(hard),
        "single classes": len(single),
        "single classes among the 37": single <= set(classes),
        "single classes among the trees": single <= second,
        "other tree classes": len(second - single),
        "cases left": len(set(classes) - second),
        "left": [c for c, k in zip(cases, classes, strict=True) if k not in second],
    }


EXPECTED = {
    "cases": 37,
    "case classes": 37,
    "four marks each": True,
    "tree lines": 21,
    "distinct indices": 21,
    "lines end with ;": True,
    "each set is exceptional.txt's at its index": True,
    "tree classes": 21,
    "tree classes among the 37": True,
    "HARD sets": 7,
    "single classes": 9,
    "single classes among the 37": True,
    "single classes among the trees": True,
    "other tree classes": 12,
    "cases left": 16,
}


def main() -> int:
    m41, exceptional, second, nine = sys.argv[1:5]
    for f in sys.argv[1:5]:
        print("input", f.split("/")[-1], hashlib.sha256(open(f, "rb").read()).hexdigest())
    marks = [tuple(Fraction(v) for v in line.split()) for line in open(m41).read().splitlines() if line.strip()]
    assert len(marks) == 45 and len(set(marks)) == 45
    cases = open(exceptional).read().split()
    lines = [line for line in open(second).read().splitlines() if line.strip()]
    hard = [line.split()[1] for line in open(nine).read().splitlines() if line.startswith("HARD ")]
    found = verdicts(marks, cases, lines, hard)
    failed = False
    for key, value in found.items():
        want = EXPECTED.get(key)
        ok = want is None or value == want
        failed |= not ok
        shown = " ".join(value) if isinstance(value, list) else value
        print(f"{key}: {shown}{'' if ok else f'  FAILS, expected {want}'}")
    print(f"HARD sets of nine/seven/data.txt: {' '.join(hard)}; the two binary trees: {' '.join(TWO_BINARY)}")
    # Control 1: the first tree line given the index of the next case.
    first_line = lines[0].split(" ", 1)
    altered = [f"{int(first_line[0]) + 1} {first_line[1]}", *lines[1:]]
    refused = not verdicts(marks, cases, altered, hard)["each set is exceptional.txt's at its index"]
    print(f"control, a tree line with another case's index: refused {refused}")
    # Control 2: a single case the trees do not name, the first case found["left"] lists.
    refused2 = not verdicts(marks, cases, lines, [*hard, found["left"][0]])["single classes among the trees"]
    print(f"control, a nine-case set {found['left'][0]} the trees do not name: refused {refused2}")
    failed |= not (refused and refused2)
    print("FAILED" if failed else "PASSED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
