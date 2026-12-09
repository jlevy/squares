"""Lane r1177: decide the wall strips of a format M measure embedded in a larger board.

For each bin (a, b, node, core) the strip W(bin) of r1177_common.strip is the set of
centres of every folded unit square of the bin that lies in K' = [-eta, L + eta]^2 and
crosses the wall x = L of the old board K = [0, L]^2. The program tries to prove that
the closed core of side `core` at the node, centred anywhere in W(bin), has measure at
least the threshold. Bins with node 0 go to r1177_axis (the vertex argument), the others
to r1177_bnb.c; a candidate it reports is evaluated here in exact rationals.

Per-bin verdicts:
  DECIDED          every centre of W(bin) captures at least the threshold
  REFUSED_CORE     an exact core capture below the threshold at a centre of W(bin); the
                   unit squares tried at that place still capture at least the threshold
  REFUTED_SQUARE   an exact unit-square capture below the threshold, the square inside K'
  UNDECIDED        depth, box or CPU limit, or a candidate the exact value did not confirm
  PREMISE_FAIL     the bin's premise is false; nothing was searched
  VACUOUS          the bin lies wholly above tan(pi/8), so it holds no folded square; it
                   proves nothing and must not be counted in a cover

    python3 r1177_decide.py CERT.json.gz --eta 481/4000000 --total 30999999999/1000000000 \
        --bins all --workers 3 --workdir DIR --out OUT.json
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import struct
import subprocess
import sys
import time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_axis  # noqa: E402
import r1177_common as rc  # noqa: E402

BNB_SOURCE = HERE / "r1177_bnb.c"
CFLAGS = ["-O2", "-std=c11", "-ffp-contract=off", "-fno-fast-math"]


def build_bnb(workdir: Path) -> Path:
    exe = workdir / "r1177_bnb"
    subprocess.run(["gcc", *CFLAGS, "-o", str(exe), str(BNB_SOURCE), "-lm"], check=True)
    return exe


def write_measure(rects: list[rc.Rect], path: Path) -> None:
    """Each coordinate as a pair of doubles around it, the density and mass rounded down."""
    with path.open("wb") as out:
        out.write(struct.pack("<i", len(rects)))
        for x0, y0, x1, y1, dens in rects:
            mass = dens * (x1 - x0) * (y1 - y0)
            fields = [
                rc.f_dn(x0), rc.f_up(x0), rc.f_dn(x1), rc.f_up(x1),
                rc.f_dn(y0), rc.f_up(y0), rc.f_dn(y1), rc.f_up(y1),
                rc.f_dn(dens), rc.f_dn(mass),
            ]  # fmt: skip
            out.write(struct.pack("<10d", *fields))


def clamp(v: F, lo: F, hi: F) -> F:
    return min(max(v, lo), hi)


def hexf(rec: dict[str, object], name: str) -> float:
    return float.fromhex(str(rec[name]))


class Decider:
    """One expanded measure on K = [0, side]^2, a margin eta, and a compiled branch and bound."""

    def __init__(self, rects: list[rc.Rect], side: F, eta: F, workdir: Path) -> None:
        self.rects = rects
        self.side = side
        self.eta = eta
        self.workdir = workdir
        workdir.mkdir(parents=True, exist_ok=True)
        self.exe = build_bnb(workdir)
        self.tag = f"{os.getpid()}-{id(self)}"
        self.measure = workdir / f"measure-{self.tag}.bin"
        write_measure(rects, self.measure)

    def exact(self, core: F, t: F, x: F, y: F) -> F:
        return rc.capture(self.rects, core, t, x, y)

    def job_prefix(self, b: rc.Bin) -> str:
        c, s = rc.cos_sin(b.node)
        xlo, xhi, ylo, yhi = rc.strip(b, self.side, self.eta)
        half = b.core / 2
        fields = [
            float(c), float(s), rc.f_dn(half), rc.f_up(half),
            rc.f_dn(xlo), rc.f_up(xhi), rc.f_dn(ylo), rc.f_up(yhi),
        ]  # fmt: skip
        return " ".join(v.hex() for v in fields)

    def run_jobs(self, lines: list[str], workers: int = 1) -> list[dict[str, object]]:
        """Feed job lines to `workers` processes; results in the order given."""
        chunks = [c for c in (lines[i::workers] for i in range(workers)) if c]
        procs: list[subprocess.Popen[bytes]] = []
        results: list[Path] = []
        stamp = f"{self.tag}-{time.monotonic_ns()}"
        for w, chunk in enumerate(chunks):
            jobs = self.workdir / f"jobs-{stamp}-{w}.txt"
            done = self.workdir / f"done-{stamp}-{w}.jsonl"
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
                merged[w + k * len(chunks)] = rec
        return merged

    def square_witness(self, b: rc.Bin, x: F, y: F, threshold: F) -> dict[str, object] | None:
        """A unit square of the bin inside K' near (x, y) with exact capture below the threshold."""
        lo, hi = -self.eta, self.side + self.eta
        tried: list[dict[str, object]] = []
        for t in (b.a, b.node):
            if not rc.below_fold(t):
                continue
            half = rc.rho(t)
            cx, cy = clamp(x, lo + half, hi - half), clamp(y, lo + half, hi - half)
            if not rc.inside_board(F(1), t, cx, cy, lo, hi):
                continue
            value = self.exact(F(1), t, cx, cy)
            row: dict[str, object] = {
                "tangent": rc.tok(t),
                "centre": [rc.tok(cx), rc.tok(cy)],
                "exact": rc.tok(value),
                "capture": float(value),
                "crosses_old_wall": cx + half > self.side,
            }
            if value < threshold:
                return row
            tried.append(row)
        return {"none_below": tried}

    def decide(
        self,
        bins: list[rc.Bin],
        *,
        threshold: F = F(1),
        kmax: int = 16,
        maxboxes: int = 200_000_000,
        maxcpu: float = 1500.0,
        workers: int = 1,
        poses: int = 0,
    ) -> list[dict[str, object]]:
        records: dict[int, dict[str, object]] = {}
        rotated: list[rc.Bin] = []
        for b in bins:
            prem = rc.bin_premise(b)
            base: dict[str, object] = {
                "key": b.key,
                "bin": [rc.tok(b.a), rc.tok(b.b), rc.tok(b.node), rc.tok(b.core)],
            }
            if prem["meets_fold"] is not True:
                # no folded square (angle at most pi/4) has its half-angle tangent in this bin
                records[b.key] = {**base, "verdict": "VACUOUS"}
            elif prem["ok"] is not True:
                records[b.key] = {**base, "verdict": "PREMISE_FAIL", "premise": prem}
            elif b.node == 0:
                got = r1177_axis.decide_axis(self.rects, b.core, rc.strip(b, self.side, self.eta), threshold, b.key)
                records[b.key] = {**base, **got}
                if got["verdict"] == "REFUSED_CORE":
                    wx, wy = (F(str(v)) for v in got["witness"])  # type: ignore[union-attr]
                    self._refine(records[b.key], b, wx, wy, threshold)
            else:
                rotated.append(b)
                records[b.key] = base
        lines = [
            f"decide {b.key} {self.job_prefix(b)} {rc.f_up(threshold).hex()} {kmax} {maxboxes} {maxcpu}"
            for b in rotated
        ]
        raw = self.run_jobs(lines, workers) if lines else []
        for b, rec in zip(rotated, raw, strict=True):
            out = records[b.key]
            xlo, xhi, ylo, yhi = rc.strip(b, self.side, self.eta)
            for name in ("boxes", "accepted", "strips_tried", "strips_won", "maxdepth", "cpu"):
                out[name] = rec[name]
            status = rec["status"]
            if rec["least_est"] != "inf":
                out["least_estimate"] = hexf(rec, "least_est")
                out["least_estimate_at"] = [hexf(rec, "est_x"), hexf(rec, "est_y")]
            if status == "DECIDED":
                out["verdict"] = "DECIDED"
                out["least_accepted_bound"] = hexf(rec, "least_bound")
            elif status == "CANDIDATE":
                x = clamp(F(hexf(rec, "cand_x")), xlo, xhi)
                y = clamp(F(hexf(rec, "cand_y")), ylo, yhi)
                value = self.exact(b.core, b.node, x, y)
                out["witness"] = [rc.tok(x), rc.tok(y)]
                out["witness_exact"] = rc.tok(value)
                out["witness_capture"] = float(value)
                out["estimate"] = hexf(rec, "cand_est")
                if value < threshold:
                    out["verdict"] = "REFUSED_CORE"
                    self._refine(out, b, x, y, threshold)
                else:
                    out["verdict"] = "UNDECIDED"
                    out["why"] = "candidate not confirmed by the exact value"
            else:
                out["verdict"] = "UNDECIDED"
                out["why"] = "depth limit" if status == "DEPTH" else "box or CPU budget"
                out["stuck"] = [hexf(rec, "stuck_x"), hexf(rec, "stuck_y")]
        ordered = [records[b.key] for b in bins]
        if poses:
            by_key = {b.key: b for b in bins}
            lowest = sorted(
                (r for r in ordered if r.get("verdict") == "DECIDED" and "least_estimate_at" in r),
                key=lambda r: float(str(r["least_estimate"])),
            )[:poses]
            for r in lowest:
                b = by_key[int(str(r["key"]))]
                xlo, xhi, ylo, yhi = rc.strip(b, self.side, self.eta)
                px, py = r["least_estimate_at"]  # type: ignore[misc]
                x, y = clamp(F(float(px)), xlo, xhi), clamp(F(float(py)), ylo, yhi)
                value = self.exact(b.core, b.node, x, y)
                r["least_pose"] = [rc.tok(x), rc.tok(y)]
                r["least_pose_exact"] = rc.tok(value)
                r["least_pose_capture"] = float(value)
        return ordered

    def _refine(self, out: dict[str, object], b: rc.Bin, x: F, y: F, threshold: F) -> None:
        got = self.square_witness(b, x, y, threshold)
        if got is not None and "none_below" not in got:
            out["verdict"] = "REFUTED_SQUARE"
            out["square_witness"] = got
        else:
            out["squares_tried"] = got

    def scan(self, bins: list[rc.Bin], points: int, workers: int = 1) -> list[dict[str, object]]:
        """Float estimates on three lines of each strip, for locating low places (no verdict)."""
        rotated = [b for b in bins if b.node > 0]
        raw = self.run_jobs([f"scan {b.key} {self.job_prefix(b)} {points}" for b in rotated], workers)
        return [
            {"key": b.key, "least_estimate": hexf(rec, "least_est"), "at": [hexf(rec, "est_x"), hexf(rec, "est_y")]}
            for b, rec in zip(rotated, raw, strict=True)
        ]

    def box_bound(self, b: rc.Bin, box: tuple[float, float, float, float], k: int) -> tuple[float, float]:
        line = f"box {b.key} {self.job_prefix(b)} " + " ".join(v.hex() for v in box) + f" {k}"
        rec = self.run_jobs([line])[0]
        return hexf(rec, "ebound"), hexf(rec, "bound")

    def estimate(self, b: rc.Bin, x: float, y: float) -> float:
        rec = self.run_jobs([f"pose {b.key} {self.job_prefix(b)} {x.hex()} {y.hex()}"])[0]
        return hexf(rec, "est")


def parse_keys(spec: str, last: int) -> list[int]:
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
        "bins": len(records),
        "verdicts": by,
        "not_decided": [r["key"] for r in records if r["verdict"] not in ("DECIDED", "VACUOUS")][:200],
        "vacuous": [r["key"] for r in records if r["verdict"] == "VACUOUS"],
        "boxes": sum(int(str(r.get("boxes", 0))) for r in records),
        "cpu_seconds_branch_and_bound": round(sum(float(str(r.get("cpu", 0))) for r in records), 3),
    }
    if decided:
        low = min(decided, key=lambda r: float(str(r["least_accepted_bound"])))
        out["least_accepted_bound"] = [low["least_accepted_bound"], low["key"]]
    if posed:
        low = min(posed, key=lambda r: float(str(r["least_pose_capture"])))
        out["least_exact_core_capture_found"] = [low["least_pose_capture"], low["key"], low["least_pose"]]
    return out


def load_bins(cert: rc.Cert, spec: str, bins_file: str | None, core: F | None) -> list[rc.Bin]:
    if bins_file:
        rows = json.loads(Path(bins_file).read_text())
        return [rc.Bin(int(r["key"]), F(r["a"]), F(r["b"]), F(r["node"]), F(r["core"])) for r in rows]
    if cert.step is None or cert.last is None:
        raise SystemExit("the certificate declares no net; give --bins-file")
    net = rc.net_bins(cert.step, cert.last, core if core is not None else cert.core)
    wanted = set(parse_keys(spec, cert.last))
    return [b for b in net if b.key in wanted]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cert")
    ap.add_argument("--eta", required=True, help="half the increase of the side, exact")
    ap.add_argument("--total", default="none", help="the total mass after a uniform raise, exact, or none")
    ap.add_argument("--mass-factor", default="1", help="a further factor on every mass (controls)")
    ap.add_argument("--bins", default="all")
    ap.add_argument("--bins-file")
    ap.add_argument("--core")
    ap.add_argument("--threshold", default="1")
    ap.add_argument("--kmax", type=int, default=16)
    ap.add_argument("--maxboxes", type=int, default=200_000_000)
    ap.add_argument("--maxcpu", type=float, default=1500.0)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--poses", type=int, default=0)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    started = time.time()
    cert = rc.load(args.cert)
    declared_total = cert.total_mass
    factor = F(args.mass_factor) * (F(1) if args.total == "none" else F(args.total) / cert.total_mass)
    field = rc.scaled_masses(cert, factor)
    eta = F(args.eta)
    prem = rc.measure_premises(field)
    doc: dict[str, object] = {
        "program": "r1177_decide.py",
        "certificate": {"path": args.cert, "sha256": cert.raw_sha256, "json_sha256": cert.json_sha256},
        "old_side": rc.tok(cert.side),
        "eta": rc.tok(eta),
        "new_side": rc.tok(cert.side + 2 * eta),
        "declared_total_mass": rc.tok(declared_total),
        "mass_factor_applied": rc.tok(factor),
        "field_premises": prem,
        "threshold": args.threshold,
        "kmax": args.kmax,
    }
    if prem["ok"] is not True or eta < 0:
        doc["status"] = "PREMISES_FAIL"
        rc.dump(doc, args.out)
        print("PREMISES_FAIL")
        return 2
    bins = load_bins(cert, args.bins, args.bins_file, F(args.core) if args.core else None)
    decider = Decider(rc.expand(field), cert.side, eta, Path(args.workdir))
    records = decider.decide(
        bins,
        threshold=F(args.threshold),
        kmax=args.kmax,
        maxboxes=args.maxboxes,
        maxcpu=args.maxcpu,
        workers=args.workers,
        poses=args.poses,
    )
    doc["requested"] = args.bins_file or args.bins
    summary = summarize(records)
    doc["summary"] = summary
    usage = resource.getrusage(resource.RUSAGE_CHILDREN), resource.getrusage(resource.RUSAGE_SELF)
    doc["cpu_seconds_total"] = round(sum(u.ru_utime + u.ru_stime for u in usage), 1)
    doc["wall_seconds"] = round(time.time() - started, 1)
    verdicts = summary["verdicts"]
    assert isinstance(verdicts, dict)
    if verdicts.get("REFUTED_SQUARE"):
        doc["status"] = "REFUTED"
    elif set(verdicts) <= {"DECIDED", "VACUOUS"} and verdicts.get("DECIDED"):
        doc["status"] = "DECIDED"
    else:
        doc["status"] = "NOT_DECIDED"
    doc["records"] = records
    rc.dump(doc, args.out)
    print(doc["status"], json.dumps(summary)[:700])
    return 0 if doc["status"] == "DECIDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
