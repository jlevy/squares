#!/bin/bash
# Toolchain download phase: proxy and CA variables only, no tokens, no git config.
set -u
S=/SCRATCH
cd "$S/lean-home"
date -u +%FT%TZ
curl -sS -L --max-time 300 -o elan.tar.gz https://github.com/leanprover/elan/releases/latest/download/elan-x86_64-unknown-linux-gnu.tar.gz
sha256sum elan.tar.gz
tar xzf elan.tar.gz
./elan-init -y --no-modify-path --default-toolchain none 2>&1 | tail -3
"$HOME/.elan/bin/elan" --version
"$HOME/.elan/bin/elan" toolchain install leanprover/lean4:v4.36.0 2>&1 | tail -5
"$HOME/.elan/bin/elan" toolchain list
"$HOME/.elan/toolchains/"*/bin/lean --version
date -u +%FT%TZ
cd "$S/ext-bystrov-tree/packing18"
"$HOME/.elan/bin/lake" exe cache get Mathlib.Analysis.Real.Sqrt Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse \
  Mathlib.Basic.Sign.Basic Mathlib.Data.Nat.Basic Mathlib.Tactic.FieldSimp \
  Mathlib.Tactic.Linarith Mathlib.Tactic.LinearCombination Mathlib.Tactic.Ring 2>&1 | tail -25
date -u +%FT%TZ
du -sh .lake 2>/dev/null
