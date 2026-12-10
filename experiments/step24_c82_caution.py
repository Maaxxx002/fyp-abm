"""
Step 24 (register C82): EXPLORATORY, NOT PRE-REGISTERED. Why did arm 1's mean caution rise from S1 to S2
(C81: +0.0163 +/- 0.0060, seeds 0-2), and does the same explain why arm 2's did not fall? NO API CALLS.
Hypotheses and definitions: register C82, written before this script existed.

  --runs     Arm 1 (CBFArm1 unchanged, C55's settings), S1 and S2, seeds 0-9, with an instrumented copy of
             run_shared_world's hazard path: per day adoption, relaxation, infection of normal and of cautious
             susceptibles, E -> I; per sub-step the count n_S_normal + n_R behind CBF's relaxation term.
             Then the Part-3 diagnostic (S2 with the same-seed S1 term) and the plumbing check (S1 with its own
             term). Checks: C55's cache bit for bit (20 runs); run_shared_world bit for bit (seed 0, S1 and S2);
             the plumbing check bit for bit (10 runs). Writes results/c82/arm1_runs.npz.
  --score    Parts 1-4 and the arm-2 addition; prints; results/c82/step24_scores.json.
  --figures  results/c82/figures/.

Usage:  py -3.14 experiments/step24_c82_caution.py --runs
        py -3.14 experiments/step24_c82_caution.py --score
        py -3.14 experiments/step24_c82_caution.py --figures
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import step19_arm3_qwen as s19  # noqa: E402

N, SCEN = s19.N, s19.SCEN
SEEDS10 = list(range(10))
SEEDS3 = [0, 1, 2]
OUT_DIR = os.path.join(ROOT, "results", "c82")
RUNS = os.path.join(OUT_DIR, "arm1_runs.npz")
OUT_JSON = os.path.join(OUT_DIR, "step24_scores.json")
FIG_DIR = os.path.join(OUT_DIR, "figures")
FIXED_WINDOW = 121                                   # (b): days 0-120
BIN_EDGES = (0.25, 0.5, 1.0, 2.0)                     # (c): (0, .25], (.25, .5], (.5, 1], (1, 2], > 2
BIN_NAMES = ("0 before first signal", "0 after first signal", "(0, 0.25]", "(0.25, 0.5]", "(0.5, 1]", "(1, 2]",
             "> 2")
FLOW_NAMES = ("adopt", "relax", "inf_normal", "inf_SB", "e_to_i")
SERIES = ("S", "prevalence", "incidence", "deaths", "reported_deaths", "awareness_signal", "exposed", "recovered",
          "social_norm", "S_by_action", "E_by_action", "SB", "flows", "sod", "term_n")
_POP = {}


# ------------------------------------------------------------------ the instrumented arm-1 run

def run_arm1(seed, R0, T_H, f_D, term_counts=None, days=600, seeds_infected=10, latent_period_days=2.0,
             infectious_period_days=6.0, n_substeps=48, window=7, detection_rate=0.7,
             beta_B=0.5, mu_B=0.01, gamma_beh=1.0, r=0.5):
    """run_shared_world(N, seed, CBFArm1(), ...) with C55's settings (7-day window, detection 0.7, per-agent f_D,
    48 sub-steps, social_norm_def "cbf", ill_decide False), copied line for line from its hazard path, plus
    records: flows[t] = (adopt, relax, inf_normal, inf_SB, e_to_i) summed over day t's sub-steps; sod[t] =
    (S_normal, S^B) at the start of day t; term_n[t, k] = n_S_normal + n_R at the start of sub-step k.
    term_counts (Part 3 only): if given, the relaxation rate at (t, k) is mu_B * term_counts[t, k] / N instead
    of mu_B * (n_S_normal + n_R) / N. Nothing else changes; the random draws are made in the same order."""
    from model import S, E, I, H, R, D, _check_f_D
    from shared_world import NORMAL, PRECAUTIONS
    f_D = _check_f_D(f_D, N)
    mult = (1.0, float(r), 0.0)
    dt = 1.0 / n_substeps
    latent_rate = 1.0 / latent_period_days
    infectious_rate = 1.0 / infectious_period_days
    death_delay_rate = 1.0 / T_H
    transmission_rate = R0 * infectious_rate
    p_e_to_i = 1 - np.exp(-latent_rate * dt)
    p_i_to_leave = 1 - np.exp(-infectious_rate * dt)
    p_h_to_d = 1 - np.exp(-death_delay_rate * dt)

    rng = np.random.default_rng(seed)                    # disease stream (CBFArm1 never draws from the decision one)
    state = np.zeros(N, dtype=np.int8)
    state[rng.choice(N, seeds_infected, replace=False)] = I
    action = np.full(N, NORMAL, dtype=np.int8)           # DecisionFunction.initial_actions: everyone normal
    action[state == I] = NORMAL

    daily_deaths, reported_deaths, awareness_signal = np.zeros(days), np.zeros(days), np.zeros(days)
    daily_incidence, prevalence, exposed, recovered = np.zeros(days), np.zeros(days), np.zeros(days), np.zeros(days)
    S_frac, social_norm = np.zeros(days), np.zeros(days)
    S_by_action, E_by_action = np.zeros((days, 3)), np.zeros((days, 3))
    flows = np.zeros((days, 5), dtype=np.int64)
    sod = np.zeros((days, 2), dtype=np.int64)
    term_n = np.zeros((days, n_substeps), dtype=np.int64)
    stop_day = days

    for t in range(days):
        window_start = max(0, t - window)
        D_mean = reported_deaths[window_start:t].mean() if t > 0 else 0.0
        awareness_signal[t] = D_mean
        social_norm[t] = (np.count_nonzero((state == S) & (action == NORMAL))
                          + np.count_nonzero(state == R)) / N
        sod[t] = (np.count_nonzero((state == S) & (action == NORMAL)),
                  np.count_nonzero((state == S) & (action == PRECAUTIONS)))
        day_new_e = 0
        day_new_d = 0
        for k in range(n_substeps):
            n_infectious = np.count_nonzero(state == I)
            foi = transmission_rate * n_infectious / N
            s_mask = (state == S)
            n_s_normal = np.count_nonzero(s_mask & (action == NORMAL))
            n_r = np.count_nonzero(state == R)
            term_n[t, k] = n_s_normal + n_r
            adoption_rate = beta_B * (1.0 - np.exp(-gamma_beh * D_mean))        # CBFArm1.transitions
            if term_counts is None:
                relax_rate = mu_B * (n_s_normal + n_r) / N
            else:
                relax_rate = mu_B * term_counts[t, k] / N
            moves = []
            for from_a, to_a, switch_rate in ((NORMAL, PRECAUTIONS, adoption_rate),
                                              (PRECAUTIONS, NORMAL, relax_rate)):
                foi_a = mult[from_a] * foi
                rate_total = switch_rate + foi_a
                if rate_total > 0:
                    p_leave = 1 - np.exp(-rate_total * dt)
                    frac_e = foi_a / rate_total
                else:
                    p_leave = 0.0
                    frac_e = 0.0
                leaving = s_mask & (action == from_a) & (rng.random(N) < p_leave)
                to_e = leaving & (rng.random(N) < frac_e)
                moves.append((to_e, leaving & ~to_e, to_a))
            new_e = np.zeros(N, dtype=bool)
            for to_e, _, _ in moves:
                new_e |= to_e

            new_i = (state == E) & (rng.random(N) < p_e_to_i)
            leaving_i = (state == I) & (rng.random(N) < p_i_to_leave)
            to_h = leaving_i & (rng.random(N) < f_D)
            to_r = leaving_i & ~to_h
            new_d = (state == H) & (rng.random(N) < p_h_to_d)

            state[new_d] = D
            state[to_h] = H
            state[to_r] = R
            state[new_i] = I
            state[new_e] = E
            action[new_i] = NORMAL                       # A38
            for _, switched, to_a in moves:
                action[switched] = to_a

            flows[t] += (np.count_nonzero(moves[0][1]), np.count_nonzero(moves[1][1]),
                         np.count_nonzero(moves[0][0]), np.count_nonzero(moves[1][0]), np.count_nonzero(new_i))
            day_new_e += np.count_nonzero(new_e)
            day_new_d += np.count_nonzero(new_d)

        daily_incidence[t] = day_new_e
        daily_deaths[t] = day_new_d
        reported_deaths[t] = detection_rate * day_new_d
        prevalence[t] = np.count_nonzero(state == I)
        exposed[t] = np.count_nonzero(state == E)
        recovered[t] = np.count_nonzero(state == R)
        s_now = state == S
        S_frac[t] = np.count_nonzero(s_now) / N
        S_by_action[t] = np.bincount(action[s_now], minlength=3)
        E_by_action[t] = np.bincount(action[state == E], minlength=3)

        if (prevalence[t] == 0 and exposed[t] == 0
                and np.count_nonzero(state == H) == 0):
            daily_deaths[t + 1:] = 0
            daily_incidence[t + 1:] = 0
            prevalence[t + 1:] = 0
            S_frac[t + 1:] = S_frac[t]
            recovered[t + 1:] = recovered[t]
            S_by_action[t + 1:] = S_by_action[t]
            E_by_action[t + 1:] = E_by_action[t]
            social_norm[t + 1:] = (S_by_action[t, NORMAL] + recovered[t]) / N
            stop_day = t
            # after the stop, the term is the value social_norm is filled with (C82 Part 3)
            term_n[t + 1:] = int(S_by_action[t, NORMAL] + recovered[t])
            break

    return dict(S=S_frac, prevalence=prevalence, incidence=daily_incidence, deaths=daily_deaths,
                reported_deaths=reported_deaths, awareness_signal=awareness_signal, exposed=exposed,
                recovered=recovered, SB=S_by_action[:, PRECAUTIONS], S_by_action=S_by_action,
                E_by_action=E_by_action, social_norm=social_norm, N=N,
                total_infected=N - np.count_nonzero(state == S),
                flows=flows, sod=sod, term_n=term_n, stop_day=stop_day)


def _pop():
    from population import build_population
    if N not in _POP:
        _POP[N] = build_population(N=N, seed=0)
    return _POP[N]


def _task(task):
    """(kind, sc, seed, term_counts): kind 'base' | 'diag' (S2 with S1's term) | 'self' (S1 with its own term)
    | 'ref' (run_shared_world itself, for the bit-identity check)."""
    kind, sc, seed, tc = task
    t0 = time.time()
    f_D = _pop().vulnerability
    if kind == "ref":
        from shared_world import run_shared_world, CBFArm1
        o = run_shared_world(N=N, seed=seed, decision=CBFArm1(), days=600, f_D=f_D, window=7, detection_rate=0.7,
                             **SCEN[sc])
    else:
        o = run_arm1(seed, f_D=f_D, term_counts=tc, **SCEN[sc])
    return (kind, sc, seed), o, time.time() - t0


def _same(a, b):
    return all(np.array_equal(np.asarray(a[k]), np.asarray(b[k])) for k in a if k in b)


def runs(workers=6):
    os.makedirs(OUT_DIR, exist_ok=True)
    c55 = dict(np.load(s19.C55_CACHE))
    t_all = time.time()
    res = {}
    phase1 = [("base", sc, s, None) for sc in ("S1", "S2") for s in SEEDS10] + [("ref", sc, 0, None) for sc in ("S1", "S2")]
    with ProcessPoolExecutor(workers) as ex:
        for key, o, dt in ex.map(_task, phase1):
            res[key] = o
            print(f"  {key} done in {dt:.0f} s", flush=True)
    # checks: C55 cache (every stored field) for all 20 base runs; run_shared_world for seed 0
    n_ok = 0
    for sc in ("S1", "S2"):
        for s in SEEDS10:
            rec = s19.make_record(res[("base", sc, s)], "arm1")
            for f in list(s19.FIELDS) + ["caution", "H_eod"]:
                ck = f"arm1|arm1|{sc}|{s}#{f}"
                assert np.array_equal(rec[f], c55[ck], equal_nan=True), (sc, s, f)
            n_ok += 1
        ref, mine = res.pop(("ref", sc, 0)), res[("base", sc, 0)]
        keys = [k for k in ref if k != "N"]
        assert all(np.array_equal(np.asarray(ref[k]), np.asarray(mine[k])) for k in keys), sc
        print(f"  {sc} seed 0: all {len(keys)} outputs of run_shared_world bit-identical ({', '.join(keys)})")
    print(f"  C55 cache: {n_ok}/20 runs bit-identical on {len(s19.FIELDS) + 2} stored fields "
          f"({', '.join(list(s19.FIELDS) + ['caution', 'H_eod'])})")
    # Part 3: diagnostic and plumbing check
    phase2 = ([("diag", "S2", s, res[("base", "S1", s)]["term_n"]) for s in SEEDS10]
              + [("self", "S1", s, res[("base", "S1", s)]["term_n"]) for s in SEEDS10])
    with ProcessPoolExecutor(workers) as ex:
        for key, o, dt in ex.map(_task, phase2):
            res[key] = o
            print(f"  {key} done in {dt:.0f} s", flush=True)
    for s in SEEDS10:
        a, b = res.pop(("self", "S1", s)), res[("base", "S1", s)]
        assert _same(a, b), s
    print("  plumbing check: S1 with its own recorded term reproduces S1 bit for bit in 10/10 runs")
    arr = {}
    for (kind, sc, s), o in res.items():
        for f in SERIES:
            arr[f"{kind}|{sc}|{s}#{f}"] = np.asarray(o[f])
        arr[f"{kind}|{sc}|{s}#stop_day"] = np.asarray(o["stop_day"])
    np.savez_compressed(RUNS, **arr)
    print(f"written {os.path.relpath(RUNS, ROOT)} ({len(res)} runs); total {time.time() - t_all:.0f} s")


# ------------------------------------------------------------------ scoring helpers

def _loader():
    z = np.load(RUNS)
    return lambda kind, sc, s, f: z[f"{kind}|{sc}|{s}#{f}"]


def caution(g, kind, sc, s):
    """C55's caution, by step19.make_record itself (kind 'arm1': S^B / (S + E), end of day)."""
    o = {f: g(kind, sc, s, f) for f in list(s19.FIELDS) + ["S_by_action", "E_by_action"]}
    return s19.make_record(o, "arm1")["caution"]


def active(exposed, prevalence):
    return (np.asarray(exposed) + np.asarray(prevalence)) > 0


def ms(x):
    """mean, SE (SD ddof 1 / sqrt n), n over the finite values."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return np.nan, np.nan, 0
    return float(x.mean()), (float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else np.nan), len(x)


def fmt(x, f=".4f"):
    m, se, n = ms(x)
    t = abs(m) / se if se and np.isfinite(se) and se > 0 else np.nan
    return f"{m:+{f}} +/- {se:{f}} (n {n}; |mean|/SE {t:.2f})", dict(mean=m, se=se, n=n, t=t)


def bins_of(sig):
    """(c)'s bins of the 7-day signal: 0 = zero before the run's first non-zero signal, 1 = zero after it,
    2.. = (0, .25], (.25, .5], (.5, 1], (1, 2], > 2. The signal is rounded to 9 decimals first, so a value
    meant as exactly 0.5, 1 or 2 (e.g. 3.5 / 7 summed in floating point) falls in the bin as written."""
    sig = np.round(np.asarray(sig, float), 9)
    t = np.arange(len(sig))
    nz = sig > 0
    first = int(np.argmax(nz)) if nz.any() else len(sig)
    b = np.where(t < first, 0, 1)
    b[nz] = 2 + np.searchsorted(BIN_EDGES, sig[nz], side="left")
    return b


def matched(c1, act1, sig1, c2, act2, sig2):
    """Per bin, mean caution over (a)'s days in S1 and S2 (NaN where a scenario has no day in the bin); the
    standardised difference: S2's bin means weighted by S1's share of days in the bins present in both."""
    b1, b2 = bins_of(sig1), bins_of(sig2)
    m1, m2, n1, n2 = (np.full(len(BIN_NAMES), np.nan) for _ in range(4))
    for k in range(len(BIN_NAMES)):
        d1, d2 = act1 & (b1 == k), act2 & (b2 == k)
        n1[k], n2[k] = d1.sum(), d2.sum()
        if d1.any():
            m1[k] = np.nanmean(c1[d1])
        if d2.any():
            m2[k] = np.nanmean(c2[d2])
    both = np.isfinite(m1) & np.isfinite(m2)
    w = np.where(both, n1, 0.0)
    diff = np.where(both, m2 - m1, 0.0)                 # bins missing in either scenario carry no weight
    std = float(np.sum(w * diff) / w.sum()) if w.sum() > 0 else np.nan
    return dict(m1=m1, m2=m2, n1=n1, n2=n2, std=std)


def split(g, kind, sc, s):
    """Part 2's exact accounting. B = S^B, M = S + E (all actions), end of day. Returns c(t) and the
    cumulative parts (adoption, relaxation, infection of S^B, E -> I exits), whose sum is c(t)."""
    SBA, EBA, fl = g(kind, sc, s, "S_by_action"), g(kind, sc, s, "E_by_action"), g(kind, sc, s, "flows")
    B, M = SBA[:, 1], SBA.sum(1) + EBA.sum(1)
    A, Rl, _, XB, Y = (fl[:, j].astype(float) for j in range(5))
    B_prev, M_prev = np.concatenate([[0.0], B[:-1]]), np.concatenate([[float(N - 10)], M[:-1]])
    assert np.array_equal(B - B_prev, A - Rl - XB), (kind, sc, s, "B")
    assert np.array_equal(M - M_prev, -Y), (kind, sc, s, "M")
    c = B / M
    assert np.array_equal(c, caution(g, kind, sc, s), equal_nan=True), (kind, sc, s, "c")
    c_prev = np.concatenate([[0.0], c[:-1]])
    parts = np.cumsum(np.stack([A / M, -Rl / M, -XB / M, c_prev * Y / M]), axis=1)
    err = float(np.max(np.abs(parts.sum(0) - c)))
    assert err < 1e-12, (kind, sc, s, err)
    return c, parts, err


PART_NAMES = ("adoption (+)", "relaxation (-)", "infection of cautious susceptibles (-)", "E -> I exits (+)")


# ------------------------------------------------------------------ parts 1-3 (arm 1)

def part1_3(out):
    g = _loader()
    print("C82 — EXPLORATORY, NOT PRE-REGISTERED. Arm 1 (CBFArm1 unchanged, C55 settings), seeds 0-9. "
          "Delta(s) = S2 - S1, same seed; mean +/- SE (SD/sqrt n); no threshold is set (C82).")
    per = {}
    for kind, sc in (("base", "S1"), ("base", "S2"), ("diag", "S2")):
        for s in SEEDS10:
            c = caution(g, kind, sc, s)
            act = active(g(kind, sc, s, "exposed"), g(kind, sc, s, "prevalence"))
            per[(kind, sc, s)] = dict(c=c, act=act, sig=g(kind, sc, s, "awareness_signal"),
                                      a=float(np.nanmean(c[act])), b=float(np.mean(c[:FIXED_WINDOW])),
                                      n_act=int(act.sum()), last_act=int(np.nonzero(act)[0].max()),
                                      attack=float(1 - g(kind, sc, s, "S")[-1]))
    # (a) equals C81's arm-1 values (seeds 0-2) and step23's _mean_caution on C55's cache (seeds 0-9)
    import step21_arm2_s1 as s21
    import step23_arm2_s2 as s23
    c81 = json.load(open(s23.OUT_JSON))["partE2"]["arm1|0"]
    for sc in ("S1", "S2"):
        mine = np.array([per[("base", sc, s)]["a"] for s in SEEDS10])
        ref = s23._mean_caution(s21.make_get(sc), "arm1", SEEDS10)
        assert np.array_equal(mine, ref), sc
        assert np.allclose(mine[:3], c81[sc], rtol=0, atol=1e-15), sc
    print("  check: (a) equals step23's C66 mean caution on C55's cache for all 20 runs, and C81's values for "
          "seeds 0-2")
    res = {}
    print("\nPART 1 — arm 1's mean caution, S1 vs S2")
    for m, lab in (("a", "(a) C66: days with end-of-day E + I > 0"), ("b", "(b) fixed window: days 0-120")):
        v1 = np.array([per[("base", "S1", s)][m] for s in SEEDS10])
        v2 = np.array([per[("base", "S2", s)][m] for s in SEEDS10])
        txt, st = fmt(v2 - v1)
        print(f"  {lab}\n    S1 " + " ".join(f"{v:.4f}" for v in v1) + f" | mean {v1.mean():.4f}\n    S2 "
              + " ".join(f"{v:.4f}" for v in v2) + f" | mean {v2.mean():.4f}\n    Delta "
              + " ".join(f"{v:+.4f}" for v in v2 - v1) + f"\n    mean Delta {txt}")
        d3 = (v2 - v1)[:3]
        print(f"    (seeds 0-2 only: mean Delta {ms(d3)[0]:+.4f} +/- {ms(d3)[1]:.4f}, n 3)")
        res[m] = dict(S1=v1.tolist(), S2=v2.tolist(), delta=st)
    print("  days averaged in (a), per seed: S1 " + " ".join(str(per[("base", "S1", s)]["n_act"]) for s in SEEDS10)
          + " | S2 " + " ".join(str(per[("base", "S2", s)]["n_act"]) for s in SEEDS10))
    print("  last day with E + I > 0: S1 " + " ".join(str(per[("base", "S1", s)]["last_act"]) for s in SEEDS10)
          + " | S2 " + " ".join(str(per[("base", "S2", s)]["last_act"]) for s in SEEDS10))
    # (c)
    mt = [matched(per[("base", "S1", s)]["c"], per[("base", "S1", s)]["act"], per[("base", "S1", s)]["sig"],
                  per[("base", "S2", s)]["c"], per[("base", "S2", s)]["act"], per[("base", "S2", s)]["sig"])
          for s in SEEDS10]
    print("  (c) matched death level: (a)'s days by the 7-day signal on the day (reported deaths per day). Per bin: "
          "days (S1 / S2, summed over seeds), mean caution (S1 / S2, over seeds with days), Delta over seeds with "
          "days in both")
    cres = {}
    for k, nm in enumerate(BIN_NAMES):
        m1 = np.array([r["m1"][k] for r in mt])
        m2 = np.array([r["m2"][k] for r in mt])
        n1 = int(sum(r["n1"][k] for r in mt))
        n2 = int(sum(r["n2"][k] for r in mt))
        txt, st = fmt(m2 - m1)
        print(f"    {nm:22s} days {n1:5d} / {n2:5d} | caution {np.nanmean(m1) if np.isfinite(m1).any() else np.nan:.4f} / "
              f"{np.nanmean(m2) if np.isfinite(m2).any() else np.nan:.4f} | Delta {txt}")
        cres[nm] = dict(days_S1=n1, days_S2=n2, delta=st)
    stdv = np.array([r["std"] for r in mt])
    txt, st = fmt(stdv)
    print("    standardised (S2's bin means weighted by S1's day shares, minus S1): "
          + " ".join(f"{v:+.4f}" for v in stdv) + f"\n    mean {txt}")
    cres["standardised"] = dict(per_seed=stdv.tolist(), **st)
    res["c"] = cres
    out["part1"] = res

    # ---------------- Part 2
    print("\nPART 2 — CBF decomposition, S1 vs S2 (seeds 0-9)")
    sp = {(sc, s): split(g, "base", sc, s) for sc in ("S1", "S2") for s in SEEDS10}
    print(f"  check: B and M change by exactly the recorded flows in all 20 runs; the four parts sum to c(t) "
          f"(largest error {max(v[2] for v in sp.values()):.1e})")
    p2 = {}
    for m, lab in (("a", "(a)'s days"), ("b", "(b) days 0-120")):
        print(f"  mean caution split into parts, {lab}: S1 mean | S2 mean | Delta (S2 - S1)")
        rows = {}
        vals = {}
        for sc in ("S1", "S2"):
            v = []
            for s in SEEDS10:
                c, parts, _ = sp[(sc, s)]
                w = per[("base", sc, s)]["act"] if m == "a" else (np.arange(600) < FIXED_WINDOW)
                v.append([float(np.mean(parts[j][w])) for j in range(4)])
            vals[sc] = np.array(v)
        for j, nm in enumerate(PART_NAMES):
            txt, st = fmt(vals["S2"][:, j] - vals["S1"][:, j])
            print(f"    {nm:40s} {vals['S1'][:, j].mean():+.4f} | {vals['S2'][:, j].mean():+.4f} | {txt}")
            rows[nm] = dict(S1=vals["S1"][:, j].mean(), S2=vals["S2"][:, j].mean(), delta=st)
        inf = lambda sc: vals[sc][:, 2] + vals[sc][:, 3]  # noqa: E731
        txt, st = fmt(inf("S2") - inf("S1"))
        print(f"    {'infection parts together (H3)':40s} {inf('S1').mean():+.4f} | {inf('S2').mean():+.4f} | {txt}")
        rows["infection together"] = dict(S1=inf("S1").mean(), S2=inf("S2").mean(), delta=st)
        txt, st = fmt(vals["S2"].sum(1) - vals["S1"].sum(1))
        print(f"    {'total (= mean caution)':40s} {vals['S1'].sum(1).mean():+.4f} | {vals['S2'].sum(1).mean():+.4f} | {txt}")
        rows["total"] = dict(S1=vals["S1"].sum(1).mean(), S2=vals["S2"].sum(1).mean(), delta=st)
        sign = np.sign(st["mean"])
        d4 = {nm: rows[nm]["delta"]["mean"] for nm in PART_NAMES}
        d3 = {"adoption": d4[PART_NAMES[0]], "relaxation": d4[PART_NAMES[1]],
              "infection together": rows["infection together"]["delta"]["mean"]}
        pick = lambda d: max((k for k in d if np.sign(d[k]) == sign), key=lambda k: abs(d[k]), default=None)  # noqa: E731
        rows["drives_4parts"], rows["drives_grouped"] = pick(d4), pick(d3)
        print(f"    largest Delta with the total's sign: of the four parts (C82's rule as written) -> "
              f"{rows['drives_4parts']}; with the two infection parts together (as C82 assigns them to H3) -> "
              f"{rows['drives_grouped']}")
        p2[m] = rows
    # flows, signal and term over the same days
    print("  flows, signal and term over the same days (per seed, then mean over seeds; per agent = sum of the "
          "flow / sum of the start-of-day stock):")
    ft = {}
    for m, lab in (("a", "(a)'s days"), ("b", "(b) days 0-120")):
        print(f"   {lab}: S1 | S2 | Delta")
        q = {}
        for sc in ("S1", "S2"):
            rows = []
            for s in SEEDS10:
                w = per[("base", sc, s)]["act"] if m == "a" else (np.arange(600) < FIXED_WINDOW)
                fl, sod = g("base", sc, s, "flows"), g("base", sc, s, "sod")
                rows.append(dict(
                    signal=float(np.mean(g("base", sc, s, "awareness_signal")[w])),
                    term=float(np.mean(g("base", sc, s, "social_norm")[w])),
                    adopt_n=float(fl[w, 0].sum()), relax_n=float(fl[w, 1].sum()),
                    adopt_rate=float(fl[w, 0].sum() / sod[w, 0].sum()),
                    relax_rate=float(fl[w, 1].sum() / sod[w, 1].sum()) if sod[w, 1].sum() > 0 else np.nan,
                    inf_SB_n=float(fl[w, 3].sum()), inf_normal_n=float(fl[w, 2].sum())))
            q[sc] = rows
        fr = {}
        for f, lab2 in (("signal", "7-day death signal D(t)"), ("term", "term (S_normal + R)/N, start of day"),
                        ("adopt_rate", "adoption per normal susceptible per day"),
                        ("relax_rate", "relaxation per cautious susceptible per day"),
                        ("adopt_n", "adoptions (count)"), ("relax_n", "relaxations (count)"),
                        ("inf_normal_n", "infections of normal susceptibles"),
                        ("inf_SB_n", "infections of cautious susceptibles")):
            v1 = np.array([r[f] for r in q["S1"]])
            v2 = np.array([r[f] for r in q["S2"]])
            txt, st = fmt(v2 - v1, ".5f" if "rate" in f or f in ("term", "signal") else ".1f")
            print(f"    {lab2:44s} {np.nanmean(v1):.5f} | {np.nanmean(v2):.5f} | {txt}")
            fr[f] = dict(S1=float(np.nanmean(v1)), S2=float(np.nanmean(v2)), delta=st)
        ft[m] = fr
    p2["flows"] = ft
    out["part2"] = p2

    # ---------------- Part 3
    print("\nPART 3 — diagnostic: S2 with the same-seed S1 term in the relaxation rate (exploratory only)")
    p3 = {}
    for m, lab in (("a", "(a) C66"), ("b", "(b) days 0-120")):
        v1 = np.array([per[("base", "S1", s)][m] for s in SEEDS10])
        v2 = np.array([per[("base", "S2", s)][m] for s in SEEDS10])
        vd = np.array([per[("diag", "S2", s)][m] for s in SEEDS10])
        print(f"  {lab}: S1 {v1.mean():.4f} | S2 {v2.mean():.4f} | S2-diagnostic {vd.mean():.4f}")
        print("    S2-diagnostic per seed " + " ".join(f"{v:.4f}" for v in vd))
        t1, st1 = fmt(v2 - v1)
        t2, st2 = fmt(vd - v1)
        t3, st3 = fmt(vd - v2)
        print(f"    Delta = S2 - S1             {t1}\n    Delta_diag = S2-diag - S1   {t2}\n"
              f"    S2-diag - S2                {t3}")
        removed = (st1["mean"] - st2["mean"]) / st1["mean"] if st1["mean"] > 0 else np.nan
        print(f"    share of the rise removed by the S1 term: {100 * removed:.0f}%" if st1["mean"] > 0 else
              "    share of the rise removed by the S1 term: not defined (S2 - S1 is not a rise on seeds 0-9)")
        p3[m] = dict(S2diag=vd.tolist(), delta=st1, delta_diag=st2, diag_minus_S2=st3, removed=removed)
    for kind, sc in (("base", "S1"), ("base", "S2"), ("diag", "S2")):
        at = np.array([per[(kind, sc, s)]["attack"] for s in SEEDS10])
        la = [per[(kind, sc, s)]["last_act"] for s in SEEDS10]
        print(f"  attack ({kind} {sc}): {at.mean():.4f} +/- {ms(at)[1]:.4f} (n 10); last day E + I > 0: "
              + " ".join(map(str, la)))
        p3[f"attack_{kind}_{sc}"] = at.tolist()
    out["part3"] = p3
    return per


# ------------------------------------------------------------------ part 4 and the arm-2 addition

def part4(out):
    import step23_arm2_s2 as s23
    z = np.load(s23.ANS_TABLE)
    A = {c: z[c] for c in s23.COLS}
    y = A["stay"] + A["prec"]
    X = A["norm"].astype(float)
    print("\nPART 4 — arm 2, stored answers only (answers_table.npz; each stored answer counted once; seeds 0-2)")
    print(f"  {len(y):,} answers; social-norm figure X ('About X% ... normally'), per scenario and seed:")
    dist = {}
    for sc, lab in ((0, "S1"), (1, "S2")):
        for s in [None] + SEEDS3:
            msk = (A["scen"] == sc) if s is None else ((A["scen"] == sc) & (A["seed"] == s))
            v = X[msk]
            q = np.percentile(v, [25, 50, 75])
            nm = lab if s is None else f"{lab} seed {s}"
            print(f"    {nm:12s} n {len(v):>9,} | mean {v.mean():6.2f} SD {v.std(ddof=1):5.2f} | quartiles "
                  f"{q[0]:.0f} / {q[1]:.0f} / {q[2]:.0f} | min {v.min():.0f} max {v.max():.0f}")
            dist[nm] = dict(n=int(len(v)), mean=float(v.mean()), sd=float(v.std(ddof=1)), q=q.tolist(),
                            min=float(v.min()), max=float(v.max()))
    names = ("x", "xprev", "cum", "norm", "day", "occ", "eff")
    M = np.column_stack([A[c] for c in names])
    cell = A["action"] * 10 + A["band"]
    bb, ss, nn, gg = s23.fe_ols(y, M, cell, A["seed"])
    ref = json.load(open(s23.OUT_JSON))["partE3"]["slope_controls"]
    for j, c in enumerate(names):
        assert np.isclose(bb[j], ref[c]["b"], rtol=1e-12, atol=0) and np.isclose(ss[j], ref[c]["se"], rtol=1e-12,
                                                                                 atol=0), c
    run = A["scen"] * 10 + A["seed"]
    b6, s6, _, g6 = s23.fe_ols(y, M, cell, run)
    jn = names.index("norm")
    print(f"  C81's fit with the prompt's other numbers (check: equals step23_scores.json): coefficient on X "
          f"{bb[jn]:+.6f} per point (CR1 SE {ss[jn]:.6f}, {gg} seed clusters, {abs(bb[jn]) / ss[jn]:.2f} SE; "
          f"6 run clusters: SE {s6[jn]:.6f}, {abs(b6[jn]) / s6[jn]:.2f} SE; n {nn:,})")
    print("    all coefficients: " + "; ".join(f"{c} {bb[j]:+.6f} (SE {ss[j]:.6f})" for j, c in enumerate(names)))
    s1, s2 = A["scen"] == 0, A["scen"] == 1
    contrib = {c: float(bb[j] * (M[s2, j].mean() - M[s1, j].mean())) for j, c in enumerate(names)}
    dmean = {c: float(M[s2, j].mean() - M[s1, j].mean()) for j, c in enumerate(names)}
    groups = {"deaths (x, previous week, cumulative)": ("x", "xprev", "cum"), "X (social norm)": ("norm",),
              "rest (day, occupation flexibility, response efficacy)": ("day", "occ", "eff")}
    print("  offset: coefficient x (S2 mean - S1 mean) over stored answers")
    for c in names:
        print(f"    {c:6s} S1 mean {M[s1, names.index(c)].mean():9.3f} | S2 mean {M[s2, names.index(c)].mean():9.3f} | "
              f"diff {dmean[c]:+9.3f} | part {contrib[c]:+.5f}")
    gres = {}
    for gname, cs in groups.items():
        v = sum(contrib[c] for c in cs)
        gres[gname] = v
        print(f"    {gname:52s} {v:+.5f}")
    print(f"    X's part with SE from the coefficient alone (|diff| x SE): {contrib['norm']:+.5f} +/- "
          f"{abs(dmean['norm']) * ss[jn]:.5f}")
    tot = sum(contrib.values())
    obs = float(y[s2].mean() - y[s1].mean())
    print(f"    sum of all parts {tot:+.5f}; observed S2 - S1 change in mean stated caution over stored answers "
          f"{obs:+.5f} (S1 {y[s1].mean():.4f}, S2 {y[s2].mean():.4f})")
    dp, xp = gres["deaths (x, previous week, cumulative)"], gres["X (social norm)"]
    off = bool(dp < 0 and xp > 0 and xp >= -dp)
    if dp < 0:
        print(f"    X offsets the deaths part (X's part positive and >= the deaths part's fall): {off}")
    else:
        print(f"    X offsets the deaths part: NOT APPLICABLE as defined - the deaths part is not a fall ({dp:+.5f}), "
              f"because cumulative deaths' negative coefficient outweighs the weekly figures")
    wk = contrib["x"] + contrib["xprev"]
    print(f"    breakdown (not in C82's definition; labelled): the two weekly figures alone (x, previous week) give "
          f"{wk:+.5f}; X's part is {100 * xp / -wk:.0f}% of that fall")
    off = dict(offsets=off, deaths_part_is_fall=bool(dp < 0), weekly_part=wk, x_share_of_weekly=xp / -wk)
    out["part4"] = dict(dist=dist, coef_X=dict(b=float(bb[jn]), se=float(ss[jn]), t=float(abs(bb[jn]) / ss[jn]),
                                               se_runs=float(s6[jn]), n=nn, G=gg),
                        coefs={c: dict(b=float(bb[j]), se=float(ss[j])) for j, c in enumerate(names)},
                        dmean=dmean, contrib=contrib, groups=gres, observed=obs, offset=off)


def arm2_addition(out):
    import step21_arm2_s1 as s21
    import step23_arm2_s2 as s23
    print("\nADDITION (Claude Code, not in Max's list): arm 2's mean caution (C39) under (b) and (c), seeds 0-2")
    c81 = json.load(open(s23.OUT_JSON))["partE2"]["arm2|0"]
    d = {}
    for sc in ("S1", "S2"):
        get = s21.make_get(sc)
        for s in SEEDS3:
            c = get("arm2", "caution", [s])[0]
            act = active(get("arm2", "exposed", [s])[0], get("arm2", "prevalence", [s])[0])
            d[(sc, s)] = dict(c=c, act=act, sig=get("arm2", "awareness_signal", [s])[0],
                              a=float(np.nanmean(c[act])), b=float(np.mean(c[:FIXED_WINDOW])))
        assert np.allclose([d[(sc, s)]["a"] for s in SEEDS3], c81[sc], rtol=0, atol=1e-15), sc
    print("  check: (a) equals C81's arm-2 values")
    res = {}
    for m, lab in (("a", "(a) C66 (= C81)"), ("b", "(b) days 0-120")):
        v1 = np.array([d[("S1", s)][m] for s in SEEDS3])
        v2 = np.array([d[("S2", s)][m] for s in SEEDS3])
        txt, st = fmt(v2 - v1)
        print(f"  {lab}: S1 " + " ".join(f"{v:.4f}" for v in v1) + " | S2 " + " ".join(f"{v:.4f}" for v in v2)
              + f" | Delta {txt}")
        res[m] = dict(S1=v1.tolist(), S2=v2.tolist(), delta=st)
    mt = [matched(d[("S1", s)]["c"], d[("S1", s)]["act"], d[("S1", s)]["sig"],
                  d[("S2", s)]["c"], d[("S2", s)]["act"], d[("S2", s)]["sig"]) for s in SEEDS3]
    print("  (c) per bin: days S1 / S2 (summed over seeds) | Delta over seeds with days in both")
    cres = {}
    for k, nm in enumerate(BIN_NAMES):
        m1 = np.array([r["m1"][k] for r in mt])
        m2 = np.array([r["m2"][k] for r in mt])
        txt, st = fmt(m2 - m1)
        n1, n2 = int(sum(r["n1"][k] for r in mt)), int(sum(r["n2"][k] for r in mt))
        print(f"    {nm:22s} days {n1:4d} / {n2:4d} | Delta {txt}")
        cres[nm] = dict(days_S1=n1, days_S2=n2, delta=st)
    stdv = np.array([r["std"] for r in mt])
    txt, st = fmt(stdv)
    print("    standardised: " + " ".join(f"{v:+.4f}" for v in stdv) + f" | mean {txt}")
    cres["standardised"] = dict(per_seed=stdv.tolist(), **st)
    res["c"] = cres
    out["arm2_addition"] = res


def figures(xmax=300):
    """Part 2: seed means by day (seeds 0-9) of caution, the 7-day signal, the term, adoption per normal
    susceptible and relaxation per cautious susceptible, S1 vs S2. Part 3: caution in S1, S2 and the
    S2 diagnostic."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import step21_arm2_s1 as s21
    g = _loader()
    os.makedirs(FIG_DIR, exist_ok=True)
    col = {"S1": "#257de0", "S2": "#f47230", "diag": "#00b894"}    # categorical slots 1-3, fixed order (step21)
    days = np.arange(600)

    def series(kind, sc, f):
        with np.errstate(all="ignore"):
            if f == "caution":
                return np.array([caution(g, kind, sc, s) for s in SEEDS10])
            if f in ("adopt_rate", "relax_rate"):
                j = 0 if f == "adopt_rate" else 1
                return np.array([g(kind, sc, s, "flows")[:, j] / np.where(g(kind, sc, s, "sod")[:, j] > 0,
                                                                         g(kind, sc, s, "sod")[:, j], np.nan)
                                 for s in SEEDS10])
            return np.array([g(kind, sc, s, f) for s in SEEDS10])

    def style(ax):
        s21._style(ax)
        ax.set_xlim(0, xmax)

    panels = (("caution", "Caution c(t)\nS^B / (S + E)"), ("awareness_signal", "7-day mean of\nreported deaths/day"),
              ("social_norm", "(S_normal + R) / N\n(start of day)"), ("adopt_rate", "Adoptions per normal\nsusceptible per day"),
              ("relax_rate", "Relaxations per cautious\nsusceptible per day"))
    fig, axes = plt.subplots(len(panels), 1, figsize=(9, 11), dpi=150, sharex=True)
    for ax, (f, lab) in zip(axes, panels):
        for sc in ("S1", "S2"):
            with warnings_off():
                y = np.nanmean(series("base", sc, f), axis=0)
            ax.plot(days, y, color=col[sc], linewidth=2, solid_joinstyle="round", label=f"{sc} (R0 {SCEN[sc]['R0']:g})")
        style(ax)
        ax.set_ylim(0, None)
        ax.set_ylabel(lab, color=s21.INK2, fontsize=8.5)
    axes[0].set_ylim(0, 1)
    axes[0].legend(frameon=False, fontsize=8.5, loc="lower right", labelcolor=s21.INK)
    axes[0].set_title("Arm 1 (CBF) in S1 and S2: caution, death signal, social-norm term and switching rates\n"
                      "mean over seeds 0-9 by day, N = 15,000", color=s21.INK, fontsize=11, loc="left")
    axes[-1].set_xlabel("Day", color=s21.INK2, fontsize=9)
    stop = {(k, sc): [int(g(k, sc, s, "stop_day")) for s in SEEDS10] for k, sc in (("base", "S1"), ("base", "S2"),
                                                                                    ("diag", "S2"))}
    note = (f"A run stops when no one is in E, I or H (stop day S1 {min(stop[('base', 'S1')])}-{max(stop[('base', 'S1')])}, "
            f"S2 {min(stop[('base', 'S2')])}-{max(stop[('base', 'S2')])}; 600 = did not stop).\nAfter a run stops, its caution and term keep their last "
            f"values and its rates are left out, so late rate values are means over the runs still going. Days after "
            f"{xmax} not shown.")
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.text(0.01, 0.005, note, fontsize=7.5, color=s21.INK2, ha="left", va="bottom")
    p1 = os.path.join(FIG_DIR, "arm1_S1_S2_decomposition.png")
    fig.savefig(p1, facecolor="white")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
    for kind, sc, lab in (("base", "S1", "S1"), ("base", "S2", "S2"),
                          ("diag", "S2", "S2 with the same-seed S1 term (diagnostic)")):
        with warnings_off():
            y = np.nanmean(series(kind, sc, "caution"), axis=0)
        ax.plot(days, y, color=col["diag" if kind == "diag" else sc], linewidth=2, solid_joinstyle="round", label=lab)
    s21._style(ax)
    ax.set_xlim(0, 600)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Day", color=s21.INK2, fontsize=9)
    ax.set_ylabel("Caution c(t), S^B / (S + E)", color=s21.INK2, fontsize=9)
    ax.set_title("Arm 1 (CBF): caution in S1, S2 and the S2 diagnostic, mean over seeds 0-9 by day",
                 color=s21.INK, fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="lower right", labelcolor=s21.INK)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.text(0.01, 0.01, f"A run's caution keeps its last value after it stops (no one in E, I or H; stop day S1 "
             f"{min(stop[('base', 'S1')])}-{max(stop[('base', 'S1')])}, S2 {min(stop[('base', 'S2')])}-"
             f"{max(stop[('base', 'S2')])}, diagnostic {min(stop[('diag', 'S2')])}-{max(stop[('diag', 'S2')])}; 600 = did not stop).",
             fontsize=7.5, color=s21.INK2, ha="left", va="bottom")
    p2 =os.path.join(FIG_DIR, "arm1_S2_diagnostic_caution.png")
    fig.savefig(p2, facecolor="white")
    plt.close(fig)
    for p in (p1, p2):
        print("written", os.path.relpath(p, ROOT))


class warnings_off:
    def __enter__(self):
        import warnings
        self._c = warnings.catch_warnings()
        self._c.__enter__()
        warnings.simplefilter("ignore")
        self._e = np.errstate(all="ignore")
        self._e.__enter__()

    def __exit__(self, *a):
        self._e.__exit__(*a)
        return self._c.__exit__(*a)


C83_JSON = os.path.join(OUT_DIR, "c83_scores.json")


def c83():
    """C83 (EXPLORATORY, NOT PRE-REGISTERED): C76's main test in C82's fixed window (days 0-120). Same data and
    code as C81 (step21's make_get; stand-in (b) from step22's runs; caution C39 for arm 2 and (b), C55 for
    arm 1); only the averaging window changes. Check: with C66's window it reproduces C81's D."""
    from scipy import stats
    import step21_arm2_s1 as s21
    import step22_noreaction as s22
    import step23_arm2_s2 as s23
    t2 = stats.t.ppf(0.975, 2)
    nb = {"S1": dict(np.load(s22.RUNS)), "S2": dict(np.load(s22.RUN_FILES["S2"][0]))}
    get = {sc: s23._with_nb(s21.make_get(sc), nb[sc]) for sc in ("S1", "S2")}

    def mc(sc, kind, seeds, w):
        if w == "a":
            return s23._mean_caution(get[sc], kind, seeds)
        cau = get[sc](kind, "caution", seeds)[:, :FIXED_WINDOW]
        assert np.isfinite(cau).all(), (sc, kind)
        return cau.mean(1)

    c81 = json.load(open(s23.OUT_JSON))["partE2"]
    c82 = json.load(open(OUT_JSON))
    name = {"arm2": "arm 2", "nb": "stand-in (b)", "arm1": "arm 1"}
    out = {}
    print("C83 — EXPLORATORY, NOT PRE-REGISTERED. C76's main test with C82's fixed window (days 0-120) in place of "
          "C66's (days with end-of-day E + I > 0). Delta(s) = S2 - S1, same seed; D(s) = Delta_arm2(s) - Delta_b(s), "
          "seeds 0-2; SE = SD / sqrt(n). C76 grading: beyond 2 SE weak, beyond 4.30 SE clear, within 2 SE none.")
    for w, lab in (("a", "C66 window (check: = C81)"), ("b", "FIXED WINDOW, days 0-120")):
        print(f"\n  {lab}:")
        dl, res = {}, {}
        for kind in ("arm2", "nb", "arm1"):
            s1, s2 = mc("S1", kind, SEEDS3, w), mc("S2", kind, SEEDS3, w)
            dl[kind] = s2 - s1
            m, se, n = ms(dl[kind])
            print(f"    {name[kind]:13s} S1 " + " ".join(f"{v:.4f}" for v in s1) + " | S2 " + " ".join(f"{v:.4f}" for v in s2)
                  + " | Delta " + " ".join(f"{v:+.4f}" for v in dl[kind]) + f" | mean {m:+.4f} +/- {se:.4f} (n {n})")
            res[kind] = dict(S1=s1.tolist(), S2=s2.tolist(), delta=dl[kind].tolist(), mean=m, se=se, n=n)
        D = dl["arm2"] - dl["nb"]
        m, se, n = ms(D)
        t = abs(m) / se
        gr = s23.grade(t, t2)
        direction = ("arm 2's caution falls MORE than the stand-in's (D < 0)" if m < 0 else
                     "arm 2's caution falls LESS than the stand-in's (D > 0)")
        print("    D(s) " + " ".join(f"{v:+.4f}" for v in D) + f" | mean D {m:+.4f}, SE {se:.4f}, n {n}, |mean D|/SE "
              f"{t:.2f} vs 2 and {t2:.2f} -> {gr}" + ("" if gr.startswith("no") else f": {direction}"))
        res["D"] = dict(D=D.tolist(), mean=m, se=se, n=n, t=t, grade=gr)
        if w == "a":
            assert np.allclose(D, c81["D|0"]["D"], rtol=0, atol=1e-15), "C81's D not reproduced"
            print("    check: D(s) equals C81's for all three seeds")
        out[w] = res
    print("\n  REFERENCE, seeds 0-9, same windows:")
    ref = {}
    for kind in ("nb", "arm1"):
        for w, lab in (("a", "C66 window"), ("b", "days 0-120")):
            d = mc("S2", kind, SEEDS10, w) - mc("S1", kind, SEEDS10, w)
            m, se, n = ms(d)
            print(f"    {name[kind]:13s} {lab:11s} Delta " + " ".join(f"{v:+.4f}" for v in d)
                  + f" | mean {m:+.4f} +/- {se:.4f} (n {n}; |mean|/SE {abs(m) / se:.2f})")
            ref[f"{kind}|{w}"] = dict(delta=d.tolist(), mean=m, se=se, n=n)
    assert np.isclose(ref["arm1|b"]["mean"], c82["part1"]["b"]["delta"]["mean"], rtol=0, atol=1e-15)
    assert np.isclose(ref["arm1|a"]["mean"], c82["part1"]["a"]["delta"]["mean"], rtol=0, atol=1e-15)
    assert np.isclose(ref["nb|a"]["mean"], c81["nb_delta_10"]["mean"], rtol=0, atol=1e-15)
    print("    check: arm 1 equals C82 (both windows); stand-in (b) in C66's window equals C81's information value")
    out["reference_0_9"] = ref
    json.dump(out, open(C83_JSON, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print(f"\nwritten {os.path.relpath(C83_JSON, ROOT)}")


def score():
    out = {}
    part1_3(out)
    part4(out)
    arm2_addition(out)
    json.dump(out, open(OUT_JSON, "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else (bool(o) if isinstance(o, np.bool_) else str(o)))
    print(f"\nwritten {os.path.relpath(OUT_JSON, ROOT)}")


if __name__ == "__main__":
    if "--runs" in sys.argv:
        runs()
    if "--score" in sys.argv:
        score()
    if "--figures" in sys.argv:
        figures()
    if "--c83" in sys.argv:
        c83()
