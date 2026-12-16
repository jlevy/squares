"""R3 of review lane r1297: count trust-relevant tokens in Lean files.

Clean-room, standard library only, written before any file of the reviewed source was
opened. It reads `.lean` files under a directory (blobs written there with `git show`),
removes comments (`--` lines and nested `/- -/` blocks) and string literals, and counts,
per file and in total:

- the escape tokens of `TOKENS`, which include those `devtools.lean_closure` counts and
  the ones it lacks (`admit`, `partial`, `opaque`, `sorryAx`, custom syntax and
  elaborators, evaluation commands);
- a census of `set_option` keys;
- every imported module name; and
- physical lines, non-blank lines and bytes.

It decides nothing about soundness. A count is not a parse: a token inside an identifier
such as `partial_sum` is excluded by word boundaries, and a hit is reported, never judged.

Usage: `python3 r1297_lean_scan.py DIRECTORY [OUT.json]`.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

TOKENS = {
    "sorry": r"\bsorry\b",
    "admit": r"\badmit\b",
    "axiom": r"^\s*(?:private\s+|protected\s+)?axiom\b",
    "native_decide": r"\bnative_decide\b",
    "+native": r"\+native\b",
    "native := true": r"\bnative\s*:=\s*true\b",
    "ofReduceBool": r"\bofReduce(?:Bool|Nat)\b",
    "reduceBool": r"\breduce(?:Bool|Nat)\b",
    "trustCompiler": r"\btrustCompiler\b",
    "implemented_by": r"\bimplemented_by\b",
    "extern": r"@\[\s*extern\b|\bextern\s+\"",
    "unsafe": r"\bunsafe\b",
    "partial": r"^\s*(?:private\s+|protected\s+)?partial\s+def\b",
    "opaque": r"^\s*(?:private\s+|protected\s+)?opaque\b",
    "sorryAx": r"\bsorryAx\b",
    "skipKernelTC": r"debug\.skipKernelTC",
    "elab": r"^\s*(?:scoped\s+|local\s+)?elab(?:_rules)?\b",
    "macro": r"^\s*(?:scoped\s+|local\s+)?macro(?:_rules)?\b",
    "syntax": r"^\s*(?:scoped\s+|local\s+)?(?:syntax|declare_syntax_cat)\b",
    "notation": r"^\s*(?:scoped\s+|local\s+)?(?:notation|infix[lr]?|prefix|postfix)\b",
    "run_cmd": r"\brun_(?:cmd|elab|meta)\b",
    "#eval": r"#eval\b",
    "initialize": r"^\s*(?:builtin_)?initialize\b",
    "instance": r"^\s*(?:scoped\s+|local\s+|private\s+)?(?:noncomputable\s+)?instance\b",
    "Classical.choose": r"\bClassical\.(?:choose|epsilon|some)\b",
    "decide": r"\bdecide\b",
}
_SET_OPTION = re.compile(r"\bset_option\s+([A-Za-z_][A-Za-z0-9_.]*)\s+(\S+)")
_IMPORT = re.compile(
    r"^(?:(?:public|private)\s+)?(?:meta\s+)?import\s+(?:all\s+)?(.+)$", re.MULTILINE
)


def strip(text: str) -> str:
    """Lean source without comments and with every string literal emptied."""
    out: list[str] = []
    depth, i, n = 0, 0, len(text)
    while i < n:
        pair = text[i : i + 2]
        if pair == "/-":
            depth, i = depth + 1, i + 2
        elif depth and pair == "-/":
            depth, i = depth - 1, i + 2
        elif depth:
            if text[i] == "\n":
                out.append("\n")
            i += 1
        elif pair == "--":
            end = text.find("\n", i)
            i = n if end < 0 else end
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


def scan_text(text: str) -> dict[str, Any]:
    code = strip(text)
    counts = {
        name: len(re.findall(pattern, code, flags=re.MULTILINE))
        for name, pattern in TOKENS.items()
    }
    options = Counter(f"{k} {v}" for k, v in _SET_OPTION.findall(code))
    imports = [name for line in _IMPORT.findall(code) for name in line.split()]
    return {
        "tokens": {k: v for k, v in counts.items() if v},
        "set_option": dict(sorted(options.items())),
        "imports": imports,
        "lines": text.count("\n") + (0 if text.endswith("\n") or not text else 1),
        "nonblank_lines": sum(1 for line in text.splitlines() if line.strip()),
        "bytes": len(text.encode("utf-8")),
    }


def scan(root: Path) -> dict[str, Any]:
    files: dict[str, Any] = {}
    totals: Counter[str] = Counter()
    options: Counter[str] = Counter()
    external: Counter[str] = Counter()
    for path in sorted(root.rglob("*.lean")):
        row = scan_text(path.read_text(encoding="utf-8"))
        files[path.relative_to(root).as_posix()] = row
        totals.update(row["tokens"])
        options.update(row["set_option"])
        external.update(name.split(".")[0] for name in row["imports"])
    return {
        "kind": "r1297-lean-scan/v1",
        "files": len(files),
        "lines": sum(row["lines"] for row in files.values()),
        "nonblank_lines": sum(row["nonblank_lines"] for row in files.values()),
        "bytes": sum(row["bytes"] for row in files.values()),
        "token_totals": dict(sorted(totals.items())),
        "set_option_totals": dict(sorted(options.items())),
        "import_roots": dict(sorted(external.items())),
        "per_file": files,
    }


def main(argv: list[str]) -> int:
    report = scan(Path(argv[0]))
    text = json.dumps(report, indent=2) + "\n"
    if len(argv) > 1:
        Path(argv[1]).write_text(text, encoding="utf-8")
        brief = {k: v for k, v in report.items() if k != "per_file"}
        sys.stdout.write(json.dumps(brief, indent=2) + "\n")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
