"""Negative/mutant controls and clean-room budget check for #1330 (lower_bounds_dec19).

Tests:
1. Mutant 1 (line.cpp, tampered weights): scale down all line weights of n=354 (s(354)=19)
   by 95/100 (preserving symmetry and budget margin > 0!) -> line.cpp MUST return non-zero
   (UNDECIDED).
2. Mutant 2 (line.cpp, impossible/feasible-side claim): claim n=354 with shortened side
   shrink = 50_000_000 (side 18.95) or claim n=353 (which DOES pack in 19, wait: 353 <= 361
   actually has s(353) < 19? Wait: 353 has lower bound 18.971 < 19; even better: claim
   tiles=353 at side 19 with same weights -> budget fails or if we raise T by 2% -> coverage fails!).
   Specifically: raise threshold T by 2% on n=354 (while budget still holds: 354*(1.02*T) > L) ->
   line.cpp MUST fail coverage (UNDECIDED, non-zero exit).
3. Mutant 3 (repeat.cpp, tampered weights): scale down weights of n=137 (repeating grid)
   by 95/100 -> repeat.cpp MUST reject (UNDECIDED, non-zero exit).
4. Mutant 4 (replay.cpp, second checker, tampered weights): scale down weights of n=354
   by 95/100 -> replay.cpp MUST reject (undecided, non-zero exit).
5. Mutant 5 (line.cpp, broken symmetry): tamper a single entry of lines.txt -> line.cpp
   MUST abort on symmetry assertion.
"""
import json
import pathlib
import subprocess
import tempfile
import zipfile

WORK = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1330-1331/work")
BASE = WORK / "joost-1330/lower_bounds_dec19"
OUT_BIN = WORK / "joost_tests"
OUT_BIN.mkdir(exist_ok=True)


def compile_checker(name, src, extra_flags=()):
    exe = OUT_BIN / name
    cmd = [
        "clang++", "-std=c++17", "-O2", "-UNDEBUG",
        "-fsanitize=undefined", "-fno-sanitize-recover=all",
        *extra_flags, str(src), "-o", str(exe),
    ]
    subprocess.run(cmd, check=True)
    return exe


def main():
    line_exe = compile_checker("line_mut", BASE / "checkers/line.cpp")
    repeat_exe = compile_checker("repeat_mut", BASE / "checkers/repeat.cpp")
    replay10_exe = compile_checker("replay10_mut", BASE / "checkers/replay.cpp", ["-DRESOLUTION=10"])

    with zipfile.ZipFile(BASE / "Turbo-packing-extended.zip") as z:
        lines_354 = z.read("Turbo-packing-extended/seven/proofs/charges/354/lines.txt").decode()
        pts_354 = z.read("Turbo-packing-extended/seven/proofs/charges/354/points.txt").decode()
        lines_137 = z.read("Turbo-packing-extended/repeating/data/137/lines.txt").decode()
        params_137 = z.read("Turbo-packing-extended/repeating/data/137/params").decode().split()

    T354 = int(pts_354.split()[1])
    k137, r137, n137, d137, T137 = map(int, params_137)

    results = {}
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)

        # Helper to scale integer grid
        def scale_grid(txt, num, den):
            out = []
            for row in txt.splitlines():
                vals = [str(int(v) * num // den) for v in row.split()]
                out.append(" ".join(vals))
            return "\n".join(out) + "\n"

        # Mutant 1: line.cpp with 95% weights on n=354
        f_354_95 = td / "lines_354_95.txt"
        f_354_95.write_text(scale_grid(lines_354, 95, 100))
        r1 = subprocess.run([str(line_exe), "19", "10", "354", "0", str(T354), str(f_354_95), "0", "8"],
                            capture_output=True, text=True)
        assert r1.returncode != 0 and "UNDECIDED" in r1.stderr, (r1.returncode, r1.stdout, r1.stderr)
        results["mutant_1_line_scaled95_n354"] = {"rejected": True, "returncode": r1.returncode, "stderr_head": r1.stderr.splitlines()[0]}

        # Mutant 2: line.cpp with raised threshold T*1.02 on true n=354 weights
        f_354_orig = td / "lines_354_orig.txt"
        f_354_orig.write_text(lines_354)
        T354_high = int(T354 * 102 // 100)
        r2 = subprocess.run([str(line_exe), "19", "10", "354", "0", str(T354_high), str(f_354_orig), "0", "8"],
                            capture_output=True, text=True)
        assert r2.returncode != 0 and "UNDECIDED" in r2.stderr, (r2.returncode, r2.stdout, r2.stderr)
        results["mutant_2_line_raisedT_n354"] = {"rejected": True, "returncode": r2.returncode, "stderr_head": r2.stderr.splitlines()[0]}

        # Mutant 3: repeat.cpp with 95% weights on n=137
        f_137_95 = td / "lines_137_95.txt"
        f_137_95.write_text(scale_grid(lines_137, 95, 100))
        r3 = subprocess.run([str(repeat_exe), str(k137), str(r137), str(n137), str(d137), str(T137), str(f_137_95), "0", "8"],
                            capture_output=True, text=True)
        assert r3.returncode != 0 and "UNDECIDED" in r3.stderr, (r3.returncode, r3.stdout, r3.stderr)
        results["mutant_3_repeat_scaled95_n137"] = {"rejected": True, "returncode": r3.returncode, "stderr_head": r3.stderr.splitlines()[0]}

        # Mutant 4: replay.cpp (second checker) with 95% weights on n=354
        f_pts_354 = td / "points_354.txt"
        f_pts_354.write_text(pts_354)
        r4 = subprocess.run([str(replay10_exe), str(f_354_95), str(f_pts_354), "0", "17", "19", "354"],
                            capture_output=True, text=True)
        assert r4.returncode != 0 and "undecided" in r4.stderr.lower(), (r4.returncode, r4.stdout, r4.stderr)
        results["mutant_4_replay_scaled95_n354"] = {"rejected": True, "returncode": r4.returncode, "stderr_head": r4.stderr.splitlines()[0]}

        # Mutant 5: line.cpp with single asymmetric entry tampered
        rows = [row.split() for row in lines_354.splitlines()]
        rows[0][0] = str(int(rows[0][0]) + 1)
        f_354_asym = td / "lines_354_asym.txt"
        f_354_asym.write_text("\n".join(" ".join(r) for r in rows) + "\n")
        r5 = subprocess.run([str(line_exe), "19", "10", "354", "0", str(T354), str(f_354_asym), "0", "8"],
                            capture_output=True, text=True)
        assert r5.returncode != 0, (r5.returncode, r5.stdout, r5.stderr)
        results["mutant_5_line_broken_symmetry_n354"] = {"rejected": True, "returncode": r5.returncode}

    out = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1330-1331/mutants_1330_receipt.json")
    out.write_text(json.dumps(results, indent=2) + "\n")
    print("ALL 5 MUTANT CONTROLS FOR #1330 STRICTLY REJECTED:")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
