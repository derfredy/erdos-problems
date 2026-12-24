#!/usr/bin/env bash
# verify.sh — reproduction harness for the #672 claim.
#   ./scripts/verify.sh        quick tier (~2 min): controls + calibration at
#                              the site's own bound X=13,357,343 (expect found=0)
#   ./scripts/verify.sh full   claim tier: engine + independent checker at
#                              X=5e8 and X=1e9 for k=35..38
set -euo pipefail
cd "$(dirname "$0")/.."

gcc -O2 -fopenmp -o sieve672 src/sieve672.c
gcc -O2 -o verify672 src/verify672.c

fail() { echo "CONTROL FAILED: $1"; exit 1; }

echo "== control 1: planted positives (naive vs engine expectations) =="
python3 src/naive672.py 1500 2 | grep -q "k=2 l=3 n=8 d=19" || fail "planted k=2 l=3 (8*27=6^3) not found"
python3 src/naive672.py 1500 3 | grep -q "k=3 l=2 n=1 d=24" || fail "planted k=3 l=2 (1*25*49=35^2) not found"
echo "OK"

echo "== control 2: negative controls vs theorems (naive, X=1500, k=4..7: found=0) =="
for k in 4 5 6 7; do
  out=$(python3 src/naive672.py 1500 "$k")
  echo "$out" | grep -q "found=0" || fail "naive k=$k found nonzero"
done
echo "OK"

echo "== control 3: engine/checker negative control vs Euler k=4 squares, X=3000 =="
./sieve672 3000 4 2 | grep -q "found=0" || fail "engine k=4 l=2 X=3000 nonzero"
./verify672 3000 4 2 | grep -q "found=0" || fail "checker k=4 l=2 X=3000 nonzero"
echo "OK"

echo "== calibration: site's own certified bound X=13,357,343, k=35 (expect found=0) =="
./sieve672 13357343 35 7 | grep -q "found=0" || fail "calibration engine"
./verify672 13357343 35 7 | grep -q "found=0" || fail "calibration checker"
echo "OK"

if [ "${1:-}" = "full" ]; then
  for X in 500000000 1000000000; do
    for k in 35 36 37 38; do
      echo "== FULL engine X=$X k=$k =="
      ./sieve672 "$X" "$k" 7 | tail -1
      echo "== FULL checker X=$X k=$k =="
      ./verify672 "$X" "$k" 7 | tail -1
    done
  done
fi
echo "ALL CONTROLS PASS"
