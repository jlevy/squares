#!/bin/bash
# Installs elan if it is not there (no default toolchain, no change of the shell profile) and fetches the compiled library for the pinned Mathlib revision.
# usage: bash tools/setup.sh          both
#        bash tools/setup.sh elan     elan only (enough for tools/one_class.sh)
set -eu
cd "$(dirname "$0")/.."
E=${ELAN_HOME:-$HOME/.elan}
if ! test -x "$E/bin/elan"; then
  file=$(mktemp)
  curl --fail --silent --show-error --location https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o "$file"
  sh "$file" -y --default-toolchain none --no-modify-path
  rm -f "$file"
fi
export PATH="$E/bin:$PATH"
[ "${1:-}" != elan ] || exit 0
cd lean/SqPack
lake exe cache get
