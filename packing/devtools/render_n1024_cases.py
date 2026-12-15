#!/usr/bin/env python3
"""Export `SquarePackingCase/v2` records and fast parallel HTML case pages for n = 325..1024.

Two coordinated capabilities keep the `n = 325..1024` horizon aligned with the canonical
`1..324` corpus without touching tracked `packing/frontier/` ahead of corpus widening:

1. **Part A — `SquarePackingCase/v2` Record Generator** (`build_case_frontmatter`,
   `export_frontier_cases`):
   Combines the staged `witnesses-325-1024/manifest.json` (from `assemble_n1024_packings.py`),
   universal lower bounds (`devtools.assemble_n1024_lower_bounds`), and optional
   `regularization-manifest.json` (from `regularize_n1024_batch.py`) to emit schema-validated
   `n-0325.md` .. `n-1024.md` documents into `--frontier-out DIR`.

2. **Part B — Fast Parallel `cases/325..1024.html` Page Renderer**
   (`render_extended_case_pages`, `link_case_324_to_extended`):
   Renders complete standalone `cases/<N>.html` pages matching the exact
   `<article class="site-case" data-case="N">` DOM contract expected by `case-popover.js` and
   `article-loader.js`, reusing the shared site shell, CSS, navigation bar, prev/next steppers
   (`324 <-> 325 <-> ... <-> 1024`), verified/reported bounds, gap, exact credit/source
   attribution, regularization state, and crisp inline `<svg>` packing drawings compiled
   directly from `atlas-data/{meta.json, poses-325-1024.bin}`.

Usage, from `packing/`:

    uv run --frozen --all-extras --group dev python -m devtools.render_n1024_cases \\
        --witness-manifest storage/local/staging/witnesses-325-1024/manifest.json \\
        --frontier-out /tmp/frontier-n1024 --validate --summary

    uv run --frozen --all-extras --group dev python -m devtools.render_n1024_cases \\
        --pose-bundle-dir /tmp/atlas-bundle \\
        --witness-manifest storage/local/staging/witnesses-325-1024/manifest.json \\
        --html-out /tmp/cases-n1024 --workers 8 --summary
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import struct
import time
from collections import Counter
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal, localcontext
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

import yaml
from jsonschema_rs import Draft202012Validator
from strif import atomic_output_file

from devtools import assemble_n1024_lower_bounds as lower_bounds
from devtools import build_atlas_pose_bundle as pose_bundle
from devtools import check_basic_bounds, render_overview
from devtools import render_frontier_page as frontier
from sqpack.yamlio import load_yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
CASE_SCHEMA_PATH = ROOT / "frontier" / "square-packing-case.schema.yaml"
DEFAULT_N_MIN = 325
DEFAULT_N_MAX = 1024
DEFAULT_WORKERS = 8
DISPLAY_UPPER_PLACES = 14
SOURCE_REVIEWED_DEFAULT = "2026-12-09"
GCS_WITNESS_CUSTODY_URI = "gs://squaremath-org/squaremath/corpus/n-325-1024/witnesses/v1"

#: Evidence identifiers for n = 325..1024 records (all conform to `^E-[a-z0-9-]+$`).
EV_GRID_UPPER = "E-basic-grid-upper"
EV_N1024_GRID_REPORT = "E-n1024-grid-upper-report"
EV_N1024_EXACT_UPPER = "E-n1024-two-route-exact-upper"
EV_N1024_CORPUS_REPORT = "E-n1024-corpus-upper-report"
EV_N1024_CLAIM_ONLY_REPORT = "E-n1024-evand-claim-only-report"

#: Generators allowed by `square-packing-case.schema.yaml` under `$defs/regularization`.
SCHEMA_REGULARIZATION_GENERATORS: frozenset[str] = frozenset(
    {
        "regularize_axis_components/2",
        "evand-regularize",
        "evand-author-regularize/1",
        "regularize_grid_slack/0",
        "regularize_grid_slack/1",
        "regularize_grid_slack/2",
        "regularize_grid_slack/3",
        "regularize_grid_blocks/1",
        "regularize_grid_blocks/2",
        "regularize_local_stencil/1",
        "regularize_local_stencil/2",
    }
)
#: Wholly first-party Squares Project generators (no upstream regularizer lineage).
FIRST_PARTY_REGULARIZATION_GENERATORS: frozenset[str] = frozenset(
    {
        "regularize_axis_components/2",
        "regularize_grid_blocks/1",
        "regularize_grid_blocks/2",
        "regularize_local_stencil/1",
        "regularize_local_stencil/2",
    }
)

_CLAIM_ONLY_RE = re.compile(
    r"s\s*=\s*([0-9]+(?:\.[0-9]+)?)\s+by\s+(.+?)\s*\((\d{4}-\d{2}-\d{2})\)"
)
_Q_SQRT2_RE = re.compile(
    r"^\s*(?P<a>-?\d+(?:/\d+)?)\s*(?P<sign>[+-])\s*(?:(?P<b>\d+(?:/\d+)?)\s*\*\s*)?sqrt\(2\)\s*$"
)
_YEAR_RE = re.compile(r"(\d{4})")
_UNPACK_RECORD = struct.Struct(pose_bundle.RECORD_FORMAT).iter_unpack
_CASE_324_STEPS_RE = re.compile(
    r'(<nav\s+class="site-case-steps"\s+aria-label="Cases">)(.*?)(</nav>)',
    re.DOTALL,
)
_COMMON_DOC_FOOTER = (
    "<!-- This document follows common-doc-guidelines.md.\n"
    "See github.com/jlevy/practical-prose and review guidelines before editing.\n"
    "-->\n"
)


def _esc(text: object) -> str:
    return html.escape(str(text), quote=True)


@cache
def _case_validator(schema_path: Path = CASE_SCHEMA_PATH) -> Draft202012Validator:
    return Draft202012Validator(load_yaml(schema_path.read_text(encoding="utf-8")))


def validate_case_payload(
    payload: Mapping[str, Any],
    *,
    schema_path: Path = CASE_SCHEMA_PATH,
) -> list[str]:
    """Validate one `SquarePackingCase/v2` `packing` mapping against schema + basic bounds."""
    validator = _case_validator(schema_path)
    errors: list[str] = []
    for err in sorted(
        validator.iter_errors(dict(payload)), key=lambda item: list(item.instance_path)
    ):
        loc = "/".join(str(part) for part in err.instance_path) or "<root>"
        errors.append(f"{loc}: {err.message}")
    errors.extend(check_basic_bounds.check_case_basic_bounds(payload))
    status = payload.get("status")
    v_up = payload.get("verified_upper_bound")
    v_lo = payload.get("verified_lower_bound")
    if isinstance(v_up, Mapping) and isinstance(v_lo, Mapping):
        up_id = v_up.get("exact_form") or v_up.get("value")
        lo_id = v_lo.get("exact_form") or v_lo.get("value")
        if status == "proved" and up_id != lo_id:
            errors.append(
                f"n={payload.get('n')}: status='proved' requires matching verified bounds "
                f"({lo_id!r} != {up_id!r})"
            )
        if status == "open" and up_id is not None and up_id == lo_id:
            errors.append(
                f"n={payload.get('n')}: matching verified bounds require status='proved'"
            )
    return errors


def load_witness_manifest(path: Path) -> dict[int, dict[str, Any]]:
    """Load `manifest.json` from `assemble_n1024_packings.py`, indexed by case count `n`."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    entries = raw.get("entries") if isinstance(raw, Mapping) else raw
    if not isinstance(entries, list):
        raise TypeError(f"{path}: expected a JSON object with an 'entries' list")
    indexed: dict[int, dict[str, Any]] = {}
    for item in entries:
        if not isinstance(item, Mapping) or "n" not in item:
            raise ValueError(f"{path}: malformed witness manifest entry")
        indexed[int(item["n"])] = dict(item)
    return indexed


def load_regularization_manifest(path: Path | None) -> dict[int, dict[str, Any]]:
    """Load `regularization-manifest.json` (or a directory with manifest / `per_n/*.json`)."""
    if path is None:
        return {}
    target = path
    if target.is_dir():
        manifest_file = target / "regularization-manifest.json"
        if manifest_file.is_file():
            target = manifest_file
        else:
            per_n = target / "per_n"
            if not per_n.is_dir():
                return {}
            indexed: dict[int, dict[str, Any]] = {}
            for receipt_path in sorted(per_n.glob("n-*.json")):
                row = json.loads(receipt_path.read_text(encoding="utf-8"))
                if isinstance(row, Mapping) and "n" in row:
                    indexed[int(row["n"])] = dict(row)
            return indexed
    if not target.is_file():
        raise FileNotFoundError(f"regularization manifest not found: {target}")
    raw = json.loads(target.read_text(encoding="utf-8"))
    if isinstance(raw, Mapping) and isinstance(raw.get("entries"), list):
        return {int(row["n"]): dict(row) for row in raw["entries"] if "n" in row}
    if isinstance(raw, Mapping) and "n" in raw:
        return {int(raw["n"]): dict(raw)}
    if isinstance(raw, Mapping):
        return {
            int(key): dict(val)
            for key, val in raw.items()
            if isinstance(key, str) and key.isdigit() and isinstance(val, Mapping)
        }
    raise ValueError(f"{target}: unrecognized regularization manifest structure")


def _strip_trailing_zeros(text: str) -> str:
    if "." not in text:
        return text
    return text.rstrip("0").rstrip(".")


def _ceil_decimal_fraction(value: Fraction, places: int = DISPLAY_UPPER_PLACES) -> str:
    """Round an exact `Fraction` UP to `places` decimal places without binary64 drift."""
    if value.denominator == 1:
        return str(value.numerator)
    scale = 10**places
    scaled_num = value.numerator * scale
    quot, rem = divmod(scaled_num, value.denominator)
    if rem > 0:
        quot += 1
    whole, frac = divmod(quot, scale)
    formatted = f"{whole}.{frac:0{places}d}"
    return _strip_trailing_zeros(formatted) if rem == 0 else formatted


def _eval_algebraic_decimal(expr_str: str, prec: int = 60) -> Decimal:
    """Evaluate a closed algebraic side (fast path for `a + b*sqrt(2)`) to `prec` digits."""
    match = _Q_SQRT2_RE.fullmatch(expr_str)
    if match is not None:
        a = Fraction(match.group("a"))
        b = Fraction(match.group("b") or "1")
        if match.group("sign") == "-":
            b = -b
        with localcontext() as ctx:
            ctx.prec = prec
            a_dec = Decimal(a.numerator) / Decimal(a.denominator)
            b_dec = Decimal(b.numerator) / Decimal(b.denominator)
            return a_dec + b_dec * Decimal(2).sqrt()
    import sympy as sp  # noqa: PLC0415

    expr = sp.sympify(expr_str)
    return Decimal(str(sp.N(expr, prec)))


def _ceil_decimal_algebraic(expr_str: str, places: int = DISPLAY_UPPER_PLACES) -> str:
    """Round an algebraic exact side UP at `places` decimal places."""
    val = _eval_algebraic_decimal(expr_str, prec=max(60, places + 24))
    with localcontext() as ctx:
        ctx.prec = max(60, places + 24)
        quant = Decimal(1).scaleb(-places)
        rounded = val.quantize(quant, rounding=ROUND_CEILING)
    return format(rounded, "f")


def _parse_claim_only_note(note: str) -> tuple[str | None, str | None, str | None]:
    """Extract `(claimed_side, claimant, date)` from a `claim_only_note` string."""
    match = _CLAIM_ONLY_RE.search(note)
    if match is None:
        return None, None, None
    return match.group(1), match.group(2).strip(), match.group(3)


def _extract_year(date_text: str | None) -> int | None:
    if not date_text:
        return None
    match = _YEAR_RE.search(str(date_text))
    return int(match.group(1)) if match is not None else None


def _construction_method_for_tier(tier: str) -> str:
    mapping = {
        "grid": "trivial-grid",
        "goebel": "diagonal-strip",
        "friedman_offcentre": "pattern-family",
        "franciscouzo_construction": "pattern-family",
    }
    return mapping.get(tier, "unknown")


_TIER_SOURCE_KEYS: Mapping[str, str] = {
    "grid": "[Integer square grid]",
    "goebel": "[Göbel 1979]",
    "friedman_offcentre": "[Friedman 1998]",
    "franciscouzo_construction": "[franciscouzo/square-packing]",
    "franciscouzo_cert": "[franciscouzo/square-packing]",
    "geiserx_f64": "[GeiserX/squares-in-squares]",
    "in_repo_cert": "[jlevy/squares #798]",
}


def _source_key_for_entry(entry: Mapping[str, Any]) -> str:
    if entry.get("claim_only_note"):
        return "[evand square-packing 2026-12-09]"
    tier = str(entry.get("source_tier") or "")
    if tier in _TIER_SOURCE_KEYS:
        return _TIER_SOURCE_KEYS[tier]
    evand_credit = entry.get("evand_credit")
    if isinstance(evand_credit, Mapping) and evand_credit.get("src"):
        return f"[{evand_credit['src']}]"
    source_name = str(entry.get("source_name") or "").strip()
    return f"[{source_name}]" if source_name else "[n-325-1024 witness corpus]"


def _found_by_for_entry(entry: Mapping[str, Any]) -> list[str]:
    tier = str(entry.get("source_tier") or "")
    if tier == "grid" and not entry.get("claim_only_note"):
        return []
    author = str(entry.get("author") or "").strip()
    if not author or author == "Canonical integer square grid":
        return []
    return [author]


def _resources_for_case(
    n: int,
    witness_entry: Mapping[str, Any],
    lower_entry: Mapping[str, Any],
    source_key: str,
) -> list[dict[str, Any]]:
    resources: list[dict[str, Any]] = []
    seen_keys: set[str] = set()

    def add_resource(
        key: str,
        role: str,
        *,
        local: str | None = None,
        url: str | None = None,
        retrieved: bool | None = None,
    ) -> None:
        if not key or key in seen_keys:
            return
        seen_keys.add(key)
        resources.append(
            {
                "key": key,
                "role": role,
                "local": local,
                "url": url,
                "retrieved": retrieved,
            }
        )

    witness_url = witness_entry.get("source_url")
    evand_credit = witness_entry.get("evand_credit")
    if not witness_url and isinstance(evand_credit, Mapping):
        witness_url = evand_credit.get("url")
    tier = str(witness_entry.get("source_tier") or "")
    upper_role = (
        "formal-certificate"
        if tier in {"franciscouzo_cert", "franciscouzo_construction", "in_repo_cert"}
        else "upper-bound-report"
    )
    add_resource(
        source_key,
        upper_role,
        url=str(witness_url) if witness_url else None,
        retrieved=True if witness_url else None,
    )
    witness_file = str(witness_entry.get("witness_file") or f"n-{n:04d}.yaml")
    add_resource(
        f"[GCS n-325-1024 witness corpus: {witness_file}]",
        "formal-certificate",
        local=None,
        url=f"{GCS_WITNESS_CUSTODY_URI}/{witness_file}",
        retrieved=True,
    )

    for lane in ("verified_lower_bound_source", "reported_lower_bound_source"):
        src_info = lower_entry.get(lane)
        if not isinstance(src_info, Mapping):
            continue
        lb_key = src_info.get("source_key")
        if isinstance(lb_key, str) and lb_key:
            add_resource(lb_key, "lower-bound-proof", retrieved=True)

    return resources


def regularization_credit_phrase(generator: str, *, typographic: bool = False) -> str:
    """Concise layered credit phrase for a regularized view (policy section 7)."""
    apos = "\u2019" if typographic else "'"
    if generator.startswith("regularize_grid_slack/"):
        return (
            f"Squares Project regularization, building on Evan Daniel{apos}s method "
            f"({generator})"
        )
    if generator in FIRST_PARTY_REGULARIZATION_GENERATORS:
        return f"Squares Project regularization ({generator})"
    if generator == "evand-regularize":
        return (
            f"Evan Daniel{apos}s regularizer with Squares Project modifications ({generator})"
        )
    if generator == "evand-author-regularize/1":
        return "Regularized by Evan Daniel (evand/square-packing, MIT)"
    return f"Regularized view ({generator})"


def regularization_frontmatter_credit(generator: str) -> str:
    """Structured `SquarePackingCase/v2` `regularization.items[].credit` line."""
    if generator.startswith("regularize_grid_slack/"):
        return (
            "Squares Project regularization, building on Evan Daniel's method "
            f"({generator}, evand/square-packing, MIT); "
            "pure regularization proving no new bound."
        )
    if generator in FIRST_PARTY_REGULARIZATION_GENERATORS:
        return (
            f"Squares Project regularization ({generator}); "
            "pure regularization proving no new bound."
        )
    if generator == "evand-regularize":
        return (
            "Evan Daniel's regularizer with Squares Project modifications "
            "(evand/square-packing, MIT); pure regularization proving no new bound."
        )
    if generator == "evand-author-regularize/1":
        return (
            "Regularized by Evan Daniel (evand/square-packing, MIT); "
            "pure regularization proving no new bound."
        )
    return (
        f"Regularized by the Squares Project ({generator}); "
        "pure regularization proving no new bound."
    )


def regularization_by(generator: str) -> str:
    """Schema-valid `by` value for `SquarePackingCase/v2` regularization items."""
    if generator == "evand-author-regularize/1":
        return "[Daniel issue 914 2026-11-05]"
    return "project"


def _regularization_frontmatter(
    n: int, reg_entry: Mapping[str, Any] | None
) -> dict[str, Any] | None:
    """Build a schema-valid `regularization` field when an admitted view is drawn."""
    if not isinstance(reg_entry, Mapping):
        return None
    if str(reg_entry.get("state") or "") != "regularized":
        return None
    generator = str(reg_entry.get("generator") or "")
    if generator not in SCHEMA_REGULARIZATION_GENERATORS:
        return None
    side_rel = "same"
    improvement = reg_entry.get("improvement")
    if isinstance(improvement, Mapping) and improvement.get("side_relation") in {
        "same",
        "bound",
        "solved",
    }:
        side_rel = str(improvement["side_relation"])
    credit = regularization_frontmatter_credit(generator)
    phrase = regularization_credit_phrase(generator)
    flip_info = reg_entry.get("flip")
    pose_note = ""
    if isinstance(flip_info, Mapping):
        rot = int(flip_info.get("rotate", 0))
        flp = bool(flip_info.get("flip", False))
        if rot or flp:
            pose_note = f" Drawn in canonical D4 pose (rotate={rot}, flip={flp})."
    note = (
        f"{phrase} at the witness's exact verified side "
        f"(side relation: {side_rel}); two-route exact-verified.{pose_note}"
    )
    return {
        "note": note,
        "items": [
            {
                "by": regularization_by(generator),
                "credit": credit,
                "generator": generator,
                "side": side_rel,
                "of": None,
                "view": f"packing/atlas/known-best/regularized/n-{n:04d}-regularized.yaml.gz",
            }
        ],
    }


def build_case_frontmatter(
    n: int,
    witness_entry: Mapping[str, Any],
    lower_entry: Mapping[str, Any],
    *,
    reg_entry: Mapping[str, Any] | None = None,
    source_reviewed: str = SOURCE_REVIEWED_DEFAULT,
) -> dict[str, Any]:
    """Build a schema-valid `SquarePackingCase/v2` `packing` payload for one count `n`."""
    k = math.isqrt(n - 1) + 1
    tier = str(witness_entry.get("source_tier") or "grid")
    scalar_kind = str(witness_entry.get("kind") or "rational")
    side_exact_raw = str(witness_entry.get("side_exact") or str(k))
    claim_only_note = witness_entry.get("claim_only_note")
    is_grid = tier == "grid"

    # 1. Verified upper bound (always exact-verified via two independent routes or grid).
    if is_grid:
        verified_upper: dict[str, Any] = {
            "value": str(k),
            "exact_form": str(k),
            "evidence": [EV_GRID_UPPER],
        }
        verified_upper_display = str(k)
    elif scalar_kind == "algebraic-number-field":
        verified_upper_display = _ceil_decimal_algebraic(side_exact_raw, DISPLAY_UPPER_PLACES)
        verified_upper = {
            "value": verified_upper_display,
            "exact_form": side_exact_raw,
            "evidence": [EV_N1024_EXACT_UPPER],
        }
    else:
        frac = Fraction(side_exact_raw)
        verified_upper_display = _ceil_decimal_fraction(frac, DISPLAY_UPPER_PLACES)
        verified_upper = {
            "value": verified_upper_display,
            "exact_form": side_exact_raw,
            "evidence": [EV_N1024_EXACT_UPPER],
        }

    # 2. Reported upper bound + blockers (strictly separating claim-only Kaggle bounds).
    source_key = _source_key_for_entry(witness_entry)
    blockers: list[dict[str, Any]] = []
    if isinstance(claim_only_note, str) and claim_only_note.strip():
        claimed_side, claimant, claimed_date = _parse_claim_only_note(claim_only_note)
        reported_upper: dict[str, Any] = {
            "value": claimed_side or str(k),
            "exact_form": None,
            "algebraic_degree": None,
            "minimal_polynomial": None,
            "analytically_optimized": None,
            "catalogue_rigid": "not-stated",
            "construction_method": "unknown",
            "tilt_angles_deg": None,
            "found_by": [claimant] if claimant else [],
            "found_year": _extract_year(claimed_date),
            "improved_by": [],
            "catalogue_pictured": False,
            "source_key": source_key,
            "source_date": claimed_date,
            "retrieved_date": source_reviewed,
            "witnesses": [f"W-n1024-n{n:04d}"],
            "evidence": [EV_N1024_CLAIM_ONLY_REPORT],
        }
        blockers.append(
            {
                "kind": "source-evidence",
                "detail": claim_only_note.strip(),
                "evidence": [EV_N1024_CLAIM_ONLY_REPORT],
            }
        )
    else:
        is_algebraic = scalar_kind == "algebraic-number-field"
        source_date_raw = witness_entry.get("source_date")
        source_date_str = str(source_date_raw) if source_date_raw else None
        evand_credit = witness_entry.get("evand_credit")
        if (
            source_date_str is None
            and isinstance(evand_credit, Mapping)
            and evand_credit.get("date")
        ):
            source_date_str = str(evand_credit["date"])
        reported_upper = {
            "value": f"{k}.0" if is_grid else verified_upper_display,
            "exact_form": str(k) if is_grid else (side_exact_raw if is_algebraic else None),
            "algebraic_degree": 2 if is_algebraic else None,
            "minimal_polynomial": None,
            "analytically_optimized": True if is_algebraic else None,
            "catalogue_rigid": "not-stated",
            "construction_method": _construction_method_for_tier(tier),
            "tilt_angles_deg": [0] if is_grid else ([0, 45] if is_algebraic else None),
            "found_by": _found_by_for_entry(witness_entry),
            "found_year": _extract_year(source_date_str),
            "improved_by": [],
            "catalogue_pictured": not is_grid,
            "source_key": source_key,
            "source_date": source_date_str,
            "retrieved_date": source_reviewed,
            "witnesses": [f"W-n1024-n{n:04d}"],
            "evidence": [EV_N1024_GRID_REPORT if is_grid else EV_N1024_CORPUS_REPORT],
        }

    # 3. Verified & reported lower bounds from `assemble_n1024_lower_bounds`.
    verified_lower = {
        "value": str(lower_entry["verified_lower_bound"]["value"]),
        "exact_form": lower_entry["verified_lower_bound"].get("exact_form"),
        "evidence": list(lower_entry["verified_lower_bound"]["evidence"]),
    }
    reported_lower = dict(lower_entry["reported_lower_bound"])
    reported_lower["evidence"] = list(reported_lower["evidence"])
    reported_lower["proved_by"] = list(reported_lower.get("proved_by") or [])

    # 4. Exact status separation (`proved` only when verified upper & lower match).
    up_id = verified_upper["exact_form"] or verified_upper["value"]
    lo_id = verified_lower["exact_form"] or verified_lower["value"]
    status = "proved" if (up_id is not None and up_id == lo_id) else "open"
    reported_status = str(lower_entry["reported_status"])

    # 5. Deduplicated evidence union across all four lanes + blockers.
    all_evidence = list(
        dict.fromkeys(
            [
                *reported_upper["evidence"],
                *verified_upper["evidence"],
                *reported_lower["evidence"],
                *verified_lower["evidence"],
                *(ev for blocker in blockers for ev in blocker.get("evidence", ())),
            ]
        )
    )

    record: dict[str, Any] = {
        "n": int(n),
        "reported_status": reported_status,
        "status": status,
        "source_reviewed": source_reviewed,
        "reported_upper_bound": reported_upper,
        "verified_upper_bound": verified_upper,
        "reported_lower_bound": reported_lower,
        "verified_lower_bound": verified_lower,
        "rigidity": None,
        "conjectured_optimum": None,
        "priority_notes": [],
        "evidence": all_evidence,
        "conflicts": [],
        "blockers": blockers,
        "resources": _resources_for_case(n, witness_entry, lower_entry, source_key),
    }

    reg_block = _regularization_frontmatter(n, reg_entry)
    if reg_block is not None:
        record["regularization"] = reg_block

    return record


def render_case_markdown(
    n: int,
    packing_record: Mapping[str, Any],
    witness_entry: Mapping[str, Any],
    lower_entry: Mapping[str, Any],
    *,
    reg_entry: Mapping[str, Any] | None = None,
) -> str:
    """Render one complete `n-NNNN.md` `SquarePackingCase/v2` Markdown document."""
    frontmatter_doc = {
        "title": f"s({n}) — square packing case",
        "softschema": {
            "contract": "packing.squares:SquarePackingCase/v2",
            "schema": "square-packing-case.schema.yaml",
            "envelope": "packing",
            "status": "enforced",
        },
        "packing": dict(packing_record),
    }
    yaml_text = yaml.safe_dump(
        frontmatter_doc,
        sort_keys=False,
        allow_unicode=True,
        width=100,
    )

    status = str(packing_record["status"])
    reported_status = str(packing_record["reported_status"])
    v_up = packing_record["verified_upper_bound"]
    v_lo = packing_record["verified_lower_bound"]
    r_up = packing_record["reported_upper_bound"]
    r_lo = packing_record["reported_lower_bound"]
    gap_dec = Decimal(str(v_up["value"])) - Decimal(str(v_lo["value"]))

    lines: list[str] = [
        "---",
        yaml_text.rstrip("\n"),
        "---",
        f"# `s({n})` — {'solved' if status == 'proved' else 'open'}",
        "",
    ]

    if status == "proved":
        lines.append(
            f"$s({n}) = {v_up['value']}$. Verified upper and lower bounds coincide exactly."
        )
    else:
        rep_note = (
            " (reported proved in the external source lane, awaiting full replay here)"
            if reported_status == "proved"
            else ""
        )
        lines.append(
            f"Open{rep_note}. Verified bounds place "
            f"${v_lo['value']} \\le s({n}) \\le {v_up['value']}$ "
            f"(gap ${frontier.decimal_text(gap_dec)}$)."
        )

    lines.extend(["", "## The packing", ""])
    author = str(witness_entry.get("author") or "Canonical integer square grid")
    source_name = str(witness_entry.get("source_name") or r_up["source_key"])
    source_url = witness_entry.get("source_url")
    source_clause = f"[{source_name}]({source_url})" if source_url else source_name
    witness_file = str(witness_entry.get("witness_file") or f"n-{n:04d}.yaml")
    sha256 = str(witness_entry.get("sha256") or "")
    route1 = str(witness_entry.get("route1_checker") or "sqpack.witness+sqpack.verify")
    route2 = str(witness_entry.get("route2_checker") or "independent exact checker")
    lines.append(
        f"- **Attribution:** {author} ({source_clause}; "
        f"tier `{witness_entry.get('source_tier')}`)."
    )
    lines.append(
        f"- **Exact verification:** Two-route exact witness (`{witness_entry.get('kind')}`): "
        f"`{route1}` and `{route2}`."
    )
    custody = f"`{GCS_WITNESS_CUSTODY_URI}/{witness_file}`"
    if sha256:
        custody += f" (SHA-256 `{sha256[:16]}...`)"
    lines.append(f"- **Bulk custody (OR-18):** {custody}.")
    if witness_entry.get("claim_only_note"):
        lines.append(f"- **Claim-only report:** {witness_entry['claim_only_note']}")

    if isinstance(reg_entry, Mapping):
        lines.extend(["", "## Regularization", ""])
        state = str(reg_entry.get("state") or "unknown")
        generator = reg_entry.get("generator")
        flip_info = reg_entry.get("flip")
        pose_desc = "identity"
        if isinstance(flip_info, Mapping):
            rot = int(flip_info.get("rotate", 0))
            flp = bool(flip_info.get("flip", False))
            pose_desc = f"rotate={rot}, flip={flp}"
        gen_clause = f" via `{generator}`" if generator else ""
        lines.append(
            f"- **Resting state:** `{state}`{gen_clause}; canonical D4 flip pose `{pose_desc}`."
        )
        if state == "regularized" and generator:
            lines.append(f"- **Credit:** {regularization_credit_phrase(str(generator))}.")

    lines.extend(["", "## The lower bound", ""])
    v_src = lower_entry.get("verified_lower_bound_source") or {}
    r_src = lower_entry.get("reported_lower_bound_source") or {}
    lines.append(
        f"- **Verified floor:** `{v_lo['value']}` "
        f"(theorem `{v_src.get('theorem_id', 'unknown')}`, {v_src.get('rungs', 'V3/C3')})."
    )
    lines.append(
        f"- **Reported floor:** `{r_lo['value']}` "
        f"(theorem `{r_src.get('theorem_id', 'unknown')}`, {r_src.get('rungs', 'V0/C1')})."
    )
    if r_lo.get("note"):
        lines.append(f"- **Note:** {r_lo['note']}")

    lines.extend(["", _COMMON_DOC_FOOTER.rstrip("\n"), ""])
    return "\n".join(lines)


def export_frontier_cases(
    witness_manifest_path: Path,
    frontier_out: Path,
    *,
    regularization_manifest_path: Path | None = None,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
    validate: bool = True,
    source_reviewed: str = SOURCE_REVIEWED_DEFAULT,
) -> dict[str, Any]:
    """Export `n-0325.md..n-1024.md` `SquarePackingCase/v2` records into `frontier_out`."""
    started = time.perf_counter()
    witness_by_n = load_witness_manifest(witness_manifest_path)
    reg_by_n = load_regularization_manifest(regularization_manifest_path)
    lb_bundle = lower_bounds.assemble_lower_bounds(n_min=n_min, n_max=n_max)
    lb_by_n = {int(rec["n"]): rec for rec in lb_bundle["records"]}

    frontier_out.mkdir(parents=True, exist_ok=True)

    counts = sorted(n for n in range(n_min, n_max + 1) if n in witness_by_n)
    if not counts:
        raise ValueError(
            f"no manifest entries in {witness_manifest_path} within n={n_min}..{n_max}"
        )

    by_status: Counter[str] = Counter()
    by_reported_status: Counter[str] = Counter()
    claim_only_count = 0
    regularized_count = 0
    validation_errors: dict[int, list[str]] = {}

    for n in counts:
        w_entry = witness_by_n[n]
        l_entry = lb_by_n[n]
        r_entry = reg_by_n.get(n)
        payload = build_case_frontmatter(
            n,
            w_entry,
            l_entry,
            reg_entry=r_entry,
            source_reviewed=source_reviewed,
        )
        if validate:
            errs = validate_case_payload(payload)
            if errs:
                validation_errors[n] = errs

        md_text = render_case_markdown(n, payload, w_entry, l_entry, reg_entry=r_entry)
        target = frontier_out / f"n-{n:04d}.md"
        with atomic_output_file(target) as tmp:
            tmp.write_text(md_text, encoding="utf-8")

        by_status[str(payload["status"])] += 1
        by_reported_status[str(payload["reported_status"])] += 1
        if w_entry.get("claim_only_note"):
            claim_only_count += 1
        if "regularization" in payload:
            regularized_count += 1

    elapsed = time.perf_counter() - started
    if validate and validation_errors:
        sample = "; ".join(
            f"n={n}: {errs[0]}" for n, errs in sorted(validation_errors.items())[:5]
        )
        raise ValueError(
            f"SquarePackingCase/v2 validation failed on "
            f"{len(validation_errors)} case(s): {sample}"
        )

    return {
        "n_min": counts[0],
        "n_max": counts[-1],
        "count": len(counts),
        "validated": validate,
        "validation_errors": len(validation_errors),
        "by_status": dict(sorted(by_status.items())),
        "by_reported_status": dict(sorted(by_reported_status.items())),
        "claim_only_count": claim_only_count,
        "regularized_count": regularized_count,
        "elapsed_seconds": round(elapsed, 3),
    }


# ---------------------------------------------------------------------------
# Part B — Fast Parallel `cases/325..1024.html` Page Renderer
# ---------------------------------------------------------------------------


def _square_path_int(corners: Sequence[tuple[int, int]]) -> str:
    """Compact relative SVG closed-path string for one 4-corner polygon."""
    (x, y), *rest = corners
    steps = [f"M{x} {y}"]
    for nx, ny in rest:
        dx, dy = nx - x, ny - y
        if dy == 0:
            steps.append(f"h{dx}")
        elif dx == 0:
            steps.append(f"v{dy}")
        else:
            steps.append(f"l{dx}{'' if dy < 0 else ' '}{dy}")
        x, y = nx, ny
    return "".join(steps) + "z"


def _svg_wrapper(body: str, *, side: float, units: int = 1000) -> str:
    unit = units / 100.0
    box = f"{-unit:g} {-unit:g} {units + 2 * unit:g} {units + 2 * unit:g}"
    frame_width = round(1.2 * unit, 2)
    line_width = round(max(1.5, min(6.0, 0.08 * units / max(side, 1.0))), 2)
    return (
        f'<svg viewBox="{box}" aria-hidden="true" focusable="false">'
        f'<rect x="0" y="0" width="{units}" height="{units}" fill="none" '
        f'stroke="currentColor" stroke-width="{frame_width:g}"/>'
        f'<g stroke="currentColor" stroke-width="{line_width:g}" '
        f'stroke-linejoin="round">{body}</g></svg>'
    )


def svg_from_canonical_grid(
    n: int,
    *,
    k: int,
    grid_shades: Sequence[str],
    units: int = 1000,
) -> str:
    """Render a crisp inline SVG directly for a canonical row-major y-up grid."""
    paths: dict[str, list[str]] = {}
    scale = units / float(k)
    for index in range(n):
        col = index % k
        row = index // k
        contacts = 2 + int(col == k - 1 or index + 1 < n) + int(row == k - 1 or index + k < n)
        fill = grid_shades[4 - contacts]
        x0 = round(col * scale)
        x1 = round((col + 1) * scale)
        y0 = round((k - row - 1) * scale)
        y1 = round((k - row) * scale)
        w = x1 - x0
        h = y1 - y0
        paths.setdefault(fill, []).append(f"M{x0} {y0}h{w}v{h}h{-w}z")
    body = "".join(
        f'<path fill="{fill}" d="{"".join(parts)}"/>' for fill, parts in sorted(paths.items())
    )
    return _svg_wrapper(body, side=float(k), units=units)


def svg_from_pose_slice(
    raw_records: bytes,
    *,
    side: float,
    palette: Sequence[str],
    units: int = 1000,
) -> str:
    """Render a crisp inline SVG directly from packed `SQPB` 8-byte quantized pose records."""
    paths: dict[str, list[str]] = {}
    scale = units / side
    inv_coord = side / pose_bundle.COORD_MAX
    angle_factor = pose_bundle.QUARTER_TURN / pose_bundle.ANGLE_STEPS
    cos_fn = math.cos
    sin_fn = math.sin
    fallback_fill = palette[0] if palette else "#257260"

    for cx_q, cy_q, theta_q, color_idx, sq_flags in _UNPACK_RECORD(raw_records):
        cx = int(cx_q) * inv_coord
        cy = int(cy_q) * inv_coord
        c_idx = int(color_idx)
        fill = palette[c_idx] if c_idx < len(palette) else fallback_fill
        if (int(sq_flags) & pose_bundle.SQ_FLAG_AXIS_ALIGNED) or int(theta_q) == 0:
            x0 = round((cx - 0.5) * scale)
            x1 = round((cx + 0.5) * scale)
            y0 = round((side - (cy + 0.5)) * scale)
            y1 = round((side - (cy - 0.5)) * scale)
            w = x1 - x0
            h = y1 - y0
            paths.setdefault(fill, []).append(f"M{x0} {y0}h{w}v{h}h{-w}z")
        else:
            theta = theta_q * angle_factor
            hc = 0.5 * cos_fn(theta)
            hs = 0.5 * sin_fn(theta)
            corners = (
                (round((cx - hc + hs) * scale), round((side - (cy - hs - hc)) * scale)),
                (round((cx + hc + hs) * scale), round((side - (cy + hs - hc)) * scale)),
                (round((cx + hc - hs) * scale), round((side - (cy + hs + hc)) * scale)),
                (round((cx - hc - hs) * scale), round((side - (cy - hs + hc)) * scale)),
            )
            paths.setdefault(fill, []).append(_square_path_int(corners))

    body = "".join(
        f'<path fill="{fill}" d="{"".join(parts)}"/>' for fill, parts in sorted(paths.items())
    )
    return _svg_wrapper(body, side=side, units=units)


@dataclass(frozen=True, slots=True)
class _CasePageShell:
    """Precomputed, already-rebased shared site shell reused across all extended case pages."""

    template: str
    assets_head: str
    bootstrap: str
    nav: str
    footer: str
    overlay_shells: str
    programs: str
    left_arrow: str
    right_arrow: str
    palette: tuple[str, ...]
    grid_shades: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _CaseRenderTask:
    """Lightweight serializable payload for rendering one `cases/<N>.html` page."""

    n: int
    prev_n: int | None
    next_n: int | None
    k: int
    side: float
    is_grid: bool
    raw_poses: bytes | None
    has_original: bool
    orig_side: float | None
    orig_is_grid: bool
    orig_raw_poses: bytes | None
    meta_credit: str
    orig_credit: str | None
    provisional: bool
    lower_entry: dict[str, Any]
    witness_entry: dict[str, Any] | None
    reg_entry: dict[str, Any] | None


def _build_case_page_shell(meta: Mapping[str, Any]) -> _CasePageShell:
    """Precompute shared assets, nav, footer, scripts, and arrows once in the parent process."""
    from devtools import overview_sections, site_assets  # noqa: PLC0415
    from devtools.render_case_pages import case_popover, rebase_links  # noqa: PLC0415
    from devtools.render_n11_lower_bounds_explainer import (  # noqa: PLC0415
        kpress_static,
        theme_bootstrap,
    )

    head_assets, _ = render_overview.page_assets()
    assets = site_assets.shared().assets
    programs_root = (
        site_assets.script_tag(render_overview.kpress_client_asset(), "index.html")
        + "\n"
        + "\n".join(
            site_assets.script_tag(assets.script_file(path), "index.html")
            for path in render_overview.article_page_scripts(())
        )
    )
    embed_script = render_overview.EMBED_SCRIPT.read_text(encoding="utf-8")
    bootstrap = theme_bootstrap(kpress_static())
    palette = tuple(str(c).lower() for c in (meta.get("palette") or ()))
    grid_shades = tuple(
        str(c).lower() for c in (meta.get("grid_shades") or pose_bundle.canonical_grid_shades())
    )
    return _CasePageShell(
        template=(render_overview.TEMPLATES / "case-record.html").read_text(encoding="utf-8"),
        assets_head=(
            rebase_links(render_overview.favicon_html() + "\n" + head_assets, "cases")
            + f"\n<script>{embed_script}</script>"
        ),
        bootstrap=bootstrap,
        nav=rebase_links(render_overview.nav_html("cases/325.html"), "cases"),
        footer=rebase_links(render_overview.colophon_html(), "cases"),
        overlay_shells=rebase_links(
            '<div class="kpress site-overlay-shells">' + case_popover() + "</div>",
            "cases",
        ),
        programs=rebase_links(programs_root, "cases"),
        left_arrow=overview_sections.arrow_icon("left"),
        right_arrow=overview_sections.arrow_icon("right"),
        palette=palette,
        grid_shades=grid_shades,
    )


def _bar_at(value: float, low: int) -> float:
    return 5.0 + min(1.0, max(0.0, (value - low) / 2.0)) * 90.0


def _bar_num(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else f"{value:.3f}"


def _placed(classes: str, text: str, percent: float, anchor: str = "") -> str:
    attrs = f' class="{classes}"' if classes else ""
    if anchor:
        attrs += f' data-anchor="{anchor}"'
    return f'<span{attrs} style="left: {percent:.3f}%">{text}</span>'


def _render_gap_bar(n: int, lower_val: float, upper_val: float) -> str:
    root = math.sqrt(n)
    k_floor = math.isqrt(n)
    low = k_floor - 1 if k_floor * k_floor == n else k_floor
    marks: list[float] = []
    for val in (float(low), float(low + 1), float(low + 2), root, root + 1.0):
        if val not in marks:
            marks.append(val)
    start = _bar_at(lower_val, low)
    end = _bar_at(upper_val, low)
    rail = [
        '<span class="site-atlas-gap-track"></span>',
        (
            f'<span class="site-atlas-gap-open" style="left: {start:.3f}%; '
            f'width: {max(0.0, end - start):.3f}%"></span>'
        ),
    ]
    integers: list[str] = []
    roots: list[str] = []
    for val in marks:
        whole = val.is_integer()
        at = _bar_at(val, low)
        rail.append(_placed("site-atlas-gap-tick" + ("" if whole else " is-root"), "", at))
        (integers if whole else roots).append(_placed("", _bar_num(val), at))

    crowded = (end - start) < 18.0
    rail.append(_placed("site-atlas-gap-rule", "", start))
    rail.append(_placed("site-atlas-gap-rule", "", end))
    values = [
        _placed("is-lower", f"{lower_val:.2f}", start, "end" if crowded else ""),
        _placed("is-upper", _bar_num(upper_val), end, "start" if crowded else ""),
    ]
    formulas = "".join(
        _placed("site-atlas-gap-formula", label, _bar_at(val, low))
        for label, val in (("√<var>n</var>", root), ("√<var>n</var> + 1", root + 1.0))
    )
    return (
        '<div class="site-atlas-gap">'
        f'<div class="site-atlas-gap-values">{"".join(values)}</div>'
        f'<div class="site-atlas-gap-rail">{"".join(rail)}</div>'
        f'<div class="site-atlas-gap-row">{"".join(integers)}</div>'
        f'<div class="site-atlas-gap-row">{"".join(roots)}</div>'
        f'<div class="site-atlas-gap-row site-atlas-gap-formulas">{formulas}</div></div>'
    )


def _panel(label: str, value_html: str, rows_html: str, extra: str = "") -> str:
    listing = f'<dl class="site-detail">{rows_html}</dl>' if rows_html else ""
    return (
        f'<div class="site-case-bound"><span class="site-card-label">{_esc(label)}</span>'
        f"{value_html}{listing}{extra}</div>"
    )


def _row(label: str, value_html: str) -> str:
    return f"<dt>{_esc(label)}</dt><dd>{value_html}</dd>" if value_html else ""


def _value_display(value_str: str, *, exact_form: str | None = None, note: str = "") -> str:
    short = frontier.decimal_text(value_str)
    full = (
        f'<span class="site-case-decimal">{_esc(value_str)}</span>'
        if value_str != short and value_str.rstrip("0").rstrip(".") != short
        else ""
    )
    exact_line = ""
    if (
        exact_form
        and exact_form != value_str
        and "/" not in exact_form
        and len(exact_form) <= 48
    ):
        exact_line = f'<span class="site-case-decimal">{_esc(exact_form)}</span>'
    note_html = f'<p class="site-case-same">{_esc(note)}</p>' if note else ""
    return (
        f'<p class="site-case-value"><span class="site-case-figures">{_esc(short)}</span></p>'
        f"{exact_line}{full}{note_html}"
    )


def _badge_chip(glyph: str, style: str, text: str, *, named: bool = False) -> str:
    attrs = f'role="img" aria-label="{_esc(text)}"' if named else 'aria-hidden="true"'
    return (
        f'<span class="site-atlas-badge" data-style="{_esc(style)}" {attrs} '
        f'title="{_esc(text)}">{_esc(glyph)}</span>'
    )


def _case_description(
    n: int,
    *,
    lower_str: str,
    upper_str: str,
    credit: str,
    status: str,
) -> str:
    lower = format(Decimal(lower_str), ".9g")
    upper = format(Decimal(upper_str), ".9g")
    state = "proved optimal" if status == "proved" else "open"
    squares = "unit square" if n == 1 else "unit squares"
    credit_short = credit or "the recorded construction"
    desc = (
        f"Packing {n} {squares}: verified side bounds {lower} to {upper}; "
        f"best packing by {credit_short}. Case {state}."
    )
    if len(desc) > render_overview.DESCRIPTION_LIMIT:
        desc = (
            f"Packing {n} {squares}: verified side bounds {lower} to {upper}. "
            f"Case {state}; bounds, packing and credited sources."
        )
    return desc


def _render_one_case_page(task: _CaseRenderTask, shell: _CasePageShell) -> tuple[str, str]:
    """Render one complete standalone `cases/<N>.html` page; returns `(rel_path, html)`."""
    n = task.n
    k = task.k
    w = task.witness_entry
    l_entry = task.lower_entry
    r_entry = task.reg_entry

    # 1. Resolve upper/lower bounds and status from manifest if available, else meta.json.
    v_lb = l_entry["verified_lower_bound"]
    r_lb = l_entry["reported_lower_bound"]
    v_lb_src = l_entry.get("verified_lower_bound_source") or {}
    r_lb_src = l_entry.get("reported_lower_bound_source") or {}
    reported_status = str(l_entry["reported_status"])

    claim_only_note: str | None = None
    if w is not None:
        tier = str(w.get("source_tier") or "grid")
        scalar_kind = str(w.get("kind") or "rational")
        side_exact_raw = str(w.get("side_exact") or str(k))
        if tier == "grid":
            v_ub_val = str(k)
            v_ub_exact: str | None = str(k)
        elif scalar_kind == "algebraic-number-field":
            v_ub_val = _ceil_decimal_algebraic(side_exact_raw, DISPLAY_UPPER_PLACES)
            v_ub_exact = side_exact_raw
        else:
            v_ub_val = _ceil_decimal_fraction(Fraction(side_exact_raw), DISPLAY_UPPER_PLACES)
            v_ub_exact = side_exact_raw

        claim_only_raw = w.get("claim_only_note")
        claim_only_note = str(claim_only_raw).strip() if claim_only_raw else None
        if claim_only_note:
            claimed_side, claimant, claimed_date = _parse_claim_only_note(claim_only_note)
            r_ub_val = claimed_side or v_ub_val
            credit_who = claimant or "Kaggle claim-only report"
            credit_year = str(_extract_year(claimed_date) or "")
            source_label = "[evand square-packing 2026-12-09]"
            source_url = None
            construction_label = "Claim-only report (no public coordinates)"
            same_upper = False
        else:
            r_ub_val = v_ub_val
            found_by = _found_by_for_entry(w)
            credit_who = ", ".join(found_by) if found_by else "Canonical integer square grid"
            credit_year = str(_extract_year(w.get("source_date")) or "")
            source_label = str(w.get("source_name") or _source_key_for_entry(w))
            source_url = str(w["source_url"]) if w.get("source_url") else None
            construction_label = _construction_method_for_tier(tier).replace("-", " ")
            same_upper = True
        upper_verified_label = (
            "Two-route exact verified"
            if tier != "grid"
            else "Exact integer grid (two-route verified)"
        )
    else:
        is_int_grid = task.is_grid and abs(task.side - k) <= 1e-12
        v_ub_val = str(k) if is_int_grid else f"{task.side:.14f}".rstrip("0").rstrip(".")
        v_ub_exact = str(k) if is_int_grid else None
        r_ub_val = v_ub_val
        credit_who = task.meta_credit or (
            "Canonical integer square grid" if is_int_grid else "Pose bundle"
        )
        credit_year = ""
        source_label = "Atlas pose bundle (meta.json)"
        source_url = None
        construction_label = "trivial grid" if is_int_grid else "pose bundle"
        same_upper = True
        upper_verified_label = (
            "Provisional preview (not yet replayed)"
            if task.provisional
            else ("Exact integer grid" if is_int_grid else "Verified packing")
        )

    v_lb_val = str(v_lb["value"])
    v_lb_exact = v_lb.get("exact_form")
    r_lb_val = str(r_lb["value"])
    r_lb_exact = r_lb.get("exact_form")

    up_id = v_ub_exact or v_ub_val
    lo_id = v_lb_exact or v_lb_val
    status = (
        "proved" if (not task.provisional and up_id is not None and up_id == lo_id) else "open"
    )
    gap_dec = max(Decimal(0), Decimal(v_ub_val) - Decimal(v_lb_val))
    gap_display = "0" if status == "proved" or gap_dec == 0 else frontier.decimal_text(gap_dec)

    # 2. Inline packing SVG (and optional "As published" original-pose disclosure).
    if task.is_grid or task.raw_poses is None:
        main_svg = svg_from_canonical_grid(n, k=k, grid_shades=shell.grid_shades)
    else:
        main_svg = svg_from_pose_slice(
            task.raw_poses,
            side=task.side,
            palette=shell.palette,
        )

    as_published_html = ""
    if task.has_original and task.orig_side is not None:
        if task.orig_is_grid or task.orig_raw_poses is None:
            orig_svg = svg_from_canonical_grid(n, k=k, grid_shades=shell.grid_shades)
        else:
            orig_svg = svg_from_pose_slice(
                task.orig_raw_poses,
                side=task.orig_side,
                palette=shell.palette,
            )
        orig_cap = (
            task.orig_credit
            or f"The packing as published, in its source\u2019s pose ({credit_who})"
        )
        as_published_html = (
            '<details class="site-case-published"><summary>As published</summary>'
            '<figure class="site-case-figure site-case-published-figure">'
            f"{orig_svg}<figcaption>{_esc(orig_cap)}</figcaption></figure></details>"
        )

    # 3. Steppers (`prev` / `next`), title, badges, interval, and visual summary.
    steps_parts: list[str] = []
    if task.prev_n is not None:
        steps_parts.append(
            f'<a href="{task.prev_n}.html" rel="prev" data-case-step="{task.prev_n}" '
            f'aria-label="Previous case, n = {task.prev_n}" title="n = {task.prev_n}">'
            f"{shell.left_arrow}</a>"
        )
    if task.next_n is not None:
        steps_parts.append(
            f'<a href="{task.next_n}.html" rel="next" data-case-step="{task.next_n}" '
            f'aria-label="Next case, n = {task.next_n}" title="n = {task.next_n}">'
            f"{shell.right_arrow}</a>"
        )
    steps_html = "".join(steps_parts)

    badges: list[tuple[str, str, str]] = []
    if status == "proved":
        badges.append(("=", "solid", "optimal"))
    elif reported_status == "proved":
        badges.append(("?", "outline", "reported optimal"))
    if v_ub_exact is not None and not task.provisional:
        badges.append(("Q", "solid", "exact upper witness"))
    elif task.provisional:
        badges.append(("~", "outline", "provisional preview"))
    if r_entry is not None and r_entry.get("state") == "regularized":
        badges.append(("R", "outline", "regularized drawing"))

    badge_marks = "".join(_badge_chip(g, st, txt, named=True) for g, st, txt in badges)
    badges_head = f'<span class="site-case-badges">{badge_marks}</span>' if badge_marks else ""
    badge_list_items = "".join(
        f'<li class="site-atlas-pop-item">{_badge_chip(g, st, txt)}{_esc(txt)}</li>'
        for g, st, txt in badges
    )

    reported_tag = (
        f' <span class="site-credit">reported {_esc(reported_status)}</span>'
        if reported_status != status
        else ""
    )
    status_chip = (
        f'<span class="site-chip" data-case-status="{_esc(status)}">{_esc(status)}</span>'
    )

    v_up_short = frontier.decimal_text(v_ub_val)
    v_lo_short = frontier.decimal_text(v_lb_val)
    if status == "proved":
        interval_html = f"<var>s</var>({n}) = {_esc(v_up_short)}"
        bound_stmt = (
            f"<var>s</var>({n}) = "
            f'<span class="is-upper is-exact-value">{_esc(v_up_short)}</span>'
        )
    else:
        interval_html = f"{_esc(v_lo_short)} \u2264 <var>s</var>({n}) \u2264 {_esc(v_up_short)}"
        bound_stmt = (
            f'<span class="is-lower">{_esc(v_lo_short)}</span> '
            f"\u2264 <var>s</var>({n}) \u2264 "
            f'<span class="is-upper">{_esc(v_up_short)}</span>'
        )

    caption_credit = f"{credit_who} {credit_year}".strip() if credit_year else credit_who
    caption = f"Best packing known for {n} unit squares, side {_esc(v_up_short)}" + (
        f", {_esc(caption_credit)}" if caption_credit else ""
    )
    if r_entry is not None and r_entry.get("state") == "regularized":
        gen_name = str(r_entry.get("generator") or "regularized")
        caption_reg = regularization_credit_phrase(gen_name, typographic=True)
        caption += f'. <span class="site-case-regularized">{_esc(caption_reg)}</span>'

    # 4. Bounds panels.
    source_html = (
        f'<a href="{_esc(source_url)}">{_esc(source_label)}</a>'
        if source_url
        else _esc(source_label)
    )
    upper_rows = (
        _row("Found by", _esc(caption_credit))
        + _row("Construction", _esc(construction_label))
        + _row("Source", source_html)
    )
    if w is not None and w.get("evand_credit"):
        ev_cr = w["evand_credit"]
        if isinstance(ev_cr, Mapping):
            ev_parts = [str(ev_cr[key]) for key in ("who", "date", "src") if ev_cr.get(key)]
            if ev_parts:
                upper_rows += _row("Catalogue credit", _esc(", ".join(ev_parts)))
    best_packing_panel = _panel(
        "Best known packing",
        _value_display(r_ub_val, exact_form=None if claim_only_note else v_ub_exact),
        upper_rows,
    )

    verified_upper_rows = _row("Status", _esc(upper_verified_label))
    if w is not None:
        verified_upper_rows += _row("Scalar", _esc(str(w.get("kind") or "rational")))
        verified_upper_rows += _row(
            "Checkers",
            f"<code>{_esc(w.get('route1_checker', ''))}</code>; "
            f"<code>{_esc(w.get('route2_checker', ''))}</code>",
        )
    verified_upper_panel = _panel(
        "Verified upper bound",
        _value_display(
            v_ub_val,
            exact_form=v_ub_exact,
            note="The reported value, verified here."
            if same_upper and not task.provisional
            else "",
        ),
        verified_upper_rows,
    )

    r_lb_who = ", ".join(r_lb.get("proved_by") or [])
    r_lb_year = str(r_lb.get("proved_year") or "")
    r_lb_credit = f"{r_lb_who} {r_lb_year}".strip()
    lower_rows = (
        _row("Proved by", _esc(r_lb_credit))
        + _row("Kind", _esc(str(r_lb.get("kind") or "")))
        + _row(
            "Theorem", _esc(f"{r_lb_src.get('theorem_id', '')} ({r_lb_src.get('rungs', '')})")
        )
        + _row("Source", _esc(str(r_lb.get("source_key") or "")))
        + _row("Note", _esc(str(r_lb.get("note") or "")))
    )
    reported_lower_panel = _panel(
        "Reported lower bound",
        _value_display(r_lb_val, exact_form=r_lb_exact),
        lower_rows,
    )

    same_lower = v_lb_val == r_lb_val and (v_lb_exact == r_lb_exact or not r_lb_exact)
    v_lb_rows = (
        _row("Theorem", _esc(f"{v_lb_src.get('theorem_id', '')} ({v_lb_src.get('rungs', '')})"))
        + _row("Source", _esc(str(v_lb_src.get("source_key") or "Trivial area bound")))
        + _row(
            "Evidence",
            ", ".join(f"<code>{_esc(ev)}</code>" for ev in (v_lb.get("evidence") or ())),
        )
    )
    verified_lower_panel = _panel(
        "Verified lower bound",
        _value_display(
            v_lb_val,
            exact_form=v_lb_exact,
            note="The reported value, verified here." if same_lower else "",
        ),
        v_lb_rows,
    )

    gap_note = (
        "Solved: the verified bounds meet."
        if status == "proved"
        else "Verified upper minus verified lower."
    )
    gap_panel = _panel(
        "Gap",
        f'<p class="site-case-value"><span class="site-decimal">{_esc(gap_display)}</span></p>'
        f'<p class="site-case-same">{gap_note}</p>',
        "",
    )

    # 5. Regularization, claim-only blocker, and custody notes.
    reg_html = ""
    if r_entry is not None:
        state = str(r_entry.get("state") or "unknown")
        gen = r_entry.get("generator")
        flip_info = r_entry.get("flip")
        pose_text = "identity"
        if isinstance(flip_info, Mapping):
            rot = int(flip_info.get("rotate", 0))
            flp = bool(flip_info.get("flip", False))
            decided_by = str(flip_info.get("decided_by") or "")
            pose_text = f"rotate={rot}\u00b0, flip={'yes' if flp else 'no'}" + (
                f" ({decided_by})" if decided_by else ""
            )
        reg_detail = f"State: <code>{_esc(state)}</code>"
        if gen:
            if state == "regularized":
                reg_detail += (
                    f": {_esc(regularization_credit_phrase(str(gen), typographic=True))}"
                )
            else:
                reg_detail += f" via <code>{_esc(gen)}</code>"
        reg_detail += f". Canonical D4 flip pose: {_esc(pose_text)}."
        reg_html = (
            '<div class="site-case-note"><span class="site-card-label">Regularization</span>'
            f"<p>{reg_detail}</p></div>"
        )
    elif task.has_original:
        reg_html = (
            '<div class="site-case-note"><span class="site-card-label">Regularization</span>'
            f"<p>{_esc(task.meta_credit)}</p></div>"
        )

    blocker_html = ""
    if claim_only_note:
        blocker_html = (
            '<div class="site-case-note"><span class="site-card-label">Open questions</span>'
            '<ul class="site-case-list">'
            f"<li><b>Blocker</b> (source evidence): {_esc(claim_only_note)}</li>"
            "</ul></div>"
        )

    custody_lines: list[str] = []
    if w is not None:
        wfile = str(w.get("witness_file") or f"n-{n:04d}.yaml")
        sha = str(w.get("sha256") or "")
        custody_lines.append(
            f"Witness custody: <code>{_esc(GCS_WITNESS_CUSTODY_URI)}/{_esc(wfile)}</code>"
            + (f" (SHA-256 <code>{_esc(sha[:16])}</code>)" if sha else "")
            + "."
        )
    elif task.provisional:
        custody_lines.append(
            "Provisional pose-bundle preview; exact two-route witness record pending."
        )
    else:
        custody_lines.append(
            f"Extended n = 325\u20131024 corpus rendered from compiled pose bundle "
            f"(custody: <code>{_esc(GCS_WITNESS_CUSTODY_URI)}</code>)."
        )
    custody_html = (
        '<div class="site-case-note">'
        '<span class="site-card-label">Verification and custody</span>'
        f"<p>{' '.join(custody_lines)}</p></div>"
    )

    gap_bar_html = _render_gap_bar(n, float(v_lb_val), float(v_ub_val))

    article = (
        f'<article class="site-case" data-case="{n}" data-status="{_esc(status)}">\n'
        '<header class="site-case-head" data-kpress-prose-font="sans">'
        '<span class="site-card-label site-case-eyebrow">Case record</span>'
        '<div class="site-case-title-line">'
        f'<h1 class="site-case-title" id="case-title"><var>n</var> = {n}</h1>'
        f'<nav class="site-case-steps" aria-label="Cases">{steps_html}</nav></div>'
        f'<figure class="site-case-figure">{main_svg}'
        f"<figcaption>{caption}</figcaption></figure>{as_published_html}"
        f'<p class="site-case-status">{badges_head}{reported_tag}{status_chip}</p>'
        f'<p class="site-case-interval">{interval_html}</p></header>\n'
        '<section class="site-case-summary site-atlas-pop" aria-label="Visual summary" '
        'data-kpress-prose-font="sans">'
        f'<div class="site-case-summary-facts">{gap_bar_html}'
        f'<p class="site-atlas-pop-head">Proven</p>'
        f'<p class="site-atlas-pop-bound">{bound_stmt}</p>'
        f'<ul class="site-atlas-pop-badges">{badge_list_items}</ul>'
        "</div></section>\n"
        '<div class="site-case-data" data-kpress-prose-font="sans">'
        '<h3 class="site-case-heading">Bounds</h3>'
        '<div class="site-case-bounds">'
        f"{best_packing_panel}{verified_upper_panel}"
        f"{reported_lower_panel}{verified_lower_panel}{gap_panel}</div>"
        f"{reg_html}{blocker_html}{custody_html}"
        f'<p class="site-case-links"><a href="../atlas.html#atlas-n-{n}">'
        "In the visual atlas</a></p></div>\n"
        "</article>"
    )

    rel_path = f"cases/{n}.html"
    title = f"{n} Unit Squares in a Square: Bounds and Best Packing"
    meta = render_overview.PageMeta(
        title,
        _case_description(
            n,
            lower_str=v_lb_val,
            upper_str=v_ub_val,
            credit=credit_who,
            status=status,
        ),
        rel_path,
        structured_data=(
            render_overview.breadcrumb_data(
                ("Home", "index.html"), ("Atlas", "atlas.html"), (f"n = {n}", rel_path)
            ),
        ),
    )
    head_meta = render_overview.head_tags(meta) + "\n" + render_overview.speculation_rules_tag()
    breadcrumbs = (
        '<nav class="site-breadcrumbs" aria-label="Breadcrumb"><ol>'
        '<li><a href=".././">Home</a></li>'
        '<li><a href="../atlas.html">Visual Atlas</a></li>'
        f'<li aria-current="page">{_esc(title)}</li></ol></nav>'
    )

    page_html = (
        shell.template.replace("{{HEAD}}", head_meta + "\n" + shell.assets_head)
        .replace("{{BOOTSTRAP}}", shell.bootstrap)
        .replace("{{NAV}}", shell.nav)
        .replace("{{RECORD}}", article)
        .replace("{{FOOTER}}", shell.footer)
        .replace("{{PROGRAMS}}", "")
        .replace("</header>", "</header>" + breadcrumbs, 1)
        .replace("</body>", f"{shell.overlay_shells}\n{shell.programs}\n</body>", 1)
    )
    return rel_path, page_html


def _render_chunk(
    args: tuple[list[_CaseRenderTask], _CasePageShell],
) -> list[tuple[str, str]]:
    tasks, shell = args
    return [_render_one_case_page(task, shell) for task in tasks]


def link_case_324_to_extended(
    page: render_overview.Page,
    *,
    next_n: int = DEFAULT_N_MIN,
) -> render_overview.Page:
    """Add `rel="next" data-case-step="325"` to `cases/324.html` when extended cases exist."""
    if page.name != "cases/324.html" or f'data-case-step="{next_n}"' in page.html:
        return page
    from devtools import overview_sections  # noqa: PLC0415

    next_link = (
        f'<a href="{next_n}.html" rel="next" data-case-step="{next_n}" '
        f'aria-label="Next case, n = {next_n}" title="n = {next_n}">'
        f"{overview_sections.arrow_icon('right')}</a>"
    )

    def _inject(match: re.Match[str]) -> str:
        inner = match.group(2)
        if 'rel="next"' in inner:
            return match.group(0)
        return f"{match.group(1)}{inner}{next_link}{match.group(3)}"

    updated, count = _CASE_324_STEPS_RE.subn(_inject, page.html, count=1)
    if count != 1:
        return page
    return page._replace(html=updated)


def _slice_shard_records(shard_bytes: bytes, *, offset: int, count: int) -> bytes:
    start = pose_bundle.HEADER_BYTES + offset * pose_bundle.RECORD_BYTES
    end = start + count * pose_bundle.RECORD_BYTES
    if start < pose_bundle.HEADER_BYTES or end > len(shard_bytes):
        raise ValueError(
            f"pose slice [{offset}..{offset + count}) out of range for shard "
            f"({len(shard_bytes)} bytes)"
        )
    return shard_bytes[start:end]


def render_extended_case_pages(
    *,
    pose_bundle_files: Mapping[str, bytes] | None = None,
    pose_bundle_dir: Path | None = None,
    witness_manifest_path: Path | None = None,
    regularization_manifest_path: Path | None = None,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
    workers: int = DEFAULT_WORKERS,
) -> list[render_overview.Page]:
    """Render complete standalone `cases/<N>.html` pages for `n = n_min..n_max` in parallel."""
    if pose_bundle_files is None and pose_bundle_dir is None:
        raise ValueError("pass either pose_bundle_files or pose_bundle_dir")
    if workers < 1:
        raise ValueError(f"workers must be >= 1, got {workers}")

    if pose_bundle_files is not None:
        files_map = pose_bundle_files
        meta = json.loads(files_map["meta.json"].decode("utf-8"))
    else:
        assert pose_bundle_dir is not None
        meta, files_map = render_overview.load_pose_bundle_files(pose_bundle_dir)

    bundle_max_n = int(meta["max_n"])
    effective_max_n = min(n_max, bundle_max_n)
    if n_min > effective_max_n:
        return []

    shards_by_idx: dict[int, bytes] = {}
    for idx, shard_info in enumerate(meta["shards"]):
        shard_file = str(shard_info["file"])
        shards_by_idx[idx] = files_map[shard_file]

    cases_by_n = {int(entry["n"]): entry for entry in meta["cases"]}
    witness_by_n = (
        load_witness_manifest(witness_manifest_path)
        if witness_manifest_path is not None
        else {}
    )
    reg_by_n = load_regularization_manifest(regularization_manifest_path)
    lb_bundle = lower_bounds.assemble_lower_bounds(n_min=n_min, n_max=effective_max_n)
    lb_by_n = {int(rec["n"]): rec for rec in lb_bundle["records"]}

    shell = _build_case_page_shell(meta)

    tasks: list[_CaseRenderTask] = []
    for n in range(n_min, effective_max_n + 1):
        entry = cases_by_n.get(n)
        if entry is None:
            raise ValueError(f"pose bundle meta.json missing case n={n}")
        is_grid = bool(entry.get("grid"))
        raw_poses: bytes | None = None
        if not is_grid:
            shard_idx = int(entry["shard"])
            offset = int(entry["offset"])
            raw_poses = _slice_shard_records(shards_by_idx[shard_idx], offset=offset, count=n)

        has_original = bool(entry.get("has_original"))
        orig_side = float(entry["orig_side"]) if entry.get("orig_side") is not None else None
        orig_is_grid = bool(entry.get("orig_grid"))
        orig_raw_poses: bytes | None = None
        if (
            has_original
            and not orig_is_grid
            and "orig_shard" in entry
            and "orig_offset" in entry
        ):
            orig_raw_poses = _slice_shard_records(
                shards_by_idx[int(entry["orig_shard"])],
                offset=int(entry["orig_offset"]),
                count=n,
            )

        tasks.append(
            _CaseRenderTask(
                n=n,
                prev_n=n - 1 if n > 1 else None,
                next_n=n + 1 if n < effective_max_n else None,
                k=int(entry["k"]),
                side=float(entry["side"]),
                is_grid=is_grid,
                raw_poses=raw_poses,
                has_original=has_original,
                orig_side=orig_side,
                orig_is_grid=orig_is_grid,
                orig_raw_poses=orig_raw_poses,
                meta_credit=str(entry.get("credit") or ""),
                orig_credit=str(entry["orig_credit"]) if entry.get("orig_credit") else None,
                provisional=bool(entry.get("provisional")),
                lower_entry=lb_by_n[n],
                witness_entry=witness_by_n.get(n),
                reg_entry=reg_by_n.get(n),
            )
        )

    if workers > 1 and len(tasks) >= 32:
        chunk_count = min(workers, len(tasks))
        chunk_size = math.ceil(len(tasks) / chunk_count)
        chunks = [(tasks[i : i + chunk_size], shell) for i in range(0, len(tasks), chunk_size)]
        rendered_pairs: list[tuple[str, str]] = []
        with ProcessPoolExecutor(max_workers=chunk_count) as pool:
            for chunk_out in pool.map(_render_chunk, chunks):
                rendered_pairs.extend(chunk_out)
    else:
        rendered_pairs = [_render_one_case_page(task, shell) for task in tasks]

    pages = [render_overview.Page(path, text) for path, text in rendered_pairs]
    # Verify the shared shell fetches only first-party site assets (one fast check).
    if pages:
        render_overview.assert_fetches_only_assets(pages[0].name, pages[0].html)
    return pages


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--witness-manifest",
        type=Path,
        default=None,
        metavar="PATH",
        help="manifest.json from assemble_n1024_packings.py",
    )
    parser.add_argument(
        "--regularized-manifest",
        type=Path,
        default=None,
        metavar="PATH",
        help="optional regularization-manifest.json or staged regularized dir",
    )
    parser.add_argument(
        "--frontier-out",
        type=Path,
        default=None,
        metavar="DIR",
        help="output directory for SquarePackingCase/v2 n-0325.md..n-1024.md records",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="validate every exported SquarePackingCase/v2 record against schema",
    )
    parser.add_argument(
        "--pose-bundle-dir",
        type=Path,
        default=None,
        metavar="DIR",
        help="compiled atlas-data directory (meta.json + poses-*.bin) for HTML rendering",
    )
    parser.add_argument(
        "--html-out",
        type=Path,
        default=None,
        metavar="DIR",
        help="output directory where cases/<N>.html files are written",
    )
    parser.add_argument("--n-min", type=int, default=DEFAULT_N_MIN)
    parser.add_argument("--n-max", type=int, default=DEFAULT_N_MAX)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--summary", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.frontier_out is None and args.html_out is None:
        raise SystemExit("specify at least one of --frontier-out DIR or --html-out DIR")

    if args.frontier_out is not None:
        if args.witness_manifest is None:
            raise SystemExit("--frontier-out requires --witness-manifest PATH")
        report = export_frontier_cases(
            args.witness_manifest,
            args.frontier_out,
            regularization_manifest_path=args.regularized_manifest,
            n_min=args.n_min,
            n_max=args.n_max,
            validate=args.validate,
        )
        if args.summary:
            print(json.dumps({"frontier_export": report}, indent=2))
        else:
            print(
                f"exported {report['count']} SquarePackingCase/v2 records "
                f"(n={report['n_min']}..{report['n_max']}) to {args.frontier_out} "
                f"in {report['elapsed_seconds']}s "
                f"(validated={report['validated']}, errors={report['validation_errors']})"
            )

    if args.html_out is not None:
        if args.pose_bundle_dir is None:
            raise SystemExit("--html-out requires --pose-bundle-dir DIR")
        started = time.perf_counter()
        pages = render_extended_case_pages(
            pose_bundle_dir=args.pose_bundle_dir,
            witness_manifest_path=args.witness_manifest,
            regularization_manifest_path=args.regularized_manifest,
            n_min=args.n_min,
            n_max=args.n_max,
            workers=args.workers,
        )
        args.html_out.mkdir(parents=True, exist_ok=True)
        for page in pages:
            target = args.html_out / page.name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page.html, encoding="utf-8")
        elapsed = time.perf_counter() - started
        total_bytes = sum(len(p.html.encode("utf-8")) for p in pages)
        summary = {
            "count": len(pages),
            "n_min": args.n_min,
            "n_max": args.n_max,
            "workers": args.workers,
            "total_bytes": total_bytes,
            "elapsed_seconds": round(elapsed, 3),
        }
        if args.summary:
            print(json.dumps({"html_render": summary}, indent=2))
        else:
            print(
                f"rendered {len(pages)} extended case pages under {args.html_out}/cases/ "
                f"({total_bytes // 1024} KB) in {elapsed:.2f}s"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
