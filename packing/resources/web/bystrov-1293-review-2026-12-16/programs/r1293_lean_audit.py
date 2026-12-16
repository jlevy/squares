"""Count kernel-escape tokens over a Lean project's import closure, reading Git blobs or files.

Clean-room program of the stage 4 review of issue 1293. Written before any module of the
source was opened. It runs nothing from the source and builds nothing.

Given a Git repository (a clone made with ``--no-checkout`` is enough), a commit, the
directory of the Lean project inside it and one or more root modules, it follows every
``import`` line from the roots through modules whose file exists at that commit, and
reports for each module: its blob, size, lines, imports, the count of each token of
``TOKENS`` in the code with comments and string literals removed, and every
``set_option`` key. It also reports modules the closure imports under a project prefix
that the commit does not hold, and the external import roots. ``--all`` scans every
``.lean`` file under the project directory instead of a closure. ``--dir`` reads a
directory on disk instead of Git objects.

A token count is not a parse. A count of zero for ``sorry`` says the letters do not occur
as a word in code position; it does not say what an elaborator defined elsewhere does.
Every nonzero count is to be read by a person.

Usage::

    python3 r1293_lean_audit.py --repo CLONE --commit C --root DIR ROOT.Module [...] \
        [--all] [--json OUT]
    python3 r1293_lean_audit.py --dir TREE --root DIR ROOT.Module [...] [--all] [--json OUT]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

# word tokens: matched with identifier boundaries (Lean identifiers may hold . _ ' ! ?)
WORD_TOKENS = [
    "sorry", "admit", "axiom", "native_decide", "ofReduceBool", "reduceBool",
    "ofReduceNat", "reduceNat", "trustCompiler", "implemented_by", "extern", "unsafe",
    "partial", "opaque", "csimp", "skipKernelTC", "run_cmd", "run_elab", "run_meta",
    "initialize", "builtin_initialize", "elab", "elab_rules", "macro", "macro_rules",
    "syntax", "declare_syntax_cat", "notation", "infix", "infixl", "infixr", "prefix",
    "postfix", "unseal", "bv_decide", "sorryAx", "decide", "simp_arith", "omega",
    "norm_num", "nlinarith", "linarith", "polyrith", "positivity", "instance",
    "attribute", "private", "noncomputable", "meta", "unsafeCast", "lcProof",
    "ofNat_decide", "Classical", "IO", "dbg_trace", "evalDecide", "addDecl",
    "addAndCompile", "evalExpr", "theorem", "lemma", "def", "abbrev", "example",
    "structure", "inductive", "class", "local", "scoped", "open", "export",
]
# literal tokens: matched as substrings
LITERAL_TOKENS = ["+native", "native := true", "#eval", "#exit", "#print axioms", "@[", "«"]

IMPORT_RE = re.compile(
    r"^\s*(?:(?:public|private|meta)\s+)*import\s+(?:all\s+)?(.+?)\s*$", re.M
)
SET_OPTION_RE = re.compile(r"\bset_option\s+([A-Za-z_][\w.]*)\s+(\S+)")
IDENT = r"[A-Za-z0-9_'!?.]"


def strip_comments_and_strings(text: str) -> str:
    """Remove line comments, nested block comments and string literals, keeping newlines."""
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
            continue
        if two == "/-":
            depth = 1
            i += 2
        elif two == "--":
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text[i] == '"':
            i += 1
            while i < n and text[i] != '"':
                if text[i] == "\\":
                    i += 1
                if i < n and text[i] == "\n":
                    out.append("\n")
                i += 1
            i += 1
            out.append('""')
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def count_tokens(code: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for tok in WORD_TOKENS:
        k = len(re.findall(rf"(?<!{IDENT}){re.escape(tok)}(?!{IDENT})", code))
        # also count the token as the last component of a dotted name (Lean.ofReduceBool)
        k += len(re.findall(rf"(?<=\.){re.escape(tok)}(?!{IDENT})", code))
        if k:
            counts[tok] = k
    for tok in LITERAL_TOKENS:
        k = code.count(tok)
        if k:
            counts[tok] = k
    return counts


def imports_of(code: str) -> list[str]:
    mods: list[str] = []
    for m in IMPORT_RE.finditer(code):
        mods.extend(m.group(1).split())
    return mods


class GitTree:
    def __init__(self, repo: str, commit: str) -> None:
        self.repo, self.commit = repo, commit
        out = subprocess.run(
            ["git", "-C", repo, "ls-tree", "-r", "--long", commit],
            check=True, capture_output=True, text=True,
        ).stdout
        self.files: dict[str, tuple[str, int]] = {}
        for line in out.splitlines():
            meta, path = line.split("\t", 1)
            _mode, typ, blob, size = meta.split()
            if typ == "blob":
                self.files[path] = (blob, int(size))

    def read(self, path: str) -> bytes:
        return subprocess.run(
            ["git", "-C", self.repo, "cat-file", "blob", self.files[path][0]],
            check=True, capture_output=True,
        ).stdout


class DirTree:
    def __init__(self, root: str) -> None:
        self.root = Path(root)
        self.files = {
            str(p.relative_to(self.root)): ("", p.stat().st_size)
            for p in self.root.rglob("*.lean") if p.is_file()
        }

    def read(self, path: str) -> bytes:
        return (self.root / path).read_bytes()


def audit(tree: GitTree | DirTree, root: str, roots: list[str], scan_all: bool) -> dict:
    prefix = "" if root in ("", ".") else root.rstrip("/") + "/"

    def path_of(mod: str) -> str:
        return prefix + mod.replace("«", "").replace("»", "").replace(".", "/") + ".lean"

    lean_files = sorted(p for p in tree.files if p.startswith(prefix) and p.endswith(".lean"))
    top_names = {p[len(prefix):].split("/")[0].removesuffix(".lean") for p in lean_files}
    modules: dict[str, dict] = {}
    missing: Counter[str] = Counter()
    external: Counter[str] = Counter()
    if scan_all:
        queue = [p[len(prefix):-5].replace("/", ".") for p in lean_files]
    else:
        queue = list(roots)
    seen = set(queue)
    while queue:
        mod = queue.pop()
        path = path_of(mod)
        if path not in tree.files:
            missing[mod] += 1
            continue
        raw = tree.read(path)
        text = raw.decode("utf-8", errors="replace")
        code = strip_comments_and_strings(text)
        imps = imports_of(code)
        modules[mod] = {
            "path": path,
            "blob": tree.files[path][0],
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
            "lines": text.count("\n"),
            "imports": imps,
            "tokens": count_tokens(code),
            "set_options": sorted({f"{k} {v}" for k, v in SET_OPTION_RE.findall(code)}),
        }
        for imp in imps:
            head = imp.replace("«", "").split(".")[0]
            if path_of(imp) in tree.files:
                if imp not in seen:
                    seen.add(imp)
                    queue.append(imp)
            elif head in top_names:
                missing[imp] += 1
            else:
                external[head] += 1
    totals: Counter[str] = Counter()
    options: Counter[str] = Counter()
    for rec in modules.values():
        totals.update(rec["tokens"])
        options.update(rec["set_options"])
    return {
        "root": root,
        "roots": roots,
        "scan_all": scan_all,
        "lean_files_under_root": len(lean_files),
        "modules": len(modules),
        "bytes": sum(r["bytes"] for r in modules.values()),
        "lines": sum(r["lines"] for r in modules.values()),
        "token_totals": dict(sorted(totals.items())),
        "set_option_modules": dict(sorted(options.items())),
        "missing_project_modules": dict(sorted(missing.items())),
        "external_import_roots": dict(sorted(external.items())),
        "per_module": dict(sorted(modules.items())),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--commit")
    ap.add_argument("--dir")
    ap.add_argument("--root", default=".")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--brief", action="store_true", help="omit per-module records")
    ap.add_argument("roots", nargs="*")
    a = ap.parse_args(argv)
    tree: GitTree | DirTree = DirTree(a.dir) if a.dir else GitTree(a.repo, a.commit)
    rep = audit(tree, a.root, a.roots, a.all)
    rep["commit"] = a.commit
    if a.brief:
        rep["per_module_digest"] = hashlib.sha256(
            json.dumps(rep.pop("per_module"), sort_keys=True).encode()
        ).hexdigest()
    text = json.dumps(rep, indent=1, sort_keys=True, ensure_ascii=False)
    if a.json:
        Path(a.json).write_text(text + "\n")
    summary = {k: v for k, v in rep.items() if k != "per_module"}
    print(json.dumps(summary, indent=1, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
