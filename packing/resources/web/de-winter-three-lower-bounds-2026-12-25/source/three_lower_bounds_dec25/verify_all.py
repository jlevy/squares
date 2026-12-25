"""Verify SHA-256 manifest and run quick / audit / guided / full checks on the proofs for 281 and 315."""
import argparse
from hashlib import sha256
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = [
    (281, ROOT / "proofs" / "s281" / "cover_281.txt", ROOT / "proofs" / "s281" / "guide.xz"),
    (315, ROOT / "proofs" / "s315" / "cover_315.txt", ROOT / "proofs" / "s315" / "guide.xz"),
]

def check_manifest():
    manifest = ROOT / "SHA256SUMS"
    if not manifest.exists():
        raise SystemExit("Missing SHA256SUMS")
    count = 0
    for line in manifest.read_text().splitlines():
        if not line.strip():
            continue
        expected, rel = line.split("  ", 1)
        p = ROOT / rel
        actual = sha256(p.read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(f"SHA256 mismatch for {rel}: {actual} != {expected}")
        count += 1
    print(f"Manifest integrity passed for {count} files.", flush=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("quick", "audit", "guided", "full"), default="guided", nargs="?")
    p.add_argument("--threads", type=int, default=8)
    p.add_argument("--strict", action="store_true")
    args = p.parse_args()

    check_manifest()
    verifier = ROOT / "verifier" / "verify.py"
    for target, cert, guide in CASES:
        print(f"\n================ s({target}) [{args.mode}] ================", flush=True)
        cmd = [sys.executable, "-Bu", str(verifier), str(cert), "--target", str(target), args.mode, "--threads", str(args.threads)]
        if args.mode == "guided":
            cmd.extend(["--guide", str(guide)])
        if args.strict:
            cmd.append("--strict")
        subprocess.run(cmd, check=True)
    print("\nBOTH PROOFS PASSED.", flush=True)

if __name__ == "__main__":
    main()
