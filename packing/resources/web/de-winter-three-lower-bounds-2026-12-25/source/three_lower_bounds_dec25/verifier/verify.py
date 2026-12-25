"""Generalized rigorous proof verifier driver (standard library + GCC with overflow traps)."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import lzma, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import Table, check, upright, spots

root = Path(__file__).resolve().parent

def digest(path):
    h = sha256()
    with Path(path).open("rb") as s:
        for chunk in iter(lambda: s.read(1024**2), b""):
            h.update(chunk)
    return h.hexdigest()

def compile_c(args, name, work, K, N, gap):
    compiler = args.cc
    if not shutil.which(compiler):
        raise SystemExit("Install 64-bit GCC with __int128 support.")
    exe = work / (name + (".exe" if os.name == "nt" else ""))
    flags = [
        "-O3", "-std=gnu11",
        f"-DBOARD={K}", f"-DTARGET={N}", f"-DGAP={gap}",
        "-fsanitize-undefined-trap-on-error",
    ]
    if args.strict or name == "probe" or args.mode == "alternate":
        flags.append("-fsanitize=undefined,bounds")
    else:
        flags.append("-fsanitize=signed-integer-overflow,shift")
    if not args.portable:
        flags.append("-march=native")
    if args.threads != 1 and name != "probe":
        flags.append("-fopenmp")
    if args.mode == "alternate" and name == "verify":
        flags.append("-DALTERNATE=1")
    subprocess.run([compiler, *flags, str(root / "src" / (name + ".c")), "-o", str(exe)], check=True)
    return exe

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cert", type=Path, help="path to SHRINK certificate")
    p.add_argument("--target", type=int, required=True, help="target square count N")
    p.add_argument("mode", choices=("quick", "audit", "full", "alternate", "guided"), default="full", nargs="?")
    p.add_argument("--guide", type=Path, help="path to .xz or plain guide (for guided mode)")
    p.add_argument("--write-guide", type=Path, help="write plain guide or .xz guide in full mode")
    p.add_argument("--cc", default=os.getenv("CC", "gcc"))
    p.add_argument("--threads", type=int, default=min(12, os.cpu_count() or 1))
    p.add_argument("--portable", action="store_true")
    p.add_argument("--strict", action="store_true")
    args = p.parse_args()

    os.environ["OMP_NUM_THREADS"] = str(args.threads)
    os.environ["OMP_WAIT_POLICY"] = "PASSIVE"
    t0 = time.perf_counter()

    tab = Table(args.cert, args.target)
    tab.describe()
    upright(tab)
    sys.stdout.flush()

    if args.mode == "quick":
        print("Quick checks passed. Tilted tiles still require full or guided replay.")
        return

    with tempfile.TemporaryDirectory(prefix=f"tiles{tab.target}-") as name:
        work = Path(name)
        if args.mode == "audit":
            spots(tab, compile_c(args, "probe", work, tab.K, tab.target, tab.gap), args.cert)
            print("Spot checks passed.")
            return
        if args.mode == "guided":
            check(args.guide and args.guide.exists(), "guide required")
            if args.guide.suffix == ".xz":
                tree = work / "guide.txt"
                with lzma.open(args.guide, "rb") as src, tree.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
            else:
                tree = args.guide
            exe = compile_c(args, "replay", work, tab.K, tab.target, tab.gap)
            print("Mode guided threads", args.threads, flush=True)
            subprocess.run([str(exe), str(args.cert), str(tree)], check=True)
        else:
            exe = compile_c(args, "verify", work, tab.K, tab.target, tab.gap)
            cmd = [str(exe), str(args.cert)]
            tmp_guide = None
            if args.write_guide:
                if args.write_guide.suffix == ".xz":
                    tmp_guide = work / "guide.txt"
                    cmd.append(str(tmp_guide))
                else:
                    cmd.append(str(args.write_guide))
            print("Mode", args.mode, "threads", args.threads, flush=True)
            subprocess.run(cmd, check=True)
            if tmp_guide is not None:
                print("Compressing guide to", args.write_guide, flush=True)
                with tmp_guide.open("rb") as src, lzma.open(args.write_guide, "wb", preset=6) as dst:
                    shutil.copyfileobj(src, dst)
                print("Guide SHA256 (uncompressed)", digest(tmp_guide))
                print("Guide.xz SHA256", digest(args.write_guide))
        side_frac = F(tab.K * tab.step, 32768)
        print(f"PASS  s({tab.target}) > {side_frac} = {float(side_frac)}   elapsed {time.perf_counter()-t0:.1f} s")

if __name__ == "__main__":
    main()
