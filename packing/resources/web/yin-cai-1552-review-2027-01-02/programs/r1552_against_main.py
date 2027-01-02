"""Lane r1552 (2 January 2027, think-ffk2): set each exact side of r1552_archive_read.py
beside what this checkout holds at its count. Decides no packing.

usage: r1552_against_main.py READ_JSONL MANIFEST_JSON OUT_JSON

For n <= 324 the record's side is the case record's verified upper bound
(frontier/n-NNN.md, packing.verified_upper_bound.exact_form). For n >= 325 three things are
read: the witness of the published partition corpus/n-325-1024/witnesses/v1 (MANIFEST_JSON,
checked against its pinned SHA-256), every upper bound frontier/results.yaml registers at
the count as `s(n) <= x`, and the dated upper-bound rows of frontier/source-coverage.yaml.
"Below main" for n >= 325 means below the least of the partition's witness and the
registered bounds; the least dated row, which is a report and not a verified bound, is given
beside it. A fourth reading is given beside those and changes no relation: the least side
that the claim text of a queued result of campaign/result-requests.yaml states at the count
as `s(n) <= x`, with its issue number. That reading sees only sides written out in a claim;
an archive whose counts are in a table or an attachment is not seen by it.
Run from packing/ with the project interpreter and -I.
"""

import hashlib
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path


def packing_root() -> Path:
    here = Path.cwd().resolve()
    for p in (here, *here.parents):
        if (p / "devtools").is_dir() and (p / "frontier").is_dir():
            return p
    raise SystemExit("run from packing/")


PACKING = packing_root()
sys.path.insert(0, str(PACKING / "src"))

from sqpack.yamlio import safe_load  # noqa: E402

PARTITION = "corpus/n-325-1024/witnesses/v1"
PARTITION_SHA256 = "f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5"
BOUND = re.compile(r"s\((\d+)\)\s*(?:<=|≤)\s*([0-9]+/[0-9]+|[0-9]+\.[0-9]+)")


def ceil_places(value: Fraction, places: int = 12) -> str:
    scale = 10**places
    scaled = -((-value.numerator * scale) // value.denominator)
    return f"{scaled // scale}.{scaled % scale:0{places}d}"


def match_decimal(value: Fraction) -> str:
    return ceil_places(value, 12)


def register_bounds() -> dict[int, list[dict]]:
    results = safe_load((PACKING / "frontier" / "results.yaml").read_text(encoding="utf-8"))
    found: dict[int, list[dict]] = {}
    for result in results["results"]:
        if result.get("kind") != "upper-bound":
            continue
        listed = set((result.get("scope") or {}).get("n_values") or [])
        for match in BOUND.finditer(result.get("claim") or ""):
            n = int(match.group(1))
            if n in listed:
                found.setdefault(n, []).append({
                    "id": result["id"],
                    "rungs": f"{result.get('verification')}/{result.get('confirmation')}",
                    "value": Fraction(match.group(2)),
                })
    return found


def dated_rows() -> dict[int, list[dict]]:
    coverage = safe_load(
        (PACKING / "frontier" / "source-coverage.yaml").read_text(encoding="utf-8")
    )
    found: dict[int, list[dict]] = {}
    for row in coverage["beyond_horizon_claims"]:
        if row.get("claim") == "upper-bound":
            found.setdefault(row["n"], []).append(row)
    return found


def queued_claims() -> dict[int, tuple[Fraction, int, str]]:
    doc = safe_load(
        (PACKING / "campaign" / "result-requests.yaml").read_text(encoding="utf-8")
    )
    least: dict[int, tuple[Fraction, int, str]] = {}
    for entry in doc["issues"]:
        if entry["number"] == 1552:
            continue
        for result in entry.get("results") or []:
            if not result.get("queued"):
                continue
            for match in BOUND.finditer(result.get("claim") or ""):
                n, value = int(match.group(1)), Fraction(match.group(2))
                if n not in least or value < least[n][0]:
                    least[n] = (value, entry["number"], result["key"])
    return least


def house(n: int) -> tuple[Fraction, Fraction]:
    """The case record's verified upper bound and the width within which it is known here.

    An exact_form that is a rational is exact (width 0). An algebraic exact_form is read
    through the record's decimal `value`, with two units of its last place as the width.
    """
    text = (PACKING / "frontier" / f"n-{n:03d}.md").read_text(encoding="utf-8")
    bound = safe_load(text.split("---", 2)[1])["packing"]["verified_upper_bound"]
    try:
        return Fraction(bound["exact_form"]), Fraction(0)
    except ValueError:
        value = str(bound["value"])
        return Fraction(value), Fraction(2, 10 ** len(value.split(".")[1]))


def main() -> None:
    read_path, manifest_path, out = (Path(a) for a in sys.argv[1:4])
    manifest_bytes = manifest_path.read_bytes()
    assert hashlib.sha256(manifest_bytes).hexdigest() == PARTITION_SHA256
    partition = {int(e["n"]): e for e in json.loads(manifest_bytes)["entries"]}
    registered, dated, queued = register_bounds(), dated_rows(), queued_claims()
    rows = []
    for line in read_path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        n, side = r["n"], Fraction(r["side_exact"])
        row = {
            "n": n,
            "attribution_tier": r["attribution_tier"],
            "baseline_source": r["baseline_source"],
            "side_ceil12": r["side_ceil12"],
            "side_exact": r["side_exact"],
            "upright_squares": r["upright_squares"],
            "table_L_bound": r["table_L_bound"],
            "csv_equals_json_binary64": r["csv_equals_json_binary64"],
        }
        width = Fraction(0)
        if n <= 324:
            (main_side, width), holder = house(n), "case record"
            if width:
                holder = "case record (algebraic, read at its decimal value)"
        else:
            entry = partition[n]
            holder = f"partition witness ({entry['author']})"
            try:
                main_side = Fraction(entry["side_exact"])
            except ValueError:
                # An algebraic side, read at the manifest's binary64 value: one unit in the
                # last place of a double between 16 and 32 is under 4e-15.
                main_side, width = Fraction(entry["side_float"]), Fraction(4, 10**15)
                holder += " (algebraic, read at its binary64 value)"
            bounds = sorted(registered.get(n, []), key=lambda b: b["value"])
            if bounds and bounds[0]["value"] < main_side - width:
                width = Fraction(0)
                main_side = bounds[0]["value"]
                holder = f"{bounds[0]['id']} ({bounds[0]['rungs']})"
            row["registered"] = [
                {"id": b["id"], "rungs": b["rungs"], "side_ceil12": ceil_places(b["value"])}
                for b in bounds
            ]
            reports = sorted(dated.get(n, []), key=lambda x: Fraction(str(x["value"])))
            if reports:
                least = reports[0]
                row["least_dated_row"] = {
                    "value": str(least["value"]),
                    "source_id": least.get("source_id"),
                    "disposition": least.get("disposition"),
                    "minus_side": f"{float(Fraction(str(least['value'])) - side):.3e}",
                }
        if n in queued:
            value, issue, key = queued[n]
            row["least_queued_claim"] = {
                "value": str(match_decimal(value)),
                "issue": issue,
                "key": key,
                "minus_side": f"{float(value - side):.3e}",
            }
        row["main_side_exact"] = f"{main_side.numerator}/{main_side.denominator}"
        row["main_side_ceil12"] = ceil_places(main_side)
        row["main_holder"] = holder
        row["main_minus_side"] = f"{float(main_side - side):.6e}"
        row["relation"] = (
            "within the decimal's width"
            if width and abs(side - main_side) <= width
            else "below" if side < main_side else "equal" if side == main_side else "above"
        )
        rows.append(row)
    tally = Counter((r["attribution_tier"], "n<=324" if r["n"] <= 324 else "n>=325", r["relation"]) for r in rows)
    summary = {
        "partition": {"name": PARTITION, "manifest_sha256": PARTITION_SHA256},
        "tally": {" / ".join(k): v for k, v in sorted(tally.items())},
        "rows": rows,
    }
    out.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for k, v in sorted(tally.items()):
        print(v, *k)


if __name__ == "__main__":
    main()
