"""Lane r1112: write the mutated certificates of controls-plan.json.

`static` writes the mutants that need no result of this lane (S1, K1, K3 to K10) into a
directory, with a manifest of their SHA-256 digests and exact premises. `least` writes
S2 and S3 from the least pose a decision receipt of r1112_decide.py found. The files are
in the format's own layout, so the standing verifier and the clean-room decider read the
same bytes.

    python3 r1112_controls.py static CAND.json.gz HOSONO.json.gz OUTDIR
    python3 r1112_controls.py least CAND.json.gz DECIDE.json [DECIDE.json ...] OUTDIR
"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1112_common as rc  # noqa: E402


def tok(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def emit(outdir: Path, name: str, cert: rc.Cert, change: str, manifest: list[dict[str, object]]) -> None:
    path = outdir / f"{name}.json.gz"
    rc.write(cert, path)
    back = rc.load(path)
    assert back.rows == cert.rows and back.side == cert.side and back.core == cert.core
    manifest.append(
        {
            "id": name,
            "file": path.name,
            "change": change,
            "sha256": back.raw_sha256,
            "L": tok(cert.side),
            "B": tok(cert.core),
            "step": tok(cert.step) if cert.step is not None else None,
            "last": cert.last,
            "total_mass": tok(cert.total_mass),
            "premises_hold": rc.premises(cert)["ok"],
        }
    )


def static(cand_path: str, hosono_path: str, outdir: Path) -> None:
    cand, base = rc.load(cand_path), rc.load(hosono_path)
    assert cand.step is not None and cand.last is not None
    lam = cand.side / base.side
    plain = base.core * lam
    manifest: list[dict[str, object]] = []
    emit(outdir, "S1-masses-99_100", rc.scaled_masses(cand, F(99, 100)), "every mass times 99/100", manifest)
    emit(
        outdir, "K1-plain-step-8600", rc.dilated(base, lam, plain, F(1, 8600), 3563),
        "hosono times lambda, B = B_old lambda, step 1/8600, last 3563", manifest,
    )  # fmt: skip
    emit(outdir, "K3-plain-core-declared-net", replace(cand, core=plain), "cand with B = B_old lambda", manifest)
    emit(outdir, "K4-core-99994", replace(cand, core=F(99994, 100000)), "cand with B = 99994/100000", manifest)
    emit(
        outdir, "K5-step-14200", replace(cand, step=F(1, 14200), last=5882),
        "cand with step 1/14200, last 5882", manifest,
    )  # fmt: skip
    emit(outdir, "K6-last-5923", replace(cand, last=5923), "cand with last 5923", manifest)
    emit(outdir, "K7-no-proof-net", replace(cand, step=None, last=None), "cand without proof_net", manifest)
    f8 = F(11957, 11955)
    emit(
        outdir, "K8-side-plus-1_2000", rc.dilated(base, f8, cand.core, cand.step, cand.last),
        "hosono times 11957/11955, L = 11957/2000, declared B and net", manifest,
    )  # fmt: skip
    side9 = cand.side + cand.step
    emit(
        outdir, "K9-side-plus-net-step", rc.dilated(base, side9 / base.side, cand.core, cand.step, cand.last),
        "hosono times (2989/500 + 1/14300)/(2391/400), declared B and net", manifest,
    )  # fmt: skip
    emit(
        outdir, "K10-side-alone-plus-net-step", replace(cand, side=side9),
        "cand with L = 2989/500 + 1/14300, rows untouched", manifest,
    )  # fmt: skip
    doc = {
        "program": "r1112_controls.py static",
        "candidate_sha256": cand.raw_sha256,
        "hosono_sha256": base.raw_sha256,
        "lambda": tok(lam),
        "B_plain": tok(plain),
        "mutants": manifest,
    }
    (outdir / "manifest-static.json").write_text(json.dumps(doc, indent=1) + "\n")
    print(json.dumps([(m["id"], m["premises_hold"]) for m in manifest]))


def least(cand_path: str, receipts: list[str], outdir: Path) -> None:
    cand = rc.load(cand_path)
    best: tuple[F, int, F, F] | None = None
    for path in receipts:
        for rec in json.loads(Path(path).read_text())["records"]:
            if "least_pose_exact" in rec:
                value = F(rec["least_pose_exact"])
                if best is None or value < best[0]:
                    best = (value, int(rec["r"]), F(rec["least_pose"][0]), F(rec["least_pose"][1]))
    assert best is not None
    value, r, x, y = best
    rects = rc.expand(cand)
    again = rc.capture(rects, cand.core, rc.tangent(cand, r), x, y)
    assert again == value
    target = 1 - F(1, 10**6)
    manifest: list[dict[str, object]] = []
    emit(
        outdir, "S2-near-threshold", rc.scaled_masses(cand, target / value),
        f"every mass times (1 - 1e-6)/capture at direction {r}", manifest,
    )  # fmt: skip
    # S3: the row whose eight images contribute most at the least pose, lowered alone
    contrib: list[F] = []
    for row in cand.rows:
        one = replace(cand, rows=(row,))
        got = rc.capture(rc.expand(one), cand.core, rc.tangent(cand, r), x, y)
        assert isinstance(got, F)
        contrib.append(got)
    assert sum(contrib, F(0)) == value
    k = max(range(len(contrib)), key=lambda i: contrib[i])
    need = value - target  # the capture this row must give up
    assert contrib[k] > need
    factor = 1 - need / contrib[k]
    rows = list(cand.rows)
    rows[k] = (*rows[k][:4], rows[k][4] * factor)
    lowered = replace(cand, rows=tuple(rows), total_mass=sum((row[4] for row in rows), F(0)))
    check = rc.capture(rc.expand(lowered), cand.core, rc.tangent(cand, r), x, y)
    assert check == target
    emit(outdir, "S3-one-row-lowered", lowered, f"row {k} times {tok(factor)}", manifest)
    doc = {
        "program": "r1112_controls.py least",
        "candidate_sha256": cand.raw_sha256,
        "least_pose": {"r": r, "x": tok(x), "y": tok(y), "capture": tok(value), "capture_float": float(value)},
        "target_capture": tok(target),
        "S3_row": k,
        "S3_row_contribution": float(contrib[k]),
        "S3_factor": float(factor),
        "mutants": manifest,
    }
    (outdir / "manifest-least.json").write_text(json.dumps(doc, indent=1) + "\n")
    print(json.dumps(doc["least_pose"]), "row", k, float(contrib[k]))


def main() -> int:
    if len(sys.argv) >= 5 and sys.argv[1] == "static":
        out = Path(sys.argv[4])
        out.mkdir(parents=True, exist_ok=True)
        static(sys.argv[2], sys.argv[3], out)
        return 0
    if len(sys.argv) >= 5 and sys.argv[1] == "least":
        out = Path(sys.argv[-1])
        out.mkdir(parents=True, exist_ok=True)
        least(sys.argv[2], sys.argv[3:-1], out)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
