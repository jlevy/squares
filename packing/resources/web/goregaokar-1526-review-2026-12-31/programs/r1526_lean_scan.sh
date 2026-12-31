#!/bin/bash
# Count, in each Lean file given, the tokens by which a Lean file can assert without proof or run code
# at build time. Reads the files as text; runs nothing. Usage: r1526_lean_scan.sh FILE...
set -euo pipefail
for f in "$@"; do
  echo "$(basename "$f"): $(wc -l < "$f") lines, sha256 $(sha256sum "$f" | cut -c1-64)"
  for tok in 'sorry' 'admit' 'native_decide' 'implemented_by' 'extern' 'unsafe' 'opaque' 'partial' \
             '#eval' 'run_cmd' 'run_elab' 'initialize' 'IO\.' 'ofReduceBool' 'Lean\.Elab' 'set_option'; do
    printf '  %-16s %s\n' "$tok" "$(grep -c -E "$tok" "$f" || true)"
  done
  printf '  %-16s %s\n' 'axiom decl' "$(grep -c -E '^[[:space:]]*(private |protected )?axiom[[:space:]]' "$f" || true)"
  printf '  %-16s %s\n' 'macro/elab/syntax' "$(grep -c -E '^[[:space:]]*(local |scoped )?(macro|macro_rules|elab|elab_rules|syntax|notation|declare_syntax_cat)[[:space:](]' "$f" || true)"
  printf '  %-16s %s\n' 'decide' "$(grep -c -E '\bdecide\b' "$f" || true)"
  echo "  imports: $(grep -E '^import ' "$f" | tr '\n' ';')"
done
