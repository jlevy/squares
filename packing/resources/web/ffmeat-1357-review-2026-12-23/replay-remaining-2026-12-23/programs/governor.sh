#!/bin/bash
# Governor of the second replay: it pauses and resumes this lane's own evaluations so
# that the lane takes one core while the other lanes are computing.
#
# The scheduler adds an evaluation only at a quiet moment, but the load of the other lanes
# rises again while the evaluation still has half an hour to run. So every 20 seconds this
# program reads the one-minute load average and the lane's own `lean` processes (those
# whose output file is under WORK/build), and at most once in three minutes it does one
# of two things:
# - with more than one of them running and the load above their number plus 1.5, it sends
#   SIGSTOP to the one started last;
# - with one stopped and the load under the number running plus 1.3, or with none
#   running, it sends SIGCONT to the stopped one that has used the most CPU. (The margin
#   was 0.8 until the coordinator allowed two of the lane's evaluations while the other
#   lanes use at most about one core.)
# A stopped process keeps its state and uses no CPU; the driver's CPU figure for it is
# unaffected and its wall time grows. Every action is a line in WORK/logs/queue2.txt.
# It ends when WORK/flight is empty and WORK/queue.txt is empty or WORK/queue.stop exists.
# Usage: governor.sh WORK
set -u
W=$1
last=0
mine() { ps -eo pid=,stat=,etimes=,cputimes=,args= | awk -v w="$W/build/" 'index($0, w) && $5 ~ /lean$/ {print $1, substr($2,1,1), $3, $4}'; }
note() { echo "$(date -u +%FT%TZ) governor: $*" >> "$W/logs/queue2.txt"; }
while true; do
  if [ -z "$(ls "$W/flight")" ] && { [ ! -s "$W/queue.txt" ] || [ -e "$W/queue.stop" ]; }; then exit 0; fi
  list=$(mine)
  active=$(echo "$list" | awk '$2 != "T" && NF {n++} END {print n+0}')
  paused=$(echo "$list" | awk '$2 == "T" {n++} END {print n+0}')
  read -r one _ < /proc/loadavg
  now=$(date +%s)
  if [ "$paused" -gt 0 ] && [ "$active" -eq 0 ]; then
    pid=$(echo "$list" | awk '$2 == "T"' | sort -k4,4nr | head -n 1 | cut -d' ' -f1)
    kill -CONT "$pid" && note "resumed process $pid, none of the lane's was running (load $one)"; last=$now
  elif [ $((now - last)) -ge 180 ]; then
    if [ "$active" -gt 1 ] && awk -v a="$one" -v n="$active" 'BEGIN { exit !(a > n + 1.5) }'; then
      pid=$(echo "$list" | awk '$2 != "T"' | sort -k3,3n | head -n 1 | cut -d' ' -f1)
      kill -STOP "$pid" && note "paused process $pid, load $one with $active of the lane's running"; last=$now
    elif [ "$paused" -gt 0 ] && awk -v a="$one" -v n="$active" 'BEGIN { exit !(a < n + 1.3) }'; then
      pid=$(echo "$list" | awk '$2 == "T"' | sort -k4,4nr | head -n 1 | cut -d' ' -f1)
      kill -CONT "$pid" && note "resumed process $pid, load $one with $active of the lane's running"; last=$now
    fi
  fi
  sleep 20
done
