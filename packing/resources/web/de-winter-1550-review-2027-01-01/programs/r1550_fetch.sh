#!/bin/bash
# How the source of issue 1550 was obtained: a clone that is never checked out, and the four folders the
# review reads extracted at the pin into a directory that holds nothing else. Nothing from the source is run.
# Argument: 1 = a scratch directory outside the repository. Needs github.com.
set -euo pipefail
S=$1; pin=1b8f6002500fa2dbfe03d319553c1c65a6a3a7fa
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$S/src/pin"
git -c core.hooksPath=/dev/null clone -q --no-checkout https://github.com/JoostdeWinter/square-packing.git "$S/src/clone"
git --git-dir="$S/src/clone/.git" archive "$pin" lower_bounds_jan01 s58_proof s93_s217_proof s188_proof LICENSE | tar -x -C "$S/src/pin"
( cd "$S/src/pin/lower_bounds_jan01" && sha256sum -c SHA256SUMS | tail -n 1 && sha256sum -c SHA256SUMS | grep -c ': OK$' )
bash "$here/r1550_identity.sh" "$S/src/clone/.git" "$pin"
