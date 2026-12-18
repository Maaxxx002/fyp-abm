"""
Free analysis batch 2 (register C94-C98): why caution rises before any death. EXPLORATORY. NO API CALLS.

  --s1   C94 the Qwen rules at zero deaths: computed first-asking caution from the frozen code (the reading itself
         is in the register)
  --s2   C95 method check: replay arm 2's S1 runs (seeds 0-2, bit-for-bit check), keep the pre-death answers,
         evaluate the five rules and arm 1 on them, fit the model, apply the pass rule
  --s3   C96 the same model on arm 2's pre-death answers, S1 and S2 (S2 replayed the same way); SE clustered by seed
  --s3-s3  C96's S3 rows (batch 7, 18 Dec 2026, after arm 2's S3 runs finished): the same code on S3, own files
           (s3_qwen_answers_S3.*, predeath_S3.npz)
  --s4   C97 the start-up calculation (stand-in (b) check, then arm 2)
  --s5   C98 overshoot (arm 1 vs W1) and C93's shape measures by p

Only --s3-s3 opens results/arm2/S3_N15000_seed*. Nothing the arm-2 runner uses is edited; step18/step22 are imported
unchanged. Pools use at most 8 processes.

Usage:  py -3.14 experiments/step30_free_batch2.py --s1 | --s2 | --s3 | --s4 | --s5
"""
import hashlib
import json
import math
import multiprocessing as mp
import os
import sys
import time

import numpy as np

sys.modules["qwen_client"] = None        # no API path can be reached from this script
sys.modules["openai"] = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
import step19_arm3_qwen as s19  # noqa: E402

OUT = os.path.join(ROOT, "results", "free_batch2")
NR = os.path.join(ROOT, "results", "arm2", "noreaction")
SEEDS3 = [0, 1, 2]
INPUTS = ("day", "norm", "flex", "eff", "band", "action")
LABEL = {"day": "day", "norm": "% going about normally", "flex": "ease of staying home",
         "eff": "belief in precautions", "band": "age band", "action": "current action"}
FUNCS = ["arm1"] + [f"q{k}" for k in s19.RULES]
FNAME = {"arm1": "arm 1", **{f"q{k}": f"rule {k}" for k in s19.RULES}}
# C94 (reading of the frozen code): inputs that change the output when every death figure is 0
READS = {"q1": {"norm", "flex", "eff", "band", "action"}, "q2": {"norm", "flex", "eff", "band", "action"},
         "q3": {"norm", "flex", "eff", "action"}, "q4": {"norm", "flex", "eff", "band", "action"},
         "q5": {"norm", "flex", "eff", "band", "action"}, "arm1": {"norm", "action"}}
_G = {}


class Tee:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, s=""):
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def ms(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    return (float(x.mean()) if n else np.nan, float(x.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan, n)


# ------------------------------------------------------------------ rules at zero deaths

def rule_fn(k):
    from arm3 import load_rule, RULE_DIR_QWEN_V2
    return load_rule(k, RULE_DIR_QWEN_V2)


def perc(day, norm, action, band, vul, flex, eff):
    from perception import PerceptionV2
    return PerceptionV2(current_action=action, age_band=int(band), vulnerability=float(vul),
                        occupation_flex=float(flex), response_efficacy=float(eff), deaths_7day_mean=0.0,
                        deaths_cumulative=0.0, deaths_7day_mean_7d_ago=0.0, social_norm=float(norm),
                        population=15000, day=int(day))


def careful(o):
    return o["stay_home"] + o["precautions"]


def arm1_zero(norm, action):
    """C85 version (a), one day, at zero deaths: 0 from normal, exp(-mu_B n) from precautions; None from stay home."""
    from shared_world import CBFArm1
    if action == "stay_home":
        return None
    cb = CBFArm1()
    a = cb.beta_B * (1.0 - math.exp(-cb.gamma_beh * 0.0))
    return 1.0 - math.exp(-a) if action == "normal" else math.exp(-cb.mu_B * norm)


def section1():
    from population import build_population
    log = Tee(os.path.join(OUT, "s1_rules_zero_deaths.log"))
    log("C94 - the Qwen rules at zero deaths, computed from the frozen code. Rule hashes: " + str(s19.check_rules()))
    pop = build_population(N=15000, seed=0)
    out = {}
    log("Mean chance of choosing stay home or precautions, over all 15,000 agents' own traits, every death figure 0, "
        "day 10:")
    log("rule | from normal at '% normal' 100 / 90 / 70 / 50 | from precautions at 100 / 90 / 70 / 50")
    for k in s19.RULES:
        f = rule_fn(k)
        row = {}
        for act in ("normal", "precautions"):
            for n in (1.0, 0.9, 0.7, 0.5):
                v = np.mean([careful(f(perc(10, n, act, pop.age_band[i], pop.vulnerability[i], pop.occupation_flex[i],
                                             pop.response_efficacy[i]))) for i in range(15000)])
                row[f"{act}|{n}"] = float(v)
        out[f"q{k}"] = row
        log(f"rule {k} | " + " / ".join(f"{row[f'normal|{n}']:.3f}" for n in (1.0, 0.9, 0.7, 0.5)) + " | "
            + " / ".join(f"{row[f'precautions|{n}']:.3f}" for n in (1.0, 0.9, 0.7, 0.5)))
    # day is not read at zero deaths: same output on day 0, 10 and 60 (all agents, current normal, '% normal' 0.9)
    for k in s19.RULES:
        f = rule_fn(k)
        same = all(careful(f(perc(d, 0.9, "normal", pop.age_band[i], pop.vulnerability[i], pop.occupation_flex[i],
                                  pop.response_efficacy[i]))) ==
                   careful(f(perc(10, 0.9, "normal", pop.age_band[i], pop.vulnerability[i], pop.occupation_flex[i],
                                  pop.response_efficacy[i]))) for d in (0, 3, 30, 60) for i in range(0, 15000, 50))
        log(f"  rule {k}: output identical on days 0, 3, 30, 60 and 10 at zero deaths (300 agents): {same}")
        out[f"q{k}"]["day_free"] = bool(same)
    json.dump(out, open(os.path.join(OUT, "s1_rules_zero_deaths.json"), "w"), indent=1)


# ------------------------------------------------------------------ replay: pre-death answers with prompt facts

def _replay(task):
    import step18_arm2_run as s18
    import step21_arm2_s1 as s21
    import step22_noreaction as s22
    from population import build_population
    from shared_world import run_shared_world
    sc, seed = task
    assert sc in ("S1", "S2", "S3")

    class Rec(s18.Arm2LLM):
        def fetch(self, missing):
            """0 requests: every answer must already be stored (step18's fetch imports the API client first)."""
            if missing:
                raise RuntimeError(f"{len(missing)} answers not in store")

        def prompts_for(self, day, agents, view):
            prompts = super().prompts_for(day, agents, view)
            self._today = prompts
            return prompts

        def decide(self, day, agents, view, rng):
            out = super().decide(day, agents, view, rng)
            prompts, act = self._today, view["action"]
            shas = [hashlib.sha256(p.encode("utf-8")).hexdigest() for p in prompts]
            size, first = {}, {}
            for j, h in enumerate(shas):
                size[h] = size.get(h, 0) + 1
                first.setdefault(h, j)
            cum = float(view["reported_deaths"].sum())
            if cum == 0.0:
                self.n_dec_pre += len(agents)
            self.n_all += sum(min(self.m, v) for v in size.values())
            for h, j in first.items():
                if cum != 0.0:
                    continue
                i = agents[j]
                for a in range(min(self.m, size[h])):
                    f = self.store[f"{self.run_key}|{h}|{a}"]["final"]
                    self.rows.append((seed, day, float(view["social_norm"]), int(act[i]), int(i), size[h],
                                      f["stay_home"], f["precautions"], f["normal"]))
            return out

    s18.check_template()
    d = s21.run_dir(seed, sc)
    store = s22._ReadOnlyStore(os.path.join(d, "answers.jsonl"))
    pop = build_population(N=s19.N, seed=0)
    dec = Rec(s22._NoModel(), store, pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
    dec.rows, dec.n_dec_pre, dec.n_all = [], 0, 0
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=s18.DAYS, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=s18.P_REDECIDE, stop_deciding_when_no_infection=True,
                         **s18.SCENARIOS[sc])
    z = np.load(os.path.join(d, "outputs.npz"))
    mine = {k: np.asarray(v) for k, v in o.items() if k != "N"}
    mine["day_stats"] = np.array(dec.days, np.int64).reshape(-1, 5)
    same = set(z.files) == set(mine) and all(z[k].dtype == mine[k].dtype and z[k].shape == mine[k].shape
                                             and z[k].tobytes() == mine[k].tobytes() for k in z.files)
    return task, same, len(store.d), dec.n_all, dec.n_dec_pre, np.array(dec.rows, float)


def situations(sc, log):
    """Pre-death answers of arm 2 in sc (seeds 0-2), one row per stored answer, with prompt facts; cached."""
    from population import build_population
    from render_v2 import half_up
    path = os.path.join(OUT, f"predeath_{sc}.npz")
    if not os.path.exists(path):
        t0 = time.time()
        with mp.Pool(3) as p:
            res = p.map(_replay, [(sc, s) for s in SEEDS3])
        rows = []
        for (sc_, s), same, n_store, n_all, n_dec, r in res:
            log(f"  {sc} seed {s}: replay from stored answers bit-identical to outputs.npz: {same}; stored answers "
                f"{n_store:,}, recorded {n_all:,}; pre-death answers {len(r):,}; pre-death decisions (agents asked) "
                f"{n_dec:,}")
            if not same or n_all != n_store:
                log("STOP: replay check failed.")
                sys.exit(1)
            rows.append(r)
        R = np.concatenate(rows)
        np.savez(path, rows=R)
        log(f"  replays {time.time() - t0:.0f} s")
    R = np.load(path)["rows"]
    pop = build_population(N=s19.N, seed=0)
    i = R[:, 4].astype(int)
    D = dict(seed=R[:, 0].astype(int), day=R[:, 1], norm_exact=R[:, 2], action=R[:, 3].astype(int), agent=i,
             group=R[:, 5], stay=R[:, 6], prec=R[:, 7], normal=R[:, 8], band=pop.age_band[i].astype(int),
             vul=pop.vulnerability[i], flex_exact=pop.occupation_flex[i], eff_exact=pop.response_efficacy[i])
    D["norm"] = np.array([half_up(100 * x) for x in D["norm_exact"]]) / 100.0       # as the prompt shows them
    D["flex"] = np.array([half_up(10 * x) for x in D["flex_exact"]]) / 10.0
    D["eff"] = np.array([half_up(10 * x) for x in D["eff_exact"]]) / 10.0
    D["caution"] = D["stay"] + D["prec"]
    return D


# ------------------------------------------------------------------ model

ACT = ("normal", "precautions", "stay_home")


def design(D, m):
    bands = sorted(set(D["band"][m].tolist()))
    cols = [np.ones(m.sum()), D["day"][m], D["norm"][m], D["flex"][m], D["eff"][m]]
    names = ["const", "day", "norm", "flex", "eff"]
    acts = sorted(set(D["action"][m].tolist()))
    for a in acts[1:]:
        cols.append((D["action"][m] == a).astype(float))
        names.append(f"act{a}")
    for b in bands[1:]:
        cols.append((D["band"][m] == b).astype(float))
        names.append(f"band{b}")
    return np.column_stack(cols), names, bands, acts


def q(x, p):
    return float(np.quantile(x, p, method="inverted_cdf"))


def fit(D, y, m, cluster=None):
    """OLS of y on C95's inputs over rows m. Effects (10th-90th percentile ranges) with SE (classical, or CR1 by
    `cluster`)."""
    X, names, bands, acts = design(D, m)
    yy = y[m]
    XtX_inv = np.linalg.pinv(X.T @ X)
    b = XtX_inv @ X.T @ yy
    u = yy - X @ b
    n, k = X.shape
    if cluster is None:
        V = XtX_inv * (u @ u / (n - k))
    else:
        g = cluster[m]
        meat = np.zeros((k, k))
        G = sorted(set(g.tolist()))
        for c in G:
            s = X[g == c].T @ u[g == c]
            meat += np.outer(s, s)
        V = XtX_inv @ meat @ XtX_inv * (len(G) / (len(G) - 1)) * ((n - 1) / (n - k))
    idx = {nm: j for j, nm in enumerate(names)}

    def contrast(c):
        return float(c @ b), float(np.sqrt(max(c @ V @ c, 0.0)))

    eff, ranges = {}, {}
    for v in ("day", "norm", "flex", "eff"):
        lo, hi = q(D[v][m], 0.1), q(D[v][m], 0.9)
        c = np.zeros(k)
        c[idx[v]] = hi - lo
        eff[v] = contrast(c)
        ranges[v] = (lo, hi)
    b10, b90 = int(q(D["band"][m], 0.1)), int(q(D["band"][m], 0.9))
    c = np.zeros(k)
    if b90 != bands[0]:
        c[idx[f"band{b90}"]] += 1
    if b10 != bands[0]:
        c[idx[f"band{b10}"]] -= 1
    eff["band"] = contrast(c)
    ranges["band"] = (b10, b90)
    lev = {acts[0]: (0.0, 0.0)}
    for a in acts[1:]:
        cc = np.zeros(k)
        cc[idx[f"act{a}"]] = 1
        lev[a] = contrast(cc)
    hi_a = max(lev, key=lambda a: lev[a][0])
    lo_a = min(lev, key=lambda a: lev[a][0])
    cc = np.zeros(k)
    if hi_a != acts[0]:
        cc[idx[f"act{hi_a}"]] += 1
    if lo_a != acts[0]:
        cc[idx[f"act{lo_a}"]] -= 1
    eff["action"] = contrast(cc)
    r2 = 1 - (u @ u) / ((yy - yy.mean()) @ (yy - yy.mean()))
    return dict(effects=eff, ranges=ranges, levels={ACT[a]: v for a, v in lev.items()}, n=int(n), r2=float(r2))


# ------------------------------------------------------------------ code's own effects (partial dependence)

def _eval(task):
    """One function on the situations under every perturbation C95 needs. Returns base values and changes."""
    fn, cols, R = task
    D = {c: R[:, j] for j, c in enumerate(cols)}
    n = len(D["day"])
    from population import build_population
    pop = build_population(N=s19.N, seed=0)
    vul_of = {int(b): float(pop.vulnerability[pop.age_band == b][0]) for b in range(10)}
    f = None if fn == "arm1" else rule_fn(int(fn[1:]))

    def val(day, norm, act, band, flex, eff):
        if fn == "arm1":
            r = arm1_zero(norm, act)
            return np.nan if r is None else r
        return careful(f(perc(day, norm, act, band, vul_of[int(band)], flex, eff)))

    def run(over):
        return np.array([val(over.get("day", D["day"][i]), over.get("norm", D["norm_exact"][i]),
                             over.get("action", ACT[int(D["action"][i])]), over.get("band", D["band"][i]),
                             over.get("flex", D["flex_exact"][i]), over.get("eff", D["eff_exact"][i]))
                         for i in range(n)])
    P = {v: (q(D[k], 0.1), q(D[k], 0.9)) for v, k in (("day", "day"), ("norm", "norm_exact"), ("flex", "flex_exact"),
                                                       ("eff", "eff_exact"), ("band", "band"))}
    base = run({})
    pd = {}
    for v, (lo, hi) in P.items():
        pd[v] = float(np.nanmean(run({v: hi}) - run({v: lo})))
    lev = {a: float(np.nanmean(run({"action": a}))) for a in ACT}
    return fn, base, pd, lev


def section2():
    log = Tee(os.path.join(OUT, "s2_method_check.log"))
    log("C95 - method check on decision rules whose inputs are known. Situations: arm 2's S1 pre-death answers "
        "(cumulative reported deaths 0 at the question), seeds 0-2, one row per stored answer.")
    D = situations("S1", log)
    n = len(D["day"])
    log(f"CHECK pre-death answers, seeds 0-2: {n:,} (C74: 140,734): {n == 140734}")
    if n != 140734:
        log("STOP (C95): count differs from C74.")
        sys.exit(1)
    log(f"  per seed: " + ", ".join(f"{int((D['seed'] == s).sum()):,}" for s in SEEDS3) + f"; days {int(D['day'].min())}"
        f"-{int(D['day'].max())}; current action normal / precautions / stay home "
        + " / ".join(f"{int((D['action'] == a).sum()):,}" for a in range(3)))
    r_all = float(np.corrcoef(D["day"], D["norm"])[0, 1])
    r_seed = [float(np.corrcoef(D["day"][D["seed"] == s], D["norm"][D["seed"] == s])[0, 1]) for s in SEEDS3]
    log(f"day and the '% normal' share move together: Pearson r {r_all:+.3f} overall; per seed "
        + ", ".join(f"{x:+.3f}" for x in r_seed))
    cols = ("day", "norm_exact", "action", "band", "flex_exact", "eff_exact")
    R = np.column_stack([D[c] for c in cols])
    t0 = time.time()
    with mp.Pool(6) as p:
        res = p.map(_eval, [(fn, cols, R) for fn in FUNCS])
    log(f"evaluated arm 1 and the five rules on every situation with every perturbation: {time.time() - t0:.0f} s")
    out, mixed = {}, {}
    corr_in = {v: (D[v] if v not in ("band", "action") else D[v].astype(float)) for v in INPUTS}
    for fn, base, pd, lev in res:
        m = np.isfinite(base)
        if fn == "arm1":
            m &= D["action"] != 2
        r = fit(D, base, m)
        code = dict(pd)
        lv = {a: lev[a] for a in ACT if np.isfinite(lev[a])}
        code["action"] = max(lv.values()) - min(lv.values())
        # check: code effect exactly 0 iff the input is not read at zero deaths (C94)
        zero_ok = all((code[v] == 0.0) == (v not in READS[fn]) for v in INPUTS)
        E = r["effects"]
        big = max(abs(E[v][0]) for v in INPUTS)
        verdict, fails = {}, []
        for v in INPUTS:
            est, se = E[v]
            if v in READS[fn]:
                if v == "action":
                    ok_sign = all(np.sign(r["levels"][a][0] - r["levels"]["normal"][0])
                                  == np.sign(lev[a] - lev["normal"]) for a in r["levels"] if a != "normal")
                else:
                    ok_sign = np.sign(est) == np.sign(code[v])
                ok = bool(abs(est) > 2 * se and ok_sign)
            else:
                ok = bool(abs(est) < 0.10 * big)
            verdict[v] = ok
            if not ok:
                others = [w for w in INPUTS if w != v]
                cw = {w: abs(float(np.corrcoef(corr_in[v][m], corr_in[w][m])[0, 1])) for w in others}
                partner = max(cw, key=cw.get)
                fails.append((v, partner, cw[partner]))
        passed = all(verdict.values())
        mixed[fn] = fails
        out[fn] = dict(model=r, code=code, code_levels=lev, zero_check=zero_ok, verdict=verdict, passed=passed,
                       fails=fails, largest=big)
        log(f"\n{FNAME[fn]} (n {r['n']:,} situations{'; stay-home situations left out' if fn == 'arm1' else ''}; "
            f"model R^2 {r['r2']:.3f})")
        log(f"  CHECK code's own effect is exactly 0 for every input C94 lists as not read, non-zero otherwise: {zero_ok}")
        log("  input | 10th-90th range | model effect +/- SE | code's own effect | reads? | pass")
        for v in INPUTS:
            rg = r["ranges"].get(v, ("levels", ""))
            log(f"  {LABEL[v]:22s} | {rg[0]}-{rg[1]} | {E[v][0]:+.4f} +/- {E[v][1]:.4f} | {code[v]:+.4f} | "
                f"{'yes' if v in READS[fn] else 'no'} | {'ok' if verdict[v] else 'FAIL'}")
        log("  action levels (model, vs normal): " + ", ".join(f"{a} {x[0]:+.4f}" for a, x in r["levels"].items())
            + " | code's mean at each level: " + ", ".join(f"{a} {lev[a]:.4f}" for a in ACT if np.isfinite(lev[a])))
        log(f"  => {'PASS' if passed else 'FAIL'}" + ("" if passed else " - mixed up: " + "; ".join(
            f"{LABEL[v]} (most correlated with {LABEL[w]}, |r| {c:.2f})" for v, w, c in fails)))
        if not zero_ok:
            log("STOP (C95): the code-computed effects disagree with C94's reading.")
            sys.exit(1)
    n_rules = sum(out[f"q{k}"]["passed"] for k in s19.RULES)
    not_sep = sorted({v for f in mixed.values() for v, w, c in f} | {w for f in mixed.values() for v, w, c in f})
    log(f"\nPREDICTION 1 (passes for arm 1 and >= 3 rules): arm 1 {'PASS' if out['arm1']['passed'] else 'FAIL'}, "
        f"rules {n_rules}/5 -> {'HOLDS' if out['arm1']['passed'] and n_rules >= 3 else 'FAILS'}")
    pairs = {frozenset((v, w)) for f in mixed.values() for v, w, c in f}
    log(f"PREDICTION 2 (if anything is mixed up, it is day with the '% normal' share): pairs mixed up "
        f"{[sorted(p) for p in pairs] or 'none'} -> " + ("not applicable (nothing mixed up)" if not pairs else
                                                         ("HOLDS" if pairs == {frozenset(('day', 'norm'))} else "FAILS")))
    log(f"inputs to report as 'not separable' in C96: {[LABEL[v] for v in not_sep] or 'none'}")
    json.dump(dict(out=out, r_day_norm=r_all, r_day_norm_seed=r_seed, not_separable=not_sep),
              open(os.path.join(OUT, "s2_method_check.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


def section3(scs=("S1", "S2"), name="s3_qwen_answers"):
    log = Tee(os.path.join(OUT, f"{name}.log"))
    s2 = json.load(open(os.path.join(OUT, "s2_method_check.json")))
    ns = set(s2["not_separable"])
    log("C96 - the C95 model on arm 2's stored pre-death answers (one row per stored answer). SE clustered by seed "
        "(CR1, 3 clusters: FRAGILE)." + (" S3 after its runs." if "S3" not in scs else ""))
    log(f"inputs C95 found mixed up, reported as 'not separable': {[LABEL[v] for v in sorted(ns)] or 'none'}")
    out = {}
    for sc in scs:
        D = situations(sc, log)
        m = np.ones(len(D["day"]), bool)
        r = fit(D, D["caution"], m, cluster=D["seed"])
        E = r["effects"]
        big = max(abs(E[v][0]) for v in INPUTS)
        order = sorted(INPUTS, key=lambda v: -abs(E[v][0]))
        log(f"\n=== {sc}: {r['n']:,} answers (seeds 0-2: " + ", ".join(f"{int((D['seed'] == s).sum()):,}" for s in SEEDS3)
            + f"); days {int(D['day'].min())}-{int(D['day'].max())}; mean caution {D['caution'].mean():.4f}; "
            f"R^2 {r['r2']:.3f}; r(day, % normal) {np.corrcoef(D['day'], D['norm'])[0, 1]:+.3f}")
        log("  input | 10th-90th range | effect +/- clustered SE (|effect|/SE) | note")
        for v in order:
            rg = r["ranges"].get(v, ("levels", ""))
            log(f"  {LABEL[v]:22s} | {rg[0]}-{rg[1]} | {E[v][0]:+.4f} +/- {E[v][1]:.4f} ({abs(E[v][0]) / E[v][1]:.1f}) | "
                f"{'NOT SEPARABLE (C95)' if v in ns else ''}")
        log("  action levels vs normal: " + ", ".join(f"{a} {x[0]:+.4f} +/- {x[1]:.4f}" for a, x in r["levels"].items()))
        p1 = set(order[:2]) == {"action", "band"}
        p2 = E["norm"][0] < 0 and abs(E["norm"][0]) > 2 * E["norm"][1]
        p3 = abs(E["day"][0]) < 0.10 * big
        log(f"  PREDICTION 1 (current action and age band the two largest effects): top two {[LABEL[v] for v in order[:2]]}"
            f" -> {'HOLDS' if p1 else 'FAILS'}")
        log(f"  PREDICTION 2 (lower '% normal' -> more caution, beyond 2 clustered SE): {E['norm'][0]:+.4f} +/- "
            f"{E['norm'][1]:.4f} -> {'HOLDS' if p2 else 'FAILS'}{' [not separable per C95]' if 'norm' in ns else ''}")
        log(f"  PREDICTION 3 (|day effect| < 10% of the largest): {abs(E['day'][0]):.4f} vs {0.1 * big:.4f} -> "
            f"{'HOLDS' if p3 else 'FAILS'}{' [not separable per C95]' if 'day' in ns else ''}")
        out[sc] = dict(model=r, order=order, p1=p1, p2=bool(p2), p3=bool(p3))
    json.dump(out, open(os.path.join(OUT, f"{name}.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


# ------------------------------------------------------------------ start-up calculation (C97)

def startup(a, b, days=29, p=0.3):
    c, out = 0.0, []
    for _ in range(days):
        c = c + p * ((1 - c) * a - c * b)
        out.append(c)
    return np.array(out)                    # out[t] = share careful at the end of day t


def section4():
    import step21_arm2_s1 as s21
    log = Tee(os.path.join(OUT, "s4_startup.log"))
    z = np.load(os.path.join(NR, "pool.npz"))
    P = {c: np.concatenate([z[f"{s}#{c}"] for s in SEEDS3]) for c in ("zero", "cum_pos", "action", "stay", "prec",
                                                                      "normal")}
    days = (7, 14, 21, 28)

    def ab(m):
        nrm = m & (P["action"] == 0)
        crf = m & (P["action"] != 0)
        return (float(np.mean(P["stay"][nrm] + P["prec"][nrm])), float(np.mean(P["normal"][crf])),
                int(nrm.sum()), int(crf.sum()))
    log("C97 - start-up calculation: c(t) = c(t-1) + 0.3 [(1 - c(t-1)) a - c(t-1) b], c(-1) = 0; c(t) = end of day t.")
    a, b, n1, n2 = ab(P["zero"] == 1)
    calc = startup(a, b)
    r = np.load(os.path.join(NR, "runs.npz"))
    sim = np.nanmean(np.array([r[f"nb|{s}#caution"] for s in SEEDS3]), 0)
    log(f"CHECK on stand-in (b): pool = C74's zero-signal answers ({n1 + n2:,}): a = {a:.4f} (from {n1:,} answers with "
        f"current normal), b = {b:.4f} (from {n2:,} with current precautions or stay home); settled share a/(a+b) "
        f"{a / (a + b):.4f}")
    diffs = {}
    for d in days:
        diffs[d] = calc[d] - sim[d]
        log(f"  day {d}: calculation {calc[d]:.4f}, stand-in (b) simulated mean (S1, seeds 0-2) {sim[d]:.4f}, "
            f"difference {diffs[d]:+.4f}")
    ok = all(abs(x) <= 0.03 for x in diffs.values())
    log(f"  => within 0.03 on all four days: {ok}")
    out = dict(standin=dict(a=a, b=b, calc=calc.tolist(), sim=sim[:29].tolist(), ok=ok))
    if not ok:
        log("STOP (C97): the calculation misses stand-in (b) by more than 0.03; arm 2's part is not computed.")
        log(f"PREDICTION 1 (check passes): FAILS (largest miss {max(abs(x) for x in diffs.values()):.4f})")
        json.dump(out, open(os.path.join(OUT, "s4_startup.json"), "w"), indent=1)
        return
    log("PREDICTION 1 (check passes): HOLDS")
    a2, b2, m1, m2 = ab(P["cum_pos"] == 0)
    calc2 = startup(a2, b2)
    a2runs = s21.load_arm2("S1")
    arm2 = np.nanmean(np.array([a2runs[s]["caution"] for s in SEEDS3]), 0)
    log(f"\nARM 2: a and b from its pre-death answers only ({m1 + m2:,}): a = {a2:.4f} ({m1:,} answers, current normal), "
        f"b = {b2:.4f} ({m2:,}, current careful); settled share {a2 / (a2 + b2):.4f}")
    for d in days:
        log(f"  day {d}: calculation {calc2[d]:.4f}, arm 2 actual mean caution (S1, seeds 0-2) {arm2[d]:.4f}, "
            f"difference {calc2[d] - arm2[d]:+.4f}")
    p2 = abs(calc2[21] - arm2[21]) <= 0.05
    log(f"PREDICTION 2 (within 0.05 on day 21): {calc2[21] - arm2[21]:+.4f} -> {'HOLDS' if p2 else 'FAILS'}")
    out["arm2"] = dict(a=a2, b=b2, calc=calc2.tolist(), actual=arm2[:29].tolist(), p2=bool(p2))
    json.dump(out, open(os.path.join(OUT, "s4_startup.json"), "w"), indent=1)


# ------------------------------------------------------------------ follow-ups (C98)

def section5():
    from scipy.stats import t as tdist
    log = Tee(os.path.join(OUT, "s5_followups.log"))
    c55, w = np.load(s19.C55_CACHE), np.load(os.path.join(ROOT, "results", "free_batch1", "s3b_runs.npz"))
    log("C98 (1) - overshoot: share of a run's infections (daily incidence) on days after its own peak day (first "
        "day of maximum prevalence). Seeds 0-9.")
    out = {}

    def share(inc, prev):
        pk = int(np.argmax(prev))
        return float(inc[pk + 1:].sum() / inc.sum()), pk
    for sc in ("S1", "S2", "S3"):
        a = [share(c55[f"arm1|arm1|{sc}|{s}#incidence"], c55[f"arm1|arm1|{sc}|{s}#prevalence"]) for s in range(10)]
        b = [share(w[f"W1|{sc}|{s}#incidence"], w[f"W1|{sc}|{s}#prevalence"]) for s in range(10)]
        d = np.array([x[0] for x in a]) - np.array([y[0] for y in b])
        m, se, n = ms(d)
        holds = m < 0 and abs(m) > 2 * se
        out[sc] = dict(arm1=[x[0] for x in a], W1=[y[0] for y in b], diff=d.tolist(), mean=m, se=se, n=n, holds=holds)
        log(f"  {sc}: arm 1 {ms([x[0] for x in a])[0]:.4f}, W1 {ms([y[0] for y in b])[0]:.4f}; arm 1 - W1 {m:+.4f} +/- "
            f"{se:.4f} (n {n}; |mean|/SE {abs(m) / se:.2f}; t(0.975, 9) {tdist.ppf(0.975, 9):.2f}) -> prediction "
            f"(arm 1 smaller, beyond 2 SE) {'HOLDS' if holds else 'FAILS'}")
        log(f"      per seed arm 1: {' '.join(f'{x[0]:.3f}' for x in a)}")
        log(f"      per seed W1:    {' '.join(f'{y[0]:.3f}' for y in b)}")
    s4 = json.load(open(os.path.join(ROOT, "results", "free_batch1", "s4_sweep.json")))["scores"]
    log("\nC98 (2) - from C93 (information): S1, mean over seeds 0-9 (n = 10 runs; E24 over runs where defined)")
    log("rule | p | stretch | peak reduction % | E24 28-day | E24 7-day | E26 28 / 7")
    ps = (0.1, 0.2, 0.3, 0.5, 1.0)
    rng = {}
    for k in s19.RULES:
        rows = [s4[f"q{k}|S1|{p}"] for p in ps]
        for p, r in zip(ps, rows):
            log(f"rule {k} | {p} | x{r['stretch'][0]:.2f} | {100 * r['peak_red'][0]:.1f} | {r['e24_28'][0]:+.3f} "
                f"({r['e24_28'][1]}) | {r['e24_7'][0]:+.3f} ({r['e24_7'][1]}) | {r['e26_28'][0]} / {r['e26_7'][0]}")
        rng[k] = {m: (min(r[m][0] for r in rows), max(r[m][0] for r in rows))
                  for m in ("stretch", "peak_red", "e24_28", "e24_7")}
        log(f"  rule {k} range over p: stretch x{rng[k]['stretch'][0]:.2f}-x{rng[k]['stretch'][1]:.2f}; peak reduction "
            f"{100 * rng[k]['peak_red'][0]:.1f}-{100 * rng[k]['peak_red'][1]:.1f}%; E24 28-day "
            f"{rng[k]['e24_28'][0]:+.3f} to {rng[k]['e24_28'][1]:+.3f}; 7-day {rng[k]['e24_7'][0]:+.3f} to "
            f"{rng[k]['e24_7'][1]:+.3f}")
    out["c93_ranges"] = rng
    json.dump(out, open(os.path.join(OUT, "s5_followups.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


if __name__ == "__main__":
    mp.freeze_support()
    os.makedirs(OUT, exist_ok=True)
    for flag, fn in (("--s3-s3", lambda: section3(("S3",), "s3_qwen_answers_S3")), ("--s1", section1), ("--s2", section2), ("--s3", section3), ("--s4", section4),
                     ("--s5", section5)):
        if flag in sys.argv:
            fn()
