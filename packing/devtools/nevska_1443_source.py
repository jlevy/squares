"""Read issue 1443's Nevska n = 304 rational packing and its explicit GMP native jobs.

Under OR-18, zero third-party source bytes are retained in Git: the acquisition record
(`acquisition/sources.json`) pins the GitHub attachment archive (`Nevska-Seven-Refined.zip`)
and both `n304` members by byte length and SHA-256, and `facts/n-304.yaml.gz` retains the
first-party derived Witness/v2 fact. Receipt membership is held to the exact rational
coordinates and all three standard controls (`positive`, `duplicate-square-overlap`,
`square-translated-outside-container`) decided via `sqpack` with `rational_backend="gmp"`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import lzma
import zipfile
from collections.abc import Mapping, Sequence
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, Any

from gmpy2 import version as gmp_version
from strif import atomic_output_file

from devtools import evand_arrangement_reports as kernel
from devtools import evand_exact_certificates as legacy
from devtools import retained_data
from devtools import upper_bound_reports as reports
from devtools.retained_data import read_retained_bytes
from sqpack.witness import witness_document
from sqpack.yamlio import load_yaml

MAX_RECEIPT_BYTES = 12 * 1024 * 1024

if TYPE_CHECKING:
    from devtools.upper_bound_houses import Source

PACKET = reports.WEB / "nevska-1443-n304-upper-2026-12-24"
SOURCE_KEY = "[Nevska issue 1443 n304 2026-12-24]"
SOURCES_RECORD = Path("acquisition/sources.json")
ARCHIVE_NAME = "Nevska-Seven-Refined.zip"
ARCHIVE_URL = "https://github.com/user-attachments/files/36821104/Nevska-Seven-Refined.zip"
ARCHIVE_SHA256 = "77573fbaf6a2aefc4a1c77a38e4ec315abf0e9124e57584cc70436a76d9d394a"
ARCHIVE_BYTES = 710595
YAML_MEMBER = "Nevska-Seven-Refined/witnesses/n304.yaml"
YAML_SHA256 = "a363d461ab07a85d1675fb2aa0680b06151198f007a68254f2e5e80262d1da07"
YAML_BYTES = 153074
PIN_MEMBER = "Nevska-Seven-Refined/certificates/n304.pin"
PIN_SHA256 = "474b508de8d02fdb21a18a547c28c8f71b97a88440f435551c4a457bb672becd"
PIN_BYTES = 46727
FORMAT = "nevska-1443-native-exact-gmp-v1"
EXECUTION_FORMAT = "exact-rational-backend-execution-v1"
WITNESS_PREFIX = "W-nevska-1443-n"
LIMITATIONS = (
    "Issue 1443 Nevska (Jeoffrey Dewever) exact rational side and poses at n = 304, "
    "with exact native GMP replay. Finite feasibility only; no priority, local minimality "
    "or global optimality."
)

NUMBERS: tuple[int, ...] = (304,)
EXACT_SIDE_304 = Fraction(
    17918005472825851901037404909740017218454391992834236051331483,
    10**60,
)
CEILINGS_12: Mapping[int, str] = {
    304: "17.918005472826",
}


def _require(condition: object, message: str) -> None:
    if not condition:
        raise kernel.ReportError(message)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_xz(path: Path) -> Any:
    with path.open("rb") as stream:
        raw = stream.read(kernel.MAX_BYTES + 1)
    if len(raw) > kernel.MAX_BYTES:
        raise kernel.ReportError("compressed evidence exceeds receipt ceiling")
    decoder = lzma.LZMADecompressor(memlimit=kernel.MAX_XZ_MEMORY)
    try:
        data = decoder.decompress(raw, max_length=MAX_RECEIPT_BYTES + 1)
    except lzma.LZMAError as error:
        raise kernel.ReportError("invalid or memory-exceeding XZ evidence") from error
    if len(data) > MAX_RECEIPT_BYTES or not decoder.eof or decoder.unused_data:
        raise kernel.ReportError("oversized, truncated or trailing XZ evidence")
    return json.loads(data, object_pairs_hook=kernel.unique_object)


def _save_xz(path: Path, value: Any) -> None:
    if not path.resolve().is_relative_to(kernel.REPO.resolve()):
        raise kernel.ReportError("retained evidence output must remain inside the repository")
    data = (
        json.dumps(value, separators=(",", ":"), allow_nan=False, sort_keys=True) + "\n"
    ).encode()
    if len(data) > MAX_RECEIPT_BYTES:
        raise kernel.ReportError("uncompressed evidence exceeds receipt ceiling")
    path.parent.mkdir(parents=True, exist_ok=True)
    with atomic_output_file(path) as temporary:
        temporary.write_bytes(lzma.compress(data, preset=6))


def fact_rel(n: int) -> Path:
    _require(type(n) is int and n in CEILINGS_12, f"issue 1443 does not supply n={n}")
    return Path(f"facts/n-{n:03d}.yaml.gz")


def receipt_rel(n: int) -> Path:
    _require(type(n) is int and n in CEILINGS_12, f"issue 1443 does not supply n={n}")
    return Path("receipts/native-exact-gmp.json.xz")


def execution_rel(n: int) -> Path:
    _require(type(n) is int and n in CEILINGS_12, f"issue 1443 does not supply n={n}")
    return Path("receipts/native-exact-gmp-execution.json")


def _check_sources(packet: Path) -> dict[str, Any]:
    manifest = packet / SOURCES_RECORD
    reports.ensure_private(manifest)
    record = json.loads(manifest.read_text(encoding="utf-8"))
    _require(
        record.get("format") == "issue-attachment-sources-v1",
        "wrong sources record format",
    )
    att = record.get("attachment", {})
    _require(
        att.get("name") == ARCHIVE_NAME
        and att.get("url") == ARCHIVE_URL
        and att.get("bytes") == ARCHIVE_BYTES
        and att.get("sha256") == ARCHIVE_SHA256,
        "issue 1443 attachment pin disagrees with expected upstream archive",
    )
    members = {row["path"]: row for row in record.get("members", [])}
    yaml_row = members.get(YAML_MEMBER, {})
    pin_row = members.get(PIN_MEMBER, {})
    _require(
        yaml_row.get("bytes") == YAML_BYTES
        and yaml_row.get("sha256") == YAML_SHA256
        and pin_row.get("bytes") == PIN_BYTES
        and pin_row.get("sha256") == PIN_SHA256,
        "issue 1443 n=304 member digests disagree with pinned upstream archive",
    )
    return record


def derive_from_zip(zip_path: Path, packet: Path = PACKET) -> Path:
    """Derive first-party facts/n-304.yaml.gz from the pinned upstream attachment ZIP."""
    raw_zip = zip_path.read_bytes()
    _require(
        len(raw_zip) == ARCHIVE_BYTES and _sha256(raw_zip) == ARCHIVE_SHA256,
        "attachment ZIP size or SHA-256 differs from pinned issue 1443 archive",
    )
    with zipfile.ZipFile(zip_path) as zf:
        raw_yaml = zf.read(YAML_MEMBER)
        raw_pin = zf.read(PIN_MEMBER)
    _require(
        len(raw_yaml) == YAML_BYTES and _sha256(raw_yaml) == YAML_SHA256,
        "n304.yaml size or SHA-256 differs from pin",
    )
    _require(
        len(raw_pin) == PIN_BYTES and _sha256(raw_pin) == PIN_SHA256,
        "n304.pin size or SHA-256 differs from pin",
    )
    exact = reports.parse_certificate(raw_yaml, 304, "witness-center-basis", {})
    reports.admit(exact, CEILINGS_12[304])
    _require(exact.side == EXACT_SIDE_304, "parsed n=304 side differs from pinned fraction")

    src_doc = load_yaml(raw_yaml.decode("utf-8"))
    src_w = src_doc["witness"]
    fact_body: dict[str, Any] = {
        "id": f"{WITNESS_PREFIX}304",
        "n": 304,
        "side": str(exact.side),
        "square_size": "1",
        "representation": "center-basis",
        "scalar": {"kind": "rational"},
        "coordinates": dict(reports.CORNER_FRAME),
        "squares": src_w["squares"],
        "claim": {
            "coordinate_provenance": "reported",
            "method": "exact-algebraic",
            "limitations": LIMITATIONS,
        },
        "source": {
            "key": SOURCE_KEY,
            "path": (packet / SOURCES_RECORD).relative_to(kernel.REPO).as_posix(),
            "url": f"{ARCHIVE_URL}#{YAML_MEMBER}",
            "retrieved": "2026-12-27",
            "revision": "Nevska-Seven-Refined.zip, issue 1443 attachment 36821104",
            "revision_sha256": YAML_SHA256,
        },
    }
    text = witness_document(fact_body, schema=reports.FACT_SCHEMA)
    # Round-trip parse check
    reparsed = reports.parse_certificate(text.encode("utf-8"), 304, "witness-center-basis", {})
    _require(reparsed == exact, "derived fact differs from parsed upstream witness")

    target = packet / "facts/n-304.yaml"
    stored = retained_data.compressed_path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    stored.unlink(missing_ok=True)
    with atomic_output_file(target) as temporary:
        temporary.write_text(text, encoding="utf-8")
    retained_data.compress(target)
    return stored


def certificate(n: int, packet: Path = PACKET) -> legacy.Certificate:
    """Read the derived compressed fact for n = 304, pinned to acquisition/sources.json."""
    _check_sources(packet)
    rel = fact_rel(n)
    path = packet / rel
    reports.ensure_private(path)
    raw = read_retained_bytes(path, limit=4 * reports.MAX_SOURCE_BYTES)
    exact = reports.parse_certificate(raw, n, "witness-center-basis", {})
    reports.admit(exact, CEILINGS_12[n])
    _require(exact.side == EXACT_SIDE_304, f"n={n}: side differs from pinned exact fraction")
    return exact


def side(n: int, packet: Path = PACKET) -> Fraction:
    """Read only the derived fact's exact side; create no native-job receipt."""
    _require(type(n) is int and n in CEILINGS_12, f"issue 1443 does not supply n={n}")
    rel = fact_rel(n)
    path = packet / rel
    raw = read_retained_bytes(path, limit=4 * reports.MAX_SOURCE_BYTES)
    doc = load_yaml(raw.decode("utf-8"))
    _require(isinstance(doc, dict) and isinstance(doc.get("witness"), dict), f"n={n}: bad fact")
    witness = doc["witness"]
    _require(witness.get("n") == n and len(witness.get("squares", [])) == n, f"n={n}: count")
    parsed = Fraction(str(witness.get("side", "")))
    _require(parsed == EXACT_SIDE_304, f"n={n}: unexpected side")
    return parsed


def jobs(n: int, exact: legacy.Certificate, packet: Path = PACKET) -> Mapping[str, Any]:
    """Require all three native GMP jobs and the explicit backend execution declaration."""
    _require(exact == certificate(n, packet), f"n={n}: writer certificate differs from source")
    exec_path = packet / execution_rel(n)
    rec_path = packet / receipt_rel(n)
    reports.ensure_private(exec_path)
    reports.ensure_private(rec_path)
    execution = json.loads(exec_path.read_text(encoding="utf-8"))
    _require(
        execution.get("format") == EXECUTION_FORMAT
        and execution.get("rational_backend") == "gmp"
        and execution.get("implementation") == "gmpy2"
        and execution.get("version") == "2.3.1"
        and execution.get("complete_standard_jobs") == list(kernel.JOBS)
        and execution.get("status") == "completed-native-replay",
        f"n={n}: missing completed native GMP execution declaration",
    )
    record = _read_xz(rec_path)
    kernel.validate_receipt(
        record,
        {n: exact},
        receipt_format=FORMAT,
        witness_prefix=WITNESS_PREFIX,
        claim_limitations=LIMITATIONS,
    )
    return {row["control"]: row for row in record["cases"]}


def house_source(result: str, packet: Path = PACKET) -> Source:
    """Build the upper_bound_houses.Source for n = 304 using rational_backend='gmp'."""
    from devtools.upper_bound_houses import DERIVED_RETENTION, Origin, Source  # noqa: PLC0415

    def origin(n: int) -> Origin:
        rel = fact_rel(n)
        return Origin(
            key=SOURCE_KEY,
            path=packet / rel,
            url=f"{ARCHIVE_URL}#{YAML_MEMBER}",
            revision="Nevska-Seven-Refined.zip, issue 1443 attachment 36821104",
            retrieved="2026-12-27",
            author="Jeoffrey Dewever (Nevska)",
            licence_status="CC-BY-4.0",
            raw_asset_retained=False,
            retention_policy=DERIVED_RETENTION,
        )

    def inputs(numbers: Sequence[int]) -> tuple[Path, ...]:
        paths: list[Path] = [packet / SOURCES_RECORD]
        for n in sorted(numbers):
            paths.extend(
                packet / relative
                for relative in (fact_rel(n), receipt_rel(n), execution_rel(n))
            )
        return tuple(paths)

    return Source(
        result=result,
        key=SOURCE_KEY,
        packet=packet,
        certificate=lambda n: certificate(n, packet),
        jobs=lambda n, exact: jobs(n, exact, packet),
        origin=origin,
        inputs=inputs,
        witness_prefix=WITNESS_PREFIX,
        claim_limitations=LIMITATIONS,
        stored=lambda n: packet / fact_rel(n),
        receipt=lambda n: packet / receipt_rel(n),
        rational_backend="gmp",
    )


def assemble(
    n: int,
    paths: Sequence[Path],
    receipt_out: Path,
    execution_out: Path,
    packet: Path = PACKET,
) -> None:
    """Assemble three one-job GMP outputs into the retained XZ receipt and execution record."""
    exact = certificate(n, packet)
    _require(len(paths) == len(kernel.JOBS), "exactly three one-job outputs are required")
    records = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    rows = []
    for record, control in zip(records, kernel.JOBS, strict=True):
        _require(
            record.get("format") == EXECUTION_FORMAT
            and record.get("rational_backend") == "gmp"
            and record.get("implementation") == "gmpy2"
            and record.get("version") == "2.3.1",
            "one-job output lacks its explicit exact backend",
        )
        row = record["native"]
        kernel.validate_job(
            row,
            exact,
            control,
            witness_prefix=WITNESS_PREFIX,
            claim_limitations=LIMITATIONS,
        )
        rows.append(row)
    receipt = {"format": FORMAT, "routes": list(kernel.ROUTES), "cases": rows}
    kernel.validate_receipt(
        receipt,
        {n: exact},
        receipt_format=FORMAT,
        witness_prefix=WITNESS_PREFIX,
        claim_limitations=LIMITATIONS,
    )
    _save_xz(receipt_out, receipt)
    execution = {
        "format": EXECUTION_FORMAT,
        "rational_backend": "gmp",
        "implementation": "gmpy2",
        "version": "2.3.1",
        "complete_standard_jobs": list(kernel.JOBS),
        "status": "completed-native-replay",
        "program": "devtools.nevska_1443_source",
        "n": n,
        "note": (
            "Three actual outputs of the explicitly selected exact GMP scalar backend; "
            "ordinary Fraction APIs remain unchanged."
        ),
    }
    execution_out.write_text(json.dumps(execution, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=304, choices=NUMBERS)
    parser.add_argument("--packet", type=Path, default=PACKET)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--derive", type=Path, metavar="ZIP_PATH")
    mode.add_argument("--control", choices=kernel.JOBS)
    mode.add_argument("--assemble", nargs=3, type=Path, metavar="JOB_JSON")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--execution-out", type=Path)
    args = parser.parse_args()
    if args.derive is not None:
        stored = derive_from_zip(args.derive, args.packet)
        print(f"derived {stored}", flush=True)
        return 0
    if args.check:
        exact = certificate(args.n, args.packet)
        found = jobs(args.n, exact, args.packet)
        print(f"n={args.n}: OK ({len(found)} GMP jobs admitted)", flush=True)
        return 0
    if args.assemble:
        if args.out is None or args.execution_out is None:
            parser.error("--assemble requires --out and --execution-out")
        assemble(args.n, args.assemble, args.out, args.execution_out, args.packet)
        return 0
    if args.out is None:
        parser.error("--control requires --out")
    exact = certificate(args.n, args.packet)
    row = kernel.run_case(
        exact,
        args.control,
        witness_prefix=WITNESS_PREFIX,
        claim_limitations=LIMITATIONS,
        rational_backend="gmp",
    )
    kernel.validate_job(
        row,
        exact,
        args.control,
        witness_prefix=WITNESS_PREFIX,
        claim_limitations=LIMITATIONS,
    )
    output = {
        "format": EXECUTION_FORMAT,
        "rational_backend": "gmp",
        "implementation": "gmpy2",
        "version": gmp_version(),
        "native": row,
    }
    args.out.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(
        f"n={args.n} {args.control}: complete exact GMP job, {row['wall_seconds']:.3f} seconds",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
