#!/bin/bash
# PROOF-BOX JOB t2_n43join (lead of team 2, round 145, 2026-12-24; after the reviewer's R144): THE JOIN OF n = 43 over the returned objects of SUCCESSFUL, SEALED run boxes.
# DECIDES: is the theorem of MODE.txt (`SqPack.T2.N43Join.isOptimal_43 : SqPack.IsOptimal 43 7`) accepted by Lean, resting on the axioms of EXPECTED.txt and on nothing else
# (the three standard ones and one named axiom for each of the 269 compiled evaluations), each of those axioms of the type of EXPECTED_TYPES.txt?
# NO CLASS IS RUN AGAIN AND NO RETURNED OBJECT IS CHANGED. Lake does not know the returned modules: they stand on the search path of `lean` as finished objects (a farm of links).
# THERE ARE NO TWINS: the program modules (Prog43, Search43, Wide43; Deep43 of the repair box) are NOT compiled here; the objects that the run boxes compiled are used, and
# the five proof modules of N43 are compiled here AGAINST THEM, so the kernel checks the soundness proofs for the very constants that the class theorems speak of.
# TRUSTED AT THE 269 LEAVES AND NOWHERE ELSE: Lean's compiler, its task runtime, the native toolchain and the execution on the run boxes; the kernel did not run the searches.
#   R  restore, STRICT: no seed with a list made at home (HOME.sha256 / NOLIST.txt); every seed has the box's own RETURN.sha256, and that list names the seed's objects.tgz,
#      VERDICT.tsv, RUNS.txt, SUMMARY.txt and, as ./SOURCES.sha256, its BOXSOURCES.sha256 with their digests; SUMMARY.txt ends with `job end: exit 0`, DONE is `rc=0`, the
#      daemon's record says "final": "Completed"; the box compiled the pinned program sources; EVERY verdict line is PROVED and its object is the one of the line; the
#      program objects are the same bytes on all boxes; the classes and their producers are those of STATEMENTS.tsv, each once. A misfit stops the job before any compile.
#   0  the toolchain      1  carrier: Mathlib's objects (`lake exe cache get`), then `lake build SqPack.T2.Opus.Root43` (13 modules of the frozen chain)
#   J  the farm, then ONE `lake build` of `SqPack.T2.Opus.N43.Sound43`, `N43Join.Final` (the theorem) and `N43Join.Audit` (the audit inside Lean)
#   A  the axiom report of the theorem equals EXPECTED.txt name by name; the audit's lines: the exact type of the theorem, each leaf an axiom of the type of
#      EXPECTED_TYPES.txt; no log names sorry      I  every module of the environment with the file it resolved to and its sha256 (IMPORTS.sha256): the class and program
#      modules resolve to the restored returns, the carrier modules to the objects built here, the proof modules and the join to this build
#   L  the restored objects still have their digests
#   E  come back: objects_join.tgz (what was compiled in J), objects_carrier.tgz (the 13 carrier objects with their traces), the lists, the logs; RETURN.sha256 (the
#      uploader's marks `*.sagemaker-uploaded` / `-uploading` are left out of it: they vanish, and a list that names one fails its own check)
# Home rehearsal: SQ_LIB (a folder with SqPack/Basic.olean .. SqPack/T2/Opus/Root43.olean) and PKG_LIBS (the package object folders, space-separated) skip stage 1.
# Exit codes: 0 = all of this holds; 1 = setup or a misfit of the returns (nothing compiled); 3 = something failed (SUMMARY.txt says what); 4 = no return list.
set -uo pipefail
cd "$(dirname "$0")" || exit 1
HERE=$PWD
export OUT=${OUT:-$PWD/out}; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
export HOME=${HOME:-/root} LC_ALL=C
LAKE=${LAKE:-lake}
WORK=${WORK:-/tmp/t2_n43join}
BASE="Prog43 Search43 Wide43"; DEEP=; [ ! -e pinned/Deep43.lean ] || DEEP=Deep43; PROOF="Cut43 Lines43 Marks43 Pair43 Sound43"
T0=$(date +%s)
say() { echo "$(date -u +%T) [$(( $(date +%s) - T0 )) s] $*" | tee -a "$OUT/SUMMARY.txt"; }
fail() { say "FAIL: $*"; exit 1; }
finish() {  # finish STATUS: the return list, then the exit
  say "job end: exit $1"
  cd "$OUT" && find . -type f ! -name 'RETURN*' ! -name run.log ! -name '*.sagemaker-uploaded' ! -name '*.sagemaker-uploading' -print0 | sort -z | xargs -0 sha256sum > RETURN.tmp && [ -s RETURN.tmp ] && sha256sum -c --quiet RETURN.tmp && mv RETURN.tmp RETURN.sha256 || { echo "return manifest failed" >&2; exit 4; }
  exit "$1"
}
cp SOURCES.sha256 EXPECTED.txt EXPECTED_TYPES.txt ROSTER.txt MODE.txt CARRIER.txt STATEMENTS.tsv PRODUCERS.tsv "$OUT/" || exit 1
sha256sum --strict -c SOURCES.sha256 > "$OUT/input_check.txt" 2>&1 || fail "inputs differ from SOURCES.sha256"
find join carrier seed pinned -type f | sort | cmp -s - <(sed 's/^[0-9a-f]*  //' SOURCES.sha256 | grep -E '^(join|carrier|seed|pinned)/' | sort) || fail "join, carrier, seed or pinned holds a file that SOURCES.sha256 does not list"
read -r MODE THEOREM < MODE.txt && [[ $MODE =~ ^(final|part)$ && $THEOREM == SqPack.T2.N43Join.* ]] || fail "MODE.txt"
[ "$MODE" = part ] || [ "$(wc -l < ROSTER.txt)" = 269 ] || fail "final mode with $(wc -l < ROSTER.txt) classes"
[ "$MODE" = part ] || [ "$(ls seed | tr '\n' ' ')" = "t2o_n43c t2o_n43e t2o_n43g t2o_n43h t2o_n43i t2o_n43j t2o_n43k " ] || fail "final mode takes the seven producers c e g h i j k, not: $(ls seed | tr '\n' ' ')"
[ ! -e "$WORK" ] || fail "$WORK exists already"
mkdir -p "$WORK/restore" "$WORK/objs/N43Run" "$WORK/objs/SqPack/T2/Opus/N43" || fail "no work folder $WORK"
WORKR=$(cd "$WORK" && pwd -P)
{ nproc; free -g | head -2; df -h "$WORK" | tail -1; grep -m1 'model name' /proc/cpuinfo; } > "$OUT/box.txt" 2>&1

# R: the returns
say "R: restore $(ls seed | wc -l) returns for $(wc -l < ROSTER.txt) classes (mode $MODE)"
: > "$OUT/RESTORE.tsv"; : > "$OUT/BASE_OBJECTS.txt"; rbad=0; deepbox=
[ -z "$(find seed -name 'HOME.sha256' -o -name 'NOLIST.txt')" ] || { say "R: a seed with a list made at home (HOME.sha256 / NOLIST.txt): refused"; rbad=1; }
for d in seed/*/; do
  d=${d%/}; b=${d#seed/}; L=$d/RETURN.sha256
  [ -s "$L" ] || { say "R: $b has no return list of its own: refused"; rbad=1; continue; }
  for pair in objects.tgz:objects.tgz VERDICT.tsv:VERDICT.tsv RUNS.txt:RUNS.txt SUMMARY.txt:SUMMARY.txt BOXSOURCES.sha256:SOURCES.sha256; do
    f=${pair%%:*}; g=${pair##*:}
    want=$(awk -v f="./$g" '$2 == f {print $1}' "$L"); have=$(sha256sum < "$d/$f" | cut -d' ' -f1)
    [ -n "$want" ] && [ "$want" = "$have" ] || { say "R: $b/$f is not the file ./$g of the box's return list"; rbad=1; }
  done
  tail -n 1 "$d/SUMMARY.txt" | grep -q 'job end: exit 0$' || { say "R: $b did not end with exit 0"; rbad=1; }
  [ "$(cat "$d/DONE" 2> /dev/null)" = "rc=0" ] || { say "R: $b: DONE is not rc=0"; rbad=1; }
  grep -q '"final": "Completed"' "$d/RECEIPT.json" 2> /dev/null || { say "R: $b: no final record of the service"; rbad=1; }
  for m in $BASE; do
    want=$(awk -v f="pinned/$m.lean" '$2 == f {print $1}' SOURCES.sha256); have=$(awk -v f="lean/SqPack/T2/Opus/N43/$m.lean" '$2 == f {print $1}' "$d/BOXSOURCES.sha256")
    [ -n "$want" ] && [ "$want" = "$have" ] || { say "R: $b compiled another $m.lean than the pinned one"; rbad=1; }
  done
  if grep -q -F "lean/SqPack/T2/Opus/N43/Deep43.lean" "$d/BOXSOURCES.sha256"; then   # the repair box: its classes stand on a fourth program module, compiled there
    want=$(awk '$2 == "pinned/Deep43.lean" {print $1}' SOURCES.sha256); have=$(awk '$2 == "lean/SqPack/T2/Opus/N43/Deep43.lean" {print $1}' "$d/BOXSOURCES.sha256")
    [ -n "$want" ] && [ "$want" = "$have" ] || { say "R: $b compiled another Deep43.lean than the pinned one"; rbad=1; }
    deepbox=${deepbox:+$deepbox }$b
  fi
  mkdir -p "$WORK/restore/$b" && timeout 600 tar -xzf "$d/objects.tgz" -C "$WORK/restore/$b" || { say "R: $b/objects.tgz does not unpack"; rbad=1; continue; }
  for m in $BASE; do
    o=$WORK/restore/$b/lib/lean/SqPack/T2/Opus/N43/$m.olean
    [ -s "$o" ] && echo "$b $m $(sha256sum < "$o" | cut -d' ' -f1)" >> "$OUT/BASE_OBJECTS.txt" || { say "R: $b has no object of $m"; rbad=1; }
  done
  while IFS=$'\t' read -r n st _ h; do
    [ "$st" = PROVED ] || { say "R: $b $n is $st: a box with such a line is refused"; rbad=1; continue; }
    grep -q -x -F -e "$n" ROSTER.txt || { say "R: $b $n is not in the roster"; rbad=1; continue; }
    c=${n#N43Run.}; o=$WORK/restore/$b/lib/lean/N43Run/$c.olean
    [ -s "$o" ] && [ "$(sha256sum < "$o" | cut -d' ' -f1)" = "$h" ] || { say "R: $b $n: the object is not the one of VERDICT.tsv"; rbad=1; continue; }
    [ ! -e "$WORK/objs/N43Run/$c.olean" ] || { say "R: $n comes from two boxes"; rbad=1; continue; }
    cp -p "$WORK/restore/$b/lib/lean/N43Run/$c".* "$WORK/objs/N43Run/" || { say "R: $n not copied"; rbad=1; continue; }
    printf '%s\t%s\t%s\n' "$n" "$b" "$h" >> "$OUT/RESTORE.tsv"
  done < "$d/VERDICT.tsv"
done
for m in $BASE; do
  k=$(awk -v m="$m" '$2 == m {print $3}' "$OUT/BASE_OBJECTS.txt" | sort -u | wc -l)
  [ "$k" = 1 ] || { say "R: $m.olean: $k different files on the boxes (1 wanted: no twins)"; rbad=1; }
done
first=$(ls seed | head -n 1)
for m in $BASE; do cp -p "$WORK/restore/$first/lib/lean/SqPack/T2/Opus/N43/$m".* "$WORK/objs/SqPack/T2/Opus/N43/" 2>> "$OUT/setup.log" || { say "R: program object $m not copied"; rbad=1; }; done
if [ -n "$DEEP" ]; then   # exactly one box may have compiled it
  if [ "$(wc -w <<< "$deepbox")" = 1 ] && [ -s "$WORK/restore/$deepbox/lib/lean/SqPack/T2/Opus/N43/Deep43.olean" ] && cp -p "$WORK/restore/$deepbox/lib/lean/SqPack/T2/Opus/N43/Deep43".* "$WORK/objs/SqPack/T2/Opus/N43/" 2>> "$OUT/setup.log"; then
    say "R: the fourth program object Deep43 from $deepbox: $(sha256sum < "$WORK/restore/$deepbox/lib/lean/SqPack/T2/Opus/N43/Deep43.olean" | cut -c1-12)"
  else say "R: Deep43: boxes [$deepbox], one object wanted"; rbad=1; fi
else [ -z "$deepbox" ] || { say "R: $deepbox compiled Deep43, which is not pinned"; rbad=1; }; fi
cut -f1 "$OUT/RESTORE.tsv" | sort | cmp -s - <(sort ROSTER.txt) || { say "R: the restored classes are not the roster ($(wc -l < "$OUT/RESTORE.tsv") of $(wc -l < ROSTER.txt))"; rbad=1; }
sort "$OUT/RESTORE.tsv" | cmp -s - <(cut -f1,2,4 STATEMENTS.tsv | sort) || { say "R: class, producer and object are not those of STATEMENTS.tsv"; rbad=1; }
(cd "$WORK/objs" && find . -type f | sort | xargs sha256sum) > "$OUT/OBJS.sha256" 2>> "$OUT/setup.log" || rbad=1
[ "$rbad" = 0 ] || { say "STOP: the returns do not fit; nothing is compiled"; finish 1; }
say "R done: $(wc -l < "$OUT/RESTORE.tsv") class objects, each the one of its VERDICT.tsv line, from $(ls seed | wc -l) producers, each with its own return list, exit 0 and the service's final record; program objects the same on all: $(awk '{print $2 " " substr($3, 1, 12)}' "$OUT/BASE_OBJECTS.txt" | sort -u | tr '\n' ' ')"

# 0: the toolchain
say "stage 0: the toolchain"
if [ "$LAKE" = lake ]; then
  if ! command -v git > /dev/null || ! command -v curl > /dev/null; then
    (timeout 240 apt-get update -qq && timeout 240 apt-get install -y -qq git curl ca-certificates) >> "$OUT/setup.log" 2>&1
  fi
  if [ ! -x "$HOME/.elan/bin/elan" ]; then
    curl -sSfL --max-time 120 https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -o "$WORK/elan-init.sh" >> "$OUT/setup.log" 2>&1 || fail "stage 0: elan-init.sh not fetched"
    timeout 300 sh "$WORK/elan-init.sh" -y --default-toolchain none >> "$OUT/setup.log" 2>&1 || fail "stage 0: elan install"
  fi
  export PATH=$HOME/.elan/bin:$PATH
fi
bad=0
build() {  # build LABEL SECONDS TARGET..: one lake call in the current folder, its whole log
  local label=$1 limit=$2 r; shift 2
  say "$label: lake build $* (limit $limit s)"
  timeout "$limit" $LAKE build "$@" > "$OUT/build_$label.out" 2>&1; r=$?
  echo "BUILD $label rc=$r" >> "$OUT/build_$label.out"
  grep -a -B2 -A12 "error" "$OUT/build_$label.out" | cut -c1-600 | head -n 300 > "$OUT/errors_$label.txt"
  say "$label rc=$r; modules built $(grep -a -c '\] Built ' "$OUT/build_$label.out"); error lines $(grep -a -c 'error' "$OUT/build_$label.out"); sorry warnings $(grep -a -c "declaration uses .sorry." "$OUT/build_$label.out")"
  return "$r"
}

# 1: the carrier
if [ -z "${SQ_LIB:-}" ]; then
  cp -r "$HERE/carrier" "$WORK/carrier" && cd "$WORK/carrier" || fail "no carrier"
  timeout 600 $LAKE --version >> "$OUT/setup.log" 2>&1 || fail "stage 0: lake --version"
  say "stage 0 done: $($LAKE --version 2>&1 | head -1); stage 1: lake exe cache get"
  timeout 1200 $LAKE exe cache get >> "$OUT/setup.log" 2>&1 || fail "stage 1: cache get"
  say "stage 1 done: packages $(du -sh .lake/packages 2> /dev/null | cut -f1)"
  build C 1500 SqPack.T2.Opus.Root43 || { say "the carrier does not build"; finish 3; }
  SQ_LIB=$WORK/carrier/.lake/build/lib/lean; PKGS=( "$WORK"/carrier/.lake/packages/*/.lake/build/lib/lean )
else
  read -r -a PKGS <<< "${PKG_LIBS:-}"; say "stage 1 SKIPPED (rehearsal): SqPack objects from $SQ_LIB, ${#PKGS[@]} package folders"
fi
while read -r m; do [ -e "$SQ_LIB/${m//.//}.olean" ] || { say "carrier: no object of $m"; bad=1; }; done < "$HERE/CARRIER.txt"
[ "$bad" = 0 ] || finish 3
SQR=$(cd "$SQ_LIB" && pwd -P)

# J: the farm and the join
cp -r "$HERE/join" "$WORK/join" || fail "no join package"
J=$WORK/join; F=$J/.lake/build/lib/lean
mkdir -p "$F/SqPack/T2/Opus/N43" || fail "no farm"
FR=$(cd "$F" && pwd -P)
link() { ln -s "$1" "$2" || { say "farm: no link $2"; bad=1; }; }
for p in "${PKGS[@]}"; do for e in "$p"/*; do n=${e##*/}; [ -e "$F/$n" ] || [ -L "$F/$n" ] || link "$e" "$F/$n"; done; done
for e in "$SQ_LIB"/SqPack/*; do n=${e##*/}; [ "$n" = T2 ] || link "$e" "$F/SqPack/$n"; done
for e in "$SQ_LIB"/SqPack/T2/*; do n=${e##*/}; [ "$n" = Opus ] || link "$e" "$F/SqPack/T2/$n"; done
for e in "$SQ_LIB"/SqPack/T2/Opus/*; do n=${e##*/}; [ "$n" = N43 ] || link "$e" "$F/SqPack/T2/Opus/$n"; done
for e in "$WORK"/objs/SqPack/T2/Opus/N43/*; do link "$e" "$F/SqPack/T2/Opus/N43/${e##*/}"; done
link "$WORK/objs/N43Run" "$F/N43Run"
for m in $PROOF; do [ ! -e "$F/SqPack/T2/Opus/N43/$m.olean" ] || { say "farm: an object of $m stands there before the build"; bad=1; }; done
[ ! -e "$F/N43Join" ] || { say "farm: N43Join stands there before the build"; bad=1; }
[ "$bad" = 0 ] || finish 3
say "J: farm of $(find "$F" -maxdepth 5 -type l | wc -l) links; program objects and $(ls "$WORK/objs/N43Run" | grep -c '\.olean$') class objects from the returns"
cd "$J" || fail "no join folder"
build J "${JOIN_S:-2400}" SqPack.T2.Opus.N43.Sound43 N43Join.Final N43Join.Audit || bad=1

# A: the report and the audit
reports() { tr '\n' ' ' | tr -s ' ' | grep -a -o "'[^' ]*' depends on axioms: \[[^]]*\]"; }
reports < "$OUT/build_J.out" > "$OUT/AXIOMS_raw.txt"
grep -a -F -e "'$THEOREM' depends on axioms: [" "$OUT/AXIOMS_raw.txt" | head -n 1 | sed 's/^.*depends on axioms: \[//; s/\]$//' | tr ',' '\n' | sed 's/^ *//; s/ *$//' | grep -v '^$' | sort > "$OUT/AXIOMS.txt"
nrep=$(grep -a -c -F -e "'$THEOREM' depends on axioms: [" "$OUT/AXIOMS_raw.txt")
if [ "$nrep" = 1 ] && sort "$HERE/EXPECTED.txt" | cmp -s - "$OUT/AXIOMS.txt"; then
  say "A: the report of $THEOREM is EXPECTED.txt name by name: $(wc -l < "$OUT/AXIOMS.txt") axioms, the three standard ones and $(grep -c 'native_decide' "$OUT/AXIOMS.txt") compiled evaluations"
else say "A: the report of $THEOREM is NOT EXPECTED.txt ($nrep reports, $(wc -l < "$OUT/AXIOMS.txt") names, $(wc -l < "$HERE/EXPECTED.txt") expected)"; bad=1; fi
grep -a -F -e "$THEOREM : " "$OUT/build_J.out" | grep -a -v 'AUDIT43' | head -n 3 | cut -c1-400 > "$OUT/STATEMENT.txt"
if [ "$MODE" = final ]; then
  grep -a -q -F -e "$THEOREM : SqPack.IsOptimal 43 7" "$OUT/STATEMENT.txt" && say "A: the statement: $THEOREM : SqPack.IsOptimal 43 7" || { say "A: the statement is not printed as SqPack.IsOptimal 43 7"; bad=1; }
fi
grep -a 'AUDIT43 ' "$OUT/build_J.out" | cut -c1-600 > "$OUT/AUDIT.txt"
grep -a '^LEAF \|^STD ' "$OUT/build_J.out" | sort > "$OUT/AXTYPES.txt"
grep -a '^IMPORT ' "$OUT/build_J.out" | sort > "$OUT/IMPORTS_raw.txt"
npass=$(grep -a -c "AUDIT43 PASS $THEOREM : " "$OUT/AUDIT.txt"); nfail=$(grep -a -c 'AUDIT43 FAIL' "$OUT/build_J.out")
if [ "$npass" = 1 ] && [ "$nfail" = 0 ] && { [ "$MODE" = part ] || grep -a -q "AUDIT43 PASS $THEOREM : SqPack.IsOptimal 43 7\$" "$OUT/AUDIT.txt"; }; then
  say "A: the audit inside Lean passed: the theorem's type is the written statement as an expression; $(grep -a -o 'AUDIT43 AXIOMS [0-9]* = 3 standard + [0-9]* leaves' "$OUT/AUDIT.txt" | head -n 1)"
else say "A: the audit inside Lean did NOT pass ($npass PASS lines, $nfail FAIL lines)"; bad=1; fi
if sort "$HERE/EXPECTED_TYPES.txt" | cmp -s - "$OUT/AXTYPES.txt" && [ "$(wc -l < "$OUT/AXTYPES.txt")" = $(( $(wc -l < "$HERE/ROSTER.txt") + 3 )) ]; then
  say "A: the three standard axioms and the $(grep -c '^LEAF ' "$OUT/AXTYPES.txt") native axioms have the types of EXPECTED_TYPES.txt, as printed by the audit, line by line"
else say "A: the printed types of the axioms are NOT EXPECTED_TYPES.txt ($(wc -l < "$OUT/AXTYPES.txt") lines, $(wc -l < "$HERE/EXPECTED_TYPES.txt") expected)"; bad=1; fi
if grep -a -q "sorryAx\|declaration uses .sorry." "$OUT"/build_*.out; then say "A: a log names sorry"; bad=1; fi
for m in $PROOF; do [ -s "$F/SqPack/T2/Opus/N43/$m.olean" ] && [ ! -L "$F/SqPack/T2/Opus/N43/$m.olean" ] || { say "J: no object of $m was built here"; bad=1; }; done
for m in $BASE $DEEP; do [ -L "$F/SqPack/T2/Opus/N43/$m.olean" ] || { say "J: the object of $m is not the returned one"; bad=1; }; done
built=$(sed -n 's/.*\] Built \([^ ]*\).*/\1/p' "$OUT/build_J.out" | sort | tr '\n' ' ')
say "J: compiled here: $built"

# I: what every module name resolved to (the audit's IMPORT lines: `findOLean` in the process that checked the join, links followed), with digests
nimp=$(grep -a -o 'AUDIT43 IMPORTS [0-9]*' "$OUT/AUDIT.txt" | head -n 1 | cut -d' ' -f3)
ibad=0
[ -n "$nimp" ] && [ "$(wc -l < "$OUT/IMPORTS_raw.txt")" = "$nimp" ] || { say "I: $(wc -l < "$OUT/IMPORTS_raw.txt") IMPORT lines, the audit counted ${nimp:-none}"; ibad=1; }
awk '{print $3}' "$OUT/IMPORTS_raw.txt" | sort -u | xargs -r -P "${HASH_P:-16}" -n 128 sha256sum 2>> "$OUT/setup.log" | sort -k2 > "$OUT/IMPORTS.sha256" || ibad=1
[ "$(wc -l < "$OUT/IMPORTS.sha256")" = "$(awk '{print $3}' "$OUT/IMPORTS_raw.txt" | sort -u | wc -l)" ] || { say "I: not every resolved file could be read"; ibad=1; }
want_path() {  # want_path MODULE PATH: the module must have resolved to that file
  local got; got=$(awk -v m="$1" '$2 == m {print $3}' "$OUT/IMPORTS_raw.txt")
  [ "$got" = "$2" ] || { [ "$ibad" = 2 ] || say "I: $1 resolved to ${got:-nothing}, not to $2"; ibad=2; }
}
while read -r n; do want_path "$n" "$WORKR/objs/N43Run/${n#N43Run.}.olean"; done < "$HERE/ROSTER.txt"
for m in $BASE $DEEP; do want_path "SqPack.T2.Opus.N43.$m" "$WORKR/objs/SqPack/T2/Opus/N43/$m.olean"; done
for m in $PROOF; do want_path "SqPack.T2.Opus.N43.$m" "$FR/SqPack/T2/Opus/N43/$m.olean"; done
want_path N43Join.Final "$FR/N43Join/Final.olean"
while read -r m; do want_path "$m" "$SQR/${m//.//}.olean"; done < "$HERE/CARRIER.txt"
nour=$(awk '$2 ~ /^(SqPack|N43Run|N43Join)(\.|$)/' "$OUT/IMPORTS_raw.txt" | wc -l)
[ "$nour" = $(( $(wc -l < "$HERE/ROSTER.txt") + $(wc -w <<< "$BASE $DEEP $PROOF") + 1 + $(wc -l < "$HERE/CARRIER.txt") )) ] || { say "I: $nour modules of SqPack / N43Run / N43Join in the environment: another count than roster + program + proofs + join + carrier"; ibad=1; }
# the restored objects as imported: the same digests as at R
awk -v w="$WORKR/objs/" 'NR == FNR { sub(/^\.\//, "", $2); a[w $2] = $1; next } ($2 in a) { n++; if (a[$2] != $1) bad++ } END { print n + 0, bad + 0 }' "$OUT/OBJS.sha256" "$OUT/IMPORTS.sha256" > "$OUT/imports_objs.txt"
read -r nobj nobad < "$OUT/imports_objs.txt"
[ "$nobj" = $(( $(wc -l < "$HERE/ROSTER.txt") + $(wc -w <<< "$BASE $DEEP") )) ] && [ "$nobad" = 0 ] || { say "I: restored objects among the imports: $nobj, with another digest than at R: $nobad"; ibad=1; }
if [ "$ibad" = 0 ]; then say "I: $nimp modules in the environment of the audit, each with the file it resolved to and its sha256 (IMPORTS.sha256); $nobj of them are the restored returns (classes and program, digests as at R), $(wc -l < "$HERE/CARRIER.txt") the carrier objects under $SQR, $(( $(wc -w <<< "$PROOF") + 1 )) this build"
else say "I: the record of the imports does NOT fit"; bad=1; fi

# L: the restored objects are unchanged
(cd "$WORK/objs" && sha256sum -c --quiet "$OUT/OBJS.sha256") > "$OUT/objs_check.txt" 2>&1 && say "L: the $(wc -l < "$OUT/OBJS.sha256") restored files have their digests still" || { say "L: a restored object changed"; bad=1; }

# E: the new objects, and the carrier objects that this job used
(cd "$F" && find SqPack/T2/Opus/N43 N43Join -type f | sort > "$OUT/HAVE.txt" && timeout 600 tar -czf "$OUT/objects_join.tgz" -T "$OUT/HAVE.txt") 2>> "$OUT/setup.log" || { say "archive failed"; bad=1; }
timeout 600 tar -tzf "$OUT/objects_join.tgz" 2> /dev/null | sort | cmp -s - "$OUT/HAVE.txt" && say "objects_join.tgz: $(wc -l < "$OUT/HAVE.txt") files, read back" || { say "archive: its list differs"; bad=1; }
(cd "$SQ_LIB" && while read -r m; do ls "${m//.//}".*; done < "$HERE/CARRIER.txt" | sort > "$OUT/HAVE_CARRIER.txt" && timeout 600 tar -chzf "$OUT/objects_carrier.tgz" -T "$OUT/HAVE_CARRIER.txt" && xargs sha256sum < "$OUT/HAVE_CARRIER.txt" > "$OUT/CARRIER_OBJECTS.sha256") 2>> "$OUT/setup.log" || { say "carrier archive failed"; bad=1; }
timeout 600 tar -tzf "$OUT/objects_carrier.tgz" 2> /dev/null | sort | cmp -s - "$OUT/HAVE_CARRIER.txt" && say "objects_carrier.tgz: $(wc -l < "$OUT/HAVE_CARRIER.txt") files of the $(wc -l < "$HERE/CARRIER.txt") carrier modules (objects, traces), read back" || { say "carrier archive: its list differs"; bad=1; }
if [ "$bad" = 0 ]; then say "VERDICT $THEOREM: PROVED over the returned objects (mode $MODE)"; finish 0; else say "VERDICT $THEOREM: NOT PROVED"; finish 3; fi
