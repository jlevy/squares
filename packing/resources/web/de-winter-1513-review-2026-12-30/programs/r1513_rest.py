"""Run the source's area checker on named tables of its folder, by lane-r1513.

check.py has no mode for the three area tables of issue 1501 that neither its update
mode nor capacity.py runs (A-578-24.1559, A-786-28.1337, A-843-29.1292). This calls the
source's own proofcheck.compile_program and proofcheck.run_area on them, as check.py does
for the others, with GCC's integer traps.

Usage: python -IB r1513_rest.py FOLDER_COPY WORKDIR THREADS TABLE...
"""

from __future__ import annotations

import sys
from pathlib import Path


def main() -> int:
    folder, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    threads = int(sys.argv[3])
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(folder))
    import proofcheck as pc  # noqa: PLC0415  (the source's module)

    exe = work / "area.exe"
    pc.compile_program(exe, "area", trap=True)
    for name in sys.argv[4:]:
        pc.run_area(folder / "area" / name, exe, threads)
    sys.stdout.write(f"PASS {len(sys.argv) - 4} further area tables\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
