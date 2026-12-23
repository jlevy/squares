#!/bin/bash
# Lane r1385: the rebuild of all 31 rows. Usage: run-rebuild.sh PY PROGRAMS WITNESSES PRIOR110 OUT [rows...]
# One core (BLAS threads off); each count under `timeout 1800`.
set -u
PY=$1; P=$2; WIT=$3; PRIOR=$4; OUT=$5; shift 5
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$OUT"
rows=${*:-68 90 103 105 108 110-listed 110-1372 127 131 132 155 156 176 180 181 182 204 208 211 229 232 234 238 239 264 271 272 299 305 306 308}
for row in $rows; do
  opts=""
  case $row in
    110-listed) file=$PRIOR ;;
    110-1372) file=$WIT/n-110.yaml; opts=$(sed -n 's/^110-1372: //p' "$P/options.txt") ;;
    *) file=$WIT/n-$(printf %03d "$row").yaml; opts=$(sed -n "s/^$row: //p" "$P/options.txt") ;;
  esac
  timeout 1800 "$PY" -I "$P/r1385_rebuild.py" "$file" --out "$OUT/rebuild-$row.json" \
    --state "$OUT/state-$row.json" $opts 2> "$OUT/rebuild-$row.log" | tail -1
done
