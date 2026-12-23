"""Collect the chunk receipts of replay lane lane-p1373 into a summary and class ledgers.

It decides nothing. For each of n = 29, 41 and 42 it rebuilds the review's class list
with the packet's unchanged `rlb_run.classes_of`, checks its digest against the packet's
`out/classes-B<n>.json`, and gives every class one row:

    rank  indices  source-engine chunk  source-engine verdict  clean-room verdict  nodes  depth  receipt

The source's `mark_prover` prints one line per run, so its verdict on a class is the
verdict of the class's chunk: `EXCLUDED` when the chunk printed `PASS` with every class
empty and exit status 0, `OPEN_IN_CHUNK` when the chunk reported an open class, and
`NOT_REACHED` when the chunk has no receipt or did not finish. The clean-room verdict is
the engine's own line for the class (`EXCLUDED`, `OPEN`, `STOPPED`), or `NOT_RUN`.

A claim whose plan entry has `review_sample` (stride, offset) gets the rerun of the
review's declared sample, whose output line must equal the line in the packet's receipt.
A claim whose plan entry has `source_order_stride` also gets the totals of the comparison
run of `replay_source_order.py`, read from COMPARISON_DIR.

    python3 -I replay_collect.py PACKET MARKS_DIR RECEIPTS OUT_DIR PLAN.json [COMPARISON_DIR]
"""

from __future__ import annotations

import hashlib
import json
import lzma
import re
import sys
from pathlib import Path
from typing import Any

SUMMARY = re.compile(
    r"^(PASS|OPEN) M=(\d+) L=(\d+)/1000000 u=(\d+) empty=(\d+)/(\d+) open=(\d+)"
    r" root_closed=(\d+) nodes=(\d+) max_nodes=(\d+) max_depth=(\d+)$"
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def author_chunk(path: Path, expected: int) -> dict[str, Any]:
    row: dict[str, Any] = {"receipt": path.name, "classes": expected, "verdict": "NOT_REACHED"}
    if not path.exists():
        return row
    body = json.loads(path.read_text(encoding="utf-8"))
    if body["classes"] != expected:
        raise SystemExit(f"{path.name}: {body['classes']} classes, expected {expected}")
    row.update(
        receipt_sha256=sha(path),
        stdin_sha256=body["stdin_sha256"],
        exit=body["exit"],
        stdout=body["stdout"],
        cpu_seconds=round(body["cpu_user_seconds"] + body["cpu_system_seconds"], 2),
        wall_seconds=body["wall_seconds"],
    )
    match = SUMMARY.match(body["stdout"][0]) if body["stdout"] else None
    if match:
        word, _, _, _, empty, total, opened, root, nodes, largest, depth = match.groups()
        row.update(
            empty=int(empty),
            open=int(opened),
            root_closed=int(root),
            nodes=int(nodes),
            max_nodes=int(largest),
            max_depth=int(depth),
        )
        if int(total) != expected:
            raise SystemExit(f"{path.name}: the program counted {total} classes")
        if word == "PASS" and body["exit"] == 0 and int(empty) == expected and int(opened) == 0:
            row["verdict"] = "EXCLUDED"
        elif word == "OPEN":
            row["verdict"] = "OPEN_IN_CHUNK"
    return row


def own_receipts(paths: list[Path], k: int) -> tuple[dict[tuple[int, ...], list[Any]], list[dict[str, Any]]]:
    """Per class the best row over the receipts, a decided row replacing a STOPPED one."""
    best: dict[tuple[int, ...], list[Any]] = {}
    rows: list[dict[str, Any]] = []
    for path in paths:
        run = json.loads(path.read_text(encoding="utf-8"))["run"]
        rows.append(
            {
                "receipt": path.name,
                "receipt_sha256": sha(path),
                **{key: value for key, value in run.items() if key != "ledger"},
            }
        )
        for entry in run["ledger"]:
            rep = tuple(entry[:k])
            verdict, nodes, depth = entry[k], entry[k + 1], entry[k + 2]
            old = best.get(rep)
            if old is not None and old[0] != "STOPPED" and verdict != "STOPPED" and old[:3] != [verdict, nodes, depth]:
                raise SystemExit(f"{path.name}: class {rep} decided twice with different results")
            if old is None or old[0] == "STOPPED":
                best[rep] = [verdict, nodes, depth, path.name]
    return best, rows


def comparison(directory: Path, n: int, stride: int, classes: int) -> dict[str, Any]:
    chunks = []
    for o in range(stride):
        path = directory / f"srcorder-B{n}-s{stride}-o{o}.json"
        body = json.loads(path.read_text(encoding="utf-8"))
        chunks.append({"offset": o, **author_chunk(path, body["classes"]), "list_sha256": body["list_sha256"]})
    if sum(c["classes"] for c in chunks) != classes or len({c["list_sha256"] for c in chunks}) != 1:
        raise SystemExit(f"n = {n}: the comparison run does not cover the class list once")
    return {
        "representatives": "first member of each orbit in the source's index order",
        "list_sha256": chunks[0]["list_sha256"],
        "stride": stride,
        "chunk_verdicts": sorted({c["verdict"] for c in chunks}),
        "empty_total": sum(c.get("empty", 0) for c in chunks),
        "open_total": sum(c.get("open", 0) for c in chunks),
        "root_closed_total": sum(c.get("root_closed", 0) for c in chunks),
        "nodes_total": sum(c.get("nodes", 0) for c in chunks),
        "max_nodes": max(c.get("max_nodes", 0) for c in chunks),
        "max_depth": max(c.get("max_depth", 0) for c in chunks),
        "cpu_seconds_total": round(sum(c["cpu_seconds"] for c in chunks), 1),
        "chunk_receipts": chunks,
    }


def main() -> int:
    packet, marks_dir, receipts, out = (Path(p) for p in sys.argv[1:5])
    plan = json.loads(Path(sys.argv[5]).read_text(encoding="utf-8"))
    sys.path.insert(0, str(packet / "programs"))
    from rlb_run import classes_of, load_marks  # noqa: PLC0415

    out.mkdir(parents=True, exist_ok=True)
    summary: dict[str, Any] = {"lane": "lane-p1373", "bead": "think-t99g", "claims": {}}
    for claim in plan["claims"]:
        n, u, stride = claim["n"], claim["u"], claim["author_stride"]
        marks, side, _ = load_marks(str(marks_dir / f"marks-B{n}.json"))
        info = classes_of(marks, u)
        reps: list[tuple[int, ...]] = info["reps"]
        packet_classes = json.loads((packet / "out" / f"classes-B{n}.json").read_text(encoding="utf-8"))
        if info["class_list_sha256"] != packet_classes["class_list_sha256"]:
            raise SystemExit(f"n = {n}: class list differs from the packet's")
        chunks = [
            {"offset": o, **author_chunk(receipts / f"author-B{n}-s{stride}-o{o}.json", len(reps[o::stride]))}
            for o in range(stride)
        ]
        own_paths = [packet / "out" / name for name in claim.get("packet_own_receipts", [])]
        own_paths += sorted(receipts.glob(f"own-B{n}-*.json"))
        best, own_rows = own_receipts(own_paths, u)
        if not set(best) <= set(reps):
            raise SystemExit(f"n = {n}: a clean-room receipt names a class outside the class list")
        lines = []
        author_tally: dict[str, int] = {}
        own_tally: dict[str, int] = {}
        both = 0
        for rank, rep in enumerate(reps):
            chunk = chunks[rank % stride]
            verdict, nodes, depth, source = best.get(rep, ["NOT_RUN", 0, 0, "-"])
            author_tally[chunk["verdict"]] = author_tally.get(chunk["verdict"], 0) + 1
            own_tally[verdict] = own_tally.get(verdict, 0) + 1
            both += chunk["verdict"] == "EXCLUDED" and verdict == "EXCLUDED"
            lines.append(
                f"{rank}\t{' '.join(map(str, rep))}\t{stride}/{rank % stride}\t{chunk['verdict']}"
                f"\t{verdict}\t{nodes}\t{depth}\t{source}\n"
            )
        ledger = out / f"ledger-B{n}.tsv.xz"
        text = "".join(lines).encode()
        ledger.write_bytes(lzma.compress(text, preset=9, format=lzma.FORMAT_XZ))
        done = [c for c in chunks if "cpu_seconds" in c]
        summary["claims"][f"B{n}"] = {
            "n": n,
            "side_millionths": side,
            "unused_marks": u,
            "classes": len(reps),
            "class_list_sha256": info["class_list_sha256"],
            "ledger": ledger.name,
            "ledger_rows": len(lines),
            "ledger_uncompressed_sha256": hashlib.sha256(text).hexdigest(),
            "source_engine": {
                "program": "mark_prover.cpp of issue 1373, unmodified",
                "node_limit": claim["author_nodes"],
                "stride": stride,
                "chunks": len(chunks),
                "chunks_finished": len(done),
                "class_verdicts": author_tally,
                "empty_total": sum(c.get("empty", 0) for c in chunks),
                "open_total": sum(c.get("open", 0) for c in chunks),
                "root_closed_total": sum(c.get("root_closed", 0) for c in chunks),
                "nodes_total": sum(c.get("nodes", 0) for c in chunks),
                "max_nodes": max((c.get("max_nodes", 0) for c in chunks), default=0),
                "max_depth": max((c.get("max_depth", 0) for c in chunks), default=0),
                "cpu_seconds_total": round(sum(c["cpu_seconds"] for c in done), 1),
                "cpu_seconds_largest_chunk": max((c["cpu_seconds"] for c in done), default=0),
                "published": claim["published"],
                "chunk_receipts": chunks,
            },
            "clean_room_engine": {
                "program": "rlb_exclude.cpp of the review packet, unchanged",
                "node_cap": 2000,
                "class_verdicts": own_tally,
                "nodes_total": sum(v[1] for v in best.values()),
                "max_nodes": max((v[1] for v in best.values()), default=0),
                "cpu_seconds_this_lane": round(
                    sum(r["cpu_seconds"] for r in own_rows if r["receipt"].startswith("own-")), 1
                ),
                "cpu_seconds_largest_run_this_lane": max(
                    (r["cpu_seconds"] for r in own_rows if r["receipt"].startswith("own-")), default=0
                ),
                "receipts": own_rows,
            },
            "excluded_by_both_engines": both,
        }
        if "review_sample" in claim:
            s_stride, s_offset = claim["review_sample"]
            rerun = author_chunk(
                receipts / f"author-B{n}-s{s_stride}-o{s_offset}.json", len(reps[s_offset::s_stride])
            )
            old = (packet / "out" / f"author-1373-mark_prover-{n}.txt").read_text(encoding="utf-8").splitlines()
            rerun["stride"], rerun["offset"] = s_stride, s_offset
            rerun["review_receipt_line"] = old[1]
            rerun["same_line_as_review"] = rerun.get("stdout") == [old[1]]
            summary["claims"][f"B{n}"]["review_sample_rerun"] = rerun
        if "source_order_stride" in claim and len(sys.argv) > 6:
            summary["claims"][f"B{n}"]["source_order_comparison"] = comparison(
                Path(sys.argv[6]), n, claim["source_order_stride"], len(reps)
            )
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    brief = {
        name: {
            "classes": c["classes"],
            "source": c["source_engine"]["class_verdicts"],
            "source_cpu": c["source_engine"]["cpu_seconds_total"],
            "own": c["clean_room_engine"]["class_verdicts"],
            "own_cpu": c["clean_room_engine"]["cpu_seconds_this_lane"],
            "both": c["excluded_by_both_engines"],
        }
        for name, c in summary["claims"].items()
    }
    sys.stdout.write(json.dumps(brief, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
