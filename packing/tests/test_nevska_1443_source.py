"""Custody, GMP native-job contract, and house wiring for issue 1443 (Nevska n = 304)."""

from __future__ import annotations

import json
import shutil
from fractions import Fraction
from pathlib import Path

import pytest

from devtools import algebraic_witness_reports as fields
from devtools import evand_arrangement_reports as kernel
from devtools import nevska_1443_source as nevska
from devtools import retained_data, select_houses
from devtools import upper_bound_houses as houses
from devtools import upper_bound_reports as reports
from sqpack.witness import validate_witness_document, witness_envelope


@pytest.fixture
def packet(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    target = tmp_path / "packing/resources/web/nevska-1443-n304-upper-2026-12-24"
    relatives = (
        nevska.SOURCES_RECORD,
        nevska.fact_rel(304),
        nevska.receipt_rel(304),
        nevska.execution_rel(304),
    )
    for rel in relatives:
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(nevska.PACKET / rel, dest)
    monkeypatch.setattr(reports, "REPO", tmp_path)
    return target


def test_exact_side_and_certificate_agree(packet: Path) -> None:
    exact = nevska.certificate(304, packet)
    assert exact.n == 304
    assert len(exact.poses) == 304
    assert exact.side == nevska.EXACT_SIDE_304
    assert nevska.side(304, packet) == nevska.EXACT_SIDE_304
    assert select_houses.exact_side(nevska.SOURCE_KEY, 304) == nevska.EXACT_SIDE_304


@pytest.mark.parametrize("count", [295, 303, 305, 334])
def test_undeclared_count_is_refused(packet: Path, count: int) -> None:
    with pytest.raises(kernel.ReportError, match="does not supply"):
        nevska.certificate(count, packet)
    with pytest.raises(kernel.ReportError, match="does not supply"):
        nevska.side(count, packet)


def test_tampered_sources_manifest_is_refused(packet: Path) -> None:
    manifest = packet / nevska.SOURCES_RECORD
    record = json.loads(manifest.read_text(encoding="utf-8"))
    record["attachment"]["sha256"] = "0" * 64
    manifest.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(kernel.ReportError, match="attachment pin disagrees"):
        nevska.certificate(304, packet)


def test_tampered_execution_declaration_is_refused(packet: Path) -> None:
    exact = nevska.certificate(304, packet)
    exec_path = packet / nevska.execution_rel(304)
    record = json.loads(exec_path.read_text(encoding="utf-8"))
    record["rational_backend"] = "fraction"
    exec_path.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(kernel.ReportError, match="completed native GMP execution"):
        nevska.jobs(304, exact, packet)


def test_native_gmp_jobs_and_house_contract(
    packet: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    exact = nevska.certificate(304, packet)
    replayed = nevska.jobs(304, exact, packet)
    assert set(replayed) == set(kernel.JOBS)
    assert replayed["positive"]["exact_verify"]["verification_passed"] is True
    assert replayed["positive"]["independent"]["verification_passed"] is True
    assert replayed["duplicate-square-overlap"]["exact_verify"]["verification_passed"] is False
    outside = replayed["square-translated-outside-container"]["exact_verify"]
    assert outside["verification_passed"] is False

    source = nevska.house_source("T-575", packet)
    assert source.rational_backend == "gmp"
    assert all(path.is_file() for path in source.inputs((304,)))
    monkeypatch.setattr(houses, "ROOT", tmp_path / "packing")
    monkeypatch.setattr(houses, "REPO", tmp_path)
    monkeypatch.setattr(houses, "source_for", lambda _n: source)
    houses.clear_caches()
    house = houses.expected_house(304)
    assert house["id"] == "W-known-best-n304"
    assert house["source"]["key"] == nevska.SOURCE_KEY
    assert "--rational-backend gmp" in house["certificate"]["replay"]
    assert Fraction(house["side"]) == nevska.EXACT_SIDE_304
    schema = fields.WITNESS_SCHEMA
    assert (
        validate_witness_document(
            witness_envelope(house, schema="witness.schema.yaml"),
            path=schema,
            fallback_schema=schema,
        )
        == house
    )


def test_committed_packet_has_no_retained_data_problems() -> None:
    assert retained_data.check_packet(nevska.PACKET) == []
