"""Synthetic self-tests K0a to K0g of the stage 4 review of issue 1293.

Reads nothing of the source. Writes one JSON receipt. ``python3 r1293_selftest.py OUT``.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1293_lean_audit as la  # noqa: E402
import r1293_upper as up  # noqa: E402

ESCAPES = [
    "sorry", "admit", "axiom", "native_decide", "ofReduceBool", "reduceBool",
    "trustCompiler", "implemented_by", "extern", "unsafe", "partial", "opaque", "csimp",
    "skipKernelTC", "run_cmd", "run_elab", "initialize", "elab", "macro", "syntax",
    "declare_syntax_cat", "notation", "+native", "#eval",
]

CODE = """
import Mathlib.Tactic
theorem a : 1 = 1 := by sorry
theorem b : 1 = 1 := by admit
axiom c : False
theorem d : 2 + 2 = 4 := by native_decide
theorem d' : 2 + 2 = 4 := by decide +native
theorem e : True := Lean.ofReduceBool _ _ rfl
#eval Lean.reduceBool true
theorem f : True := Lean.trustCompiler
@[implemented_by g] def h := 1
@[extern "x"] def i : Nat := 1
unsafe def j := 1
partial def k : Nat := k
opaque l : Nat
@[csimp] theorem m : h = h := rfl
set_option debug.skipKernelTC true
run_cmd pure ()
run_elab pure ()
initialize pure ()
elab "foo" : tactic => pure ()
macro "bar" : tactic => `(tactic| rfl)
syntax "baz" : term
declare_syntax_cat qux
notation "Z" => Nat
"""

DECOY = '''
import Mathlib.Tactic
-- sorry admit axiom native_decide +native ofReduceBool #eval
/- sorry /- nested axiom unsafe -/ still comment native_decide implemented_by -/
/-- doc: sorry axiom extern partial opaque csimp skipKernelTC run_cmd run_elab -/
theorem t : 1 = 1 := rfl
def s : String := "sorry axiom native_decide \\" unsafe initialize elab macro syntax"
/-! module doc declare_syntax_cat notation trustCompiler reduceBool -/
def u : String := "+native #eval"
'''


def k0ab() -> dict:
    got = la.count_tokens(la.strip_comments_and_strings(CODE))
    a = {t: got.get(t, 0) for t in ESCAPES}
    got2 = la.count_tokens(la.strip_comments_and_strings(DECOY))
    b = {t: got2.get(t, 0) for t in ESCAPES}
    opts = la.SET_OPTION_RE.findall(la.strip_comments_and_strings(CODE))
    return {
        "K0a": {"counts": a, "set_options": opts,
                "pass": all(v >= 1 for v in a.values()) and opts == [("debug.skipKernelTC", "true")]},
        "K0b": {"counts": b, "pass": all(v == 0 for v in b.values())},
    }


def k0c() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "r"
        (repo / "proj" / "P").mkdir(parents=True)
        (repo / "proj" / "P.lean").write_text("import P.A\nimport Mathlib.Data.Real.Basic\n")
        (repo / "proj" / "P" / "A.lean").write_text("import P.Gone\nimport Std\ntheorem x : True := trivial\n")
        (repo / "proj" / "P" / "Unused.lean").write_text("theorem y : True := by sorry\n")
        env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
               "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin", "HOME": tmp,
               "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
        run = lambda *c: subprocess.run(["git", "-C", str(repo), *c], check=True, capture_output=True, env=env, text=True)  # noqa: E731
        subprocess.run(["git", "init", "-q", str(repo)], check=True, env=env)
        run("add", "-A")
        run("commit", "-q", "--no-verify", "-m", "x")
        commit = run("rev-parse", "HEAD").stdout.strip()
        rep = la.audit(la.GitTree(str(repo), commit), "proj", ["P"], False)
        rep_all = la.audit(la.GitTree(str(repo), commit), "proj", [], True)
    ok = (
        rep["modules"] == 2
        and rep["missing_project_modules"] == {"P.Gone": 1}
        and rep["external_import_roots"] == {"Mathlib": 1, "Std": 1}
        and rep["token_totals"].get("sorry", 0) == 0
        and rep_all["modules"] == 3
        and rep_all["token_totals"].get("sorry", 0) == 1
    )
    return {"K0c": {"closure_modules": rep["modules"], "missing": rep["missing_project_modules"],
                    "external": rep["external_import_roots"], "all_modules": rep_all["modules"],
                    "all_sorry": rep_all["token_totals"].get("sorry", 0), "pass": ok}}


def sq(x, y, c=("1", "0"), s=("0", "0")) -> dict:
    f = lambda v: [str(v), "0"] if not isinstance(v, (tuple, list)) else list(v)  # noqa: E731
    return {"x": f(x), "y": f(y), "c": list(c), "s": list(s)}


def run_upper(data: dict, shrink: str = "0") -> dict:
    d = int(data["d"])
    q = lambda p: up.Q(p[0], p[1], d)  # noqa: E731
    side = q(data["side"]) - up.Q(Fraction(shrink), 0, d)
    return up.check(d, side, [{k: q(s[k]) for k in "xycs"} for s in data["squares"]])


def k0d() -> dict:
    half = Fraction(1, 2)
    squares = [sq(i + half, j + half) for i in range(4) for j in range(4)]
    squares += [sq(Fraction(9, 2), half), sq(half, Fraction(9, 2))]
    data = {"d": 7, "side": ["5", "0"], "squares": squares}
    ok = run_upper(data)
    bad = run_upper(data, "1/" + "1" + "0" * 30)
    return {"K0d": {"at_5": ok["accepted"], "pairs": ok["pairs_checked"],
                    "below_5": bad["accepted"], "below_5_problems": len(bad["problems"]),
                    "pass": ok["accepted"] and ok["pairs_checked"] == 153 and not bad["accepted"]}}


def k0e() -> dict:
    eps = Fraction(1, 10**30)
    # square A axis-parallel at (3/2, 1/2); square B on the 3-4-5 direction, its lowest
    # corner touching A's top edge at (3/2, 1). Half-extent of B along y is (3/5+4/5)/2.
    hy = Fraction(7, 10)
    bx = Fraction(3, 2) + Fraction(1, 10)
    b = sq(bx, 1 + hy, c=("4/5", "0"), s=("3/5", "0"))
    a = sq(Fraction(3, 2), Fraction(1, 2))
    c_edge = sq(Fraction(5, 2), Fraction(1, 2))
    data = {"d": 7, "side": ["10", "0"], "squares": [a, b, c_edge]}
    touch = run_upper(data)
    b2 = sq(bx, 1 + hy - eps, c=("4/5", "0"), s=("3/5", "0"))
    over = run_upper({"d": 7, "side": ["10", "0"], "squares": [a, b2, c_edge]})
    c2 = sq(Fraction(5, 2) - eps, Fraction(1, 2))
    over2 = run_upper({"d": 7, "side": ["10", "0"], "squares": [a, b, c2]})
    return {"K0e": {"contact_accepted": touch["accepted"], "contacts": touch["pair_contacts"],
                    "corner_overlap_accepted": over["accepted"], "edge_overlap_accepted": over2["accepted"],
                    "pass": touch["accepted"] and touch["pair_contacts"] >= 2
                    and not over["accepted"] and not over2["accepted"]}}


def k0f() -> dict:
    bad = {"d": 7, "side": ["10", "0"], "squares": [sq(3, 3, c=("3/4", "0"), s=("0", "1/4"))]}
    # (3/4)^2 + 7/16 = 1: that one IS a unit vector; perturb it
    good = run_upper(bad)
    bad["squares"] = [sq(3, 3, c=("3/4", "0"), s=("1/100", "1/4"))]
    r = run_upper(bad)
    return {"K0f": {"unit_in_Q_sqrt7_accepted": good["accepted"], "non_unit_accepted": r["accepted"],
                    "pass": good["accepted"] and not r["accepted"]}}


def k0g() -> dict:
    getcontext().prec = 60
    r7 = Decimal(7).sqrt()
    cases = [(8, -3), (5, -2), (-8, 3), (-5, 2), (0, 1), (0, -1), (3, 0), (-3, 0), (0, 0),
             (Fraction(127, 48), -1), (Fraction(127, 48) + Fraction(1, 10**12), -1),
             (Fraction(8, 3), -1), (Fraction(-21, 8), 1), (2024, -765), (-2024, 765), (2, 1), (-2, -1)]
    bad = []
    for a, b in cases:
        a, b = Fraction(a), Fraction(b)
        v = Decimal(a.numerator) / Decimal(a.denominator) + Decimal(b.numerator) / Decimal(b.denominator) * r7
        ref = (v > 0) - (v < 0)
        if up.Q(a, b, 7).sign() != ref:
            bad.append([str(a), str(b)])
    return {"K0g": {"cases": len(cases), "disagreements": bad, "pass": not bad}}


def main() -> int:
    rep: dict = {}
    for f in (k0ab, k0c, k0d, k0e, k0f, k0g):
        rep.update(f())
    rep["all_pass"] = all(v["pass"] for v in rep.values())
    text = json.dumps(rep, indent=1, sort_keys=True)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(text + "\n")
    print(text)
    return 0 if rep["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
