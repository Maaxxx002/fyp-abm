"""
Batch 3, Part A (register C96 note, C99). EXPLORATORY. NO API CALLS.

  --a1   the C96 note's information table: C95's method check, effect computed from the code beside the model's
         estimate, for arm 1 and rules 1-5 and each input (from results/free_batch2/s2_method_check.json; no runs)
  --a2   C99 infectious-weighted protection and the final-size check: re-runs (arm 1, control, W1, W2, stand-ins (a)
         and (b): S1-S3, seeds 0-9) and arm-2 replays (S1, S2, seeds 0-2; 0 requests), each checked bit for bit
         against its stored series
  --a2-s3  C99 for arm 2 in S3 (18 Dec 2026, after all three S3 seeds finished): the three replays (0 requests), same
         code; the other arms' rows are those of --a2 (a2_final_size.json)

Only --a2-s3 opens results/arm2/S3_N15000_seed*. Nothing the arm-2 runner uses is edited; step18/step22/step29 are imported
unchanged. Pools use at most 8 processes.

Usage:  py -3.14 experiments/step31_batch3.py --a1 | --a2
"""
import json
import math
import multiprocessing as mp
import os
import sys
import time

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.modules["qwen_client"] = None        # no API path can be reached from this script
sys.modules["openai"] = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
import step19_arm3_qwen as s19  # noqa: E402
import step29_free_batch1 as s29  # noqa: E402

OUT = os.path.join(ROOT, "results", "batch3")
WORKERS = 8
SCS = ("S1", "S2", "S3")
SEEDS10, SEEDS3 = list(range(10)), [0, 1, 2]
TOL = 0.02                               # C99 prediction 1
CMP = ("S", "prevalence", "incidence", "deaths")
NAME = {"arm1": "arm 1", "ctrl": "control", "W1": "W1", "W2": "W2", "na": "stand-in (a)", "nb": "stand-in (b)",
        "arm2": "arm 2"}
_G = {}


class Tee:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        print(s)
        self.f.write(s + "\n")
        self.f.flush()


def ms(x):
    x = np.asarray([v for v in x if np.isfinite(v)], float)
    if x.size == 0:
        return float("nan"), float("nan"), 0
    return float(x.mean()), float(x.std(ddof=1) / math.sqrt(x.size)) if x.size > 1 else float("nan"), int(x.size)


# ------------------------------------------------------------------ A1: the C96 note's table
def section_a1():
    log = Tee(os.path.join(OUT, "a1_method_table.log"))
    d = json.load(open(os.path.join(ROOT, "results", "free_batch2", "s2_method_check.json")))["out"]
    ins = ("action", "eff", "flex", "band", "norm", "day")
    lab = {"action": "current action", "eff": "belief in precautions", "flex": "ease of staying home",
           "band": "age band", "norm": "% normal", "day": "day"}
    funcs = ["arm1", "q1", "q2", "q3", "q4", "q5"]
    log("C95 method check (S1 seeds 0-2 pre-death situations): effect from the code / the model's estimate +/- SE "
        "(classical SE, as C95). Information only (C96 note).")
    log("| Input | " + " | ".join("arm 1" if f == "arm1" else f"rule {f[1]}" for f in funcs) + " |")
    log("|---|" + "---|" * len(funcs))
    rows = {}
    for i in ins:
        cells = []
        for f in funcs:
            code = d[f]["code"][i]
            est, se = d[f]["model"]["effects"][i]
            cells.append(f"{code:+.3f} / {est:+.3f} ± {se:.3f}")
            rows.setdefault(i, {})[f] = dict(code=code, model=est, se=se)
        log(f"| {lab[i]} | " + " | ".join(cells) + " |")
    log("\nn (answers) per function: " + ", ".join(f"{f} {d[f]['model']['n']}" for f in funcs))
    log("current action: as C95, the code's effect is the largest action level minus normal (arm 1 has no stay-home "
        "level); the code's levels: "
        + "; ".join(f"{f} {d[f]['code_levels']}" for f in funcs) + ")")
    json.dump(rows, open(os.path.join(OUT, "a1_method_table.json"), "w"), indent=1)


# ------------------------------------------------------------------ A2: C99
def m_series(o):
    """m(t): mean susceptibility multiplier among S at the end of day t (normal 1, precautions 0.5, stay home 0)."""
    from shared_world import NORMAL, PRECAUTIONS
    sb = np.asarray(o["S_by_action"], float)
    n = sb.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, (sb[:, NORMAL] + 0.5 * sb[:, PRECAUTIONS]) / np.where(n > 0, n, 1), np.nan)


def summary(o):
    m = m_series(o)
    w = np.asarray(o["prevalence"], float)
    ok = np.isfinite(m) & (w > 0)
    mbar = float((m[ok] * w[ok]).sum() / w[ok].sum())
    return dict(m=m, mbar=mbar, final_S=float(o["S"][-1]), **{f: np.asarray(o[f]) for f in CMP})


def s_inf(r0, mbar):
    """Root below 1 of S = exp(-R0 mbar (1 - S)) when R0 mbar > 1, else 1 (bisection on (0, 1))."""
    R = r0 * mbar
    if R <= 1.0:
        return 1.0
    f = lambda s: s - math.exp(-R * (1.0 - s))  # noqa: E731
    lo, hi = 1e-15, 1.0 - 1e-12                  # f(lo) < 0; f just below 1 is > 0 when R > 1
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _init():
    import step22_noreaction as s22
    s22._init()
    _G["s22"] = s22
    _G["mix"] = s22._G["mix"]


def _run(task):
    from population import build_population
    from shared_world import run_shared_world, AlwaysNormal, CBFArm1
    kind, sc, seed, mix = task
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop, s22 = _G["pop"], _G["s22"]
    if kind in ("arm1", "ctrl"):                                     # C55's calls (step29._run_c55)
        o = run_shared_world(N=s19.N, seed=seed, decision=CBFArm1() if kind == "arm1" else AlwaysNormal(), days=600,
                             f_D=pop.vulnerability, window=7, detection_rate=0.7, **s19.SCEN[sc])
    else:
        if kind == "nb":                                             # step22's stand-in (b) (step29._run4, p 0.3)
            dec = s22.Matched(s22._NoModel(), s22._MemStore(), pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
            dec.setup(s22._G["cells"], np.random.default_rng([seed, s22.STREAM]))
        else:                                                        # W1, W2, (a): C92's ConstantMix calls
            dec = s22.ConstantMix(mix[0], mix[1])
        o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=600, f_D=pop.vulnerability, window=7,
                             detection_rate=0.7, redecide_prob=0.3, stop_deciding_when_no_infection=True,
                             **s19.SCEN[sc])
    return task[:3], summary(o)


def _replay(task):
    import step18_arm2_run as s18
    import step21_arm2_s1 as s21
    import step22_noreaction as s22
    from population import build_population
    from shared_world import run_shared_world
    sc, seed = task
    assert sc in SCS

    class Rec(s18.Arm2LLM):
        def fetch(self, missing):
            """0 requests: every answer must already be stored (step18's fetch imports the API client first)."""
            if missing:
                raise RuntimeError(f"{len(missing)} answers not in store")

    s18.check_template()
    d = s21.run_dir(seed, sc)
    store = s22._ReadOnlyStore(os.path.join(d, "answers.jsonl"))
    pop = build_population(N=s19.N, seed=0)
    dec = Rec(s22._NoModel(), store, pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=s18.DAYS, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=s18.P_REDECIDE, stop_deciding_when_no_infection=True,
                         **s18.SCENARIOS[sc])
    z = np.load(os.path.join(d, "outputs.npz"))
    mine = {k: np.asarray(v) for k, v in o.items() if k != "N"}
    mine["day_stats"] = np.array(dec.days, np.int64).reshape(-1, 5)
    same = set(z.files) == set(mine) and all(z[k].dtype == mine[k].dtype and z[k].shape == mine[k].shape
                                             and z[k].tobytes() == mine[k].tobytes() for k in z.files)
    return ("arm2", sc, seed), same, summary(o)


def section_a2():
    log = Tee(os.path.join(OUT, "a2_final_size.log"))
    _init()
    s29._G["mix"] = _G["mix"]
    M = s29.mixes()
    tasks = [(k, sc, s, None) for k in ("arm1", "ctrl", "nb") for sc in SCS for s in SEEDS10]
    tasks += [(k, sc, s, M[sc][k]) for k in ("W1", "W2", "na") for sc in SCS for s in SEEDS10]
    reps = [(sc, s) for sc in ("S1", "S2") for s in SEEDS3]
    log(f"C99: {len(tasks)} re-runs + {len(reps)} arm-2 replays (0 requests); {WORKERS} workers. Estimate from C93 "
        f"(800 runs in 17.3 min): about {len(tasks) / 800 * 17.3:.0f} min for the re-runs; the replays run alongside.")
    t0, res, rep_same = time.time(), {}, {}
    with mp.Pool(WORKERS, initializer=_init) as p:
        ar = p.map_async(_replay, reps)
        for t, r in p.imap_unordered(_run, tasks):
            res[t] = r
        for t, same, r in ar.get():
            res[t], rep_same[t] = r, same
    log(f"done in {(time.time() - t0) / 60:.1f} min")

    # ---- checks
    D = s29.Data(extra=[s29.RUNS3B])
    bad = []
    for (k, sc, s), r in res.items():
        if k == "arm2":
            continue
        for f in CMP:
            ref = D.get(k, f, sc, [s])[0]
            if not np.array_equal(np.asarray(r[f], float), np.asarray(ref, float)):
                bad.append((k, sc, s, f))
    log(f"CHECK re-runs equal stored series bit for bit ({', '.join(CMP)}; {len(tasks)} runs against C55's cache, "
        f"C92's runs and C74's runs): {not bad} {bad[:6]}")
    ok_rep = all(rep_same.values())
    log(f"CHECK arm-2 replays reproduce outputs.npz bit for bit: {ok_rep} {rep_same}")
    ctrl1 = all(np.all(res[("ctrl", sc, s)]["m"] == 1.0) for sc in SCS for s in SEEDS10)
    log(f"CHECK the control's m(t) is 1 on every day (S1-S3, seeds 0-9): {ctrl1}")
    if bad or not ok_rep or not ctrl1:
        log("STOP (C99): a check failed; nothing else is computed.")
        sys.exit(1)

    # ---- table
    out = {}
    kinds = ("ctrl", "arm1", "arm2", "W1", "W2", "na", "nb")
    log("\nper arm and scenario: mean +/- SE (n) over seeds; S_inf from S = exp(-R0 m_bar (1 - S)); "
        "diff = S_inf - final S")
    log("| Scenario | Arm | 1 − m̄ | S∞ (formula) | final S | S∞ − final S | largest \\|diff\\| | runs within 0.02 |")
    log("|---|---|---|---|---|---|---|---|")
    for sc in SCS:
        r0 = s19.SCEN[sc]["R0"]
        for k in kinds:
            seeds = SEEDS3 if k == "arm2" else SEEDS10
            if k == "arm2" and sc == "S3":
                continue
            rows = []
            for s in seeds:
                r = res[(k, sc, s)]
                si = s_inf(r0, r["mbar"])
                rows.append(dict(seed=s, prot=1 - r["mbar"], mbar=r["mbar"], s_inf=si, final_S=r["final_S"],
                                 diff=si - r["final_S"], peak_I=float(np.max(r["prevalence"]))))
            out[f"{sc}|{k}"] = rows
            P, SI, FS, DF = (ms([x[c] for x in rows]) for c in ("prot", "s_inf", "final_S", "diff"))
            big = max(rows, key=lambda x: abs(x["diff"]))
            within = sum(abs(x["diff"]) <= TOL for x in rows)
            log(f"| {sc} | {NAME[k]} | {P[0]:.4f} ± {P[1]:.4f} | {SI[0]:.4f} ± {SI[1]:.4f} | {FS[0]:.4f} ± {FS[1]:.4f} "
                f"| {DF[0]:+.4f} ± {DF[1]:.4f} | {big['diff']:+.4f} (seed {big['seed']}) | {within}/{len(rows)} |")
    # runs that never grew (peak I <= 10, the initial seeding)
    flat = [(key, x["seed"], x["peak_I"], x["final_S"], x["s_inf"]) for key, rows in out.items() for x in rows
            if x["peak_I"] <= 10]
    log(f"\nruns whose prevalence never rises above the 10 initial infected: {len(flat)} {flat}")
    log("\npredictions (C99):")
    allw = [(key, x["seed"], x["diff"]) for key, rows in out.items() if not key.endswith("|ctrl") for x in rows]
    nin = sum(abs(d) <= TOL for _, _, d in allw)
    log(f"  1. |S_inf - final S| <= 0.02 in every run (arms, not the control): {nin}/{len(allw)} runs within -> "
        f"{'HOLDS' if nin == len(allw) else 'FAILS'}")
    cin = sum(abs(x["diff"]) <= TOL for key, rows in out.items() if key.endswith("|ctrl") for x in rows)
    log(f"     (control, information: {cin}/30 within 0.02)")
    for k, lo, hi in (("arm1", 0.39, 0.43), ("W1", 0.35, 0.39)):
        m = ms([x["prot"] for x in out[f"S1|{k}"]])
        log(f"  {NAME[k]} S1 1 - m_bar = {m[0]:.4f} +/- {m[1]:.4f} (n = {m[2]}); within {lo}-{hi}: "
            f"{'HOLDS' if lo <= m[0] <= hi else 'FAILS'}")
    json.dump(out, open(os.path.join(OUT, "a2_final_size.json"), "w"), indent=1)


def section_a2_s3():
    """C99's arm-2 rows in S3: the same replay, m(t), S_inf and table as section_a2."""
    log = Tee(os.path.join(OUT, "a2_final_size_S3arm2.log"))
    log("C99, arm 2 in S3 (seeds 0-2): replays from stored answers, 0 requests.")
    t0 = time.time()
    with mp.Pool(3) as p:
        got = p.map(_replay, [("S3", s) for s in SEEDS3], chunksize=1)
    ok = all(same for _, same, _ in got)
    log(f"CHECK arm-2 replays reproduce outputs.npz bit for bit: {ok} { {t: s for t, s, _ in got} } "
        f"({time.time() - t0:.0f} s)")
    if not ok:
        log("STOP (C99): a replay is not bit-identical.")
        sys.exit(1)
    rows = []
    for (_, sc, s), _, r in got:
        si = s_inf(s19.SCEN[sc]["R0"], r["mbar"])
        rows.append(dict(seed=s, prot=1 - r["mbar"], mbar=r["mbar"], s_inf=si, final_S=r["final_S"],
                         diff=si - r["final_S"], peak_I=float(np.max(r["prevalence"]))))
        x = rows[-1]
        log(f"  seed {s}: 1 - m_bar {x['prot']:.4f} | R0 x m_bar {s19.SCEN[sc]['R0'] * x['mbar']:.3f} | S_inf "
            f"{si:.4f} | final S {x['final_S']:.4f} | diff {x['diff']:+.4f} | peak I {x['peak_I']:.0f}")
    P, SI, FS, DF = (ms([x[c] for x in rows]) for c in ("prot", "s_inf", "final_S", "diff"))
    big = max(rows, key=lambda x: abs(x["diff"]))
    nin = sum(abs(x["diff"]) <= TOL for x in rows)
    log(f"| S3 | arm 2 | {P[0]:.4f} ± {P[1]:.4f} | {SI[0]:.4f} ± {SI[1]:.4f} | {FS[0]:.4f} ± {FS[1]:.4f} "
        f"| {DF[0]:+.4f} ± {DF[1]:.4f} | {big['diff']:+.4f} (seed {big['seed']}) | {nin}/{len(rows)} |")
    old = json.load(open(os.path.join(OUT, "a2_final_size.json")))
    allw = [x["diff"] for key, rr in old.items() if not key.endswith("|ctrl") for x in rr] + [x["diff"] for x in rows]
    s3 = [x["diff"] for key, rr in old.items() if key.startswith("S3|") and not key.endswith("|ctrl") for x in rr] \
        + [x["diff"] for x in rows]
    log(f"prediction 1 (|S_inf - final S| <= 0.02 in every run) with arm 2's S3 runs added: "
        f"{sum(abs(d) <= TOL for d in allw)}/{len(allw)} arm runs; S3 {sum(abs(d) <= TOL for d in s3)}/{len(s3)}, "
        f"largest miss {max(abs(d) for d in s3):.4f}")
    json.dump({"S3|arm2": rows}, open(os.path.join(OUT, "a2_final_size_S3arm2.json"), "w"), indent=1)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--a1":
        section_a1()
    elif arg == "--a2":
        section_a2()
    elif arg == "--a2-s3":
        section_a2_s3()
    else:
        print(__doc__)
