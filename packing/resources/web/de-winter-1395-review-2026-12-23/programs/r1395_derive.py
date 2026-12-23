#!/usr/bin/env python3
"""Claim-carrying copies of two #1278 witnesses, for the two maintained tools.

Written by lane-r1395 before any program of the source of issue 1395 was opened, after
r1390_derive.py of the cubres-1390-review-2026-12-23 packet, which does the same for one
file. The #1278 witnesses at 556 and 999 (`pinwheels_dec16/witnesses/n0556.yaml` and
`n0999.yaml` of JoostdeWinter/square-packing) have no `claim` block, which this
repository's schema requires, so `devtools.contraction_margin` and
`devtools.measure_identity` cannot read them as submitted. The review of #1278 read
copies with its own claim block added and pinned their digests in
`out/derived-digests.json` (556) and `out/pass3/derived-digests.json` (999) of its
packet. This program writes the same kind of copy: the source document re-serialized as
JSON with that review's claim block added and nothing else changed. It checks the
source's SHA-256 first and that the copy equals the source apart from the added block,
and it reports whether the copy's digest is the one the #1278 review pinned. It decides
nothing.

    python3 -I r1395_derive.py COUNT SOURCE_YAML OUT_YAML RECEIPT_JSON
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

PINS = {
    556: (
        "pinwheels_dec16/witnesses/n0556.yaml",
        "c25c4236eb31a24dce9979b92702ae44b7a9becb9bcccf97d62bccd284140297",
        "ad42df9d1e643060dc32d0215f79fbc5d009545623244fee1c5e801e7059c896",
    ),
    999: (
        "pinwheels_dec16/witnesses/n0999.yaml",
        "c6416298c7da044ea3ef8f417a9f81de58427ba2e4d7e5b0fee339251c750e80",
        "c5f985d866498a992c6f4baddbafb6998ba623a3d905aa1114d190812623f9f1",
    ),
}
REVIEW_CLAIM = {
    "coordinate_provenance": "reported",
    "method": "exact-algebraic",
    "limitations": "Claim block added by the stage 4 review of issue 1278; the file has none.",
}


def main() -> int:
    count = int(sys.argv[1])
    source, target, receipt = (Path(arg) for arg in sys.argv[2:5])
    name, source_pin, derived_pin = PINS[count]
    data = source.read_bytes()
    found = hashlib.sha256(data).hexdigest()
    if found != source_pin:
        sys.stderr.write(f"source digest {found} is not the pinned one\n")
        return 1
    document = json.loads(data)
    had_claim = "claim" in document["witness"]
    if not had_claim:
        document["witness"]["claim"] = dict(REVIEW_CLAIM)
    text = json.dumps(document)
    target.write_text(text, encoding="utf-8")
    again = json.loads(text)
    if not had_claim:
        del again["witness"]["claim"]
    derived = hashlib.sha256(text.encode("utf-8")).hexdigest()
    payload = {
        "program": "r1395_derive.py",
        "n": count,
        "source_file": name,
        "source_sha256": found,
        "source_bytes": len(data),
        "claim_block_added": not had_claim,
        "identical_to_source_apart_from_added_claim": again == json.loads(data),
        "derived_sha256": derived,
        "derived_bytes": len(text.encode("utf-8")),
        "derived_sha256_pinned_by_the_1278_review": derived_pin,
        "same_copy_as_the_1278_review_read": derived == derived_pin,
        "note": "The copy is not retained (OR-18).",
    }
    receipt.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(payload) + "\n")
    return 0 if payload["identical_to_source_apart_from_added_claim"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
