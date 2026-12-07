#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
file=$(mktemp --suffix=.lean)
trap 'rm -f "$file"' EXIT
{
  echo 'import Solution'
  python3 - <<'PY'
import json
for name in json.load(open("comparator.json"))["theorem_names"]:
    print("#print axioms " + name)
PY
} > "$file"
lake env lean "$file"
