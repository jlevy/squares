"""Read issue 1063's original rational enclosures and their explicitly selected GMP native jobs.

The acquisition record is the upstream member manifest (`acquisition.json`). Receipt
membership is held to all original rational coordinates and all three standard controls.
This module creates no receipt by loading a source, and a missing or experimental receipt
is refused.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import lzma
from collections.abc import Mapping, Sequence
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, Any

from gmpy2 import version as gmp_version
from strif import atomic_output_file

from devtools import evand_arrangement_reports as kernel
from devtools import evand_exact_certificates as legacy
from devtools import upper_bound_reports as reports
from devtools.retained_data import gunzip_bytes

MAX_RECEIPT_BYTES = 12 * 1024 * 1024

if TYPE_CHECKING:
    from devtools.upper_bound_houses import Source

PACKET = reports.WEB / "de-winter-1060-1063-2026-11-21"
SOURCE_KEY = "[de Winter rational enclosures 1063 2026-11-21]"
ACQUISITION = Path("acquisition.json")
ARCHIVE_NAME = "rational-enclosures.zip"
ARCHIVE_URL = "https://github.com/user-attachments/files/35205234/rational-enclosures.zip"
FORMAT = "de-winter-1063-native-exact-gmp-v1"
EXECUTION_FORMAT = "exact-rational-backend-execution-v1"
WITNESS_PREFIX = "W-de-winter-1063-n"
LIMITATIONS = (
    "Original issue 1063 rational side and poses, with exact native GMP replay. "
    "Finite feasibility only; no priority, local minimality or global optimality."
)

NUMBERS: tuple[int, ...] = (105, 127, 130, 156, 180, 182, 260, 270, 272, 299, 304, 307, 308)
CEILINGS_12: Mapping[int, str] = {
    105: "10.789303783743",
    127: "11.800793726615",
    130: "11.902430645983",
    156: "12.977053087495",
    180: "13.915618502788",
    182: "13.970916436215",
    260: "16.633520939840",
    270: "16.927314216352",
    272: "16.965501175831",
    299: "17.793636991744",
    304: "17.920944093341",
    307: "17.979230960384",
    308: "17.997149121271",
}
ORIGIN_AUTHORS: Mapping[int, str] = {
    105: "Joost de Winter (enclosure) after Ryan Xu, Francisco Couzo, PingYou Ltd, Mishapolk",
    127: "Joost de Winter",
    130: "Joost de Winter (enclosure) after Francisco Couzo, Mishapolk",
    156: "Joost de Winter (enclosure) after Doğa Özden, Mishapolk",
    180: "Joost de Winter (enclosure) after Doğa Özden, Mishapolk",
    182: "Joost de Winter (enclosure) after Evan Daniel",
    260: "Joost de Winter (enclosure) after Evan Daniel, Mishapolk",
    270: "Joost de Winter",
    272: "Joost de Winter (enclosure) after Mishapolk",
    299: "Joost de Winter",
    304: "Joost de Winter (enclosure) after Evan Daniel",
    307: "Joost de Winter (enclosure) after ntumlnoob, Francisco Couzo, Doğa Özden, Mishapolk",
    308: "Joost de Winter (enclosure) after Evan Daniel",
}


def _require(condition: object, message: str) -> None:
    if not condition:
        raise kernel.ReportError(message)


def _read_xz(path: Path) -> Any:
    """Bounded XZ stream reader accommodating n=270's high-precision three-job receipt."""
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


def original_rel(n: int) -> Path:
    _require(type(n) is int and n in CEILINGS_12, f"issue 1063 does not supply n={n}")
    return Path(f"supplements/{n}/candidate.json.gz")


def receipt_rel(n: int) -> Path:
    _require(type(n) is int and n in CEILINGS_12, f"issue 1063 does not supply n={n}")
    return Path(f"supplements/{n}/native-exact-gmp.json.xz")


def execution_rel(n: int) -> Path:
    _require(type(n) is int and n in CEILINGS_12, f"issue 1063 does not supply n={n}")
    return Path(f"supplements/{n}/native-exact-gmp-execution.json")


def certificate(n: int, packet: Path = PACKET) -> legacy.Certificate:
    """Read one original compressed member, bounded and pinned at the upstream boundary."""
    rel = original_rel(n)
    manifest = packet / ACQUISITION
    path = packet / rel
    reports.ensure_private(manifest)
    reports.ensure_private(path)
    acquisition = json.loads(manifest.read_text(encoding="utf-8"))
    attachment = acquisition.get("attachments", {}).get(ARCHIVE_NAME, {})
    _require(attachment.get("url") == ARCHIVE_URL, "wrong source archive")
    members = [
        row
        for row in acquisition.get("facts", [])
        if row.get("archive") == ARCHIVE_NAME
        and row.get("archive_member") == f"{n}/candidate.json.gz"
    ]
    _require(len(members) == 1, f"n={n}: original source member is not unique")
    member = members[0]
    with path.open("rb") as stream:
        raw = stream.read(reports.MAX_SOURCE_BYTES + 1)
    _require(
        len(raw) <= reports.MAX_SOURCE_BYTES
        and len(raw) == member["source_stored_bytes"]
        and member["retained"] == rel.as_posix()
        and hashlib.sha256(raw).hexdigest() == member["source_stored_sha256"],
        f"n={n}: source member differs from its original acquisition manifest",
    )
    decoded = gunzip_bytes(raw, limit=reports.MAX_SOURCE_BYTES, name=rel.as_posix())
    exact = reports.parse_certificate(decoded, n, "rational-supplement-json", {})
    reports.admit(exact, CEILINGS_12[n])
    return exact


def side(n: int, packet: Path = PACKET) -> Fraction:
    """Read only one original certificate's exact side; create no native-job receipt."""
    rel = original_rel(n)
    path = packet / rel
    raw = reports.read_retained_bytes(path, limit=reports.MAX_SOURCE_BYTES)
    value = json.loads(raw.decode("utf-8"))
    _require(isinstance(value, dict), f"n={n}: source JSON must be an object")
    squares = value.get("squares")
    _require(isinstance(squares, list) and len(squares) == n, f"n={n}: square count differs")
    parsed = Fraction(str(value.get("side", "")))
    _require(parsed > 0, f"n={n}: source side must be positive")
    return parsed


def jobs(n: int, exact: legacy.Certificate, packet: Path = PACKET) -> Mapping[str, Any]:
    """Require all real native jobs and the explicit backend execution declaration."""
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
    """The result ID is allocated by the registering lane, not by this source reader."""
    from devtools.upper_bound_houses import Origin, Source  # noqa: PLC0415

    def origin(n: int) -> Origin:
        rel = original_rel(n)
        return Origin(
            key=SOURCE_KEY,
            path=packet / rel,
            url=f"{ARCHIVE_URL}#{n}/candidate.json.gz",
            revision="rational-enclosures.zip, issue 1063 attachment 35205234",
            retrieved="2026-11-21",
            author=ORIGIN_AUTHORS[n],
            licence_status="no-licence-published",
            raw_asset_retained=True,
            retention_policy=(
                "Original gzip member retained byte-for-byte; acquisition manifest pins "
                "the upstream archive and member."
            ),
        )

    def inputs(numbers: Sequence[int]) -> tuple[Path, ...]:
        paths: list[Path] = [packet / ACQUISITION]
        for n in sorted(numbers):
            paths.extend(
                packet / relative
                for relative in (original_rel(n), receipt_rel(n), execution_rel(n))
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
        stored=lambda n: packet / original_rel(n),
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
    """Assemble only actual one-job outputs, with complete source/control membership."""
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
        "program": "devtools.de_winter_1063_source",
        "n": n,
        "note": (
            "Three actual outputs of the explicitly selected exact scalar backend; "
            "ordinary Fraction APIs remain unchanged."
        ),
    }
    execution_out.write_text(json.dumps(execution, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, required=True, choices=NUMBERS)
    parser.add_argument("--packet", type=Path, default=PACKET)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", choices=kernel.JOBS)
    mode.add_argument("--assemble", nargs=3, type=Path, metavar="JOB_JSON")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execution-out", type=Path)
    args = parser.parse_args()
    if args.assemble:
        if args.execution_out is None:
            parser.error("--assemble requires --execution-out")
        assemble(args.n, args.assemble, args.out, args.execution_out, args.packet)
        return 0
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
