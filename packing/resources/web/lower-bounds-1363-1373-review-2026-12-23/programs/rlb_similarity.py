"""Measure how much of one C++ source reappears in another, ignoring names and comments.

Written after both sources were opened, to put a number on finding F2. Comments are
removed, every identifier that is not a C++ keyword of the short list below becomes the
single token ID, numbers and punctuation are kept, and the two token streams are aligned
with difflib. The output counts the common runs of at least RUN tokens. It also lists the
integer literals of five or more digits that both files contain.

    python3 -I rlb_similarity.py FIRST.cpp SECOND.cpp [RUN]
"""

from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

KEYWORDS = frozenset(
    "for if else while return int bool const constexpr struct void auto static inline "
    "using break continue".split()
)


def tokens(text: str) -> list[str]:
    text = re.sub(r"//.*", "", text)
    raw = re.findall(r"[A-Za-z_]\w*|\d+|[^\sA-Za-z_\d]", text)
    return [t if (t in KEYWORDS or not re.match(r"[A-Za-z_]", t)) else "ID" for t in raw]


def main() -> int:
    first, second = (Path(p).read_text(encoding="utf-8") for p in sys.argv[1:3])
    run = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    a, b = tokens(first), tokens(second)
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    blocks = [m for m in matcher.get_matching_blocks() if m.size >= run]
    big = sorted(
        set(re.findall(r"\b\d{5,}\b", re.sub(r"//.*", "", first)))
        & set(re.findall(r"\b\d{5,}\b", re.sub(r"//.*", "", second))),
        key=int,
    )
    out = {
        "tokens_first": len(a),
        "tokens_second": len(b),
        "difflib_ratio": round(matcher.ratio(), 3),
        "run_length": run,
        "common_runs": len(blocks),
        "tokens_in_common_runs": sum(m.size for m in blocks),
        "longest_common_run": max((m.size for m in blocks), default=0),
        "shared_integer_literals_of_5_or_more_digits": big,
    }
    sys.stdout.write(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
