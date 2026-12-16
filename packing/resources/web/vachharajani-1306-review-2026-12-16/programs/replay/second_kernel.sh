#!/bin/bash
# Export named constants of one of this lane's compiled modules, with everything under them,
# using the toolchain's leanexport, and check the export with nanoda_bin, a type checker
# written in Rust and separate from Lean's kernel. Only propext, Classical.choice and
# Quot.sound are permitted; any other axiom is a hard error. No network, empty environment.
# Usage: second_kernel.sh LABEL MODULE CONSTANT...
set -u
S=${S:?scratch directory}
T=$S/lean-home/.elan/toolchains/leanprover--lean4---v4.36.0
B=$S/r1306/build/SqPack
N=$S/r1306/nanoda
label=$1; module=$2; shift 2
p=$(cd "$B" && env -i HOME="$S/r1306/home" PATH="$T/bin:/usr/bin:/bin" lake env printenv LEAN_PATH)
start=$(date +%s)
unshare -n env -i HOME="$S/r1306/home" PATH="$T/bin:/usr/bin:/bin" LEAN_PATH="$p:$S/r1306/lean" \
  taskset -c 3 timeout 1800 leanexport "$module" -- "$@" > "$N/$label.export" 2> "$N/$label.export.err"
rc1=$?
mid=$(date +%s)
decls=$(printf '"%s",' "$@"); decls="[${decls%,}]"
cat > "$N/$label.json" <<JSON
{
 "export_file_path": "$N/$label.export",
 "use_stdin": false,
 "permitted_axioms": ["propext", "Classical.choice", "Quot.sound"],
 "unpermitted_axiom_hard_error": true,
 "nat_extension": true,
 "string_extension": true,
 "pp_declars": $decls,
 "pp_to_stdout": true,
 "print_success_message": true
}
JSON
unshare -n env -i PATH="/usr/bin:/bin" taskset -c 3 timeout 3600 "$T/bin/nanoda_bin" "$N/$label.json" > "$N/$label.out" 2>&1
rc2=$?
end=$(date +%s)
printf '{"label":"%s","module":"%s","constants":%s,"export_rc":%d,"export_seconds":%d,"export_bytes":%d,"export_sha256":"%s","nanoda_rc":%d,"nanoda_seconds":%d,"last_line":"%s"}\n' \
  "$label" "$module" "$decls" "$rc1" "$((mid-start))" "$(stat -c %s "$N/$label.export")" \
  "$(sha256sum "$N/$label.export" | cut -d' ' -f1)" "$rc2" "$((end-mid))" "$(tail -1 "$N/$label.out" | tr -d '"')" \
  >> "$S/r1306/out/second-kernel-log.jsonl"
tail -1 "$S/r1306/out/second-kernel-log.jsonl"
