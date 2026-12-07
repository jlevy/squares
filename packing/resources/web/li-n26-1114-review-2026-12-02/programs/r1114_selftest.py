"""Synthetic controls (K4) for r1114_check.py: tiny certificates whose truth is known by
hand, one true and one false form for each rule.

Written by review lane r1114 before any program of the source was opened.

Usage:  python -I r1114_selftest.py OUT.json [--checker CMD ...]

With --checker, every synthetic certificate is also written to a temporary file and
passed to the external command `CMD ... FILE` (for example the source's checker, after
it has been read); its verdict is taken from the first of ACCEPT/REJECT in its output.
That use belongs to the stage after the checkers are frozen.

The geometry of the examples. On the board of side 1 the only unit square is the board
itself, centre (1/2, 1/2), any angle, so the wall box of every bin is that one point.
The grid has two bins, [0, 2 arctan(1/2)] and [2 arctan(1/2), pi/2] (53.13 degrees).
  * reason 0, true: a mark at (-3/2, 1/2) is at own-norm distance at least sqrt 2 > rho
    from the centre at every angle: the signed axis -u works on bin 0 and Ju on bin 1.
  * reason 0, false: the wrong axis; and a mark at (1/10, 1/2), which IS within rho.
  * reason 1, true: tile mark (19/20, 1/2), another mark at the centre, which is nearer.
  * reason 1, false: the two marks exchanged.
  * reason 2, true: another assigned mark at the centre lies in the open square.
  * reason 2, false: that mark at (11/10, 1/2), outside; and the mark not assigned.
  * reason 4, true: two tiles, both forced to the centre, overlap.
  * reason 4, false: on the board of side 2 the same cuts.
  * leaf E: a board of side 9/10 has empty wall boxes (true); side 3/2 does not (false).
  * a cut by a line through the point keeps the point (both sides are closed), so the
    removed piece must reach strictly past it.
  * splits of kinds 0, 1, 2 with both children closed (true) and with the second child
    left open (false); trailing lines; a missing leaf.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1114_check as chk  # noqa: E402

GRID = "GRID 3\n0 1\n1 2\n1 1\n"


def cert(L: str, marks: list[str], tiles: list[int], assigned: list[int], proof: list[str],
         rho: str = "99999/200000") -> str:
    head = f"L {L}\nRHO {rho}\nMARKS {len(marks)}\n" + "".join(m + "\n" for m in marks) + GRID
    head += f"TILES {len(tiles)} " + " ".join(map(str, tiles)) + "\n"
    head += f"ASSIGNED {len(assigned)} " + " ".join(map(str, assigned)) + "\n"
    return head + "PROOF\n" + "".join(p + "\n" for p in proof)


FAR = "-3/2 1/2"
R0 = ["C 0 0 0 0 -1 0 2 0", "C 0 1 0 0 -1 0 1 0"]
CASES: list[tuple[str, str, str]] = [
    ("E_true_small_board", "ACCEPT", cert("9/10", ["9/20 9/20"], [0], [0], ["E 0"])),
    ("E_false_large_board", "REJECT", cert("3/2", ["3/4 3/4"], [0], [0], ["E 0"])),
    ("E_true_trailing_line", "REJECT", cert("9/10", ["9/20 9/20"], [0], [0], ["E 0", "E 0"])),
    ("E_true_leaf_missing", "REJECT", cert("9/10", ["9/20 9/20"], [0], [0], [])),
    ("r0_true", "ACCEPT", cert("1", [FAR], [0], [0], R0 + ["E 0"])),
    ("r0_wrong_axis", "REJECT", cert("1", [FAR], [0], [0], ["C 0 0 0 0 -1 0 0 0", R0[1], "E 0"])),
    ("r0_mark_within_rho", "REJECT", cert("1", ["1/10 1/2"], [0], [0], R0 + ["E 0"])),
    ("r0_one_bin_left", "REJECT", cert("1", [FAR], [0], [0], [R0[0], "E 0"])),
    ("r0_C_nonnegative", "REJECT", cert("1", [FAR], [0], [0], ["C 0 0 0 0 0 0 2 0", R0[1], "E 0"])),
    ("r0_halfplane_true", "ACCEPT",
     cert("1", [FAR], [0], [0], ["C 0 0 1 0 511 0 2 0", "C 0 1 0 1 511 0 1 0", "E 0"])),
    ("r0_halfplane_point_on_line_stays", "REJECT",
     cert("1", [FAR], [0], [0], ["C 0 0 1 0 512 0 2 0", "C 0 1 0 1 512 0 1 0", "E 0"])),
    ("r0_halfplane_misses_point", "REJECT",
     cert("1", [FAR], [0], [0], ["C 0 0 1 0 513 0 2 0", "C 0 1 0 1 512 0 1 0", "E 0"])),
    ("r1_true", "ACCEPT", cert("1", ["19/20 1/2", "1/2 1/2"], [0], [0],
                               ["C 0 0 0 0 -1 1 1 0", "C 0 1 0 0 -1 1 1 3", "E 0"])),
    ("r1_marks_exchanged", "REJECT", cert("1", ["1/2 1/2", "19/20 1/2"], [0], [0],
                                          ["C 0 0 0 0 -1 1 1 0", "C 0 1 0 0 -1 1 1 3", "E 0"])),
    ("r1_same_mark", "REJECT", cert("1", ["19/20 1/2", "1/2 1/2"], [0], [0],
                                    ["C 0 0 0 0 -1 1 0 0", "C 0 1 0 0 -1 1 0 3", "E 0"])),
    ("r2_true", "ACCEPT", cert("1", ["19/20 1/2", "1/2 1/2"], [0], [0, 1],
                               ["C 0 0 0 0 -1 2 1 0", "C 0 1 0 0 -1 2 1 0", "E 0"])),
    ("r2_mark_outside", "REJECT", cert("1", ["19/20 1/2", "11/10 1/2"], [0], [0, 1],
                                       ["C 0 0 0 0 -1 2 1 0", "C 0 1 0 0 -1 2 1 0", "E 0"])),
    ("r2_mark_not_assigned", "REJECT", cert("1", ["19/20 1/2", "1/2 1/2"], [0], [0],
                                            ["C 0 0 0 0 -1 2 1 0", "C 0 1 0 0 -1 2 1 0", "E 0"])),
    ("r4_true", "ACCEPT", cert("1", ["1/4 1/2", "3/4 1/2"], [0, 1], [0, 1],
                               ["C 0 0 0 0 -1 4 1 0", "C 0 1 0 0 -1 4 1 0", "E 0"])),
    ("r4_same_tile", "REJECT", cert("1", ["1/4 1/2", "3/4 1/2"], [0, 1], [0, 1],
                                    ["C 0 0 0 0 -1 4 0 0", "C 0 1 0 0 -1 4 0 0", "E 0"])),
    ("r4_false_large_board", "REJECT", cert("2", ["1/4 1/2", "3/4 1/2"], [0, 1], [0, 1],
                                            ["C 0 0 0 0 -1 4 1 0", "C 0 1 0 0 -1 4 1 0", "E 0"])),
    ("split2_true", "ACCEPT", cert("1", [FAR], [0], [0], ["S 0 2 1", R0[0], "E 0", R0[1], "E 0"])),
    ("split2_second_open", "REJECT", cert("1", [FAR], [0], [0], ["S 0 2 1", R0[0], "E 0", "E 0"])),
    ("split2_first_open", "REJECT", cert("1", [FAR], [0], [0], ["S 0 2 1", "E 0", R0[1], "E 0"])),
    ("split0_true", "ACCEPT", cert("1", [FAR], [0], [0], ["S 0 0 512"] + R0 + ["E 0"] + R0 + ["E 0"])),
    ("split0_second_open", "REJECT", cert("1", [FAR], [0], [0], ["S 0 0 512"] + R0 + ["E 0", "E 0"])),
    ("split0_one_side_empty", "ACCEPT", cert("1", [FAR], [0], [0], ["S 0 0 400"] + ["E 0"] + R0 + ["E 0"])),
    ("split0_wrong_side_empty", "REJECT", cert("1", [FAR], [0], [0], ["S 0 0 400"] + R0 + ["E 0", "E 0"])),
    ("split1_true", "ACCEPT", cert("1", [FAR], [0], [0], ["S 0 1 512"] + R0 + ["E 0"] + R0 + ["E 0"])),
    ("split1_second_open", "REJECT", cert("1", [FAR], [0], [0], ["S 0 1 512"] + R0 + ["E 0", "E 0"])),
    ("split_missing_second_child", "REJECT", cert("1", [FAR], [0], [0], ["S 0 2 1", R0[0], "E 0"])),
    ("rho_half", "REJECT", cert("9/10", ["9/20 9/20"], [0], [0], ["E 0"], rho="1/2")),
    ("tiles_repeat", "REJECT", cert("9/10", ["9/20 9/20"], [0, 0], [0], ["E 0"])),
    ("marks_repeat", "REJECT", cert("9/10", ["9/20 9/20", "9/20 9/20"], [0], [0], ["E 0"])),
    ("tile_not_assigned", "REJECT", cert("9/10", ["9/20 9/20", "1/4 1/4"], [0], [1], ["E 0"])),
    ("forced_points_refused", "REJECT", cert("9/10", ["9/20 9/20"], [0], [0], ["G 0 1 0 0", "E 0"])),
    ("reason3_refused", "REJECT", cert("1", [FAR], [0], [0], ["C 0 0 0 0 -1 3 0 0", R0[1], "E 0"])),
    ("leaf_H_without_ext", "REJECT", cert("1", [FAR], [0], [0], ["H"])),
]


def own_verdict(text: str, ext: bool = False) -> str:
    try:
        c = chk.Cert(text, ext)
        c.run()
        return "ACCEPT"
    except chk.Reject:
        return "REJECT"


def main() -> int:
    out_path = Path(sys.argv[1])
    cmd = sys.argv[3:] if len(sys.argv) > 3 and sys.argv[2] == "--checker" else None
    rows = []
    bad = 0
    ext_bad = 0
    for name, want, text in CASES:
        got = own_verdict(text)
        row = {"case": name, "expected": want, "r1114_check": got}
        bad += got != want
        if cmd:
            with tempfile.NamedTemporaryFile("w", suffix=".cert", delete=False, newline="\n") as fh:
                fh.write(text)
                path = fh.name
            p = subprocess.run(cmd + [path], capture_output=True, text=True, timeout=120, check=False)
            blob = p.stdout + p.stderr
            ia, ir = blob.find("ACCEPT"), blob.find("REJECT")
            ext = "ACCEPT" if ia >= 0 and (ir < 0 or ia < ir) else ("REJECT" if ir >= 0 else "NO_VERDICT")
            row["external"] = ext
            # an external checker may refuse more (for example a board comparison); the
            # defect would be an ACCEPT where REJECT is forced
            ext_bad += want == "REJECT" and ext == "ACCEPT"
            Path(path).unlink()
        rows.append(row)
    # the extension lines: RBINS and RHALF restrict the initial state; H is counted
    ext_cases = []
    base = cert("1", [FAR], [0], [0], [])
    head, _ = base.split("PROOF\n")
    t1 = head + "RBINS 0 0 0\nPROOF\n" + R0[0] + "\nE 0\n"
    ext_cases.append(("rbins_keeps_bin0_true", "ACCEPT", t1))
    t2 = head + "RBINS 0 1 1\nPROOF\n" + R0[0] + "\nE 0\n"
    ext_cases.append(("rbins_keeps_bin1_other_cut", "REJECT", t2))
    t3 = head + "RHALF 0 1 0 400\nPROOF\nE 0\n"
    ext_cases.append(("rhalf_excludes_point_true", "ACCEPT", t3))
    t4 = head + "RHALF 0 1 0 512\nPROOF\nE 0\n"
    ext_cases.append(("rhalf_keeps_point", "REJECT", t4))
    t5 = head + "RBINS 0 0 0\nRBINS 0 1 1\nPROOF\n" + R0[0] + "\nE 0\n"
    ext_cases.append(("rbins_union_keeps_both", "REJECT", t5))
    for name, want, text in ext_cases:
        got = own_verdict(text, ext=True)
        rows.append({"case": name, "expected": want, "r1114_check": got})
        bad += got != want
    # H leaf: accepted with ext, counted, never verified here
    c = chk.Cert(cert("1", [FAR], [0], [0], ["H"]), True)
    res = c.run()
    rows.append({"case": "leaf_H_with_ext_counted", "expected": "hleaves=1", "r1114_check": f"hleaves={res['hleaves']}"})
    bad += res["hleaves"] != 1
    verdict = "SELFTEST_PASS" if bad == 0 and ext_bad == 0 else "SELFTEST_FAIL"
    out_path.write_text(json.dumps({"verdict": verdict, "wrong": bad, "external_false_accepts": ext_bad,
                                    "external": cmd, "rows": rows}, indent=1) + "\n")
    sys.stdout.write(f"{verdict} cases={len(rows)} wrong={bad} external_false_accepts={ext_bad}\n")
    return 0 if verdict == "SELFTEST_PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
