"""Replay of the three certificates of issues 1523 and 1524 with the checkers main retains.

By lane-r1523. The programs run are Joost de Winter's src/check.cpp and src/cross.cpp,
from the copy this repository retains for issue 1454 (verifier V-de-winter-1454-line-
checkers). Their digests are checked first against lower_bounds_dec22_lines/SHA256SUMS
and, for check.cpp, against packing/frontier/verifiers.yaml. Nothing is downloaded.
Every checker run has an empty environment and no network (unshare -n).

Builds, all with -std=c++17 -pthread:
  check              g++ -O3, the command the issues give, no other flag
  check_native       g++ -O3 with verify.py's flags (-Wno-psabi -march=native)
  check_trap_clang   clang++ -O3 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error
  check_trap_gcc_O1  g++ -O1 with the same traps
  check_trap_gcc_O3  g++ -O3 with the same traps (see the review: this build takes a
                     different path through one heuristic line and counts more boxes)
  cross              g++ -O3, the second program
  cross_trap         g++ -O3, the second program with the same traps
  maxsum, seeds      g++ -O3, check.cpp through its own PROBE hook (r1523_maxsum.cpp and
                     r1523_seeds.cpp), one thread; diagnostics that decide nothing

Runs, for 53.txt, 54.txt and 54b.txt: check with 2 threads and with 1; check_native; the
three trapping builds; maxsum; seeds (written beside OUT_JSON as seeds-LABEL.txt); cross
in its 32 parts, two at a time; cross_trap the same way. Then, as a baseline for the
builds, check, check_trap_clang and check_trap_gcc_O3 on de Winter's own witnesses at 53
and 54, whose figures the review of issue 1454 recorded.

Usage: r1523_replay.py DATA_DIR REPO BUILD_DIR OUT_JSON
"""

from __future__ import annotations

import hashlib
import json
import platform
import re
import resource
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

DW = "packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/source/lower_bounds_dec22_lines"
TRAPS = ["-fsanitize=signed-integer-overflow,shift", "-fsanitize-undefined-trap-on-error"]
STATED = {  # the lines the issues state, field by field
    "53": "PASS n 53 side 7676120000/1000000000 margin 8 regions 250002 boxes 1267739 depth 51",
    "54": "PASS n 54 side 7738851320/1000000000 margin 2 regions 227997 boxes 798503 depth 44",
    "54b": "PASS n 54 side 7738861320/1000000000 margin 18 regions 227997 boxes 1954911 depth 55",
}
BASELINE = {  # packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/review-2026-12-27/ubsan-and-controls.log
    53: "PASS n 53 side 7675994260/1000000000 margin 10 regions 250182 boxes 1176784 depth 36",
    54: "PASS n 54 side 7738561320/1000000000 margin 10 regions 228933 boxes 774528 depth 33",
}
PARTS = 32


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cpu() -> float:
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def sealed(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["env", "-i", "unshare", "-n", *cmd], capture_output=True, text=True, check=False)


def main() -> None:
    data, repo, build, out_path = (Path(a) for a in sys.argv[1:5])
    src = repo / DW
    build.mkdir(parents=True, exist_ok=True)
    receipt: dict[str, Any] = {"machine": platform.platform(), "python": platform.python_version()}
    receipt["compilers"] = [subprocess.run([c, "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0] for c in ("g++", "clang++")]

    # 1. The retained sources are the registered ones.
    sums = dict(reversed(ln.split(maxsplit=1)) for ln in (src / "SHA256SUMS").read_text().splitlines())
    registry = (repo / "packing/frontier/verifiers.yaml").read_text(encoding="utf-8")
    block = registry[registry.index("  - id: V-de-winter-1454-line-checkers") :]
    block = block[: block.index("\n  - id: ", 10)]
    registered = re.findall(r"sha256: ([0-9a-f]{64})", block)
    ident = {}
    for name in ("src/check.cpp", "src/cross.cpp"):
        d = sha(src / name)
        ident[name] = {"sha256": d, "equals_SHA256SUMS": sums[name] == d, "in_verifier_registry_entry": d in registered}
    receipt["sources"] = ident
    receipt["registry_entry_digests"] = registered
    if not all(v["equals_SHA256SUMS"] for v in ident.values()) or not ident["src/check.cpp"]["in_verifier_registry_entry"]:
        raise SystemExit("the retained checker is not the registered one")
    certs = {n: data / f"{n}.txt" for n in STATED}
    receipt["certificates"] = {str(n): {"sha256": sha(p), "bytes": p.stat().st_size} for n, p in certs.items()}

    # 2. Builds.
    here = Path(__file__).resolve().parent
    chk, crs = src / "src/check.cpp", src / "src/cross.cpp"
    hook = f'-DCHECK_CPP="{chk}"'
    builds: dict[str, tuple[str, str, Path, list[str]]] = {
        "check": ("g++", "-O3", chk, []),
        "check_native": ("g++", "-O3", chk, ["-Wno-psabi", "-march=native"]),
        "check_trap_clang": ("clang++", "-O3", chk, TRAPS),
        "check_trap_gcc_O1": ("g++", "-O1", chk, ["-Wno-psabi", *TRAPS]),
        "check_trap_gcc_O3": ("g++", "-O3", chk, ["-Wno-psabi", *TRAPS]),
        "cross": ("g++", "-O3", crs, ["-Wno-psabi"]),
        "cross_trap": ("g++", "-O3", crs, ["-Wno-psabi", *TRAPS]),
        "maxsum": ("g++", "-O3", here / "r1523_maxsum.cpp", ["-Wno-psabi", hook]),
        "seeds": ("g++", "-O3", here / "r1523_seeds.cpp", ["-Wno-psabi", hook]),
    }
    receipt["builds"] = {}
    for name, (cxx, level, source, flags) in builds.items():
        t0, c0 = time.time(), cpu()
        cmd = [cxx, level, "-std=c++17", "-pthread", *flags, "-o", str(build / name), str(source)]
        p = subprocess.run(cmd, capture_output=True, text=True, check=False)
        receipt["builds"][name] = {
            "command": " ".join(cmd).replace(str(repo) + "/", "").replace(str(build) + "/", "").replace(str(here) + "/", ""),
            "rc": p.returncode,
            "warning_lines": len(p.stderr.splitlines()),
            "wall_s": round(time.time() - t0, 1),
            "cpu_s": round(cpu() - c0, 1),
            "binary_sha256": sha(build / name) if p.returncode == 0 else None,
        }
        if p.returncode:
            raise SystemExit(f"build of {name} failed:\n{p.stderr}")

    # 3. Runs.
    runs: list[dict[str, Any]] = []

    def one(label: str, n: str | int, cmd: list[str]) -> dict[str, Any]:
        t0, c0 = time.time(), cpu()
        p = sealed(cmd)
        row = {
            "run": label, "n": n, "rc": p.returncode, "stdout": p.stdout.strip().splitlines(),
            "stderr_lines": len(p.stderr.splitlines()), "wall_s": round(time.time() - t0, 2), "cpu_s": round(cpu() - c0, 2),
        }
        runs.append(row)
        print(f"{label} {n}: rc {p.returncode} wall {row['wall_s']} cpu {row['cpu_s']}  {' | '.join(row['stdout'])}", flush=True)
        return row

    for n, path in certs.items():
        for label, exe, threads in (("check 2 threads", "check", "2"), ("check 1 thread", "check", "1"), ("check_native 2 threads", "check_native", "2"),
                                    ("check_trap_clang 2 threads", "check_trap_clang", "2"), ("check_trap_gcc_O1 2 threads", "check_trap_gcc_O1", "2"),
                                    ("check_trap_gcc_O3 2 threads", "check_trap_gcc_O3", "2")):
            row = one(label, n, [str(build / exe), str(path), threads])
            row["equals_stated_line"] = row["stdout"] == [STATED[n]]
        one("maxsum 1 thread", n, [str(build / "maxsum"), str(path)])
        t0, c0 = time.time(), cpu()
        p = sealed([str(build / "seeds"), str(path), "1500"])
        (out_path.parent / f"seeds-{n}.txt").write_text(p.stdout, encoding="ascii")
        runs.append({"run": "seeds 1 thread", "n": n, "rc": p.returncode, "poses_written": len(p.stdout.splitlines()),
                     "wall_s": round(time.time() - t0, 2), "cpu_s": round(cpu() - c0, 2)})
        for exe in ("cross", "cross_trap"):
            t0, c0 = time.time(), cpu()
            with ThreadPoolExecutor(2) as pool:
                parts = list(pool.map(lambda i, e=exe, f=path: sealed([str(build / e), str(f), str(i), str(PARTS)]), range(PARTS)))
            head = " ".join(STATED[n].split()[:5]) + " "
            ok = all(p.returncode == 0 and len(p.stdout.strip().splitlines()) == 1 and p.stdout.startswith(head + f"part {i}/{PARTS} ") for i, p in enumerate(parts))
            nodes = sum(int(re.search(r" nodes (\d+)", p.stdout).group(1)) for p in parts if " nodes " in p.stdout)  # type: ignore[union-attr]
            roots = sum(int(re.search(r" roots (\d+)", p.stdout).group(1)) for p in parts if " roots " in p.stdout)  # type: ignore[union-attr]
            depth = max((int(re.search(r" depth (\d+)", p.stdout).group(1)) for p in parts if " depth " in p.stdout), default=-1)  # type: ignore[union-attr]
            margins = sorted({re.search(r" margin (-?\d+)", p.stdout).group(1) for p in parts if " margin " in p.stdout})  # type: ignore[union-attr]
            of = sorted({re.search(r" of (\d+)", p.stdout).group(1) for p in parts if " of " in p.stdout})  # type: ignore[union-attr]
            row = {
                "run": f"{exe} {PARTS} parts, 2 at a time", "n": n, "all_parts_pass": ok,
                "rcs": sorted({p.returncode for p in parts}), "roots_done": roots, "roots_total": of, "nodes": nodes,
                "depth": depth, "margins": margins, "first_part_line": parts[0].stdout.strip(),
                "wall_s": round(time.time() - t0, 2), "cpu_s": round(cpu() - c0, 2),
            }
            runs.append(row)
            print(f"{row['run']} {n}: pass {ok} roots {roots} of {of} nodes {nodes} depth {depth} margin {margins} wall {row['wall_s']} cpu {row['cpu_s']}", flush=True)
    for n in (53, 54):
        for exe in ("check", "check_trap_clang", "check_trap_gcc_O3"):
            row = one(f"baseline: {exe} on de Winter's witness, 2 threads", n, [str(build / exe), str(src / "witnesses" / f"{n}.txt"), "2"])
            row["equals_line_of_the_review_of_issue_1454"] = row["stdout"] == [BASELINE[n]]
    receipt["runs"] = runs
    receipt["stated_lines"] = STATED
    receipt["cpu_s_total_children"] = round(cpu(), 1)
    out_path.write_text(json.dumps(receipt, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
