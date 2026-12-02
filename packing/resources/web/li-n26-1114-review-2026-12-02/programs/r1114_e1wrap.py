"""Run the source's e1check on a certificate that states its own board (issue 1114).

Written by review lane r1114 after the checker freeze; plumbing for the synthetic controls
of r1114_selftest.py. e1check takes the board from a configuration file and the unowned
set from the command line. This wrapper writes that configuration from the certificate's
own header (L, RHO, MARKS, with N = number of tiles), takes the unowned set to be the marks
that are not tiles, runs `E1CHECK CONFIG CERT U` and prints its output (an empty unowned
set is passed as an empty argument). Because the board file is copied from the
certificate, e1check's comparison of header and board cannot refuse anything here: a
control that is refused only for its header (a repeated mark, for one) is accepted.

Usage: python -I r1114_e1wrap.py E1CHECK CERT
"""
import subprocess
import sys
import tempfile

e1, cert = sys.argv[1], sys.argv[2]
lines = open(cert, encoding="ascii").read().split("\n")
d = {}
marks = []
k = 0
while k < len(lines) and lines[k] != "PROOF":
    t = lines[k].split()
    k += 1
    if not t:
        continue
    if t[0] == "MARKS":
        n = int(t[1])
        marks = lines[k:k + n]
        k += n
    elif t[0] == "GRID":
        k += int(t[1])
    else:
        d[t[0]] = t[1:]
tiles = [int(x) for x in d.get("TILES", ["0"])[1:]]
unowned = [m for m in range(len(marks)) if m not in tiles]
with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, newline="\n") as fh:
    fh.write("L %s\nRHO %s\nN %d\nMARKS %d\n" % (d["L"][0], d["RHO"][0], len(set(tiles)), len(marks)))
    fh.write("\n".join(marks) + "\n")
    cfg = fh.name
p = subprocess.run([e1, cfg, cert, ",".join(map(str, unowned))], capture_output=True, text=True, check=False)
sys.stdout.write(p.stdout + p.stderr)
