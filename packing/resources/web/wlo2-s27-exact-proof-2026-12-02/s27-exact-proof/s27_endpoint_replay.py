"""Generate and exactly replay one centred subboard exclusion for the endpoint class.

Requires the same pinned sqlib.py, engine, and e1check as s27_feasibility.py.
Example: python3 -B s27_endpoint_replay.py ENGINE_DIR 5.70 192
Use --replay PATH to verify a saved gzip without running the search.
With --save PATH the accepted plaintext certificate is stored as deterministic gzip.
"""
import argparse
import gzip
import hashlib
import json
import shutil
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path
from s27_feasibility import BOARD, CORE, marks, load_module

VACANCIES = (11, 12, 13, 19, 20)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine_dir", type=Path)
    parser.add_argument("side", type=Fraction)
    parser.add_argument("bins", type=int)
    parser.add_argument("--nodes", type=int, default=120)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--save", type=Path)
    mode.add_argument("--replay", type=Path)
    args = parser.parse_args()
    if not 5 < args.side < BOARD:
        parser.error("subboard side must lie between 5 and the mark board side")
    directory = args.engine_dir.resolve()
    lib = load_module("sqlib", directory / "sqlib.py")
    shift = (BOARD - args.side) / 2
    points = [(x-shift, y-shift) for x, y in marks()]
    active = sorted(set(range(len(points))) - set(VACANCIES))
    grid = lib.angle_grid(args.bins)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        (tmp/"config").write_text(f"L {args.side}\nRHO {CORE/2}\nN 27\nMARKS 32\n" +
                                  "".join(f"{x} {y}\n" for x, y in points))
        cert = tmp/"certificate"
        if args.replay:
            with gzip.open(args.replay, "rb") as source, cert.open("wb") as target:
                shutil.copyfileobj(source, target)
        else:
            result = lib.run_engine(args.side, CORE/2, points, active, active,
                                    K=args.bins, grid=grid, maxnodes=args.nodes,
                                    cert=str(tmp/"tree"), workdir=td)
            if result["result"] != "EXCLUDED":
                raise SystemExit(f"Producer: {result['result']}")
            lib.write_bundle(str(cert), args.side, CORE/2, points, active, active, grid, str(tmp/"tree"))
        header = lib.header_text(args.side, CORE/2, points, active, active, grid).encode()
        with cert.open("rb") as data:
            if data.read(len(header)) != header:
                raise ValueError("Certificate header differs from the requested problem")
        key = ",".join(map(str, VACANCIES))
        replay = subprocess.run([directory/"e1check","config","certificate",key], cwd=tmp,
                                capture_output=True, text=True, check=True)
        if not replay.stdout.startswith("ACCEPT certificate U="+key+" "):
            raise RuntimeError(replay.stdout)
        with cert.open("rb") as data:
            digest = hashlib.file_digest(data, "sha256").hexdigest()
        if args.save:
            with cert.open("rb") as data, args.save.open("xb") as output:
                with gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as archive:
                    shutil.copyfileobj(data, archive)
        print(json.dumps(dict(side=str(args.side), board=str(BOARD), bins=args.bins,
                              vacancies=VACANCIES, **({} if args.replay else dict(maxnodes=args.nodes, nodes=result["nodes"])),
                              plain_bytes=cert.stat().st_size, sha256=digest,
                              checker=replay.stdout.strip()), indent=2))


if __name__ == "__main__":
    main()
