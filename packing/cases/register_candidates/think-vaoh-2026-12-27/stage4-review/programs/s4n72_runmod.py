"""Run one of the project's maintained modules under ``python -I``.

``python -I`` leaves the current directory and PYTHONPATH off ``sys.path``, so
``python -I -m devtools.X`` cannot find the project's tools. This runner puts the
named project root, and nothing else, at the front of ``sys.path`` and runs the
module as ``__main__``. It decides nothing; it only lets the project's own checkers
run in isolated mode, where no file under a data directory can be imported.

Usage::

    .venv/bin/python -I s4n72_runmod.py PACKING_ROOT MODULE [ARGS...]
"""

from __future__ import annotations

import runpy
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    root = Path(sys.argv[1]).resolve()
    module = sys.argv[2]
    if not (root / "pyproject.toml").is_file():
        raise SystemExit(f"{root} is not the project root (no pyproject.toml)")
    sys.path.insert(0, str(root))
    sys.argv = [module, *sys.argv[3:]]
    runpy.run_module(module, run_name="__main__", alter_sys=True)


if __name__ == "__main__":
    main()
