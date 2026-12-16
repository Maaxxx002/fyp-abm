"""
Batch 4, Part A (register C101, C102). EXPLORATORY. NO API CALLS.

  --a1   C101 belief spread: C100's belief curves (P bases, each model) under other Beta shapes (no runs)
  --a2   C102 who is left, by belief: mean shown belief among never-ill agents by day; arm 2 replayed (S1, S2, seeds
         0-2; 0 requests), stand-in (b), the control and rules 1-2 re-run (S1, S2, seeds 0-9); bit-for-bit checks

Never opens results/arm2/S3_N15000_seed*. Nothing the arm-2 runner uses is edited. Pools use at most 8 processes.

Usage:  py -3.14 experiments/step33_batch4.py --a1 | --a2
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

OUT = os.path.join(ROOT, "results", "batch4")
WORKERS = 8
SCS2 = ("S1", "S2")
SEEDS10, SEEDS3 = list(range(10)), [0, 1, 2]
CMP = ("S", "prevalence", "incidence", "deaths")
NAME = {"arm2": "arm 2", "nb": "stand-in (b)", "ctrl": "control", "q1": "rule 1", "q2": "rule 2"}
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
    x = np.asarray(x, float)
    return float(x.mean()), (float(x.std(ddof=1) / math.sqrt(x.size)) if x.size > 1 else float("nan")), int(x.size)


# ====================================================================== A1 (C101)
SHAPES = [(2, 2), (1, 1), (0.5, 0.5), (3, 2), (2, 3)]


def shown_probs(a, b):
    from scipy.stats import beta
    edges = [0.0] + [(k + 0.5) / 10 for k in range(10)] + [1.0]    # half_up(10x) = k on [(k-0.5)/10, (k+0.5)/10)
    c = beta.cdf(edges, a, b)
    return np.diff(c)                                               # k = 0..10


def section_a1():
    log = Tee(os.path.join(OUT, "a1_belief_spread.log"))
    rep = json.load(open(os.path.join(ROOT, "results", "onefact", "report.json")))
    log("C101: mean caution under other Beta shapes for belief, from C100's belief curves (levels 0, 2, 5, 8, 10; linear "
        "between). INFORMATION ONLY: one curve per base with every other fact at the base's values; ignores interactions "
        "with other facts and any effect of belief on who stays uninfected.")
    for s in SHAPES:
        p = shown_probs(*s)
        log(f"  Beta{s}: mean {s[0] / (s[0] + s[1]):.2f}; P(shown 0..10) = " + ", ".join(f"{x:.3f}" for x in p))
    out = {}
    log("\n| Model | Base | Beta(2,2) | Beta(1,1) Δ | Beta(0.5,0.5) Δ | Beta(3,2) Δ | Beta(2,3) Δ |")
    log("|---|---|---|---|---|---|---|")
    for m, short in (("qwen3.8-flash", "flash"), ("qwen3.8-max", "max")):
        for b in ("P2", "P8"):
            means = rep[f"{b}|{m}"]["belief"]["means"]
            xs = np.array([10 * float(lv) for lv, _, _ in means])
            ys = np.array([mu for _, mu, _ in means])
            curve = np.interp(np.arange(11), xs, ys)
            vals = {s: float((shown_probs(*s) * curve).sum()) for s in SHAPES}
            base = vals[(2, 2)]
            out[f"{short}|{b}"] = dict(curve=curve.tolist(), means={str(s): v for s, v in vals.items()})
            log(f"| {short} | {b} | {base:.3f} | " + " | ".join(f"{vals[s] - base:+.3f}" for s in SHAPES[1:]) + " |")
    log("\nprediction (C101): Beta(1,1), Beta(0.5,0.5) |Δ| < 0.05 in all 4 cells; Beta(3,2), Beta(2,3) |Δ| in 0.05-0.10 "
        "in all 4 cells")
    d = {s: [out[k]["means"][str(s)] - out[k]["means"][str((2, 2))] for k in out] for s in SHAPES[1:]}
    p1 = all(abs(x) < 0.05 for s in SHAPES[1:3] for x in d[s])
    p2 = all(0.05 <= abs(x) <= 0.10 for s in SHAPES[3:] for x in d[s])
    log(f"  planned shapes: {'HOLDS' if p1 else 'FAILS'} ({', '.join(f'{x:+.3f}' for s in SHAPES[1:3] for x in d[s])})")
    log(f"  moved means:    {'HOLDS' if p2 else 'FAILS'} ({', '.join(f'{x:+.3f}' for s in SHAPES[3:] for x in d[s])})")
    json.dump(out, open(os.path.join(OUT, "a1_belief_spread.json"), "w"), indent=1)


# ====================================================================== A2 (C102)
class Track:
    """Wraps a decision function; records the mean shown belief among never-ill agents each day it is asked."""

    def __init__(self, inner, shown):
        self.inner, self.shown, self.rec = inner, shown, {}

    def __getattr__(self, k):
        return getattr(self.inner, k)

    def decide(self, day, agents, view, rng):
        from shared_world import NEVER_ILL
        m = view["own_health"] == NEVER_ILL
        self.rec[day] = (float(self.shown[m].mean()), int(m.sum()))
        return self.inner.decide(day, agents, view, rng)


def _normal_decider():
    from shared_world import DecisionFunction, NORMAL

    class AskedNormal(DecisionFunction):
        """C102 only: asked agents answer normal (draws only from the decision stream)."""
        mode, redecides = "discrete", True

        def decide(self, day, agents, view, rng):
            return np.full(len(agents), NORMAL, dtype=np.int8)
    return AskedNormal()


def _init():
    import step22_noreaction as s22
    s22._init()
    _G["s22"] = s22


def series(tr, o):
    days = len(o["S"])
    b = np.full(days, np.nan)
    last = np.nan
    for t in range(days):
        if t in tr.rec:
            last = tr.rec[t][0]
        b[t] = last
    pk = int(np.argmax(o["prevalence"]))
    return dict(belief=b, peak=pk, d_peak=float(b[pk] - b[0]), d200=float(b[200] - b[0]),
                last_rec=int(max(tr.rec)), **{f: np.asarray(o[f]) for f in CMP})


def _run(task):
    from population import build_population
    from shared_world import run_shared_world
    from arm3 import Arm3RuleV2
    kind, sc, seed = task
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop, s22 = _G["pop"], _G["s22"]
    shown = np.floor(10 * pop.response_efficacy + 0.5)
    if kind == "ctrl":
        dec = _normal_decider()
    elif kind == "nb":
        dec = s22.Matched(s22._NoModel(), s22._MemStore(), pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
        dec.setup(s22._G["cells"], np.random.default_rng([seed, s22.STREAM]))
    else:
        dec = Arm3RuleV2(int(kind[1:]), pop)
    tr = Track(dec, shown)
    o = run_shared_world(N=s19.N, seed=seed, decision=tr, days=600, f_D=pop.vulnerability, window=7, detection_rate=0.7,
                         redecide_prob=0.3, stop_deciding_when_no_infection=True, **s19.SCEN[sc])
    return task, series(tr, o)


def _replay(task):
    import step18_arm2_run as s18
    import step21_arm2_s1 as s21
    import step22_noreaction as s22
    from population import build_population
    from shared_world import run_shared_world
    sc, seed = task
    assert sc in ("S1", "S2")

    class Rec(s18.Arm2LLM):
        def fetch(self, missing):
            if missing:
                raise RuntimeError(f"{len(missing)} answers not in store")

    s18.check_template()
    d = s21.run_dir(seed, sc)
    store = s22._ReadOnlyStore(os.path.join(d, "answers.jsonl"))
    pop = build_population(N=s19.N, seed=0)
    dec = Rec(s22._NoModel(), store, pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
    tr = Track(dec, np.floor(10 * pop.response_efficacy + 0.5))
    o = run_shared_world(N=s19.N, seed=seed, decision=tr, days=s18.DAYS, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=s18.P_REDECIDE, stop_deciding_when_no_infection=True,
                         **s18.SCENARIOS[sc])
    z = np.load(os.path.join(d, "outputs.npz"))
    mine = {k: np.asarray(v) for k, v in o.items() if k != "N"}
    mine["day_stats"] = np.array(dec.days, np.int64).reshape(-1, 5)
    same = set(z.files) == set(mine) and all(z[k].dtype == mine[k].dtype and z[k].shape == mine[k].shape
                                             and z[k].tobytes() == mine[k].tobytes() for k in z.files)
    return ("arm2", sc, seed), same, series(tr, o)


def section_a2():
    log = Tee(os.path.join(OUT, "a2_belief_left.log"))
    tasks = [(k, sc, s) for k in ("ctrl", "nb", "q1", "q2") for sc in SCS2 for s in SEEDS10]
    reps = [(sc, s) for sc in SCS2 for s in SEEDS3]
    log(f"C102: {len(tasks)} re-runs + {len(reps)} arm-2 replays (0 requests); {WORKERS} workers; about "
        f"{len(tasks) / 800 * 17.3:.0f} min from C93's rate, replays alongside")
    t0, res, rep_same = time.time(), {}, {}
    with mp.Pool(WORKERS, initializer=_init) as p:
        ar = p.map_async(_replay, reps)
        for t, r in p.imap_unordered(_run, tasks):
            res[t] = r
        for t, same, r in ar.get():
            res[t], rep_same[t] = r, same
    log(f"done in {(time.time() - t0) / 60:.1f} min")
    D = s29.Data()
    bad = []
    for (k, sc, s), r in res.items():
        if k == "arm2":
            continue
        for f in CMP:
            if not np.array_equal(np.asarray(r[f], float), np.asarray(D.get(k, f, sc, [s])[0], float)):
                bad.append((k, sc, s, f))
    log(f"CHECK re-runs equal stored series bit for bit ({', '.join(CMP)}; {len(tasks)} runs; the control against C55's "
        f"AlwaysNormal runs): {not bad} {bad[:6]}")
    ok_rep = all(rep_same.values())
    log(f"CHECK arm-2 replays reproduce outputs.npz bit for bit: {ok_rep} {rep_same}")
    if bad or not ok_rep:
        log("STOP (C102): a check failed.")
        sys.exit(1)
    out = {}
    log("\nmean shown belief (0-10) among never-ill agents; change from day 0 to the run's prevalence peak and to day 200; "
        "mean ± SE (n) over seeds")
    log("| Scenario | Arm | belief day 0 | Δ to peak | Δ to day 200 | largest \\|Δ\\| in one run | peak days | last decision day |")
    log("|---|---|---|---|---|---|---|---|")
    for sc in SCS2:
        for k in ("arm2", "q1", "q2", "nb", "ctrl"):
            seeds = SEEDS3 if k == "arm2" else SEEDS10
            rs = [res[(k, sc, s)] for s in seeds]
            b0, dp, d2 = (ms([r["belief"][0] for r in rs]), ms([r["d_peak"] for r in rs]), ms([r["d200"] for r in rs]))
            big = max(max(abs(r["d_peak"]), abs(r["d200"])) for r in rs)
            out[f"{sc}|{k}"] = [dict(seed=s, b0=float(r["belief"][0]), d_peak=r["d_peak"], d200=r["d200"], peak=r["peak"],
                                     last_rec=r["last_rec"], belief=r["belief"][::10].tolist()) for s, r in zip(seeds, rs)]
            log(f"| {sc} | {NAME[k]} | {b0[0]:.3f} | {dp[0]:+.3f} ± {dp[1]:.3f} ({dp[2]}) | {d2[0]:+.3f} ± {d2[1]:.3f} | "
                f"{big:.3f} | {min(r['peak'] for r in rs)}–{max(r['peak'] for r in rs)} | "
                f"{min(r['last_rec'] for r in rs)}–{max(r['last_rec'] for r in rs)} |")
    log("\npredictions (C102):")
    rise = []
    for k in ("arm2", "q1", "q2"):
        for sc in SCS2:
            rows = out[f"{sc}|{k}"]
            dp, d2 = ms([r["d_peak"] for r in rows]), ms([r["d200"] for r in rows])
            ok = dp[0] > 2 * dp[1] and d2[0] > 2 * d2[1]
            rise.append(ok)
            log(f"  rises: {NAME[k]} {sc}: peak {dp[0]:+.3f} ± {dp[1]:.3f}, day 200 {d2[0]:+.3f} ± {d2[1]:.3f} -> "
                f"{'yes' if ok else 'NO'}")
    log(f"  prediction 1 (rises in arm 2, rules 1 and 2, S1 and S2): {'HOLDS' if all(rise) else 'FAILS'} "
        f"({sum(rise)}/{len(rise)})")
    flat = []
    for k in ("nb", "ctrl"):
        for sc in SCS2:
            rows = out[f"{sc}|{k}"]
            dp, d2 = ms([r["d_peak"] for r in rows])[0], ms([r["d200"] for r in rows])[0]
            ok = abs(dp) <= 0.1 and abs(d2) <= 0.1
            flat.append(ok)
            log(f"  flat: {NAME[k]} {sc}: mean Δ peak {dp:+.3f}, day 200 {d2:+.3f} -> {'yes' if ok else 'NO'}")
    log(f"  prediction 2 (flat within 0.1 in stand-in (b) and the control): {'HOLDS' if all(flat) else 'FAILS'} "
        f"({sum(flat)}/{len(flat)})")
    json.dump(out, open(os.path.join(OUT, "a2_belief_left.json"), "w"), indent=1)


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--a1":
        section_a1()
    elif arg == "--a2":
        section_a2()
    else:
        print(__doc__)
