#!/bin/bash
# C9, a sample of Lean exclusion facts rebuilt here (issue 1114). Plumbing written by review
# lane r1114 after the checker freeze; it follows the source's lean_facts/tools/exclusion_L3/
# job_prod_v4.sh: regenerate the certificate, compare its SHA-256, write the fact module with
# the source's gen_fact.py, compile it with Lean 4.36.0 with the source's checker libraries
# loaded as plugins, and compare the SHA-256 of the .olean with the source's record
# lean_facts/records/exclusion_L3/facts_master.tsv.
# Usage: r1114_lean_facts.sh SCRATCH SRC PYTHON PROGRAMS OUT.tsv "u1,u2,u3,u4" ...
# SCRATCH holds r1114 (driver work folders, order file) and r1114-lean (elan, factproj).
S=$1; SRC=$2; PY=$3; PROG=$4; OUT=$5; shift 5
export ELAN_HOME=$S/r1114-lean/elan; export PATH=$ELAN_HOME/bin:$PATH
FP=$S/r1114-lean/factproj
TC=$ELAN_HOME/toolchains/leanprover--lean4---v4.36.0
for U in "$@"; do
  name=C_$(echo $U | tr ',' '_'); cls=class_$(echo $U | tr ',' '_')
  $PY -I -c "
import json,sys
o=json.load(open('$S/r1114/out/order-28107_5000.json'))
one=[d for d in o['N']+o['S'] if d['unowned']=='$U']
json.dump({'side':o['side'],'rows':1,'N':one,'S':[]}, open('$S/r1114/work2/order-one.json','w'))"
  rm -f $S/r1114/work2/regen.jsonl
  $PY -I $PROG/r1114_sample.py --src $SRC --bin $S/r1114/bin --work $S/r1114/work2 --board 28107_5000 --order $S/r1114/work2/order-one.json --worker 1 --minutes 30 --no-own --keep-dir $S/r1114-lean/certs --out $S/r1114/work2/regen.jsonl --checker $PROG/r1114_check.py
  cert=$S/r1114-lean/certs/$cls.cert
  if [ ! -s "$cert" ]; then printf "%s\tNOT_REGENERATED\n" $name >> $OUT; continue; fi
  csha=$(sha256sum $cert | cut -d' ' -f1)
  rec=$(grep -P "^$name\t" $SRC/lean_facts/records/exclusion_L3/facts_master.tsv | head -1)
  rcert=$(echo "$rec" | cut -f2); rolean=$(echo "$rec" | cut -f3)
  $PY -I $SRC/lean_facts/tools/exclusion_L3/gen_fact.py class master $(echo $U | tr ',' ' ') $cert $FP > /dev/null
  cd $FP; mkdir -p out
  t0=$(date +%s)
  env LEAN_PATH=$FP/.lake/build/lib/lean:$TC/lib/lean taskset -c 3 lean -j 1 -s 1048576 \
    --plugin=.lake/build/lib/libr1114facts_SqCheck.so --plugin=.lake/build/lib/libr1114facts_SqCli.so \
    --plugin=.lake/build/lib/libr1114facts_SqClass.so -o out/$name.olean -i out/$name.ilean \
    Classes_master/$name.lean > out/$name.leanout 2>&1
  rc=$?; t1=$(date +%s)
  osha=NONE; [ -s out/$name.olean ] && osha=$(sha256sum out/$name.olean | cut -d' ' -f1)
  printf "%s\tlean_exit=%s\tlean_output_bytes=%s\tseconds=%s\tcert_bytes=%s\tcert_sha256=%s\tcert_equals_fact_record=%s\tolean_sha256=%s\tolean_equals_record=%s\n" \
    $name $rc $(stat -c %s out/$name.leanout) $((t1-t0)) $(stat -c %s $cert) $csha $([ "$csha" = "$rcert" ] && echo yes || echo no) $osha $([ "$osha" = "$rolean" ] && echo yes || echo no) >> $OUT
  rm -f $cert out/$name.olean out/$name.ilean Classes_master/$name.lean
done
