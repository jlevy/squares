#!/bin/bash
# Build the unmodified verifier at the pin: no network, empty environment, locked, offline, one job.
# Arguments: 1 = crate directory, 2 = private CARGO_HOME holding the fetched crates, 3 = target directory.
# The crates are fetched once beforehand, with the network: cargo fetch --locked --manifest-path CRATE/Cargo.toml
set -uo pipefail
crate=$1; home=$2; target=$3
TIMEFORMAT='time: real %R user %U sys %S'
time unshare -n env -i PATH=/root/.cargo/bin:/usr/bin:/bin HOME=/root RUSTUP_HOME=/root/.rustup \
  CARGO_HOME="$home" CARGO_TARGET_DIR="$target" CARGO_NET_OFFLINE=true \
  cargo build --release --locked --offline -j 1 --manifest-path "$crate/Cargo.toml"
echo "exit: $?"
