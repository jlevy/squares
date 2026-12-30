"""Static scan of every .lean file of lixc21/square-packing at one pin, read as text.

Counts the tokens that could let a Lean development claim more than its kernel checked,
after removing comments and string literals, and lists every `set_option`. It also
writes the file inventory (bytes, lines, SHA-256) of the whole tree.

A scan of the text is a filter, not a proof: what decides is `#print axioms` on the
built library, which the packet records separately.

Usage: python -I r1506b_scan.py SOURCE_ROOT PIN > scan.json
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

TOKENS = [
    "sorry",
    "admit",
    "axiom",
    "native_decide",
    "unsafe",
    "implemented_by",
    "extern",
    "opaque",
    "partial",
    "csimp",
    "ofReduceBool",
    "reduceBool",
    "trustCompiler",
    "Lean.ofReduceBool",
    "debug.skipKernelTC",
    "skipKernelTC",
    "run_cmd",
    "run_elab",
    "run_meta",
    "#eval",
    "elab",
    "macro",
    "syntax",
    "notation",
    "initialize",
    "builtin_initialize",
    "declare_syntax_cat",
    "open Lean",
    "import Lean",
    "IO.",
    "System.",
    "decide +native",
    "+native",
    "attribute [-",
    "local instance",
    "instance",
    "private",
    "#guard_msgs",
    "#print axioms",
]


def strip(text: str) -> str:
    """Remove nested block comments, line comments and string literals."""
    out: list[str] = []
    i, n, depth = 0, len(text), 0
    while i < n:
        two = text[i : i + 2]
        if depth:
            if two == "/-":
                depth += 1
                i += 2
            elif two == "-/":
                depth -= 1
                i += 2
            else:
                if text[i] == "\n":
                    out.append("\n")
                i += 1
        elif two == "/-":
            depth = 1
            i += 2
        elif two == "--":
            while i < n and text[i] != "\n":
                i += 1
        elif text[i] == '"':
            i += 1
            while i < n and text[i] != '"':
                i += 2 if text[i] == "\\" else 1
            i += 1
            out.append('""')
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def count(token: str, code: str) -> int:
    if re.fullmatch(r"[A-Za-z_]+", token):
        return len(re.findall(rf"(?<![A-Za-z0-9_.'!?]){re.escape(token)}(?![A-Za-z0-9_'!?])", code))
    return code.count(token)


def main() -> int:
    root, pin = Path(sys.argv[1]), sys.argv[2]
    files = sorted(p for p in root.rglob("*") if p.is_file() and ".lake" not in p.parts and ".git" not in p.parts)
    inventory = []
    lean = []
    totals = dict.fromkeys(TOKENS, 0)
    set_options: dict[str, int] = {}
    with_comments = dict.fromkeys(("sorry", "axiom", "native_decide"), 0)
    for path in files:
        data = path.read_bytes()
        rel = path.relative_to(root).as_posix()
        entry = {"path": rel, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        if path.suffix == ".lean":
            text = data.decode("utf-8")
            code = strip(text)
            entry["lines"] = text.count("\n")
            hits = {t: c for t in TOKENS if (c := count(t, code))}
            for token, c in hits.items():
                totals[token] += c
            for token in with_comments:
                with_comments[token] += count(token, text)
            for match in re.finditer(r"set_option\s+(\S+)\s+(\S+)", code):
                key = f"{match.group(1)} {match.group(2)}"
                set_options[key] = set_options.get(key, 0) + 1
            first = next((line.strip() for line in text.splitlines() if line.strip()), "")
            lean.append(
                {
                    "path": rel,
                    "lines": entry["lines"],
                    "module_header": first == "module",
                    "imports": sorted(set(re.findall(r"^(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?(\S+)", code, re.M))),
                    "import_all": len(re.findall(r"^\s*(?:public\s+)?import\s+all\s", code, re.M)),
                    "hits": hits,
                }
            )
        inventory.append(entry)
    escape = [t for t in TOKENS if t not in ("instance", "private", "#guard_msgs", "#print axioms")]
    non_mathlib = sorted(
        {i for f in lean for i in f["imports"] if not i.startswith(("Mathlib", "SquarePacking"))}
    )
    summary = {
        "pin": pin,
        "files": len(inventory),
        "bytes": sum(e["bytes"] for e in inventory),
        "lean_files": len(lean),
        "lean_lines": sum(f["lines"] for f in lean),
        "lean_files_with_module_header": sum(f["module_header"] for f in lean),
        "import_all_lines": sum(f["import_all"] for f in lean),
        "imports_outside_mathlib_and_the_library": non_mathlib,
        "escape_token_hits_in_code": {t: totals[t] for t in escape},
        "escape_token_hits_total": sum(totals[t] for t in escape),
        "counted_for_information": {t: totals[t] for t in ("instance", "private", "#guard_msgs", "#print axioms")},
        "hits_with_comments_and_strings_kept": with_comments,
        "set_option": dict(sorted(set_options.items())),
    }
    out = sys.stdout
    out.write('{"summary": {\n')
    out.write(",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in summary.items()))
    out.write('\n },\n "lean": [\n')
    out.write(",\n".join("  " + json.dumps(f, ensure_ascii=False) for f in lean))
    out.write('\n ],\n "inventory": [\n')
    out.write(",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in inventory))
    out.write("\n ]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
