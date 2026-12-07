"""Read issue 1038's attachment without inventing repository-commit custody.

Only n228 is admitted. The retained mathematical file is bound to its attachment member;
its exact geometry is rebuilt by the maintained Witness/v2 reader and compared with the
retained fact. The independently frozen review decides the original data separately.
This adapter checks premises and does not itself decide geometric feasibility.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from devtools import algebraic_witness_reports as fields
from devtools import evand_arrangement_reports as kernel
from devtools import exact_sides, retained_data
from devtools import upper_bound_reports as reports
from sqpack.field import FieldElement
from sqpack.witness import validate_witness_document, witness_envelope
from sqpack.yamlio import load_yaml

PACKET_NAME = "de-winter-1038-followup-2026-11-20"
SOURCE_KEY = "[de Winter n228 algebraic certificate 2026-11-20]"
SOURCE = Path("source/n228_algebraic.json.gz")
CUSTODY = Path("acquisition/source.json")
FACT = Path("facts/alg-n-228.yaml")
SOURCE_SHA256 = "e32f6c3804e7bf61967a84e0b6ce520303e9b7c820b2431c342777bce7c8e1c9"
ARCHIVE_SHA256 = "5e0c62d9ad52b1afd78929e55e2fabf8d21f37fbe5f6e6c5a105f013ab970bd2"
COMMENT = "https://github.com/jlevy/squares/issues/1038#issuecomment-7046716722"
ARCHIVE_URL = (
    "https://github.com/user-attachments/files/35176109/squaremath_n228_exact_algebraic.zip"
)
MEMBER = "n228_algebraic.json"
MEMBER_BYTES = 78341
ARCHIVE_BYTES = 232825
INVENTORY = Path("acquisition/inventory.json")
WITNESS_ID = "W-228-algebraic-refinement"
# Retained field facts preserve WITNESS_ID; no count is appended to this prefix.
WITNESS_PREFIX = WITNESS_ID
LIMITATIONS = (
    "Finite feasibility of 228 unit squares at the exact degree-seven side 15+t. "
    "Public compilation credited to jazivxt, starting exact certificate to Doğa Özden, "
    "and refinement and algebraic reconstruction to Joost de Winter with Codex. "
    "The original finder remains unresolved. No optimality, stationarity or "
    "historical-priority claim."
)


def packet_path() -> Path:
    return reports.packet_path(PACKET_NAME)


def accepts(packet: Path) -> bool:
    return packet.name == PACKET_NAME


def require_count(n: int) -> None:
    if type(n) is not int or n != 228:
        raise fields.ReportError(f"the issue 1038 attachment states only n=228, not {n}")


def declaration(*, read_on: str, read_at_main: str) -> fields.Declaration:
    return {
        "format": fields.DECLARATION_FORMAT,
        "issue": COMMENT,
        "author": "jazivxt; Doğa Özden; refinement by Joost de Winter with Codex",
        "source_key": SOURCE_KEY,
        "receipt_format": "n228-later-1038-algebraic-native-v1",
        "witness_prefix": WITNESS_PREFIX,
        "claim_limitations": LIMITATIONS,
        "read_on": read_on,
        "read_at_main": read_at_main,
        "witnesses": [
            {
                "n": 228,
                "path": SOURCE.as_posix(),
                "form": "witness-v2-json-gzip",
                "fact": FACT.as_posix(),
                "degree": 7,
                # This is the attachment publication time, not a fabricated Git commit.
                "first_committed": "2026-11-20T17:53:48Z",
            }
        ],
        "replayed": [228],
        "pending": [],
    }


def checked_source(packet: Path) -> bytes:
    """Bind the decoded member to its original downloaded ZIP and comment snapshot."""
    if not accepts(packet):
        raise fields.ReportError("not the n228 attachment packet")
    for path in (CUSTODY, INVENTORY, SOURCE):
        reports.ensure_private(packet / path)
    record = json.loads(
        (packet / CUSTODY).read_text(encoding="utf-8"), object_pairs_hook=kernel.unique_object
    )
    inventory = json.loads(
        (packet / INVENTORY).read_text(encoding="utf-8"), object_pairs_hook=kernel.unique_object
    )
    expected = {
        "attachment_url": ARCHIVE_URL,
        "expected_sha256": ARCHIVE_SHA256,
        "requested_bytes": ARCHIVE_BYTES,
        "retrieved_at_utc": "2026-11-22T20:41:04Z",
    }
    comment = record.get("comment", {})
    if (
        any(record.get(key) != value for key, value in expected.items())
        or comment.get("html_url") != COMMENT
        or comment.get("created_at") != "2026-11-20T17:53:48Z"
        or comment.get("user") != "JoostdeWinter"
        or inventory.get("zip") != {"bytes": ARCHIVE_BYTES, "sha256": ARCHIVE_SHA256}
    ):
        raise fields.ReportError("n228 attachment custody identity differs")
    members = [row for row in inventory.get("members", []) if row.get("name") == MEMBER]
    if (
        len(members) != 1
        or members[0].get("bytes") != MEMBER_BYTES
        or members[0].get("sha256") != SOURCE_SHA256
    ):
        raise fields.ReportError("n228 mathematical member inventory differs")
    # The gzip wrapper is repository storage; the digest belongs to the original JSON.
    raw = (packet / SOURCE).read_bytes()
    member = retained_data.gunzip_bytes(raw, limit=MEMBER_BYTES, name=MEMBER)
    if len(member) != MEMBER_BYTES or hashlib.sha256(member).hexdigest() != SOURCE_SHA256:
        raise fields.ReportError("n228 mathematical attachment member differs")
    return raw


def build_witness(packet: Path) -> dict[str, Any]:
    raw = checked_source(packet)
    row = declaration(read_on="2026-11-22", read_at_main="context-only")["witnesses"][0]
    geometry = fields.witness_json_gzip_geometry(raw, row)
    original = json.loads(
        retained_data.gunzip_bytes(raw, limit=MEMBER_BYTES, name=MEMBER),
        object_pairs_hook=kernel.unique_object,
    )["witness"]
    if original["id"] != WITNESS_ID or any(geometry[key] != original[key] for key in geometry):
        raise fields.ReportError("n228 reader changed the original ID or exact geometry")
    return {
        "id": WITNESS_ID,
        "n": 228,
        "side": geometry["side"],
        "square_size": "1",
        "representation": geometry["representation"],
        "scalar": geometry["scalar"],
        "coordinates": dict(reports.CORNER_FRAME),
        "squares": geometry["squares"],
        "claim": {
            "coordinate_provenance": "reported",
            "method": "exact-algebraic",
            "limitations": LIMITATIONS,
        },
        "source": {
            "key": SOURCE_KEY,
            "path": f"packing/resources/web/{PACKET_NAME}/{SOURCE.as_posix()}",
            "url": f"{ARCHIVE_URL}#{MEMBER}",
            "retrieved": "2026-11-22",
            "revision": f"attachment-sha256:{ARCHIVE_SHA256}",
            "revision_sha256": SOURCE_SHA256,
        },
    }


def read_witness(packet: Path, n: int) -> dict[str, Any]:
    """Refuse a changed or detached derived fact before any house uses it."""
    require_count(n)
    actual = fields.load_declaration(packet)
    expected_declaration = declaration(
        read_on=actual["read_on"], read_at_main=actual["read_at_main"]
    )
    if actual != expected_declaration:
        raise fields.ReportError(
            "n228 algebraic declaration changes the accepted source or scope"
        )
    expected = build_witness(packet)
    path = retained_data.compressed_path(packet / FACT)
    reports.ensure_private(path)
    reports.ensure_private(packet / FACT)
    document = load_yaml(retained_data.read_retained_bytes(packet / FACT).decode("utf-8"))
    if not isinstance(document, dict) or document != witness_envelope(
        expected, schema=fields.FACT_SCHEMA
    ):
        raise fields.ReportError("n228 derived fact does not rebuild from the original source")
    witness = validate_witness_document(
        witness_envelope(document["witness"], schema=fields.WITNESS_SCHEMA.name),
        path=fields.WITNESS_SCHEMA,
    )
    return copy.deepcopy(witness)


def read_facts(packet: Path, numbers: set[int] | None = None) -> dict[int, dict[str, Any]]:
    if numbers is not None and numbers - {228}:
        raise fields.ReportError("n228 attachment reader received an undeclared count")
    return {228: read_witness(packet, 228)} if numbers is None or 228 in numbers else {}


def exact_side(n: int) -> exact_sides.Side:
    require_count(n)
    value = fields.side_of(read_witness(packet_path(), n))
    if not isinstance(value, FieldElement):
        raise fields.ReportError("n228 side must be an algebraic field element")
    return exact_sides.of_field_element(value)


def inputs(packet: Path) -> tuple[Path, ...]:
    paths = (
        packet / fields.DECLARATION,
        packet / CUSTODY,
        packet / INVENTORY,
        packet / SOURCE,
        packet / "receipts/native-algebraic.json",
        retained_data.compressed_path(packet / FACT),
        fields.receipt_path(packet, 228),
    )
    registration = packet / "acquisition/registration.json"
    return (*paths, registration) if registration.is_file() else paths


def registered_result() -> str | None:
    """The coordinator-assigned result; absent until the registration is installed."""
    path = packet_path() / "acquisition/registration.json"
    if not path.is_file():
        return None
    reports.ensure_private(path)
    record = json.loads(path.read_text(encoding="utf-8"))
    result = record.get("result")
    if type(result) is not str or re.fullmatch(r"T-[0-9]{3,}", result) is None:
        raise fields.ReportError("n228 registration has no assigned T identifier")
    if record.get("n") != 228 or record.get("source_key") != SOURCE_KEY:
        raise fields.ReportError("n228 registration identifies a different source")
    return result
