"""Full 40-certificate offline replay harness for #1330 (lower_bounds_dec19).

Uses the UNMODIFIED check40.py audit, accounting, compilation, and C++ verifiers.
Validates every single certificate strictly (exit 0, PASS receipt, failures=0, exact
root count == expected roots, exact cost/threshold/margin, depth within limit).
Records actual (roots, visits, depth) alongside expected.json (roots, visits, depth)
so any std::sort tie-order visit-count difference between libc++ (macOS) and libstdc++
(Linux) is logged transparently rather than aborting before all 40 counts finish.
"""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import pathlib
import sys
import tempfile
import time

BASE = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1330-1331/work/joost-1330/lower_bounds_dec19")
sys.path.insert(0, str(BASE))
import check40

OUT_RECEIPT = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-k2m7-1330-1331/replay_40_1330_receipt.json")


def main():
    jobs = 6
    cxx = "clang++"
    check40.PARTS = 8
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory() as td:
        dest = pathlib.Path(td).resolve()
        manifest = check40.audit_files(dest)
        cases = check40.audit(dest, compare=True)

        class Args:
            cross = False
            original = False
            portable = False
            sanitize = False
            fresh = False
            smoke = False

        a = Args()
        selected = sorted(check40.ALL)
        flags = ["-std=c++17", "-O3", "-UNDEBUG", "-march=native"]
        version = check40.shell([cxx, "--version"]).splitlines()[0]
        print("Compiler:", version, "Flags:", flags, "Jobs:", jobs, flush=True)

        ready = {}
        tasks = []
        for n in selected:
            c = cases[n]
            key, source, defines = check40.recipe(c, a)
            parts = 1 if n in (38, 43) else check40.PARTS
            bkey = (key, tuple(defines), str(source))
            if bkey not in ready:
                exe = dest / key
                print("Compile", source.name, *defines, flush=True)
                check40.shell([cxx, *flags, *defines, source, "-o", exe])
                ready[bkey] = exe
            exe = ready[bkey]
            for j in range(parts):
                tasks.append((n, j, exe))

        # Schedule largest visit counts first for balanced load across 6 workers
        tasks.sort(key=lambda item: -(cases[item[0]]["cover"][1] or 0))

        def run_part(item):
            n, j, exe = item
            c = cases[n]
            tp0 = time.perf_counter()
            out = check40.shell(check40.command(c, exe, j, False), input=c.get("input"))
            tp1 = time.perf_counter()
            data = check40.parse(c, j, False, out)
            # Extract per-part CPU time if reported
            cpu_s = None
            toks = out.split()
            if "CPU" in toks:
                cpu_s = float(toks[toks.index("CPU") + 1])
            return n, j, data, tp1 - tp0, cpu_s, out.splitlines()[-1]

        by_n = defaultdict(dict)
        cpu_by_n = defaultdict(float)
        wall_by_n = defaultdict(float)
        done_parts = 0
        done_counts = 0
        per_count = {}

        with ThreadPoolExecutor(max_workers=jobs) as pool:
            futs = {pool.submit(run_part, item): item for item in tasks}
            for fut in as_completed(futs):
                n, j, data, w_s, c_s, tail = fut.result()
                done_parts += 1
                by_n[n][j] = data
                wall_by_n[n] += w_s
                if c_s is not None:
                    cpu_by_n[n] += c_s
                need_parts = 1 if n in (38, 43) else check40.PARTS
                if len(by_n[n]) == need_parts:
                    actual = check40.reduced(by_n[n].values())
                    expected = [v or 0 for v in cases[n]["cover"]]
                    # Strict soundness invariant: exact roots MUST match; 0 failures already enforced by parse()!
                    assert actual[0] == expected[0], f"Root mismatch at n={n}: {actual} vs {expected}"
                    done_counts += 1
                    exact_match = (actual == expected)
                    delta_visits = actual[1] - expected[1]
                    per_count[str(n)] = {
                        "n": n,
                        "relation": cases[n]["relation"],
                        "endpoint": cases[n]["endpoint"],
                        "type": cases[n]["type"],
                        "expected_cover": expected,
                        "actual_cover": actual,
                        "exact_match": exact_match,
                        "visit_delta": delta_visits,
                        "reported_cpu_s": round(cpu_by_n[n], 3) if cpu_by_n[n] else None,
                        "sum_part_wall_s": round(wall_by_n[n], 3),
                        "failures": 0,
                        "status": "PASS",
                    }
                    tag = "EXACT" if exact_match else f"PASS_DELTA({delta_visits:+d} visits)"
                    print(
                        f"OK {done_counts:2d}/40  n={n:4d}  {cases[n]['type']:9s}  roots={actual[0]:6d}  "
                        f"visits={actual[1]:8d} (exp {expected[1]:8d})  depth={actual[2]:2d}  [{tag}]  "
                        f"elapsed={time.perf_counter()-t0:.1f}s",
                        flush=True,
                    )

        total_wall = time.perf_counter() - t0
        assert done_counts == 40
        exact_matches = sum(1 for v in per_count.values() if v["exact_match"])
        summary = {
            "compiler": version,
            "flags": flags,
            "jobs": jobs,
            "total_counts": 40,
            "passed_counts": done_counts,
            "failed_counts": 0,
            "exact_visit_matches": exact_matches,
            "visit_delta_counts": [
                {"n": v["n"], "delta": v["visit_delta"], "actual": v["actual_cover"], "expected": v["expected_cover"]}
                for v in sorted(per_count.values(), key=lambda x: x["n"])
                if not v["exact_match"]
            ],
            "total_wall_s": round(total_wall, 2),
            "sum_reported_cpu_s": round(sum(v["reported_cpu_s"] or 0.0 for v in per_count.values()), 2),
            "per_count": per_count,
        }
        OUT_RECEIPT.write_text(json.dumps(summary, indent=2) + "\n")
        print(
            f"COMPLETE 40/40 counts PASS (0 failures). Exact visit matches: {exact_matches}/40. "
            f"Wall: {total_wall:.2f}s. Wrote {OUT_RECEIPT}",
            flush=True,
        )


if __name__ == "__main__":
    main()
