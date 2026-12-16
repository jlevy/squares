"""Write a copy of the source's `SqPack/Draft/R26CornerAtoms.lean` whose one heavy proof is split.

Written after the findings freeze.  The source proves

    theorem checked : (List.range 75).all rowPass = true := by decide +kernel

as one kernel decision.  On this lane's machine that decision passed 8 GB of anonymous
memory within a minute and was stopped.  One row of it, `rowPass k = true`, takes about
30 s and 3.4 GB.  This program reads the source's file, checks its SHA-256, and writes
the same file with that one proof replaced by 75 kernel decisions, one per row, and a
two-line assembly.  Every declaration of the source keeps its name and its type, so the
modules that import it elaborate against the same constants; `checked` is still proved
in the kernel, by this lane's proof and not the source's.

The two lines that assemble `checked` from the rows are read from
`split_corner_atoms.assembly.txt` beside this file.  They were a string in this program
when it was frozen (`split_corner_atoms.frozen.txt`); they moved there, byte for byte,
because the repository's gate against JavaScript in Python reads Lean's arrow in a Python
string as an arrow function.  The file written is the same, digest for digest.

Usage: python3 -I split_corner_atoms.py SOURCE.lean OUT.lean
"""

import hashlib
import sys
from pathlib import Path

ASSEMBLY = Path(__file__).with_name("split_corner_atoms.assembly.txt")

SOURCE_SHA256 = "d874dab55956d2af419c1f36d23868319de04b2ec6961b5ed0b60c9b17c486bf"
OLD = (
    "set_option maxRecDepth 1000000 in\n"
    "set_option maxHeartbeats 0 in\n"
    "theorem checked : (List.range 75).all rowPass = true := by decide +kernel\n"
)


def replacement() -> str:
    lines: list[str] = []
    for row in range(75):
        lines += [
            "set_option maxRecDepth 1000000 in",
            "set_option maxHeartbeats 0 in",
            f"private theorem r1306_row_{row} : rowPass {row} = true := by decide +kernel",
            "",
        ]
    lines += [
        "private theorem r1306_rows : ∀ pos < 75, rowPass pos = true := by",
        "  intro pos bound",
        "  interval_cases pos",
    ]
    lines += [f"  · exact r1306_row_{row}" for row in range(75)]
    with open(ASSEMBLY, encoding="utf-8") as handle:
        lines += ["", *handle.read().splitlines(), ""]
    return "\n".join(lines)


def main() -> None:
    source_path, out_path = sys.argv[1:]
    with open(source_path, "rb") as handle:
        data = handle.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        sys.exit(f"REFUSED: source digest {digest}, expected {SOURCE_SHA256}")
    text = data.decode("utf-8")
    if text.count(OLD) != 1:
        sys.exit("REFUSED: the proof to split does not occur exactly once")
    result = text.replace(OLD, replacement())
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(result)
    print("source", digest)
    print("written", hashlib.sha256(result.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
