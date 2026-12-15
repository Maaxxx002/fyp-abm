"""
Step 22 (register C74): EXPLORATORY, NOT PRE-REGISTERED no-reaction test for arm 2, S1. NO API CALLS.

How much of arm 2's S1 effect comes from always-on caution rather than from reacting to deaths? Two
stand-ins that cannot respond to deaths, built only from arm 2's stored answers given on days when the
7-day death signal was 0 (seeds 0-2):
  (a) constant mix   every asked agent draws from the pool's single mean stay-home / precautions /
                     normal split (one uniform from the decision stream, as arm 3, A52)
  (b) matched        arm 2's own decision code (Arm2LLM.decide: frozen v2 prompt, m = 3 answers per
                     distinct prompt, answer index and action drawn as arm 2); each answer is a stored
                     zero-signal answer drawn uniformly from the pool's answers with the same current
                     action and age band (own random stream, seed (run seed, 74))
Run in S1, N = 15,000, seeds 0-9, exactly as arm 2 / arm 3; scored with C66/C73's code.

  --pool   replay arm 2's seeds 0-2 from their stored answers (0 requests; must reproduce outputs.npz bit
           for bit), record every stored answer's day, signal, current action and age band; build the pool
  --sim    the 20 stand-in runs (+ wave counts)
  --score  measures, paired comparisons with arm 2 (seeds 0-2), shares, the days-0-13 E24 check

Usage:  py -3.14 experiments/step22_noreaction.py --pool | --sim | --score
        py -3.14 experiments/step22_noreaction.py --sim --scenario S2
        py -3.14 experiments/step22_noreaction.py --sim --scenario S3

--scenario S2 (C76 point 2, plumbing only): stand-in (b), the one C76 names, run in S2 (R0 2, T_H 14) on
seeds 0-9 with the same code, the same pool (arm 2's S1 zero-signal answers) and the same own random
stream (seed, 74); written to runs_S2.npz / runs_info_S2.json. With no --scenario everything is S1, as
before. --scenario S3 (C89 Parts A and C, plumbing only): the same, in S3 (R0 3, T_H 28); runs_S3.npz /
runs_info_S3.json. --pool and --score are S1 only.
"""
import hashlib
import json
import multiprocessing as mp
import os
import sys
import time
import warnings
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import step12_n15k_checks as s12  # noqa: E402
import step18_arm2_run as s18  # noqa: E402
import step19_arm3_qwen as s19  # noqa: E402
import step21_arm2_s1 as s21  # noqa: E402
from shared_world import DecisionFunction, NORMAL, PRECAUTIONS, STAY_HOME  # noqa: E402

OUT = os.path.join(ROOT, "results", "arm2", "noreaction")
POOL = os.path.join(OUT, "pool.npz")
RUNS = os.path.join(OUT, "runs.npz")
RUN_FILES = {"S1": (RUNS, os.path.join(OUT, "runs_info.json")),
             "S2": (os.path.join(OUT, "runs_S2.npz"), os.path.join(OUT, "runs_info_S2.json")),
             "S3": (os.path.join(OUT, "runs_S3.npz"), os.path.join(OUT, "runs_info_S3.json"))}   # C89, plumbing only
SIM_KINDS = {"S1": ("na", "nb"), "S2": ("nb",), "S3": ("nb",)}   # C76 names stand-in (b) only for S2; C89 for S3
SEEDS2, SEEDS10 = s21.SEEDS2, s21.SEEDS10
KINDS = {"na": "stand-in (a) constant mix", "nb": "stand-in (b) matched resampling"}
STREAM = 74
SKIP_DAYS = 14                       # start-up check: days 0-13 left out
_G = {}


# ------------------------------------------------------------------ pool

class _NoModel:
    """No model: any answer missing from the store is an error (0 requests)."""
    n_requests, requests = 0, []

    def ask(self, *a, **k):
        raise RuntimeError("answer not in store")


class _ReadOnlyStore:
    """The run's answers.jsonl, read only (s18.AnswerStore may rewrite a torn file; this never writes)."""

    def __init__(self, path):
        self.d, self.duplicates = {}, 0
        with open(path, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                self.d.setdefault(r["key"], r["final"])

    def __contains__(self, key):
        return key in self.d

    def __getitem__(self, key):
        return {"final": self.d[key]}


class _PoolRecorder(s18.Arm2LLM):
    """Arm2LLM unchanged; after each day, records every stored answer used that day."""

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
        sig, cum = float(view["awareness_signal"]), float(view["reported_deaths"].sum())
        for h, j in first.items():
            i = agents[j]
            for a in range(min(self.m, size[h])):
                f = self.store[f"{self.run_key}|{h}|{a}"]["final"]
                self.rows.append((day, sig == 0.0, cum > 0, int(act[i]), int(band[i]),
                                  np.nan if f is None else f["stay_home"], np.nan if f is None else f["precautions"],
                                  np.nan if f is None else f["normal"]))
        return out


def _replay(seed):
    from population import build_population
    from shared_world import run_shared_world
    s18.check_template()
    d = s21.run_dir(seed)
    store = _ReadOnlyStore(os.path.join(d, "answers.jsonl"))
    pop = build_population(N=s19.N, seed=0)
    dec = _PoolRecorder(_NoModel(), store, pop, f"{s21.SC}|{s19.N}|{seed}", log=lambda *a: None)
    dec.rows = []
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=s18.DAYS, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=s18.P_REDECIDE, stop_deciding_when_no_infection=True,
                         **s18.SCEN)
    z = np.load(os.path.join(d, "outputs.npz"))
    mine = {k: np.asarray(v) for k, v in o.items() if k != "N"}
    mine["day_stats"] = np.array(dec.days, np.int64).reshape(-1, 5)
    same = set(z.files) == set(mine) and all(z[k].dtype == mine[k].dtype and z[k].shape == mine[k].shape
                                             and z[k].tobytes() == mine[k].tobytes() for k in z.files)
    return seed, same, len(store.d), np.array(dec.rows, float)


def pool():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    with mp.Pool(3) as p:
        res = p.map(_replay, SEEDS2)
    cols, out = ("day", "zero", "cum_pos", "action", "band", "stay", "prec", "normal"), {}
    for seed, same, n_store, rows in res:
        assert same, f"seed {seed}: replay differs from outputs.npz"
        assert len(rows) == n_store, (seed, len(rows), n_store)
        print(f"seed {seed}: replay from stored answers bit-identical to outputs.npz: {same}; stored answers "
              f"{n_store:,}, every one used once: {len(rows) == n_store}; on zero-signal days {int(rows[:, 1].sum()):,}")
        for j, c in enumerate(cols):
            out[f"{seed}#{c}"] = rows[:, j]
    np.savez_compressed(POOL, **out)
    print(f"written {os.path.relpath(POOL, ROOT)} ({time.time() - t0:.0f}s)")


def load_pool():
    z = np.load(POOL)
    P = {c: np.concatenate([z[f"{s}#{c}"] for s in SEEDS2]) for c in
         ("day", "zero", "cum_pos", "action", "band", "stay", "prec", "normal")}
    P["seed"] = np.concatenate([np.full(len(z[f"{s}#day"]), s) for s in SEEDS2])
    m = P["zero"] == 1
    return {k: v[m] for k, v in P.items()}, P


# ------------------------------------------------------------------ stand-ins

class ConstantMix(DecisionFunction):
    """(a): one fixed stay-home / precautions / normal split for every asked agent."""
    mode = "discrete"
    redecides = True

    def __init__(self, a, b):
        self.a, self.ab = a, a + b

    def decide(self, day, agents, view, rng):
        u = rng.random(len(agents))
        return np.where(u < self.a, STAY_HOME, np.where(u < self.ab, PRECAUTIONS, NORMAL)).astype(np.int8)


class _MemStore:
    def __init__(self):
        self.d, self.duplicates = {}, 0

    def __contains__(self, k):
        return k in self.d

    def __getitem__(self, k):
        return self.d[k]


class Matched(s18.Arm2LLM):
    """(b): arm 2's decision code; each missing answer is a zero-signal answer from the same (current
    action, age band) cell, drawn uniformly with the stand-in's own random stream."""

    def setup(self, cells, rng):
        self.cells, self.r, self.fallback_cells, self.drawn = cells, rng, 0, 0
        return self

    def prompts_for(self, day, agents, view):
        prompts = super().prompts_for(day, agents, view)
        act, band = view["action"], self.pop.age_band
        self._cell = {}
        for p, i in zip(prompts, agents):
            self._cell.setdefault(p, (int(act[i]), int(band[i])))
        return prompts

    def fetch(self, missing):
        for key, prompt in missing:
            c = self._cell[prompt]
            v = self.cells.get(c)
            if v is None:                                       # empty cell: same action, all bands
                v = self.cells[("any", c[0])]
                self.fallback_cells += 1
            a, b, n = v[self.r.integers(len(v))]
            self.store.d[key] = {"final": {"stay_home": float(a), "precautions": float(b), "normal": float(n)}}
            self.drawn += 1


def _init():
    zp, _ = load_pool()
    A = np.column_stack([zp["stay"], zp["prec"], zp["normal"]])
    cells = {}
    for act in (NORMAL, PRECAUTIONS, STAY_HOME):
        m = zp["action"] == act
        if m.any():
            cells[("any", act)] = A[m]
        for b in range(10):
            mm = m & (zp["band"] == b)
            if mm.any():
                cells[(act, b)] = A[mm]
    _G.update(cells=cells, mix=A.mean(0))


def _run(task):
    from population import build_population
    from shared_world import run_shared_world
    from step5_arm3_runs import waves
    kind, seed, sc = task
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop, t0 = _G["pop"], time.time()
    if kind == "na":
        dec = ConstantMix(_G["mix"][0], _G["mix"][1])
    else:
        dec = Matched(_NoModel(), _MemStore(), pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
        dec.setup(_G["cells"], np.random.default_rng([seed, STREAM]))
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=600, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=0.3, stop_deciding_when_no_infection=True,
                         **s19.SCEN[sc])
    rec = s19.make_record(o, kind)
    rec["m1"] = np.array(waves(rec["incidence"]))
    info = dict(fallback_cells=getattr(dec, "fallback_cells", 0), drawn=getattr(dec, "drawn", 0),
                decisions=int(np.array(dec.days)[:, 1].sum()) if kind == "nb" else None)
    return task, rec, info, time.time() - t0


def simulate(scenario="S1"):
    runs_path, info_path = RUN_FILES[scenario]
    zp, P = load_pool()
    mix = np.column_stack([zp["stay"], zp["prec"], zp["normal"]]).mean(0)
    print(f"pool: {len(zp['day']):,} zero-signal answers of {len(P['day']):,} stored (seeds 0-2: "
          + ", ".join(f"{int((zp['seed'] == s).sum()):,}" for s in SEEDS2) + f"); fallback (None) answers "
          f"{int(np.isnan(zp['stay']).sum())}; (a) mix stay home {mix[0]:.4f}, precautions {mix[1]:.4f}, normal "
          f"{mix[2]:.4f} (sum {mix.sum():.6f})")
    print(f"scenario {scenario} ({s19.SCEN[scenario]}); stand-ins {SIM_KINDS[scenario]}; seeds 0-9")
    tasks = [(k, s, scenario) for k in SIM_KINDS[scenario] for s in SEEDS10]
    arr, info, t0 = {}, {}, time.time()
    with mp.Pool(4, initializer=_init) as p:
        for (k, s, _), rec, inf, dt in p.imap_unordered(_run, tasks):
            for f, v in rec.items():
                arr[f"{k}|{s}#{f}"] = v
            info[f"{k}|{s}"] = dict(inf, seconds=dt)
            print(f"  {k} seed {s}: {dt:.0f}s {inf}", flush=True)
    np.savez_compressed(runs_path, **arr)
    json.dump(info, open(info_path, "w"), indent=1)
    print(f"{len(tasks)} runs {(time.time() - t0) / 60:.1f} min; written {os.path.relpath(runs_path, ROOT)}")


# ------------------------------------------------------------------ scoring

def score():
    from scipy import stats
    from step5_arm3_runs import death_resp
    t2 = stats.t.ppf(0.975, 2)
    zp, P = load_pool()
    get21, r = s21.make_get(), dict(np.load(RUNS))

    def get(kind, f, seeds):
        if kind in KINDS:
            return np.array([r[f"{kind}|{s}#{f}"] for s in seeds])
        return get21(kind, f, seeds)

    name = {**s21.NAME, **KINDS}
    out = {}
    # ---- pool make-up
    A = np.column_stack([zp["stay"], zp["prec"], zp["normal"]])
    print("C74 — EXPLORATORY, NOT PRE-REGISTERED. No-reaction stand-ins for arm 2, S1, N = 15,000.")
    print(f"pool: {len(A):,} stored answers asked on zero-signal days, of {len(P['day']):,} stored (seeds 0-2: "
          + ", ".join(f"{int((zp['seed'] == s).sum()):,} of {int((P['seed'] == s).sum()):,}" for s in SEEDS2) + ")")
    print(f"  cumulative reported deaths 0 (before the first reported death): {int((zp['cum_pos'] == 0).sum()):,} "
          f"({100 * np.mean(zp['cum_pos'] == 0):.1f}%); cumulative > 0: {int((zp['cum_pos'] == 1).sum()):,} "
          f"({100 * np.mean(zp['cum_pos'] == 1):.1f}%)")
    print(f"  (a) mix: stay home {A[:, 0].mean():.4f}, precautions {A[:, 1].mean():.4f}, normal {A[:, 2].mean():.4f}; "
          f"caution share {A[:, :2].sum(1).mean():.4f}")
    lab = {NORMAL: "normal", PRECAUTIONS: "precautions", STAY_HOME: "stay home"}
    for act in (NORMAL, PRECAUTIONS, STAY_HOME):
        m = zp["action"] == act
        cnt = [int((m & (zp["band"] == b)).sum()) for b in range(10)]
        print(f"  current {lab[act]}: {int(m.sum()):,} answers; per age band {cnt} (smallest {min(cnt):,}); mean "
              f"stay home {A[m, 0].mean():.3f}, precautions {A[m, 1].mean():.3f}, normal {A[m, 2].mean():.3f}")
    info = json.load(open(os.path.join(OUT, "runs_info.json")))
    print(f"  (b) empty cells used (fallback to the same action, all bands): "
          f"{sum(v['fallback_cells'] for k, v in info.items() if k.startswith('nb'))}; answers drawn per run "
          f"{min(v['drawn'] for k, v in info.items() if k.startswith('nb')):,}-"
          f"{max(v['drawn'] for k, v in info.items() if k.startswith('nb')):,}")
    out["pool"] = dict(n=int(len(A)), mix=A.mean(0).tolist())

    # ---- measures (C66 row)
    print("\nMEASURES (C66/C73 code). Denominators: n in brackets; arm 2 seeds 0-2 only.")
    print(s21.HEAD)
    rows = {}
    for kind, sets in (("arm2", [SEEDS2]), ("arm1", [SEEDS2, SEEDS10]), ("na", [SEEDS2, SEEDS10]),
                       ("nb", [SEEDS2, SEEDS10])):
        for seeds in sets:
            with warnings.catch_warnings(), np.errstate(all="ignore"):
                warnings.simplefilter("ignore")
                row = s19.score_row(lambda f: get(kind, f, seeds), lambda f: get("ctrl", f, seeds), kind)
            rows[f"{kind}|{len(seeds)}"] = row
            print(s21.fmt_row(f"{name[kind]} ({seeds[0]}-{seeds[-1]})", row, len(seeds)))
    out["rows"] = rows

    # ---- per-run measures, paired comparisons with arm 2 (seeds 0-2)
    pr = {(k, len(sd)): s21.per_run_measures(get, k, sd) for k in ("arm2", "arm1", "na", "nb")
          for sd in ([SEEDS2] if k == "arm2" else [SEEDS2, SEEDS10])}
    print("\nper-run mean +/- SE (n):")
    for m in s21.MEAS:
        print(f"  {m}: " + "; ".join(f"{name[k]} seeds 0-{n - 1} {s21.fms(pr[(k, n)][m])}" for k, n in pr))
    print(f"\nPAIRED, seeds 0-2: stand-in minus arm 2; SE = SD / sqrt(3); thresholds 2 SE and t(0.975, 2) = {t2:.4f} SE")
    pc = {}
    for k in ("na", "nb"):
        for m in s21.MEAS:
            d = pr[(k, 3)][m] - pr[("arm2", 3)][m]
            mu, se, n = s21.ms(d)
            t = abs(mu) / se if se > 0 else np.nan
            pc[f"{k}|{m}"] = dict(mean=mu, se=se, n=n, t=t)
            print(f"  {name[k]} - arm 2 | {m} | {mu:+.4f} | SE {se:.4f} | n {n} | {t:.2f} SE | > 2 SE "
                  f"{'YES' if t > 2 else 'no'} | > 4.30 SE {'YES' if t > t2 else 'no'}")
    out["paired"] = pc

    # ---- shares and "high on E24"
    print("\nSHARE OF ARM 2'S EFFECT REPRODUCED (arm 2 seeds 0-2; peak reduction: ratio of mean per-run values; "
          "stretch: ratio of (mean per-run stretch - 1)):")
    sh = {}
    a_pr, a_st = pr[("arm2", 3)]["peak_red"].mean(), pr[("arm2", 3)]["stretch"].mean()
    for k in ("na", "nb"):
        for n in (3, 10):
            s_pr = pr[(k, n)]["peak_red"].mean() / a_pr
            s_st = (pr[(k, n)]["stretch"].mean() - 1) / (a_st - 1)
            sh[f"{k}|{n}"] = dict(peak_red=s_pr, stretch=s_st)
            print(f"  {name[k]}, seeds 0-{n - 1}{' (information)' if n == 10 else ''}: peak reduction "
                  f"{100 * s_pr:.1f}% ({100 * pr[(k, n)]['peak_red'].mean():.1f}% vs arm 2 {100 * a_pr:.1f}%); stretch "
                  f"{100 * s_st:.1f}% (x{pr[(k, n)]['stretch'].mean():.2f} vs arm 2 x{a_st:.2f})")
    for k in ("na", "nb"):
        for n in (3, 10):
            e = rows[f"{k}|{n}"]["e26"]
            print(f"  E24 DR {name[k]} seeds 0-{n - 1}: {e['dr0_mean']:+.3f} (defined {e['dr0_defined']}/{n}) -> "
                  f"{'HIGH (>= 0.3)' if e['dr0_mean'] is not None and e['dr0_mean'] >= 0.3 else 'not high (< 0.3)'}"
                  f"; arm 2 {rows['arm2|3']['e26']['dr0_mean']:+.3f}")
    out["shares"] = sh

    # ---- start-up check
    print(f"\nSTART-UP CHECK (exploratory): E24 DR with days 0-{SKIP_DAYS - 1} left out (caution set undefined there; "
          f"same function and day set otherwise); mean +/- SE (n defined)")
    sc = {}
    for kind, sets in (("arm2", [SEEDS2]), ("arm1", [SEEDS2, SEEDS10]), ("na", [SEEDS2, SEEDS10]),
                       ("nb", [SEEDS2, SEEDS10])):
        for seeds in sets:
            cau = get(kind, "caution", seeds).copy()
            act = get(kind, "exposed", seeds) + get(kind, "prevalence", seeds)
            sig = s12.sig28(get(kind, "deaths", seeds))
            full = death_resp(sig, cau, act)
            cau[:, :SKIP_DAYS] = np.nan
            late = death_resp(sig, cau, act)
            sc[f"{kind}|{len(seeds)}"] = dict(full=full.tolist(), late=late.tolist())
            print(f"  {name[kind]} seeds {seeds[0]}-{seeds[-1]}: all days {s21.fms(full, '+.3f')} | from day {SKIP_DAYS} "
                  f"{s21.fms(late, '+.3f')} | change {s21.fms(late - full, '+.3f')}"
                  + (f" | per seed {', '.join(f'{x:+.3f}->{y:+.3f}' for x, y in zip(full, late))}" if len(seeds) == 3 else ""))
    out["startup"] = sc
    json.dump(out, open(os.path.join(OUT, "scores.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print(f"\nwritten {os.path.relpath(os.path.join(OUT, 'scores.json'), ROOT)}")


if __name__ == "__main__":
    mp.freeze_support()
    sc = sys.argv[sys.argv.index("--scenario") + 1] if "--scenario" in sys.argv else "S1"
    if sc not in RUN_FILES:
        raise SystemExit(f"--scenario must be one of {sorted(RUN_FILES)}")
    if sc != "S1" and ("--pool" in sys.argv or "--score" in sys.argv):
        raise SystemExit("--pool and --score are S1 only")
    for flag, fn in (("--pool", pool), ("--sim", lambda: simulate(sc)), ("--score", score)):
        if flag in sys.argv:
            fn()
