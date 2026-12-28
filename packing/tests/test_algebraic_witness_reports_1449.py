"""OR-18 pinned-only algebraic witness custody and house contract for issue 1449 (n = 295)."""

from __future__ import annotations

import json
import lzma

from devtools import algebraic_witness_reports as fields
from devtools import exact_sides, retained_data, select_houses
from devtools import upper_bound_houses as houses
from devtools import upper_bound_reports as reports
from sqpack.witness import validate_witness_document, witness_envelope

PACKET_NAME = "de-winter-1449-n295-upper-2026-12-25"
SOURCE_KEY = "[de Winter issue 1449 n295 2026-12-25]"


def test_issue_1449_packet_has_zero_upstream_source_bytes_and_valid_fact() -> None:
    packet = reports.packet_path(PACKET_NAME)
    assert not (packet / "source").exists()
    assert retained_data.check_packet(packet) == []
    facts = fields.read_facts(packet, {295})
    assert list(facts) == [295]
    witness = facts[295]
    assert witness["n"] == 295
    assert len(witness["squares"]) == 295
    assert witness["claim"]["coordinate_provenance"] == "reported"


def test_issue_1449_exact_selection_and_quadratic_side() -> None:
    assert select_houses.algebraic_counts(SOURCE_KEY) == frozenset({295})
    side = select_houses.exact_side(SOURCE_KEY, 295)
    assert isinstance(side, exact_sides.Algebraic)
    assert exact_sides.form(side) == "(17+13*sqrt(2))/2"
    assert exact_sides.ceiling(side, 16) == "17.6923881554251179"
    assert exact_sides.ceiling(side, 12) == "17.692388155426"


def test_issue_1449_native_jobs_and_house_contract() -> None:
    packet = reports.packet_path(PACKET_NAME)
    witness = fields.read_facts(packet, {295})[295]
    record = json.loads(lzma.decompress(fields.receipt_path(packet, 295).read_bytes()))
    jobs = {row["control"]: row for row in record["cases"]}
    assert set(jobs) == set(fields.JOBS)
    for name, job in jobs.items():
        fields.validate_job(job, witness, name)
        assert job[fields.ROUTE]["pairs_tested"] == 43365
        assert job[fields.ROUTE]["verification_passed"] is (name == "positive")
    house = houses.expected_house(295)
    assert house["id"] == "W-known-best-n295"
    assert house["certificate"]["kind"] == "exact-number-field-sat"
    assert house["source"]["key"] == SOURCE_KEY
    assert (
        validate_witness_document(
            witness_envelope(house, schema="witness.schema.yaml"),
            path=fields.WITNESS_SCHEMA,
            fallback_schema=fields.WITNESS_SCHEMA,
        )
        == house
    )
