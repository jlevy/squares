"""Check 688 unit squares against the side 14 + 9 sqrt(2) using only integers."""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path

PIN = Path(__file__).resolve().parent / "data" / "n688.pin"
SHA256 = "97bf915876181234048358cdc660c98465aa789c394c247ae6f8080949216539"


def check():
    contents = PIN.read_bytes()
    if sha256(contents).hexdigest() != SHA256:
        raise ValueError("Certificate differs from the published n688.pin")
    lines = contents.decode("ascii").splitlines()
    n, length, scale = map(int, lines[0].split())
    if n != 688 or len(lines) != 689 or scale <= 0 or length <= 0:
        raise ValueError("Bad header or count")
    if length <= 14*scale or (length - 14*scale)**2 >= 162*scale**2:
        raise ValueError("Side fails to improve the staircase")
    squares = []
    angles = set()
    for index, line in enumerate(lines[1:], 1):
        x, y, t = map(int, line.split())
        a, b, c = scale**2 - t**2, 2*t*scale, scale**2 + t**2
        # All angles lie strictly between -45 and 45 degrees, so t is unique
        # for each orientation modulo a quarter turn.
        if a*a + b*b != c*c or abs(b) >= a:
            raise ValueError("Bad orientation")
        angles.add(t)
        vertices = [(2*c*x + scale*(a*i - b*j), 2*c*y + scale*(b*i + a*j))
                    for i in (-1, 1) for j in (-1, 1)]
        # Common denominator of the vertices is 2*c*scale.
        if any(w < 0 or w > 2*c*length for vertex in vertices for w in vertex):
            raise ValueError(f"Wall violation at square {index}")
        squares.append((index, vertices, c, [(a, b), (-b, a)]))
    tested = 0
    for (i, left, c, axes), (j, right, d, more) in combinations(squares, 2):
        for a, b in axes+more:
            u = [a*x + b*y for x, y in left]
            v = [a*x + b*y for x, y in right]
            if max(u)*d <= min(v)*c or max(v)*c <= min(u)*d:
                break
        else:
            raise ValueError(f"Overlap at squares {i}, {j}")
        tested += 1
    side = Fraction(length, scale)
    print(f"{n} squares: {tested:,} pairs, {len(angles)} orientations, side {side} < 14 + 9√2.")
    return side, n, len(angles)


if __name__ == "__main__":
    check()
