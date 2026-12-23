#!/bin/bash
# One worker of the native part of the partial replay. Workers share a queue file of
# lines "MODULE PRODUCER_SECONDS", cheapest first. A worker takes the next line, checks
# the lane's CPU budget against what the logs already hold plus what is in flight (priced
# at one and a half times the producer's seconds), and runs the driver for that one
# module with a cap of 30 CPU-minutes. Every worker stops after the first module that the
# driver had to stop, since the queue only gets dearer, when the disk has less than
# 2.5 GB free, or when the file queue.stop appears.
# Usage: queue.sh NAME WORK_DIR PACKET_DIR TOOLCHAIN PYTHON BUDGET_SECONDS
set -u
N=$1; W=$2; P=$3; T=$4; PY=$5; BUDGET=$6
cd "$W"
while true; do
  [ -e "$W/queue.stop" ] && exit 0
  line=$(flock "$W/queue.lock" sh -c "head -n 1 '$W/queue.txt'; sed -i 1d '$W/queue.txt'")
  [ -z "$line" ] && exit 0
  m=${line% *}; est=${line#* }
  free=$(df -m --output=avail "$W" | tail -n 1)
  [ "$free" -lt 2500 ] && { echo "disk $free MB" > "$W/queue.stop"; exit 0; }
  used=$(cat "$W"/logs/*.jsonl | "$PY" -I -c "import sys,json; print(int(sum(json.loads(l)['cpu_s'] for l in sys.stdin)))")
  flight=$(cat "$W"/flight.* 2>/dev/null | awk '{s+=$1} END {print s+0}')
  if [ $((used + flight + est * 3 / 2)) -gt "$BUDGET" ]; then echo "budget: $used logged + $flight in flight + $est for $m" > "$W/queue.stop"; exit 0; fi
  est=$((est * 3 / 2))
  echo "$est" > "$W/flight.$N"
  "$PY" -I "$P/programs/replay/replay.py" --toolchain "$T" --libs "$(cat "$W/leanpath.txt")" --src "$W/src/lean" --out "$W/build" \
    --log "$W/logs/native-$N.jsonl" --home "$W/home" --dynlib "$W/build/libSq28.so" --cpu-cap 1800 "$m" >> "$W/logs/native-$N.out" 2>&1 \
    || echo "$m was stopped or failed" > "$W/queue.stop"
  rm -f "$W/flight.$N"
done
