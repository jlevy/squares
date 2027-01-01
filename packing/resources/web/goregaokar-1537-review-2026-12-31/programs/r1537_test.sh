#!/bin/bash
# The source's own tests (lib.rs, 12 tests): no network, empty environment, locked, offline, one job.
# Arguments as r1537_build.sh: 1 = crate directory, 2 = private CARGO_HOME, 3 = target directory.
set -uo pipefail
crate=$1; home=$2; target=$3
TIMEFORMAT='time: real %R user %U sys %S'
time unshare -n env -i PATH=/root/.cargo/bin:/usr/bin:/bin HOME=/root RUSTUP_HOME=/root/.rustup \
  CARGO_HOME="$home" CARGO_TARGET_DIR="$target" RAYON_NUM_THREADS=1 \
  cargo test --release --locked --offline -j 1 --manifest-path "$crate/Cargo.toml" -- --test-threads 1
echo "exit: $?"
