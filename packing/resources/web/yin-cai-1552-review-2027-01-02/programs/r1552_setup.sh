#!/bin/bash
# Network phase: elan, the pinned toolchain, the packages at the manifest's revisions and
# Mathlib's prebuilt cache. Each host is tried once. The environment is emptied to HOME,
# PATH, ELAN_HOME, the session proxy and its CA bundle; it carries no credential.
# Usage: r1552_setup.sh WORK
#   WORK/src holds `git archive` of the pinned commit (lean/ and lean-asymptotic/ inside).
# Mathlib's unpacked cache stays inside WORK/src/lean-asymptotic/.lake.
set -u
W=$1
NET="env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan HTTPS_PROXY=$HTTPS_PROXY https_proxy=$HTTPS_PROXY SSL_CERT_FILE=/root/.ccr/ca-bundle.crt CURL_CA_BUNDLE=/root/.ccr/ca-bundle.crt GIT_SSL_CAINFO=/root/.ccr/ca-bundle.crt"
mkdir -p "$W/home" && cd "$W" || exit 13
$NET curl -sSfL -m 300 https://github.com/leanprover/elan/releases/latest/download/elan-x86_64-unknown-linux-gnu.tar.gz -o elan.tar.gz || exit 14
sha256sum elan.tar.gz
tar xzf elan.tar.gz && $NET ./elan-init -y --no-modify-path --default-toolchain none || exit 15
cmp "$W/src/lean/lean-toolchain" "$W/src/lean-asymptotic/lean-toolchain" || exit 21
$NET elan toolchain install "$(cat "$W/src/lean-asymptotic/lean-toolchain")" || exit 16
rm -f elan.tar.gz elan-init
cd "$W/src/lean-asymptotic" || exit 17
$NET lean --version; $NET lake --version; $NET elan --version
date -u +%FT%TZ
# Check out the nine packages at the manifest's revisions without building anything.
( time $NET lake env true ) 2>&1; echo "packages_exit=$?"
[ -d .lake/packages/mathlib ] || exit 18
for p in .lake/packages/*; do echo "$(basename "$p") $(git -C "$p" rev-parse HEAD)"; done
git diff --no-index --stat "$W/manifest.orig.json" lake-manifest.json; echo "manifest_changed=$?"
( time $NET lake exe cache get ) 2>&1; echo "cache_exit=$?"
date -u +%FT%TZ
