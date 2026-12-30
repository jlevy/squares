"""The case houses adopted on 11 October 2026 from the upper-bound reports of 8 to 11 October.

`devtools.select_houses` derives, count by count, the smallest confirmed and reviewed exact
side the register holds; `devtools.adopt_houses` moves each case record to it. This module
is the drawing's half of that adoption: the known-best witness of each adopted count,
`packing/witnesses/known-best/n-NNN.yaml`, the geometry the atlas draws, rebuilt from the
retained certificate and the complete native jobs that decided it, as the Gupta, Ry-Xu and
Daniel arrangement adoptions rebuild theirs (`gupta_house_links`, `ryxu_house_links`,
`evand_arrangement_houses`).

**Custody.** Each house is bound to private, ordinary repository files and to nothing
else: the packet's declaration and acquisition record, the one retained certificate or
derived fact of its count, bound to the digest the packet pins for its upstream file, and
the receipt that holds the count's three native jobs, a positive and its duplicate-square
and outside-container controls, each held to the certificate by
`evand_arrangement_reports.validate_job`. `private_input_paths` names exactly those files;
the negative controls copy them into every private worker (`COPY_SEPARATELY`), so a house
check that runs there reads its own inputs, never a link back into the primary checkout.
Every house's packet is read through its declaration (`packet_source`): the adoption of
17 October 2026 moved the last counts of `T-128` and `T-130`, whose packets carried
readers of their own, to `T-174`. Issue 678's packet (`T-223`) carries no import
declaration: its replay module reads it, and `couzo_678_source` reads its two counts of
the case corpus through that module, the certificate bound to its pinned digest and the
kernel's three jobs kept in the packet's own receipt (`couzo_678_replay house-jobs`). The
adoption of 22 October 2026 moved both of its counts, and the last counts of `T-196` and
`T-199`, to `T-225`, so none of the three is a source here now; `couzo_678_source` stays
for a pass that houses issue 678 again, and a test of the house adoption holds it to the
packet at both counts.

**Algebraic houses.** A house whose side is algebraic is built from the packet's derived
number-field fact (`devtools.algebraic_witness_reports`) and the receipt of its three jobs
on `sqpack`'s exact route over the witness's field, a positive and the same two controls,
and its witness states that field and an `exact-number-field-sat` certificate, as n = 51's
does (`ryxu_house_links`). A source's `fields` are the counts it houses so: PR #574's
algebraic certificates at 70, 153 and 207 (T-174), whose facts and receipts that packet
already kept, and issue 639's exact forms (T-193), which `algebraic_witness_reports
derive-forms` writes as facts from the forms the packet retains. A count whose form the
packet pins only, as 267's, has no fact and is no house here.

**No geometry runs in a check.** `check_houses` admits the inputs and compares the
retained witness with the one they rebuild; `build_witness`, which writes a house, also
decides it again with `sqpack`'s exact verifier and holds the result to the retained
native one.

Usage, from ``packing/`` with the project interpreter::

    python -m devtools.upper_bound_houses check [--n N ...]
    python -m devtools.upper_bound_houses inputs
    python -m devtools.upper_bound_houses sizes [--n N ...]

**Sizes.** `sizes` measures the witnesses an adoption would write, before it writes them:
each staged count's (`select_houses.PENDING_ADOPTION`) house rebuilt as this module
builds one, in bytes in a checkout and as Git stores the blob, beside the witness it
replaces, with the set's totals and its largest. That is OR-18's unit, the sum of the
blobs a clone downloads (`devtools.git_storage.stored_size`, which the added-blob guard
shares), by which the house rule decides whether a house's witnesses go into Git or a
hosted data release (packing/campaign/result-import.md, "The House Rule"; review C9 of
#660).
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path, PurePosixPath
from typing import Any, Literal, NamedTuple, cast

from devtools import algebraic_witness_reports as fields
from devtools import couzo_678_replay as couzo_678
from devtools import evand_arrangement_reports as kernel
from devtools import exact_sides, n179_algebraic_report, n228_algebraic_report, retained_data
from devtools import geiserx_1037_algebraic_report as geiserx_1037
from devtools import squish_second_update_house_links as house
from devtools import upper_bound_reports as reports
from devtools.git_storage import stored_size
from devtools.retained_data import read_retained_bytes
from sqpack.witness import witness_document
from sqpack.yamlio import safe_load

legacy = reports.legacy
ROOT = reports.ROOT
REPO = reports.REPO
WITNESSES = ROOT / "witnesses/known-best"
ADOPTED_ON = "2026-10-11"
NO_LICENCE = "no-licence-published"
#: The status a packet's licence statement gives its retained certificate: MIT, CC BY 4.0
#: (the reuse terms Doğa Özden's lab and Kaelan Yim gave for the houses at 204, 260 and
#: 299, which every packet states first), or none published. Until 5 November 2026 every
#: statement but MIT read as none (F8 of the senior review of #911).
LICENCE_STATUSES = (
    ("MIT", "MIT"),
    ("CC BY 4.0", "CC-BY-4.0"),
    ("CC BY-SA 4.0", "CC-BY-SA-4.0"),
)


def licence_status(statement: str) -> str:
    """The status of a packet's licence statement, read from how the statement begins."""
    return next(
        (status for prefix, status in LICENCE_STATUSES if statement.startswith(prefix)),
        NO_LICENCE,
    )


class HouseError(kernel.ReportError):
    """A house, or an input it is rebuilt from, differs from what the record adopted."""


def _require(condition: object, message: str) -> None:
    if not condition:
        raise HouseError(message)


#: How the atlas's source index describes what a retained certificate keeps of upstream.
RAW_RETENTION = (
    "Complete source certificate retained losslessly and bound to the SHA-256 its packet "
    "pins upstream; no upstream program or prose is copied."
)
DERIVED_RETENTION = (
    "Exact certificate retained as a derived fact, bound to the SHA-256 its packet pins "
    "upstream; no upstream byte is copied."
)


@dataclass(frozen=True)
class Origin:
    """Where one count's certificate came from, as its witness's ``source`` states it.

    `author`, `licence_status`, `raw_asset_retained` and `retention_policy` are what the
    atlas's source index records of it (`build_known_best_atlas._source_index`); a raw
    asset is one whose retained file, or the container entry the url names, is the
    upstream file's exact bytes.
    """

    key: str
    path: Path
    url: str
    revision: str
    retrieved: str
    author: str
    licence_status: str
    raw_asset_retained: bool
    retention_policy: str


@dataclass(frozen=True)
class Source:
    """One adopted result's packet: how a count's certificate and jobs are read."""

    result: str
    key: str
    packet: Path
    certificate: Callable[[int], legacy.Certificate]
    jobs: Callable[[int, legacy.Certificate], Mapping[str, Any]]
    origin: Callable[[int], Origin]
    inputs: Callable[[Sequence[int]], tuple[Path, ...]]
    witness_prefix: str
    claim_limitations: str
    #: The one retained file a count's certificate is read from, and the receipt of its
    #: three jobs, which the custody check mutates (`_mutants`).
    stored: Callable[[int], Path]
    receipt: Callable[[int], Path]
    #: The counts whose house is the packet's algebraic witness, read from its derived
    #: number-field fact and the receipt of its jobs over the field (`_field_house`).
    fields: frozenset[int] = frozenset()
    #: Explicit arithmetic execution for a rational source; ordinary sources keep Fraction.
    rational_backend: Literal["fraction", "gmp"] = "fraction"


# --------------------------------------------------------------------- generic packets


@cache
def _declaration(packet: Path) -> reports.Declaration:
    return reports.load_declaration(packet)


@cache
def _record(packet: Path) -> Mapping[str, Any]:
    path = packet / reports.acquire_source.RECORD
    reports.ensure_private(path)
    record = json.loads(path.read_text(encoding="utf-8"))
    _require(len(record["sources"]) == 1, f"{packet.name}: one acquisition source")
    return cast("Mapping[str, Any]", record)


@cache
def _manifest(packet: Path) -> Mapping[str, str]:
    """The packet's pinned digest of every upstream file in its scope, by upstream path."""
    source = _record(packet)["sources"][0]
    path = REPO / source["subtree_manifest"]
    reports.ensure_private(path)
    digests = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        digest, _, name = line.partition("  ")
        digests[name.removeprefix("./")] = digest
    return digests


def _row(packet: Path, n: int) -> reports.CertificateRow:
    rows = [row for row in _declaration(packet)["certificates"] if row["n"] == n]
    _require(len(rows) == 1, f"n={n}: {packet.name} declares no certificate at this count")
    return rows[0]


def _stored(packet: Path, n: int) -> Path:
    """The one retained file the count's certificate is read from."""
    row = _row(packet, n)
    if "fact" in row:
        return retained_data.compressed_path(packet / row["fact"])
    source = REPO / _record(packet)["sources"][0]["archived_path"]
    plain = source / row["path"]
    return plain if plain.is_file() else retained_data.compressed_path(plain)


def _packet_certificate(packet: Path, n: int) -> legacy.Certificate:
    """The count's certificate, bound to its pinned upstream digest, through its adapter."""
    declaration, row = _declaration(packet), _row(packet, n)
    if "fact" in row:
        certificate = reports.read_fact(packet, declaration, row)
    else:
        stored = _stored(packet, n)
        reports.ensure_private(stored)
        digest = _manifest(packet).get(row["path"])
        raw = stored.read_bytes() if stored.name == PurePosixPath(row["path"]).name else b""
        decoded = read_retained_bytes(stored, limit=reports.MAX_SOURCE_BYTES)
        pinned = hashlib.sha256(raw or decoded).hexdigest()
        _require(
            digest == pinned, f"n={n}: retained certificate differs from its pinned digest"
        )
        certificate = reports.parse_certificate(
            decoded,
            n,
            row["format"],
            reports.row_options(row),
        )
    reports.admit(certificate, row["offered"])
    return certificate


def _receipt(packet: Path, n: int) -> Path:
    shard = packet / reports.shard(n)
    return shard if shard.is_file() else packet / reports.RECEIPT


@cache
def receipt_cases(path: Path, receipt_format: str) -> tuple[Mapping[str, Any], ...]:
    reports.ensure_private(path)
    record = kernel.read_xz(path)
    _require(
        type(record) is dict
        and set(record) == {"format", "routes", "cases"}
        and record["format"] == receipt_format
        and record["routes"] == list(kernel.ROUTES)
        and type(record["cases"]) is list,
        f"{path.name}: incomplete receipt envelope",
    )
    return tuple(cast("list[Mapping[str, Any]]", record["cases"]))


def _validated_jobs(
    rows: Sequence[Mapping[str, Any]],
    certificate: legacy.Certificate,
    *,
    witness_prefix: str,
    claim_limitations: str,
) -> dict[str, Any]:
    """The count's three native jobs, each held to the certificate it decided."""
    found = {str(row.get("control")): row for row in rows if row.get("n") == certificate.n}
    _require(
        set(found) == set(kernel.JOBS)
        and sum(row.get("n") == certificate.n for row in rows) == len(kernel.JOBS),
        f"n={certificate.n}: the receipt does not hold exactly the count's three jobs",
    )
    for control in kernel.JOBS:
        kernel.validate_job(
            found[control],
            certificate,
            control,
            witness_prefix=witness_prefix,
            claim_limitations=claim_limitations,
        )
    return found


def _packet_jobs(packet: Path, n: int, certificate: legacy.Certificate) -> Mapping[str, Any]:
    declaration = _declaration(packet)
    return _validated_jobs(
        receipt_cases(_receipt(packet, n), declaration["receipt_format"]),
        certificate,
        witness_prefix=declaration["witness_prefix"],
        claim_limitations=declaration["claim_limitations"],
    )


def _packet_origin(packet: Path, n: int) -> Origin:
    record = _record(packet)
    source = record["sources"][0]
    raw = "fact" not in _row(packet, n)
    return Origin(
        key=_declaration(packet)["source_key"],
        path=_stored(packet, n),
        url=f"{source['source_url']}/blob/{source['source_commit']}/{_row(packet, n)['path']}",
        revision=source["source_commit"],
        retrieved=str(record["retrieved_at_utc"])[:10],
        author=_declaration(packet)["author"],
        licence_status=licence_status(str(source["license"])),
        raw_asset_retained=raw,
        retention_policy=RAW_RETENTION if raw else DERIVED_RETENTION,
    )


def _packet_inputs(packet: Path, numbers: Sequence[int]) -> tuple[Path, ...]:
    paths = [packet / reports.DECLARATION, packet / reports.acquire_source.RECORD]
    if any("fact" not in _row(packet, n) for n in numbers):
        paths.append(REPO / _record(packet)["sources"][0]["subtree_manifest"])
    paths.extend(_stored(packet, n) for n in numbers)
    paths.extend(dict.fromkeys(_receipt(packet, n) for n in numbers))
    return tuple(paths)


def _keyed(source: Source, key: str) -> Source:
    """A packet's source under a key of its own, its witnesses' origins keyed alike: a
    release whose certificate at one count is credited under a key of that count's, as
    issue 914's 175 and 260 are (F13 of the 5 November review)."""
    return replace(source, key=key, origin=lambda n: replace(source.origin(n), key=key))


def packet_source(result: str, name: str, field_counts: Sequence[int] = ()) -> Source:
    """A packet's rational certificates, and at `field_counts` its algebraic witnesses."""
    packet = reports.packet_path(name)
    declaration = _declaration(packet)
    algebraic = frozenset(field_counts)

    def inputs(numbers: Sequence[int]) -> tuple[Path, ...]:
        rational = [n for n in numbers if n not in algebraic]
        found = list(_packet_inputs(packet, rational)) if rational else []
        found.extend(_field_inputs(packet, [n for n in numbers if n in algebraic]))
        return tuple(dict.fromkeys(found))

    return Source(
        result=result,
        key=declaration["source_key"],
        packet=packet,
        certificate=lambda n: _packet_certificate(packet, n),
        jobs=lambda n, certificate: _packet_jobs(packet, n, certificate),
        origin=lambda n: (
            _field_origin(packet, n) if n in algebraic else _packet_origin(packet, n)
        ),
        inputs=inputs,
        witness_prefix=declaration["witness_prefix"],
        claim_limitations=declaration["claim_limitations"],
        stored=lambda n: _field_stored(packet, n) if n in algebraic else _stored(packet, n),
        receipt=lambda n: (
            fields.receipt_path(packet, n) if n in algebraic else _receipt(packet, n)
        ),
        fields=algebraic,
    )


def _no_rational(packet: Path) -> Callable[..., Any]:
    def refuse(n: int, *_args: object) -> Any:
        raise HouseError(f"n={n}: {packet.name} states no rational certificate")

    return refuse


def field_source(result: str, name: str, field_counts: Sequence[int]) -> Source:
    """A packet whose houses are all algebraic witnesses, as issue 639's exact forms are."""
    packet = reports.packet_path(name)
    declaration = _fields(packet)
    algebraic = frozenset(field_counts)
    return Source(
        result=result,
        key=declaration["source_key"],
        packet=packet,
        certificate=_no_rational(packet),
        jobs=_no_rational(packet),
        origin=lambda n: _field_origin(packet, n),
        inputs=lambda numbers: _field_inputs(packet, numbers),
        witness_prefix=declaration["witness_prefix"],
        claim_limitations=declaration["claim_limitations"],
        stored=lambda n: _field_stored(packet, n),
        receipt=lambda n: fields.receipt_path(packet, n),
        fields=algebraic,
    )


# ------------------------------------------------------------------- algebraic houses


@cache
def _fields(packet: Path) -> fields.Declaration:
    return fields.load_declaration(packet)


def _field_row(packet: Path, n: int) -> fields.Witness:
    declaration = _fields(packet)
    rows = [row for row in declaration["witnesses"] if row["n"] == n]
    _require(
        len(rows) == 1 and n in declaration["replayed"],
        f"n={n}: {packet.name} declares no replayed algebraic witness at this count",
    )
    return rows[0]


def _field_stored(packet: Path, n: int) -> Path:
    """The derived number-field fact the count's house is read from."""
    return retained_data.compressed_path(packet / _field_row(packet, n)["fact"])


@cache
def _field_fact(packet: Path, n: int) -> Mapping[str, Any]:
    """The count's derived number-field fact, admitted as `algebraic_witness_reports` admits
    one: a valid witness of the declared field that rebuilds itself."""
    return fields.read_fact(packet, _fields(packet), _field_row(packet, n))


def field_witness(packet: Path, n: int) -> dict[str, Any]:
    """A copy of the count's admitted number-field fact."""
    return copy.deepcopy(dict(_field_fact(packet, n)))


def _field_jobs(packet: Path, n: int, witness: Mapping[str, Any]) -> dict[str, Any]:
    """The count's three jobs over the field, each held to the witness it decided."""
    declaration = _fields(packet)
    path = fields.receipt_path(packet, n)
    reports.ensure_private(path)
    record = cast("dict[str, Any]", kernel.read_xz(path))
    cases: Any = record.get("cases") if type(record) is dict else None
    _require(
        type(record) is dict
        and record.get("format") == declaration["receipt_format"]
        and record.get("routes") == [fields.ROUTE]
        and type(cases) is list
        and len(cases) == len(fields.JOBS),
        f"n={n}: {path.name} is not this packet's receipt of three jobs over the field",
    )
    side = fields.side_of(dict(witness))
    found = {}
    for row, control in zip(cases, fields.JOBS, strict=True):
        try:
            fields.validate_job(row, dict(witness), control, side=side)
        except fields.ReportError as error:
            raise HouseError(str(error)) from error
        found[control] = row
    return found


def _field_origin(packet: Path, n: int) -> Origin:
    if geiserx_1037.accepts(packet):
        witness = geiserx_1037.read_witness(packet, n)
        metadata = witness["source"]
        return Origin(
            key=geiserx_1037.SOURCE_KEY,
            path=packet / geiserx_1037.source_path(n),
            url=metadata["url"],
            revision=metadata["revision"],
            retrieved=metadata["retrieved"],
            author=_fields(packet)["author"],
            licence_status=NO_LICENCE,
            raw_asset_retained=True,
            retention_policy=(
                "The original mathematical attachment member is retained losslessly "
                "beside the derived field fact and checked against its pinned digest."
            ),
        )
    if n179_algebraic_report.accepts(packet):
        witness = n179_algebraic_report.read_witness(packet, n)
        metadata = witness["source"]
        return Origin(
            key=n179_algebraic_report.SOURCE_KEY,
            path=_field_stored(packet, n),
            url=metadata["url"],
            revision=metadata["revision"],
            retrieved=metadata["retrieved"],
            author="Doğa Özden; algebraic certificate by Joost de Winter",
            licence_status=NO_LICENCE,
            raw_asset_retained=False,
            retention_policy=DERIVED_RETENTION,
        )
    if n228_algebraic_report.accepts(packet):
        witness = n228_algebraic_report.read_witness(packet, n)
        metadata = witness["source"]
        return Origin(
            key=n228_algebraic_report.SOURCE_KEY,
            path=_field_stored(packet, n),
            url=metadata["url"],
            revision=metadata["revision"],
            retrieved=metadata["retrieved"],
            author="jazivxt; Doğa Özden; refinement by Joost de Winter with Codex",
            licence_status=NO_LICENCE,
            raw_asset_retained=False,
            retention_policy=DERIVED_RETENTION,
        )
    record = _record(packet)
    source = record["sources"][0]
    declaration = _fields(packet)
    url, _digest = fields.source_url(packet, _field_row(packet, n))
    return Origin(
        key=declaration["source_key"],
        path=_field_stored(packet, n),
        url=url,
        revision=source["source_commit"],
        retrieved=str(record["retrieved_at_utc"])[:10],
        author=declaration["author"],
        licence_status=licence_status(str(source["license"])),
        raw_asset_retained=False,
        retention_policy=DERIVED_RETENTION,
    )


def _field_inputs(packet: Path, numbers: Sequence[int]) -> tuple[Path, ...]:
    """The files a check of the counts' algebraic houses reads: the declaration and the
    acquisition record, the manifest a retained form's digest is read from, each fact
    and each receipt."""
    if not numbers:
        return ()
    if geiserx_1037.accepts(packet):
        return geiserx_1037.inputs(packet, tuple(numbers))
    if n179_algebraic_report.accepts(packet):
        for n in numbers:
            n179_algebraic_report.require_count(n)
        return n179_algebraic_report.inputs(packet)
    if n228_algebraic_report.accepts(packet):
        for n in numbers:
            n228_algebraic_report.require_count(n)
        return n228_algebraic_report.inputs(packet)
    paths = [packet / fields.DECLARATION, packet / reports.acquire_source.RECORD]
    if any("form" in _field_row(packet, n) for n in numbers):
        paths.append(REPO / _record(packet)["sources"][0]["subtree_manifest"])
    paths.extend(_field_stored(packet, n) for n in numbers)
    paths.extend(fields.receipt_path(packet, n) for n in numbers)
    return tuple(paths)


def _field_house(n: int, source: Source) -> dict[str, Any]:
    """The algebraic house at `n`: the packet's number-field fact as a known-best witness,
    with the native result of its positive job over the field."""
    witness = field_witness(source.packet, n)
    positive = _field_jobs(source.packet, n, witness)["positive"]
    identifier = f"W-known-best-n{n:03d}"
    witness["id"] = identifier
    witness["claim"]["coordinate_provenance"] = "verified"
    origin = source.origin(n)
    witness["source"] = {
        "key": origin.key,
        "path": origin.path.relative_to(ROOT).as_posix(),
        "url": origin.url,
        "revision": origin.revision,
        "retrieved": origin.retrieved,
    }
    native = copy.deepcopy(positive[fields.ROUTE])
    native["id"] = identifier
    witness["certificate"] = {
        "kind": "exact-number-field-sat",
        "replay": f"uv run --frozen packing-witness verify witnesses/known-best/n-{n:03d}.yaml",
        "result": native,
    }
    return witness


def _couzo_678_path(n: int) -> Path:
    _require(n in couzo_678.HOUSE_COUNTS, f"n={n}: issue 678 houses only 204 and 260")
    return couzo_678.SOURCE / couzo_678.house_path(n)


def _couzo_678_origin(n: int) -> Origin:
    path = couzo_678.PACKET / reports.acquire_source.RECORD
    reports.ensure_private(path)
    record = json.loads(path.read_text(encoding="utf-8"))
    stored = _couzo_678_path(n)
    return Origin(
        key=couzo_678.SOURCE_KEY,
        path=stored,
        url=(
            f"{couzo_678.SOURCE_URL}/blob/{couzo_678.PIN}/"
            f"{stored.relative_to(couzo_678.SOURCE).as_posix()}"
        ),
        revision=couzo_678.PIN,
        retrieved=str(record["retrieved_at_utc"])[:10],
        author="Francisco Couzo",
        licence_status=NO_LICENCE,
        raw_asset_retained=True,
        retention_policy=RAW_RETENTION,
    )


def _couzo_678_jobs(n: int, certificate: legacy.Certificate) -> Mapping[str, Any]:
    _require(n == certificate.n, f"n={n}: the certificate is another count's")
    return _validated_jobs(
        receipt_cases(couzo_678.HOUSE_JOBS, couzo_678.HOUSE_FORMAT),
        certificate,
        witness_prefix=couzo_678.WITNESS_PREFIX,
        claim_limitations=couzo_678.CLAIM_LIMITATIONS,
    )


def couzo_678_source() -> Source:
    """Issue 678's certificates at 204 and 260 (T-223), read through its replay module.

    The packet carries no import declaration. Each certificate is read once its bytes
    equal the digest the packet's manifest pins (`couzo_678_replay.house_certificate`),
    and its jobs from the packet's own receipt of the kernel's three jobs.
    """
    return Source(
        result="T-223",
        key=couzo_678.SOURCE_KEY,
        packet=couzo_678.PACKET,
        certificate=couzo_678.house_certificate,
        jobs=_couzo_678_jobs,
        origin=_couzo_678_origin,
        inputs=lambda numbers: (
            couzo_678.PACKET / reports.acquire_source.RECORD,
            couzo_678.MANIFEST,
            *(_couzo_678_path(n) for n in numbers),
            couzo_678.HOUSE_JOBS,
        ),
        witness_prefix=couzo_678.WITNESS_PREFIX,
        claim_limitations=couzo_678.CLAIM_LIMITATIONS,
        stored=_couzo_678_path,
        receipt=lambda _n: couzo_678.HOUSE_JOBS,
    )


def geiserx_1040_source(result: str) -> Source:
    """Issue 1040's attachment-backed rational certificate, before result assignment.

    The original JSON gzip and corner witness are bound to their acquisition member
    digests. Only the informational decimal's key is changed in memory for the maintained
    JSON reader; both original encodings must state the same 259 squares and exact side.
    Native jobs supply feasibility, so custody checks run no geometric decision.
    """
    packet = reports.packet_path("geiserx-n259-1040-2026-11-19")
    acquisition = packet / "acquisition/sources.json"
    receipt = packet / "receipts/exact-certification.json.xz"
    member_root = "upper/n259"
    key = "[GeiserX issue 1040 2026-11-19]"
    attachment_url = "https://github.com/user-attachments/files/35066502/packing-259.zip"
    witness_prefix = "W-geiserx-1040-n"
    claim_limitations = "Finite rational feasibility at the submitted side."

    def require_count(n: int) -> None:
        _require(type(n) is int and n == 259, f"n={n}: issue 1040 houses only 259")

    def path(n: int, name: str) -> Path:
        require_count(n)
        return packet / "source" / member_root / name

    def receipt_path(n: int) -> Path:
        require_count(n)
        return receipt

    def record() -> Mapping[str, Any]:
        reports.ensure_private(acquisition)
        value = json.loads(acquisition.read_text(encoding="utf-8"))
        message = f"{packet.name}: not issue 1040's attachment acquisition record"
        _require(type(value) is dict, message)
        document = cast("dict[str, Any]", value)
        members = document.get("members")
        attachment = document.get("attachment")
        _require(
            document.get("format") == "issue-attachment-sources-v1"
            and document.get("issue") == "https://github.com/jlevy/squares/issues/1040"
            and isinstance(members, list)
            and all(type(row) is dict for row in members)
            and isinstance(attachment, dict)
            and attachment.get("url") == attachment_url
            and type(document.get("retrieved_utc")) is str,
            message,
        )
        return document

    def member(n: int, name: str) -> bytes:
        stored = path(n, name)
        reports.ensure_private(stored)
        rows = [
            row for row in record()["members"] if row.get("path") == f"{member_root}/{name}"
        ]
        _require(len(rows) == 1, f"n={n}: attachment member {name} is not unique")
        row = rows[0]
        with stored.open("rb") as stream:
            raw = stream.read(reports.MAX_SOURCE_BYTES + 1)
        _require(
            len(raw) <= reports.MAX_SOURCE_BYTES
            and row.get("retained_at") == stored.relative_to(packet).as_posix()
            and type(row.get("bytes")) is int
            and len(raw) == row["bytes"]
            and hashlib.sha256(raw).hexdigest() == row.get("sha256"),
            f"n={n}: attachment member {name} differs from its pinned bytes",
        )
        return raw

    def certificate(n: int) -> legacy.Certificate:
        raw = retained_data.gunzip_bytes(
            member(n, "packing.json.gz"),
            limit=reports.MAX_SOURCE_BYTES,
            name="issue 1040 packing.json.gz",
        )
        value = json.loads(raw, object_pairs_hook=kernel.unique_object)
        _require(
            type(value) is dict
            and "side_decimal" in value
            and "side_decimal_info_only" not in value,
            f"n={n}: not issue 1040's original JSON encoding",
        )
        value["side_decimal_info_only"] = value.pop("side_decimal")
        exact = reports.parse_certificate(json.dumps(value).encode("utf-8"), n, "ono-json")
        reports.admit(exact, "16.590016439230")
        member(n, "witness.yaml")
        corners, corner_side = legacy.independent.parse(path(n, "witness.yaml"))
        _require(
            len(corners) == n
            and exact.side == corner_side
            and [frozenset(square) for square in legacy.corner_squares(exact)]
            == [frozenset(square) for square in corners],
            f"n={n}: original attachment encodings differ in exact geometry",
        )
        return exact

    def jobs(n: int, exact: legacy.Certificate) -> Mapping[str, Any]:
        require_count(n)
        _require(n == exact.n, f"n={n}: the certificate is another count's")
        return _validated_jobs(
            receipt_cases(receipt, "issue-1040-exact-replay-v1"),
            exact,
            witness_prefix=witness_prefix,
            claim_limitations=claim_limitations,
        )

    def origin(n: int) -> Origin:
        return Origin(
            key=key,
            path=path(n, "packing.json.gz"),
            url=f"{attachment_url}#{member_root}/packing.json.gz",
            revision="GitHub issue attachment 35066502",
            retrieved=str(record()["retrieved_utc"])[:10],
            author="Sergio Fernández Rubio (GeiserX), refined and certified by Joost de Winter",
            licence_status=NO_LICENCE,
            raw_asset_retained=True,
            retention_policy=RAW_RETENTION,
        )

    def inputs(numbers: Sequence[int]) -> tuple[Path, ...]:
        for n in numbers:
            require_count(n)
        return acquisition, path(259, "packing.json.gz"), path(259, "witness.yaml"), receipt

    return Source(
        result=result,
        key=key,
        packet=packet,
        certificate=certificate,
        jobs=jobs,
        origin=origin,
        inputs=inputs,
        witness_prefix=witness_prefix,
        claim_limitations=claim_limitations,
        stored=lambda n: path(n, "packing.json.gz"),
        receipt=receipt_path,
    )


def geiserx_1037_rational_source(result: str) -> Source:
    """Issue 1037's five remaining attachment-backed rational certificates.

    Covers 204, 210, 264, 295, and 297. Each retained ``source/rational/n{n}.cert.gz``
    is bound to its pinned uncompressed digest in ``acquisition/sources.json``. Native
    jobs from ``receipts/native-rational.json.xz`` supply feasibility on both maintained
    exact routes.
    """
    packet = reports.packet_path(geiserx_1037.PACKET_NAME)
    acquisition = packet / "acquisition/sources.json"
    receipt = packet / "receipts/native-rational.json.xz"
    key = geiserx_1037.SOURCE_KEY
    counts = frozenset({204, 210, 264, 295, 297})
    witness_prefix = "W-geiserx-1037-n"
    claim_limitations = "Finite rational feasibility at the submitted side."

    def require_count(n: int) -> None:
        _require(
            type(n) is int and n in counts,
            f"n={n}: issue 1037 rational source covers only {sorted(counts)}",
        )

    def path(n: int) -> Path:
        require_count(n)
        return packet / f"source/rational/n{n}.cert.gz"

    def receipt_path(n: int) -> Path:
        require_count(n)
        return receipt

    def record() -> Mapping[str, Any]:
        reports.ensure_private(acquisition)
        value = json.loads(acquisition.read_text(encoding="utf-8"))
        message = f"{packet.name}: not issue 1037's attachment acquisition record"
        _require(type(value) is dict, message)
        document = cast("dict[str, Any]", value)
        members = document.get("members")
        attachment = document.get("attachment")
        _require(
            document.get("format") == "issue-attachment-sources-v1"
            and document.get("issue") == geiserx_1037.ISSUE
            and isinstance(members, list)
            and all(type(row) is dict for row in members)
            and isinstance(attachment, dict)
            and attachment.get("url") == geiserx_1037.ARCHIVE_URL
            and attachment.get("sha256") == geiserx_1037.ARCHIVE_SHA256
            and type(document.get("retrieved_utc")) is str,
            message,
        )
        return document

    def certificate(n: int) -> legacy.Certificate:
        stored = path(n)
        reports.ensure_private(stored)
        member_path = f"GeiserX_exact/rational/n{n}.cert"
        rows = [row for row in record()["members"] if row.get("path") == member_path]
        _require(len(rows) == 1, f"n={n}: attachment member {member_path} is not unique")
        row = rows[0]
        with stored.open("rb") as stream:
            compressed = stream.read(reports.MAX_SOURCE_BYTES + 1)
        _require(
            len(compressed) <= reports.MAX_SOURCE_BYTES
            and row.get("retained_at") == stored.relative_to(packet).as_posix()
            and row.get("storage") == "deterministic-gzip"
            and len(compressed) == row.get("stored_bytes")
            and hashlib.sha256(compressed).hexdigest() == row.get("stored_sha256"),
            f"n={n}: stored gzip differs from pinned bytes",
        )
        raw = retained_data.gunzip_bytes(
            compressed,
            limit=reports.MAX_SOURCE_BYTES,
            name=f"issue 1037 n{n}.cert.gz",
        )
        _require(
            len(raw) == row.get("bytes")
            and hashlib.sha256(raw).hexdigest() == row.get("sha256"),
            f"n={n}: decompressed certificate differs from pinned digest",
        )
        return reports.parse_certificate(raw, n, "evand-cert")

    def jobs(n: int, exact: legacy.Certificate) -> Mapping[str, Any]:
        require_count(n)
        _require(n == exact.n, f"n={n}: the certificate is another count's")
        return _validated_jobs(
            receipt_cases(receipt, "geiserx-1037-native-rational-v1"),
            exact,
            witness_prefix=witness_prefix,
            claim_limitations=claim_limitations,
        )

    def origin(n: int) -> Origin:
        return Origin(
            key=key,
            path=path(n),
            url=f"{geiserx_1037.ARCHIVE_URL}#GeiserX_exact/rational/n{n}.cert",
            revision=f"attachment-sha256:{geiserx_1037.ARCHIVE_SHA256}",
            retrieved=str(record()["retrieved_utc"])[:10],
            author="Sergio Fernández Rubio (GeiserX); rational certificates by Joost de Winter",
            licence_status=NO_LICENCE,
            raw_asset_retained=True,
            retention_policy=RAW_RETENTION,
        )

    def inputs(numbers: Sequence[int]) -> tuple[Path, ...]:
        for n in numbers:
            require_count(n)
        return (acquisition, *(path(n) for n in numbers), receipt)

    return Source(
        result=result,
        key=key,
        packet=packet,
        certificate=certificate,
        jobs=jobs,
        origin=origin,
        inputs=inputs,
        witness_prefix=witness_prefix,
        claim_limitations=claim_limitations,
        stored=path,
        receipt=receipt_path,
    )


def de_winter_997_followup_source(result: str) -> Source:
    """Read issue 997's original n90 attachment through its reversible encoding.

    The acquisition record binds the exact gzip bytes. Renaming ``side`` to ``s_exact``
    and moving the other metadata into ``provenance`` gives the maintained reader's
    encoding without changing any scalar or square order. Native jobs provide the
    geometric decision; this custody reader runs no verification geometry.
    """
    packet = reports.packet_path("de-winter-997-followup-2026-11-21")
    acquisition = packet / "acquisition/sources.json"
    receipt = packet / "receipts/exact-certification.json.xz"
    key = "[de Winter issue 997 follow-up 2026-11-21]"
    attachment_url = "https://github.com/user-attachments/files/35205206/n90-rational.zip"
    comment = "https://github.com/jlevy/squares/issues/997#issuecomment-7058975230"
    witness_prefix = "W-de-winter-997-followup-n"
    claim_limitations = (
        "Finite rational feasibility of issue 997 follow-up at the submitted side."
    )

    def require_count(n: int) -> None:
        _require(type(n) is int and n == 90, f"n={n}: issue 997 follow-up houses only 90")

    def path(n: int) -> Path:
        require_count(n)
        return packet / "source/90/candidate.json.gz"

    def receipt_path(n: int) -> Path:
        require_count(n)
        return receipt

    def record() -> Mapping[str, Any]:
        reports.ensure_private(acquisition)
        value = json.loads(acquisition.read_text(encoding="utf-8"))
        _require(
            type(value) is dict
            and value.get("format") == "issue-attachment-sources-v1"
            and value.get("issue") == "https://github.com/jlevy/squares/issues/997"
            and value.get("comment") == comment
            and type(members := value.get("members")) is list
            and all(type(row) is dict for row in members)
            and type(attachment := value.get("attachment")) is dict
            and attachment.get("url") == attachment_url
            and type(value.get("retrieved_utc")) is str,
            f"{packet.name}: not issue 997 follow-up's attachment acquisition record",
        )
        return value

    def member(n: int) -> bytes:
        stored = path(n)
        reports.ensure_private(stored)
        rows = [row for row in record()["members"] if row.get("path") == "90/candidate.json.gz"]
        _require(len(rows) == 1, f"n={n}: attachment candidate member is not unique")
        row = rows[0]
        with stored.open("rb") as stream:
            raw = stream.read(reports.MAX_SOURCE_BYTES + 1)
        _require(
            len(raw) <= reports.MAX_SOURCE_BYTES
            and row.get("retained_at") == stored.relative_to(packet).as_posix()
            and type(row.get("bytes")) is int
            and len(raw) == row["bytes"]
            and hashlib.sha256(raw).hexdigest() == row.get("sha256"),
            f"n={n}: attachment candidate differs from its pinned bytes",
        )
        return raw

    def certificate(n: int) -> legacy.Certificate:
        raw = retained_data.gunzip_bytes(
            member(n), limit=reports.MAX_SOURCE_BYTES, name="issue 997 candidate.json.gz"
        )
        original = json.loads(raw, object_pairs_hook=kernel.unique_object)
        _require(
            type(original) is dict
            and type(original.get("n")) is int
            and original["n"] == n
            and {"side", "squares"} <= original.keys(),
            f"n={n}: not issue 997 follow-up's original JSON encoding",
        )
        metadata = {
            name: value
            for name, value in original.items()
            if name not in {"n", "side", "squares"}
        }
        readable = {
            "n": original["n"],
            "s_exact": original["side"],
            "squares": original["squares"],
            "provenance": metadata,
        }
        exact = reports.parse_certificate(
            json.dumps(readable).encode("utf-8"), n, "pingyou-json"
        )
        reports.admit(exact, "9.994038766583")
        return exact

    def jobs(n: int, exact: legacy.Certificate) -> Mapping[str, Any]:
        require_count(n)
        _require(n == exact.n, f"n={n}: the certificate is another count's")
        return _validated_jobs(
            receipt_cases(receipt, "issue-997-followup-exact-replay-v1"),
            exact,
            witness_prefix=witness_prefix,
            claim_limitations=claim_limitations,
        )

    def origin(n: int) -> Origin:
        return Origin(
            key=key,
            path=path(n),
            url=f"{attachment_url}#90/candidate.json.gz",
            revision="GitHub issue attachment 35205206",
            retrieved=str(record()["retrieved_utc"])[:10],
            author="jazivxt, improved and refined by Joost de Winter",
            licence_status=NO_LICENCE,
            raw_asset_retained=True,
            retention_policy=RAW_RETENTION,
        )

    def inputs(numbers: Sequence[int]) -> tuple[Path, ...]:
        for n in numbers:
            require_count(n)
        return acquisition, path(90), receipt

    return Source(
        result=result,
        key=key,
        packet=packet,
        certificate=certificate,
        jobs=jobs,
        origin=origin,
        inputs=inputs,
        witness_prefix=witness_prefix,
        claim_limitations=claim_limitations,
        stored=path,
        receipt=receipt_path,
    )


def project_candidate_source(result: str, key: str) -> Source:
    """Build a house from a registered project certificate and its native jobs."""
    from devtools import register_candidates  # noqa: PLC0415 -- candidate custody uses readers

    batch = register_candidates.BATCHES[reports.PROJECT_CANDIDATE_BATCHES[key]]

    def stored(n: int) -> Path:
        return register_candidates.certificate_path(batch, n)

    def receipt(n: int) -> Path:
        return register_candidates.receipt_path(batch, n)

    def jobs(n: int, exact: legacy.Certificate) -> Mapping[str, Any]:
        record = register_candidates.check_receipt(batch, n, exact=exact)
        return {str(row["control"]): row for row in record["cases"]}

    def origin(n: int) -> Origin:
        path = stored(n)
        return Origin(
            key=key,
            path=path,
            url=f"https://github.com/jlevy/squares/blob/main/{path.relative_to(REPO).as_posix()}",
            revision=batch.name,
            retrieved=batch.date,
            author=batch.author,
            licence_status="CC-BY-4.0",
            raw_asset_retained=True,
            retention_policy="Complete project-generated certificate retained losslessly.",
        )

    def inputs(numbers: Sequence[int]) -> tuple[Path, ...]:
        return tuple(
            path
            for n in numbers
            for path in (
                stored(n),
                receipt(n),
                register_candidates.report_path(batch.candidate(n)),
            )
        )

    return Source(
        result=result,
        key=key,
        packet=batch.package,
        certificate=lambda n: register_candidates.read_certificate(batch, n),
        jobs=jobs,
        origin=origin,
        inputs=inputs,
        witness_prefix=batch.witness_prefix,
        claim_limitations=batch.claim_limitations,
        stored=stored,
        receipt=receipt,
        rational_backend=batch.rational_backend,
    )


#: The counts each result houses by its algebraic witness, whose side is irrational: PR
#: #574's three algebraic certificates the house rule adopts (T-174), and the exact forms of
#: issue 639 whose facts its packet derives (T-193). Issue 639's other staged counts wait:
#: eight for the correction of T-193's regularization items (think-8ido), and 267, whose
#: form the packet pins only (select_houses.PENDING_ADOPTION).
FIELD_COUNTS: dict[str, tuple[int, ...]] = {
    "T-174": (70, 153, 207),
    "T-193": (102, 123, 258, 259, 295, 302),
}


def _sources() -> dict[str, Source]:
    from devtools import (  # noqa: PLC0415 -- source factory uses Source
        de_winter_1063_source,
        nevska_1443_source,
    )

    sources = [
        # 127 (T-341's only house) moved to T-430 on 19 December 2026.
        project_candidate_source("T-342", reports.PROJECT_N305_KEY),
        # The project's regularization of T-532's packing at 72 (think-vaoh), registered on
        # 27 December 2026 and adopted on 28 December 2026.
        project_candidate_source("T-533", reports.PROJECT_N72_KEY),
        # 232 (T-340's only house) moved to T-431 on 19 December 2026.
        de_winter_1063_source.house_source("T-369"),
        packet_source("T-134", "couzo-exact-certificates-2026-10-09"),
        packet_source("T-139", "evand-trio126-2026-10-09"),
        # The pass of 18 November 2026 (think-i38n) moved 292, T-146's only house, to Mykhailo
        # Polkovskyi's T-323, so T-146 is no source here now.
        packet_source("T-174", "pingyou-pr574-certificates-2026-10-13", FIELD_COUNTS["T-174"]),
        packet_source("T-182", "couzo-certificates-2026-10-13"),
        packet_source("T-186", "mishapolk-kkt-refinements-2026-10-14"),
        packet_source("T-187", "evand-n146-2026-10-14"),
        # 211 (T-188's only house) moved to T-435 on 19 December 2026.
        field_source("T-193", "evand-exact-cur-2026-10-16", FIELD_COUNTS["T-193"]),
        packet_source("T-195", "pingyou-pr622-certificate-2026-10-15"),
        # 155 (T-197's only house) moved to T-404 on 15 December 2026.
        packet_source("T-218", "evand-n236-2026-10-16"),
        # The pass of 7 December 2026 (think-kfx0) moved 271, T-219's only house, to T-352,
        # so T-219 is no source here now.
        packet_source("T-220", "evand-n183-subgrid-2026-10-19"),
        # The pass of 7 December 2026 (think-kfx0) moved 308, T-221's only house, to T-354,
        # so T-221 is no source here now.
        packet_source("T-222", "evand-n154-sweep-2026-10-20"),
        # The adoption of 9 November 2026 (think-he66) moved 270, T-224's only count, to
        # T-283, so T-224 is no source here now.
        packet_source("T-225", "evand-regularized-2026-10-20"),
        # The pass of 7 December 2026 (think-3iqa) moved 105, T-229's only house, to T-369.
        # The adoption of 31 October 2026 moved 204, T-231's only count, to T-257, so T-231
        # is no source here now, as T-230 and T-239 left before it.
        # The adoption of 24 October 2026 moved 303, T-230's only count, to T-239, and the
        # adoption of 25 October moved it on to T-240, so neither T-230 nor T-239 is a
        # source here now, as T-196 and T-199 left on 22 October.
        # The adoption of 25 October 2026 moved 304 from T-186 to T-242, Evan Daniel's exact
        # descent of the packing T-241 certifies; T-186 keeps its other houses. The adoption
        # of 5 November 2026 moved 303 from T-240 and 268 and 304 from T-242 to Evan Daniel's
        # certificates of issue 914 (T-272, T-270, T-273), so neither is a source here now.
        # The adoption of 25 October 2026 moved 182 from T-174 to T-243, Evan Daniel's
        # packing of issue 806 from an L-cut of Francisco Couzo's 211; T-174 keeps its
        # other houses.
        # The pass of 7 December 2026 (think-3iqa) moved 182, T-243's only house, to T-369.
        # The adoption of 31 October 2026 moved 232 and 307 to T-256, Francisco Couzo's
        # certificates of issue 844; 172, 204, 260 and 293 to T-257, Evan Daniel's of issue
        # 845; 299 to T-258, his update to issue 824; and 130 to T-259, Mykhailo
        # Polkovskyi's re-solve of Couzo's packing of issue 843.
        # The adoption of 9 November 2026 (think-he66) moved 172, T-257's last house, to
        # T-282, so T-257 is no source here now.
        # The pass of 7 December 2026 (think-3iqa) moved 130, T-259's only house, to T-369.
        # The adoption of 4 November 2026 moved 299 to T-263 and 204 to T-264, Doğa Özden's
        # further arrangements of issues 893 and 894 of Evan Daniel's T-258 and T-257
        # packings. 299 was T-258's only count, so T-258 is no source here now, as T-231
        # left on 31 October; T-257 still houses 172, 260 and 293.
        # The adoption of 5 November 2026 (think-o7ly) moved 260 to T-265, Kaelan Yim's
        # further arrangement of issue 895 of Evan Daniel's T-257 packing. The adoption of
        # issue 914 (think-lrj4) then moved 175, 204, 268, 293, 303 and 304 on 5 November
        # 2026 and 260 on 6 November 2026 to Evan Daniel's new packings, T-267 to T-273, so
        # T-264 and T-265 are no source here now; T-257 still houses 172, and T-186 its
        # other counts. Its 175 and 260 are under keys of their own, whose credits are those
        # counts' (F13 of the 5 November review), read from the same packet.
        _keyed(
            packet_source("T-267", "evand-issue914-2026-11-05"),
            "[Daniel issue 914 n175 2026-11-05]",
        ),
        # The pass of 16 November 2026 (think-0y9m) moved 204, T-268's only house, to JoeGun's
        # T-306, so T-268 is no source here now.
        # The pass of 18 November 2026 (think-i38n) moved 260, T-269's only house, to Mykhailo
        # Polkovskyi's further arrangement of it (T-318), so T-269 is no source here now.
        packet_source("T-271", "evand-issue914-2026-11-05"),
        # The pass of 7 December 2026 (think-3iqa) moved 304, T-273's only house, to T-369.
        # The adoption of 9 November 2026 (think-463r) moved 232 and 307 from T-256, 268 from
        # T-270, 299 from T-263 and 303 from T-272 to Doğa Özden's further arrangements of
        # issues 927 to 931, T-275 to T-279, one packet each; T-256, T-263, T-270 and T-272
        # keep no house here now.
        # The pass of 16 November 2026 (think-0y9m) moved 232, T-275's only house, to JoeGun's
        # T-307, so T-275 is no source here now.
        # The pass of 18 November 2026 (think-i38n) moved 299 and 307, T-277's and T-279's only
        # houses, to Mykhailo Polkovskyi's re-solves of them (T-325, T-326), so T-277 and
        # T-279 are no sources here now.
        # The pass of 14 December 2026 (Wave 2B) moved 303, T-278's only house, to Joost
        # de Winter's issue 1223 algebraic inner-packing refinement (T-401), so T-278 is
        # no source here now.
        # The same day's later pass (think-he66) moved 172 from T-257 and 270 from T-224 to
        # Doğa Özden's further arrangements of issues 935 and 936, T-282 and T-283, one packet
        # each; T-257 and T-224 keep no house here now.
        # The pass of 21 November 2026 (think-8yyy) moved 172, T-282's only house, to Joost de
        # Winter's re-solve of it (T-286), so T-282 is no source here now.
        # The pass of 18 November 2026 (think-i38n) moved 270, T-283's only house, to Mykhailo
        # Polkovskyi's re-solve of it (T-321), so T-283 is no source here now.
        # The same day's last pass (think-1goz) moved 199, which no pass had adopted, from
        # T-127 to Doğa Özden's issue 938, T-282's packing with one L step (T-284); the pass of
        # 21 November 2026 (think-8yyy) moved it on to Joost de Winter's re-solve of T-284's
        # core (T-285), so T-284 is no source here now.
        # Lane L81 of 11 November 2026 (think-xq4o) moved 156, 180, 268 and 269 to Doğa Özden's
        # issues 943, 944, 945 and 947 (T-287 to T-290), each a new arrangement relative to the
        # house it replaces, found by transplant search from another count's registry packing.
        # 268 was T-276's only count, so T-276 is no source here now; T-186 and T-174 still
        # house other counts. Lane L120 of 12 November moved 269 on from T-290, its only count,
        # so T-290 is no source here now.
        # The pass of 18 November 2026 (think-i38n) moved 156, 180 and 268, T-287's, T-288's and
        # T-289's only houses, to Mykhailo Polkovskyi's re-solves of the first two (T-315,
        # T-316) and his further arrangement of the third (T-320), so T-287 to T-289 are no
        # sources here now.
        # Lane L100 of the same day (think-f65n) moved 179 from T-174 to Doğa Özden's issue
        # 954 (T-291), a new arrangement relative to T-174's packing, found by a band-design
        # search from the tilted squares of the registry's 70; T-174 still houses other counts.
        # Lane L104 of the same day (think-bcfs) moved 132 from T-174 and 157 from the grid to
        # Joost de Winter's issue 958 (T-292 and T-293), pinwheels he grew from Samanyu-dev's
        # 109 by cut-and-fill steps, each a new arrangement; T-174 still houses other counts.
        packet_source("T-292", "de-winter-s132-upper-bound-2026-11-11"),
        packet_source("T-293", "de-winter-s157-upper-bound-2026-11-11"),
        # Lane L107 (think-89i7) moved 179 on to the same author's issue 959 (T-294) on 12
        # November 2026, a further arrangement of T-291's packing. 179 was T-291's only count,
        # so T-291 is no source here now.
        # T-339 replaced T-294 at its only house in the 21 November pass.
        # Lane L110 (think-my76) moved 237 from T-190 to the same author's issue 960 (T-295)
        # on 12 November 2026, a new arrangement relative to T-190's packing, found by a
        # band-design search from two copies of the tilted squares of the registry's 70. 237
        # was T-190's only count, so T-190 is no source here now.
        packet_source("T-295", "ozden-s237-upper-bound-2026-11-11"),
        # Lane L120 of 12 November 2026 (think-s418) moved 269 from T-290 to Doğa Özden's
        # issue 962 (T-296), a new arrangement relative to his own T-290's packing, found by a
        # band-design search from tilted squares of the registry's 207 and 70 and his own 179.
        # 269 was T-290's only count, so T-290 is no source here now. Lane L132 (think-n73d)
        # moved 269 on to the same author's issue 967 (T-297) in the pass of 13 November 2026,
        # a new arrangement relative to T-296's packing, from his lab's column-band designer.
        # 269 was T-296's only count, so T-296 is no source here now.
        packet_source("T-297", "ozden-s269-upper-bound-2026-11-12"),
        # Lane L154 of 14 November 2026 (think-g2ax) moved 297 from T-174 to Joost de Winter's
        # issue 977 (T-299); the pass of 7 December 2026 (think-36ui) moved 297 to T-370, so
        # T-299 is no source here now.
        # Lane L160 of 14 November 2026 (think-14i2) moved 228 from T-174 to Doğa Özden's issue
        # 983 (T-300), a new arrangement relative to T-174's packing from his lab's column-band
        # proposal designer; T-174 still houses other counts. Lane L164 (think-17ex) moved 228
        # on to Roberto Ono's issue 984 (T-301) in the pass of 15 November 2026, five band
        # periods cut from Francisco Couzo's n = 404 packing, a new arrangement relative to
        # T-300's packing. 228 was T-300's only count, so T-300 is no source here now. Lane
        # i1038 (think-91fu) moved 228 on to Doğa Özden's issue 1038 (T-334) in the pass of 21
        # November 2026. His exact certificate of the public snapshot jazivxt published
        # lies below T-301 contracted to first contact (Option D, think-b0w5). 228 was
        # T-301's only count, so T-301 is no source here now. The pass of 7 December 2026
        # (think-d4b0) moved 228 on to Joost de Winter's degree-seven algebraic follow-up
        # (T-368), 9.6587e-14 below T-334 contracted to first contact; 228 was T-334's only
        # count, so T-334 is no source here now.
        # The same lane moved 147, first adopted here, from the case record's own house (the
        # Kingbird catalogue's 45-degree packing, verified by T-155's exact ceiling) to his
        # issue 985 (T-302), one band period cut from Evan Daniel's n = 229 packing.
        # The pass of 18 November 2026 (think-i38n) moved 147, T-302's only house, to Mykhailo
        # Polkovskyi's further arrangement of it (T-314), so T-302 is no source here now.
        # Lane L170 (think-i8y9) moved 90, first adopted here, from the 10 x 10 grid to
        # jazivxt's issue 989 (T-303), posted by the account dpre4ai: a window of shifted copies
        # of a crop of Joost de Winter's 157 (T-293), the first packing below the grid at 90.
        # Lane L181 (think-32cl) moved 90 on to Joost de Winter's issue 997 (T-304) in the pass
        # of 16 November 2026, which replaced his issue 996's certificate: T-303's packing as
        # his local search improved it, jazivxt its finder. 90 was T-303's only count, so
        # T-303 is no source here now.
        # The 2026-11-21 follow-up replaces T-304 at its only current house.
        de_winter_997_followup_source("T-338"),
        # Lane L187 (think-0y9m) moved 127 and 305 from T-174, 204 from T-268, 232 from T-275
        # and 264 from T-186 to JoeGun's issue 1001 in the pass of 16 November 2026: Tomáš
        # Kodaj's public Kaggle packings as JoeGun improved them, each a new arrangement
        # relative to the house it replaces, one result a count read from one packet. T-174
        # and T-186 keep their other houses.
        # The pass of 20 November 2026 (think-zqot) moved 127, T-305's only house, to T-330, so
        # T-305 is no source here now. The pass of 7 December 2026 (think-36ui) moved 204,
        # T-306's only house, to T-370, so T-306 is no source here now.
        # T-340 replaced T-307 at its only house.
        # T-343, Özden's refinement of the packing by Kodaj and JoeGun, housed 264 from 23
        # November until 7 December 2026, when T-346 (Kaelan Yim's compaction) and then
        # T-355 (Joost de Winter's issue 1127 Part 2 rational refinement, 2.775e-9 below
        # T-346 and 633.09x T-343's contraction margin) housed 264 from 7 December until
        # 11 December 2026, when T-390 (Joost de Winter's issue 1198 new arrangements at
        # 298 and 264, descending from T-333) replaced T-101 at 298 and T-355 at 264.
        # 264 was T-343's, T-346's and T-355's only count, so none is a source here now.
        packet_source("T-390", "de-winter-1198-n298-n264-2026-12-11"),
        # The pass of 14 December 2026 (Wave 2B) moved 210 from T-370 to T-398 (#1214),
        # 199 from T-285 to T-399 (#1218), 261 from T-351 to T-400 (#1223), and 303 from
        # T-278 to T-401 (#1223). T-285, T-351 and T-278 keep no house here now; T-370
        # retains 204, 295 and 297.
        packet_source("T-398", "de-winter-1214-n210-2026-12-12"),
        packet_source("T-399", "de-winter-1218-n199-2026-12-12"),
        _keyed(
            packet_source("T-400", "de-winter-1223-local-minima-2026-12-12"),
            "[de Winter issue 1223 n261 upper bound 2026-12-12]",
        ),
        _keyed(
            packet_source("T-401", "de-winter-1223-local-minima-2026-12-12"),
            "[de Winter issue 1223 n303 upper bound 2026-12-12]",
        ),
        # The pass of 15 December 2026 (Wave 3) moved 155, 206, 271, 292, 306 and 308 to
        # Evan Daniel's six new arrangements of issue 1243 (T-404 to T-409). On 19 December
        # 2026 (Wave 2A), 271, 306 and 308 moved to T-432, T-433 and T-434, leaving T-404,
        # T-405 and T-407 here.
        *(
            packet_source(f"T-{number}", "evand-issue1243-2026-12-13")
            for number in (404, 405, 407)
        ),
        # The pass of 19 December 2026 (Wave 2A) moved 127, 232, 271, 306 and 308 to Joost
        # de Winter's five active certificates of issue 1277 (T-430 to T-434; n = 304
        # excluded per author withdrawal and CC BY-SA 4.0) and 211 to his issue 1326
        # asymmetric pinwheel (T-435). T-341, T-188, T-340, T-406, T-408 and T-409 keep no
        # house here now.
        *(
            packet_source(f"T-{number}", "de-winter-1277-five-upper-bounds-2026-12-16")
            for number in (430, 431, 432)
        ),
        *(
            _keyed(
                packet_source(f"T-{number}", "de-winter-1277-five-upper-bounds-2026-12-16"),
                "[de Winter issue 1277 after Daniel 2026-12-16]",
            )
            for number in (433, 434)
        ),
        packet_source("T-435", "de-winter-1326-n211-upper-2026-12-18"),
        # The pass of 23 December 2026 (Wave 5A) moved 110 from T-174 to Joost de Winter's
        # issue 1372 bent-band packing (T-460); T-174 retains its remaining houses.
        packet_source("T-460", "de-winter-1372-n110-upper-2026-12-22"),
        # 72 (T-532's only house, adopted on 27 December 2026) moved to T-533 on 28 December
        # 2026.
        # Wave 6 PR 4 (28 December 2026, think-9g32 / think-764l): Joost de Winter's
        # issue 1449 exact Q(sqrt(2)) packing at 295 (T-574, beating T-370) and
        # Nevska / Jeoffrey Dewever's issue 1443 exact rational packing at 304
        # (T-575, beating T-369, GMP native backend).
        field_source("T-574", "de-winter-1449-n295-upper-2026-12-25", (295,)),
        nevska_1443_source.house_source("T-575"),
        # The pass of 7 December 2026 (think-kfx0) moved 209, 229, 234, 240, 261, 271, 273
        # and 308 to Evan Daniel's eight certificates of issue 1135, T-347 to T-354: seven
        # new arrangements under [Daniel issue 1135 2026-12-05] (refuting 234's conjectured
        # optimum) and at 271 a further arrangement under its own key carrying the
        # Couzo/Chaoweeraprasit start chain (F7 of the 6 December review).
        packet_source("T-347", "evand-issue1135-2026-12-05"),
        packet_source("T-348", "evand-issue1135-2026-12-05"),
        packet_source("T-349", "evand-issue1135-2026-12-05"),
        packet_source("T-350", "evand-issue1135-2026-12-05"),
        # 261 (T-351's only house) moved to T-400 on 14 December 2026.
        # 271 (T-352's only house) moved to T-406 on 15 December 2026.
        packet_source("T-353", "evand-issue1135-2026-12-05"),
        # 308 (T-354's only house) moved to T-409 on 15 December 2026.
        # The pass of 21 November 2026 (think-8yyy) moved 199 and 172 to Joost de Winter's
        # issues 939 and 946 (T-285, T-286), T-284's and T-282's packings re-solved to the
        # exact local optimum of T-282's arrangement, new results under the owner's option D
        # of 17 November 2026 (think-b0w5), one packet each.
        # 199 (T-285's only house) moved to T-399 on 14 December 2026.
        packet_source("T-286", "de-winter-s172-upper-bound-2026-11-10"),
        # The pass of 18 November 2026 (think-i38n) moved thirteen counts to Mykhailo
        # Polkovskyi's issue 1009, one result a count read from one packet: new arrangements at
        # 210 and 272 from T-174, at 262, first adopted here, from the Kingbird catalogue's
        # 16 + sqrt(2)/2, at 292 from T-146 and at 295 from T-193; further arrangements of
        # T-302's packing at 147, T-269's at 260 and T-289's at 268; and re-solves of T-287's,
        # T-288's, T-283's, T-277's and T-279's at 156, 180, 270, 299 and 307, new results
        # under the owner's option D of 17 November 2026 (think-b0w5). T-174 and T-193 keep
        # their other houses.
        # The pass of 20 November 2026 (think-78aj) moved 268, 270 and 299 from T-320, T-321 and
        # T-325 to Joost de Winter's issues 1021, 1022 and 1031 (T-331 to T-333), new
        # arrangements relative to each, so T-320, T-321 and T-325 are no sources here now.
        # The pass of 7 December 2026 moved 210 and 295 from T-317 and T-324 to T-370
        # (think-36ui), and moved 156, 180, 260, 272 and 307 from T-315, T-316, T-318,
        # T-322 and T-326 to T-369 (think-3iqa), and 270 and 299 from T-332 and T-333 to
        # T-369.
        # 292 (T-323's only house) moved to T-407 on 15 December 2026.
        *(
            packet_source(f"T-{number}", "mishapolk-issue1009-2026-11-16")
            for number in (314, 319)
        ),
        packet_source("T-331", "de-winter-s268-upper-bound-2026-11-17"),
        packet_source("T-335", "samanyu-n109-2026-11-07"),
        geiserx_1040_source("T-337"),
        geiserx_1037_rational_source("T-370"),
    ]
    if result := n179_algebraic_report.registered_result():
        sources.append(field_source(result, n179_algebraic_report.PACKET_NAME, (179,)))
    if result := geiserx_1037.registered_result():
        sources.append(field_source(result, geiserx_1037.PACKET_NAME, geiserx_1037.COUNTS))
    if result := n228_algebraic_report.registered_result():
        sources.append(field_source(result, n228_algebraic_report.PACKET_NAME, (228,)))
    found = {source.result: source for source in sources}
    # Two results may read one packet (T-181 and T-182 both read issue 586's), so the
    # sources are keyed by result, not by source key.
    _require(len(found) == len(sources), "one house source per result")
    return found


#: The house this adoption gave each count, by the register result whose certificate it is.
#: `devtools.select_houses` derived it from the register on 11 October 2026; `check`
#: holds every case record named here to it, so an adoption that moves a count again
#: changes or removes its row in the same change, as the second pass of that day did at
#: 146, 153, 155 and 207, the third, for issues 500 and 506, at 270 and 305, the
#: fourth, for issue 528, at 175 and 232, the fifth, for issue 552, at 154, and the
#: pass of 15 October 2026, for issues 573, 575, 583, 586 and 593, at 153, 154, 207,
#: 211, 237, 241, 302 and 304, and, for the next candidates where PR 574's (T-174) were
#: held for the owner (the hold the house rule lifted, `select_houses.LIFTED`), at 105,
#: 129, 146, 156, 176, 204, 261, 271, 272 and 303, and the pass of 16 October 2026, for
#: the 16 October review of issues 506 to 607, at 129, 146, 154, 156, 175, 176, 204, 211,
#: 232, 237, 264, 271, 302, 303 and 304, and the pass of 17 October 2026, the house rule's
#: adoption of PingYou Ltd's PR 574 (T-174), at 37 of its rational counts, 68, 84, 86, 103,
#: 105, 108, 110, 127, 130 to 132, 155, 172, 179 to 182, 206, 208 to 210, 228, 238 to 240,
#: 261, 263, 268 to 270, 272, 273, 297 and 305 to 308. The same day adopted PR 622's
#: certificate (T-195) at 29. The pass of 19 October 2026 adopted Evan Daniel's
#: certificates of issues 669 (T-197), 674 (T-199), 659 (T-218), 664 (T-219) and 680
#: (T-220) at 155, 229, 236, 271 and 183, and the pass of 20 October 2026 his certificates
#: of issues 694 (T-222) and 689 (T-221) at 154 and 308, Francisco Couzo's certificate of
#: issue 678 (T-223) at 204 and Joost de Winter's certificates of issue 668 (T-196) at 227
#: and 260. The pass of 21 October 2026 adopted Evan Daniel's certificate of issue 703
#: (T-224) at 270 and Couzo's of issue 678 (T-223) at 260, which replaced T-196 there. The
#: pass of 22 October 2026 adopted Evan Daniel's regularized views of 20 October (T-225) at
#: 204 and 260 from T-223, at 227 from T-196, once Francisco Couzo's #672 was registered
#: as T-227 and T-225's item there named it, and at 229 from T-199. The pass of 23 October
#: 2026 adopted Mykhailo Polkovskyi's certificates of issue 719 (T-229) at 105 from T-174
#: and at 204 from T-225, and Evan Daniel's certificate of issue 728 (T-230) at 303 from
#: T-186. The same pass, once the writer wrote an algebraic side (think-ot5c), adopted PR
#: 574's algebraic certificates (T-174) at 70 from T-146 and at 153 and 207 from T-173,
#: and Evan Daniel's exact forms of issue 639 (T-193) at 102, 123, 258 and 295 from T-146,
#: at 259 from T-136 and at 302 from T-186, which leaves T-136 and T-173 no house here.
#: The pass of 24 October 2026 adopted Polkovskyi's lower 204 file (T-231) at 204 from
#: T-229, and Amund Kristiansen's certificate of issue 755 (T-239) at 303 from T-230. The
#: pass of 25 October 2026 adopted Francisco Couzo's certificates of issue 763 (T-240) at
#: 268 from T-174 and at 303 from T-239, Evan Daniel's exact descent of Kirill
#: Tymchishin's Kaggle notebook packing (T-242) at 304 from T-186, and Daniel's packing of
#: issue 806 (T-243) at 182 from T-174. The pass of 26 October 2026 adopted Daniel's exact
#: descent of Vladislav Lavrentev's Kaggle packing (T-242) at 268 from T-240. The pass of
#: 31 October 2026 adopted Francisco Couzo's certificates of issue 844 (T-256) at 232 from
#: T-186 and at 307 from T-174; Evan Daniel's certificates of issue 845 (T-257) at 172 from
#: T-174, 204 from T-231, 260 from T-225 and 293 from the Kingbird catalogue; his update to
#: issue 824 (T-258) at 299 from the Kingbird catalogue; and Mykhailo Polkovskyi's re-solve
#: of Couzo's packing of issue 843 (T-259) at 130 from T-174, with the packing's credit
#: Couzo's (T-254). T-231 keeps no house here. The pass of 4 November 2026 adopted Doğa
#: Özden's further arrangements of issue 893 (T-263) at 299 from T-258 and of issue 894
#: (T-264) at 204 from T-257, with each packing's finder Evan Daniel; T-258 keeps no house
#: here. The pass of 5 November 2026 adopted Kaelan Yim's further arrangement of issue 895
#: (T-265) at 260 from T-257, with the packing's finder Evan Daniel.
#: The same day's later pass (think-lrj4) adopted Evan Daniel's new packings of issue 914,
#: T-267, T-268 and T-270 to T-273, at 175 from T-186, 204 from T-264, 268 and 304 from
#: T-242, 293 from T-257 and 303 from T-240, and the pass of 6 November 2026 T-269 at 260
#: from T-265; T-240, T-242, T-264 and T-265 keep no house here. The pass of 9 November
#: 2026 (think-463r) adopted Doğa Özden's further arrangements of issues 927 to 931, T-275
#: to T-279, at 232 and 307 from T-256, 268 from T-270, 299 from T-263 and 303 from T-272,
#: each packing's finder its base holder; T-256, T-263, T-270 and T-272 keep no house here.
#: The same day's later pass (think-he66) adopted his further arrangements of issues 935 and
#: 936, T-282 and T-283, at 172 from T-257 and 270 from T-224, each packing's finder Evan
#: Daniel; T-257 and T-224 keep no house here. Its last pass (think-1goz) adopted his issue
#: 938, T-282's packing with one L step (T-284), at 199, first adopted here, from the case
#: record's own house, T-127, with T-193 staged there for the writer. Lane L81 of 11 November
#: (think-xq4o) adopted his issues 943, 944, 945 and 947 at 156 from T-186, 180 and 269 from
#: T-174 and 268 from his own T-276 (T-287 to T-290), each a new arrangement relative to
#: the house it replaces, Özden its finder; T-276 keeps no house here; T-186 and T-174
#: still house other counts. Lane L100 of the same day (think-f65n) adopted his issue 954
#: (T-291) at 179 from T-174, a new arrangement relative to T-174's packing, Özden its
#: finder. Lane L104 of the same day (think-bcfs) adopted Joost de Winter's issue 958 at 132
#: from T-174 and at 157 from the grid (T-292 and T-293), pinwheels grown from Samanyu-dev's
#: 109, de Winter their finder.
#: Lane L107 (think-89i7) adopted Doğa Özden's issue 959 (T-294) at 179 in place of T-291
#: on 12 November 2026, a further arrangement of T-291's packing, Özden its finder still, as
#: a pass of its own day, so that day's archive keeps 179 as T-291 left it. Lane L110
#: (think-my76) adopted his issue 960 (T-295) at 237 from T-190 in the same pass, a new
#: arrangement relative to T-190's packing, Özden its finder; T-190 keeps no house here.
#: Lane L120 (think-s418) adopted his issue 962 (T-296) at 269 from his own T-290 in the
#: same pass, a new arrangement relative to T-290's packing, Özden its finder; T-290 keeps
#: no house here. Lane L132 (think-n73d) adopted his issue 967 (T-297) at 269 in place of
#: T-296 in the pass of 13 November 2026, a new arrangement relative to T-296's packing,
#: Özden its finder still; T-296 keeps no house here. Lane L154 (think-g2ax) adopted Joost de
#: Winter's issue 977 (T-299) at 297 from T-174 in the pass of 14 November 2026, T-174's
#: layout with a double step in each staircase, a new arrangement relative to T-174's
#: packing, de Winter its finder; T-174 still houses other counts. Lane L160 (think-14i2)
#: adopted Doğa Özden's issue 983 (T-300) at 228 from T-174 in the same pass, a new
#: arrangement relative to T-174's packing, Özden its finder; T-174 still houses other counts.
#: Lane L164 (think-17ex) adopted Roberto Ono's issue 984 (T-301) at 228 in place of T-300 in
#: the pass of 15 November 2026, five band periods cut from Francisco Couzo's n = 404
#: packing, a new arrangement relative to T-300's packing, Ono its finder, and his issue 985
#: (T-302) at 147, first adopted here, from the case record's own house, one band period cut
#: from Evan Daniel's n = 229 packing, Ono its finder; T-300 keeps no house here. Lane L170
#: (think-i8y9) adopted jazivxt's issue 989 (T-303) at 90 in the same pass, first adopted
#: here, from the 10 x 10 grid, a window of shifted copies of a crop of Joost de Winter's 157,
#: the first packing below the grid at 90, jazivxt its finder after de Winter. Lane L181
#: (think-32cl) adopted Joost de Winter's issue 997 (T-304) at 90 in place of T-303 in the
#: pass of 16 November 2026, T-303's packing as his local search improved it, jazivxt its
#: finder and de Winter its improver; T-303 keeps no house here. Lane L187 (think-0y9m)
#: adopted JoeGun's issue 1001 in the same pass, Tomáš Kodaj's public Kaggle packings as
#: JoeGun improved them, Kodaj their finder and JoeGun their improver, each a new arrangement
#: relative to the house it replaces: T-305 at 127 and T-309 at 305 from T-174, T-306 at 204
#: from T-268, T-307 at 232 from T-275 and T-308 at 264 from T-186; T-268 and T-275 keep no
#: house here, and T-174 and T-186 still house other counts. Lane w3-pass-1117r (think-i38n)
#: adopted Mykhailo Polkovskyi's issue 1009 in the pass of 18 November 2026, one result a
#: count from T-314 at 147 to T-326 at 307: new arrangements at 210 and 272 from T-174, at
#: 262, first adopted here, from the case record's own house, at 292 from T-146 and at 295
#: from T-193's algebraic side; further arrangements of T-302's packing at 147, T-269's at
#: 260 and T-289's at 268, each packing's finder kept; and re-solves of T-287's, T-288's,
#: T-283's, T-277's and T-279's at 156, 180, 270, 299 and 307, new results under the
#: owner's option D of 17 November 2026 (think-b0w5), each packing's finder kept. T-146,
#: T-269, T-277, T-279, T-283, T-287, T-288, T-289 and T-302 keep no house here; T-174 and
#: T-193 still house other counts. The 262 and 292 certificates pair one to one with Joost
#: de Winter's packings of issues 1007 and 1006, and the owner answered (think-bx2a): each is
#: found by de Winter and improved by Polkovskyi, as `adopt_houses.CREDITS` gives them. The
#: pass of 20 November 2026 (think-zqot) moved 127 from T-305 to Joost de Winter's
#: issue 1020 (T-330), a further arrangement of his own #1017 (T-329) and #1015 (T-328),
#: from an arrangement in the Kaggle compilations of Alex Chilton and Asterios Panoras: a new
#: arrangement relative to T-305's packing (no symmetry one to one, 9 squares beyond a
#: tenth). T-305 keeps no house here; T-306 to T-309 still house 204, 232, 264 and 305.
#: Lane c2-imports (think-78aj) adopted Joost de Winter's issues 1021, 1022 and 1031 in the
#: pass of 20 November 2026: T-331 at 268, T-332 at 270 and T-333 at 299, each a new
#: arrangement relative to the house it replaces (T-320, T-321, T-325) and to the house
#: before it. T-320, T-321 and T-325 keep no house here.
#: The pass of 21 November 2026 (think-8yyy) adopted Joost de Winter's issues 939 and 946:
#: T-285 at 199 from T-284 and T-286 at 172 from T-282, each its house's packing
#: re-solved to the exact local optimum of T-282's arrangement, 1.0399 of the margin T-282's
#: certificate carries (at 199 through T-284's L step), new results under the owner's option
#: D of 17 November 2026 (think-b0w5), Evan Daniel the finder and Doğa Özden and de Winter
#: the improvers; T-282 and T-284 keep no house here.
#: The pass of 21 November 2026 (think-91fu) adopted Doğa Özden's issue 1038 (T-334) at
#: 228 from T-301. His certificate of jazivxt's public Kaggle packing gains 1.2298 times
#: T-301's contraction margin. The measured assignment does not resolve its finder,
#: publication order or derivation. T-301 keeps no house here.
#: The pass of 27 December 2026 (think-307l) adopted Ender Bailey's issue 1467 (T-532) at 72,
#: first adopted here, from the 9 x 9 grid, which no pass had adopted before: the first
#: packing below the grid at 72, which the source says it made by shrinking Joost de
#: Winter's packing of 90 (T-338), Bailey its finder after de Winter and jazivxt. The
#: pass of 28 December 2026 (think-vaoh) moved 72 to T-533, the project's regularization
#: of T-532's packing with Evan Daniel's solver and regularizer, 3.684e-14 below it and new
#: under option D; Bailey keeps the packing's credit, and T-532 keeps no house here.
ADOPTED: dict[int, str] = {
    29: "T-195",
    68: "T-174",
    70: "T-174",
    72: "T-533",
    84: "T-174",
    86: "T-174",
    90: "T-338",
    102: "T-193",
    103: "T-174",
    105: "T-369",
    108: "T-174",
    109: "T-335",
    110: "T-460",
    123: "T-193",
    126: "T-139",
    127: "T-430",
    129: "T-186",
    130: "T-369",
    131: "T-174",
    132: "T-292",
    146: "T-187",
    147: "T-314",
    153: "T-174",
    154: "T-222",
    155: "T-404",
    156: "T-369",
    157: "T-293",
    172: "T-286",
    175: "T-267",
    176: "T-186",
    179: "T-339",
    180: "T-369",
    181: "T-174",
    182: "T-369",
    183: "T-220",
    199: "T-399",
    202: "T-344",
    204: "T-370",
    206: "T-405",
    207: "T-174",
    208: "T-174",
    209: "T-347",
    210: "T-398",
    211: "T-435",
    227: "T-225",
    228: "T-368",
    229: "T-348",
    232: "T-431",
    234: "T-349",
    236: "T-218",
    237: "T-295",
    238: "T-174",
    239: "T-174",
    240: "T-350",
    241: "T-182",
    258: "T-193",
    259: "T-337",
    260: "T-369",
    261: "T-400",
    262: "T-319",
    263: "T-344",
    264: "T-390",
    267: "T-134",
    268: "T-331",
    269: "T-297",
    270: "T-369",
    271: "T-432",
    272: "T-369",
    273: "T-353",
    292: "T-407",
    293: "T-271",
    295: "T-574",
    297: "T-370",
    298: "T-390",
    299: "T-369",
    302: "T-193",
    303: "T-401",
    304: "T-575",
    305: "T-342",
    306: "T-433",
    307: "T-369",
    308: "T-434",
}
NUMBERS = tuple(sorted(ADOPTED))
#: The counts a later pass adopted, by the day it did; every other count of `ADOPTED` was
#: adopted on `ADOPTED_ON`. The passes of 12 October 2026 adopted issues 500 and 506
#: (T-151, T-152), the second of them reviewed that day, moving 270 and 305 from T-140,
#: issue 528 (T-158), reviewed that day, moving 175 from T-140 and 232 from T-136, and
#: issue 552 (T-160), reviewed that day, moving 154 from T-136, which the first pass of
#: 11 October had adopted there. The pass of 15 October 2026 adopted the 14 October
#: reviews of issues 573, 575, 583, 586 and 593: issue 573 (T-173) at 153 and 207 from
#: PingYou Ltd's T-148 and T-147, issue 586 (T-182) at 154 from T-160, at 211 from T-149
#: and at 241, first adopted here, from Evan Daniel's exact optimum (T-098), issue 593
#: (T-183) at 237 from T-140, issue 583's 302 (T-181) from T-146, and issue 575 (T-175)
#: at 304 from T-152. The same day, once a hold skipped only the held entry (reviews A
#: and B of PR 614), it adopted the next candidates where PR 574's (T-174) are held:
#: issue 562 (T-162) at 129 and 303 from T-146 and at 204, first adopted here, from the
#: Kingbird catalogue; issue 561 (T-161) at 156 from T-149 and at 271 from T-151; T-165
#: at 176 from T-151; and PingYou Ltd's re-solves (T-168 to T-171) at 146 and 261 from
#: T-150, at 105 from T-130 and at 272 from T-151. The pass of 16 October 2026 adopted the
#: 16 October review of issues 506 to 607: Mykhailo Polkovskyi's KKT refinements (T-186)
#: at 129, 204 and 303 from T-162, at 154 from T-182, at 156 and 271 from T-161, at 175,
#: 232 and 264 from T-158, at 176 from T-165, at 302 from T-181 and at 304 from T-175;
#: issue 606 (T-187) at 146 from T-168; Francisco Couzo's 211 (T-188) from T-182; and his
#: 237 of 15 October (T-190) from T-183. The pass of 17 October 2026, the first under the
#: owner's house rule, adopted PR 574 (T-174) at 37 of its rational counts, from the
#: houses of T-128, T-130, T-136, T-140, T-141, T-146, T-149, T-151, T-152, T-169, T-170
#: and T-171 and, at the 13 counts it first adopts (68, 110, 130, 172, 179, 182, 206, 208,
#: 210, 240, 268, 273 and 297), from the case records' own. Twelve of its other rational
#: counts are below it by issue 639's algebraic sides (T-193, #658), which wait for the
#: writer, and 236 by Evan Daniel's issue 659, whose import adopts it. The same day
#: adopted PR 622's certificate (T-195) at 29 from T-155, the case's replay of the
#: Kingbird catalogue's packing, which no pass had adopted before. The pass of 19 October
#: 2026 adopted Evan Daniel's certificates after the 19 October review: issue 669 (T-197)
#: at 155 from T-174, issue 674's update (T-199) at 229, first adopted here, from the case
#: record's own (the Kingbird catalogue's packing, verified by T-155's exact ceiling),
#: issue 659 (T-218) at 236 from T-146, which takes 236 off T-174's staged adoption,
#: issue 664 (T-219) at 271 from T-186, and his original certificate of issue 680 (T-220)
#: at 183 from the case's trivial 14 x 14 grid, which no pass had adopted before. The pass
#: of 20 October 2026 adopted Evan Daniel's certificates after the 20 October review: issue
#: 694 (T-222) at 154 from T-186, continuing Francisco Couzo's #586 arrangement, and issue
#: 689 (T-221) at 308 from T-174, another arrangement of the two-wedge design; after their
#: own reviews of that day, Couzo's certificate of issue 678 (T-223) at 204 from T-186,
#: below T-193's algebraic side as well, and Joost de Winter's certificates of issue 668
#: (T-196) at 227 and 260 from the case records' own (the Kingbird catalogue's packings,
#: verified by T-155's exact ceilings), which no pass had adopted before; at 229 T-199
#: stays. The pass of 21 October 2026 adopted Evan Daniel's certificate of issue 703
#: (T-224) after the 21 October review, at 270 from T-174: another arrangement of the
#: design of Nate Chaoweeraprasit's #500 packing, which T-174 refines, found from that
#: packing; and, once #704 had landed, Couzo's certificate of issue 678 (T-223) at 260
#: from T-196, 2.56e-05 below it, so that 260 moved twice in two days. The pass of 22
#: October 2026 adopted Evan Daniel's regularized views of 20 October (T-225) after the 21
#: October review of them: his solved views of Couzo's issue-678 packings at 204 and 260,
#: 1.39e-09 and 2.51e-11 below T-223, and of his own issue-674 packing at 229, 1.91e-11
#: below T-199; and, once Couzo's #672 was registered (T-227) and T-225's item there named
#: it, his solved view of #672's packing at 227, 1.71e-04 below de Winter's T-196. The pass
#: of 23 October 2026 adopted Mykhailo Polkovskyi's re-solves of issue 719 (T-229) after
#: the 22 October review of them, at 105 from T-174, 5.18e-12 below it, and at 204 from
#: T-225, 1.01e-08 below it; it is dated by the day its pull request merges, since the pass
#: of 22 October had already moved 204 and one day's archive holds one prior state a count.
#: The same pass adopted Evan Daniel's certificate of issue 728 (T-230) after the 22 October
#: review of it, at 303 from T-186, 1.86e-04 below it: another arrangement of Daniil
#: Ostashev's two-band design, found from his packing. Its pull request merged after
#: T-229's, and 303 joined that day's pass, whose archive takes a row for each count. The
#: house rule's algebraic houses joined it the same way, once the writer wrote an algebraic
#: side: PR 574's (T-174) at 70, 8.88e-20 below T-146, and at 153 and 207, 1.57e-14 and
#: 2.42e-12 below T-173; and issue 639's exact forms (T-193) at 102, 123, 258 and 295,
#: 1.06e-19 to 1.77e-19 below T-146, at 259, 1.56e-31 below T-136, and at 302, 1.79e-39
#: below T-186.
#: The pass of 24 October 2026 adopted the release's other 204 file, which the author
#: claimed after T-229 was registered (T-231), after the 23 October review of it, at 204
#: from T-229, 1.48e-11 below it: the same packing at the solved side. It is dated by the
#: day its pull request merges, since the pass of 23 October had already moved 204.
#: The same pass adopted Amund Kristiansen's certificate of issue 755 (T-239) after the 23
#: October review of it, at 303 from T-230, 9.89e-06 below it: another arrangement of
#: T-230's packing, found from it. The pass of 23 October had already moved 303 too, and one
#: day's archive holds one prior state a count; its pull request merged after T-231's, and
#: 303 joined that day's pass, whose archive takes a row for each count.
#: The pass of 25 October 2026 adopted Francisco Couzo's certificates of issue 763 (T-240)
#: after the 24 October review of them: at 268 from T-174, 4.45e-03 below it, a refinement
#: of Kirill Tymchishin's Kaggle notebook packing and another arrangement than T-174's;
#: and at 303 from T-239, 2.78e-03 below it, a refinement of Couzo's own Kaggle push
#: packing and another arrangement than T-239's. It is dated by the day its pull request
#: merges, since the pass of 24 October had already moved 303.
#: The same pass adopted Evan Daniel's certificate at 304 (T-242) after the 24 October review
#: of it and of T-241, at 304 from T-186, 2.53e-03 below it: his exact descent of the packing
#: Francisco Couzo certified (T-241), which Couzo's index credits to Kirill Tymchishin's Kaggle
#: notebook, another arrangement than T-186's. Its pull request merged after T-240's, and 304
#: joined that day's pass, whose archive takes a row for each count. T-242's 268, below
#: T-240's there, waited for a pass on or after 26 October (`select_houses.PENDING_ADOPTION`),
#: since this pass moved 268 to T-240 and one day's archive holds one prior state a count.
#: The same pass adopted Evan Daniel's certificate of issue 806 (T-243) after the 25 October
#: review of it, at 182 from T-174, 3.17e-03 below it: a new arrangement found from an L-cut
#: of Francisco Couzo's 211 packing (T-188). 182 had not moved that day, so it joined the
#: pass, whose archive takes a row for each count.
#: The pass of 26 October 2026 adopted T-242 at 268 (think-3anz), from T-240, 4.48e-12 below
#: it: Evan Daniel's exact descent of Vladislav Lavrentev's public Kaggle packing, one
#: arrangement with T-240's packing and another placement. It is dated by the day its pull
#: request merges, since the pass of 25 October had already moved 268.
#: The pass of 31 October 2026 (think-3guf) adopted the stage 4 reviews of that day: T-256
#: at 232 and 307, T-257 at 172, 204, 260 and 293, T-258 at 299 and T-259 at 130. At 232
#: T-256 is below T-193's algebraic side, which the writer's bead had staged there.
#: The pass of 4 November 2026 (think-3guf, think-ybep) adopted that day's stage 4 review:
#: T-263 at 299 and T-264 at 204.
#: The pass of 5 November 2026 (think-3guf, think-o7ly) adopted that day's stage 4 review:
#: T-265 at 260.
#: Its later pass (think-3guf, think-lrj4) adopted that day's second stage 4 review at six
#: counts: T-267, T-268 and T-270 to T-273 at 175, 204, 268, 293, 303 and 304.
#: The pass of 6 November 2026 (think-3guf, think-lrj4) adopted the same review's T-269 at
#: 260, in the same pull request: the pass of 5 November had already moved 260 (T-265), and
#: a day's archive holds one prior state a count, as at 268 on 25 and 26 October.
#: The pass of 12 November 2026 (think-3guf, think-89i7) adopted T-294 at 179, Doğa Özden's
#: issue 959, from his own T-291: the pass of 11 November had already moved 179 (lane L100,
#: think-f65n), and a day's archive holds one prior state a count, as at 260 and 268.
#: The same day's lane L110 (think-3guf, think-my76) adopted T-295 at 237, Doğa Özden's
#: issue 960, from T-190; its import was made on 11 November, but it lands on 12 November,
#: so it joins that day's pass, whose archive takes a row for 237. The same day's lane L120
#: (think-3guf, think-s418) adopted T-296 at 269, Doğa Özden's issue 962, from his own T-290,
#: which the pass of 11 November had adopted, so that day's archive takes a row for 269 too.
#: The pass of 13 November 2026 (think-3guf, think-n73d) adopted T-297 at 269, Doğa Özden's
#: issue 967, from his own T-296: the pass of 12 November had already moved 269 (lane L120),
#: and a day's archive holds one prior state a count, as at 179, 260 and 268. It is dated by
#: the day its pull request can merge at the earliest; lane L132 made it on 12 November.
#: The pass of 14 November 2026 (think-3guf, think-g2ax) adopted T-299 at 297, Joost de
#: Winter's issue 977, from T-174, whose house 297 had been since the pass of 17 October.
#: The same day's lane L160 (think-3guf, think-14i2) adopted T-300 at 228, Doğa Özden's issue
#: 983, from T-174, whose house 228 had also been since the pass of 17 October; 228 is
#: another count, so that day's archive takes a row for it beside 297's.
#: The pass of 15 November 2026 (think-3guf, think-17ex) adopted T-301 at 228, Roberto Ono's
#: issue 984, from T-300: the pass of 14 November had already moved 228 (lane L160), and a
#: day's archive holds one prior state a count, as at 179, 260, 268 and 269. The same pass
#: adopted T-302 at 147, his issue 985, from the case record's own house, which no pass had
#: adopted before. Lane L164 made both on 14 November and adopted them on 15 November.
#: Lane L170 (think-3guf, think-i8y9) adopted T-303 at 90 in the same pass of 15 November,
#: jazivxt's issue 989, from the 10 x 10 grid, which no pass had adopted before; 90 is another
#: count, so that day's archive takes a row for it beside 147's and 228's.
#: The pass of 16 November 2026 (think-3guf, think-32cl) adopted T-304 at 90, Joost de
#: Winter's issue 997, which replaced his issue 996's certificate, from T-303: the pass of 15
#: November had already moved 90 (lane L170), and a day's archive holds one prior state a
#: count, as at 179, 228, 260, 268 and 269. Lane L181 made the import on 15 November and the
#: adoption on 16 November. The same pass (think-3guf, think-0y9m, lane L187) adopted JoeGun's
#: issue 1001, Tomáš Kodaj's public Kaggle packings as JoeGun improved them, at 127 and 305
#: from T-174 (T-305, T-309), 204 from T-268 (T-306), 232 from T-275 (T-307) and 264 from
#: T-186 (T-308); none of the five had moved that day, so the day's archive takes a row for
#: each beside 90's.
#: The pass of 18 November 2026 (think-i38n) adopted Mykhailo Polkovskyi's issue 1009 at 13
#: counts. The pass of 20 November 2026 (think-zqot) adopted T-330 at 127, Joost de
#: Winter's issue 1020, from T-305, which the pass of 16 November had adopted; lane
#: w6r-dewinter-1118 prepared it on 18 November and lane c1-127 adopted it on the day its
#: merge landed, so that day's archive takes the row for 127.
#: The pass of 21 November 2026 (think-8yyy) adopted Joost de Winter's issues 939 and 946 at
#: 199 and 172 (T-285, T-286), from T-284 and T-282, new results under the owner's option D
#: (think-b0w5); lanes w7-optd-1118 to w7r2-optd-1118 made the import and regularized the
#: new witnesses on 18 November, and the adoption moved to the day the branch merges, since
#: a day's archive holds one prior state a count.
#: The same UTC day (think-91fu) adopted T-334 at 228 from T-301, then T-335 at 109
#: (think-wvr8) and T-336 at 305 from T-309 (think-kzwl). The archive keeps each
#: prior case once. T-337 at 259 replaced T-193 under think-squj on the same day.
#: The pass of 7 December 2026 moved 264 from T-343 to T-346 (think-5wwa, Kaelan Yim's
#: compaction) and then to T-355 (think-g2jf, Joost de Winter's issue 1127 Part 2 rational
#: refinement, 2.780e-9 below T-343 and 2.775e-9 below T-346, 633.09x T-343's contraction
#: margin). The day's archive keeps T-343's prior state before 7 December's first move.
#: A count a pass names keeps its place in the earlier passes' sets, which their archives
#: hold; it was adopted on the latest day that names it.
LATER_PASSES: dict[str, frozenset[int]] = {
    "2026-10-12": frozenset({154, 175, 176, 181, 232, 238, 239, 264, 270, 271, 272, 304, 305}),
    "2026-10-15": frozenset(
        {
            105,
            129,
            146,
            153,
            154,
            156,
            176,
            204,
            207,
            211,
            237,
            241,
            261,
            271,
            272,
            302,
            303,
            304,
        }
    ),
    "2026-10-16": frozenset(
        {129, 146, 154, 156, 175, 176, 204, 211, 232, 237, 264, 271, 302, 303, 304}
    ),
    "2026-10-17": frozenset(
        {
            29,
            68,
            84,
            86,
            103,
            105,
            108,
            110,
            127,
            130,
            131,
            132,
            155,
            172,
            179,
            180,
            181,
            182,
            206,
            208,
            209,
            210,
            228,
            238,
            239,
            240,
            261,
            263,
            268,
            269,
            270,
            272,
            273,
            297,
            305,
            306,
            307,
            308,
        }
    ),
    "2026-10-19": frozenset({155, 183, 229, 236, 271}),
    "2026-10-20": frozenset({154, 204, 227, 260, 308}),
    "2026-10-21": frozenset({260, 270}),
    "2026-10-22": frozenset({204, 227, 229, 260}),
    "2026-10-23": frozenset({70, 102, 105, 123, 153, 204, 207, 258, 259, 295, 302, 303}),
    "2026-10-24": frozenset({204, 303}),
    "2026-10-25": frozenset({182, 268, 303, 304}),
    "2026-10-26": frozenset({268}),
    "2026-10-31": frozenset({130, 172, 204, 232, 260, 293, 299, 307}),
    "2026-11-04": frozenset({204, 299}),
    "2026-11-05": frozenset({175, 204, 260, 268, 293, 303, 304}),
    "2026-11-06": frozenset({260}),
    "2026-11-09": frozenset({172, 199, 232, 268, 270, 299, 303, 307}),
    "2026-11-11": frozenset({132, 156, 157, 179, 180, 268, 269}),
    "2026-11-12": frozenset({179, 237, 269}),
    "2026-11-13": frozenset({269}),
    "2026-11-14": frozenset({228, 297}),
    "2026-11-15": frozenset({90, 147, 228}),
    "2026-11-16": frozenset({90, 127, 204, 232, 264, 305}),
    "2026-11-18": frozenset({147, 156, 180, 210, 260, 262, 268, 270, 272, 292, 295, 299, 307}),
    "2026-11-20": frozenset({127, 268, 270, 299}),
    "2026-11-21": frozenset({90, 109, 172, 179, 199, 228, 259, 305}),
    "2026-11-22": frozenset({202, 232, 263}),
    "2026-11-23": frozenset({127, 264, 305}),
    "2026-12-07": frozenset(
        {
            105,
            130,
            156,
            180,
            182,
            204,
            209,
            210,
            228,
            229,
            234,
            240,
            260,
            261,
            264,
            270,
            271,
            272,
            273,
            295,
            297,
            299,
            304,
            307,
            308,
        }
    ),
    "2026-12-11": frozenset({264, 298}),
    "2026-12-14": frozenset({199, 210, 261, 303}),
    "2026-12-15": frozenset({155, 206, 271, 292, 306, 308}),
    "2026-12-19": frozenset({127, 211, 232, 271, 306, 308}),
    "2026-12-23": frozenset({110}),
    "2026-12-27": frozenset({72}),
    "2026-12-28": frozenset({72, 295, 304}),
}


def adopted_on(n: int) -> str:
    """The day the count's house was adopted, as an ISO date."""
    _require(type(n) is int and n in ADOPTED, f"n={n}: not a count this adoption houses")
    return max((day for day, counts in LATER_PASSES.items() if n in counts), default=ADOPTED_ON)


@cache
def sources() -> dict[str, Source]:
    """Each adopted result's source, by result, built once."""
    return _sources()


def source_for(n: int) -> Source:
    _require(type(n) is int and n in ADOPTED, f"n={n}: not a count this adoption houses")
    found = sources().get(ADOPTED[n])
    _require(found is not None, f"n={n}: {ADOPTED[n]} has no house source")
    return cast("Source", found)


def source_keys() -> frozenset[str]:
    return frozenset(source.key for source in sources().values())


def numbers_for(key: str) -> tuple[int, ...]:
    return tuple(n for n in NUMBERS if source_for(n).key == key)


def numbers_of(result: str) -> tuple[int, ...]:
    """The counts one adopted result houses."""
    return tuple(n for n in NUMBERS if ADOPTED[n] == result)


def house_path(n: int) -> Path:
    _require(type(n) is int and n in ADOPTED, f"n={n}: not a count this adoption houses")
    return WITNESSES / f"n-{n:03d}.yaml"


def certificate(n: int) -> legacy.Certificate:
    return source_for(n).certificate(n)


def expected_house(n: int) -> dict[str, Any]:
    """The count's house: its certificate as a witness, with its full native result."""
    return _house_witness(n, source_for(n))


def _house_witness(n: int, source: Source) -> dict[str, Any]:
    """The witness `source` makes the house at `n`: its certificate, with its native result."""
    if n in source.fields:
        return _field_house(n, source)
    exact = source.certificate(n)
    positive = source.jobs(n, exact)["positive"]
    witness = kernel.to_witness(
        exact,
        witness_prefix=source.witness_prefix,
        claim_limitations=source.claim_limitations,
    )
    identifier = f"W-known-best-n{n:03d}"
    witness["id"] = identifier
    witness["claim"]["coordinate_provenance"] = "verified"
    origin = source.origin(n)
    witness["source"] = {
        "key": origin.key,
        "path": origin.path.relative_to(ROOT).as_posix(),
        "url": origin.url,
        "revision": origin.revision,
        "retrieved": origin.retrieved,
    }
    native = copy.deepcopy(positive["exact_verify"])
    native["id"] = identifier
    backend_option = " --rational-backend gmp" if source.rational_backend == "gmp" else ""
    witness["certificate"] = {
        "kind": "exact-rational-sat",
        "replay": (
            f"uv run --frozen packing-witness verify witnesses/known-best/n-{n:03d}.yaml"
            f"{backend_option}"
        ),
        "result": native,
    }
    return witness


def build_witness(n: int) -> dict[str, Any]:
    """The house, decided again by `sqpack`'s exact verifier and held to the native result:
    over Q for a rational certificate, over the witness's field for an algebraic one. The
    two are compared as they are, with no encoding between them that could make unequal
    values equal (review A9 of #756)."""
    witness = expected_house(n)
    source = source_for(n)
    native, verification = legacy.exact_verify(
        witness, rational_backend=source.rational_backend
    )
    _require(
        verification.valid and native == witness["certificate"]["result"],
        f"n={n}: the house's exact decision differs from its retained native job",
    )
    return witness


def algebraic(n: int) -> bool:
    """Whether the count's house is an algebraic witness, its side irrational."""
    return n in source_for(n).fields


def side(n: int) -> exact_sides.Side:
    """The house's exact side: its certificate's fraction, or the algebraic witness's side
    as the one root of its minimal polynomial (`exact_sides.of_field_element`)."""
    source = source_for(n)
    if n in source.fields:
        return exact_sides.of_field_element(fields.side_of(field_witness(source.packet, n)))
    return certificate(n).side


#: The schema reference a house witness carries, as the atlas writes the file.
WITNESS_SCHEMA_REFERENCE = "../witness.schema.yaml"


class Sizes(NamedTuple):
    """One staged count's witness, as the adoption would write it and as it is now."""

    n: int
    house: str
    checkout: int
    stored: int
    now_checkout: int
    now_stored: int


def staged_sizes(numbers: Sequence[int] | None = None) -> tuple[list[Sizes], list[str]]:
    """The witness each staged count's adoption would write, measured, and the counts it
    cannot build: an algebraic house, which no writer here takes yet (think-ot5c)."""
    from devtools import select_houses  # noqa: PLC0415

    staged = select_houses.PENDING_ADOPTION
    selected = sorted(staged) if numbers is None else list(numbers)
    _require(
        all(n in staged for n in selected),
        "only counts staged in select_houses.PENDING_ADOPTION are measured",
    )
    # Only the staged results are read: `select_houses --check` holds each staging to the
    # selection, and this measures what the staged house's adoption would write.
    names = {staged[n].house for n in selected}
    results = [entry for entry in select_houses.load_results() if str(entry["id"]) in names]
    found = select_houses.candidates(results, select_houses.load_evidence())
    measured: list[Sizes] = []
    skipped: list[str] = []
    for n in selected:
        house = next((c for c in found.get(n, ()) if c.result == staged[n].house), None)
        _require(house is not None, f"n={n}: {staged[n].house} is no candidate there")
        assert house is not None
        source = writable_source(house.result, n, house.source_key, algebraic=house.algebraic)
        if source is None:
            skipped.append(
                f"n={n}: {house.result}'s side is algebraic, and no derived number-field fact "
                "and receipt hold it here, so no writer takes it yet"
            )
            continue
        witness = _house_witness(n, source)
        data = witness_document(witness, schema=WITNESS_SCHEMA_REFERENCE).encode("utf-8")
        current = (WITNESSES / f"n-{n:03d}.yaml").read_bytes()
        measured.append(
            Sizes(
                n,
                house.result,
                len(data),
                stored_size(data),
                len(current),
                stored_size(current),
            )
        )
    return measured, skipped


def writable_source(result: str, n: int, key: str, *, algebraic: bool) -> Source | None:
    """The source a house of `result` at `n` would be written from, or None where nothing
    here can write it: an algebraic side whose packet holds no derived number-field fact
    and receipt for the count (`FIELD_COUNTS`), such as the eight T-193 counts that wait
    for think-8ido's correction and 267, whose form the packet pins only. A rational house
    of a result no pass has housed yet is read from its import packet, as its adoption
    would add it."""
    found = sources().get(result)
    if found is not None:
        return found if not algebraic or n in found.fields else None
    if key == "[de Winter issue 997 follow-up 2026-11-21]" and not algebraic and n == 90:
        return de_winter_997_followup_source(result)
    if not algebraic and key in reports.PROJECT_CANDIDATE_BATCHES:
        return project_candidate_source(result, key)
    packet = reports.import_packet(key)
    if algebraic or packet is None:
        return None
    return packet_source(result, packet.name)


def _megabytes(size: int) -> str:
    return f"{size / 1e6:.2f} MB"


def print_sizes(numbers: Sequence[int] | None = None) -> int:
    measured, skipped = staged_sizes(numbers)
    heading = ("n", "house", "checkout", "stored", "now", "now stored")
    print("{:>4}  {:6}  {:>10}  {:>9}  {:>9}  {:>10}".format(*heading))
    for row in measured:
        print(
            f"{row.n:>4}  {row.house:6}  {row.checkout:>10}  {row.stored:>9}  "
            f"{row.now_checkout:>9}  {row.now_stored:>10}"
        )
    for line in skipped:
        print(f"skipped {line}")
    if not measured:
        return 0
    checkout = sum(row.checkout for row in measured)
    stored = sum(row.stored for row in measured)
    now_checkout = sum(row.now_checkout for row in measured)
    now_stored = sum(row.now_stored for row in measured)
    largest = max(measured, key=lambda row: row.checkout)
    # History keeps every blob: the witnesses replaced stay in it, so an adoption adds its
    # new blobs' whole size to what a clone downloads, and the tree's difference is only
    # what a checkout grows by (review D3 of #660).
    print(
        f"{len(measured)} witness{'' if len(measured) == 1 else 'es'}: "
        f"{_megabytes(checkout)} in a checkout and "
        f"{_megabytes(stored)} as Git stores them, which history keeps, the replaced "
        f"witnesses staying in it; in the tree they replace {_megabytes(now_checkout)} and "
        f"{_megabytes(now_stored)}, so a checkout grows by "
        f"{_megabytes(checkout - now_checkout)} and the tree's blobs by "
        f"{_megabytes(stored - now_stored)}; the largest, n = "
        f"{largest.n}, {_megabytes(largest.checkout)} and {_megabytes(largest.stored)}"
    )
    return 0


def check_houses(numbers: Sequence[int] | None = None) -> None:
    """Hold each retained house to the witness its private inputs rebuild."""
    selected = list(NUMBERS) if numbers is None else list(numbers)
    _require(
        selected
        and len(set(selected)) == len(selected)
        and all(type(n) is int and n in ADOPTED for n in selected),
        "a unique roster of adopted counts is required",
    )
    for n in selected:
        path = house_path(n)
        _require(
            not path.parent.is_symlink()
            and path.parent.resolve().is_relative_to(REPO.resolve()),
            "the house directory escapes the private checkout",
        )
        if path.is_symlink():
            _require(
                not (path.parent / path.readlink()).is_symlink(),
                "a house leaf must be a direct read-only link",
            )
        _require(
            house.bounded_house(path) == expected_house(n),
            f"n={n}: the house geometry or metadata differs from its certificate",
        )


def guard_house_outputs(numbers: Sequence[int]) -> None:
    for n in NUMBERS:
        if n in numbers and not house_path(n).resolve().is_relative_to(REPO.resolve()):
            raise ValueError(f"n={n}: house output escapes the private checkout")


def snapshot_house_links() -> tuple[Path, ...]:
    controls = safe_load((ROOT / "devtools/controls.yaml").read_text(encoding="utf-8"))
    private = {(ROOT / row["file"]).resolve() for row in controls["controls"]}
    return tuple(house_path(n) for n in NUMBERS if house_path(n).resolve() not in private)


def private_input_paths() -> tuple[Path, ...]:
    """Every ordinary file a house check reads, for every adopted count, once each."""
    paths: list[Path] = []
    for source in sources().values():
        counts = [n for n in NUMBERS if ADOPTED[n] == source.result]
        paths.extend(source.inputs(counts))
    return tuple(dict.fromkeys(paths))


def linked_house_problem(path: str, *, repository: Path) -> str | None:
    allowed = {house_path(n).relative_to(REPO).as_posix(): n for n in NUMBERS}
    if repository.resolve() != REPO.resolve() or path not in allowed:
        return "artifact escapes the repository checkout"
    if not house_path(allowed[path]).is_symlink():
        return "artifact is not an admitted house leaf"
    try:
        check_houses([allowed[path]])
    except (ValueError, KeyError, TypeError, OSError) as error:
        return f"house source/custody mismatch: {error}"
    return None


# --------------------------------------------------------------------- custody

#: Where the custody run's receipt is kept: one record for every adopted packet.
CUSTODY_RECEIPT = ROOT / "devtools/house-custody-2026-10-11.json"
CUSTODY_FORMAT = "AdoptedHouseCustody/v1"
#: The worker's deadline: it admits all 70 house best packings and refuses 42 mutations,
#: two for each of the twenty-one results (44.95 s in the worker on 23 October 2026, after
#: the algebraic houses joined, with T-193's number-field facts and receipts among the 197
#: inputs, on a host shared with other lanes; 22.8 s on 21 October 2026, with
#: 9.78 s of setup at a load average of about six, after the merge of main 970e89de8 and
#: the adoption at 260 that day; 23.84 s for 69 on this branch after the merge of main
#: 51ac9d7ee, at a load average of about six; 23.33 s for 70 on #704's branch after the
#: merge of main 7eeab1f5e, at about four; 21.69 s there after the merge of main 51ac9d7ee,
#: at about one; 23.62 s on main after the adoption at 270, at about four; 25.76 s on 20
#: October 2026, after the adoptions at 154 and 308 and at 227 and 260, at about nine;
#: 32.08 s that day after the adoption at 204 and 260 on this branch, at about seventeen;
#: 20.55 s after the adoption at 154 and 308 alone, with 7.76 s of setup, and 24.0 s after
#: the merge with main that morning, with 14.25 s; earlier readings: 59.18 s for 67 of them
#: on 19 October at a load average of about seven, 28.36 s for 65 on 17 October at about
#: five, and 48.95 s for 52 on 16 October at about ten).
CUSTODY_TIMEOUT = 120


def clear_caches() -> None:
    """Forget every input read, so a check reads the files as they are now."""
    for function in (
        _declaration,
        _record,
        _manifest,
        receipt_cases,
        sources,
        _fields,
        _field_fact,
    ):
        function.cache_clear()


def _forbidden(*_args: object, **_kwargs: object) -> None:
    raise AssertionError("a custody check must not run a geometric decision")


def _mutants(n: int) -> list[tuple[str, Path, Callable[[bytes], bytes]]]:
    """Two late mutations of one count's inputs, each of which a check must refuse."""
    source = source_for(n)

    def verdict(_raw: bytes) -> bytes:
        path = receipt_of(n)
        record = kernel.read_xz(path)
        rows = [
            row for row in record["cases"] if row["n"] == n and row["control"] == kernel.JOBS[2]
        ]
        rows[0]["exact_verify"]["verification_passed"] = True
        kernel.save_xz(path, record)
        return path.read_bytes()

    def certificate_bytes(raw: bytes) -> bytes:
        if source.key not in reports.PROJECT_CANDIDATE_BATCHES:
            return raw + b"\n"
        # Project receipts bind exact inputs. Change a centre rather than whitespace
        # the reader is expected to accept as another encoding of the same pose.
        certificate = reports.evand_cert(raw, n, {})
        first, *rest = certificate.poses
        changed = replace(certificate, poses=(replace(first, x=first.x + 1), *rest))
        return legacy.serialize(changed).encode("utf-8")

    return [
        ("outside-control verdict", receipt_of(n), verdict),
        ("certificate bytes", source.stored(n), certificate_bytes),
    ]


def receipt_of(n: int) -> Path:
    return source_for(n).receipt(n)


def worker_custody() -> dict[str, Any]:
    """Run inside a private worker: admit every house, refuse late mutations, restore.

    No geometric decider may run. Each mutation is written in the worker's own copy of
    an input and restored byte for byte, and the check must refuse it and then pass again.
    """
    legacy.exact_verify = _forbidden
    kernel.run_case = _forbidden
    legacy.independent.check_squares = _forbidden
    inputs = private_input_paths()
    for path in inputs:
        _require(path.is_file() and not path.is_symlink(), f"{path}: not an ordinary file")
    check_houses()
    refused = []
    for n in sorted({min(numbers_of(result)) for result in sources()}):
        for name, path, mutate in _mutants(n):
            original = path.read_bytes()
            try:
                changed = mutate(original)
                _require(changed != original, f"n={n}: the {name} mutation changed nothing")
                path.write_bytes(changed)
                clear_caches()
                try:
                    check_houses([n])
                except Exception:  # noqa: BLE001 -- any refusal is the outcome required
                    refused.append(f"{source_for(n).result} n={n}: {name}")
                else:
                    raise AssertionError(f"n={n}: a late {name} mutation was admitted")
            finally:
                path.write_bytes(original)
                clear_caches()
            check_houses([n])
    return {"houses": len(NUMBERS), "inputs": len(inputs), "refused": refused}


def custody(*, write: bool = True) -> dict[str, Any]:
    """Clone a private worker, run `worker_custody` in it, and keep the receipt."""
    import os  # noqa: PLC0415
    import platform  # noqa: PLC0415
    import subprocess  # noqa: PLC0415
    import tempfile  # noqa: PLC0415
    import time  # noqa: PLC0415

    from devtools import run_negative_controls as controls  # noqa: PLC0415
    from sqpack import retained_json  # noqa: PLC0415

    inputs = private_input_paths()
    _require(set(inputs) <= set(controls.COPY_SEPARATELY), "an input is not copied privately")
    originals = {path: path.read_bytes() for path in inputs}
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="house-custody-") as scratch:
        tree = Path(scratch) / "snapshot"
        controls.clone_tree(tree)
        setup = time.monotonic() - started
        for path, raw in originals.items():
            copied = tree / path.relative_to(REPO)
            _require(
                copied.is_file() and not copied.is_symlink() and copied.read_bytes() == raw,
                f"{path.relative_to(REPO)}: not an ordinary private copy in the worker",
            )
        call = time.monotonic()
        completed = subprocess.run(
            [sys.executable, "-m", "devtools.upper_bound_houses", "worker-custody"],
            cwd=tree / "packing",
            env=controls.control_environment(tree, Path(scratch) / "pycache"),
            capture_output=True,
            text=True,
            check=False,
            timeout=CUSTODY_TIMEOUT,
        )
        call = time.monotonic() - call
        _require(completed.returncode == 0, completed.stdout + completed.stderr)
        child = json.loads(completed.stdout.strip().splitlines()[-1])
        for path, raw in originals.items():
            _require(
                (tree / path.relative_to(REPO)).read_bytes() == raw,
                f"{path.relative_to(REPO)}: the worker did not restore it",
            )
    _require(all(path.read_bytes() == raw for path, raw in originals.items()), "inputs moved")
    receipt = {
        "format": CUSTODY_FORMAT,
        "outcome": "PASS",
        "adopted_on": ADOPTED_ON,
        "command": "python -m devtools.upper_bound_houses custody",
        "runtime": f"CPython {platform.python_version()}",
        "host": platform.node() or os.uname().nodename,
        "setup_seconds": round(setup, 2),
        "call_seconds": round(call, 2),
        "child_timeout_seconds": CUSTODY_TIMEOUT,
        "snapshot_cap_bytes": controls.SNAPSHOT_MAX_BYTES,
        "snapshot_source_bytes": controls.snapshot_source_bytes(),
        "fresh_geometric_deciders": False,
        "houses": {str(n): ADOPTED[n] for n in NUMBERS},
        "inputs": [
            {
                "path": path.relative_to(REPO).as_posix(),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
            for path, raw in originals.items()
        ],
        "mutations_refused_and_restored": child["refused"],
        "original_inputs_byte_equal": True,
        "restored_worker_inputs_byte_equal": True,
    }
    if write:
        CUSTODY_RECEIPT.write_text(
            retained_json.dumps(receipt, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return receipt


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n", 1)[0])
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="hold each retained house to its inputs")
    check.add_argument("--n", type=int, nargs="+", help="only these counts")
    sub.add_parser("inputs", help="print every private input and its size")
    sizes = sub.add_parser(
        "sizes",
        help="measure the witnesses the staged adoptions would write, as Git stores them",
    )
    sizes.add_argument("--n", type=int, nargs="+", help="only these staged counts")
    sub.add_parser(
        "custody", help="run the custody check in a private worker; keep its receipt"
    )
    sub.add_parser("worker-custody", help="the worker side of custody, run by custody")
    arguments = parser.parse_args(argv)
    if arguments.command == "custody":
        receipt = custody()
        refused = len(receipt["mutations_refused_and_restored"])
        print(
            f"custody passed: {len(receipt['houses'])} houses, {len(receipt['inputs'])} "
            f"inputs, {refused} mutations refused and restored, {receipt['call_seconds']} s "
            f"in the worker; {CUSTODY_RECEIPT.relative_to(REPO)}"
        )
        return 0
    if arguments.command == "worker-custody":
        print(json.dumps(worker_custody()))
        return 0
    if arguments.command == "sizes":
        return print_sizes(arguments.n)
    if arguments.command == "inputs":
        paths = private_input_paths()
        for path in paths:
            print(f"{path.stat().st_size:>9}  {path.relative_to(REPO).as_posix()}")
        print(f"{sum(path.stat().st_size for path in paths):>9}  {len(paths)} inputs")
        return 0
    selected = arguments.n or list(NUMBERS)
    check_houses(selected)
    print(f"OK: {len(selected)} adopted houses rebuild from their private inputs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
