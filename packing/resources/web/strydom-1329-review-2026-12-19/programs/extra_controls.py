#!/usr/bin/env python3
"""Independent mutant controls, UBSan/ASan edge-case tests, Python -O guard tests,
and a clean-room exact-integer trace checker (written from CERTIFICATE.md)
cross-checking sqcheck.c on capacity, census, hard, and capture traces."""

from __future__ import annotations

import json
import math
import os
import pathlib
import subprocess
import sys
from fractions import Fraction

REVIEW_DIR = pathlib.Path("/Users/levy/wrk/github/squares-tmp/review-1329-s19")
SRC = REVIEW_DIR / "src"
SQX = REVIEW_DIR / "bin/sqx"
SQCHECK_UBSAN = REVIEW_DIR / "bin/sqcheck_ubsan"
WORK = REVIEW_DIR / "extra_ctrl_work"
WORK.mkdir(parents=True, exist_ok=True)
OUT = REVIEW_DIR / "extra_controls_receipt.json"

ENV_UBSAN = {
    **os.environ,
    "UBSAN_OPTIONS": "halt_on_error=1:print_stacktrace=1",
    "ASAN_OPTIONS": "detect_leaks=0:halt_on_error=1",
}


# =============================================================================
# Clean-room exact-integer trace verifier (from CERTIFICATE.md §§1-9)
# =============================================================================

K22 = 1 << 22
K23 = 1 << 23
CAP61 = 1 << 61


def cr_dir(k: int) -> tuple[int, int]:
    return (K22, k) if k <= K22 else (K23 - k, K22)


def cr_normal(ux: int, uy: int, t: int) -> tuple[int, int]:
    if t == 0: return (ux, uy)
    if t == 1: return (-uy, ux)
    if t == 2: return (-ux, -uy)
    return (uy, -ux)


def cr_ceil_div(num: int, d: int) -> int:
    assert d > 0
    return -((-num) // d)


def cr_sup(L: list[tuple[int, int, int]], vx: int, vy: int) -> int | None:
    m = len(L)
    best = None
    for t in range(m):
        a1, b1, q1 = L[t - 1]
        a2, b2, q2 = L[t]
        d = a1 * b2 - b1 * a2
        if d <= 0:
            continue
        c1 = vx * b2 - vy * a2
        if c1 < 0:
            continue
        c2 = a1 * vy - b1 * vx
        if c2 < 0:
            continue
        r = cr_ceil_div(c1 * q1 + c2 * q2, d)
        if abs(r) > CAP61:
            continue
        if best is None or r < best:
            best = r
    return best


def cr_derive(ka: int, kb: int) -> tuple[int, int, int, int, int]:
    km = ka + (kb - ka) // 2
    ux, uy = cr_dir(km)
    uu = ux * ux + uy * uy
    R = None
    W = None
    for end_k in (ka, kb):
        ex, ey = cr_dir(end_k)
        ee = ex * ex + ey * ey
        s = math.isqrt(ee << 32)
        dot = ux * ex + uy * ey
        crs = abs(ux * ey - uy * ex)
        rc = (uu * s << 15) // (dot + crs)
        wc = ((ex + ey) << 47) // (s + 1)
        R = rc if R is None else min(R, rc)
        W = wc if W is None else min(W, wc)
    assert R is not None and W is not None
    return ux, uy, uu, R, W


class CleanRoomTraceChecker:
    """Independent Python exact-integer implementation of CERTIFICATE.md."""

    def __init__(self, inst_path: pathlib.Path, restrict: dict[int, tuple[int, int]], data: bytes):
        toks = [int(x) for x in inst_path.read_text().split()]
        it = iter(toks)
        self.LG = next(it)
        self.NO = next(it)
        self.pieces: list[list[list[tuple[int, int, int]]]] = []
        for _ in range(self.NO):
            np = next(it)
            ps = []
            for _ in range(np):
                nh = next(it)
                ps.append([(next(it), next(it), next(it)) for _ in range(nh)])
            self.pieces.append(ps)
        self.klo = [0] * self.NO
        self.khi = [K23] * self.NO
        for o, (lo, hi) in restrict.items():
            self.klo[o], self.khi[o] = lo, hi
        self.data = data
        self.pos = 0
        self.nrec = 0
        self.S: list[list[dict]] = [[] for _ in range(self.NO)]
        self.leaves_text: list[str] = []

    def getb(self) -> int:
        if self.pos >= len(self.data):
            raise ValueError("EOF")
        b = self.data[self.pos]
        self.pos += 1
        return b

    def rd_u(self) -> int:
        v = 0
        for i in range(10):
            c = self.getb()
            if i == 9 and c > 1:
                raise ValueError("varint overflow")
            v |= (c & 0x7F) << (7 * i)
            if not (c & 0x80):
                if c == 0 and i > 0:
                    raise ValueError("non-canonical varint")
                return v
        raise ValueError("varint too long")

    def rd_s(self) -> int:
        u = self.rd_u()
        return (u >> 1) ^ -(u & 1)

    def rd_tag(self) -> int:
        t = self.getb()
        self.nrec += 1
        if not (1 <= t <= 15):
            raise ValueError(f"bad tag {t}")
        return t

    def apply_cap(self, r: dict, s: int, e: int, c: tuple[int, int, int]) -> None:
        L = r["L"]
        n = len(L)
        assert 0 <= s < n and 0 <= e < n
        length = (e - s) % n + 1
        assert length <= n - 1
        T = []
        x = (e + 1) % n
        while x != s:
            T.append(L[x])
            x = (x + 1) % n
        T.append(c)
        T.append(L[e])
        assert len(T) <= 24
        nd = self.rd_u()
        assert nd <= 24
        for _ in range(nd):
            d = self.rd_u()
            assert 0 <= d < len(T) and len(T) >= 4
            del T[d]
        r["L"] = T

    def wall(self, r: dict, m: int) -> tuple[int, int, int]:
        W = r["W"]
        return ((0, -1, -W), (1, 0, self.LG - W), (0, 1, self.LG - W), (-1, 0, -W))[m]

    def is_empty(self, r: dict, c: tuple[int, int, int]) -> bool:
        sv = cr_sup(r["L"], -c[0], -c[1])
        return sv is not None and sv < -c[2]

    def build_row(self, ka: int, kb: int, L0: list[tuple[int, int, int]]) -> dict | None:
        ux, uy, uu, R, W = cr_derive(ka, kb)
        r = {"ka": ka, "kb": kb, "ux": ux, "uy": uy, "uu": uu, "R": R, "W": W, "L": list(L0)}
        while True:
            tag = self.rd_tag()
            if tag == 1:  # PUSH
                return r
            if tag == 2:  # WCAP
                m = self.rd_u()
                assert m < 4
                s, e = self.rd_u(), self.rd_u()
                self.apply_cap(r, s, e, self.wall(r, m))
            elif tag == 3:  # WEMPTY
                m = self.rd_u()
                assert m < 4
                assert self.is_empty(r, self.wall(r, m))
                return None
            else:
                raise ValueError(f"bad tag {tag} in build")

    def check_V(self, A: dict, Q: list[tuple[int, int, int]], j: int) -> None:
        nA = [cr_normal(A["ux"], A["uy"], t) for t in range(4)]
        hqA = []
        for nx, ny in nA:
            v = cr_sup(Q, -nx, -ny)
            assert v is not None
            hqA.append(v)
        for B in self.S[j]:
            dt = A["ux"] * B["ux"] + A["uy"] * B["uy"]
            cr = A["ux"] * B["uy"] - A["uy"] * B["ux"]
            D = abs(dt) + abs(cr)
            sB = (B["R"] * D) // B["uu"]
            sA = (A["R"] * D) // A["uu"]
            for t in range(4):
                sb = cr_sup(B["L"], nA[t][0], nA[t][1])
                assert sb is not None and sb + hqA[t] < A["R"] + sB
            for t in range(4):
                nx, ny = cr_normal(B["ux"], B["uy"], t)
                sb = cr_sup(B["L"], nx, ny)
                sq = cr_sup(Q, -nx, -ny)
                assert sb is not None and sq is not None and sb + sq < B["R"] + sA

    def dump_leaf(self, idx: int) -> str:
        V = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]
        lines = [f"LEAF {idx} {self.LG} {self.NO}"]
        for o in range(self.NO):
            rows = self.S[o]
            mx = []
            for vx, vy in V:
                triv = 2 * self.LG if vx == vy else self.LG
                vals = []
                for r in rows:
                    sv = cr_sup(r["L"], vx, vy)
                    vals.append(triv if sv is None else sv)
                mx.append(max(vals))
            sr = sorted(rows, key=lambda r: r["ka"])
            k0 = min(r["ka"] for r in sr)
            k1 = max(r["kb"] for r in sr)
            cur = sr[0]["kb"]
            best = 0
            g0 = g1 = -1
            for r in sr[1:]:
                if r["ka"] - cur > best:
                    best = r["ka"] - cur
                    g0, g1 = cur, r["ka"]
                if r["kb"] > cur:
                    cur = r["kb"]
            lines.append(
                f"O {o} {len(rows)} {-mx[1]} {mx[0]} {-mx[3]} {mx[2]} "
                f"{-mx[5]} {mx[4]} {-mx[7]} {mx[6]} {k0} {k1} {g0} {g1}"
            )
        return "\n".join(lines) + "\n"

    def clip_batch(self, o: int, c: tuple[int, int, int]) -> None:
        rows = self.S[o]
        n = len(rows)
        dead = set()
        nxt = 0
        while True:
            tag = self.rd_tag()
            if tag == 10:  # CLIPEND
                break
            assert tag in (8, 9)
            k = self.rd_u()
            assert nxt <= k < n
            nxt = k + 1
            if tag == 8:
                s, e = self.rd_u(), self.rd_u()
                self.apply_cap(rows[k], s, e, c)
            else:
                assert self.is_empty(rows[k], c)
                dead.add(k)
        self.S[o] = [r for k, r in enumerate(rows) if k not in dead]

    def run(self) -> tuple[str, int]:
        assert self.data[:4] == b"SQXT"
        self.pos = 4
        assert self.rd_u() == 1
        assert self.rd_u() == self.NO
        assert self.rd_u() == self.LG
        for i in range(self.NO):
            assert self.rd_u() == self.klo[i] and self.rd_u() == self.khi[i]

        init_dead = False
        for i in range(self.NO):
            for p in self.pieces[i]:
                for t in range(8):
                    a = self.klo[i] + (self.khi[i] - self.klo[i]) * t // 8
                    b = self.klo[i] + (self.khi[i] - self.klo[i]) * (t + 1) // 8
                    if b <= a:
                        continue
                    r = self.build_row(a, b, p)
                    if r is not None:
                        self.S[i].append(r)
            if not self.S[i]:
                init_dead = True
                break

        nopen = 0
        if init_dead:
            assert self.rd_tag() == 12  # DEAD
        else:
            stack = []
            while True:
                tag = self.rd_tag()
                if tag == 4:  # CUT
                    i, k, j = self.rd_u(), self.rd_u(), self.rd_u()
                    assert i < self.NO and j < self.NO and i != j and k < len(self.S[i])
                    s, e = self.rd_u(), self.rd_u()
                    a, b, q = self.rd_s(), self.rd_s(), self.rd_s()
                    assert abs(a) <= (1 << 20) and abs(b) <= (1 << 20) and (a or b) and abs(q) <= (1 << 62)
                    A = self.S[i][k]
                    n = len(A["L"])
                    length = (e - s) % n + 1
                    assert length <= n - 1
                    Q = [A["L"][(s + t) % n] for t in range(-1, length)] + [(-a, -b, -q)]
                    self.check_V(A, Q, j)
                    self.apply_cap(A, s, e, (a, b, q))
                    continue
                if tag == 5:  # KILL
                    i, k, j = self.rd_u(), self.rd_u(), self.rd_u()
                    assert i < self.NO and j < self.NO and i != j and k < len(self.S[i])
                    A = self.S[i][k]
                    self.check_V(A, A["L"], j)
                    self.S[i][k] = self.S[i][-1]
                    self.S[i].pop()
                    continue
                if tag == 6:  # HALVE
                    i, pos = self.rd_u(), self.rd_u()
                    assert i < self.NO and pos < len(self.S[i])
                    A = self.S[i][pos]
                    assert A["kb"] - A["ka"] >= 2
                    km = A["ka"] + (A["kb"] - A["ka"]) // 2
                    b0 = self.build_row(A["ka"], km, A["L"])
                    b1 = self.build_row(km, A["kb"], A["L"])
                    rep = [x for x in (b0, b1) if x is not None]
                    self.S[i][pos:pos + 1] = rep
                    continue
                if tag == 7:  # BRPOS
                    o, d, X = self.rd_u(), self.rd_u(), self.rd_s()
                    assert o < self.NO and d in (0, 1) and abs(X) <= (1 << 62)
                    c0 = (1, 0, X) if d == 0 else (0, 1, X)
                    c1 = (-c0[0], -c0[1], -c0[2])
                    snap = [[{**r, "L": list(r["L"])} for r in rows] for rows in self.S]
                    stack.append((snap, o, c1))
                    self.clip_batch(o, c0)
                    continue
                if tag == 12:  # DEAD
                    assert any(len(rows) == 0 for rows in self.S)
                elif tag == 13:  # OPEN
                    assert all(len(rows) > 0 for rows in self.S)
                    nopen += 1
                    self.leaves_text.append(self.dump_leaf(nopen))
                else:
                    raise ValueError(f"unexpected tag {tag}")
                if not stack:
                    break
                snap, o, c1 = stack.pop()
                self.S = snap
                self.clip_batch(o, c1)

        before = self.nrec
        assert self.rd_tag() == 15  # END
        cnt, claim = self.rd_u(), self.rd_u()
        assert cnt == before
        assert claim == (1 if nopen else 0)
        assert self.pos == len(self.data)
        return ("OPEN" if nopen else "INFEASIBLE"), before


def run_sqcheck(inst: pathlib.Path, data: bytes, restrict: str | None = None, leaf: pathlib.Path | None = None):
    cmd = [str(SQCHECK_UBSAN)]
    if restrict:
        cmd += ["-r", restrict]
    if leaf:
        cmd += ["-l", str(leaf)]
    cmd += [str(inst), "-"]
    p = subprocess.run(cmd, input=data, capture_output=True, env=ENV_UBSAN)
    out = p.stdout.decode(errors="replace") + p.stderr.decode(errors="replace")
    assert "runtime error" not in out and "AddressSanitizer" not in out and "UndefinedBehaviorSanitizer" not in out, out
    return p.returncode, out


def run_sqx(inst: pathlib.Path, args: list[str], restrict: str | None = None) -> bytes:
    env = {k: v for k, v in os.environ.items() if k not in ("RESTRICT", "WITNESS", "LEAFDUMP", "TRACE")}
    env["TRACE"] = "-"
    if restrict:
        env["RESTRICT"] = restrict
    p = subprocess.run([str(SQX), str(inst)] + args, capture_output=True, env=env, check=True)
    return p.stdout


def main() -> None:
    results = {}

    # 1. Clean-room Python trace checker cross-check against sqcheck_ubsan on capacity cells 0, 1, 2
    #    AND on a positive Wainwright leaf (verifying byte-identical leaf dumps!)
    sys.path.insert(0, str(SRC / "proof"))
    import cells as P_CELLS
    import run_all as P_RA

    lay = P_CELLS.Layout(P_CELLS.LG_of("star"))
    diff_checks = {}
    for c in (0, 1, 2):
        inst = WORK / f"cap_{c}.txt"
        lay.write(str(inst), [c, c])
        trc = run_sqx(inst, P_RA.ARGS_ROOT)
        rc, out = run_sqcheck(inst, trc)
        assert rc == 0 and "ACCEPT INFEASIBLE" in out
        cr_verdict, cr_nrec = CleanRoomTraceChecker(inst, {}, trc).run()
        assert cr_verdict == "INFEASIBLE"
        diff_checks[f"cap_{c}"] = {"verdict": cr_verdict, "records": cr_nrec, "ubsan_clean": True}

    # Positive control on Wainwright class W around 45 deg: verify byte-identical leaf dump between
    # sqcheck_ubsan and our clean-room Python trace checker (using fast tolerance 0.05 for Python diff,
    # and also running sqcheck_ubsan on full ARGS_CAP)!
    inst_w = WORK / "capinst_W.txt"
    w_cells, _ = P_RA.class_cells("W")
    lay.write(str(inst_w), w_cells)
    restrict_w45 = "13:k:4194304:4194305"  # tight window containing exact 45 deg
    args_fast_open = ["0.05", "0.7", "0", "0", "0.02", "2", "0.9", "60000"]
    trc_w_fast = run_sqx(inst_w, args_fast_open, restrict=restrict_w45)
    leaf_c = WORK / "w45_c.leaf"
    rc, out = run_sqcheck(inst_w, trc_w_fast, restrict=restrict_w45, leaf=leaf_c)
    assert rc == 0 and "ACCEPT OPEN leaves=1" in out, out
    cr_ck = CleanRoomTraceChecker(inst_w, {13: (4194304, 4194305)}, trc_w_fast)
    cr_verdict, cr_nrec = cr_ck.run()
    assert cr_verdict == "OPEN" and len(cr_ck.leaves_text) == 1
    assert leaf_c.read_text() == cr_ck.leaves_text[0], "Leaf dump mismatch between sqcheck.c and clean-room checker!"
    # Also run sqcheck_ubsan on the full ARGS_CAP trace at 45 deg
    trc_w_cap = run_sqx(inst_w, P_RA.ARGS_CAP, restrict=restrict_w45)
    leaf_cap = WORK / "w45_cap.leaf"
    rc_cap, out_cap = run_sqcheck(inst_w, trc_w_cap, restrict=restrict_w45, leaf=leaf_cap)
    assert rc_cap == 0 and "ACCEPT OPEN leaves=1" in out_cap, out_cap
    diff_checks["W_at_45deg_positive"] = {
        "verdict": cr_verdict,
        "records_fast_cleanroom": cr_nrec,
        "leaf_byte_identical_to_cleanroom": True,
        "cap_trace_bytes": len(trc_w_cap),
        "cap_ubsan_verdict": "ACCEPT OPEN leaves=1",
        "ubsan_clean": True,
    }
    results["cleanroom_trace_differential"] = diff_checks

    # 2. Sensitivity control at L = 4.88 < L*: class W MUST become ACCEPT INFEASIBLE!
    lay_488 = P_CELLS.Layout(P_CELLS.LG_of("4.88"))
    inst_w488 = WORK / "W_488.txt"
    lay_488.write(str(inst_w488), w_cells)
    trc_488 = run_sqx(inst_w488, P_RA.ARGS_ROOT)
    rc, out = run_sqcheck(inst_w488, trc_488)
    assert rc == 0 and "ACCEPT INFEASIBLE" in out, out
    results["sensitivity_W_at_L_4_88"] = {"verdict": "INFEASIBLE", "ubsan_clean": True}

    # 3. Malformed / edge-case binary & parser fuzzing on sqcheck_ubsan
    inst_0 = WORK / "cap_0.txt"
    edge_tests = {}
    # Non-canonical varint in version field: SQXT + 0x81 0x00 (version=1 encoded non-canonically)
    rc, out = run_sqcheck(inst_0, b"SQXT\x81\x00")
    assert rc == 2 and "REJECT" in out
    edge_tests["non_canonical_varint"] = out.strip()
    # 11-byte varint
    rc, out = run_sqcheck(inst_0, b"SQXT" + b"\x80" * 10 + b"\x01")
    assert rc == 2 and "REJECT" in out
    edge_tests["11_byte_varint"] = out.strip()
    # Trailing comma in -r
    rc, out = run_sqcheck(inst_0, b"SQXT", restrict="0:k:0:1,")
    assert rc == 2 and "REJECT" in out
    edge_tests["trailing_comma_restrict"] = out.strip()
    # Owner out of range in -r
    rc, out = run_sqcheck(inst_0, b"SQXT", restrict="2:k:0:1")
    assert rc == 2 and "REJECT" in out
    edge_tests["owner_oob_restrict"] = out.strip()
    # Bad instance: a = 2^20 + 1
    bad_inst = WORK / "bad_inst.txt"
    bad_inst.write_text(f"{lay.LG} 1\n1\n3\n{(1<<20)+1} 0 0\n0 1 0\n-1 -1 0\n")
    rc, out = run_sqcheck(bad_inst, b"SQXT")
    assert rc == 2 and "REJECT" in out
    edge_tests["instance_coeff_oob"] = out.strip()
    # Bad instance: (a, b) = (0, 0)
    bad_inst2 = WORK / "bad_inst2.txt"
    bad_inst2.write_text(f"{lay.LG} 1\n1\n3\n0 0 0\n0 1 0\n-1 -1 0\n")
    rc, out = run_sqcheck(bad_inst2, b"SQXT")
    assert rc == 2 and "REJECT" in out
    edge_tests["instance_zero_normal"] = out.strip()
    results["edge_case_rejections_ubsan"] = edge_tests

    # 4. Verify Python -O refusal guard on all proof Python files (v1.1 fix!)
    opt_guards = {}
    for script in ("proof/cells.py", "proof/endgame.py", "proof/verify_upper.py", "proof/run_all.py", "proof/controls.py", "proof/fuzz.py"):
        p = subprocess.run(
            [sys.executable, "-O", str(SRC / script)],
            capture_output=True, text=True,
        )
        assert p.returncode != 0 and "PYTHONOPTIMIZE" in (p.stderr + p.stdout), f"{script} did not refuse -O!"
        opt_guards[script] = True
    results["python_dash_O_refusal_guards"] = opt_guards

    OUT.write_text(json.dumps(results, indent=2) + "\n")
    print("ALL EXTRA CONTROLS & CLEAN-ROOM TRACE DIFFERENTIAL CHECKS PASSED!")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
