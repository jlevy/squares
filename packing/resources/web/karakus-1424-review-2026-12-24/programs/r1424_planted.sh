#!/bin/bash
# Every planted, cut, coarsened and synthetic table of the review of issue 1424, rebuilt
# from the three certificates and de Winter's table for side 22.
# Usage: PY=python3 r1424_planted.sh TABLES OUT
#   TABLES holds cover_k19.txt, cover_k20.txt, cover_k21.txt and cover_k22.txt.
# Prints one line per file: its name, SHA-256 and exact mass. Written after the source
# was read. The names are the ones the receipts under out/ use.
set -eu
T=$1
O=$2
here=$(cd "$(dirname "$0")" && pwd)
plant() { "${PY:-python3}" -I "$here/r1424_plant.py" "$@"; }
mkdir -p "$O"
# damaged copies of the side-20 certificate
plant bytes "$T/cover_k20.txt" "$O/same-numbers-k20.txt"
plant corner "$T/cover_k20.txt" 1 "$O/corner-full-k20.txt"
plant corner "$T/cover_k20.txt" 4 "$O/corner-quarter-k20.txt"
plant block "$T/cover_k20.txt" 0 0 10000 "$O/block00-k20.txt"
plant block "$T/cover_k20.txt" 1 3 10000 "$O/block13-k20.txt"
plant block "$T/cover_k20.txt" 4 4 30 "$O/block44-30ppm-k20.txt"
plant block "$T/cover_k20.txt" 4 4 15 "$O/block44-15ppm-k20.txt"
plant line "$T/cover_k20.txt" 1 20 "$O/line1-k20.txt"
plant asym "$T/cover_k20.txt" "$O/asym-k20.txt"
plant negative "$T/cover_k20.txt" "$O/negative-k20.txt"
plant large "$T/cover_k20.txt" "$O/large-k20.txt"
plant scale "$T/cover_k20.txt" 100001 100000 "$O/scale-up-k20.txt"
plant scale "$T/cover_k20.txt" 99 100 "$O/scale-down-k20.txt"
plant mesh "$T/cover_k20.txt" "$O/mesh-k20.txt"
plant extra "$T/cover_k20.txt" "$O/extra-k20.txt"
plant short "$T/cover_k20.txt" "$O/short-k20.txt"
# de Winter's table for side 22 cut to a smaller side, at its mesh and at the finer one
plant cut "$T/cover_k22.txt" 21 2 "$O/cut21-m12.txt" "$O/cut21-m24.txt"
plant cut "$T/cover_k22.txt" 20 2 "$O/cut20-m12.txt" "$O/cut20-m24.txt"
plant cut "$T/cover_k22.txt" 19 4 "$O/cut19-m12.txt" "$O/cut19-m48.txt"
# the greatest tables of mesh 12 that lie below the certificates
plant coarsen "$T/cover_k21.txt" 2 "$O/coarse-k21-m12.txt"
plant coarsen "$T/cover_k20.txt" 2 "$O/coarse-k20-m12.txt"
plant coarsen "$T/cover_k19.txt" 4 "$O/coarse-k19-m12.txt"
# synthetic tables for the tests of the verifier; none is a cover
plant pinhole 20 24 "$O/pinhole-k20.txt"
plant pinhole 19 48 "$O/pinhole-k19.txt"
plant rough 20 24 1424 "$O/rough-k20.txt"
plant rough 19 48 1424 "$O/rough-k19.txt"
plant flat "$T/cover_k20.txt" 500 "$O/flat-k20.txt"
plant flat "$T/cover_k19.txt" 500 "$O/flat-k19.txt"
plant level 20 24 500 200 "$O/level-k20.txt"
plant level 19 48 500 200 "$O/level-k19.txt"
plant stripe 20 24 "$O/stripe-k20.txt"
plant stripe 19 48 "$O/stripe-k19.txt"
