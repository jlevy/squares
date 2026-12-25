#!/bin/bash
# tools/rebuild.sh: rebuild the proof of this folder from its sources and check the axioms of its final theorem.
#   bash tools/rebuild.sh            run from anywhere; the output goes to rebuild/ in this folder (OUT=... to change it)
# The stages are those of receipts/run.sh, the script of the recorded build, without its time limits, scheduling, sampling and packaging:
#   0 the files of this folder against MANIFEST.sha256, and the shared ones against the input list of the recorded build (receipts/SOURCES.sha256)
#   1 elan, the toolchain of lean/SqPack/lean-toolchain, and the compiled Mathlib (lake exe cache get)
#   A lake build of BASE.txt: definitions, checker program, soundness proofs; no evaluation
#   L the C files that Lean wrote in stage A for the modules of LINK.txt are checked against CFILES.sha256 and compiled into one
#     shared library, /tmp/t1o_nat/libTan.so; lakefile.toml loads it (--load-dynlib) into every module of the evaluations
#   B lake build of HEAD.txt: all leaf modules (one `decide +native` each), the joins, `ready` and the final theorem
#   D the axioms of the final theorem, as `#print axioms` in Head.lean reports them, must be EXPECTED.txt name by name
# Last line on success: "VERDICT <theorem>: PROVED ...".  Lake builds only what is missing, so the script can be stopped and run again.
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")/.."
HERE=$PWD; OUT=${OUT:-$HERE/rebuild}; NAT=/tmp/t1o_nat
mkdir -p "$OUT/link"; OUT=$(cd "$OUT" && pwd)
say() { echo "$(date -u +%T) $*" | tee -a "$OUT/SUMMARY.txt"; }
fail() { say "FAIL: $*"; exit 1; }
read -r KIT THEOREM < KIT.txt

# 0 the files
sha256sum --quiet -c MANIFEST.sha256 || fail "a file differs from MANIFEST.sha256"
# the recorded build's input list, without the files that are not in this folder (an internal note, the job's packaging and scheduling) and with
# its runner at receipts/run.sh
grep -vE '  (PRERUN\.md|MEMBERS\.txt|seal_payload\.py|HOURS|PILOT\.txt|WEIGHTS\.txt)$' receipts/SOURCES.sha256 | sed 's|  run\.sh$|  receipts/run.sh|' > "$OUT/inputs.sha256"
sha256sum --quiet -c "$OUT/inputs.sha256" || fail "a file differs from the input list of the recorded build"
[ "$(find lean -type f | wc -l)" = "$(grep -c '  lean/' "$OUT/inputs.sha256")" ] || fail "lean/ holds other files than the recorded build"
say "0: the files are those of MANIFEST.sha256, and lean/ and the lists are those of the recorded build"

# 1 toolchain and Mathlib
if ! command -v lake > /dev/null; then
  if [ ! -x "${ELAN_HOME:-$HOME/.elan}/bin/elan" ]; then
    curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none > "$OUT/setup.log" 2>&1 || fail "elan install"
  fi
  export PATH=${ELAN_HOME:-$HOME/.elan}/bin:$PATH
fi
cd lean/SqPack
say "1: $(lake --version 2>&1 | head -n 1)"
lake exe cache get >> "$OUT/setup.log" 2>&1 || fail "lake exe cache get"

build() {  # build LABEL LISTFILE: one lake call over the modules of the list
  local label=$1 r; mapfile -t targets < "$HERE/$2"
  say "$label: lake build, ${#targets[@]} targets of $2"
  lake build "${targets[@]}" > "$OUT/build_$label.out" 2>&1 && r=0 || r=$?
  say "$label: rc=$r, $(grep -a -c '\] Built ' "$OUT/build_$label.out" || true) modules built, $(grep -a -c 'declaration uses .sorry.' "$OUT/build_$label.out" || true) sorry warnings"
  [ "$r" = 0 ] || fail "lake build $label; see $OUT/build_$label.out"
}

# A the base
build A BASE.txt

# L the native library
PREFIX=$(lean --print-prefix); LIBS=$PREFIX/lib/lean
while read -r m; do cp ".lake/build/ir/${m//.//}.c" "$OUT/link/$m.c" || fail "no C file of $m"; done < "$HERE/LINK.txt"
(cd "$OUT/link" && sha256sum --quiet -c "$HERE/CFILES.sha256") || fail "a C file is not the pinned one"
mkdir -p "$NAT"; rm -f "$NAT/libTan.so"; objects=()
while read -r m; do
  leanc -c -O3 -DNDEBUG -fPIC -DLEAN_EXPORTING -o "$NAT/$m.o" "$OUT/link/$m.c" || fail "$m not compiled"
  objects+=("$NAT/$m.o")
done < "$HERE/LINK.txt"
leanc -shared -o "$NAT/libTan.so" "${objects[@]}" -L"$LIBS" -lleanshared -lleanshared_1 -lleanshared_2 -lInit_shared -Wl,-rpath,"$LIBS" || fail "no library"
say "L: $NAT/libTan.so, $(stat -c %s "$NAT/libTan.so") bytes, from $(wc -l < "$HERE/LINK.txt") C files that are the pinned ones"

# B the evaluations, the joins and the theorem
build B HEAD.txt

# D the axioms of the theorem
reports() { tr '\n' ' ' | tr -s ' ' | grep -a -o "'[^' ]*' depends on axioms: \[[^]]*\]" || true; }
[ -s ".lake/build/lib/lean/$KIT/Head.trace" ] || fail "no trace of $KIT.Head"
sed 's/\\n/ /g' ".lake/build/lib/lean/$KIT/Head.trace" | reports > "$OUT/AXIOMS.txt"
[ "$(sed "s/^'\([^']*\)'.*/\1/" "$OUT/AXIOMS.txt" | tr '\n' ' ')" = "$THEOREM " ] || fail "Head.lean does not report the axioms of exactly $THEOREM"
sed 's/^[^[]*\[//; s/\]$//' "$OUT/AXIOMS.txt" | tr ',' '\n' | sed 's/^ *//; s/ *$//' | sort > "$OUT/axioms_head.txt"
want=$(wc -l < "$HERE/EXPECTED.txt")
if ! cmp -s "$OUT/axioms_head.txt" "$HERE/EXPECTED.txt"; then
  fail "VERDICT $THEOREM: NOT PROVED, $(wc -l < "$OUT/axioms_head.txt") axioms; missing $(comm -13 "$OUT/axioms_head.txt" "$HERE/EXPECTED.txt" | wc -l), other $(comm -23 "$OUT/axioms_head.txt" "$HERE/EXPECTED.txt" | wc -l)"
fi
! grep -a -q 'sorryAx\|declaration uses .sorry.' "$OUT"/build_*.out || fail "a build log names sorry"
say "VERDICT $THEOREM: PROVED, its axioms are EXPECTED.txt: $want names, the three standard ones and $((want - 3)) native evaluations"
