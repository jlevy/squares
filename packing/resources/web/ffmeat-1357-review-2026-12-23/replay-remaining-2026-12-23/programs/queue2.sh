#!/bin/bash
# Scheduler of the second replay of the compiled evaluations of issue 1357.
#
# It reads lines "MODULE PRODUCER_SECONDS" from WORK/queue.txt in order and runs the
# packet's driver, programs/replay/replay.py, once for each (a line "@NAME SECONDS" runs
# NAME.sh from this directory instead, priced at SECONDS, for the kernel-only rebuild; a
# third word "alone" makes the line wait until nothing of the lane's is running and keeps
# everything else waiting until it has ended, and a fourth word replaces CAP for that
# line, which is how `Extra` was run, alone and under the cap its coordinator set for it): the same empty environment,
# no network, one thread and the source's flags as in the first replay, with a cap of
# CAP CPU-seconds for one evaluation and the driver's stop at 6 GiB resident.
#
# Other lanes share the machine, so an evaluation is added only when the load shows that
# the others are taking about one core or less: with n of this lane's evaluations
# running, one more starts only if the one-minute and five-minute load averages are both
# under n + 1.3, ten minutes have passed since the last start, governor.sh holds none of
# the lane's evaluations stopped, and 4,300 MB of memory are available (an evaluation
# takes 1.9 GB and 2 GiB of the machine stay free). Never more than three run at a time,
# and a number in WORK/limit lowers the three.
#
# The rule changed three times during the run, each time with a restart of this script
# that left the evaluations in flight alone; WORK/logs/queue2.txt has the times. The first
# version latched to three at a time once the load had been under 2, and the latch never
# fired. The second added one whenever the load was under n + 1, with no wait, and started
# a third evaluation two seconds after a second, on averages that had not yet moved. The
# third added the wait and the check for a stopped evaluation, with n + 1. The
# coordinator then allowed two while the other lanes use at most about one core, which is
# this version.
#
# Before each start it adds up the CPU seconds in WORK/logs/*.jsonl, prices what is in
# flight and the next evaluation at RATIO_PERCENT/100 times the producer's seconds, and
# starts nothing more once that sum passes BUDGET seconds. An evaluation that fails or is
# stopped is logged by the driver and does not stop the queue. WORK/queue.stop stops new
# starts.
# Usage: queue2.sh WORK PACKET TOOLCHAIN PYTHON BUDGET_SECONDS CAP_SECONDS RATIO_PERCENT
set -u
W=$1; P=$2; T=$3; PY=$4; BUDGET=$5; CAP=$6; RATIO=$7
cd "$W"
mkdir -p "$W/flight"
note() { echo "$(date -u +%FT%TZ) $*" >> "$W/logs/queue2.txt"; }
running() { ls "$W/flight" | wc -l; }
while true; do
  n=$(running)
  read -r one five _ < /proc/loadavg
  allowed=$n
  since=$(( $(date +%s) - $(cat "$W/last-start" 2>/dev/null || echo 0) ))
  held=$(ps -eo stat=,args= | awk -v w="$W/build/" 'index($0, w) && substr($1,1,1) == "T" {n++} END {print n+0}')
  if [ "$n" -eq 0 ]; then allowed=1
  elif [ "$held" -eq 0 ] && [ "$since" -ge 600 ] && awk -v a="$one" -v b="$five" -v n="$n" 'BEGIN { exit !(a < n + 1.3 && b < n + 1.3) }' && [ "$(awk '/MemAvailable/ {print int($2 / 1024)}' /proc/meminfo)" -ge 4300 ]; then allowed=$((n + 1)); fi
  [ "$allowed" -gt 3 ] && allowed=3
  if [ -s "$W/limit" ] && [ "$(cat "$W/limit")" -lt "$allowed" ]; then allowed=$(cat "$W/limit"); fi
  line=$(head -n 1 "$W/queue.txt" 2>/dev/null)
  read -r m est flag cap <<< "$line"
  if [ -s "$W/alone" ] && [ -e "$W/flight/$(cat "$W/alone")" ]; then allowed=$n
  elif [ "${flag:-}" = alone ] && [ "$n" -gt 0 ]; then allowed=$n; fi
  if [ ! -e "$W/queue.stop" ] && [ "$n" -lt "$allowed" ] && [ -s "$W/queue.txt" ]; then
    free=$(df -m --output=avail "$W" | tail -n 1)
    used=$(cat "$W"/logs/*.jsonl | "$PY" -I -c "import sys,json; print(int(sum(json.loads(l)['cpu_s'] for l in sys.stdin)))")
    flight=$(cat "$W"/flight/* 2>/dev/null | awk '{s+=$1} END {print s+0}')
    price=$((est * RATIO / 100))
    if [ "$free" -lt 2500 ]; then
      note "disk $free MB: no more starts"; echo "disk $free MB" > "$W/queue.stop"
    elif [ $((used + flight + price)) -gt "$BUDGET" ]; then
      note "budget: $used logged + $flight in flight + $price for $m passes $BUDGET: no more starts"
      echo "budget before $m" > "$W/queue.stop"
    else
      sed -i 1d "$W/queue.txt"
      name=${m#Sq28.Replay}; name=${name#@}
      [ "$m" != "$name" ] || { note "bad line $line"; continue; }
      case $m in @*) price=$est ;; esac
      echo "$price" > "$W/flight/$name"
      [ "${flag:-}" = alone ] && echo "$name" > "$W/alone"
      date +%s > "$W/last-start"
      note "start $m with $n running, $used logged, load $(cut -d' ' -f1-3 /proc/loadavg)"
      (
        case $m in @*)
          bash "$(dirname "$0")/$name.sh" "$W" "$P" "$T" "$PY" "$CAP" >> "$W/logs/eval.out" 2>&1
          note "end $m, exit $?"; rm -f "$W/flight/$name"; exit 0 ;;
        esac
        "$PY" -I "$P/programs/replay/replay.py" --toolchain "$T" --libs "$(cat "$W/leanpath.txt")" --src "$W/src/lean" \
          --out "$W/build" --log "$W/logs/eval-$name.jsonl" --home "$W/home" --dynlib "$W/build/libSq28.so" \
          --cpu-cap "${cap:-$CAP}" "$m" >> "$W/logs/eval.out" 2>&1
        note "end $m, driver exit $?"
        rm -f "$W/flight/$name"
      ) &
      sleep 2
      continue
    fi
  fi
  if [ "$(running)" -eq 0 ] && { [ -e "$W/queue.stop" ] || [ ! -s "$W/queue.txt" ]; }; then
    note "queue ended"; exit 0
  fi
  sleep 15
done
