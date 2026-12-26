#!/bin/sh
# run_paley.sh — driver for the #78 Paley clique sweep on mathmining (.70).
# Computes exact ω(P_p) for every prime p ≡ 1 (mod 4) in (1669, 10000].
# 23 parallel workers (host has 24 cores; 1 reserved for the #271 job).
# Phase 1: forward vertex order. Phase 2: reversed order (independent search
# path — ω must match; mismatch => xcheck FAIL). Aggregate + DONE marker.
set -u
BIN=/opt/mathmining/src/paley78
OUT=/opt/mathmining/results/paley78
mkdir -p "$OUT"
cd "$OUT" || exit 1
$BIN primes 1669 10000 > primes.txt
N=$(wc -l < primes.txt)
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ) primes=$N" > run.log
cat primes.txt | xargs -P 23 -I{} sh -c "$BIN one {} > r_{}.txt 2> e_{}.log"
echo "phase1 $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> run.log
cat primes.txt | xargs -P 23 -I{} sh -c "$BIN one {} rev > rrev_{}.txt 2> eerr_{}.log"
echo "phase2 $(date -u +%Y-%m-%dT%H:%M:%SZ)" >> run.log
: > results_paley.txt
: > xcheck_fail.txt
for p in $(cat primes.txt); do
    w1=$(sed -n 's/.*omega=\([0-9]*\).*/\1/p' "r_$p.txt" | head -1)
    w2=$(sed -n 's/.*omega=\([0-9]*\).*/\1/p' "rrev_$p.txt" | head -1)
    if [ -z "$w1" ] || [ -z "$w2" ]; then
        echo "$p MISSING fwd=$w1 rev=$w2" >> xcheck_fail.txt
        continue
    fi
    if [ "$w1" != "$w2" ]; then
        echo "$p MISMATCH fwd=$w1 rev=$w2" >> xcheck_fail.txt
    fi
    echo "$p $w1 $([ "$w1" = "$w2" ] && echo OK || echo FAIL)" >> results_paley.txt
done
sort -k2 -n -k1 results_paley.txt > results_sorted.txt
touch DONE_paley
echo "done $(date -u +%Y-%m-%dT%H:%M:%SZ) results=$(wc -l < results_sorted.txt) xcheck_fail=$(wc -l < xcheck_fail.txt)" >> run.log
