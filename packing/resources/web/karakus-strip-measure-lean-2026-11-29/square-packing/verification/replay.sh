#!/usr/bin/env bash
set -euo pipefail

# Use the pinned leanchecker's exact-module routine in a fresh process for each file.
find SquarePacking.lean SquarePacking -type f -name '*.lean' | LC_ALL=C sort |
  while IFS= read -r source_file; do
    module_name=${source_file%.lean}
    module_name=${module_name//\//.}
    printf 'Replaying %s\n' "$module_name"
    SQPACK_REPLAY_MODULE="$module_name" lean --stdin <<'LEAN'
import LeanChecker
open Lean

#eval show IO Unit from do
  let some mod ← IO.getEnv "SQPACK_REPLAY_MODULE" | throw (IO.userError "missing module name")
  replayFromImports mod.toName
LEAN
  done
