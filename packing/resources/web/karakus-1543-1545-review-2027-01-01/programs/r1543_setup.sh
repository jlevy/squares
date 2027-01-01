#!/bin/bash
# Network phase: elan, the pinned toolchain, the packages at the manifest's revisions and
# Mathlib's prebuilt cache. Each host is tried once. The environment is emptied to HOME,
# PATH, ELAN_HOME, the session proxy and its CA bundle; it carries no credential.
# Usage: r1543_setup.sh WORK MATHLIBDIR
#   WORK/proj holds `git archive` of the pinned commit.
#   MATHLIBDIR is an empty directory with 7 GiB free, on any file system. Mathlib's
#   `.lake/build` is a symbolic link into it, so that the 6.8 GiB of its unpacked cache can
#   be put where there is room; in this run that was the same disk. Nothing else leaves WORK.
set -u
W=$1; R=$2
NET="env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan HTTPS_PROXY=$HTTPS_PROXY https_proxy=$HTTPS_PROXY SSL_CERT_FILE=/root/.ccr/ca-bundle.crt CURL_CA_BUNDLE=/root/.ccr/ca-bundle.crt GIT_SSL_CAINFO=/root/.ccr/ca-bundle.crt"
mkdir -p "$W/home" && cd "$W" || exit 13
$NET curl -sSfL -m 300 https://github.com/leanprover/elan/releases/latest/download/elan-x86_64-unknown-linux-gnu.tar.gz -o elan.tar.gz || exit 14
sha256sum elan.tar.gz
tar xzf elan.tar.gz && $NET ./elan-init -y --no-modify-path --default-toolchain none || exit 15
$NET elan toolchain install "$(cat "$W/proj/lean-toolchain")" || exit 16
rm -f elan.tar.gz elan-init
cd "$W/proj" || exit 17
$NET lean --version; $NET lake --version; $NET elan --version
date -u +%FT%TZ
# Check out the nine packages at the manifest's revisions without building anything.
( time $NET lake env true ) 2>&1; echo "packages_exit=$?"
[ -d .lake/packages/mathlib ] || exit 18
[ -e .lake/packages/mathlib/.lake/build ] && exit 19
mkdir -p "$R/mathlib-build" .lake/packages/mathlib/.lake && ln -s "$R/mathlib-build" .lake/packages/mathlib/.lake/build || exit 20
( time $NET lake exe cache get ) 2>&1; echo "cache_exit=$?"
date -u +%FT%TZ
