"""Print first-party direct Mathlib imports for a targeted binary cache fetch."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
paths = [*root.glob("*.lean"), *(root / "PhaseIII").glob("*.lean")]
imports = set()
for path in paths:
    for line in path.read_text().splitlines():
        if line.startswith("public import Mathlib."):
            imports.add(line.split()[2])
for module in sorted(imports):
    print(module)
