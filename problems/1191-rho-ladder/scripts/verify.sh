#!/usr/bin/env bash
# Reproduction (fast -> full). Run from this directory.
set -e
echo "== 1. witness check (seconds, exact fractions) =="
python3 scripts/check_witness.py

echo "== 1b. gap certificate: (last UNSAT, first SAT) contains no element of S_n = {m/k^2 : k<=n} =="
python3 scripts/verify_gap.py

echo "== 2. cheap exhaustive replays (deterministic; verdict + node counts must match shipped JSONs) =="
python3 scripts/rho_dfs.py --n 24 --bound 94/81   --mode unsat --json /tmp/r24.json
python3 scripts/rho_dfs.py --n 25 --bound 341/288 --mode unsat --json /tmp/r25.json
python3 scripts/rho_dfs.py --n 26 --bound 695/576 --mode unsat --json /tmp/r26.json
python3 - <<'PY'
import json, os
pairs = [("/tmp/r24.json","data/ladder/_ladder_n24_94_81.json"),
         ("/tmp/r25.json","data/tests/rho_n25_test_341_288.json"),
         ("/tmp/r26.json","data/tests/rho_n26_test_695_576.json")]
for a,b in pairs:
    if not os.path.exists(b):
        print(b, "(shipped file absent, skip)"); continue
    x, y = json.load(open(a)), json.load(open(b))
    print("%s: replay %s/%s | shipped %s/%s" % (b, x.get("verdict"), x.get("nodes"), y.get("verdict"), y.get("nodes")))
PY

echo "== 3. full replay (optional, hours): for each data/ladder/_ladder_n<N>_<m>_<k>.json rerun"
echo "   UNSAT: python3 scripts/rho_dfs.py --n <N> --bound <m>/<k> --mode unsat"
echo "   SAT  : python3 scripts/rho_dfs.py --n <N> --bound <m>/<k> --mode sat"
echo "   single-threaded deterministic DFS: identical verdicts and node counts."
