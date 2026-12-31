"""Static scan of every .lean file of Hakkush-07/square-packing at one pin, read as text.

Counts, after removing comments and string literals, the tokens that could let a Lean
development claim more than its kernel checked, lists every `set_option`, and reports
three scopes: the whole tree, the import closure of `SquarePacking.SquareCovering`
(from r1535_closure.py), and the 335 files of the covering development itself. For the
closure it lists each hit of an escape token with file and line.

A scan of the text is a filter, not a proof: what decides is `#print axioms` on the
built library and the kernel replay, which the packet records separately.

Usage: python3 -I r1535_scan.py SOURCE_ROOT PIN CLOSURE_JSON > scan.json
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ESCAPE = [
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
    "skipKernelTC",
    "run_cmd",
    "run_elab",
    "run_meta",
    "#eval",
    "elab",
    "elab_rules",
    "macro",
    "macro_rules",
    "syntax",
    "notation",
    "infixl",
    "infixr",
    "infix",
    "prefix",
    "postfix",
    "initialize",
    "builtin_initialize",
    "declare_syntax_cat",
    "+native",
    "unseal",
    "irreducible_def",
    "simproc",
    "register_option",
    "attribute [-",
]
INFO = [
    "instance",
    "private",
    "local notation",
    "scoped notation",
    "set_option",
    "decide",
    "bv_decide",
    "norm_num",
    "import all",
    "@[expose]",
    "noncomputable",
]
SRC = (
    ("", "SquarePacking"),
    ("vendor/evand", "Sqpack"),
    ("vendor/evand/above-int", "AboveInt"),
    ("vendor/lin", "CenteredMaximal"),
)


def strip(text: str) -> str:
    """Remove nested block comments, line comments and string literals, keeping newlines."""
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
                if text[i] == "\n":
                    out.append("\n")
                i += 2 if text[i] == "\\" else 1
            i += 1
            out.append('""')
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def pattern(token: str) -> re.Pattern[str]:
    if re.fullmatch(r"[A-Za-z_]+", token):
        return re.compile(rf"(?<![A-Za-z0-9_.'!?«]){re.escape(token)}(?![A-Za-z0-9_'!?»])")
    return re.compile(re.escape(token))


def module_path(root: Path, mod: str) -> str | None:
    rel = Path(*mod.split(".")).with_suffix(".lean")
    for src, _ in SRC:
        if (root / src / rel).is_file():
            return (Path(src) / rel).as_posix()
    return None


def main() -> int:
    root, pin, closure_file = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    closure_mods = json.loads(closure_file.read_text(encoding="utf-8"))["module_list"]
    closure = {p for m in closure_mods if (p := module_path(root, m))}
    pats = {t: pattern(t) for t in ESCAPE + INFO}
    scopes = {
        "whole_tree": None,
        "squarecovering_closure": closure,
        "squarecovering_files": None,
    }
    acc = {
        s: {
            "files": 0,
            "lines": 0,
            "escape": dict.fromkeys(ESCAPE, 0),
            "info": dict.fromkeys(INFO, 0),
            "set_option": {},
            "module_header": 0,
        }
        for s in scopes
    }
    hits: list[dict[str, object]] = []
    raw = dict.fromkeys(("sorry", "axiom", "native_decide"), 0)
    for path in sorted(root.rglob("*.lean")):
        rel = path.relative_to(root).as_posix()
        if rel.startswith((".lake/", ".git/")):
            continue
        text = path.read_text(encoding="utf-8")
        code = strip(text)
        mine = ["whole_tree"]
        if rel in closure:
            mine.append("squarecovering_closure")
        if rel == "SquarePacking/SquareCovering.lean" or rel.startswith(
            "SquarePacking/SquareCovering/"
        ):
            mine.append("squarecovering_files")
        first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
        counts = {t: len(p.findall(code)) for t, p in pats.items()}
        options = re.findall(r"set_option\s+(\S+)\s+(\S+)", code)
        for s in mine:
            a = acc[s]
            a["files"] += 1
            a["lines"] += text.count("\n")
            a["module_header"] += first == "module"
            for t in ESCAPE:
                a["escape"][t] += counts[t]
            for t in INFO:
                a["info"][t] += counts[t]
            for k, v in options:
                a["set_option"][f"{k} {v}"] = a["set_option"].get(f"{k} {v}", 0) + 1
        for t in raw:
            raw[t] += len(pats[t].findall(text))
        if rel in closure:
            for no, line in enumerate(code.split("\n"), 1):
                hits.extend(
                    {"token": t, "file": rel, "line": no, "text": line.strip()[:160]}
                    for t in ESCAPE
                    if pats[t].search(line)
                )
    for a in acc.values():
        a["escape_total"] = sum(a["escape"].values())
        a["escape"] = {k: v for k, v in a["escape"].items() if v}
        a["set_option"] = dict(sorted(a["set_option"].items()))
    json.dump(
        {
            "pin": pin,
            "escape_tokens": ESCAPE,
            "scopes": acc,
            "whole_tree_hits_with_comments_and_strings_kept": raw,
            "closure_escape_hits": hits,
        },
        sys.stdout,
        indent=1,
        ensure_ascii=False,
    )
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
