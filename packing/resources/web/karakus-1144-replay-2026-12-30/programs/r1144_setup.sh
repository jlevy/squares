#!/bin/bash
# network phase: elan, pinned toolchain, packages at manifest revisions, Mathlib cache. Tried once.
set -u
W=$1
NET="env -i HOME=$W/home PATH=$W/elan/bin:/usr/bin:/bin ELAN_HOME=$W/elan HTTPS_PROXY=$HTTPS_PROXY https_proxy=$HTTPS_PROXY SSL_CERT_FILE=/root/.ccr/ca-bundle.crt CURL_CA_BUNDLE=/root/.ccr/ca-bundle.crt GIT_SSL_CAINFO=/root/.ccr/ca-bundle.crt"
mkdir -p $W/home && cd $W || exit 13
$NET curl -sSfL -m 300 https://github.com/leanprover/elan/releases/latest/download/elan-x86_64-unknown-linux-gnu.tar.gz -o elan.tar.gz || exit 14
sha256sum elan.tar.gz
tar xzf elan.tar.gz && $NET ./elan-init -y --no-modify-path --default-toolchain none || exit 15
$NET elan toolchain install leanprover/lean4:v4.36.0 || exit 16
cd $W/proj || exit 17
$NET lean --version; $NET lake --version; $NET elan --version
date -u +%FT%TZ
( time $NET lake exe cache get ) 2>&1; echo "cache_exit=$?"
date -u +%FT%TZ
