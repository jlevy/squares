"""Map the two sources' own results onto this review's classes.

Written AFTER the checker freeze and after both sources' programs were opened and read;
it decides nothing. It answers two questions about each source:

- is the source's list of symmetry representatives the same partition of the left-over
  sets as this review's class list (after translating the source's mark indices into
  this review's (y, x) order), and
- what does the source's own engine say about exactly the classes this review sampled.

`dewinter` reads the source's retained ledger (`expected.txt`) and the ledger a fresh run
of the source's `verify.py` wrote; `kim-input` writes the standard input of the source's
`mark_prover` for the declared sample, in the source's own index order; `kim-result`
reads what that program printed.

    python3 -I rlb_author_map.py dewinter MARKS.json SOURCE_COVER_MARKS.json LEDGER
    python3 -I rlb_author_map.py kim-input MARKS.json CERT.json STRIDE OFFSET NODES JOBS
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rlb_run import classes_of, load_marks, symmetries  # noqa: E402


def canonical(perms: dict[str, tuple[int, ...]], sub: tuple[int, ...]) -> tuple[int, ...]:
    return min(tuple(sorted(p[i] for i in sub)) for p in perms.values())


def cmd_dewinter(argv: list[str]) -> dict[str, object]:
    marks, _, _ = load_marks(argv[0])
    source_marks = [(int(x), int(y)) for x, y in json.loads(Path(argv[1]).read_text())]
    index = {m: i for i, m in enumerate(marks)}
    to_mine = [index[m] for m in source_marks]
    perms = symmetries(marks)
    info = classes_of(marks, 3)
    mine = set(info["reps"])
    rows = [line.split() for line in Path(argv[2]).read_text().splitlines()]
    seen: dict[tuple[int, ...], tuple[str, int, int]] = {}
    for a, b, c, status, nodes, depth in rows:
        rep = canonical(perms, tuple(sorted(to_mine[int(i)] for i in (a, b, c))))
        if rep in seen:
            raise SystemExit(f"two source rows fall in one class: {rep}")
        seen[rep] = (status, int(nodes), int(depth))
    sample = [r for k, r in enumerate(info["reps"]) if k % 4 == 0]
    return {
        "source_rows": len(rows),
        "source_marks_are_this_reviews_marks": sorted(source_marks) == sorted(marks),
        "index_orders_agree": to_mine == list(range(len(marks))),
        "source_representatives_hit_every_class_once": set(seen) == mine,
        "source_statuses": sorted({s for s, _, _ in seen.values()}),
        "source_nodes_total": sum(n for _, n, _ in seen.values()),
        "source_depth_max": max(d for _, _, d in seen.values()),
        "source_closed_at_root": sum(1 for _, n, _ in seen.values() if n == 1),
        "sampled_classes": len(sample),
        "sampled_classes_empty_in_source": sum(1 for r in sample if seen[r][0] == "EMPTY"),
    }


def cmd_kim_input(argv: list[str]) -> str:
    marks, side, _ = load_marks(argv[0])
    cert = json.loads(Path(argv[1]).read_text())
    stride, offset, nodes, jobs = (int(v) for v in argv[2:6])
    source_marks = [(int(x), int(y)) for x, y in cert["marks"]]
    if sorted(source_marks) != sorted(marks) or int(cert["L_millionths"]) != side:
        raise SystemExit("the certificate's marks are not this review's marks")
    # The source numbers its marks row by row; this review sorts by (y, x). A class is an
    # orbit, so the source's engine is given this review's representative of it, written
    # in the source's own indices.
    to_source = [source_marks.index(m) for m in marks]
    u = int(cert["u_miss"])
    reps = classes_of(marks, u)["reps"]
    if len(reps) != int(cert["num_reps"]):
        raise SystemExit("class count differs from the certificate")
    sample = [
        tuple(sorted(to_source[i] for i in r)) for k, r in enumerate(reps) if k % stride == offset
    ]
    grid = cert["angles_K48_Q1024"]
    lines = [f"{len(marks)} {side} 48 1024 {nodes} {jobs}", " ".join(map(str, grid))]
    lines += [f"{x} {y}" for x, y in source_marks]
    lines += [f"{len(sample)} {u}"]
    lines += [" ".join(map(str, r)) for r in sample]
    return "\n".join(lines) + "\n"


def main() -> int:
    if sys.argv[1] == "dewinter":
        sys.stdout.write(json.dumps(cmd_dewinter(sys.argv[2:]), indent=1) + "\n")
    elif sys.argv[1] == "kim-input":
        sys.stdout.write(cmd_kim_input(sys.argv[2:]))
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
