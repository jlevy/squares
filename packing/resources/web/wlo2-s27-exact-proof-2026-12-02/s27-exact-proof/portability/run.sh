set -e
cd /w
ldd --version | head -1
g++ --version | head -1
python3 --version
uname -m
g++ -O2 -std=c++17 -ffp-contract=off engine/engine.cpp -o engine/engine
g++ -O2 -std=c++17 engine/e1check.cpp -lgmp -o engine/e1check
g++ -O2 -std=c++17 engine/check.cpp -lgmp -o engine/check
echo "built"
python3 -B projcheck.py /w/proj /w/engine /nonexistent 5,6,8,19,20 5,6,8,24,26 5,14,15,17,24 > proj.out 2>&1 &
python3 -B fpcheck.py /w/proj /w/engine /w/engine/engine ${COUNT:-300} /w/excl.json /w/engine/e1check > excl.out 2>&1
wait
echo "=== projection trees"; cat proj.out | cut -c1-200
echo "=== exclusion certificates"; tail -n 4 excl.out | cut -c1-200
echo "=== JSON"; cat excl.json
