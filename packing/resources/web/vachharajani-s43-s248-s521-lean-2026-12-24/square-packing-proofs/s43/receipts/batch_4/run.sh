#!/bin/bash
# PROOF-BOX JOB t2o_n43h .. k (Opus 5.6 seat of team 2, round 333, 2026-12-24): 178 classes of boxes a, b, d, f once more, because those boxes ended without an accepted return (REVIEW.md R144).
# The runner of a .. f with one change, the list step at the end: the uploader's passing marks <file>.sagemaker-uploading and <file>.sagemaker-uploaded stay out of RETURN.sha256.
# Runner after jobs/t1o_native/run.sh (team 1's seat), without Mathlib: the runs need Lean core only.
# DECIDES: which of the classes of n = 43 listed in RUNS.txt does the compiled TOTAL search of `SqPack.T2.Opus.N43` refute at side 7?  One class = one Lean module = one theorem
# `runWide a b 2 [4, 6, ..] = true` by `native_decide`: one named axiom each.  The states left open at a depth are searched side by side inside the one evaluation (`Task.spawn`),
# with the threads of WEIGHTS.txt.  Nothing here is a theorem about squares: `N43.Sound43` (Mathlib) turns the 269 classes into `IsOptimal 43 7`; the join is a step of its own.
#   A  BASE.txt: the three modules of the program, compiled here from the shipped source
#   L  the native library from the C files that Lake wrote in stage A (LINK.txt), compiled and linked twice; C files, commands, versions, objects, library sealed in out/link/
#   B  RUNS.txt: all native runs at the same time; the raw trace of every run names the sealed library, and the map of every process met by the sampler names its file
#   D  the verdict run by run: object there, trace names the library and no other, the log holds the one expected axiom report; VERDICT.tsv has a line for every run
#   E  the objects come back (oleans, traces), read back name by name
# A run that answers `false`, or does not end, leaves the others alone: the job then ends with exit 3 and VERDICT.tsv says which.
# Exit codes: 0 = every run of RUNS.txt is proved and bound; 1 = setup; 3 = something is missing (SUMMARY.txt); 4 = no return manifest.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
HERE=$PWD
export OUT=${OUT:-$PWD/out}; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
export HOME=${HOME:-/root}
LAKE=${LAKE:-lake}; LEANC=${LEANC:-leanc}; LEAN=${LEAN:-lean}
WORK=${WORK:-/tmp/t2o_n43}                                  # the same folder on every box of the family: Lean objects carry the full path of their source; the lakefile names $WORK/nat
NAT=$WORK/nat
T0=$(date +%s)
say() { echo "$(date -u +%T) [$(( $(date +%s) - T0 )) s] $*" | tee -a "$OUT/SUMMARY.txt"; }
fail() { say "FAIL: $*"; exit 1; }
cp SOURCES.sha256 BASE.txt RUNS.txt LINK.txt WEIGHTS.txt EXPECTED.txt LICENCE_NOTICE.md "$OUT/" || fail "the lists are not copied"; [ ! -s PRERUN.md ] || cp PRERUN.md "$OUT/"
sha256sum --strict -c SOURCES.sha256 > "$OUT/input_check.txt" 2>&1 || fail "inputs differ from SOURCES.sha256"
CORES=$(nproc)
[ "$CORES" -ge "${MIN_CORES:-180}" ] || fail "$CORES cores, at least ${MIN_CORES:-180} wanted"
[ ! -e "$WORK" ] || fail "$WORK exists already"
mkdir -p "$WORK" "$NAT" && cp -r lean "$WORK/" || fail "copy to $WORK"
grep -q -- "--load-dynlib=$NAT/libN43.so" "$WORK/lean/lakefile.toml" || fail "the lakefile does not name $NAT/libN43.so"
gb=$(df -Pk "$WORK" | awk 'NR==2{print int($4/1048576)}')
[ "$gb" -ge "${MIN_GB:-20}" ] || fail "$gb GB free in $WORK"
{ echo "$CORES"; free -g | head -2; df -h "$WORK" | tail -1; grep -m1 'model name' /proc/cpuinfo; } > "$OUT/box.txt" 2>&1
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
cd "$WORK/lean" || fail "no lean tree"
REAL=$(pwd -P)
timeout 600 $LAKE --version >> "$OUT/setup.log" 2>&1 || fail "stage 0: lake --version"
say "stage 0 done: $($LAKE --version 2>&1 | head -1)"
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
    m=; while IFS= read -r -d '' x; do case $x in "$PWD"/N43Run/*.lean | "$REAL"/N43Run/*.lean) m=${x##*/N43Run/}; break;; esac; done < "$p/cmdline"
    [ -n "$m" ] && [ -z "${LOOKED[$m]:-}" ] || continue
    line=$(grep -a -m1 'libN43\.so' "$p/maps") || continue
    read -r _ _ _ x <<< "$line"; echo "$m $x" >> "$OUT/link/LOADED.txt"; LOOKED[$m]=1
  done 2> /dev/null
}
bad=0; END=$((T0 + ${BUILD_S:-6600}))                                    # HOURS 2 kills at 7,800 s: 1,200 s stay for the verdict and the archive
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
times() {  # Lake writes `(41s)`, `(3.5s)`, `(812ms)` or `(12m 5s)`, `(1h 2m 3s)`: seconds
  sed -n 's/.*\] Built \([^ ]*\) (\(.*\))$/\1 \2/p' "$OUT/build_$1.out" | awk '{t = 0; for (i = 2; i <= NF; i++) { x = $i; if (x ~ /ms$/) t += x/1000; else if (x ~ /h$/) t += 3600*x; else if (x ~ /m$/) t += 60*x; else t += x } print $1, t}' > "$OUT/times_$1.txt"
}

build A 900 BASE.txt || { say "the program does not compile: no runs"; bad=1; }
times A
sealed() { echo "$*" >> "$OUT/link/COMMANDS.txt"; timeout 600 "$@" >> "$OUT/link/link.log" 2>&1; }
library() {  # library FOLDER: compile and link into it
  local w=$1 m objects=(); mkdir -p "$w"
  while read -r m; do
    sealed $LEANC -c -O3 -DNDEBUG -fPIC -DLEAN_EXPORTING -o "$w/$m.o" "$OUT/link/$m.c" || { say "link: $m not compiled"; return 1; }
    objects+=("$w/$m.o")
  done < "$HERE/LINK.txt"
  sealed $LEANC -shared -o "$w/libN43.so" "${objects[@]}" -L"$LIBS" -lleanshared -lleanshared_1 -lleanshared_2 -lInit_shared -Wl,-rpath,"$LIBS" || { say "link: no library"; return 1; }
  [ -s "$w/libN43.so" ]
}
if [ "$bad" = 0 ]; then
  mkdir -p "$OUT/link"; PREFIX=$($LEAN --print-prefix 2>> "$OUT/setup.log"); LIBS=$PREFIX/lib/lean
  while read -r m; do cp ".lake/build/ir/${m//.//}.c" "$OUT/link/$m.c" || { say "link: no C file of $m"; bad=1; }; done < "$HERE/LINK.txt"
  { $LEAN --version; $LEANC --version; for f in clang ld.lld; do [ -x "$PREFIX/bin/$f" ] && "$PREFIX/bin/$f" --version; done; sha256sum "$LIBS"/lib*shared*.so "$PREFIX/bin/lean"; } > "$OUT/link/VERSIONS.txt" 2>&1
  [ "$bad" = 0 ] && library "$NAT" && library "$NAT/again" || bad=1
fi
libstate() { stat -c '%d %i %s %y %z' "$NAT/libN43.so" && sha256sum < "$NAT/libN43.so"; }   # device, inode, size, last write, last change; SHA-256
seal() {  # the archive of the link: every copy, the manifest and its counts; then the library is made read-only and its state is written down
  local n; n=$(wc -l < "$HERE/LINK.txt")
  cp "$NAT"/*.o "$NAT/libN43.so" "$OUT/link/" && (cd "$OUT/link" && sha256sum ./*.c ./*.o ./libN43.so > SHA256.txt && sha256sum -c --quiet SHA256.txt) || return 1
  [ "$(wc -l < "$OUT/link/SHA256.txt")" = $((2*n + 1)) ] && [ "$(wc -l < "$OUT/link/COMMANDS.txt")" = $((2*n + 2)) ] && [ -s "$OUT/link/VERSIONS.txt" ] || return 1
  chmod 555 "$NAT/libN43.so" && libstate > "$OUT/link/LIBRARY.txt" && [ "$(wc -l < "$OUT/link/LIBRARY.txt")" = 2 ]
}
if [ "$bad" = 0 ]; then seal 2>> "$OUT/setup.log" || { say "link: the archive of the library or its manifest FAILED"; bad=1; }; fi
[ "$bad" = 0 ] || { say "STOP before the runs"; exit 3; }
if cmp -s "$NAT/libN43.so" "$NAT/again/libN43.so"; then same="a second compile and link gives the same bytes"; else same="a second compile and link gives OTHER bytes"; fi
say "L: library $(stat -c %s "$NAT/libN43.so") bytes from $(wc -l < "$HERE/LINK.txt") C files; $same; all copies and SHA256.txt read back"
LIBFILE=$(readlink -f "$NAT/libN43.so"); KEY=$(LD_PRELOAD="$NAT/libN43.so" grep -a -m1 'libN43\.so' /proc/self/maps 2>> "$OUT/setup.log" | { read -r _ _ _ x; echo "$x"; } | tr -s ' ')
echo "$KEY" > "$OUT/link/MAPPED_AS.txt"; say "L: a process that loads it maps the file: ${KEY:-UNKNOWN}"

( declare -A LOOKED=(); while :; do read -r b1 t1 < <(cpu); sleep "${SAMPLE_S:-20}"; read -r b2 t2 < <(cpu); now=$(date -u +%T)
    echo "$now busy $(( (b2 - b1) * CORES / (t2 - t1 + 1) )) of $CORES, free GB $(free -g | awk '/^Mem/{print $7}')" >> "$OUT/cpu.txt"
    heap | sed "s/^/$now /" >> "$OUT/processes.txt"; loads; done ) & SAMPLER=$!
trap 'kill $SAMPLER 2> /dev/null' EXIT
build B "${RUN_S:-6300}" RUNS.txt || bad=1; times B
sleep "${SAMPLE_S:-20}"; kill $SAMPLER 2> /dev/null; wait $SAMPLER 2> /dev/null; trap - EXIT

# D: every run of RUNS.txt by itself
export LC_ALL=C
reports() { tr '\n' ' ' | tr -s ' ' | grep -a -o "'[^' ]*' depends on axioms: \[[^]]*\]"; }
reports < "$OUT/build_B.out" | sort > "$OUT/AXIOMS.txt"
: > "$OUT/VERDICT.tsv"; good=0
while read -r n; do
  o=.lake/build/lib/lean/${n//.//}; e=$(grep -a -F -e "$n"$'\t' "$HERE/EXPECTED.txt" | cut -f2); w=; h=-
  [ -s "$o.olean" ] || w="$w no-object"
  t=$(grep -a -o -e '--load-dynlib=[^] ",]*' -e '--plugin=[^] ",]*' "$o.trace" 2> /dev/null | sort -u); [ "$t" = "--load-dynlib=$NAT/libN43.so" ] || w="$w library"
  [ -n "$e" ] && [ "$(grep -a -c -F -x -e "$e" "$OUT/AXIOMS.txt")" = 1 ] || w="$w report"
  [ -s "$o.olean" ] && h=$(sha256sum < "$o.olean" | cut -d' ' -f1)
  s=$(awk -v m="$n" '$1 == m {print $2}' "$OUT/times_B.txt")
  [ -z "$w" ] && good=$((good + 1)); printf '%s\t%s\t%s\t%s\n' "$n" "$([ -z "$w" ] && echo PROVED || echo "NOT:$w")" "${s:--}" "$h" >> "$OUT/VERDICT.tsv"
done < "$HERE/RUNS.txt"
want=$(wc -l < "$HERE/RUNS.txt"); say "VERDICT: $good of $want runs PROVED by a compiled evaluation (object, sealed library, one expected axiom report each)"; [ "$good" = "$want" ] || bad=1
if grep -a -q "sorryAx\|declaration uses .sorry." "$OUT"/build_*.out; then say "a log names sorry"; bad=1; fi
awk -v key="$KEY" -v path="$LIBFILE" '{f = $2; for (i = 3; i <= NF; i++) f = f " " $i; if (f != key || $4 != path || NF != 4) {w++; print "another file: " $0}}
  END {printf "%d native processes looked at, %d with another file\n", NR, w; exit w > 0}' "$OUT/link/LOADED.txt" > "$OUT/link/BOUND.txt" 2>> "$OUT/setup.log" || bad=1
say "library: $(tail -n 1 "$OUT/link/BOUND.txt")"
if cmp -s "$NAT/libN43.so" "$OUT/link/libN43.so" && libstate 2> /dev/null | cmp -s - "$OUT/link/LIBRARY.txt"; then say "library: the file that the runs loaded is still the sealed one: same inode, no write and no change since the seal, bytes equal to out/link/libN43.so"
else say "library: missing, or touched since it was sealed"; bad=1; fi
awk '{if ($3 > c[$2]) c[$2] = $3; if ($4 > h[$2]) h[$2] = $4; if ($5 > a[$2]) a[$2] = $5} END {for (m in c) print m, c[m], h[m], a[m]}' "$OUT/processes.txt" 2> /dev/null | sort > "$OUT/PEAKS.txt"
say "processes seen: $(wc -l < "$OUT/PEAKS.txt"); largest private memory of a native run $(awk '$1 ~ /^N43Run/ && $4 > m {m = $4} END {printf "%.0f MB", m/1024}' "$OUT/PEAKS.txt"); sum of run times $(awk '{s += $2} END {printf "%.1f h", s/3600}' "$OUT/times_B.txt")"
# E: the objects, read back name by name
(cd .lake/build 2> /dev/null && find lib/lean -type f -size +0c \( -name '*.olean' -o -name '*.ilean' -o -name '*.trace' -o -name '*.hash' \) | sort > "$OUT/HAVE.txt" && timeout 600 tar -czf "$OUT/objects.tgz" -T "$OUT/HAVE.txt") 2>> "$OUT/setup.log" || { say "archive failed"; bad=1; }
timeout 600 tar -tzf "$OUT/objects.tgz" 2> /dev/null | sort | cmp -s - "$OUT/HAVE.txt" && say "objects.tgz: $(wc -l < "$OUT/HAVE.txt") files, $(stat -c %s "$OUT/objects.tgz") bytes, read back" || { say "archive: its list differs from the tree"; bad=1; }
say "busy cores: $(awk '{s+=$3; n++} END {if (n) printf "%.0f on average over %d samples", s/n, n; else print "no sample"}' "$OUT/cpu.txt" 2> /dev/null)"
status=$([ "$bad" = 0 ] && echo 0 || echo 3)
say "job end: exit $status"
# F: the list of the return: every file of out/ but run.log (its wrapper still writes to it) and the uploader's empty marks, which come and go; read back before it gets its name; up to three tries
listed() { find . -type f ! -name 'RETURN*' ! -name run.log ! -name '*.sagemaker-uploaded' ! -name '*.sagemaker-uploading' -print0 | sort -z | xargs -0 sha256sum > RETURN.tmp && [ -s RETURN.tmp ] && sha256sum -c --quiet RETURN.tmp && mv RETURN.tmp RETURN.sha256; }
cd "$OUT" || exit 4
listed || { sleep 5; listed; } || { sleep 20; listed; } || { echo "return manifest failed" >&2; exit 4; }
exit "$status"
