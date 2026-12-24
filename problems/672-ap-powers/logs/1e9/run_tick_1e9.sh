#!/bin/bash
# Tick #672 X=1e9: engine k=35..38 secuencial (24 hilos) + checker k=35..38 secuencial.
# Secuencial a proposito: leccion OOM 23-dic (no solapar engine+checker).
set -u
cd /opt/mathmining/672
X=1000000000
for k in 35 36 37 38; do
  echo "ENGINE k=$k start $(date -u +%FT%TZ)"
  OMP_NUM_THREADS=24 ./sieve672_static $X $k 7 > engine_1e9_k$k.log 2>&1
  echo "ENGINE k=$k end $(date -u +%FT%TZ) rc=$? $(grep -h DONE engine_1e9_k$k.log | tail -1)"
done
for k in 35 36 37 38; do
  echo "CHECKER k=$k start $(date -u +%FT%TZ)"
  ./verify672_static $X $k 7 > checker_1e9_k$k.log 2>&1
  echo "CHECKER k=$k end $(date -u +%FT%TZ) rc=$? $(grep -h VERIFYDONE checker_1e9_k$k.log | tail -1)"
done
echo "TICKDONE $(date -u +%FT%TZ)" > tick_status
cat tick_status
