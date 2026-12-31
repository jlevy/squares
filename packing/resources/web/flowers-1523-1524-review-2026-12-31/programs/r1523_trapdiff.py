"""Why g++ -O3 with the trapping sanitiser counts more boxes than every other build.

By lane-r1523. It decides nothing about either certificate; it locates a difference
between two builds of the same source.

check.cpp line 196 to 198 is a heuristic: it gives up on a box early when a pairwise
average of the corner sums, with every positive optional part added, stays below the
target. This program copies the retained check.cpp, inserts statements that print the
inputs of that block (the corner sums and the optional parts) and its results (`one`,
`two`, `avg`) for one region, builds the copy twice with g++ -O3, without and with
-fsanitize=signed-integer-overflow -fsanitize-undefined-trap-on-error, runs both on one
region, and recomputes the block from the printed inputs with Python integers.

Usage: r1523_trapdiff.py REPO WORK_DIR CERT REGION OUT_JSON
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

DW = "packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/source/lower_bounds_dec22_lines"
TRAPS = ["-fsanitize=signed-integer-overflow", "-fsanitize-undefined-trap-on-error"]
A = " if(double(least(sum))+more<double(target))return fail(least(sum));"
B0 = " {const V8 across={7,6,5,4,3,2,1,0};V8 one=sum"
B1 = "  if(min(least(one),min(least(two),avg)+1000)<target)return fail(least(sum));}"
DECL = "static vector<Line> everyLine;"


def instrument(text: str) -> str:
    for anchor in (A, B0, B1, DECL):
        assert text.count(anchor) == 1, anchor
    text = text.replace(DECL, DECL + "static long cntA=0,cntB=0;static bool dbg=false;")
    text = text.replace(A, " if(double(least(sum))+more<double(target)){cntA++;return fail(least(sum));}")
    show = (' if(dbg){cerr<<"SUM";for(int k=0;k<8;k++)cerr<<" "<<sum[k];cerr<<"\\n";'
            'for(int j=0;j<w.nm;j++){cerr<<"MAYBE";for(int k=0;k<8;k++)cerr<<" "<<w.maybe[j][k];cerr<<"\\n";}}\n')
    text = text.replace(B0, show + B0)
    result = ('  if(dbg){cerr<<"TWO";for(int k=0;k<8;k++)cerr<<" "<<two[k];cerr<<"\\nONE";for(int k=0;k<8;k++)cerr<<" "<<one[k];'
              'cerr<<"\\nAVG "<<avg<<"\\nEND\\n";}\n')
    return text.replace(B1, result + "  if(min(least(one),min(least(two),avg)+1000)<target){cntB++;return fail(least(sum));}}")


def block(sums: list[int], maybes: list[list[int]]) -> tuple[list[int], list[int], int]:
    """Lines 196 and 197 of check.cpp, in Python integers (>> is the arithmetic shift in both)."""
    one = list(sums)
    two = [(sums[k] >> 1) + (sums[7 - k] >> 1) for k in range(8)]
    avg = sum(two[k] >> 2 for k in range(4))
    for a in maybes:
        one = [o + max(x, 0) for o, x in zip(one, a)]
        b = [(a[k] >> 1) + (a[7 - k] >> 1) for k in range(8)]
        two = [t + max(x, 0) for t, x in zip(two, b)]
        avg += max((b[0] >> 2) + (b[1] >> 2) + (b[2] >> 2) + (b[3] >> 2), 0)
    return one, two, avg


def first_block(err: str) -> dict[str, list[list[int]]]:
    got: dict[str, list[list[int]]] = {}
    for ln in err.splitlines():
        key, *nums = ln.split()
        if key == "END":
            break
        got.setdefault(key, []).append([int(x) for x in nums])
    return got


def main() -> None:
    repo, work, cert, region, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4], Path(sys.argv[5])
    work.mkdir(parents=True, exist_ok=True)
    copy = work / "check_instrumented.cpp"
    copy.write_text(instrument((repo / DW / "src/check.cpp").read_text()))
    here = Path(__file__).resolve().parent
    out: dict[str, object] = {"certificate": cert.name, "region": int(region)}
    seen = {}
    for name, flags in (("plain", []), ("trap", TRAPS)):
        exe = work / f"trace_{name}"
        subprocess.run(["g++", "-O3", "-std=c++17", "-pthread", "-Wno-psabi", *flags, f'-DCHECK_CPP="{copy}"', "-o", str(exe), str(here / "r1523_trace.cpp")], check=True)
        p = subprocess.run(["env", "-i", "unshare", "-n", str(exe), str(cert), region], capture_output=True, text=True, check=False)
        got = first_block(p.stderr)
        one, two, avg = block(got["SUM"][0], got.get("MAYBE", []))
        seen[name] = got
        out[name] = {
            "totals": p.stdout.strip(), "optional_parts": len(got.get("MAYBE", [])),
            "printed_two": got["TWO"][0], "recomputed_two": two, "two_agrees": got["TWO"][0] == two,
            "one_agrees": got["ONE"][0] == one, "avg_agrees": got["AVG"][0] == [avg],
        }
        print(f"{name}: {p.stdout.strip()}; first block of region {region}: two agrees with the source's arithmetic: {got['TWO'][0] == two}, "
              f"one: {got['ONE'][0] == one}, avg: {got['AVG'][0] == [avg]}; least(two) printed {min(got['TWO'][0])}, recomputed {min(two)}")
    out["same_inputs_in_both_builds"] = seen["plain"]["SUM"] == seen["trap"]["SUM"] and seen["plain"].get("MAYBE") == seen["trap"].get("MAYBE")
    print(f"same inputs in both builds: {out['same_inputs_in_both_builds']}")
    out_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
