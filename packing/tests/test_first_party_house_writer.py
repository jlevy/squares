"""A project-owned regularized house rebuilds from the certificate its run decided."""

import json
import shutil
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from devtools import algebraic_witness_reports as fields
from devtools import evand_arrangement_reports as kernel
from devtools import nevska_1443_source as nevska
from devtools import register_candidates, retained_data, select_houses
from devtools import upper_bound_houses as houses
from devtools import upper_bound_reports as reports
from sqpack.witness import validate_witness_document, witness_envelope


def test_n127_project_house_rebuilds_the_registered_certificate() -> None:
    source = houses.writable_source("T-341", 127, reports.PROJECT_N127_KEY, algebraic=False)
    assert source is not None
    certificate = source.certificate(127)
    assert certificate.side == Fraction(11800793726614962238623103308879, 10**30)
    assert certificate.side == reports.house_side(source.key, 127)
    assert certificate == register_candidates.certificate(register_candidates.N127, 127)
    # T-430 (#1277, 19 December 2026) superseded T-341 as the current house at n = 127;
    # T-341's first-party candidate certificate still rebuilds identically on demand.
    assert houses.ADOPTED[127] == "T-430"
    assert houses.source_for(127).key == "[de Winter issue 1277 five upper bounds 2026-12-16]"


@pytest.mark.parametrize(
    ("batch", "result", "key"),
    [
        (register_candidates.N127, "T-341", reports.PROJECT_N127_KEY),
        (register_candidates.N305, "T-342", reports.PROJECT_N305_KEY),
        (register_candidates.N72, "T-533", reports.PROJECT_N72_KEY),
    ],
)
def test_project_house_binds_receipts_to_geometry_instead_of_certificate_bytes(
    batch: register_candidates.Batch, result: str, key: str
) -> None:
    n = batch.candidates[0].n
    source = houses.project_candidate_source(result, key)
    raw = register_candidates.certificate_path(batch, n).read_bytes()
    exact = register_candidates.admitted(batch, n, raw + b"\n")
    assert exact == source.certificate(n)
    assert source.jobs(n, exact)["positive"]["n"] == n

    if houses.ADOPTED[n] == result:
        # Exercise the custody control itself so the test covers the restored mutations.
        kind, target, mutate = houses._mutants(n)[1]  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        assert kind == "certificate bytes"
        assert target == register_candidates.certificate_path(batch, n)
        changed = register_candidates.admitted(batch, n, mutate(raw))
    else:
        changed = replace(
            exact,
            poses=(replace(exact.poses[0], x=exact.poses[0].x + 1), *exact.poses[1:]),
        )
    assert changed.side == exact.side
    assert changed.poses[0].x == exact.poses[0].x + 1
    assert changed.poses[1:] == exact.poses[1:]
    with pytest.raises(kernel.ReportError, match="full native deciding input differs"):
        source.jobs(n, changed)


def test_n305_project_house_rebuilds_the_gmp_checked_certificate() -> None:
    source = houses.writable_source("T-342", 305, reports.PROJECT_N305_KEY, algebraic=False)
    assert source is not None
    assert source.rational_backend == "gmp"
    certificate = source.certificate(305)
    assert certificate.side == reports.house_side(source.key, 305)
    assert houses.source_for(305).key == source.key
    expected = houses.expected_house(305)
    assert Fraction(expected["side"]) == certificate.side
    assert expected["source"]["key"] == source.key
    assert expected["certificate"]["result"]["verification_passed"] is True
    assert expected["certificate"]["replay"].endswith("--rational-backend gmp")


@pytest.fixture
def nevska_packet(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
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


def test_nevska_1443_exact_side_and_certificate_agree(nevska_packet: Path) -> None:
    exact = nevska.certificate(304, nevska_packet)
    assert exact.n == 304
    assert len(exact.poses) == 304
    assert exact.side == nevska.EXACT_SIDE_304
    assert nevska.side(304, nevska_packet) == nevska.EXACT_SIDE_304
    assert select_houses.exact_side(nevska.SOURCE_KEY, 304) == nevska.EXACT_SIDE_304


@pytest.mark.parametrize("count", [295, 303, 305, 334])
def test_nevska_1443_undeclared_count_is_refused(nevska_packet: Path, count: int) -> None:
    with pytest.raises(kernel.ReportError, match="does not supply"):
        nevska.certificate(count, nevska_packet)
    with pytest.raises(kernel.ReportError, match="does not supply"):
        nevska.side(count, nevska_packet)


def test_nevska_1443_tampered_sources_manifest_is_refused(nevska_packet: Path) -> None:
    manifest = nevska_packet / nevska.SOURCES_RECORD
    record = json.loads(manifest.read_text(encoding="utf-8"))
    record["attachment"]["sha256"] = "0" * 64
    manifest.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(kernel.ReportError, match="attachment pin disagrees"):
        nevska.certificate(304, nevska_packet)


def test_nevska_1443_tampered_execution_declaration_is_refused(nevska_packet: Path) -> None:
    exact = nevska.certificate(304, nevska_packet)
    exec_path = nevska_packet / nevska.execution_rel(304)
    record = json.loads(exec_path.read_text(encoding="utf-8"))
    record["rational_backend"] = "fraction"
    exec_path.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(kernel.ReportError, match="completed native GMP execution"):
        nevska.jobs(304, exact, nevska_packet)


def test_nevska_1443_native_gmp_jobs_and_house_contract(
    nevska_packet: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    exact = nevska.certificate(304, nevska_packet)
    replayed = nevska.jobs(304, exact, nevska_packet)
    assert set(replayed) == set(kernel.JOBS)
    assert replayed["positive"]["exact_verify"]["verification_passed"] is True
    assert replayed["positive"]["independent"]["verification_passed"] is True
    assert replayed["duplicate-square-overlap"]["exact_verify"]["verification_passed"] is False
    outside = replayed["square-translated-outside-container"]["exact_verify"]
    assert outside["verification_passed"] is False

    source = nevska.house_source("T-575", nevska_packet)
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


def test_nevska_1443_committed_packet_has_no_retained_data_problems() -> None:
    assert retained_data.check_packet(nevska.PACKET) == []
