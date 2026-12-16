"""
Batch 6 (register C108-C110). EXPLORATORY.

  --t1               FREE. C108: settled start. Variant A recomputed (must equal the stored runs bit for bit), then
                     variant B (60 infection-free days of behaviour, infection seeded on day 60), then the measures.
  --t2               FREE. C109: arm 2's decisions against PMT (replay of S1/S2 seeds 0-2 from stored answers), plus
                     C104's 1,000 sampled prompts as information.
  --t3check          FREE. C110: builds the 24 fixed-rate prompts, text diff, reuse of C100's answers, plan.
  --t3run MODEL      SPENDS CREDITS (only after --t3check passed): the prompts not reused, x 20 (flash) / 10 (max),
                     at most 2 requests at a time; stops on any HTTP 429. Resumable.
  --t3report         FREE. C110 tables and the prediction.

Every mode except --t3run blocks the OpenAI SDK and disables the Qwen client, so it cannot send a request.
Nothing in src/ is changed: variant B is a wrapper decision function (C108).

Usage:  py -3.14 experiments/step37_batch6.py --t1 | --t2 | --t3check | --t3run qwen3.8-flash | --t3report
"""
import hashlib
import json
import math
import multiprocessing as mp
import os
import sys
import time

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
T3RUN = "--t3run" in sys.argv
if not T3RUN:
    sys.modules["openai"] = None                 # the free modes cannot reach any API path
    import qwen_client as _qc  # noqa: E402

    def _no_client(*a, **k):
        raise RuntimeError("this mode sends no request")
    _qc.make_client = _no_client

OUT = os.path.join(ROOT, "results", "batch6")
SEEDS10 = list(range(10))
SCS = ("S1", "S2")                               # S3 is not touched (still running)
PRE_DAYS = 60
BOOT, BOOT_SEED = 1000, 1216


class Tee:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def ms(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return np.nan, np.nan, 0
    return float(x.mean()), (float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else np.nan), len(x)


def fms(x, f="+.3f"):
    m, se, n = ms(x)
    return f"{m:{f}} ± {se:.3f} (n {n})"


# ====================================================================== Test 1 (C108)
from shared_world import DecisionFunction, NORMAL, NEVER_ILL  # noqa: E402


class Settled(DecisionFunction):
    """C108 variant B: before the unchanged world starts, `pre_days` days of behaviour with no infection.

    initial_actions runs each settling day as run_shared_world runs a decision day: every agent is never ill and
    eligible, asked with p from the decision stream; the view shows day t, no deaths and the social norm
    (S_normal + R)/N with R = 0. The day-60 actions are then handed to the world, which seeds the 10 infections, sets
    them to normal (A38) and runs from its own day 0 (= the seeding day) with the A55 stop."""
    mode = "discrete"
    redecides = True

    def __init__(self, inner, p, pre_days=PRE_DAYS, pre_key=None):
        self.inner, self.p, self.pre_days, self.pre_key = inner, p, pre_days, pre_key

    def initial_actions(self, own_health, rng):
        from model import S, I
        state = sys._getframe(1).f_locals["state"]               # the world's state at its start (check 2)
        N = len(state)
        self.start = dict(S=int((state == S).sum()), I=int((state == I).sum()), other=int(((state != S) & (state != I)).sum()))
        a = np.full(N, NORMAL, np.int8)
        oh = np.full(N, NEVER_ILL, np.int8)
        key = getattr(self.inner, "run_key", None)
        if self.pre_key is not None:
            self.inner.run_key = self.pre_key                      # no answer shared between the two phases
        self.pre_caution = np.zeros(self.pre_days + 1)             # start of day t (t = 0..pre_days)
        for t in range(self.pre_days):
            self.pre_caution[t] = np.mean(a != NORMAL)
            sn = np.count_nonzero(a == NORMAL) / N
            agents = np.flatnonzero(rng.random(N) < self.p)          # every agent is never ill and eligible
            if len(agents):
                view = dict(day=t, N=N, awareness_signal=0.0, reported_deaths=np.zeros(t), social_norm=sn,
                            own_health=oh, action=a.copy())
                a[agents] = self.inner.decide(t, agents, view, rng)
        self.pre_caution[self.pre_days] = np.mean(a != NORMAL)
        if self.pre_key is not None:
            self.inner.run_key = key
        if hasattr(self.inner, "days"):
            self.pre_days_stats, self.inner.days = list(self.inner.days), []
        return a

    def decide(self, day, agents, view, rng):
        return self.inner.decide(day, agents, view, rng)


_G = {}


def _t1_init():
    import step22_noreaction as s22
    s22._init()


def _t1_run(task):
    """(kind, sc, seed, variant) -> record (s19.make_record + m1) and B's settling information."""
    import step19_arm3_qwen as s19
    import step22_noreaction as s22
    from step5_arm3_runs import waves
    from population import build_population
    from shared_world import run_shared_world, AlwaysNormal, CBFArm1
    from arm3 import Arm3RuleV2
    kind, sc, seed, var = task
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop, t0 = _G["pop"], time.time()
    if kind == "nb":
        dec = s22.Matched(s22._NoModel(), s22._MemStore(), pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
        dec.setup(s22._G["cells"], np.random.default_rng([seed, s22.STREAM]))
        kw = dict(redecide_prob=0.3, stop_deciding_when_no_infection=True)
    elif kind.startswith("q"):
        dec = Arm3RuleV2(int(kind[1:]), pop)
        kw = dict(redecide_prob=0.3, stop_deciding_when_no_infection=True)
    else:                                                          # C55's exact calls (step19.run_one)
        assert var == "A", "arm 1 and the control are not run under B (C108: B = A by construction)"
        dec, kw = (CBFArm1() if kind == "arm1" else AlwaysNormal()), {}
    info = {}
    if var == "B":
        dec = Settled(dec, p=0.3, pre_key=f"{sc}|{s19.N}|{seed}|pre" if kind == "nb" else None)
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=600, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, **kw, **s19.SCEN[sc])
    rec = s19.make_record(o, kind)
    rec["m1"] = np.array(waves(rec["incidence"]))
    if var == "B":
        info = dict(start=dec.start, pre_caution=dec.pre_caution.tolist())
    return task, rec, info, time.time() - t0


def _stored(kind, sc):
    import step19_arm3_qwen as s19
    if kind == "nb":
        z = np.load(os.path.join(ROOT, "results", "arm2", "noreaction", "runs.npz" if sc == "S1" else "runs_S2.npz"))
        return lambda s, f: z[f"nb|{s}#{f}"], [k.split("#")[1] for k in z.files if k.startswith("nb|0#")]
    if kind.startswith("q"):
        z = np.load(s19.CACHE)
        return lambda s, f: z[f"{kind}|{sc}|{s}#{f}"], [k.split("#")[1] for k in z.files if k.startswith(f"{kind}|{sc}|0#")]
    z = np.load(s19.C55_CACHE)
    return (lambda s, f: z[f"arm1|{kind}|{sc}|{s}#{f}"],
            [k.split("#")[1] for k in z.files if k.startswith(f"arm1|{kind}|{sc}|0#")])


T1_KINDS = ["nb", "arm1", "ctrl"] + [f"q{k}" for k in range(1, 6)]
T1_NAME = {"nb": "placebo (stand-in (b))", "arm1": "arm 1", "ctrl": "control", **{f"q{k}": f"rule {k}" for k in range(1, 6)}}


def _t1_measures(R, ctrl):
    """R, ctrl: field -> array (seeds x days). Per-run values."""
    import step26_methods as s26
    import step8_plateau_followup as s8
    from step5_arm3_runs import death_resp
    out = {}
    act = (R["exposed"] + R["prevalence"]) > 0
    sigs = {"28": s26.sig(R["deaths"], 28), "7": R["awareness_signal"]}
    for w, sg in sigs.items():
        out[f"e24_{w}"] = death_resp(sg, R["caution"], R["exposed"] + R["prevalence"])
        e = s8.per_run_rev(sg, R["caution"], R["prevalence"], R["exposed"], R["S"])
        out[f"e26_{w}"] = e
        # per-run flags (as per_run_rev): (i) max-lag DR >= 0.3, (ii) SD >= 0.05, (iii) attack >= 0.10
        res = [s8.lag_dr(s_, c_, a_) for s_, c_, a_ in zip(sg, R["caution"], act)]
        out[f"drL_{w}"] = np.array([r[0] for r in res], float)
    sd, mc = [], []
    for c, ac in zip(R["caution"], act):
        m = ac & np.isfinite(c)
        sd.append(float(np.std(c[m], ddof=1)) if m.sum() >= 2 else np.nan)
        mc.append(float(np.mean(c[m])) if m.any() else np.nan)
    out["sd"], out["mean_caution"] = np.array(sd), np.array(mc)
    out["attack"] = 1 - R["S"][:, -1]
    out["final_S"] = R["S"][:, -1]
    out["peak_red"] = 1 - R["prevalence"].max(1) / ctrl["prevalence"].max(1)
    for w in ("28", "7"):
        ok = lambda v, th: np.isfinite(v) & (np.nan_to_num(v, nan=-9) >= th)  # noqa: E731
        out[f"all_{w}"] = ok(out[f"drL_{w}"], 0.3) & ok(out["sd"], 0.05) & (out["attack"] >= 0.10)
    return out


def test1():
    import step8_plateau_followup as s8
    log = Tee(os.path.join(OUT, "t1.log"))
    log("C108 — settled start. EXPLORATORY. No API calls. S1 and S2, seeds 0-9, N = 15,000.")
    import step7_real_plateau_check as rp
    assert (rp.DR_MIN, rp.SD_MIN, rp.ATTACK_MIN) == (0.3, 0.05, 0.10), (rp.DR_MIN, rp.SD_MIN, rp.ATTACK_MIN)
    from shared_world import CBFArm1
    a1 = CBFArm1().transitions(dict(N=15000, awareness_signal=0.0, n_S_normal=15000, n_R=0))
    log(f"arm 1 at signal 0: adoption rate {a1[0][2]!r} (must be 0.0: B = A by construction)")
    assert a1[0][2] == 0.0
    tasksA = [(k, sc, s, "A") for sc in SCS for k in T1_KINDS for s in SEEDS10]
    tasksB = [(k, sc, s, "B") for sc in SCS for k in T1_KINDS if k not in ("arm1", "ctrl") for s in SEEDS10]
    t0 = time.time()
    res = {}
    with mp.Pool(8, initializer=_t1_init) as p:
        for task, rec, info, dt in p.imap_unordered(_t1_run, tasksA + tasksB, chunksize=1):
            res[task] = (rec, info)
            if len(res) % 20 == 0:
                log(f"  {len(res)}/{len(tasksA) + len(tasksB)} runs, {(time.time() - t0) / 60:.1f} min")
    log(f"{len(res)} runs in {(time.time() - t0) / 60:.1f} min (A {len(tasksA)}, B {len(tasksB)})")
    np.savez_compressed(os.path.join(OUT, "t1_runs.npz"),
                        **{f"{'|'.join(map(str, t))}#{f}": v for t, (rec, _) in res.items() for f, v in rec.items()})
    # ---- check 1: A == stored, every stored field
    log("\nCHECK 1 — variant A recomputed vs the stored runs, every stored field, bit for bit:")
    ok1 = True
    for sc in SCS:
        for k in T1_KINDS:
            g, fields = _stored(k, sc)
            bad = [(s, f) for s in SEEDS10 for f in fields
                   if not np.array_equal(np.asarray(res[(k, sc, s, "A")][0][f], float), np.asarray(g(s, f), float),
                                         equal_nan=True)]
            ok1 &= not bad
            log(f"  {T1_NAME[k]}, {sc}: {len(fields)} fields x 10 seeds -> {'identical' if not bad else f'DIFFERS {bad[:5]}'}")
    log(f"CHECK 1 {'PASSED' if ok1 else 'FAILED'}")
    # ---- check 2: the world starts with 10 infected and N - 10 susceptible in every B run
    st = {t: i["start"] for t, (_, i) in res.items() if t[3] == "B"}
    ok2 = all(v == dict(S=14990, I=10, other=0) for v in st.values())
    log(f"\nCHECK 2 — variant B: the epidemic does not exist during the 60 settling days (by construction); at the "
        f"world's start every B run holds 10 infected and 14,990 susceptible agents, none in another compartment: "
        f"{ok2} ({len(st)} runs)")
    # ---- check 3: the placebo's caution settled
    log("\nCHECK 3 — placebo caution (share of all 15,000 agents in precautions or stay home) at the start of day 53 "
        "and day 60:")
    ok3 = True
    pre = {}
    for sc in SCS:
        for k in [x for x in T1_KINDS if x not in ("arm1", "ctrl")]:
            ch = []
            for s in SEEDS10:
                pc = np.array(res[(k, sc, s, "B")][1]["pre_caution"])
                pre[f"{k}|{sc}|{s}"] = pc.tolist()
                ch.append(pc[60] - pc[53])
            ch = np.array(ch)
            if k == "nb":
                ok3 &= bool(np.all(np.abs(ch) < 0.01))
            pcs = np.array([pre[f"{k}|{sc}|{s}"] for s in SEEDS10])
            log(f"  {T1_NAME[k]}, {sc}{'' if k == 'nb' else ' (information)'}: caution at day 60 "
                f"{pcs[:, 60].mean():.4f} (range {pcs[:, 60].min():.4f}-{pcs[:, 60].max():.4f}); day 53 -> 60 change "
                f"max |.| {np.abs(ch).max():.4f}; day 14 {pcs[:, 14].mean():.4f}, day 30 {pcs[:, 30].mean():.4f}")
    log(f"CHECK 3 (placebo, every run under 0.01) {'PASSED' if ok3 else 'FAILED'}")
    json.dump(dict(check1=ok1, check2=ok2, check3=ok3, pre_caution=pre, start=[[list(t), v] for t, v in st.items()]),
              open(os.path.join(OUT, "t1_checks.json"), "w"), indent=1)
    if not (ok1 and ok2 and ok3):
        log("STOP (C108): a check failed; no measure is reported.")
        sys.exit(1)
    # ---- measures
    M = {}
    for sc in SCS:
        ctrl = {f: np.array([res[("ctrl", sc, s, "A")][0][f] for s in SEEDS10]) for f in ("prevalence",)}
        for k in T1_KINDS:
            if k == "ctrl":
                continue
            for var in ("A", "B"):
                v = "A" if k == "arm1" else var                      # arm 1: B = A by construction
                R = {f: np.array([res[(k, sc, s, v)][0][f] for s in SEEDS10]) for f in
                     ("caution", "deaths", "awareness_signal", "exposed", "prevalence", "S")}
                M[(k, sc, var)] = _t1_measures(R, ctrl)
    hdr = ("| arm, scenario | variant | E24 28-day | E24 7-day | E26 28-day: (i)/(ii)/(iii)/all, verdict | "
           "E26 7-day: (i)/(ii)/(iii)/all, verdict | mean caution | caution SD | attack | peak reduction | final S |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|")
    log("\nMEASURES (mean ± SE over seeds, n = runs where defined; E26 counts are runs of 10; arm 1's B = its A by "
        "construction; the control is the same in both variants)\n" + hdr)
    table = {}
    for sc in SCS:
        for k in [x for x in T1_KINDS if x != "ctrl"]:
            for var in ("A", "B"):
                m = M[(k, sc, var)]
                e = {w: m[f"e26_{w}"] for w in ("28", "7")}
                ii = int((np.nan_to_num(m["sd"], nan=-9) >= 0.05).sum())
                iii = int((m["attack"] >= 0.10).sum())
                cnt = {w: (int((np.nan_to_num(m[f'drL_{w}'], nan=-9) >= 0.3).sum()), ii, iii, int(m[f'all_{w}'].sum()))
                       for w in ("28", "7")}
                for w in ("28", "7"):
                    assert cnt[w][3] == e[w]["all_rev"] and cnt[w][0] == e[w]["pass_iL"], (k, sc, var, w)
                ver = {w: "PASS" if cnt[w][3] > 5 else "FAIL" for w in ("28", "7")}
                assert all(ver[w] == e[w]["verdict_rev"] for w in ("28", "7"))
                table[f"{k}|{sc}|{var}"] = dict(
                    e24_28=ms(m["e24_28"]), e24_7=ms(m["e24_7"]), e26_28=cnt["28"], e26_7=cnt["7"], verdict=ver,
                    mean_caution=ms(m["mean_caution"]), sd=ms(m["sd"]), attack=ms(m["attack"]),
                    peak_red=ms(m["peak_red"]), final_S=ms(m["final_S"]))
                log(f"| {T1_NAME[k]}, {sc} | {var} | {fms(m['e24_28'])} | {fms(m['e24_7'])} | "
                    f"{'/'.join(map(str, cnt['28']))}, {ver['28']} | {'/'.join(map(str, cnt['7']))}, {ver['7']} | "
                    f"{fms(m['mean_caution'], '.3f')} | {fms(m['sd'], '.3f')} | {fms(m['attack'], '.3f')} | "
                    f"{fms(m['peak_red'], '.3f')} | {fms(m['final_S'], '.4f')} |")
    # ---- paired B - A
    log("\nPAIRED B − A (same seed; SE = SD/√n over runs where both are defined; the unpaired SE √(SE_A² + SE_B²) "
        "beside it)\n| arm, scenario | measure | B − A | paired SE | |B − A|/SE | unpaired SE | n |\n|---|---|---|---|---|---|---|")
    paired = {}
    for sc in SCS:
        for k in [x for x in T1_KINDS if x != "ctrl"]:
            for meas in ("e24_28", "e24_7", "mean_caution", "peak_red", "final_S"):
                a, b = M[(k, sc, "A")][meas], M[(k, sc, "B")][meas]
                both = np.isfinite(a) & np.isfinite(b)
                d = b[both] - a[both]
                n = int(both.sum())
                mu = float(d.mean()) if n else np.nan
                se = float(d.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan
                use = math.sqrt(ms(a)[1] ** 2 + ms(b)[1] ** 2)
                t = abs(mu) / se if se and se > 0 else (0.0 if mu == 0 else np.inf)
                paired[f"{k}|{sc}|{meas}"] = dict(mean=mu, se=se, t=t, unpaired_se=use, n=n)
                log(f"| {T1_NAME[k]}, {sc} | {meas} | {mu:+.4f} | {se:.4f} | {t:.2f} | {use:.4f} | {n} |")
    # ---- predictions
    log("\nPREDICTIONS (C108 readings)")
    p1 = {f"{sc}|{w}": paired[f"arm1|{sc}|e24_{w}"] for sc in SCS for w in ("28", "7")}
    ok_p1 = all(abs(v["mean"]) <= 2 * v["se"] if v["se"] and np.isfinite(v["se"]) and v["se"] > 0 else v["mean"] == 0
                for v in p1.values())
    log("  1. arm 1's E24 under B within 2 SE of A's, S1 and S2, both signals: "
        + "; ".join(f"{k} {v['mean']:+.4f} (SE {v['se']})" for k, v in p1.items())
        + f" -> {'HOLDS' if ok_p1 else 'FAILS'} (by construction: B = A)")
    p2 = {w: paired[f"nb|S1|e24_{w}"] for w in ("28", "7")}
    ok_p2 = all(v["mean"] < 0 and v["t"] > 2 for v in p2.values())
    log("  2. placebo's E24 in S1 lower under B than A by more than 2 SE, both signals: "
        + "; ".join(f"{w}-day {v['mean']:+.4f} ± {v['se']:.4f} ({v['t']:.2f} SE)" for w, v in p2.items())
        + f" -> {'HOLDS' if ok_p2 else 'FAILS'}")
    for w in ("28", "7"):
        fails = 10 - table[f"nb|S1|B"][f"e26_{w}"][3]
        log(f"  3. ({w}-day) under B the placebo fails E26 in S1 in at least 6 of 10 runs: fails in {fails}/10 -> "
            f"{'HOLDS' if fails >= 6 else 'FAILS'}")
    json.dump(dict(table=table, paired=paired), open(os.path.join(OUT, "t1.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    _ = s8


# ====================================================================== Test 2 (C109)
PMT = {"belief": 0.251, "fatality (severity)": 0.197, "fatality (vulnerability)": 0.160, "ease (reversed cost)": 0.074}


def _t2_replay(task):
    import render_v2 as r2
    import step18_arm2_run as s18
    import step19_arm3_qwen as s19
    import step21_arm2_s1 as s21
    import step22_noreaction as s22
    from population import build_population
    from shared_world import run_shared_world
    sc, seed = task
    pop = build_population(N=s19.N, seed=0)

    class RecStore(s22._ReadOnlyStore):
        def __getitem__(self, key):
            v = super().__getitem__(key)
            self.used.append(v["final"])
            return v

    class Rec(s18.Arm2LLM):
        def fetch(self, missing):
            if missing:
                raise RuntimeError(f"{len(missing)} answers not in store")

        def decide(self, day, agents, view, rng):
            self.store.used = []
            out = super().decide(day, agents, view, rng)
            assert len(self.store.used) == len(agents)
            tot = r2.half_up(float(view["reported_deaths"].sum()))
            nrm = np.array([np.nan if f is None else f["normal"] for f in self.store.used])
            self.ask.append((tot, np.asarray(agents, np.int32), nrm))
            return out

    s18.check_template()
    d = s21.run_dir(seed, sc)
    store = RecStore(os.path.join(d, "answers.jsonl"))
    dec = Rec(s22._NoModel(), store, pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
    dec.ask = []
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=s18.DAYS, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=s18.P_REDECIDE, stop_deciding_when_no_infection=True,
                         **s18.SCENARIOS[sc])
    z = np.load(os.path.join(d, "outputs.npz"))
    mine = {k: np.asarray(v) for k, v in o.items() if k != "N"}
    mine["day_stats"] = np.array(dec.days, np.int64).reshape(-1, 5)
    same = set(z.files) == set(mine) and all(z[k].dtype == mine[k].dtype and z[k].shape == mine[k].shape
                                             and z[k].tobytes() == mine[k].tobytes() for k in z.files)
    tot = np.concatenate([np.full(len(a[1]), a[0], np.int32) for a in dec.ask])
    ag = np.concatenate([a[1] for a in dec.ask])
    nrm = np.concatenate([a[2] for a in dec.ask])
    first_death = int(np.flatnonzero(np.asarray(o["deaths"]) > 0)[0]) if (np.asarray(o["deaths"]) > 0).any() else None
    return task, same, tot, ag, nrm, first_death


def _zs(x, w=None):
    w = np.ones(len(x)) if w is None else w
    m = np.average(x, weights=w)
    sd = math.sqrt(np.average((x - m) ** 2, weights=w))
    return (x - m) / sd


def std_beta(y, X, w=None):
    """Standardized OLS (or WLS) coefficients of y on the columns of X."""
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    Z = np.column_stack([_zs(X[:, j], w) for j in range(X.shape[1])])
    yz = _zs(y, w)
    sw = np.sqrt(w)
    b, *_ = np.linalg.lstsq(Z * sw[:, None], yz * sw, rcond=None)
    return b


def wcorr(a, b, w=None):
    w = np.ones(len(a)) if w is None else w
    return float(np.average(_zs(a, w) * _zs(b, w), weights=w))


TRAITS = ("belief", "fatality", "ease")


def _t2_table(log, label, y, T, w=None, strata=None, rng_seed=BOOT_SEED):
    """y: outcome per unit; T: dict trait -> values; w: weights; strata: for a stratified bootstrap."""
    out = {}
    n = len(y)
    for ver in ("IFR", "log IFR"):
        X = np.column_stack([T["belief"], T["fatality"] if ver == "IFR" else np.log(T["fatality"]), T["ease"]])
        b = std_beta(y, X, w)
        rng = np.random.default_rng(rng_seed)
        bs = []
        for _ in range(BOOT):
            if strata is None:
                idx = rng.integers(0, n, n)
            else:
                idx = np.concatenate([rng.choice(ix, len(ix), replace=True) for ix in strata])
            bs.append(std_beta(y[idx], X[idx], None if w is None else w[idx]))
        bs = np.array(bs)
        lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
        r = [wcorr(y, X[:, j], w) for j in range(3)]
        order = sorted(range(3), key=lambda j: -abs(b[j]))
        out[ver] = dict(beta=b.tolist(), lo=lo.tolist(), hi=hi.tolist(), r=r, rank=[TRAITS[j] for j in order],
                        pmt_order=order == [0, 1, 2])
        log(f"| {label} | {ver} | {n:,} | " + " | ".join(f"{b[j]:+.3f} [{lo[j]:+.3f}, {hi[j]:+.3f}] (r {r[j]:+.3f})"
                                                          for j in range(3))
            + f" | {' > '.join(out[ver]['rank'])} |")
    return out


T2_NOTE = ("Rough comparison only: survey effects on self-reported intention or behaviour versus Qwen's stated "
           "probabilities in our simulated population, whose trait spreads are partly invented (C101, C106).")
T2_HDR = ("| data, window | fatality as | n | belief β [95% CI] (r) | age fatality rate β [95% CI] (r) | "
          "ease β [95% CI] (r) | order by |β| |\n|---|---|---|---|---|---|---|")


def test2():
    import step19_arm3_qwen as s19
    from population import build_population
    log = Tee(os.path.join(OUT, "t2.log"))
    log("C109 — arm 2's decisions against PMT. EXPLORATORY. No API calls. Replay of arm 2's S1 and S2 runs, seeds 0-2.")
    pop = build_population(N=s19.N, seed=0)
    T = dict(belief=np.asarray(pop.response_efficacy, float), fatality=np.asarray(pop.vulnerability, float),
             ease=np.asarray(pop.occupation_flex, float))
    log("trait correlations over the 15,000 agents (Pearson): "
        f"belief-fatality {wcorr(T['belief'], T['fatality']):+.4f}; belief-log fatality "
        f"{wcorr(T['belief'], np.log(T['fatality'])):+.4f}; belief-ease {wcorr(T['belief'], T['ease']):+.4f}; "
        f"fatality-ease {wcorr(T['fatality'], T['ease']):+.4f}; log fatality-ease "
        f"{wcorr(np.log(T['fatality']), T['ease']):+.4f}")
    log(f"distinct age fatality rates: {len(np.unique(T['fatality']))}")
    t0 = time.time()
    with mp.Pool(6) as p:
        res = p.map(_t2_replay, [(sc, s) for sc in SCS for s in range(3)])
    log(f"6 replays in {(time.time() - t0) / 60:.1f} min")
    ok = all(r[1] for r in res)
    for (sc, s), same, tot, ag, nrm, fd in res:
        log(f"  {sc} seed {s}: replay bit-identical to outputs.npz: {same}; askings {len(ag):,}; fallbacks "
            f"{int(np.isnan(nrm).sum())}; first death on day {fd}; askings showing total 0: {int((tot == 0).sum()):,}")
    if not ok:
        log("STOP (C109): a replay differs from outputs.npz.")
        sys.exit(1)
    log("\n" + T2_NOTE)
    log(f"PMT (Sourcing Pack 3a): response efficacy +0.251; perceived severity +0.197; perceived vulnerability +0.160; "
        f"response cost −0.074, so ease (reversed) +0.074. Order by |β|: belief > fatality (severity, vulnerability) > ease.")
    log("\nARM 2 (per agent: mean stated caution 1 − P(normal) over its askings in the window, pooled over seeds 0-2; "
        "standardized β from one regression on the three traits; bootstrap 1,000 over agents)\n" + T2_HDR)
    out = {}
    for sc in SCS:
        R = [r for r in res if r[0][0] == sc]
        for win in ("before the first death", "whole run"):
            sm, cnt = np.zeros(s19.N), np.zeros(s19.N)
            for _, _, tot, ag, nrm, _ in R:
                m = np.isfinite(nrm) & ((tot == 0) if win.startswith("before") else True)
                np.add.at(sm, ag[m], 1 - nrm[m])
                np.add.at(cnt, ag[m], 1)
            keep = cnt > 0
            y = sm[keep] / cnt[keep]
            Tk = {k: v[keep] for k, v in T.items()}
            out[f"{sc}|{win}"] = _t2_table(log, f"arm 2 {sc}, {win} (agents left out: {int((~keep).sum()):,}; mean "
                                           f"askings {cnt[keep].mean():.1f}; mean caution {y.mean():.3f})", y, Tk)
    # per seed, information
    log("\nper seed (information; point estimates, log IFR):")
    for (sc, s), _, tot, ag, nrm, _ in res:
        for win in ("before the first death", "whole run"):
            m = np.isfinite(nrm) & ((tot == 0) if win.startswith("before") else True)
            sm, cnt = np.zeros(s19.N), np.zeros(s19.N)
            np.add.at(sm, ag[m], 1 - nrm[m])
            np.add.at(cnt, ag[m], 1)
            keep = cnt > 0
            X = np.column_stack([T["belief"][keep], np.log(T["fatality"][keep]), T["ease"][keep]])
            b = std_beta(sm[keep] / cnt[keep], X)
            log(f"  {sc} seed {s}, {win}: n {int(keep.sum()):,}; β belief {b[0]:+.3f}, fatality {b[1]:+.3f}, ease {b[2]:+.3f}")
    # ---- C104's sampled prompts (information)
    log("\nINFORMATION — C104's 1,000 sampled prompts (per prompt: mean caution over its 3 answers; C104's weights; "
        "weighted z-scores and least squares; bootstrap 1,000 within C104's strata)\n" + T2_HDR)
    RM = os.path.join(ROOT, "results", "realmax")
    S = json.load(open(os.path.join(RM, "sample.json")))
    P = json.load(open(os.path.join(RM, "prompt_pool.json")))
    samp_occ = {}
    for s in S:
        samp_occ[s["stratum"]] = samp_occ.get(s["stratum"], 0) + s["occ"]
    for mdl in ("qwen3.8-flash", "qwen3.8-max"):
        ans = {}
        for ln in open(os.path.join(RM, mdl, "answers.jsonl"), encoding="utf-8"):
            r = json.loads(ln)
            if r["final"] is not None:
                ans.setdefault(r["sha"], []).append(1 - r["final"]["normal"])
        for win in ("before the first death", "all prompts"):
            U = [s for s in S if s["sha"] in ans and (win == "all prompts" or s["stratum"].startswith("pre_death"))]
            y = np.array([np.mean(ans[s["sha"]]) for s in U])
            w = np.array([s["occ"] * P["weight"][s["stratum"]] / samp_occ[s["stratum"]] for s in U])
            Tk = dict(belief=np.array([s["fields"]["response_efficacy"] for s in U]),
                      fatality=np.array([s["fields"]["vulnerability"] for s in U]),
                      ease=np.array([s["fields"]["occupation_flex"] for s in U]))
            hs = sorted({s["stratum"] for s in U})
            strata = [np.array([i for i, s in enumerate(U) if s["stratum"] == h]) for h in hs]
            out[f"C104|{mdl}|{win}"] = _t2_table(log, f"C104 {mdl.split('-')[-1]}, {win}", y, Tk, w, strata)
    # ---- predictions
    log("\nPREDICTIONS (C109 readings)")
    p1 = {f"{sc}|{ver}": out[f"{sc}|before the first death"][ver]["beta"][0] for sc in SCS for ver in ("IFR", "log IFR")}
    log("  1. belief β ≥ 0.50 before the first death, S1 and S2 (both regressions): "
        + "; ".join(f"{k} {v:+.3f}" for k, v in p1.items()) + f" -> {'HOLDS' if all(v >= 0.5 for v in p1.values()) else 'FAILS'}")
    p2 = {f"{sc}|{win}|{ver}": out[f"{sc}|{win}"][ver] for sc in SCS for win in ("before the first death", "whole run")
          for ver in ("IFR", "log IFR")}
    n_ok = sum(v["pmt_order"] for v in p2.values())
    log(f"  2. order belief > age fatality rate > ease by |β|: holds in {n_ok} of {len(p2)} arm-2 regressions -> "
        f"{'HOLDS' if n_ok == len(p2) else 'FAILS'}")
    for k, v in p2.items():
        log(f"     {k}: {' > '.join(v['rank'])}")
    json.dump(out, open(os.path.join(OUT, "t2.json"), "w"), indent=1)


# ====================================================================== Test 3 (C110)
T3_DIR = os.path.join(ROOT, "results", "ratefix")
T3_DESIGN = os.path.join(T3_DIR, "design.json")
T3_CHECKS = os.path.join(T3_DIR, "checks_passed.json")
T3_MODELS = {"qwen3.8-flash": 20, "qwen3.8-max": 10}
T3_PRICES = {"qwen3.8-flash": (0.15, 0.47), "qwen3.8-max": (2.0, 6.0)}
TOK_A, TOK_B, MAX_OFFSET, TOK_OUT = 53.03404024, 0.26350173, -13, 13.5      # C100's token model
CAP_FACTOR, CONC, ORDER_SEED, T3_BUDGET = 1.10, 2, 20261216, 0.50
SIZES = (15_000, 150_000, 1_000_000)
LEVELS = (1, 5)


def half_up(x):
    return int(math.floor(x + 0.5))


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def t3_counts(kind, level, size):
    f = size / 15_000
    pw = half_up(level * f)
    if kind == "P":
        return pw, 0, pw
    return pw, pw, half_up(20 * f)


def t3_render(fields):
    import render_v2 as r2
    from perception import PerceptionV2
    return r2.render(PerceptionV2(**fields))


def t3_check():
    import render_v2 as r2
    import step18_arm2_run as s18
    import step32_onefact as s32
    os.makedirs(T3_DIR, exist_ok=True)
    if os.path.exists(T3_CHECKS):
        os.remove(T3_CHECKS)
    s18.check_template()
    log = Tee(os.path.join(T3_DIR, "check.log"))
    log(f"C110 — checks. frozen v2 template SHA-256 {s18.FROZEN_SHA} checked")
    sits = {}
    for b, (kind, band) in s32.BASES.items():
        base = s32.base_fields(kind, band)
        for lv in LEVELS:
            for size in SIZES:
                pw, wb, tot = t3_counts(kind, lv, size)
                f = dict(base, population=size, deaths_7day_mean=pw / 7, deaths_7day_mean_7d_ago=wb / 7,
                         deaths_cumulative=float(tot))
                p = t3_render(f)
                assert p == s32.render(f, None)
                shown = (r2.half_up(min(7, f["day"]) * f["deaths_7day_mean"]),
                         r2.half_up(min(7, max(0, f["day"] - 7)) * f["deaths_7day_mean_7d_ago"]),
                         r2.half_up(f["deaths_cumulative"]))
                sid = f"{b}|L{lv}|N{size}"
                sits[sid] = dict(id=sid, base=b, level=lv, size=size, counts=[pw, wb, tot], shown=list(shown),
                                 fields=f, prompt=p, prompt_sha256=sha(p))
    bad_shown = [(k, s["counts"], s["shown"]) for k, s in sits.items() if s["counts"] != s["shown"]]
    log(f"24 prompts; shown past-week / week-before / total equal the intended counts: {not bad_shown} {bad_shown}")
    for sid, s in sits.items():
        dl = [ln for ln in s["prompt"].split("\n") if "died" in ln][0]
        log(f"  {sid}: counts {s['counts']} | {dl}")
    # check 1: text diff against the same base at 15,000 with the same level
    want = sorted({s32.tline("{population}"), s32.tline("{deaths_recent}")})
    log(f"\nCHECK 1 — text diff: each prompt against its base (same base and level at 15,000); allowed lines {want} "
        f"(the town line and the death line):")
    fails = []
    for sid, s in sits.items():
        ref = sits[f"{s['base']}|L{s['level']}|N15000"]["prompt"].split("\n")
        cur = s["prompt"].split("\n")
        ch = None if len(ref) != len(cur) else [i for i in range(len(ref)) if ref[i] != cur[i]]
        if s["size"] == 15_000:
            continue
        if ch is None or not set(ch) <= set(want) or not ch:
            fails.append((sid, ch))
        log(f"  {sid}: lines changed {ch}")
    # also: the 15,000 prompts against C100's base (information: only the death line may differ)
    c100 = json.load(open(os.path.join(ROOT, "results", "onefact", "design.json")))
    cb = {s["id"]: s["prompt"] for s in c100["situations"]}
    for sid, s in sits.items():
        if s["size"] == 15_000:
            ref = cb[f"{s['base']}|base"].split("\n")
            cur = s["prompt"].split("\n")
            ch = [i for i in range(len(ref)) if ref[i] != cur[i]] if len(ref) == len(cur) else None
            if ch is None or not set(ch) <= {s32.tline("{deaths_recent}")}:
                fails.append((sid, ch))
            log(f"  {sid} vs C100's {s['base']} base: lines changed {ch}")
    log(f"CHECK 1 {'PASSED' if not fails else 'FAILED ' + str(fails)}")
    if fails or bad_shown:
        log("STOP (C110): check 1 failed; no request is sent.")
        sys.exit(1)
    # check 2: reuse
    by_sha = {s["prompt_sha256"]: s["id"] for s in c100["situations"]}
    log("\nCHECK 2 — prompts equal to one already asked in C100 (by SHA-256):")
    reuse = {}
    for sid, s in sits.items():
        if s["prompt_sha256"] in by_sha:
            reuse[sid] = by_sha[s["prompt_sha256"]]
    for m, rep in T3_MODELS.items():
        rows = [json.loads(ln) for ln in open(os.path.join(ROOT, "results", "onefact", m, "answers.jsonl"), encoding="utf-8")]
        for sid, cid in reuse.items():
            k = [r for r in rows if r["sid"] == cid]
            assert all(r["prompt_sha256"] == sits[sid]["prompt_sha256"] for r in k)
            log(f"  {m}: {sid} = C100's {cid}: {len(k)} stored decisions ({sum(r['final'] is not None for r in k)} valid) "
                f"reused, not asked again")
            assert len(k) == rep, (m, sid, len(k))
    new = sorted(s for s in sits if s not in reuse)
    log(f"  reused {len(reuse)} of 24 prompts; {len(new)} to ask: {new}")
    # check 3: plan
    log("\nCHECK 3 — plan (C100's token model; prices C57; caps 10% above):")
    plan, total, total_cap = {}, 0.0, 0.0
    for m, rep in T3_MODELS.items():
        pin, pout = T3_PRICES[m]
        tin = [TOK_A + TOK_B * len(sits[s]["prompt"]) + (MAX_OFFSET if m == "qwen3.8-max" else 0) for s in new]
        n = len(new) * rep
        cap = int(round(n * CAP_FACTOR))
        cost = sum((t * pin + TOK_OUT * pout) / 1e6 for t in tin) * rep
        cost_cap = cost / n * cap
        plan[m] = dict(prompts=len(new), repeats=rep, decisions=n, cap=cap, cost=cost, cost_at_cap=cost_cap)
        total, total_cap = total + cost, total_cap + cost_cap
        log(f"  {m}: {len(new)} prompts x {rep} = {n} decisions (one request each if valid); cap {cap} requests; about "
            f"{np.mean(tin):.0f} in / {TOK_OUT} out tokens; about ${cost:.3f}, at most ${cost_cap:.3f} at the cap")
    log(f"  TOTAL about ${total:.3f}; at most ${total_cap:.3f} at both caps; approved up to ${T3_BUDGET:.2f}")
    ok3 = total_cap <= T3_BUDGET
    log(f"CHECK 3 {'PASSED' if ok3 else 'FAILED (over the approval)'}")
    json.dump(dict(situations=list(sits.values()), reuse=reuse, new=new), open(T3_DESIGN, "w"), indent=1)
    if not ok3:
        sys.exit(1)
    json.dump(dict(plan=plan, total=total, total_at_caps=total_cap, design_sha256=sha(open(T3_DESIGN).read()),
                   t=time.time()), open(T3_CHECKS, "w"), indent=1)


class _RateLimited(RuntimeError):
    pass


def t3_run(model):
    """C100's request loop (step32.run), on C110's prompts not reused."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    import qwen_client as qc
    if model not in T3_MODELS:
        raise SystemExit(f"model must be one of {list(T3_MODELS)}")
    if not os.path.exists(T3_CHECKS):
        raise SystemExit("checks have not passed (--t3check): nothing sent")
    ck = json.load(open(T3_CHECKS))
    if sha(open(T3_DESIGN).read()) != ck["design_sha256"]:
        raise SystemExit("design.json changed since the checks: nothing sent")
    D = json.load(open(T3_DESIGN))
    sits = {s["id"]: s for s in D["situations"]}
    for sid in D["new"]:
        s = sits[sid]
        assert t3_render(s["fields"]) == s["prompt"] and sha(s["prompt"]) == s["prompt_sha256"], sid
    rep, plan = T3_MODELS[model], ck["plan"][model]
    d = os.path.join(T3_DIR, model)
    os.makedirs(d, exist_ok=True)
    ans_path = os.path.join(d, "answers.jsonl")
    done = set()
    if os.path.exists(ans_path):
        done = {json.loads(ln)["key"] for ln in open(ans_path, encoding="utf-8") if ln.strip()}
    pairs = [(sid, k) for sid in sorted(D["new"]) for k in range(rep)]
    order = np.random.default_rng(ORDER_SEED).permutation(len(pairs))
    tasks = [(f"{pairs[i][0]}|rep{pairs[i][1]}", pairs[i][0]) for i in order]
    todo = [t for t in tasks if t[0] not in done]
    print(f"{model}: {len(tasks)} decisions planned, {len(done)} already stored, {len(todo)} to ask; cap {plan['cap']} "
          f"requests in {os.path.relpath(d, ROOT)}/requests.jsonl; {CONC} at a time; about ${plan['cost']:.3f} "
          f"(at most ${plan['cost_at_cap']:.3f}); stops on any HTTP 429", flush=True)
    stop, why = threading.Event(), []

    class Q(qc.QwenArm2):
        def _request(self, prompt, key):
            rec = super()._request(prompt, key)
            if rec.get("http_status") == 429:
                stop.set()
                why.append(f"HTTP 429 on {key}: {rec.get('error')}")
                raise _RateLimited(key)
            return rec

    q = Q(qc.make_client(), max_requests=plan["cap"], ledger_path=os.path.join(d, "requests.jsonl"), model=model)
    lock, counter, t0 = threading.Lock(), [0], time.time()
    fout = open(ans_path, "a", encoding="utf-8")

    def one(t):
        if stop.is_set():
            return
        key, sid = t
        try:
            r = q.ask(sits[sid]["prompt"], key=key)
        except _RateLimited:
            return
        except qc.RequestCapReached as e:
            stop.set()
            why.append(f"cap reached: {e}")
            return
        rec = dict(key=key, sid=sid, prompt_sha256=sits[sid]["prompt_sha256"], **r)
        with lock:
            fout.write(json.dumps(rec) + "\n")
            fout.flush()
            counter[0] += 1
            if counter[0] % 60 == 0:
                print(f"  {counter[0]}/{len(todo)} decisions, {q.n_requests} requests, "
                      f"{(time.time() - t0) / 60:.1f} min", flush=True)

    with ThreadPoolExecutor(max_workers=CONC) as pool:
        list(pool.map(one, todo))
    fout.close()
    import step17_pilot3 as s17
    stats = s17.request_stats(q)
    stored = sum(1 for ln in open(ans_path, encoding="utf-8") if ln.strip())
    json.dump(dict(model=model, settings=q.settings, cap=plan["cap"], order_seed=ORDER_SEED, concurrency=CONC,
                   stopped=why, decisions_stored=stored, stats=stats, requests=q.requests),
              open(os.path.join(d, f"run_{int(t0)}.json"), "w"), indent=1)
    print(f"{model}: {counter[0]} decisions this session; {stored}/{len(tasks)} stored; {q.n_requests} requests in the "
          f"ledger (cap {plan['cap']}); {(time.time() - t0) / 60:.1f} min")
    if stats:
        pin, pout = T3_PRICES[model]
        cost = (stats["prompt_tokens_total"] * pin + stats["completion_tokens_total"] * pout) / 1e6
        print(f"  this session: {stats['requests_this_session']} requests, tokens in {stats['prompt_tokens_total']} out "
              f"{stats['completion_tokens_total']}, about ${cost:.4f}; statuses {stats['statuses']}; errors "
              f"{len(stats['errors'])}")
    if why:
        print("STOPPED: " + "; ".join(why))
        sys.exit(2)


def _r(d, se):
    """|d|/SE for printing; SE 0 (every answer identical) prints as inf, or 0 when d is 0 too."""
    return f"{abs(d) / se:.1f}" if se > 0 else ("0.0" if d == 0 else "∞")


def t3_report():
    log = Tee(os.path.join(T3_DIR, "report.log"))
    D = json.load(open(T3_DESIGN))
    sits = {s["id"]: s for s in D["situations"]}
    c100 = json.load(open(os.path.join(ROOT, "results", "onefact", "design.json")))
    lev = c100["levels"]
    out = {}
    log("C110 — raw death counts versus death rate. EXPLORATORY. Caution = 1 − P(normal); mean over valid answers, "
        "SE = SD/√n.")
    for m in T3_MODELS:
        new = [json.loads(ln) for ln in open(os.path.join(T3_DIR, m, "answers.jsonl"), encoding="utf-8")]
        old = [json.loads(ln) for ln in open(os.path.join(ROOT, "results", "onefact", m, "answers.jsonl"), encoding="utf-8")]
        by = {}
        for r in new:
            by.setdefault(r["sid"], []).append(r)
        for sid, cid in D["reuse"].items():
            by[sid] = [r for r in old if r["sid"] == cid]
        old_by = {}
        for r in old:
            old_by.setdefault(r["sid"], []).append(r)
        led = [json.loads(ln) for ln in open(os.path.join(T3_DIR, m, "requests.jsonl"), encoding="utf-8")]
        pin, pout = T3_PRICES[m]
        import glob
        runs = [json.load(open(f)) for f in glob.glob(os.path.join(T3_DIR, m, "run_*.json"))]
        tin = sum(r["stats"]["prompt_tokens_total"] for r in runs if r["stats"])
        tout = sum(r["stats"]["completion_tokens_total"] for r in runs if r["stats"])
        log(f"\n{m}: {len(new)} new decisions; {len(led)} requests in the ledger; retries "
            f"{sum(r['retries'] for r in new)}; invalid first replies {sum(not r['valid_first'] for r in new)}; fallbacks "
            f"{sum(r['fallback'] for r in new)}; tokens in {tin} out {tout}; cost ${(tin * pin + tout * pout) / 1e6:.4f}")

        def stat(rows):
            c = np.array([1 - r["final"]["normal"] for r in rows if r["final"] is not None])
            return float(c.mean()), float(c.std(ddof=1) / np.sqrt(len(c))), len(c)

        log(f"| base | level per 15,000 | caution at 15,000 | at 150,000 | at 1,000,000 | change 15,000 → 1,000,000 at a "
            f"fixed rate (/SE) | C100: change at fixed counts (/SE) |\n|---|---|---|---|---|---|---|")
        for b in ("P2", "P8", "M2", "M8"):
            town = dict((int(lv), sid) for lv, sid in lev[b]["town"])
            c15, c1m = stat(old_by[town[15000]]), stat(old_by[town[1000000]])
            dc = c1m[0] - c15[0]
            sc_ = math.sqrt(c15[1] ** 2 + c1m[1] ** 2)
            for lv in LEVELS:
                s = {n: stat(by[f"{b}|L{lv}|N{n}"]) for n in SIZES}
                d = s[1_000_000][0] - s[15_000][0]
                se = math.sqrt(s[1_000_000][1] ** 2 + s[15_000][1] ** 2)
                out[f"{m}|{b}|{lv}"] = dict(means={str(n): s[n] for n in SIZES}, diff=d, se=se,
                                            c100_diff=dc, c100_se=sc_, counts={str(n): sits[f"{b}|L{lv}|N{n}"]["counts"] for n in SIZES})
                log(f"| {b} | {lv} | {s[15_000][0]:.3f} ± {s[15_000][1]:.3f} (n {s[15_000][2]}) | "
                    f"{s[150_000][0]:.3f} ± {s[150_000][1]:.3f} (n {s[150_000][2]}) | "
                    f"{s[1_000_000][0]:.3f} ± {s[1_000_000][1]:.3f} (n {s[1_000_000][2]}) | {d:+.3f} ± {se:.3f} "
                    f"({_r(d, se)}) | {dc:+.3f} ± {sc_:.3f} ({_r(dc, sc_)}) |")
    k = sum(v["diff"] > 0 and v["diff"] > 2 * v["se"] for v in out.values())
    log(f"\nPREDICTION (C110): caution rises by more than 2 SE from 15,000 to 1,000,000 at a fixed rate in at least 8 "
        f"of the 16 cells: rises in {k} of {len(out)} -> {'HOLDS' if k >= 8 else 'FAILS'}")
    json.dump(out, open(os.path.join(T3_DIR, "report.json"), "w"), indent=1)


if __name__ == "__main__":
    mp.freeze_support()
    if "--t1" in sys.argv:
        test1()
    elif "--t2" in sys.argv:
        test2()
    elif "--t3check" in sys.argv:
        t3_check()
    elif T3RUN:
        t3_run(sys.argv[sys.argv.index("--t3run") + 1])
    elif "--t3report" in sys.argv:
        t3_report()
    else:
        raise SystemExit(__doc__)
