#!/usr/bin/env python3
"""Erdos #1191 — rho_n ladder: walk candidate bounds upward until the first SAT.

rho_n is the smallest fraction m/k^2 (k<=n) admitting a Golomb ruler
0=b_0<...<b_n with max_j b_j/j^2 <= m/k^2. We know:
  - UNSAT at 147/128 (rho_22 value, monotonicity + site table)
  - UNSAT at 139/121 (exhaustive, 370,999 nodes)
Upper bound: greedy extension of the site's n=21 witness (+546, then the
smallest admissible mark beyond the bound) gives a valid ruler; its max ratio
caps rho_n.

Protocol (site's predecessor machinery): walk candidates V in ASCENDING order
from the last UNSAT bound to the UB; the first SAT at V* gives rho_n = V*
exactly, because every candidate below V* was tested UNSAT.

Usage:
    python3 rho_ladder.py --n 23 --from 139/121 [--ub 608/529] [--max-steps 40]
    python3 rho_ladder.py --n 23 --from 139/121 --ub 608/529 --bisect \
        [--stop-file STOP] [--resume]

Contrato (TASK.md): stop-file `_bisect_n{n}_STOP` (o --stop-file) chequeado cada ~2 s
durante DFS y entre pasos; checkpoint de intervalo en `_bisect_n{n}_state.json` tras
cada paso (atomic write); `--resume` retoma desde el checkpoint sin repetir pasos.
Sin límites hardcodeados; presupuesto algorítmico = node-cap por DFS.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from fractions import Fraction

PY = sys.executable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import tg_report  # NORMA estricta: reporte Telegram (bot vendedor)
except Exception:  # la norma NUNCA debe tumbar el job si falta el módulo
    class _NoOp:
        class Reporter:
            def __init__(self, *a, **k):
                pass
            def start(self, *a, **k):
                pass
            def progress(self, *a, **k):
                pass
            def finish(self, *a, **k):
                pass
    tg_report = _NoOp()


def candidates_between(lo, hi, n):
    """All fractions m/k^2 in (lo, hi], k<=n, sorted ascending, deduplicated."""
    seen = {}
    for k in range(1, n + 1):
        m0 = int((lo * k * k).__floor__()) + 1
        m1 = int((hi * k * k).__ceil__())
        for m in range(m0, m1 + 1):
            f = Fraction(m, k * k)
            if lo < f <= hi:
                seen[f] = (m, k)
    return sorted(seen.items())


def _atomic_write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f)
    os.replace(tmp, path)


def run_dfs(n, bound, stop_file=None):
    """Run rho_dfs.py in sat mode; return (verdict, nodes, seconds, marks).

    stop_file: si existe, se termina el DFS hijo (poll cada 2 s) y se
    devuelve ("STOPPED", ...) — el llamador guarda checkpoint y sale limpio.
    """
    jf = f"_ladder_n{n}_{bound.numerator}_{bound.denominator}.json"
    proc = subprocess.Popen(
        [PY, "rho_dfs.py", "--n", str(n), "--bound", str(bound), "--mode", "sat",
         "--node-cap", "400000000", "--json", jf],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        while True:
            try:
                out, err = proc.communicate(timeout=2.0)
                break
            except subprocess.TimeoutExpired:
                if stop_file and os.path.exists(stop_file):
                    proc.terminate()
                    try:
                        proc.communicate(timeout=10)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.communicate()
                    return "STOPPED", -1, -1, None
    except Exception:
        proc.kill()
        raise
    out = (out or "") + (err or "")
    if "SAT in" in out:
        try:
            data = json.load(open(jf))
            return "SAT", data.get("nodes", -1), data.get("seconds", -1), data["marks"]
        except Exception:
            return "SAT", -1, -1, None
    if "UNSAT (exhaustive" in out:
        try:
            data = json.load(open(jf))
            return "UNSAT", data.get("nodes", -1), data.get("seconds", -1), None
        except Exception:
            return "UNSAT", -1, -1, None
    if "INCONCLUSIVE" in out or "node cap" in out:
        return "CAP", -1, -1, None
    return "ERROR", out[:300], None, None


def bisect_first_sat(n, cands, rep=None, stop_file=None, state_path=None, resume=False, meta=None):
    """Binary search the sorted candidate list for the first SAT fraction.

    SAT is monotone in V (a ruler valid at V is valid at any V' > V), so the
    first SAT candidate IS rho_n. Precondition: cands[-1] SAT (valid UB
    witness, verified by caller). Returns (status, candidate, marks) with
    status in {EXACT, STOPPED, ABORT}; marks may be None if the answer is the
    UB candidate itself (never tested inside the loop) — caller falls back to
    the UB witness marks.

    Contrato checkpoint/resume (TASK.md): tras cada paso el estado del
    intervalo (lo_i, hi_i, best_marks) se escribe atómicamente en state_path;
    con resume=True se carga el checkpoint previo y se continúa sin repetir
    pasos. meta (dict con lo/hi/ub_verified/ub_marks) se fusiona en cada
    escritura de checkpoint.
    """
    meta = dict(meta or {})
    best_marks = None
    if resume and state_path and os.path.exists(state_path):
        with open(state_path) as f:
            st = json.load(f)
        lo_i, hi_i = st["lo_i"], st["hi_i"]
        best_marks = st.get("best_marks")
        print(f"  resume: checkpoint loaded — intervalo [{lo_i + 1}, {hi_i + 1}] de {len(cands)} candidatos")
    else:
        lo_i, hi_i = 0, len(cands) - 1

    def save_state():
        if not state_path:
            return
        payload = dict(meta)
        payload.update({"n": n, "lo_i": lo_i, "hi_i": hi_i, "best_marks": best_marks,
                        "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        _atomic_write_json(state_path, payload)

    step = 0
    while lo_i < hi_i:
        if stop_file and os.path.exists(stop_file):
            print("  stop-file detected — checkpoint saved, exiting clean")
            save_state()
            return "STOPPED", None, None
        mid = (lo_i + hi_i) // 2
        V, (m, k) = cands[mid]
        verdict, nodes, secs, marks = run_dfs(n, V, stop_file=stop_file)
        tag = f"{V} ~ {float(V):.6f}"
        step += 1
        if verdict == "STOPPED":
            print("  stop-file during DFS — checkpoint saved, exiting clean")
            save_state()
            return "STOPPED", None, None
        if verdict == "SAT":
            print(f"  mid[{mid+1}/{len(cands)}] {tag}: SAT ({nodes} nodes, {secs:.1f}s) -> go lower")
            if rep:
                rep.progress(f"paso {step}: {tag} SAT ({nodes} nodos, {secs:.0f}s) → bajar", force=True)
            hi_i = mid
            best_marks = marks
        elif verdict == "UNSAT":
            print(f"  mid[{mid+1}/{len(cands)}] {tag}: UNSAT ({nodes} nodes, {secs:.1f}s) -> go higher")
            if rep:
                rep.progress(f"paso {step}: {tag} UNSAT ({nodes} nodos, {secs:.0f}s) → subir", force=True)
            lo_i = mid + 1
        else:
            # run_dfs devuelve el texto crudo en `nodes` cuando verdict=ERROR —
            # registrarlo o se pierde (pasó con n=27 r1: causa unknowable).
            detail = nodes if isinstance(nodes, str) else ""
            msg = f"  mid[{mid+1}/{len(cands)}] {tag}: {verdict} — STOP, inspect"
            if detail:
                msg += f": {detail}"
            print(msg)
            if rep:
                rep.finish("ABORT", f"verdict {verdict} en {tag}" + (f": {detail[:150]}" if detail else ""))
            save_state()
            return "ABORT", None, None
        save_state()
    return "EXACT", cands[lo_i][0], best_marks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--from", dest="frm", type=str, required=True, help="last UNSAT bound")
    ap.add_argument("--ub", type=str, default=None, help="upper bound fraction (optional)")
    ap.add_argument("--max-steps", type=int, default=40)
    ap.add_argument("--bisect", action="store_true",
                    help="binary search between --from (UNSAT) and --ub (SAT witness) instead of linear walk")
    ap.add_argument("--stop-file", default=None,
                    help="stop file (default: _bisect_n<N>_STOP); checked every ~2 s during DFS and between steps")
    ap.add_argument("--resume", action="store_true",
                    help="resume bisect from checkpoint _bisect_n<N>_state.json without redoing steps")
    args = ap.parse_args()

    stop_file = args.stop_file or f"_bisect_n{args.n}_STOP"
    state_path = f"_bisect_n{args.n}_state.json"

    # Guardia de stop-file obsoleto (convención del proyecto: renombrar .used antes de relanzar)
    if os.path.exists(stop_file):
        print(f"!! stop-file {stop_file} existe — renómbralo (p.ej. {stop_file}.used-<ts>) o bórralo antes de relanzar. Aborto.")
        return 2

    lo = Fraction(args.frm)
    hi = Fraction(args.ub) if args.ub else None

    # --resume: el intervalo del checkpoint manda sobre los bounds de CLI
    st = None
    if args.resume and os.path.exists(state_path):
        with open(state_path) as f:
            st = json.load(f)
        lo, hi = Fraction(st["lo"]), Fraction(st["hi"])
        print(f"  --resume: intervalo del checkpoint ({lo}, {hi}] desde {state_path}")
    elif args.resume:
        print(f"  --resume: no hay checkpoint {state_path} — empezando de cero")

    cands = candidates_between(lo, hi if hi else lo + Fraction(1, 100), args.n)
    if hi is None:
        print("no --ub: listing candidates only")
        for f, (m, k) in cands[:50]:
            print(f"  {f} = {m}/{k^2} ~ {float(f):.6f}")
        return

    if args.bisect:
        print(f"bisect n={args.n}: {len(cands)} candidates in ({lo}, {hi}]")
        rep = tg_report.Reporter(f"ladder-n{args.n}")
        rep.start(f"bisect n={args.n} en ({lo}, {hi}]: {len(cands)} candidatos, UB {hi}"
                  + (" [RESUME]" if args.resume else ""))
        meta = {"lo": str(lo), "hi": str(hi)}
        resume_state = st or {}
        if resume_state.get("ub_verified"):
            ub_marks = resume_state.get("ub_marks")
            print(f"  UB {hi}: SAT confirmado previamente — se salta re-verificación (resume)")
            # Conservar ub_verified/ub_marks en CADA checkpoint: save_state solo
            # vuelca `meta`, y si no se re-inyectan aquí, un reinicio posterior
            # los pierde y re-verificaría la UB con un DFS completo (pasó con
            # n=27 r1→r2: el state file perdió ub_verified al primer save_state).
            meta.update({"ub_verified": True, "ub_marks": ub_marks})
        else:
            # Precondition: the UB itself must be SAT (witness ruler exists)
            verdict, nodes, secs, ub_marks = run_dfs(args.n, hi, stop_file=stop_file)
            if verdict == "STOPPED":
                print("  stop-file — salida limpia antes del primer paso")
                rep.finish("STOPPED_BY_USER", "bisect detenido antes del primer paso (stop-file)")
                return
            if verdict != "SAT":
                print(f"  UB {hi} ~ {float(hi):.6f}: {verdict} — UB invalid, abort")
                rep.finish("ABORT", f"UB {hi} ~ {float(hi):.6f}: {verdict}")
                return
            print(f"  UB {hi} ~ {float(hi):.6f}: SAT confirmed ({nodes} nodes, {secs:.1f}s)")
            rep.progress(f"UB {hi} SAT confirmado ({nodes} nodos, {secs:.0f}s)", force=True)
            meta.update({"ub_verified": True, "ub_marks": ub_marks})
            _atomic_write_json(state_path, dict(
                meta, n=args.n, lo_i=0, hi_i=len(cands) - 1, best_marks=None,
                updated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
        status, V, marks = bisect_first_sat(args.n, cands, rep, stop_file=stop_file,
                                            state_path=state_path, resume=args.resume, meta=meta)
        if status == "STOPPED":
            print(f"\nSTOPPED_BY_USER — checkpoint en {state_path}; relanzar con --resume")
            rep.finish("STOPPED_BY_USER", f"bisect n={args.n} checkpointed en {state_path}")
            return
        if status == "ABORT":
            return  # finish(ABORT) ya enviado por bisect_first_sat
        if marks is None:
            marks = ub_marks  # answer is the UB candidate itself (never tested in loop)
        print(f"\n*** rho_{args.n} = {V} EXACT (bisect; all candidates below UNSAT by monotonicity) ***")
        print("marks:", marks)
        rep.finish("EXACT", f"rho_{args.n} = {V} (~{float(V):.6f}); witness en rho_n{args.n}_EXACT.json")
        json.dump({"n": args.n, "rho": str(V), "marks": marks,
                   "protocol": "binary search first SAT; below-UNSAT via monotonicity of SAT in V"},
                  open(f"rho_n{args.n}_EXACT.json", "w"))
        return

    print(f"ladder n={args.n}: candidates in ({lo}, {hi}]: {len(cands)}")
    rep = tg_report.Reporter(f"ladder-n{args.n}")
    rep.start(f"walk n={args.n} en ({lo}, {hi}]: {len(cands)} candidatos")
    for i, (V, (m, k)) in enumerate(cands):
        if i >= args.max_steps:
            print("max-steps reached — stopping")
            break
        if stop_file and os.path.exists(stop_file):
            last_done = str(cands[i - 1][0]) if i > 0 else args.frm
            print(f"STOPPED_BY_USER en paso {i + 1}; relanzar walk con --from {last_done}")
            rep.finish("STOPPED_BY_USER", f"walk n={args.n} detenido en paso {i + 1} (stop-file)")
            return
        t0 = time.time()
        verdict, nodes, secs, marks = run_dfs(args.n, V, stop_file=stop_file)
        if verdict == "STOPPED":
            last_done = str(cands[i - 1][0]) if i > 0 else args.frm
            print(f"STOPPED_BY_USER durante DFS del paso {i + 1}; relanzar walk con --from {last_done}")
            rep.finish("STOPPED_BY_USER", f"walk n={args.n} detenido en paso {i + 1} (stop-file)")
            return
        print(f"  [{i+1}/{len(cands)}] {V} = {m}/{k^2} ~ {float(V):.6f}: {verdict} "
              f"({nodes} nodes, {secs if secs > 0 else time.time()-t0:.1f}s)")
        if verdict == "SAT":
            print(f"\n*** rho_{args.n} = {V} EXACT (witness found; all smaller candidates UNSAT) ***")
            print("marks:", marks)
            rep.finish("EXACT", f"rho_{args.n} = {V} (~{float(V):.6f}); witness en rho_n{args.n}_EXACT.json")
            json.dump({"n": args.n, "rho": str(V), "marks": marks,
                       "protocol": "first SAT walking candidates ascending from last UNSAT"},
                      open(f"rho_n{args.n}_EXACT.json", "w"))
            return
        if verdict in ("CAP", "ERROR"):
            detail = nodes if isinstance(nodes, str) else ""
            msg = f"  !! {verdict} at {V} — ladder paused, inspect manually"
            if detail:
                msg += f": {detail}"
            print(msg)
            rep.finish("ABORT", f"{verdict} en {V}" + (f": {detail[:150]}" if detail else ""))
            return
        rep.progress(f"paso {i+1}/{len(cands)} {V}: {verdict} ({nodes} nodos)", force=True)
    rep.finish("NO_SAT", f"sin SAT en ({lo}, {hi}] — subir --ub o inspeccionar")
    print("no SAT within candidate range — raise --ub or inspect")


if __name__ == "__main__":
    raise SystemExit(main())