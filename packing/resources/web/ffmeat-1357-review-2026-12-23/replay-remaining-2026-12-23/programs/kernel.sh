#!/bin/bash
# The kernel-only part of the source, rebuilt so that `Sq28.Solution` can be compiled:
# the 86 modules that import no evaluation, each from the pinned file unchanged
# (`Sq28.Global.Blocks` whole this time, not in pieces). The first call passes the
# source's `-M3800`; the second passes `-M5800` for `Sq28.Global.AllMasks` and the 19
# modules that import it, as in the first replay (finding F3).
# Usage: kernel.sh WORK PACKET TOOLCHAIN PYTHON CAP_SECONDS
set -u
W=$1; P=$2; T=$3; PY=$4; CAP=$5
run() {
  "$PY" -I "$P/programs/replay/replay.py" --toolchain "$T" --libs "$(cat "$W/leanpath.txt")" --src "$W/src/lean" \
    --out "$W/build" --home "$W/home" --cpu-cap "$CAP" "$@"
}
run --log "$W/logs/kernel-a.jsonl" Sq28.Checklist Sq28.Global.Census Sq28.Global.Pairs Sq28.Original Sq28.Rigidity || exit 1
run --log "$W/logs/kernel-b.jsonl" --lean-memory-mb 5800 Sq28.Proofs
