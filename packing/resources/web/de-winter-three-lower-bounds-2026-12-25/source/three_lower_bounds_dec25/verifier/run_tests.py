"""Negative / mutation rejection tests for the generalized exact verifier (even & odd K)."""
import lzma
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROOFS = ROOT.parent / "proofs"

def run_cmd(args):
    return subprocess.run([sys.executable, "-Bu", str(ROOT / "verify.py"), *args],
                          capture_output=True, text=True)

def expect_fail(name, args):
    r = run_cmd(args)
    if r.returncode == 0:
        raise AssertionError(f"TEST FAILED: {name} unexpectedly PASSED!\n{r.stdout}")
    print(f"PASS reject: {name}")

def main():
    with tempfile.TemporaryDirectory(prefix="negtest-") as td:
        tmp = Path(td)
        # Test against odd-board s(281) and even-board s(315)
        for label, cert, guide, target in [
            ("s281", PROOFS / "s281" / "cover_281.txt", PROOFS / "s281" / "guide.xz", 281),
            ("s315", PROOFS / "s315" / "cover_315.txt", PROOFS / "s315" / "guide.xz", 315),
        ]:
            lines = cert.read_text().splitlines()
            # 1. Wrong target (N - 1) -> must reject mass over budget
            expect_fail(f"{label} wrong target N-1", [str(cert), "--target", str(target - 1), "quick"])

            # 2. Tampered gap in header (h - 1) -> mass or upright check must fail
            parts = lines[0].split()
            bad_h = tmp / f"{label}_badh.txt"
            parts_h = parts[:-1] + [str(int(parts[-1]) - 1)]
            bad_h.write_text("\n".join([" ".join(parts_h), *lines[1:]]) + "\n")
            expect_fail(f"{label} header gap decremented (h-1)", [str(bad_h), "--target", str(target), "quick"])

            # 3. Break diagonal symmetry of area table
            bad_sym = tmp / f"{label}_badsym.txt"
            row1 = lines[1].split()
            row1[1] = str(int(row1[1]) + 1)
            bad_sym.write_text("\n".join([lines[0], " ".join(row1), *lines[2:]]) + "\n")
            expect_fail(f"{label} broken diagonal symmetry", [str(bad_sym), "--target", str(target), "quick"])

            # 4. Zero out a 20x20 corner block -> upright check must reject
            bad_up = tmp / f"{label}_badup.txt"
            mod_lines = list(lines)
            for r_i in range(1, 21):
                rw = mod_lines[r_i].split()
                for c_i in range(20):
                    rw[c_i] = "0"
                mod_lines[r_i] = " ".join(rw)
            bad_up.write_text("\n".join(mod_lines) + "\n")
            expect_fail(f"{label} zeroed 20x20 corner block (upright fail)", [str(bad_up), "--target", str(target), "quick"])

            # 5. Truncated guide -> guided replay must reject
            raw = lzma.decompress(guide.read_bytes())
            bad_g = tmp / f"{label}_trunc.txt"
            bad_g.write_bytes(raw[:len(raw) // 2])
            expect_fail(f"{label} truncated guide", [str(cert), "--target", str(target), "guided", "--guide", str(bad_g), "--threads", "4"])

            # 6. Invalid 'Q' exclusion at root 0 -> guided replay must reject
            nl = raw.index(b"\n")
            bad_q = tmp / f"{label}_badq.txt"
            bad_q.write_bytes(b"Q" + raw[nl:])
            expect_fail(f"{label} forged outside exclusion Q at root 0", [str(cert), "--target", str(target), "guided", "--guide", str(bad_q), "--threads", "4"])

    print("ALL 12 NEGATIVE REJECTION TESTS PASSED.")

if __name__ == "__main__":
    main()
