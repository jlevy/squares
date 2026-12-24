"""Word search over the Lean files of a source tree (lane-r1399, H6 and control K5).

Written after the clean-room freeze.  Every line of every `.lean` file under ROOT is
searched for the words below as whole tokens, comments and strings included, so that a
hit must be read before it is dismissed.  The control K5 plants one line of each word in
memory and requires the search to report all of them.

Usage: python3 -I r1399_words.py ROOT OUT.json
"""

from __future__ import annotations

import json
import os
import re
import sys

WORDS = [
    "native_decide",
    "decide +native",
    "ofReduceBool",
    "reduceBool",
    "trustCompiler",
    "sorry",
    "sorryAx",
    "axiom",
    "unsafe",
    "implemented_by",
    "extern",
    "opaque",
    "partial",
    "csimp",
    "set_option",
    "macro",
    "macro_rules",
    "syntax",
    "elab",
    "elab_rules",
    "initialize",
    "run_cmd",
    "run_meta",
    "#eval",
    "IO",
    "decide +kernel",
    "decide",
    "noncomputable",
    "admit",
    "debug.skipKernelTC",
    "unsafeCast",
    "ptrAddrUnsafe",
    "include_str",
    "readFile",
]


def pattern(word: str) -> re.Pattern[str]:
    return re.compile(r"(?<![A-Za-z0-9_.#])" + re.escape(word) + r"(?![A-Za-z0-9_])")


def search(files: dict[str, list[str]]) -> dict[str, list[tuple[str, int, str]]]:
    hits: dict[str, list[tuple[str, int, str]]] = {w: [] for w in WORDS}
    compiled = {w: pattern(w) for w in WORDS}
    for name in sorted(files):
        for number, line in enumerate(files[name], 1):
            for word, rx in compiled.items():
                if rx.search(line):
                    hits[word].append((name, number, line.strip()[:160]))
    return hits


def main(argv: list[str]) -> int:
    root, out = argv[1], argv[2]
    files: dict[str, list[str]] = {}
    for folder, _dirs, names in os.walk(root):
        if ".lake" in folder.split(os.sep):
            continue
        for name in names:
            if name.endswith(".lean"):
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8") as handle:
                    files[os.path.relpath(path, root)] = handle.read().split("\n")
    hits = search(files)
    planted = search({"planted.lean": [f"x {w} y" for w in WORDS]})
    control = all(len(planted[w]) >= 1 for w in WORDS)
    per_file: dict[str, dict[str, int]] = {}
    for word, rows in hits.items():
        for name, _number, _line in rows:
            per_file.setdefault(name, {}).setdefault(word, 0)
            per_file[name][word] += 1
    result = {
        "lean_files": len(files),
        "lines": sum(len(v) for v in files.values()),
        "counts": {w: len(rows) for w, rows in hits.items()},
        "files_with_native_decide": sorted(n for n, c in per_file.items() if "native_decide" in c),
        "hits": {w: rows for w, rows in hits.items() if w not in {"noncomputable", "decide"}},
        "K5_planted_words_all_found": control,
    }
    with open(out, "w", encoding="utf-8") as handle:
        handle.write(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    sys.stdout.write(json.dumps(result["counts"]) + "\n")
    sys.stdout.write(f"lean files {len(files)}, lines {result['lines']}, K5 {control}\n")
    return 0 if control else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
