#!/usr/bin/env bash
# Replays every clean-room check of the review of issue 1163 (lane r1163).
# X146, X293, X227: the extracted archives (exact-146.zip, exact-293.zip,
# exact-227-polynomial.zip of JoostdeWinter/square-packing at ea30ecbcba55);
# OUT: an empty directory for the receipts; PY: the project's Python 3.14.
# Python reads the archives with -I; nothing in them is executed.
set -euo pipefail
: "${X146:?}" "${X293:?}" "${X227:?}" "${OUT:?}" "${PY:?}"
P="$(cd "$(dirname "$0")" && pwd)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
JOBS="${JOBS:-3}"
A="$X146/n146"; N="$X293/n293"; C="$N/contact-obstructions"; F="$A/degree-146/family"
R146="$A/stationary-146-293/n146"; R293="$N/stationary-146-293/n293"
val() { "$PY" -I -c "import json,sys;print(json.load(open(sys.argv[1]))['values'][int(sys.argv[2])][:100])" "$1" "$2"; }
S146=12.5837821901518603421666707751752928519257509578664308858228003637773069207745
S293=17.6230652120607017704573335949479725202120692172770423
S227=15.5636256523251490846368074671779862145639305985610624611663
Y227=-0.3045494244165503674772973745033670315908539777682996301944083709339327
REG146=12583782190151860342292508597077/1000000000000000000000000000000
REG293=17623065212060701770633564247069/1000000000000000000000000000000
REG227=7781812826162574542396221861851/500000000000000000000000000000
A146="$(val "$R146/reduced.json" 1)"; B293="$(val "$R293/reduced.json" 2)"
# ONLY: an optional regular expression; only the steps whose tag matches it are run,
# so that the sections can run side by side (the receipts are the same).
run() {
  if [[ -n "${ONLY:-}" && ! "$1" =~ $ONLY ]]; then return 0; fi
  echo "== $1 $(date -u +%H:%M:%S)"; shift; "$PY" -I "$@" > /dev/null
}

# M1, M2: roots, irreducibility, Galois groups (own primes from 10007)
run poly-146-side  "$P/r1163_poly.py" --coeffs "$A/degree-146/side-polynomial.json.gz"  --stated $S146 --issue 12.583782190151860342166670775175 --register $REG146 --label n146_side  --out "$OUT/n146-side.json"  --jobs "$JOBS"
run poly-146-angle "$P/r1163_poly.py" --coeffs "$A/degree-146/angle-polynomial.json.gz" --stated "$A146" --label n146_angle --out "$OUT/n146-angle.json" --jobs "$JOBS"
run poly-293-side  "$P/r1163_poly.py" --coeffs "$N/degree-293/side-polynomial.json.gz"  --stated $S293 --issue 17.623065212060701770457333594947 --register $REG293 --label n293_side  --out "$OUT/n293-side.json"  --jobs "$JOBS"
run poly-293-angle "$P/r1163_poly.py" --coeffs "$N/degree-293/angle-polynomial.json.gz" --stated "$B293" --label n293_angle --out "$OUT/n293-angle.json" --jobs "$JOBS"
run poly-227-side  "$P/r1163_poly.py" --coeffs "$X227/n227-side.json"  --stated $S227 --register $REG227 --label n227_side  --out "$OUT/n227-side.json"  --jobs "$JOBS"
run poly-227-angle "$P/r1163_poly.py" --coeffs "$X227/n227-angle.json" --stated=$Y227 --label n227_angle --out "$OUT/n227-angle.json" --jobs "$JOBS"

# M3: the side polynomial against the angle polynomial through the stated map
run bridge-146 "$P/r1163_bridge.py" --side "$A/degree-146/side-polynomial.json.gz" --angle "$A/degree-146/angle-polynomial.json.gz" --num=-13,-22,7 --den=-1,-2,1 --stated-angle "$A146" --stated-side $S146 --label n146_bridge --out "$OUT/n146-bridge.json"
run bridge-293 "$P/r1163_bridge.py" --side "$N/degree-293/side-polynomial.json.gz" --angle "$N/degree-293/angle-polynomial.json.gz" --num=-18,-32,-8,-28,10 --den=-1,-2,0,-2,1 --stated-angle "$B293" --stated-side $S293 --label n293_bridge --out "$OUT/n293-bridge.json"
run bridge-227 "$P/r1163_bridge.py" --side "$X227/n227-side.json" --angle "$X227/n227-angle.json" --num=-16,28,10 --den=-1,2,1 --stated-angle=$Y227 --stated-side $S227 --label n227_bridge --out "$OUT/n227-bridge.json"

# M4, M6 equality: geometry and signed contact sets
run geom-146 "$P/r1163_geom.py" --system "$R146/system.json" --contacts "$F/contact-set.json" --out "$OUT/n146-geometry.json"
run geom-293 "$P/r1163_geom.py" --system "$R293/system.json" --contacts "$C/contact-set-A.json" "$C/contact-set-B.json" --out "$OUT/n293-geometry.json"

# exact elimination of the slides, Krawczyk test, back-substitution
run reduce-146 "$P/r1163_reduce.py" --system "$R146/system.json" --reduced "$R146/reduced.json" --contacts "$F/contact-set.json" --targets "$F/f0.json" "$F/f1.json" "$F/f2.json" --rows-out "$OUT/n146-rows" --out "$OUT/n146-reduce.json"
run reduce-293 "$P/r1163_reduce.py" --system "$R293/system.json" --reduced "$R293/reduced.json" --contacts "$C/contact-set-A.json" "$C/contact-set-B.json" --targets "$N/F.json" "$N/G.json" "$N/H.json" --rows-out "$OUT/n293-rows" --kkt-from-targets --out "$OUT/n293-reduce.json"
run reduce-293-reduced-json "$P/r1163_reduce.py" --system "$R293/system.json" --reduced "$R293/reduced.json" --out "$OUT/n293-reduce-reduced-json.json"

# M5 and the sampled part of M6: projection, interval Euclid, scan, lifts
run proj-146 "$P/r1163_projection.py" --projection "$A/projection-146/P.json" --reduced "$R146/reduced.json" --outer t1 --angle-coeffs "$A/degree-146/angle-polynomial.json.gz" --trials 20 --out "$OUT/n146-projection.json"
run lift-146-contacts "$P/r1163_projection.py" --projection "$A/projection-146/P.json" --reduced "$R146/reduced.json" --outer t1 --angle-coeffs "$A/degree-146/angle-polynomial.json.gz" --skip euclid,scan --trials 20 --solve "$OUT/n146-rows-contact-set.json" --out "$OUT/n146-lift-contacts.json"
run proj-293 "$P/r1163_projection.py" --projection "$N/degree-293/bivariate.json" --reduced "$R293/reduced.json" --outer t2 --angle-coeffs "$N/degree-293/angle-polynomial.json.gz" --trials 20 --out "$OUT/n293-projection.json"
for z in A B; do
  run "lift-293-contacts-$z" "$P/r1163_projection.py" --projection "$N/degree-293/bivariate.json" --reduced "$R293/reduced.json" --outer t2 --angle-coeffs "$N/degree-293/angle-polynomial.json.gz" --skip euclid --trials 20 --solve "$OUT/n293-rows-contact-set-$z.json" --out "$OUT/n293-lift-contacts-$z.json"
done

# global real-root counts, 30-minute cap each
run realroots-227 "$P/r1163_realroots.py" --coeffs "$X227/n227-side.json" --stated $S227 --label n227_side --out "$OUT/n227-realroots.json"
run realroots-146 "$P/r1163_realroots.py" --coeffs "$A/degree-146/angle-polynomial.json.gz" --stated "$A146" --label n146_angle --out "$OUT/n146-realroots.json"
run realroots-293 "$P/r1163_realroots.py" --coeffs "$N/degree-293/angle-polynomial.json.gz" --stated "$B293" --label n293_angle --out "$OUT/n293-realroots.json"

# controls
run controls-146 "$P/r1163_controls.py" --coeffs "$A/degree-146/side-polynomial.json.gz" --stated $S146 --register $REG146 --out "$OUT/controls-n146-polynomial.json" --jobs "$JOBS"
run controls-293 "$P/r1163_controls.py" --coeffs "$N/degree-293/side-polynomial.json.gz" --stated $S293 --register $REG293 --light --out "$OUT/controls-n293-polynomial.json" --jobs "$JOBS"
run controls-227 "$P/r1163_controls.py" --coeffs "$X227/n227-side.json" --stated $S227 --register $REG227 --light --out "$OUT/controls-n227-polynomial.json" --jobs "$JOBS"
for mut in angle0 num_top; do
  run "K10-K11-146-$mut" "$P/r1163_bridge.py" --mutate $mut --side "$A/degree-146/side-polynomial.json.gz" --angle "$A/degree-146/angle-polynomial.json.gz" --num=-13,-22,7 --den=-1,-2,1 --stated-angle "$A146" --stated-side $S146 --label n146_bridge_$mut --out "$OUT/controls-n146-bridge-$mut.json"
  run "K10-K11-293-$mut" "$P/r1163_bridge.py" --mutate $mut --side "$N/degree-293/side-polynomial.json.gz" --angle "$N/degree-293/angle-polynomial.json.gz" --num=-18,-32,-8,-28,10 --den=-1,-2,0,-2,1 --stated-angle "$B293" --stated-side $S293 --label n293_bridge_$mut --out "$OUT/controls-n293-bridge-$mut.json"
  run "K10-K11-227-$mut" "$P/r1163_bridge.py" --mutate $mut --side "$X227/n227-side.json" --angle "$X227/n227-angle.json" --num=-16,28,10 --den=-1,2,1 --stated-angle=$Y227 --stated-side $S227 --label n227_bridge_$mut --out "$OUT/controls-n227-bridge-$mut.json"
done
for c in shrink copy perturb; do
  run "K12-K14-146-$c" "$P/r1163_geom.py" --system "$R146/system.json" --control $c --out "$OUT/controls-n146-geometry-$c.json"
  run "K12-K14-293-$c" "$P/r1163_geom.py" --system "$R293/system.json" --control $c --out "$OUT/controls-n293-geometry-$c.json"
done
run K16-146 "$P/r1163_geom.py" --system "$R146/system.json" --contacts "$F/contact-set.json" --flip-record 7 --out "$OUT/controls-n146-contact-flip.json"
run K17-146 "$P/r1163_geom.py" --system "$R146/system.json" --contacts "$F/contact-set.json" --replace-record 0,19,29 --out "$OUT/controls-n146-contact-replace.json"
run K16-293 "$P/r1163_geom.py" --system "$R293/system.json" --contacts "$C/contact-set-A.json" "$C/contact-set-B.json" --flip-record 7 --out "$OUT/controls-n293-contact-flip.json"
run K17-293 "$P/r1163_geom.py" --system "$R293/system.json" --contacts "$C/contact-set-A.json" "$C/contact-set-B.json" --replace-record 0,173,185 --out "$OUT/controls-n293-contact-replace.json"
echo done
