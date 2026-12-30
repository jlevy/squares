#!/bin/bash
# PROOF-BOX JOB, NATIVE LEAN RUN OF ONE TABLE OF DEFICIT EIGHT (Opus 5.6 seat of team 1, round 34, 2026-12-23).  THE RUNNER OF jobs/t1o_nat568b WITH ITS TIME LIMITS TAKEN FROM THE FILE HOURS (two lines of code; with HOURS 6 the same numbers).  One run.sh for every table of this kind: the table, its modules and its
# theorem are named in KIT.txt (library name, theorem) and in the lists, never here.  It is the runner of t1o_native19s with other names, one kind of run, and one report (work/opus/r32/box32/run.diff).
# DECIDES: does Lean accept the theorem of KIT.txt (`IsOptimal (k*k-8) k`) from compiled runs of the tangent checker (`SqPack.O1.Tangent.Board.part`), whose soundness is proved in the same tree
# (`SqPack.O1.Tangent.Board.cover`)?  Grade LEAN-NATIVE: the axioms are the standard three and one axiom for each `decide +native`.  Every Lean file is compiled here from the shipped source.
#   A  BASE.txt: definitions, checker, soundness (no native run)
#   L  the native library from the C file that Lake wrote in stage A (LINK.txt); C file, commands, versions, object and library are sealed in out/link/; a copy or a manifest that fails stops the job.
#      The library that the runs load is bound to the sealed one in four ways: the raw trace of every run names its path; the kernel's map of every running process that the sampler meets names its
#      file (device, inode, path); that file is not written and not changed between the seal and the end; its bytes are those of out/link/libTan.so
#   P  PILOT.txt: 192 whole leaves of both kinds (WEIGHTS.txt: `scaled` = more than half of its boxes in the scaled bands), all at once, each with a forecast of at most 2,400 s.  From their times the
#      job computes when the rest ends: each kind with its own price, the remaining leaves one by one on the cores, 10 % added.  It stops here if that is too late.
#   B  RUNS.txt: all leaves.  The 192 heaviest that are left stand first (one of them needs up to about 9,000 s), then the others from light to heavy, because Lake takes the first targets from the front
#      of the list and the later ones from its end (seen in the return of t1o_native20)      C  HEAD.txt: the joins, `ready` (native) and the theorem
#   D  the verdict: the report of the theorem equals EXPECTED.txt name by name (a list, not a pattern)
#   E  the objects come back, with the raw trace of the head      F  optional data about memory and load; RESOURCES.txt says which of them came back
# Exit codes: 0 = all built and the report as listed; 1 = setup; 3 = something failed or does not fit (SUMMARY.txt says what; then RETURN_FAILED.sha256 lists what is there); 4 = no return list.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
HERE=$PWD
export OUT=${OUT:-$PWD/out}; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
export HOME=${HOME:-/root}
LAKE=${LAKE:-lake}; LEANC=${LEANC:-leanc}; LEAN=${LEAN:-lean}; NAT=${NAT:-/tmp/t1o_nat}
T0=$(date +%s)
say() { echo "$(date -u +%T) [$(( $(date +%s) - T0 )) s] $*" | tee -a "$OUT/SUMMARY.txt"; }
fail() { say "FAIL: $*"; exit 1; }
cp SOURCES.sha256 KIT.txt BASE.txt PILOT.txt RUNS.txt HEAD.txt NAMES.txt LINK.txt WEIGHTS.txt EXPECTED.txt "$OUT/" || fail "the lists are not copied"
sha256sum -c SOURCES.sha256 > "$OUT/input_check.txt" 2>&1 || fail "inputs differ from SOURCES.sha256"
read -r KIT THEOREM < KIT.txt && [[ $KIT =~ ^[A-Za-z0-9]+$ && $THEOREM == "$KIT".* ]] || fail "KIT.txt"
CORES=$(nproc)
[ "$CORES" -ge "${MIN_CORES:-180}" ] || fail "$CORES cores, at least ${MIN_CORES:-180} wanted"
WORK=$HERE
if [ -n "${SCRATCH:-}" ] && [ -d "$SCRATCH" ] && [ -w "$SCRATCH" ]; then WORK=$SCRATCH/t1o_nat; mkdir -p "$WORK" && cp -r lean "$WORK/" || fail "copy to SCRATCH"; fi
gb=$(df -Pk "$WORK" | awk 'NR==2{print int($4/1048576)}')
[ "$gb" -ge "${MIN_GB:-60}" ] || fail "$gb GB free in $WORK"
{ echo "$CORES"; free -g | head -2; df -h "$HERE" | tail -1; } > "$OUT/box.txt" 2>&1
say "stage 0: install elan and the toolchain; $CORES cores"
if [ "$LAKE" = lake ]; then
  if ! command -v git > /dev/null || ! command -v curl > /dev/null; then
    (timeout 240 apt-get update -qq && timeout 240 apt-get install -y -qq git curl ca-certificates) >> "$OUT/setup.log" 2>&1
  fi
  if [ ! -x "$HOME/.elan/bin/elan" ]; then
    curl -sSfL --max-time 120 https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o "$HERE/elan-init.sh" \
      >> "$OUT/setup.log" 2>&1 || fail "stage 0: elan-init.sh not fetched"
    timeout 300 sh "$HERE/elan-init.sh" -y --default-toolchain none >> "$OUT/setup.log" 2>&1 || fail "stage 0: elan install"
  fi
  export PATH=$HOME/.elan/bin:$PATH
fi
cd "$WORK/lean/SqPack" || fail "no lean tree"
REAL=$(pwd -P)
timeout 600 $LAKE --version >> "$OUT/setup.log" 2>&1 || fail "stage 0: lake --version"
say "stage 0 done: $($LAKE --version 2>&1 | head -1)"
say "stage 1: lake exe cache get"
timeout 900 $LAKE exe cache get >> "$OUT/setup.log" 2>&1 || fail "stage 1: lake exe cache get"
say "stage 1 done: packages $(du -sh .lake/packages 2> /dev/null | cut -f1)"
cpu() { awk '/^cpu /{printf "%.0f %.0f\n", $2+$3+$4+$7+$8, $2+$3+$4+$5+$6+$7+$8}' /proc/stat; }
heap() {  # a line for each running `lean`: source file, CPU seconds so far, peak resident kB, private kB now
  local p k v rest n h a s m x
  for p in /proc/[0-9]*; do
    n=; h=0; a=0; m=; s=
    while read -r k v rest; do case $k in Name:) n=$v; [ "$v" = lean ] || break;; VmHWM:) h=$v;; RssAnon:) a=$v;; esac; done < "$p/status"
    [ "$n" = lean ] || continue
    while IFS= read -r -d '' x; do case $x in *.lean) m=${x#"$PWD"/}; break;; esac; done < "$p/cmdline"
    read -r s < "$p/stat"; s=${s##*) }; set -- $s
    [ -n "$m" ] && [ $# -ge 13 ] && echo "$m $(( (${12} + ${13}) / 100 )) $h $a"
  done 2> /dev/null
}
loads() {  # each running native process once: its module, and the library file it has mapped as the kernel names it (device, inode, path)
  local p m x line
  for p in /proc/[0-9]*; do
    x=; read -r x < "$p/comm"; [ "$x" = lean ] || continue
    m=; while IFS= read -r -d '' x; do case $x in "$PWD/$KIT"/*.lean | "$REAL/$KIT"/*.lean) m=${x##*/SqPack/}; break;; esac; done < "$p/cmdline"
    [ -n "$m" ] && [ -z "${LOOKED[$m]:-}" ] || continue
    line=$(grep -a -m1 'libTan\.so' "$p/maps") || continue
    read -r _ _ _ x <<< "$line"; echo "$m $x" >> "$OUT/link/LOADED.txt"; LOOKED[$m]=1
  done 2> /dev/null
}
( declare -A LOOKED=(); while :; do read -r b1 t1 < <(cpu); sleep "${SAMPLE_S:-20}"; read -r b2 t2 < <(cpu); now=$(date -u +%T)
    echo "$now busy $(( (b2 - b1) * CORES / (t2 - t1 + 1) )) of $CORES, free GB $(free -g | awk '/^Mem/{print $7}')" >> "$OUT/cpu.txt"
    heap | sed "s/^/$now /" >> "$HERE/processes.live"; loads; done ) & SAMPLER=$!
trap 'kill $SAMPLER 2> /dev/null' EXIT
read -r H < "$HERE/HOURS" && [[ $H =~ ^[1-9][0-9]?$ ]] || fail "HOURS"
bad=0; END=$((T0 + ${BUILD_S:-$((H*3600 - 900))}))                      # the daemon kills at HOURS*3600 + 600 s: 1,500 s stay for the verdict and the archive
build() {  # build LABEL SECONDS LISTFILE: one lake call, its whole log; returns lake's status
  local label=$1 limit=$2 r left targets; mapfile -t targets < "$HERE/$3"
  left=$(( END - $(date +%s) )); [ "$left" -lt "$limit" ] && limit=$left
  [ "$limit" -ge 60 ] || { say "$label: NOT RUN, no time left"; return 1; }
  say "$label: lake build, ${#targets[@]} targets of $3 (limit $limit s)"
  timeout "$limit" $LAKE build "${targets[@]}" > "$OUT/build_$label.out" 2>&1; r=$?
  echo "BUILD $label rc=$r" >> "$OUT/build_$label.out"
  grep -a -B2 -A12 "error" "$OUT/build_$label.out" | cut -c1-600 | head -n 400 > "$OUT/errors_$label.txt"
  say "$label rc=$r; modules built $(grep -a -c '\] Built ' "$OUT/build_$label.out"); error lines $(grep -a -c 'error' "$OUT/build_$label.out"); sorry warnings $(grep -a -c "declaration uses .sorry." "$OUT/build_$label.out")"
  return "$r"
}
times() { sed -n 's/.*\] Built \([^ ]*\) (\([0-9.]*\)\(ms\|s\))$/\1 \2 \3/p' "$OUT/build_$1.out" | awk '{print $1, ($3 == "ms" ? $2/1000 : $2)}' > "$OUT/times_$1.txt"; }

build A 3000 BASE.txt || { say "the base does not compile: no runs"; bad=1; }
times A

# L: the C files of stage A become one library; the same commands a second time give the comparison
sealed() { echo "$*" >> "$OUT/link/COMMANDS.txt"; timeout 600 "$@" >> "$OUT/link/link.log" 2>&1; }
library() {  # library FOLDER: compile and link into it
  local w=$1 m objects=(); mkdir -p "$w"
  while read -r m; do
    sealed $LEANC -c -O3 -DNDEBUG -fPIC -DLEAN_EXPORTING -o "$w/$m.o" "$OUT/link/$m.c" || { say "link: $m not compiled"; return 1; }
    objects+=("$w/$m.o")
  done < "$HERE/LINK.txt"
  sealed $LEANC -shared -o "$w/libTan.so" "${objects[@]}" -L"$LIBS" -lleanshared -lleanshared_1 -lleanshared_2 -lInit_shared -Wl,-rpath,"$LIBS" || { say "link: no library"; return 1; }
  [ -s "$w/libTan.so" ]
}
if [ "$bad" = 0 ]; then
  mkdir -p "$OUT/link" "$NAT"; PREFIX=$($LEAN --print-prefix 2>> "$OUT/setup.log"); LIBS=$PREFIX/lib/lean
  while read -r m; do cp ".lake/build/ir/${m//.//}.c" "$OUT/link/$m.c" || { say "link: no C file of $m"; bad=1; }; done < "$HERE/LINK.txt"
  (cd "$OUT/link" && sha256sum -c "$HERE/CFILES.sha256") >> "$OUT/setup.log" 2>&1 && say "link: the C file is the pinned one, $(cut -c1-12 "$HERE/CFILES.sha256")" || { say "link: a C file is not the pinned one"; bad=1; }
  { $LEAN --version; $LEANC --version; for f in clang ld.lld; do [ -x "$PREFIX/bin/$f" ] && "$PREFIX/bin/$f" --version; done; sha256sum "$LIBS"/lib*shared*.so "$PREFIX/bin/lean"; } > "$OUT/link/VERSIONS.txt" 2>&1
  [ "$bad" = 0 ] && library "$NAT" && library "$NAT/again" || bad=1
fi
libstate() { stat -c '%d %i %s %y %z' "$NAT/libTan.so" && sha256sum < "$NAT/libTan.so"; }   # device, inode, size, last write, last change; SHA-256
seal() {  # the archive of the link: every copy, the manifest and its counts; then the library is made read-only and its state is written down
  local n; n=$(wc -l < "$HERE/LINK.txt")
  cp "$NAT"/*.o "$NAT/libTan.so" "$OUT/link/" && (cd "$OUT/link" && sha256sum ./*.c ./*.o ./libTan.so > SHA256.txt && sha256sum -c --quiet SHA256.txt) || return 1
  [ "$(wc -l < "$OUT/link/SHA256.txt")" = $((2*n + 1)) ] && [ "$(wc -l < "$OUT/link/COMMANDS.txt")" = $((2*n + 2)) ] && [ -s "$OUT/link/VERSIONS.txt" ] || return 1
  chmod 555 "$NAT/libTan.so" && libstate > "$OUT/link/LIBRARY.txt" && [ "$(wc -l < "$OUT/link/LIBRARY.txt")" = 2 ]
}
if [ "$bad" = 0 ]; then seal 2>> "$OUT/setup.log" || { say "link: the archive of the library or its manifest FAILED"; bad=1; }; fi
if [ "$bad" = 0 ]; then
  if cmp -s "$NAT/libTan.so" "$NAT/again/libTan.so"; then same="a second compile and link gives the same bytes"; else same="a second compile and link gives OTHER bytes"; fi
  say "L: library $(stat -c %s "$NAT/libTan.so") bytes from $(wc -l < "$HERE/LINK.txt") C files; $same; all copies and SHA256.txt read back"
  LIBFILE=$(readlink -f "$NAT/libTan.so"); KEY=$(LD_PRELOAD="$NAT/libTan.so" grep -a -m1 'libTan\.so' /proc/self/maps 2>> "$OUT/setup.log" | { read -r _ _ _ x; echo "$x"; } | tr -s ' ')
  echo "$KEY" > "$OUT/link/MAPPED_AS.txt"; say "L: a process that loads it maps the file: ${KEY:-UNKNOWN}"
fi
bound() {  # has every native process that was looked at mapped the sealed file?
  [ -s "$OUT/link/LOADED.txt" ] || { say "library: no native process was seen with it"; return 1; }
  [ -n "$KEY" ] || { KEY=$(head -n 1 "$OUT/link/LOADED.txt" | tr -s ' ' | cut -d' ' -f2-); say "library: the probe failed, so the first process names the file: $KEY"; }
  awk -v key="$KEY" -v path="$LIBFILE" '{f = $2; for (i = 3; i <= NF; i++) f = f " " $i; if (f != key || $4 != path || NF != 4) {w++; print "another file: " $0}}
    END {printf "%d native processes looked at, %d with another file\n", NR, w; exit w > 0}' "$OUT/link/LOADED.txt" > "$OUT/link/BOUND.txt"
  local r=$?; say "library: $(tail -n 1 "$OUT/link/BOUND.txt")"; return "$r"
}
named() {  # does the raw trace of every native module name the sealed path, and no other library?
  local n k=0 t
  while read -r n; do
    t=$(grep -a -o -e '--load-dynlib=[^] ",]*' -e '--plugin=[^] ",]*' ".lake/build/lib/lean/${n//.//}.trace" 2> /dev/null | sort -u)
    if [ "$t" = "--load-dynlib=$NAT/libTan.so" ]; then k=$((k+1)); else echo "$n: $t" >> "$OUT/link/NOT_NAMED.txt"; fi
  done < <(cat "$HERE/RUNS.txt" "$HERE/HEAD.txt")
  say "library: the raw traces of $k of $(cat "$HERE/RUNS.txt" "$HERE/HEAD.txt" | wc -l) native modules name it, and no other"; [ ! -e "$OUT/link/NOT_NAMED.txt" ]
}

fits() {  # from the pilot's own times under full load: does the rest of RUNS.txt end before the deadline?
  times P
  awk -v cores="$CORES" -v left="$(( END - $(date +%s) ))" '
    function add(x,   b, c) { b = 1; for (c = 2; c <= cores; c++) if (busy[c] < busy[b]) b = c; busy[b] += x; if (busy[b] > wall) wall = busy[b] }
    function plan(back,   i) { wall = 0; for (i = 1; i <= cores; i++) busy[i] = 0; for (i = 1; i <= m && i <= cores; i++) add(p[i])
      if (back) for (i = m; i > cores; i--) add(p[i]); else for (i = cores + 1; i <= m; i++) add(p[i]); return wall }
    FILENAME == ARGV[1] { w[$1] = $2; kind[$1] = $3; order[++rows] = $1; next }
    $1 in w { did[$1] = 1; k = kind[$1]; t[k] += $2; f[k] += w[$1]; n[k]++ }
    END { for (i = 1; i <= rows; i++) if (!(order[i] in did)) { k = kind[order[i]]; if (!(f[k] > 0)) { print "no pilot for " k; exit 1 }
            p[++m] = w[order[i]]*t[k]/f[k]; all += p[m]; rest[k] += p[m]; r[k]++; if (p[m] > top) top = p[m] }
      for (k in n) printf "%s: %d leaves in %.0f s each on average, %.2f times the forecast; the other %d need %.1f CPU-hours\n", k, n[k], t[k]/n[k], t[k]/f[k], r[k], rest[k]/3600
      front = plan(0); behind = plan(1); end = 1.1*(front > behind ? front : behind)
      printf "the rest: %.1f CPU-hours, the longest leaf %.0f s, about %.0f s of wall time with 10 %% added; left %d s, of them 600 s kept for the joins\n", all/3600, top, end, left; exit !(end < left - 600) }' "$HERE/WEIGHTS.txt" "$OUT/times_P.txt" > "$OUT/FORECAST.txt"
  local r=$?; while IFS= read -r line; do say "pilot, $line"; done < "$OUT/FORECAST.txt"; return "$r"
}
if [ "$bad" = 0 ]; then build P 4000 PILOT.txt || bad=1; fi
if [ "$bad" = 0 ]; then fits || { say "STOP after the pilot: the rest does not fit"; bad=1; }; fi
if [ "$bad" = 0 ]; then bound || { say "STOP after the pilot: the runs are not bound to the sealed library"; bad=1; }; fi
if [ "$bad" = 0 ]; then build B $((END - T0 - 1500)) RUNS.txt || bad=1; times B; fi
if [ "$bad" = 0 ]; then build C 1800 HEAD.txt || bad=1; times C; fi
if [ "$bad" = 0 ]; then bound || bad=1; named || bad=1; fi

# D: the report of $KIT/Head.lean, compared with EXPECTED.txt as a sorted list; the same one from the module's own trace
export LC_ALL=C
reports() { tr '\n' ' ' | tr -s ' ' | grep -a -o "'[^' ]*' depends on axioms: \[[^]]*\]"; }
awk -v head="$KIT/Head.lean:" '/^(info|warning|error|trace): /{on = index($2, head) == 1} !/^(info|warning|error|trace): / && !/^ /{on = 0} on' "$OUT/build_C.out" 2> /dev/null | reports > "$OUT/AXIOMS.txt"
mkdir -p "$OUT/head"; cp ".lake/build/lib/lean/$KIT"/Head.* "$OUT/head/" 2>> "$OUT/setup.log" && [ -s "$OUT/head/Head.olean" ] && [ -s "$OUT/head/Head.ilean" ] && [ -s "$OUT/head/Head.trace" ] || { say "archive: object, index or trace of the head is not copied"; bad=1; }
sed 's/\\n/ /g' "$OUT/head/Head.trace" 2> /dev/null | reports > "$OUT/AXIOMS_trace.txt"
cmp -s "$OUT/AXIOMS.txt" "$OUT/AXIOMS_trace.txt" && [ -s "$OUT/AXIOMS.txt" ] && say "reports: the log and the raw trace of the head agree" || { say "reports: the log and the raw trace of the head differ or are empty"; bad=1; }
[ "$(sed "s/^'\([^']*\)'.*/\1/" "$OUT/AXIOMS.txt" | tr '\n' ' ')" = "$THEOREM " ] || { say "reports: not exactly $THEOREM"; bad=1; }
want=$(wc -l < "$HERE/EXPECTED.txt")
grep -a -F "'$THEOREM' " "$OUT/AXIOMS.txt" | sed 's/^[^[]*\[//; s/\]$//' | tr ',' '\n' | sed 's/^ *//; s/ *$//' | sort > "$OUT/axioms_head.txt"
if cmp -s "$OUT/axioms_head.txt" "$HERE/EXPECTED.txt"; then say "VERDICT $THEOREM: PROVED, the report is EXPECTED.txt: $want names, three standard and $((want - 3)) native evaluations"
else say "VERDICT $THEOREM: NOT PROVED, $(wc -l < "$OUT/axioms_head.txt") names of $want; missing $(comm -13 "$OUT/axioms_head.txt" "$HERE/EXPECTED.txt" | wc -l), foreign or doubled $(comm -23 "$OUT/axioms_head.txt" "$HERE/EXPECTED.txt" | wc -l)"; bad=1; fi
if grep -a -q "sorryAx\|declaration uses .sorry." "$OUT"/build_*.out; then say "a log names sorry"; bad=1; fi
grep -a -h -o '\] Built [^ ]*' "$OUT"/build_*.out | sed 's/.*Built //' | sort > "$OUT/EVENTS.txt"
cmp -s "$OUT/EVENTS.txt" "$HERE/NAMES.txt" && say "events: each of the $(wc -l < "$HERE/NAMES.txt") modules was built in this job exactly once" || { say "events: $(wc -l < "$OUT/EVENTS.txt") Built lines do not match NAMES.txt"; bad=1; }
missing=0; while read -r n; do [ -s ".lake/build/lib/lean/${n//.//}.olean" ] || { missing=$((missing+1)); echo "$n" >> "$OUT/MISSING.txt"; }; done < "$HERE/NAMES.txt"
[ "$missing" = 0 ] || { say "$missing modules without an object"; bad=1; }
if [ -s "$OUT/link/LIBRARY.txt" ] && cmp -s "$NAT/libTan.so" "$OUT/link/libTan.so" && libstate 2> /dev/null | cmp -s - "$OUT/link/LIBRARY.txt"; then say "library: the file that the runs loaded is still the sealed one: same inode, no write and no change since the seal, bytes equal to out/link/libTan.so"
else say "library: missing, or touched since it was sealed"; bad=1; fi
# E: the objects of the chain, read back name by name
(cd .lake/build 2> /dev/null && find lib/lean -type f -size +0c \( -name '*.olean' -o -name '*.olean.server' -o -name '*.olean.private' -o -name '*.ir.sig' -o -name '*.ir' -o -name '*.ilean' -o -name '*.trace' -o -name '*.hash' \) | sort > "$OUT/HAVE.txt" && timeout 900 tar -czf "$OUT/objects.tgz" -T "$OUT/HAVE.txt") 2>> "$OUT/setup.log" || { say "archive failed"; bad=1; }
timeout 600 tar -tzf "$OUT/objects.tgz" 2> /dev/null | sort | cmp -s - "$OUT/HAVE.txt" && say "objects.tgz: $(wc -l < "$OUT/HAVE.txt") files, $(stat -c %s "$OUT/objects.tgz") bytes, read back" || { say "archive: its list differs from the tree"; bad=1; }
if kill $SAMPLER 2> /dev/null; then alive=yes; else alive=no; fi; wait $SAMPLER 2> /dev/null; trap - EXIT
# F: OPTIONAL DATA about memory and load.  No verdict above needs them, so their loss changes no status.  RESOURCES.txt is mandatory: without its four lines there is no
#    return manifest.  It says RECORDED or NOT RECORDED for each of the three files, and how many samples were taken.  RECORDED = the file is in this return, is not empty, and
#    the sampler still ran after the last build.  For a file that is NOT RECORDED nothing may be claimed; and what happens between two samples (about 20 s) is never seen.
if [ -s "$HERE/processes.live" ] && cp "$HERE/processes.live" "$OUT/processes.txt" 2>> "$OUT/setup.log"; then   # copied once: `heap | sed` can outlive the sampler for a moment and writes outside the return
  awk '{if ($3 > c[$2]) c[$2] = $3; if ($4 > h[$2]) h[$2] = $4; if ($5 > a[$2]) a[$2] = $5} END {for (m in c) print m, c[m], h[m], a[m]}' "$OUT/processes.txt" | sort > "$OUT/PEAKS.txt" || rm -f "$OUT/PEAKS.txt"
else rm -f "$OUT/processes.txt" "$OUT/PEAKS.txt"; fi
has() { [ "$alive" = yes ] && [ -s "$OUT/$1" ]; }
{ for f in processes.txt PEAKS.txt cpu.txt; do if has "$f"; then echo "$f RECORDED"; else echo "$f NOT RECORDED"; fi; done
  echo "samples $(cat "$OUT/cpu.txt" 2> /dev/null | wc -l), the last at $(tail -n 1 "$OUT/cpu.txt" 2> /dev/null | cut -d' ' -f1), sampler still running after the last build: $alive"; } > "$OUT/RESOURCES.txt"
say "optional data, no verdict needs them: $(tr '\n' ';' < "$OUT/RESOURCES.txt")"
has PEAKS.txt && say "processes seen: $(wc -l < "$OUT/PEAKS.txt"); largest private memory seen in a native run $(awk -v kit="$KIT/" 'index($1, kit) == 1 && $4 > m {m = $4} END {printf "%.0f MB", m/1024}' "$OUT/PEAKS.txt")"
has cpu.txt && say "busy cores: $(awk '{s+=$3; n++} END {if (n) printf "%.0f on average over %d samples", s/n, n}' "$OUT/cpu.txt")"
status=$([ "$bad" = 0 ] && echo 0 || echo 3)
say "job end: exit $status"
# The return list is exact: the members of MEMBERS.txt and nothing else, or no list (seal_payload.py).  A run that did not pass gets RETURN_FAILED.sha256, never RETURN.sha256
if [ "$status" != 0 ]; then python3 -B "$HERE/seal_payload.py" "$OUT" "$HERE/MEMBERS.txt" failed; exit "$status"; fi
python3 -B "$HERE/seal_payload.py" "$OUT" "$HERE/MEMBERS.txt" && (cd "$OUT" && sha256sum -c --quiet RETURN.tmp && mv RETURN.tmp RETURN.sha256) || { echo "no complete return list" >&2; exit 4; }
exit "$status"
