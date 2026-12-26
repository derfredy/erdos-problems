#!/bin/sh
# run.sh — recipe #938 pow3ap: anchor gate + extensión exhaustiva.
# Determinista, sin agente. Corre en el contenedor mathmining (.70).
# Layout esperado: /opt/mathmining/938-pow3ap/{solver,checks/reviewer,results}
set -u
cd /opt/mathmining/938-pow3ap || exit 1
mkdir -p results
echo "[run] $(date -u +%FT%TZ) start"

gcc -O2 -o solver/pow3ap solver/pow3ap.c || { echo "[run] BUILD FAIL"; exit 1; }

# 1) ANCLA: debe reproducir la frontera publicada (18 progresiones <= 1e14).
#    Si no coincide, el job ABORTA (fail-fast; nada se envía con solver sin anclar).
nice -n 19 solver/pow3ap 100000000000000 > results/anchor-1e14.txt 2> results/anchor-1e14.err
grep -q '^# progressions=18$' results/anchor-1e14.txt \
  || { echo "[run] ANCLA FAIL — abort"; exit 1; }
echo "[run] ancla OK (18 progresiones <= 1e14)"

# 2) reviewer independiente sobre la ancla (re-derivación Python completa).
python3 checks/reviewer/verify938.py anchor results/anchor-1e14.txt \
  || { echo "[run] REVIEWER anchor FAIL — abort"; exit 1; }

# 3) claim principal: extensión exhaustiva hasta 1e17.
nice -n 19 solver/pow3ap 100000000000000000 > results/ext-1e17.txt 2> results/ext-1e17.err
python3 checks/reviewer/verify938.py check results/ext-1e17.txt \
  || { echo "[run] REVIEWER 1e17 FAIL"; exit 1; }

# 4) stretch: 1e18 (best-effort; el resultado 1e17 ya está a salvo).
nice -n 19 solver/pow3ap 1000000000000000000 > results/ext-1e18.txt 2> results/ext-1e18.err \
  || echo "[run] 1e18 falló (rc=$?) — 1e17 stands"
[ -s results/ext-1e18.txt ] && python3 checks/reviewer/verify938.py check results/ext-1e18.txt \
  || true

echo "[run] $(date -u +%FT%TZ) ALL-DONE"
