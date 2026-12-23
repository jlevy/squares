#!/usr/bin/env python3
"""A claim-carrying copy of the #1278 witness at 707, for the two maintained tools.

Written by lane-r1390 before any program of the source of issue 1390 was opened. The
latest #1278 witness at 707 (`pinwheels_dec16/witnesses/n0707.yaml` of
JoostdeWinter/square-packing) has no `claim` block, which this repository's schema
requires, so `devtools.contraction_margin` and `devtools.measure_identity` cannot read it
as submitted. The review of #1278 read a copy with its own claim block added and pinned
that copy's digest in `out/pass2/derived-digests.json` of its packet. This program
writes the same kind of copy: the source document re-serialized as JSON with that
review's claim block added and nothing else changed. It checks the source's SHA-256
first and that the copy equals the source apart from the added block, and it reports
whether the copy's digest is the one the #1278 review pinned. It decides nothing.

    python3 -I r1390_derive.py SOURCE_YAML OUT_YAML RECEIPT_JSON
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

SOURCE_SHA256 = "26e6f682825e3c25c325a0ee11fdd59b597e8d712c72cd11342bb768e7708f4c"
PINNED_DERIVED_SHA256 = "dc8e70369053e1451b8eebd81e4af1d3e66f21d9c960b364cc4a017c4ef5781b"
REVIEW_CLAIM = {
    "coordinate_provenance": "reported",
    "method": "exact-algebraic",
    "limitations": "Claim block added by the stage 4 review of issue 1278; the file has none.",
}


def main() -> int:
    source, target, receipt = (Path(arg) for arg in sys.argv[1:4])
    data = source.read_bytes()
    found = hashlib.sha256(data).hexdigest()
    if found != SOURCE_SHA256:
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
        "program": "r1390_derive.py",
        "source_file": "pinwheels_dec16/witnesses/n0707.yaml",
        "source_sha256": found,
        "source_bytes": len(data),
        "claim_block_added": not had_claim,
        "identical_to_source_apart_from_added_claim": again == json.loads(data),
        "derived_sha256": derived,
        "derived_bytes": len(text.encode("utf-8")),
        "derived_sha256_pinned_by_the_1278_review": PINNED_DERIVED_SHA256,
        "same_copy_as_the_1278_review_read": derived == PINNED_DERIVED_SHA256,
        "note": "The copy is not retained (OR-18).",
    }
    receipt.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(payload) + "\n")
    return 0 if payload["identical_to_source_apart_from_added_claim"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
