#!/bin/bash
# Build the unmodified verifier at the pin: no network, empty environment, locked, offline, two jobs.
# Arguments: 1 = crate directory, 2 = private CARGO_HOME holding the fetched crates, 3 = target directory.
set -euo pipefail
crate=$1; home=$2; target=$3
exec unshare -n env -i PATH=/root/.cargo/bin:/usr/bin:/bin HOME=/root RUSTUP_HOME=/root/.rustup \
  CARGO_HOME="$home" CARGO_TARGET_DIR="$target" CARGO_NET_OFFLINE=true \
  cargo build --release --locked --offline -j 2 --manifest-path "$crate/Cargo.toml"
