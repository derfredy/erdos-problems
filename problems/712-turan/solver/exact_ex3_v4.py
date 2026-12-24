"""Exact values of ex_3(n, K_4^3) via ILP — HiGHS native (highspy), v4.

Model (same as v2/v3)
---------------------
K_4^3-free 3-graph on [n]: every 4-subset spans at most 3 triples.
Variables x_T in {0,1} per triple T; maximize sum x_T.

v4 changes over v3 (2026-12-21, session "9h autonomas")
-------------------------------------------------------
1. Cut family extended to m=10: ex(10) = 75 is now PROVEN (our own
   certificate ex3_k43_n10.json, dual=primal=75, submitted as 5W7B9E;
   conjecture A140462 is a theorem for n=10). Validity of the m=10 cut is
   the same argument as m<=9: a 10-subset of a K_4^3-free 3-graph is a
   K_4^3-free 3-graph on 10 vertices, hence spans <= ex(10) = 75 triples.
   Cost: C(n,10) extra constraints (n=11: 11, n=12: 66, n=13: 286) — cheap.
   Purpose: tighten the dual bound on n=11/12/13 (gaps were 2.9/2.2/4.6%).
   Checkpoints from v3 remain feasible under v4 (cuts never remove integer
   feasible points), so --resume warm starts still apply.
2. Telegram reporting (NORMA estricta, Fredy 2026-12-21): LANZADO /
   PROGRESS (throttled) / FINISH via tg_report with no-op fallback; never
   kills the job.

Unchanged from v3 (contract): no hardcoded time limit; checkpoint every
improving incumbent (atomic append); graceful stop via stop-file/SIGTERM
(status STOPPED_BY_USER, lower bound saved); --resume offers the best
checkpointed incumbent via cbMipUserSolution.

Usage:
    python3 exact_ex3_v4.py [n_start] [n_end] [--no-cuts] [--lp-bound]
                            [--resume] [--time-limit SECS] [--threads N]
                            [--stop-file PATH] [--log]

Output files (under $MM_RESULTS, default ./results):
    ex3_k43_n{n}.json      final result (v2-compatible schema + dual bound)
    checkpoint_n{n}.jsonl  one line per improving incumbent (provenance)
"""
import sys
import os
import json
import time
import signal
import threading
from itertools import combinations

import numpy as np
import highspy
from highspy import HighsVarType

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import tg_report  # NORMA estricta: reporte Telegram (bot vendedor)
except Exception:  # la norma NUNCA debe tumbar el job si falta el modulo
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

# ex(m) = certified max edges of a K_4^3-free 3-graph on m vertices.
# m=4..9: erdosproblemaday.com/report/712 (site-certified; reproduced exactly
# by this solver). m=10: 75 — PROVEN by this project 2026-12-21 (dual=primal,
# certificate ex3_k43_n10.json, submission 5W7B9E).
EX_CERTIFIED = {4: 3, 5: 7, 6: 14, 7: 23, 8: 36, 9: 54, 10: 75}
MAX_M = max(EX_CERTIFIED)

STATE = {"stop": False, "stop_file": None}


def _on_signal(signum, frame):
    STATE["stop"] = True


def stop_requested():
    if STATE["stop"]:
        return True
    sf = STATE["stop_file"]
    if sf and os.path.exists(sf):
        return True
    return False


def results_dir():
    d = os.environ.get(
        "MM_RESULTS",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "results"))
    os.makedirs(d, exist_ok=True)
    return d


def build_model(n, valid_cuts=True, integer=True, threads=4, log=False):
    """Build the ILP with highspy. Returns (Highs, triples)."""
    triples = list(combinations(range(n), 3))
    tidx = {t: i for i, t in enumerate(triples)}
    h = highspy.Highs()
    h.setOptionValue("log_to_console", "on" if log else "off")
    h.setOptionValue("mip_rel_gap", 0.0)  # prove true optimality
    if threads:
        h.setOptionValue("threads", threads)
    h.setMinimize()  # with obj=-1 per var this maximizes sum x_T
    vtype = HighsVarType.kInteger if integer else HighsVarType.kContinuous
    xs = [h.addVariable(lb=0.0, ub=1.0, obj=-1.0, type=vtype) for _ in triples]
    for S in combinations(range(n), 4):
        h.addConstr(h.qsum([xs[tidx[T]] for T in combinations(S, 3)]) <= 3)
    if valid_cuts:
        for m in range(5, min(n, MAX_M) + 1):
            ex = EX_CERTIFIED[m]
            for S in combinations(range(n), m):
                h.addConstr(h.qsum([xs[tidx[T]] for T in combinations(S, 3)]) <= ex)
    return h, triples


def feasible(triples, x):
    """Independent feasibility check of a 0/1 point against base + cuts."""
    n = max(max(t) for t in triples) + 1
    tidx = {t: i for i, t in enumerate(triples)}
    subsets = [list(combinations(range(n), 4))]
    for m in range(5, min(n, MAX_M) + 1):
        subsets.append(list(combinations(range(n), m)))
    for group in subsets:
        for S in group:
            limit = 3 if len(S) == 4 else EX_CERTIFIED[len(S)]
            total = 0
            for T in combinations(S, 3):
                total += x[tidx[T]]
            if total > limit:
                return False
    return True


def load_best_checkpoint(ckpt_path, triples):
    """Best (max edges) checkpointed incumbent -> (rec, vec) or (None, None)."""
    best = None
    if os.path.exists(ckpt_path):
        with open(ckpt_path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if best is None or r.get("primal", -1) >= best.get("primal", -1):
                    best = r
    if best is None:
        return None, None
    vec = np.zeros(len(triples), dtype=np.float64)
    tidx = {t: i for i, t in enumerate(triples)}
    for e in best.get("edges", []):
        vec[tidx[tuple(e)]] = 1.0
    return best, vec


def solve_n(n, valid_cuts=True, resume=False, time_limit=None, threads=4,
            log=False):
    rdir = results_dir()
    ckpt_path = os.path.join(rdir, f"checkpoint_n{n}.jsonl")
    t0 = time.time()

    rep = tg_report.Reporter(f"ilp-n{n}")
    cuts_desc = f"cuts m=5..{min(n, MAX_M)}" if valid_cuts else "no cuts"
    rep.start(f"ex3(n={n}) v4, {cuts_desc}, threads={threads}"
              + (", --resume" if resume else ""))

    h, triples = build_model(n, valid_cuts, integer=True, threads=threads, log=log)
    nv = len(triples)
    tidx = {t: i for i, t in enumerate(triples)}

    if time_limit:
        h.setOptionValue("time_limit", float(time_limit))

    ckpt_lock = threading.Lock()
    last_progress = [0.0]
    user_sol_offered = [False]
    best_primal = [None]

    resume_rec, resume_vec = (None, None)
    if resume:
        resume_rec, resume_vec = load_best_checkpoint(ckpt_path, triples)
        if resume_rec:
            print(json.dumps({"event": "resume", "n": n,
                              "incumbent": resume_rec.get("primal"),
                              "from_checkpoint": resume_rec.get("elapsed_s")}),
                  flush=True)

    def on_improving(e):
        x = np.round(np.asarray(e.data_out.mip_solution)).astype(int)
        rec = {"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "elapsed_s": round(time.time() - t0, 1),
               "primal": int(x.sum()),
               "dual": float(e.data_out.mip_dual_bound),
               "gap": float(e.data_out.mip_gap),
               "node": int(e.data_out.mip_node_count),
               "edges": [list(map(int, triples[i])) for i in np.flatnonzero(x == 1)]}
        with ckpt_lock:
            with open(ckpt_path, "a") as f:
                f.write(json.dumps(rec) + "\n")
        if best_primal[0] is None or rec["primal"] > best_primal[0]:
            best_primal[0] = rec["primal"]
            rep.progress(f"n={n} nuevo incumbente primal={rec['primal']} "
                         f"dual={rec['dual']:.1f} gap={rec['gap']*100:.2f}%",
                         force=True)
        if stop_requested():
            e.interrupt()

    def on_logging(e):
        now = time.time()
        if now - last_progress[0] >= 60.0:
            last_progress[0] = now
            print(json.dumps({"event": "progress", "n": n,
                              "elapsed_s": round(now - t0, 1),
                              "node": int(e.data_out.mip_node_count),
                              "dual": float(e.data_out.mip_dual_bound),
                              "gap": float(e.data_out.mip_gap)}), flush=True)
            rep.progress(f"n={n} t+{int(now - t0) // 60}m dual={e.data_out.mip_dual_bound:.2f} "
                         f"gap={e.data_out.mip_gap*100:.2f}% nodos={e.data_out.mip_node_count}")
        if stop_requested():
            e.interrupt()

    def on_interrupt(e):
        if stop_requested():
            e.interrupt()

    def on_user_solution(e):
        if resume_vec is None or user_sol_offered[0]:
            return
        user_sol_offered[0] = True
        try:
            st = e.data_in.setSolution(resume_vec)
            print(json.dumps({"event": "user_solution", "n": n,
                              "status": str(st),
                              "edges": int(resume_vec.sum())}), flush=True)
        except Exception as ex:  # noqa: BLE001 — never kill the solve on this
            print(json.dumps({"event": "user_solution_error", "n": n,
                              "error": str(ex)}), flush=True)

    h.cbMipImprovingSolution += on_improving
    h.cbMipLogging += on_logging
    h.cbMipInterrupt += on_interrupt
    if resume_vec is not None:
        h.cbMipUserSolution += on_user_solution

    signal.signal(signal.SIGTERM, _on_signal)
    signal.signal(signal.SIGINT, _on_signal)

    h.run()

    dt = time.time() - t0
    status = h.getModelStatus()
    optimal = status == highspy.HighsModelStatus.kOptimal

    # Dual bound (info values come back as (HighsStatus, value) tuples).
    dual = None
    try:
        st, val = h.getInfoValue("mip_dual_bound")
        if str(st).endswith("kOk") or getattr(st, "value", None) == 0:
            dual = float(-val)  # costs are -x, so flip sign
    except Exception:  # noqa: BLE001
        pass

    # Final incumbent: prefer solver state, fall back to last checkpoint.
    x_int = None
    try:
        sol = h.getSolution()
        if getattr(sol, "value_valid", False):
            xr = np.round(np.asarray(sol.col_value)).astype(int)
            if np.all((xr == 0) | (xr == 1)):
                x_int = xr
    except Exception:  # noqa: BLE001
        pass
    if x_int is None and resume_rec is not None:
        x_int = np.round(resume_vec).astype(int)

    base = {"n": n, "wall_seconds": round(dt, 1), "valid_cuts": valid_cuts,
            "nv": nv, "n_constraints": int(h.numConstrs), "resumed": bool(resume),
            "dual_bound": dual, "threads": threads, "solver": "v4"}

    if optimal and x_int is not None and feasible(triples, x_int):
        rec = {**base, "status": "OPTIMAL", "success": True,
               "max_edges": int(x_int.sum()), "objective": float(int(x_int.sum())),
               "edges": [list(map(int, triples[i])) for i in np.flatnonzero(x_int == 1)]}
        rep.finish("OPTIMAL", f"ex3({n}) = {rec['max_edges']} (dual={dual})")
    elif x_int is not None and feasible(triples, x_int):
        rec = {**base, "status": "STOPPED_BY_USER (lower bound, optimality unproven)",
               "success": False, "max_edges": int(x_int.sum()),
               "objective": float(int(x_int.sum())),
               "edges": [list(map(int, triples[i])) for i in np.flatnonzero(x_int == 1)]}
        rep.finish("STOPPED_BY_USER", f"ex3({n}) >= {rec['max_edges']}, dual={dual}")
    else:
        rec = {**base, "status": f"STOPPED_NO_SOLUTION (modelStatus={status})",
               "success": False}
        rep.finish("NO_SOLUTION", f"ex3({n}) sin solucion, modelStatus={status}")

    path = os.path.join(rdir, f"ex3_k43_n{n}.json")
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(rec, f)
    os.replace(tmp, path)
    print(json.dumps({"event": "done", "n": n, "status": rec["status"],
                      "max_edges": rec.get("max_edges"),
                      "dual_bound": dual, "seconds": rec["wall_seconds"]}),
          flush=True)
    print(f"  -> saved {path}", flush=True)
    return rec


def lp_bound(n, valid_cuts=True):
    h, triples = build_model(n, valid_cuts, integer=False)
    h.run()
    st, val = h.getInfoValue("objective_function_value")
    return {"n": n, "valid_cuts": valid_cuts, "lp_bound": float(-val),
            "nv": len(triples), "n_constraints": int(h.numConstrs)}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}

    def opt(name, cast=float, default=None):
        if name in flags:
            i = sys.argv.index(name)
            return cast(sys.argv[i + 1])
        return default

    n_start = int(args[0]) if len(args) > 0 else 10
    n_end = int(args[1]) if len(args) > 1 else n_start

    if "--lp-bound" in flags:
        for n in range(n_start, n_end + 1):
            print(json.dumps(lp_bound(n, valid_cuts="--no-cuts" not in flags)),
                  flush=True)
        sys.exit(0)

    STATE["stop_file"] = opt("--stop-file", str,
                             os.path.join(results_dir(), "STOP"))

    for n in range(n_start, n_end + 1):
        solve_n(n, valid_cuts="--no-cuts" not in flags,
                resume="--resume" in flags,
                time_limit=opt("--time-limit"),
                threads=int(opt("--threads", int, 4)),
                log="--log" in flags)
        if stop_requested():
            print("stop requested — not starting further n", flush=True)
            break