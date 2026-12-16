#!/bin/bash
# Build named modules of the source's Lake project, as this lane ran it.
# No network (unshare -n), an empty environment, a wall cap. JOBS (default 1) is the number
# of Lean threads, which is also the number of modules Lake builds at once, and of CPUs.
# A sampler reads, every 5 s, the anonymous resident memory (RssAnon) of each lean process
# and the module it is elaborating. It keeps the largest value seen per module in
# logs/modpeak-LABEL.txt, and stops the build if the total passes LIMIT_KB (default 7 GiB)
# or if the machine's MemAvailable falls under 2.5 GB. Memory-mapped .olean pages are
# file-backed and shared, so they are not counted.
# Usage: build.sh LABEL CAP_SECONDS TARGET...     (S is the session's scratch directory)
set -u
S=${S:?scratch directory}
T=$S/lean-home/.elan/toolchains/leanprover--lean4---v4.36.0
B=$S/r1306/build/SqPack
limit=${LIMIT_KB:-7340032}
jobs=${JOBS:-1}
cpus=0; [ "$jobs" -ge 2 ] && cpus=0,1
label=$1; cap=$2; shift 2
log=$S/r1306/logs/build-$label.log
peakfile=$S/r1306/logs/peak-$label.txt
modpeak=$S/r1306/logs/modpeak-$label.txt
echo 0 > "$peakfile"; : > "$modpeak"
start=$(date +%s)
cd "$B" || exit 2
unshare -n env -i HOME="$S/r1306/home" PATH="$T/bin:/usr/bin:/bin" LEAN_NUM_THREADS="$jobs" \
  taskset -c "$cpus" timeout "$cap" bash -c 'lake build "$@"; rc=$?; times; exit $rc' _ "$@" > "$log" 2>&1 &
job=$!
(
  peak=0
  while kill -0 "$job" 2>/dev/null; do
    now=0
    for pid in $(pgrep -f "$T/bin/lean "); do
      a=$(awk '/^RssAnon:/ {print $2}' "/proc/$pid/status" 2>/dev/null); a=${a:-0}; now=$((now + a))
      mod=$(tr '\0' '\n' < "/proc/$pid/cmdline" 2>/dev/null | grep -m1 '\.lean$')
      [ -n "$mod" ] && echo "$a $mod" >> "$modpeak"
    done
    avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
    if [ "$now" -gt "$peak" ]; then peak=$now; echo "$peak" > "$peakfile"; fi
    if [ "$now" -gt "$limit" ] || [ "$avail" -lt 2500000 ]; then
      echo "MEMORY LIMIT: stopping (anon $now kB, available $avail kB)" >> "$log"; pkill -f "$T/bin/lean "; kill "$job"
    fi
    sleep 5
  done
  sort -k2,2 -k1,1nr "$modpeak" | awk '!seen[$2]++' | sort -k1,1nr > "$modpeak.tmp" && mv "$modpeak.tmp" "$modpeak"
) &
wait "$job"
rc=$?
sleep 6
end=$(date +%s)
cpu=$(tail -1 "$log" | awk '{print $1"+"$2}')
printf '{"label":"%s","targets":"%s","jobs":%s,"rc":%d,"wall_s":%d,"children_user_sys":"%s","peak_lean_anon_kb":%s,"utc":"%s"}\n' \
  "$label" "$*" "$jobs" "$rc" "$((end-start))" "$cpu" "$(cat "$peakfile")" "$(date -u +%FT%TZ)" >> "$S/r1306/out/replay-log.jsonl"
tail -4 "$log"
exit $rc
