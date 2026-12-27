#!/bin/bash
# Replay de la verificación Donahue v1.0.2 (Erdős #142) — contenedor mathmining-erdos
# Pasos Python de REPLICATION.md (Lean/aprobación opcional más tarde).
set -uo pipefail
BASE=/opt/mathmining/problems/142
REPO=$BASE/erdos-142-behrend-4c-signed-asymmetric
OUT=/opt/mathmining/results/142
mkdir -p "$OUT"
cd "$REPO" || exit 1

echo "=== START $(date -u) ===" | tee "$OUT/run.log"

sha256sum -c CHECKSUMS.sha256 --quiet > "$OUT/checksums.log" 2>&1 \
  && echo "checksums OK" >> "$OUT/run.log" || { echo "CHECKSUMS FAIL" >> "$OUT/run.log"; exit 1; }

echo "--- verify.py (witness n=49152 + controls) ---" | tee -a "$OUT/run.log"
python3 -I -B verify.py --dump-witness "$OUT/w.json" --controls > "$OUT/first.log" 2>&1
echo "verify.py exit=$?" | tee -a "$OUT/run.log"

echo "--- verify_independent.py ---" | tee -a "$OUT/run.log"
python3 -I -B verify_independent.py "$OUT/w.json" --controls > "$OUT/second.log" 2>&1
echo "verify_independent.py exit=$?" | tee -a "$OUT/run.log"

echo "--- correction/replay.py ---" | tee -a "$OUT/run.log"
python3 -I -B correction/replay.py "$OUT/w.json" "$OUT/first.log" "$OUT/second.log" > "$OUT/replay.log" 2>&1
echo "correction/replay.py exit=$?" | tee -a "$OUT/run.log"

echo "--- checks/test_lean_core.py ---" | tee -a "$OUT/run.log"
python3 -I -B checks/test_lean_core.py > "$OUT/lean_core.log" 2>&1
echo "test_lean_core.py exit=$?" | tee -a "$OUT/run.log"

echo "--- threshold_check.py (nuestro replay exacto de umbrales) ---" | tee -a "$OUT/run.log"
python3 -I -B "$BASE/threshold_check.py" > "$OUT/thresholds.log" 2>&1
echo "threshold_check.py exit=$?" | tee -a "$OUT/run.log"

echo "=== DONE $(date -u) ===" | tee -a "$OUT/run.log"
touch "$OUT/DONE"