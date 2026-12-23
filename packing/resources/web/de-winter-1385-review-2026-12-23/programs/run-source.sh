#!/bin/bash
# Lane r1385: the source's data through the adapters.
# Usage: run-source.sh PY PROGRAMS ARCHIVE WITNESSES PRIOR110 OUT [rows...]
# With no rows named it also runs `pins` on the house witnesses of the five counts where
# the source reports a kernel (176, 182, 208, 234, 306).
# Rows are the `packing` values of the archive's sides.csv. One core; each step under `timeout 1800`.
set -u
PY=$1; P=$2; A=$3; WIT=$4; PRIOR=$5; OUT=$6; shift 6
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$OUT"
all=${*:+no}
rows=${*:-68 90 103 105 108 110listed 110 127 131 132 155 156 176 180 181 182 204 208 211 229 232 234 238 239 264 271 272 299 305 306 308}
for row in $rows; do
  case $row in
    110listed) house=$PRIOR ;;
    *) house=$WIT/n-$(printf %03d "$row").yaml ;;
  esac
  timeout 1800 "$PY" -I "$P/r1385_source.py" system "$A" "$row" --out "$OUT/system-$row.json" 2> "$OUT/system-$row.log" | tail -1
  timeout 1800 "$PY" -I "$P/r1385_source.py" coords "$A" "$row" "$house" --out "$OUT/coords-$row.json" \
    --state "$OUT/coords-state-$row.json" 2> "$OUT/coords-$row.log" | tail -1
done
if [ -z "$all" ]; then
  for n in 176 182 208 234 306; do
    timeout 1800 "$PY" -I "$P/r1385_source.py" pins "$WIT/n-$n.yaml" --out "$OUT/pins-house-$n.json" \
      2> "$OUT/pins-house-$n.log" | tail -1
  done
fi
