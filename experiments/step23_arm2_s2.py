"""
Step 23 (register C80-C81): arm-2 S2 results, seeds 0-2 (C75), and C76's pre-registered analysis.
NO API CALLS.

  B-D  C73's code unchanged: step21's part_b, part_c and part_d with the scenario set to S2 (arm 1 and the
       controls from C55's cache, the five Qwen rules from C66's cache, arm 2 from results/arm2/S2_*).
       Part C is graded by C76's rule (second note): beyond 2 SE weak evidence, beyond t(0.975, 2) =
       4.30 SE clear evidence, within 2 SE no evidence either way.
  E    C76, exactly as written there and in its two notes:
       (2) main test: per-run mean caution (C66: C39 caution averaged over days with end-of-day E + I > 0;
           step21.per_seed, the code behind C66's column), D(s) = [arm 2 S2 - S1] - [stand-in (b) S2 - S1],
           seeds 0-2; stand-in (b) in S1 = C74's runs, in S2 = step22 --sim --scenario S2. Reference: arm 1.
           Information: days 0-13 left out; stand-in (b)'s change on seeds 0-9.
       (3) answer level: every stored arm-2 answer of S1 and S2, seeds 0-2, counted once (as C74's pool),
           its prompt numbers read from the prompt text that the bit-identical replay rebuilds. OLS of the
           stated caution (stay home + precautions) on x (the prompt's 7-day death figure) with a fixed
           effect per (current action x age band) cell; CR1 SE clustered by seed (3 clusters). Levels: x = 0
           vs x >= the 90th percentile. Information: slope per scenario, 6 run clusters, other prompt numbers
           added.
  F    figures: step21.figures with the scenario set to S2.

Usage:  py -3.14 experiments/step23_arm2_s2.py --answers   (replay the six runs; results/arm2/answers_table.npz)
        py -3.14 experiments/step23_arm2_s2.py --score     (B-E; prints; results/arm2/step23_scores.json)
        py -3.14 experiments/step23_arm2_s2.py --figures   (F)
Stand-in (b) in S2 first: py -3.14 experiments/step22_noreaction.py --sim --scenario S2
S3 (C89): experiments/step28_s3_arm2.py calls _replay, parts_bcd and figures with the scenario S3 (plumbing only;
the defaults are S2, as before).
"""
import hashlib
import json
import os
import re
import sys
import time
import warnings
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import render_v2 as r2  # noqa: E402
import step18_arm2_run as s18  # noqa: E402
import step19_arm3_qwen as s19  # noqa: E402
import step21_arm2_s1 as s21  # noqa: E402
import step22_noreaction as s22  # noqa: E402

SEEDS2, SEEDS10 = s21.SEEDS2, s21.SEEDS10
RUNS6 = [(sc, s) for sc in ("S1", "S2") for s in SEEDS2]
ANS_TABLE = os.path.join(s21.ARM2_DIR, "answers_table.npz")
OUT_JSON = os.path.join(s21.ARM2_DIR, "step23_scores.json")
COLS = ("scen", "seed", "day", "x", "xprev", "cum", "norm", "occ", "eff", "action", "band", "stay", "prec", "normal")
SKIP_DAYS = 14                                      # C76 (2) information: days 0-13 left out (C74's check)
ACT_CODE = {r2.ACTION_TEXT[name]: code for code, name in s18.ACT_NAME.items()}
AGE_CODE = {t: b for b, t in enumerate(r2.AGE_TEXT)}
RX = re.compile(
    r"spreading in your town for (\d+) days\..*?(?:In the past week|Since the outbreak began), (\d+) people in "
    r"your town.*?(?:In the week before that, (\d+) died\.|Between the start of the outbreak and a week ago, (\d+) "
    r"died\.|A week ago, (\d+) people had died of it\.) In total, (\d+) people in your town have died of it so "
    r"far\..*?About (\d+)% of people in your town.*?You are (.+?)\. For someone your age.*?if you chose to: (\d+) "
    r"on a scale.*?protects you: (\d+) on a scale.*?Lately you have been (.+?)\.", re.S)


def parse(prompt):
    """The prompt's numbers as shown: day, x (deaths in the past week; days 0-6: since the outbreak began),
    the previous week's figure, cumulative deaths, social norm %, occupation flexibility and response
    efficacy (0-10), current action code, age band."""
    m = RX.search(prompt)
    g = m.groups()
    xprev = next(v for v in g[2:5] if v is not None)
    return (int(g[0]), int(g[1]), int(xprev), int(g[5]), int(g[6]), int(g[8]), int(g[9]),
            ACT_CODE[g[10]], AGE_CODE[g[7]])


# ------------------------------------------------------------------ answers (C76 point 3 data)

class _Recorder(s18.Arm2LLM):
    """Arm2LLM unchanged; after each day, one row per stored answer used that day (as C74's pool), with
    the numbers of the prompt it answered."""

    def prompts_for(self, day, agents, view):
        prompts = super().prompts_for(day, agents, view)
        self._today = prompts
        return prompts

    def decide(self, day, agents, view, rng):
        out = super().decide(day, agents, view, rng)
        prompts, act, band = self._today, view["action"], self.pop.age_band
        shas = [hashlib.sha256(p.encode("utf-8")).hexdigest() for p in prompts]
        size, first = Counter(shas), {}
        for j, h in enumerate(shas):
            first.setdefault(h, j)
        x_check = r2.half_up(min(7, day) * float(view["awareness_signal"]))
        rows = []
        for h, j in first.items():
            i = agents[j]
            p = parse(prompts[j])
            assert p[0] == day and p[1] == x_check and p[7] == int(act[i]) and p[8] == int(band[i]), (day, p)
            for a in range(min(self.m, size[h])):
                f = self.store[f"{self.run_key}|{h}|{a}"]["final"]
                rows.append((self.scen, self.seed) + p + (f["stay_home"], f["precautions"], f["normal"]))
        self.chunks.append(np.array(rows, float))
        return out


def _replay(sc, seed):
    from population import build_population
    from shared_world import run_shared_world
    s18.check_template()
    d = s21.run_dir(seed, sc)
    store = s22._ReadOnlyStore(os.path.join(d, "answers.jsonl"))
    pop = build_population(N=s19.N, seed=0)
    dec = _Recorder(s22._NoModel(), store, pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
    dec.chunks, dec.scen, dec.seed = [], {"S1": 0, "S2": 1, "S3": 2}[sc], seed
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=s18.DAYS, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=s18.P_REDECIDE, stop_deciding_when_no_infection=True,
                         **s18.SCENARIOS[sc])
    z = np.load(os.path.join(d, "outputs.npz"))
    mine = {k: np.asarray(v) for k, v in o.items() if k != "N"}
    mine["day_stats"] = np.array(dec.days, np.int64).reshape(-1, 5)
    same = set(z.files) == set(mine) and all(z[k].dtype == mine[k].dtype and z[k].shape == mine[k].shape
                                             and z[k].tobytes() == mine[k].tobytes() for k in z.files)
    return same, len(store.d), np.concatenate(dec.chunks)


def answers():
    t0, parts = time.time(), []
    for sc, seed in RUNS6:
        t1 = time.time()
        same, n_store, rows = _replay(sc, seed)
        assert same, f"{sc} seed {seed}: replay differs from outputs.npz"
        assert len(rows) == n_store, (sc, seed, len(rows), n_store)
        print(f"{sc} seed {seed}: replay from stored answers bit-identical to outputs.npz: {same}; stored answers "
              f"{n_store:,}, every one used once: {len(rows) == n_store}; x = 0 on {int((rows[:, 3] == 0).sum()):,}; "
              f"{time.time() - t1:.0f}s", flush=True)
        parts.append(rows)
    A = np.concatenate(parts)
    np.savez_compressed(ANS_TABLE, **{c: A[:, j] for j, c in enumerate(COLS)})
    print(f"{len(A):,} answers; written {os.path.relpath(ANS_TABLE, ROOT)} ({time.time() - t0:.0f}s)")


# ------------------------------------------------------------------ statistics

def fe_ols(y, X, cell, cluster):
    """OLS of y on X (n x k) with a fixed effect per cell (within transformation); CR1 cluster-robust
    covariance, c = G/(G-1) (n-1)/(n-K), K = k + number of cells. Returns beta, SE, n, G."""
    X = np.asarray(X, float).reshape(len(y), -1)
    _, ci = np.unique(cell, return_inverse=True)
    cnt = np.bincount(ci)
    dm = lambda v: v - (np.bincount(ci, weights=v) / cnt)[ci]  # noqa: E731
    yd, Xd = dm(np.asarray(y, float)), np.column_stack([dm(X[:, j]) for j in range(X.shape[1])])
    XtX = Xd.T @ Xd
    beta = np.linalg.solve(XtX, Xd.T @ yd)
    u = yd - Xd @ beta
    _, gi = np.unique(cluster, return_inverse=True)
    G, n, K = gi.max() + 1, len(y), X.shape[1] + len(cnt)
    S = np.stack([np.bincount(gi, weights=Xd[:, j] * u, minlength=G) for j in range(X.shape[1])])
    B = np.linalg.inv(XtX)
    V = (G / (G - 1)) * ((n - 1) / (n - K)) * B @ (S @ S.T) @ B
    return beta, np.sqrt(np.diag(V)), n, int(G)


def grade(t, t2):
    """C76's grading (second note)."""
    if not np.isfinite(t):
        return "undefined"
    return "CLEAR evidence (> 4.30 SE)" if t > t2 else ("weak evidence (> 2 SE)" if t > 2 else "no evidence either way")


# ------------------------------------------------------------------ B-D

def parts_bcd(out, sc="S2"):
    from scipy import stats
    t2 = stats.t.ppf(0.975, 2)
    s21.SC = sc
    get = s21.make_get(sc)
    s21.part_b(get, out)
    s21.part_c(get, out)
    print("\nPART C graded by C76's rule (beyond 2 SE weak, beyond 4.30 SE clear, within 2 SE no evidence either way):")
    for k, r in out["partC_arm2"].items():
        m, x = k.split("|")
        r["grade"] = grade(r["t"], t2)
        print(f"  {m} | arm 2 - {s21.NAME[x]} | {r['mean']:+.4f} (SE {r['se']:.4f}, n {r['n']}) {r['t']:.2f} SE -> "
              f"{r['grade']}{'' if r['grade'].startswith('no') else (' that arm 2 is higher' if r['mean'] > 0 else ' that arm 2 is lower')}")
    s21.part_d(out)
    return get


# ------------------------------------------------------------------ E (C76)

def _with_nb(base_get, runs):
    def get(kind, f, seeds):
        if kind == "nb":
            return np.array([runs[f"nb|{s}#{f}"] for s in seeds])
        return base_get(kind, f, seeds)
    return get


def _mean_caution(get, kind, seeds, skip=0):
    cau = get(kind, "caution", seeds)
    act = (get(kind, "exposed", seeds) + get(kind, "prevalence", seeds)) > 0
    t = np.arange(cau.shape[1])
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return np.array([np.nanmean(c[a & (t >= skip)]) if (a & (t >= skip)).any() else np.nan
                         for c, a in zip(cau, act)])


def part_e2(get2, out):
    from scipy import stats
    t2 = stats.t.ppf(0.975, 2)
    get1 = s21.make_get("S1")
    nb1, nb2 = dict(np.load(s22.RUNS)), dict(np.load(s22.RUN_FILES["S2"][0]))
    g = {"S1": _with_nb(get1, nb1), "S2": _with_nb(get2, nb2)}
    print("\nPART E — C76, PRE-REGISTERED.\n(2) MAIN TEST. Per-run mean caution as C66 (C39 caution for arm 2 and stand-in "
          "(b), C55's S^B share for arm 1; averaged over days with end-of-day E + I > 0; step21.per_seed). "
          "Delta(s) = S2 - S1, same seed; D(s) = Delta_arm2(s) - Delta_b(s); SE = SD / sqrt(n).")
    mc = {}
    for kind in ("arm2", "nb", "arm1"):
        for sc in ("S1", "S2"):
            seeds = SEEDS10 if kind == "nb" else SEEDS2
            per = np.array([p["mean_caution"] for p in s21.per_seed(g[sc], kind, seeds)])
            mine = _mean_caution(g[sc], kind, seeds)
            assert np.array_equal(per, mine, equal_nan=True), (kind, sc)
            mc[(kind, sc, 0)] = per
            mc[(kind, sc, SKIP_DAYS)] = _mean_caution(g[sc], kind, seeds, SKIP_DAYS)
    name = {"arm2": "arm 2", "nb": "stand-in (b)", "arm1": "arm 1 (reference)"}
    res = {}
    for skip, lab in ((0, "MAIN (all days)"), (SKIP_DAYS, f"INFORMATION: days 0-{SKIP_DAYS - 1} left out")):
        print(f"  {lab}:")
        dl = {}
        for kind in ("arm2", "nb", "arm1"):
            s1, s2 = mc[(kind, "S1", skip)][:3], mc[(kind, "S2", skip)][:3]
            dl[kind] = s2 - s1
            mu, se, n = s21.ms(dl[kind])
            print(f"    {name[kind]:18s} S1 " + ", ".join(f"{v:.4f}" for v in s1) + " | S2 " + ", ".join(f"{v:.4f}" for v in s2)
                  + " | Delta " + ", ".join(f"{v:+.4f}" for v in dl[kind]) + f" | mean Delta {mu:+.4f} +/- {se:.4f} (n {n})"
                  + (f", |mean|/SE {abs(mu) / se:.2f} (reference, no threshold)" if kind == "arm1" else ""))
            res[f"{kind}|{skip}"] = dict(S1=s1.tolist(), S2=s2.tolist(), delta=dl[kind].tolist(), mean=mu, se=se, n=n)
        D = dl["arm2"] - dl["nb"]
        mu, se, n = s21.ms(D)
        t = abs(mu) / se
        direction = ("arm 2's caution falls MORE than the stand-in's (D < 0)" if mu < 0 else
                     "arm 2's caution falls LESS than the stand-in's (D > 0)")
        if skip == 0:                                   # the pre-registered test: graded (C76, both notes)
            gr = grade(t, t2)
            verdict = f"vs 2 and {t2:.2f} -> {gr}" + ("" if gr.startswith("no") else f": {direction}")
        else:                                           # information: C76 sets no threshold (second note)
            gr, verdict = None, f"(information; C76 sets no threshold, not graded); sign: {direction}"
        print(f"    D(s) = " + ", ".join(f"{v:+.4f}" for v in D) + f" | mean D {mu:+.4f}, SE {se:.4f}, n {n}, |mean D|/SE "
              f"{t:.2f} {verdict}")
        res[f"D|{skip}"] = dict(D=D.tolist(), mean=mu, se=se, n=n, t=t, grade=gr)
    d10 = mc[("nb", "S2", 0)] - mc[("nb", "S1", 0)]
    m10, se10, n10 = s21.ms(d10)
    print(f"  INFORMATION: stand-in (b) Delta on seeds 0-9: " + ", ".join(f"{v:+.4f}" for v in d10)
          + f" | mean {m10:+.4f} +/- {se10:.4f} (n {n10})")
    res["nb_delta_10"] = dict(delta=d10.tolist(), mean=s21.ms(d10)[0], se=s21.ms(d10)[1], n=s21.ms(d10)[2])
    out["partE2"] = res


def part_e3(out):
    from scipy import stats
    t2 = stats.t.ppf(0.975, 2)
    z = np.load(ANS_TABLE)
    A = {c: z[c] for c in COLS}
    y, x = A["stay"] + A["prec"], A["x"]
    cell = A["action"] * 10 + A["band"]
    run = A["scen"] * 10 + A["seed"]
    n_cells = len(np.unique(cell))
    print(f"\n(3) ANSWER LEVEL. {len(y):,} stored answers (S1 {int((A['scen'] == 0).sum()):,}, S2 {int((A['scen'] == 1).sum()):,}; "
          f"seeds 0-2), each counted once; outcome = stated caution (stay home + precautions); x = the prompt's 7-day "
          f"death figure (days 0-6: deaths since the outbreak began, {int((A['day'] < 7).sum()):,} answers); {n_cells} "
          f"(current action x age band) cells. Fallback answers: {int(np.isnan(y).sum())}.")
    print(f"    x: mean {x.mean():.3f}, median {np.median(x):.0f}, max {x.max():.0f}; x = 0 on {int((x == 0).sum()):,} "
          f"answers ({100 * np.mean(x == 0):.1f}%)")
    res = {}
    b, se, n, G = fe_ols(y, x, cell, A["seed"])
    t = abs(b[0]) / se[0]
    gr = grade(t, t2)
    print(f"  MAIN: slope {b[0]:+.6f} per death in the past week (CR1 SE {se[0]:.6f}, clusters = seeds, G = {G}, n = {n:,}); "
          f"|slope|/SE {t:.2f} vs 2 and {t2:.2f} -> {gr}" + ("" if gr.startswith("no") else
          (": stated caution RISES with the death figure" if b[0] > 0 else ": stated caution FALLS with the death figure")))
    res["slope"] = dict(b=float(b[0]), se=float(se[0]), n=n, G=G, t=float(t), grade=gr)
    # levels
    q90 = float(np.percentile(x, 90))
    zero, top = x == 0, x >= q90
    print(f"  LEVELS: 90th percentile of x = {q90:g} (numpy default; inverted-CDF value "
          f"{float(np.percentile(x, 90, method='inverted_cdf')):g}); x = 0: {int(zero.sum()):,} answers, mean caution "
          f"{y[zero].mean():.4f}; x >= {q90:g}: {int(top.sum()):,} answers ({100 * top.mean():.1f}%), mean caution "
          f"{y[top].mean():.4f}; raw difference {y[top].mean() - y[zero].mean():+.4f}")
    for lab, msk in (("x = 0", zero), (f"x >= {q90:g}", top)):
        print(f"    {lab}: by scenario S1 {int((msk & (A['scen'] == 0)).sum()):,} / S2 {int((msk & (A['scen'] == 1)).sum()):,}; "
              f"by seed " + ", ".join(f"{int((msk & (A['seed'] == s)).sum()):,}" for s in SEEDS2))
    m2 = zero | top
    bl, sel, nl, Gl = fe_ols(y[m2], top[m2].astype(float), cell[m2], A["seed"][m2])
    print(f"    cell-adjusted difference (top tenth - zero): {bl[0]:+.4f} (CR1 SE {sel[0]:.4f}, G = {Gl}, n = {nl:,}); "
          f"|diff|/SE {abs(bl[0]) / sel[0]:.2f} (C76 sets no threshold for this; not graded)")
    res["levels"] = dict(q90=q90, n_zero=int(zero.sum()), mean_zero=float(y[zero].mean()), n_top=int(top.sum()),
                         mean_top=float(y[top].mean()), adj=float(bl[0]), adj_se=float(sel[0]), n=nl, G=Gl)
    # information
    print("  INFORMATION (C76 sets no thresholds; not graded):")
    for sc, lab in ((0, "S1"), (1, "S2")):
        m = A["scen"] == sc
        bb, ss, nn, gg = fe_ols(y[m], x[m], cell[m], A["seed"][m])
        print(f"    slope, {lab} only: {bb[0]:+.6f} (SE {ss[0]:.6f}, G = {gg}, n = {nn:,}) {abs(bb[0]) / ss[0]:.2f} SE")
        res[f"slope_{lab}"] = dict(b=float(bb[0]), se=float(ss[0]), n=nn, G=gg)
    bb, ss, nn, gg = fe_ols(y, x, cell, run)
    print(f"    slope, clusters = runs: {bb[0]:+.6f} (SE {ss[0]:.6f}, G = {gg}, n = {nn:,}) {abs(bb[0]) / ss[0]:.2f} SE")
    res["slope_runs"] = dict(b=float(bb[0]), se=float(ss[0]), n=nn, G=gg)
    names = ("x", "xprev", "cum", "norm", "day", "occ", "eff")
    X = np.column_stack([A[c] for c in names])
    bb, ss, nn, gg = fe_ols(y, X, cell, A["seed"])
    print(f"    with the prompt's other numbers (seed clusters, G = {gg}, n = {nn:,}): " + "; ".join(
        f"{c} {bb[j]:+.6f} (SE {ss[j]:.6f}, {abs(bb[j]) / ss[j]:.2f} SE)" for j, c in enumerate(names)))
    res["slope_controls"] = {c: dict(b=float(bb[j]), se=float(ss[j])) for j, c in enumerate(names)}
    out["partE3"] = res


def score():
    out = {}
    get2 = parts_bcd(out)
    part_e2(get2, out)
    part_e3(out)
    json.dump(out, open(OUT_JSON, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print(f"\nwritten {os.path.relpath(OUT_JSON, ROOT)}")


def figures(sc="S2"):
    s21.SC = sc
    s21.figures()


if __name__ == "__main__":
    for flag, fn in (("--answers", answers), ("--score", score), ("--figures", figures)):
        if flag in sys.argv:
            fn()
