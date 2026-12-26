#!/bin/sh
# run1095.sh — driver for Erdős #1095 (Erdős–Selfridge g(k) table extension)
#
# Gate 1 (fail-fast): anchor — solver must reproduce OEIS A003458 k=1..41
# exactly, or the sweep never runs.
# Gate 2: contract — stop-file /tmp/STOP_1095, wall-clock cap, per-k and
# mid-scan checkpoints, resume by default (kill never corrupts).
#
# Env overrides: FROM (default 42), TO (default 70), CAP hours (default 3.5),
# NMAX (default 2000000000), STOPFILE.
set -e
cd "$(dirname "$0")"

FROM="${FROM:-42}"
TO="${TO:-70}"
CAP="${CAP:-3.5}"
NMAX="${NMAX:-2000000000}"
STOPFILE="${STOPFILE:-/tmp/STOP_1095}"

echo "== 1095-esfn run $(date -u +%FT%TZ) =="

echo "-- anchor gate --"
./g1095 anchor > anchor.log 2>&1 || { echo "ANCHOR RUN FAILED"; cat anchor.log; exit 1; }
grep -q "ANCHOR PASS 41/41" anchor.log || { echo "ANCHOR FAIL — sweep aborted"; tail -5 anchor.log; exit 1; }
tail -1 anchor.log

echo "-- reviewer (independent, Lucas route) --"
python3 checks/reviewer/reviewer.py > reviewer.log 2>&1 || { echo "REVIEWER FAIL"; cat reviewer.log; exit 1; }
tail -1 reviewer.log

echo "-- sweep k=${FROM}..${TO} cap=${CAP}h --"
./g1095 sweep --from "$FROM" --to "$TO" --cap "$CAP" --nmax "$NMAX" \
    --stopfile "$STOPFILE" --outdir results
echo "== done $(date -u +%FT%TZ) =="