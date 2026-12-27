"""The reader of Ender Bailey's packing of 72 squares (#1467) and its packet (think-l4w2).

The source, ender-bailey/square-packing-results at 50b18cd, states its certificate in a
JSON format of its own, ``square-packing-certificate/1``: ``format``, ``n``, ``side`` and
``squares`` of ``{x, y, t}`` rational strings, centres in ``[0, S]^2`` and
``t = tan(theta/2)``, with an optional ``meta`` of strings. ``bailey-cert-json`` reads it,
and these tests hold the adapter to what it accepts, each field and value it refuses and
the byte ceiling it reads under. The packet's tests hold that the declaration names the
source's own retained ``n072/n072.cert.json``, not the stage 4 review's admitted witness
copy, that its exact side is the issue's fraction and rounds up to the issue's print, that
the house reader the register's key names rebuilds it, and that the retained sharp
controls, which the lane's packet program wrote in the maintained module's format, are the
ones the maintained command decides again. Every test reads the packet only; none needs
the network, and no source program runs.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from fractions import Fraction
from typing import Any

import pytest

from devtools import evand_arrangement_reports as kernel
from devtools import evand_exact_certificates as legacy
from devtools import select_houses as select
from devtools import upper_bound_reports as reports
from devtools import upper_bound_sharp_controls as sharp

NAME = "bailey-1467-n72-upper-2026-12-26"
KEY = "[Bailey issue 1467 n72 2026-12-26]"
N = 72
SIDE = Fraction(89995628635800467964949993500516855554773, 10**40)
PRINTED = "8.999562863581"
SOURCE = f"packing/resources/web/{NAME}/source/n072/n072.cert.json"

#: Evan Daniel's text form of a two-square packing, and the same packing in Bailey's format.
EVAND = "2 3\n1 1 0\n2 2 1/3\n"
BAILEY: dict[str, Any] = {
    "format": reports.BAILEY_FORMAT,
    "n": 2,
    "side": "3",
    "squares": [{"x": "1", "y": "1", "t": "0"}, {"x": "2", "y": "2", "t": "1/3"}],
    "meta": {"method": "two squares on the diagonal"},
}


def _bytes(value: Mapping[str, Any]) -> bytes:
    return json.dumps(value).encode()


def _square(**change: object) -> list[dict[str, object]]:
    return [BAILEY["squares"][0], {**BAILEY["squares"][1], **change}]


def _without(key: str) -> dict[str, Any]:
    return {name: value for name, value in BAILEY.items() if name != key}


# --------------------------------------------------------------------------- the adapter


def test_the_adapter_reads_the_packing_evand_cert_reads() -> None:
    expected = legacy.parse(EVAND, expected_n=2)
    certificate = reports.parse_certificate(_bytes(BAILEY), 2, "bailey-cert-json")
    assert certificate == expected
    # The basis is exactly ((1 - t^2) / (1 + t^2), 2t / (1 + t^2)), so the corners are
    # exactly rational: t = 1/3 is the rotation (4/5, 3/5).
    assert certificate.poses[1].basis == (Fraction(4, 5), Fraction(3, 5))
    # `meta` is the source's prose, read and not believed: absent, empty or changed, the
    # packing read is the same.
    for meta in ({}, {"method": "another account"}, {"a": "", "b": "c"}):
        changed = {**BAILEY, "meta": meta}
        assert reports.parse_certificate(_bytes(changed), 2, "bailey-cert-json") == expected
    assert (
        reports.parse_certificate(_bytes(_without("meta")), 2, "bailey-cert-json") == expected
    )


@pytest.mark.parametrize(
    ("value", "message"),
    [
        (_without("format"), "known fields"),
        (_without("side"), "known fields"),
        (_without("n"), "count differs"),
        (_without("squares"), "squares must be a list"),
        ({**BAILEY, "note": "x"}, "known fields"),
        ({**BAILEY, "s_exact": "3"}, "known fields"),
        ({**BAILEY, "format": "square-packing-certificate/2"}, "known fields"),
        ({**BAILEY, "format": "square-packing-certificate"}, "known fields"),
        ({**BAILEY, "format": 1}, "known fields"),
        ({**BAILEY, "meta": "two squares"}, "known fields"),
        ({**BAILEY, "meta": ["two squares"]}, "known fields"),
        ({**BAILEY, "meta": None}, "known fields"),
        ({**BAILEY, "meta": {"method": 2}}, "known fields"),
        ({**BAILEY, "meta": {"method": {"a": "b"}}}, "known fields"),
        ({**BAILEY, "meta": {"method": None}}, "known fields"),
        ({**BAILEY, "n": 3}, "count differs"),
        ({**BAILEY, "n": "2"}, "count differs"),
        ({**BAILEY, "n": True}, "count differs"),
        ({**BAILEY, "n": 2.0}, "count differs"),
        ({**BAILEY, "squares": {"1": BAILEY["squares"][0]}}, "squares must be a list"),
        ({**BAILEY, "squares": [*BAILEY["squares"], BAILEY["squares"][0]]}, "3 squares"),
        ({**BAILEY, "squares": BAILEY["squares"][:1]}, "1 squares"),
        ({**BAILEY, "squares": [BAILEY["squares"][0], ["2", "2", "1/3"]]}, "x, y and t"),
        ({**BAILEY, "squares": [BAILEY["squares"][0], {"x": "2", "y": "2"}]}, "x, y and t"),
        ({**BAILEY, "squares": _square(id="2")}, "x, y and t"),
        ({**BAILEY, "squares": _square(cx="2")}, "x, y and t"),
        ({**BAILEY, "squares": _square(x=2)}, "rational string"),
        ({**BAILEY, "squares": _square(t=0.25)}, "rational string"),
        ({**BAILEY, "squares": _square(t=None)}, "rational string"),
        ({**BAILEY, "squares": _square(x="2.0")}, "rational string"),
        ({**BAILEY, "squares": _square(y="2e0")}, "rational string"),
        ({**BAILEY, "squares": _square(t="1/0")}, "rational string"),
        ({**BAILEY, "squares": _square(t="1/-3")}, "rational string"),
        ({**BAILEY, "squares": _square(t="+1/3")}, "rational string"),
        ({**BAILEY, "squares": _square(t=" 1/3")}, "rational string"),
        ({**BAILEY, "squares": _square(t="0x1")}, "rational string"),
        ({**BAILEY, "side": 3}, "rational string"),
        ({**BAILEY, "side": "3.0"}, "rational string"),
        ({**BAILEY, "side": "0"}, "positive"),
        ({**BAILEY, "side": "-3"}, "positive"),
        ({**BAILEY, "side": "1" * (reports.MAX_LITERAL_CHARS + 1)}, "rational string"),
        (
            {**BAILEY, "squares": _square(x="1" * (reports.MAX_INTEGER_DIGITS + 1))},
            "integer part longer",
        ),
    ],
)
def test_the_adapter_refuses_what_its_format_does_not_state(
    value: Mapping[str, Any], message: str
) -> None:
    with pytest.raises(reports.ReportError, match=message):
        reports.parse_certificate(_bytes(value), 2, "bailey-cert-json")


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        (b"[]", "a JSON object"),
        (b'"square-packing-certificate/1"', "a JSON object"),
        (b'{"format": "square-packing-certificate/1"', "invalid certificate JSON"),
        (_bytes(BAILEY).replace(b'"n": 2', b'"n": 2, "n": 2'), "duplicate JSON key"),
        (_bytes(BAILEY).replace(b'"t": "0"', b'"t": "0", "t": "0"'), "duplicate JSON key"),
        (b"\xff\xfe", "UTF-8"),
    ],
)
def test_the_adapter_refuses_bytes_that_are_no_json_object(raw: bytes, message: str) -> None:
    with pytest.raises(reports.ReportError, match=message):
        reports.parse_certificate(raw, 2, "bailey-cert-json")


def test_the_adapter_reads_no_options() -> None:
    with pytest.raises(reports.ReportError, match="reads no options"):
        reports.parse_certificate(_bytes(BAILEY), 2, "bailey-cert-json", {"dilation": "1"})


def test_the_adapter_reads_within_the_byte_ceiling(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = _bytes(BAILEY)
    monkeypatch.setattr(reports, "MAX_SOURCE_BYTES", len(raw))
    assert reports.parse_certificate(raw, 2, "bailey-cert-json").side == 3
    monkeypatch.setattr(reports, "MAX_SOURCE_BYTES", len(raw) - 1)
    with pytest.raises(reports.ReportError, match="byte ceiling"):
        reports.parse_certificate(raw, 2, "bailey-cert-json")


# --------------------------------------------------------------------------- the packet


def test_the_declaration_reads_the_sources_own_certificate() -> None:
    """The row is the source's retained JSON, read from its own file by the new adapter.

    No pinned file is read from another packet's copy, so `_upstream` cannot read the row
    from elsewhere. The source's corner witness is no same-packing file: the maintained
    corner reader refuses it as published.
    """
    packet = reports.packet_path(NAME)
    declaration = reports.load_declaration(packet)
    assert declaration["source_key"] == KEY
    assert declaration["issue"] == "https://github.com/jlevy/squares/issues/1467"
    assert (declaration["requested"], declaration["replayed"]) == ([N], [N])
    (row,) = declaration["certificates"]
    assert dict(row) == {
        "n": N,
        "path": "n072/n072.cert.json",
        "format": "bailey-cert-json",
        "offered": PRINTED,
        "first_committed": "2026-12-26T19:08:33Z",
    }
    record = reports.acquisition(packet)
    assert f"{record['archived_path']}/{row['path']}" == SOURCE
    assert reports.packet_path(NAME) / "source" / row["path"] == reports.REPO / SOURCE
    assert reports._twins(record) == {}  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert reports.read_facts(packet)[N] == reports.parse_certificate(
        (reports.REPO / SOURCE).read_bytes(), N, "bailey-cert-json"
    )
    witness = (reports.REPO / SOURCE).with_name("n072_witness.yaml").read_bytes()
    with pytest.raises(reports.ReportError, match="as its schema"):
        reports.parse_certificate(witness, N, "witness-corners")
    (house,) = declaration["houses"]
    assert (house["n"], house["reader"], house["verified_value"]) == (N, "grid", "9")
    assert declaration["pending"] == []


def test_the_exact_side_is_the_issues_fraction_and_rounds_up_to_its_print() -> None:
    (certificate,) = reports.read_facts(reports.packet_path(NAME)).values()
    assert certificate.n == len(certificate.poses) == N
    assert certificate.side == SIDE
    assert legacy.ceiling_decimal(SIDE, 12) == PRINTED
    # 33 of the 72 squares are turned, 32 by more than a degree and one by under 10^-3
    # degrees, as the packet's README and the bibliography say. A pose's t is the tangent
    # of half its turn. 873/10^5 is above tan 0.5 degrees, so |t| > 873/10^5 is a turn of
    # more than a degree; 87/10^7 is below tan(5 * 10^-4 degrees), so |t| < 87/10^7 is a
    # turn of under 10^-3 degrees.
    turned = [abs(pose.t) for pose in certificate.poses if pose.t != 0]
    assert len(turned) == 33
    assert sum(t > Fraction(873, 10**5) for t in turned) == 32
    assert sum(t < Fraction(87, 10**7) for t in turned) == 1
    assert f"{float(reports.grid_side(N) - SIDE):.12e}" == "4.371364199532e-04"


def test_the_register_key_reads_the_side_through_its_house_reader() -> None:
    assert reports.HOUSES[KEY](N) == SIDE
    assert reports.house_side(KEY, N) == SIDE
    assert reports.import_packet(KEY) == reports.packet_path(NAME)
    assert select.exact_side(KEY, N) == SIDE


def test_the_retained_sharp_controls_are_the_maintained_modules() -> None:
    packet = reports.packet_path(NAME)
    record = json.loads((packet / "receipts/sharp-controls.json").read_text(encoding="utf-8"))
    assert record["format"] == sharp.FORMAT
    assert (record["packet"], record["n"], record["certificate"]) == (NAME, N, SOURCE)
    assert Fraction(record["side"]) == SIDE
    assert record["epsilon"] == str(kernel.SHARP_EPSILON)
    assert record["routes"] == list(kernel.ROUTES)
    assert record["all_as_expected"] is True
    assert len(record["controls"]) == 11
    assert {row["control"] for row in record["controls"]} == set(sharp.CONTROLS)
    assert all(row["as_expected"] is True for row in record["controls"])


# Measured on 27 December 2026 at 13.6 s of wall from the command line and 16.1 s in
# pytest, above the per-test ceiling: the six controls decided again on both routes in
# Fraction arithmetic.
@pytest.mark.slow
def test_the_maintained_command_decides_the_retained_sharp_controls_again() -> None:
    assert sharp.run(reports.packet_path(NAME), None, check=True) == {N: True}
