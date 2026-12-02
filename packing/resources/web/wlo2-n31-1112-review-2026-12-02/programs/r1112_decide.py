"""Lane r1112: decide the coverage of a format M certificate, clean-room.

Direction 0 goes to r1112_axis (the vertex argument). Directions r >= 1 go to
r1112_bnb.c, which proves boxes of centres; whenever it reports a candidate, the pose is
evaluated here in exact rationals (r1112_common.capture) and only an exact capture below
the threshold, at a centre of the exact domain, is a refusal.

Per-direction verdicts:
  DECIDED         every centre of [L/2, U_r]^2 captures at least the threshold
  REFUSED_EXACT   an exact witness below the threshold, in the domain
  UNDECIDED       depth or box budget reached, or a candidate the exact value did not
                  confirm

    python3 r1112_decide.py CERT.json.gz --directions 0-5924 --out OUT.json
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import struct
import subprocess
import sys
import tempfile
import time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1112_common as rc  # noqa: E402

BNB_SOURCE = HERE / "r1112_bnb.c"
CFLAGS = ["-O2", "-std=c11", "-ffp-contract=off", "-fno-fast-math"]


def build_bnb(workdir: Path) -> Path:
    exe = workdir / "r1112_bnb"
    subprocess.run(["gcc", *CFLAGS, "-o", str(exe), str(BNB_SOURCE), "-lm"], check=True)
    return exe


def write_measure(rects: list[tuple[F, F, F, F, F]], path: Path) -> None:
    """Each coordinate as a pair of doubles around it, the density and mass rounded down."""
    with path.open("wb") as out:
        out.write(struct.pack("<i", len(rects)))
        for x0, y0, x1, y1, dens in rects:
            mass = dens * (x1 - x0) * (y1 - y0)
            out.write(
                struct.pack(
                    "<10d",
                    rc.f_dn(x0), rc.f_up(x0), rc.f_dn(x1), rc.f_up(x1),
                    rc.f_dn(y0), rc.f_up(y0), rc.f_dn(y1), rc.f_up(y1),
                    rc.f_dn(dens), rc.f_dn(mass),
                )
            )  # fmt: skip


def job_prefix(cert: rc.Cert, r: int) -> tuple[str, F, F, F]:
    """The direction's parameters as hex floats: c s H hh lo hi, and the exact domain."""
    t = rc.tangent(cert, r)
    c, s = rc.cos_sin(t)
    lo, hi = cert.side / 2, rc.domain_upper(cert, r)
    half = cert.core / 2
    fields = [float(c), float(s), rc.f_dn(half), rc.f_up(half), rc.f_dn(lo), rc.f_up(hi)]
    return " ".join(v.hex() for v in fields), t, lo, hi


def clamp(v: float, lo: F, hi: F) -> F:
    return min(max(F(v), lo), hi)


def tok(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


class Decider:
    """One certificate, its expansion and measure file, and a compiled branch and bound."""

    def __init__(self, cert: rc.Cert, workdir: Path, *, images: bool = True) -> None:
        self.cert = cert
        self.rects = rc.expand(cert, images=images)
        self.workdir = workdir
        self.exe = build_bnb(workdir)
        self.measure = workdir / f"measure-{os.getpid()}-{id(self)}.bin"
        write_measure(self.rects, self.measure)

    def exact(self, r: int, x: F, y: F) -> F:
        got = rc.capture(self.rects, self.cert.core, rc.tangent(self.cert, r), x, y)
        assert isinstance(got, F)
        return got

    def run_jobs(self, lines: list[str], workers: int = 1) -> list[dict[str, object]]:
        """Feed job lines to `workers` processes; results in the order given."""
        chunks = [c for c in (lines[i::workers] for i in range(workers)) if c]
        procs = []
        results = []
        for w, chunk in enumerate(chunks):
            jobs = self.workdir / f"jobs-{os.getpid()}-{id(self)}-{w}.txt"
            done = self.workdir / f"done-{os.getpid()}-{id(self)}-{w}.jsonl"
            jobs.write_text("\n".join(chunk) + "\n")
            results.append(done)
            # files on both ends, so no pipe can stall a worker
            with jobs.open() as feed, done.open("w") as sink:
                procs.append(subprocess.Popen([str(self.exe), str(self.measure)], stdin=feed, stdout=sink))
        outs: list[list[dict[str, object]]] = []
        for proc, done in zip(procs, results, strict=True):
            if proc.wait() != 0:
                raise RuntimeError("the branch and bound exited nonzero")
            outs.append([json.loads(line) for line in done.read_text().splitlines()])
        merged: list[dict[str, object]] = [{}] * len(lines)
        for w, got in enumerate(outs):
            if len(got) != len(chunks[w]):
                raise RuntimeError("the branch and bound lost a job")
            for k, rec in enumerate(got):
                merged[w + k * workers] = rec
        return merged

    def decide(
        self,
        directions: list[int],
        *,
        threshold: F = F(1),
        kmax: int = 16,
        maxboxes: int = 50_000_000,
        workers: int = 1,
        poses: bool = True,
        thresholds: dict[int, F] | None = None,
    ) -> list[dict[str, object]]:
        cert = self.cert
        rotated = [r for r in directions if r >= 1]
        info = {r: job_prefix(cert, r) for r in rotated}
        at = {r: (thresholds or {}).get(r, threshold) for r in directions}
        lines = [f"decide {r} {info[r][0]} {rc.f_up(at[r]).hex()} {kmax} {maxboxes}" for r in rotated]
        raw = self.run_jobs(lines, workers) if lines else []
        records: list[dict[str, object]] = []
        for r, rec in zip(rotated, raw, strict=True):
            _, _, lo, hi = info[r]
            out: dict[str, object] = {
                "r": r,
                "boxes": rec["boxes"],
                "accepted": rec["accepted"],
                "strips_tried": rec["strips_tried"],
                "strips_won": rec["strips_won"],
                "maxdepth": rec["maxdepth"],
                "cpu": rec["cpu"],
            }
            status = rec["status"]
            if status == "DECIDED":
                out["verdict"] = "DECIDED"
                out["least_accepted_bound"] = float.fromhex(str(rec["least_bound"]))
                if poses and rec["least_est"] != "inf":
                    x = clamp(float.fromhex(str(rec["est_x"])), lo, hi)
                    y = clamp(float.fromhex(str(rec["est_y"])), lo, hi)
                    value = self.exact(r, x, y)
                    out["least_pose"] = [tok(x), tok(y)]
                    out["least_pose_exact"] = tok(value)
                    out["least_pose_capture"] = float(value)
            elif status == "CANDIDATE":
                x = clamp(float.fromhex(str(rec["cand_x"])), lo, hi)
                y = clamp(float.fromhex(str(rec["cand_y"])), lo, hi)
                value = self.exact(r, x, y)
                out["witness"] = [tok(x), tok(y)]
                out["witness_exact"] = tok(value)
                out["witness_capture"] = float(value)
                out["estimate"] = float.fromhex(str(rec["cand_est"]))
                out["verdict"] = "REFUSED_EXACT" if value < at[r] else "UNDECIDED"
                if value >= at[r]:
                    out["why"] = "candidate not confirmed by the exact value"
            else:
                out["verdict"] = "UNDECIDED"
                out["why"] = "depth limit" if status == "DEPTH" else "box budget"
                out["stuck"] = [
                    float.fromhex(str(rec["stuck_x"])), float.fromhex(str(rec["stuck_y"]))
                ]  # fmt: skip
            records.append(out)
        if 0 in directions:
            import r1112_axis  # noqa: PLC0415

            records.insert(0, r1112_axis.decide_axis(cert, self.rects, at[0]))
        return records

    def minimize(
        self, starts: dict[int, F], tau: F, *, kmax: int = 16, maxboxes: int = 20_000_000, workers: int = 1
    ) -> list[dict[str, object]]:
        """Bracket each rotated direction's least capture: [final threshold, exact pose value]."""
        rotated = sorted(r for r in starts if r >= 1)
        info = {r: job_prefix(self.cert, r) for r in rotated}
        lines = [
            f"minimize {r} {info[r][0]} {rc.f_up(starts[r]).hex()} {kmax} {maxboxes} {float(tau).hex()}"
            for r in rotated
        ]
        raw = self.run_jobs(lines, workers) if lines else []
        out: list[dict[str, object]] = []
        for r, rec in zip(rotated, raw, strict=True):
            _, _, lo, hi = info[r]
            row: dict[str, object] = {"r": r, "boxes": rec["boxes"], "maxdepth": rec["maxdepth"], "cpu": rec["cpu"]}
            row["complete"] = rec["status"] == "DECIDED"
            row["lower"] = float.fromhex(str(rec["final_T"])) if row["complete"] else None
            if rec["least_est"] != "inf":
                x = clamp(float.fromhex(str(rec["est_x"])), lo, hi)
                y = clamp(float.fromhex(str(rec["est_y"])), lo, hi)
                value = self.exact(r, x, y)
                row["pose"] = [tok(x), tok(y)]
                row["upper_exact"] = tok(value)
                row["upper"] = float(value)
            out.append(row)
        return out

    def scan(self, directions: list[int], points: int, workers: int = 1) -> list[dict[str, object]]:
        """Float estimates on the wall and the diagonal, then the least pose exactly."""
        rotated = [r for r in directions if r >= 1]
        info = {r: job_prefix(self.cert, r) for r in rotated}
        raw = self.run_jobs([f"scan {r} {info[r][0]} {points}" for r in rotated], workers)
        out: list[dict[str, object]] = []
        for r, rec in zip(rotated, raw, strict=True):
            _, _, lo, hi = info[r]
            x = clamp(float.fromhex(str(rec["est_x"])), lo, hi)
            y = clamp(float.fromhex(str(rec["est_y"])), lo, hi)
            value = self.exact(r, x, y)
            out.append(
                {
                    "r": r,
                    "points": rec["points"],
                    "least_estimate": float.fromhex(str(rec["least_est"])),
                    "pose": [tok(x), tok(y)],
                    "exact": tok(value),
                    "capture": float(value),
                    "cpu": rec["cpu"],
                }
            )
        return out

    def box_bound(self, r: int, box: tuple[float, float, float, float], k: int) -> tuple[float, float]:
        prefix = job_prefix(self.cert, r)[0]
        line = f"box {r} {prefix} " + " ".join(v.hex() for v in box) + f" {k}"
        rec = self.run_jobs([line])[0]
        return float.fromhex(str(rec["ebound"])), float.fromhex(str(rec["bound"]))

    def estimate(self, r: int, x: float, y: float) -> float:
        prefix = job_prefix(self.cert, r)[0]
        rec = self.run_jobs([f"pose {r} {prefix} {x.hex()} {y.hex()}"])[0]
        return float.fromhex(str(rec["est"]))


def parse_directions(spec: str, last: int) -> list[int]:
    if spec == "all":
        return list(range(last + 1))
    out: list[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        elif ":" in part:  # a:b:step
            a, b, step = (int(v) for v in part.split(":"))
            out.extend(range(a, b + 1, step))
        else:
            out.append(int(part))
    return sorted({r for r in out if 0 <= r <= last})


def summarize(records: list[dict[str, object]]) -> dict[str, object]:
    by: dict[str, int] = {}
    for rec in records:
        by[str(rec["verdict"])] = by.get(str(rec["verdict"]), 0) + 1
    decided = [r for r in records if r["verdict"] == "DECIDED" and "least_accepted_bound" in r]
    posed = [r for r in records if "least_pose_capture" in r]
    out: dict[str, object] = {
        "directions": len(records),
        "verdicts": by,
        "refused": [r["r"] for r in records if r["verdict"] == "REFUSED_EXACT"],
        "undecided": [r["r"] for r in records if r["verdict"] == "UNDECIDED"],
        "boxes": sum(int(str(r.get("boxes", 0))) for r in records),
        "cpu_seconds_branch_and_bound": round(sum(float(str(r.get("cpu", 0))) for r in records), 3),
    }
    if decided:
        low = min(decided, key=lambda r: float(str(r["least_accepted_bound"])))
        out["least_accepted_bound"] = [low["least_accepted_bound"], low["r"]]
    if posed:
        low = min(posed, key=lambda r: float(str(r["least_pose_capture"])))
        out["least_exact_capture_found"] = [low["least_pose_capture"], low["r"], low["least_pose"]]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--directions", default="all")
    ap.add_argument("--threshold", default="1")
    ap.add_argument("--kmax", type=int, default=16)
    ap.add_argument("--maxboxes", type=int, default=50_000_000)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--no-poses", action="store_true")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    started = time.time()
    cert = rc.load(args.cert)
    prem = rc.premises(cert)
    doc: dict[str, object] = {
        "program": "r1112_decide.py",
        "certificate": {"path": args.cert, "sha256": cert.raw_sha256, "json_sha256": cert.json_sha256},
        "premises": prem,
        "threshold": args.threshold,
        "kmax": args.kmax,
    }
    if prem["ok"] is not True:
        doc["status"] = "PREMISES_FAIL"
        Path(args.out).write_text(json.dumps(doc, indent=1) + "\n")
        print("PREMISES_FAIL")
        return 2
    assert cert.last is not None
    directions = parse_directions(args.directions, cert.last)
    with tempfile.TemporaryDirectory() as tmp:
        decider = Decider(cert, Path(tmp))
        records = decider.decide(
            directions,
            threshold=F(args.threshold),
            kmax=args.kmax,
            maxboxes=args.maxboxes,
            workers=args.workers,
            poses=not args.no_poses,
        )
    doc["expanded_rectangles"] = len(decider.rects)
    doc["requested"] = args.directions
    doc["summary"] = summarize(records)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN), resource.getrusage(resource.RUSAGE_SELF)
    doc["cpu_seconds_total"] = round(sum(u.ru_utime + u.ru_stime for u in usage), 1)
    doc["wall_seconds"] = round(time.time() - started, 1)
    verdicts = doc["summary"]["verdicts"]  # type: ignore[index]
    doc["status"] = (
        "REFUSED" if verdicts.get("REFUSED_EXACT") else "UNDECIDED" if verdicts.get("UNDECIDED") else "DECIDED"
    )
    doc["records"] = records
    Path(args.out).write_text(json.dumps(doc, indent=1) + "\n")
    print(doc["status"], json.dumps(doc["summary"])[:600])
    return 0 if doc["status"] == "DECIDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
