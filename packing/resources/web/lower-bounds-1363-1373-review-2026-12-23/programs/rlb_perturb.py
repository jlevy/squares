"""Write the perturbed mark sets of control K2, exactly as controls-plan.json states them.

Written after the checker freeze: it only writes inputs. The frozen `rlb_cover.py` is what
decides each one.

    python3 -I rlb_perturb.py MARKS.json OUT_DIR

(a) deletes the mark nearest the board centre, ties going to the least index in (y, x)
order; (b) moves the mark of least index by +1/5 in x; (c) is the replacement the plan
names for a perturbation that turns out not to break the statement: it deletes the mark of
greatest index.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    marks = [(int(x), int(y)) for x, y in data["marks"]]
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    nearest = min(range(len(marks)), key=lambda i: (marks[i][0] ** 2 + marks[i][1] ** 2, i))
    variants = {
        "a-delete-nearest-centre": [m for i, m in enumerate(marks) if i != nearest],
        "b-move-least-index": [(marks[0][0] + 200_000, marks[0][1]), *marks[1:]],
        "c-delete-greatest-index": marks[:-1],
    }
    for name, pts in variants.items():
        pts = sorted(set(pts), key=lambda p: (p[1], p[0]))
        body = {"side_millionths": data["side_millionths"], "marks": [list(p) for p in pts]}
        (out / f"{name}.json").write_text(json.dumps(body) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps({"deleted_nearest_centre": list(marks[nearest])}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
