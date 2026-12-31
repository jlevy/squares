#!/bin/bash
# Disk guard for the build, needed only because this container had about 3 GiB of disk free.
# Lake writes one `<Module>.setup.json` per module under .lake/build/ir just before it starts
# `lean` on that module: the list of every import's artifact paths, about 1.5 MB each here,
# 4 GiB over 2,905 modules. `lean` reads the file once at start-up and nothing reads it
# afterwards. This loop deletes those older than three minutes, and logs free disk space.
# It touches no .olean, .ilean, .c, .trace or .hash file.
# Usage: r1535_janitor.sh WORK   (stop it by its process id)
W=$1
while :; do
  n=$(find "$W/proj/.lake/build/ir" -name '*.setup.json' -mmin +3 -print -delete 2>/dev/null | wc -l)
  echo "$(date -u +%FT%TZ) deleted=$n free_kb=$(df -k --output=avail "$W" | tail -1) built=$(grep -c 'Built ' "$W/logs/build.log")"
  sleep 60
done
