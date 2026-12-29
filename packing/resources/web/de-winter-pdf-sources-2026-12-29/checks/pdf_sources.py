"""What 8323c89 changes in the two proof folders, and whether the PDFs it gives sources for are the ones retained.

For each of s775_s832_proof/ and s891_s1671_proof/, reads the README.md and SHA256SUMS this packet retains at
8323c89 and the copies the folder's own packet retains at its pin (2b8a0ac and 1dd4188), and checks that:

- the PDF's line in SHA256SUMS at 8323c89 is the SHA-256 of the PDF the folder's packet retains;
- the two SHA256SUMS differ in the README's line only, which at 8323c89 is the SHA-256 of the README retained here;
- the two READMEs differ in one line, and deleting the sentence `SENTENCE` from the new line gives the old one.

It also reads the four timing files of pdf_sources/ against the eight-thread native rows of s775_s832_proof/Replay.md.
Two altered inputs are controls: a README with one more word changed, and a SHA256SUMS with the PDF's digest
changed. Runs no program of the source and imports nothing from it; exits 1 if a statement fails or a control is
not refused.

    python -I pdf_sources.py NEW_ROOT OLD_775_FOLDER OLD_891_FOLDER
"""

import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

SENTENCE = " Its source is in [pdf_sources](../pdf_sources)."
FOLDERS = (("s775_s832_proof", "SquareMath-775-832.pdf"), ("s891_s1671_proof", "Proof.pdf"))


def sums(text: str) -> dict[str, str]:
    return {name: digest for digest, name in (line.split(None, 1) for line in text.splitlines() if line.strip())}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compare(new_readme: str, old_readme: str, new_sums: str, old_sums: str, pdf: bytes, pdf_name: str) -> dict:
    new, old = sums(new_sums), sums(old_sums)
    changed = sorted(k for k in new.keys() | old.keys() if new.get(k) != old.get(k))
    a, b = old_readme.splitlines(), new_readme.splitlines()
    ops = [op for op in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes() if op[0] != "equal"]
    one = len(ops) == 1 and ops[0][0] == "replace" and ops[0][2] - ops[0][1] == 1 and ops[0][4] - ops[0][3] == 1
    added_only = one and b[ops[0][3]].count(SENTENCE) == 1 and b[ops[0][3]].replace(SENTENCE, "") == a[ops[0][1]]
    return {
        "PDF digest at 8323c89 is the retained PDF's": new.get(pdf_name) == sha(pdf),
        "SHA256SUMS lines changed": changed,
        "README line at 8323c89 is the retained README's digest": new.get("README.md") == sha(new_readme.encode()),
        "README lines changed": [(op[1] + 1, op[3] + 1) for op in ops],
        "the change adds only the sentence": added_only,
    }


def main() -> int:
    new_root, old775, old891 = (Path(p) for p in sys.argv[1:4])
    failed = False
    for (folder, pdf_name), old in zip(FOLDERS, (old775, old891), strict=True):
        files = {
            "new README": new_root / folder / "README.md",
            "new SHA256SUMS": new_root / folder / "SHA256SUMS",
            "old README": old / "README.md",
            "old SHA256SUMS": old / "SHA256SUMS",
            "retained PDF": old / pdf_name,
        }
        print(f"== {folder}")
        for label, path in files.items():
            print(f"input {label} {sha(path.read_bytes())}")
        texts = {k: v.read_text(encoding="utf-8") for k, v in files.items() if k != "retained PDF"}
        pdf = files["retained PDF"].read_bytes()
        found = compare(texts["new README"], texts["old README"], texts["new SHA256SUMS"], texts["old SHA256SUMS"], pdf, pdf_name)
        for key, value in found.items():
            print(f"{key}: {value}")
        ok = (
            found["PDF digest at 8323c89 is the retained PDF's"]
            and found["SHA256SUMS lines changed"] == ["README.md"]
            and found["README line at 8323c89 is the retained README's digest"]
            and found["the change adds only the sentence"]
        )
        failed |= not ok
        # Control 1: one more word of the new README changed.
        altered = texts["new README"].replace("The ", "Thus the ", 1)
        refused = not compare(altered, texts["old README"], texts["new SHA256SUMS"], texts["old SHA256SUMS"], pdf, pdf_name)[
            "the change adds only the sentence"
        ]
        # Control 2: the PDF's digest in the new SHA256SUMS changed in its last character.
        digest = sums(texts["new SHA256SUMS"])[pdf_name]
        swapped = texts["new SHA256SUMS"].replace(digest, digest[:-1] + ("0" if digest[-1] != "0" else "1"))
        refused2 = not compare(texts["new README"], texts["old README"], swapped, texts["old SHA256SUMS"], pdf, pdf_name)[
            "PDF digest at 8323c89 is the retained PDF's"
        ]
        print(f"control, one more word changed in the README: refused {refused}")
        print(f"control, the PDF's digest altered in SHA256SUMS: refused {refused2}")
        failed |= not (refused and refused2)

    print("== pdf_sources timings against s775_s832_proof/Replay.md")
    replay = (old775 / "Replay.md").read_text(encoding="utf-8")
    rows = {}
    for line in replay.splitlines():
        m = re.match(r"\|\s*(28|29)\s*\|\s*\[(Native|Native with guide)\]\(logs/(\w+)\.log\)\s*\|(.*)\|\s*$", line)
        if m:
            cells = [c.strip() for c in m.group(4).split("|")]
            rows[m.group(3)] = (int(cells[-3]), float(cells[-2]), float(cells[-1]))
    for name in ("plain28", "plain29", "guided28", "guided29"):
        path = new_root / "pdf_sources" / f"{name}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        mine = (data["threads"], data["CPU"], data["wall"])
        same = rows.get(name) == mine
        failed |= not same
        print(f"{name}.json threads, CPU, wall {mine}; Replay.md {rows.get(name)}: {'equal' if same else 'DIFFERENT'}")
    print("FAILED" if failed else "PASSED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
