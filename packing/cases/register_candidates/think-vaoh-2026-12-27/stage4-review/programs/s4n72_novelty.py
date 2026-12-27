"""Is the regularized bound at 72 new? A scan of the record, read as data.

Decides nothing about the packing. It answers three questions of the regularization
guide's Register Candidates, on two trees of the repository (``main`` and the pull
request's head):

1. **Does an earlier certificate state this side?** Every blob of each tree is read through
   ``git cat-file --batch`` (``.gz`` and ``.xz`` decompressed) and searched for the side's
   numerator, its decimal expansion to 21 places, and its 16- and 14-place ceilings.
2. **Does a larger count's verified upper bound lie at or below it?** Every case record
   ``packing/frontier/n-NNN.md`` with ``NNN > 72`` is read (its YAML front matter, with
   PyYAML's safe loader), and each upper lane's ``exact_form`` is compared with the side:
   exactly for integers, fractions and decimals, by its stated isolating interval for a
   ``root(...)`` form, and at 60 digits for a closed form in square roots (parsed by a small
   ``ast`` evaluator that admits numbers, ``+ - * /`` and ``sqrt``). For ``m >= 81`` the area
   bound ``s(m) >= sqrt(m) >= 9`` already puts every valid upper bound above the side.
3. **The next count's ceiling**: the verified and reported upper lanes at 73, and every
   register entry of kind ``upper-bound``, ``optimality`` or ``exact-side`` whose scope
   holds a count from 73 to 81, with the bounds its claim states.
4. **Smaller counts**: since ``s(n) <= s(72)`` for ``n < 72``, the side would lower any
   smaller count whose verified upper bound lies above it; every case record with
   ``NNN < 72`` is read the same way, and those whose verified upper bound is not at or
   below the side are listed.

It also lists every register entry whose scope holds 72, with its kind and side, on both
trees, and the upper lanes of the case record at 72.

Usage (from anywhere; ``REPO`` is a clone holding both revisions)::

    packing/.venv/bin/python -I s4n72_novelty.py REPO MAIN_REV HEAD_REV --out OUT.json
"""

from __future__ import annotations

import argparse
import ast
import gzip
import json
import lzma
import re
import subprocess
import time
from fractions import Fraction
from pathlib import Path

import mpmath
import yaml

mpmath.mp.dps = 60
SIDE = Fraction(1799912572716001991838837223701, 2 * 10**29)
T532 = Fraction(89995628635800467964949993500516855554773, 10**40)
PATTERNS = {
    "numerator 1799912572716001991838837223701": re.compile(rb"1799912572716001991838837223701"),
    "decimal 8.999562863580009959194 (21 places)": re.compile(rb"8\.999562863580009959194"),
    "16-place ceiling 8.9995628635800100": re.compile(rb"8\.9995628635800100(?![0-9])"),
    "14-place ceiling 8.99956286358001": re.compile(rb"8\.99956286358001(?![0-9])"),
}


def git(repo: str, *args: str) -> bytes:
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True).stdout


def blobs(repo: str, rev: str) -> list[tuple[str, str]]:
    out = git(repo, "ls-tree", "-r", "-z", rev)
    items = []
    for rec in out.split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        _mode, kind, sha = meta.split()
        if kind == b"blob":
            items.append((path.decode("utf-8", "replace"), sha.decode()))
    return items


def stream_blobs(repo: str, shas: list[str]):
    """Yield (sha, bytes) for each blob, one at a time, through one cat-file process."""
    proc = subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE)
    assert proc.stdin and proc.stdout
    for sha in shas:
        proc.stdin.write(sha.encode() + b"\n")
        proc.stdin.flush()
        header = proc.stdout.readline().split()
        size = int(header[2])
        data = proc.stdout.read(size)
        proc.stdout.read(1)
        yield sha, data
    proc.stdin.close()
    proc.wait()


def read_blobs(repo: str, shas: list[str]) -> dict[str, bytes]:
    return dict(stream_blobs(repo, shas))


def expand(path: str, raw: bytes) -> bytes:
    try:
        if path.endswith(".gz"):
            return gzip.decompress(raw)
        if path.endswith(".xz"):
            return lzma.decompress(raw)
    except (OSError, lzma.LZMAError, EOFError):
        return raw
    return raw


def scan_trees(repo: str, revs: dict[str, str]) -> dict:
    """Search every blob of every named tree once; report the paths that hold each pattern."""
    trees = {name: blobs(repo, rev) for name, rev in revs.items()}
    suffix: dict[str, str] = {}
    for items in trees.values():
        for path, sha in items:
            suffix.setdefault(sha, path)
    found: dict[str, set[str]] = {}
    total = 0
    for sha, raw in stream_blobs(repo, sorted(suffix)):
        total += len(raw)
        text = expand(suffix[sha], raw)
        found[sha] = {name for name, pat in PATTERNS.items() if pat.search(text)}
    out = {}
    for name, items in trees.items():
        hits: dict[str, list[str]] = {k: [] for k in PATTERNS}
        for path, sha in items:
            for k in found[sha]:
                hits[k].append(path)
        out[name] = {"rev": revs[name], "files": len(items), "hits": hits}
    out["_blobs_read"] = {"unique": len(suffix), "bytes": total}
    return out


# ---------------------------------------------------------------- exact forms


def _safe_eval(node):
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return mpmath.mpf(node.value) if isinstance(node.value, float) else mpmath.mpf(int(node.value))
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
        a, b = _safe_eval(node.left), _safe_eval(node.right)
        return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b, ast.Div: a / b}[type(node.op)]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _safe_eval(node.operand)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sqrt" and len(node.args) == 1:
        return mpmath.sqrt(_safe_eval(node.args[0]))
    raise ValueError(f"form not admitted: {ast.dump(node)}")


def compare(form: str) -> dict:
    """Compare an exact_form with SIDE; returns the relation and how it was decided."""
    f = str(form).strip()
    if re.fullmatch(r"-?\d+(/\d+)?", f):
        v = Fraction(f)
        return {"value": float(v), "above_side": v > SIDE, "at_or_below_side": v <= SIDE, "how": "exact rational"}
    if re.fullmatch(r"-?\d+\.\d+", f):
        v = Fraction(f)
        return {"value": float(v), "above_side": v > SIDE, "at_or_below_side": v <= SIDE, "how": "exact decimal"}
    m = re.fullmatch(r"root\((.*),\s*([0-9.]+),\s*([0-9.]+)\)", f)
    if m:
        lo, hi = Fraction(m.group(2)), Fraction(m.group(3))
        return {"value": float(lo), "above_side": lo > SIDE, "at_or_below_side": hi <= SIDE,
                "how": "stated isolating interval"}
    m = re.fullmatch(r"root\(([A-Za-z_][A-Za-z0-9_]*),\s*([0-9.]+)\)", f)
    if m:
        # A named root with one stated decimal: decided only when it is far from the side.
        v = Fraction(m.group(2))
        far = abs(v - SIDE) > Fraction(1, 1000)
        return {"value": float(v), "above_side": bool(far and v > SIDE), "at_or_below_side": bool(far and v < SIDE),
                "how": "stated decimal of a named root, more than 0.001 from the side"}
    if "sqrt" in f:
        expr = re.sub(r"\)\s*sqrt", ")*sqrt", f)
        expr = re.sub(r"(\d)\s*sqrt", r"\1*sqrt", expr)
        v = _safe_eval(ast.parse(expr, mode="eval"))
        side = mpmath.mpf(SIDE.numerator) / SIDE.denominator
        gap = v - side
        decided = abs(gap) > mpmath.mpf(10) ** -50
        return {"value": float(v), "above_side": bool(decided and gap > 0),
                "at_or_below_side": bool(decided and gap <= 0), "how": "closed form at 60 digits"}
    return {"value": None, "above_side": None, "at_or_below_side": None, "how": f"not parsed: {f[:60]}"}


def front_matter(text: str) -> dict:
    parts = text.split("\n---", 1)
    head = parts[0]
    if head.startswith("---"):
        head = head[3:]
    return yaml.load(head, Loader=yaml.CSafeLoader)


def case_records(repo: str, rev: str) -> dict:
    items = [(p, s) for p, s in blobs(repo, rev) if re.fullmatch(r"packing/frontier/n-\d{3,4}\.md", p)]
    content = read_blobs(repo, [s for _, s in items])
    rows = []
    for path, sha in sorted(items):
        n = int(re.search(r"n-(\d+)\.md", path).group(1))
        fm = front_matter(content[sha].decode("utf-8"))
        pk = fm.get("packing", {})
        row = {"n": n}
        for lane in ("verified_upper_bound", "reported_upper_bound"):
            ub = pk.get(lane) or {}
            form = ub.get("exact_form", ub.get("value"))
            shown = None if form is None else (str(form) if len(str(form)) <= 80 else str(form)[:72] + "...")
            row[lane] = {"exact_form": shown, **(compare(form) if form is not None else {})}
        rows.append(row)
    below = [r for r in rows if r["n"] < 72]
    rows = [r for r in rows if r["n"] >= 72]
    above = [r for r in rows if r["n"] > 72]
    problems = [r for r in above if r["verified_upper_bound"].get("above_side") is not True]
    return {
        "smaller_counts_read": len(below),
        "smaller_counts_verified_upper_above_side": [
            {"n": r["n"], "verified_upper_bound": r["verified_upper_bound"]}
            for r in below if r["verified_upper_bound"].get("at_or_below_side") is not True],
        "n71": next((r for r in below if r["n"] == 71), None),
        "counts_read": len(rows),
        "n72": next((r for r in rows if r["n"] == 72), None),
        "n73": next((r for r in rows if r["n"] == 73), None),
        "counts_above_72": len(above),
        "largest_count": max(r["n"] for r in rows),
        "least_verified_upper_above_72": min(
            ((r["verified_upper_bound"]["value"], r["n"]) for r in above if r["verified_upper_bound"].get("value") is not None)),
        "verified_upper_at_or_below_side": [r["n"] for r in above if r["verified_upper_bound"].get("at_or_below_side")],
        "not_decided_above_side": problems,
        "n73_to_n81": [r for r in rows if 73 <= r["n"] <= 81],
    }


def register_at_72(repo: str, rev: str) -> list[dict]:
    raw = git(repo, "show", f"{rev}:packing/frontier/results.yaml")
    doc = yaml.load(raw, Loader=yaml.CSafeLoader)
    out = []
    for e in doc["results"]:
        ns = (e.get("scope") or {}).get("n_values") or []
        if 72 in ns:
            claim = " ".join(str(e.get("claim", "")).split())
            sides = re.findall(r"s\(72\)\s*(<=|≤|>=|≥|>|<)\s*([0-9./]+)", claim)
            out.append({"id": e["id"], "kind": e.get("kind"), "n_values": ns if len(ns) < 8 else f"{len(ns)} counts",
                        "verification": e.get("verification"), "confirmation": e.get("confirmation"),
                        "stated": [(op, v.rstrip(".")) for op, v in sides[:3]]})
    return out


def register_73_to_81(repo: str, rev: str) -> list[dict]:
    """Register entries that bear on the upper side at 73 to 81: upper bounds and values."""
    raw = git(repo, "show", f"{rev}:packing/frontier/results.yaml")
    doc = yaml.load(raw, Loader=yaml.CSafeLoader)
    out = []
    for e in doc["results"]:
        ns = (e.get("scope") or {}).get("n_values") or []
        hit = [n for n in ns if 73 <= n <= 81]
        if not hit or e.get("kind") not in ("upper-bound", "optimality", "exact-side"):
            continue
        claim = " ".join(str(e.get("claim", "")).split())
        stated = re.findall(r"s\((7[3-9]|8[01])\)\s*(<=|≤|=)\s*([0-9./]+)", claim)
        out.append({"id": e["id"], "kind": e.get("kind"), "counts_73_to_81": hit,
                    "verification": e.get("verification"), "stated": sorted({f"s({a}) {b} {c.rstrip('.')}" for a, b, c in stated})})
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("main_rev")
    ap.add_argument("head_rev")
    ap.add_argument("--out")
    args = ap.parse_args()
    t0 = time.process_time()
    w0 = time.time()
    revs = {"main": git(args.repo, "rev-parse", args.main_rev).decode().strip(),
            "head": git(args.repo, "rev-parse", args.head_rev).decode().strip()}
    result = {
        "side": f"{SIDE.numerator}/{SIDE.denominator}",
        "side_float": float(SIDE),
        "t532_side_minus_side": float(T532 - SIDE),
        "revisions": revs,
        "side_text_scan": scan_trees(args.repo, revs),
        "case_records": {name: case_records(args.repo, rev) for name, rev in revs.items()},
        "register_entries_scoped_to_72": {name: register_at_72(args.repo, rev) for name, rev in revs.items()},
        "register_entries_73_to_81": {name: register_73_to_81(args.repo, rev) for name, rev in revs.items()},
    }
    main_hits = result["side_text_scan"]["main"]["hits"]
    head_hits = result["side_text_scan"]["head"]["hits"]
    result["side_text_new_in_head"] = {k: sorted(set(head_hits[k]) - set(main_hits[k])) for k in PATTERNS}
    result["cpu_seconds"] = round(time.process_time() - t0, 2)
    result["wall_seconds"] = round(time.time() - w0, 1)
    text = json.dumps(result, indent=1, default=str)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
