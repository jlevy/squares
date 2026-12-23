#!/usr/bin/env python3
"""Word search of the source at the pin for Lean escape hatches (written after reading).

Usage: r1357_tokens.py SRC_DIR OUT.json BRIDGE.lean
Reads every file under SRC_DIR as text, comments left in, and reports each whole-word hit
of a fixed list, the attributes, the instances, the options set, the uses of the two
`decide` forms and the non-ASCII characters of the Lean files by Unicode category. It
also compares the type of the top theorem in `lean/Sq28/Solution.lean` with the copy in
the lane's bridge, character for character.
Standard library only; it runs nothing of the source.
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import re
import sys
import unicodedata

WORDS = [
    "sorry", "sorryAx", "admit", "axiom", "native_decide", "ofReduceBool", "reduceBool",
    "ofReduceNat", "trustCompiler", "implemented_by", "extern", "unsafe", "opaque", "csimp",
    "run_cmd", "run_elab", "initialize", "elab", "macro", "syntax", "notation", "infix",
    "prefix", "postfix", "partial", "unsafeCast", "lcProof", "addDecl", "IO", "meta",
    "evalExpr", "builtin_initialize", "elab_rules", "macro_rules", "declare_syntax_cat",
]  # fmt: skip
MARKS = ["#eval", "#exit", "#reduce", "«", "»"]


def main() -> int:
    src, out, bridge = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    top = (src / "lean/Sq28/Solution.lean").read_text(encoding="utf-8")
    top = top.split("theorem squares_in_squares_28 :\n", 1)[1].split(" :=\n  Original.statement_of_least", 1)[0]
    copy = bridge.read_text(encoding="utf-8")
    copy = copy.split("def SourceStatement : Prop :=\n", 1)[1].split("\n\n/-- The source's tile", 1)[0]
    files = sorted(p for p in src.rglob("*") if p.is_file())
    lean = [p for p in files if p.suffix == ".lean"]
    hits: dict[str, list[str]] = {}
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), 1):
            for w in WORDS:
                if re.search(rf"(?<![A-Za-z0-9_.']){re.escape(w)}(?![A-Za-z0-9_'])", line):
                    hits.setdefault(w, []).append(f"{p.relative_to(src)}:{n}")
            for m in MARKS:
                if m in line:
                    hits.setdefault(m, []).append(f"{p.relative_to(src)}:{n}")
    text = {p: p.read_text(encoding="utf-8") for p in lean}
    joined = "\n".join(text.values())
    chars = Counter(c for c in joined if ord(c) > 126)
    result = {
        "program": "r1357_tokens.py",
        "files": len(files),
        "top_statement_characters": len(top),
        "top_statement_equals_the_copy_in_the_bridge": top == copy,
        "lean_files": len(lean),
        "hits_in_lean_files": {w: [h for h in v if h.split(":")[0].endswith(".lean")] for w, v in hits.items()},
        "hits_in_other_files": {w: len([h for h in v if not h.split(":")[0].endswith(".lean")]) for w, v in hits.items()},
        "attributes": dict(Counter(re.findall(r"@\[[^\]]*\]", joined))),
        "instances": sum(len(re.findall(r"^\s*(?:private |scoped |local )?instance\b", t, re.M)) for t in text.values()),
        "options": dict(Counter(re.findall(r"set_option\s+(\S+)", joined))),
        "decide_native": {
            "uses": len(re.findall(r"decide \+native", joined)),
            "files": sorted(str(p.relative_to(src)) for p, t in text.items() if "decide +native" in t),
        },
        "decide_kernel": {
            "uses": len(re.findall(r"decide \+kernel", joined)),
            "in_tests": sum(len(re.findall(r"decide \+kernel", t)) for p, t in text.items() if "tests" in p.parts),
        },
        "non_ascii_characters_in_lean_files": len(chars),
        "their_unicode_categories": dict(Counter(unicodedata.category(c) for c in chars)),
    }
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    brief = {k: v for k, v in result.items() if k not in ("decide_native",)}
    print(json.dumps(brief, indent=1, ensure_ascii=False))
    print(len(result["decide_native"]["files"]), "files with decide +native")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
