"""
C88 Step 3: request estimate for arm 2's S3 runs (seeds 0-2), made exactly as C75 made S2's. No network.

The cost-check stand-in of C75 (first built 4 Dec 2026 as scratch code, recovered unchanged here so it is
kept in the repo): arm 2's own decision code (step18_arm2_run.Arm2LLM: frozen v2 prompt, m = 3 answers
per distinct prompt, per-agent draws), but every answer Qwen would be asked for is instead resampled from
the real answers of arm-2 S1 seed 0 (results/arm2/S1_N15000_seed0/answers.jsonl, replayed to recover each
question's shown inputs). Matching: exact on current action and age band; among those, the k = 20 nearest
seed-0 questions on the other shown inputs (day, deaths this week, deaths the week before, cumulative
deaths, % normal, occupation, efficacy; deaths log1p; all z-scored; equal weights), one of their answers
drawn at random. 10 repeats per (scenario, seed), random stream default_rng([scenario number, seed,
repeat, 70]). Only the number of requests is used.

Checks before anything is scaled (all must hold, else the script stops):
  * the seed-0 replay matches C69 (1,358,427 decisions, 768,282 answers, last asking day 466) and gives
    395,757 distinct questions, as on 4 Dec;
  * the S1 stand-in means for seeds 0-2 and S3 seed 0 reproduce the values recorded then (mean, SD and
    range: S1 549,894 / 626,355 / 612,302; S3 seed 0 510,256).
Estimate (C75's rule): S3 stand-in mean x the pooled S1 real / stand-in ratio (2,147,800 / sum of the
three S1 stand-in means, 1.201). Cost at S1's measured cost per request, time at S1's request rate (C72).
Cap per run (Max, 16 Dec 2026): max(1,500,000, 2 x the seed's estimate).

Prints request counts only: no infection, caution or death figure of any S3 world is printed or stored.
Outputs results/arm2/estimate_S3/ (sdb.npz, the answer pool; standin_counts.json; estimate.log).

Usage:  py -3.14 experiments/step27_s3_estimate.py
"""
import hashlib
import json
import multiprocessing as mp
import os
import socket
import sys
import time
import warnings

import numpy as np


def _no_network(*a, **k):
    raise RuntimeError("NETWORK BLOCKED (C88 estimate makes no request)")


socket.socket.connect = _no_network
socket.socket.connect_ex = _no_network
socket.create_connection = _no_network
socket.getaddrinfo = _no_network

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
import qwen_client as qc  # noqa: E402


def _no_client(*a, **k):
    raise RuntimeError("QWEN CLIENT CREATION BLOCKED")


qc.make_client = _no_client
import render_v2 as r2  # noqa: E402
import step18_arm2_run as s18  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

warnings.filterwarnings("ignore")
OUT = os.path.join(ROOT, "results", "arm2", "estimate_S3")
SEED0 = os.path.join(ROOT, "results", "arm2", "S1_N15000_seed0")
SCEN = {"S1": dict(R0=3.0, T_H=14.0), "S3": dict(R0=3.0, T_H=28.0)}
K, REPEATS = 20, 10
ACT = {"normal": 0, "precautions": 1, "stay_home": 2}
# recorded 4 Dec (S1 seed 0, S3 seed 0) and 7 Dec (S1 seeds 1-2) 2026: mean, SD (ddof 1), min, max of 10 repeats
RECORDED = {("S1", 0): (549_894, 76_034, 451_807, 704_922), ("S1", 1): (626_355, 137_555, 454_442, 930_396),
            ("S1", 2): (612_302, 95_430, 523_712, 839_745), ("S3", 0): (510_256, 26_570, 464_068, 554_521)}
REAL_S1 = {0: 768_295, 1: 584_389, 2: 795_116}                       # C69, C71, C72 (ledger requests)
S1_TOKENS = (677_946_868, 28_798_725)                                # C72 input / output tokens
S1_WALL_S = 227_471                                                  # C72
PRICE = (0.15, 0.47)                                                 # US$ per M tokens, C57 (International)
CAP_FLOOR = 1_500_000


def h64(sha_hex):
    return int(sha_hex[:16], 16)


def feats(p):
    """The numbers the v2 prompt shows (rendered values)."""
    return (p.day, r2.half_up(min(7, p.day) * p.deaths_7day_mean),
            r2.half_up(min(7, max(p.day - 7, 0)) * p.deaths_7day_mean_7d_ago),
            r2.half_up(p.deaths_cumulative), r2.half_up(100 * p.social_norm), r2.half_up(10 * p.occupation_flex),
            r2.half_up(10 * p.response_efficacy), p.age_band, ACT[p.current_action])


class Recorder(s18.Arm2LLM):
    """Arm2LLM unchanged; also remembers today's prompt -> perception."""

    def prompts_for(self, day, agents, view):
        self.today = {}
        real = r2.render

        def spy(p):
            t = real(p)
            self.today[t] = p
            return t
        r2.render = spy
        try:
            return super().prompts_for(day, agents, view)
        finally:
            r2.render = real


class NoModel:
    def __init__(self, *a, **k):
        self.n_requests, self.requests = 0, []

    def ask(self, *a, **k):
        raise RuntimeError("no model in this script")


def build_pool():
    """Replay arm-2 S1 seed 0 from answers.jsonl alone; store each distinct question's shown inputs and answers."""
    from population import build_population
    from shared_world import run_shared_world
    A = {}
    for x in open(os.path.join(SEED0, "answers.jsonl"), encoding="utf-8"):
        r = json.loads(x)
        _, _, _, h, a = r["key"].split("|")
        f = r["final"]
        A[(h64(h) << 2) | int(a)] = (f["stay_home"], f["precautions"], f["normal"])

    class Store:
        d, duplicates = {}, 0

        def __contains__(self, k):
            _, _, _, h, a = k.split("|")
            return ((h64(h) << 2) | int(a)) in A

        def __getitem__(self, k):
            _, _, _, h, a = k.split("|")
            v = A[(h64(h) << 2) | int(a)]
            return dict(final=dict(stay_home=v[0], precautions=v[1], normal=v[2]))
    F, ANS, NA = [], [], []

    class Rec(Recorder):
        def decide(self, day, agents, view, rng):
            out = super().decide(day, agents, view, rng)
            for t, p in self.today.items():
                h = h64(hashlib.sha256(t.encode()).hexdigest()) << 2
                v = [A[h | j] for j in range(3) if (h | j) in A]
                F.append(feats(p))
                NA.append(len(v))
                ANS.append([c for y in v for c in y[:2]] + [np.nan] * (6 - 2 * len(v)))
            return out
    pop = build_population(N=15000, seed=0)
    d = Rec(NoModel(), Store(), pop, "S1|15000|0", log=lambda *a: None)
    run_shared_world(N=15000, seed=0, decision=d, days=600, f_D=pop.vulnerability, window=7, detection_rate=0.7,
                     redecide_prob=0.3, stop_deciding_when_no_infection=True, **SCEN["S1"])
    ds = np.array(d.days)
    ok = dict(answers=len(A) == 768_282, decisions=int(ds[:, 1].sum()) == 1_358_427,
              answers_used=int(ds[:, 3].sum()) == 768_282 == sum(NA), last_day=int(ds[-1, 0]) == 466,
              questions=len(F) == 395_757)
    np.savez(os.path.join(OUT, "sdb.npz"), F=np.array(F, np.int32), ans=np.array(ANS, np.float32),
             na=np.array(NA, np.int8))
    return ok


def tr(F):
    X = F[:, :7].astype(float).copy()
    X[:, 1:4] = np.log1p(X[:, 1:4])
    return X


class Matcher:
    """Exact on current action and age band; k nearest seed-0 questions on the other shown inputs (equal weights)."""

    def __init__(self, F, ans, na, k):
        self.k, X = k, tr(F)
        self.mu, self.sd = X.mean(0), X.std(0)
        Z = (X - self.mu) / self.sd
        cell = F[:, 8] * 10 + F[:, 7]
        self.ans, self.na, self.idx, self.tree = ans.reshape(-1, 3, 2), na, {}, {}
        for c in np.unique(cell):
            i = np.flatnonzero(cell == c)
            self.idx[c] = i
            self.tree[c] = cKDTree(Z[i])

    def near(self, F):
        Z = (tr(F) - self.mu) / self.sd
        cell = F[:, 8] * 10 + F[:, 7]
        out = np.empty((len(F), self.k), np.int64)
        for c in np.unique(cell):
            m = np.flatnonzero(cell == c)
            kk = min(self.k, len(self.idx[c]))
            _, j = self.tree[c].query(Z[m], k=kk)
            j = j.reshape(len(m), kk)
            out[m] = self.idx[c][j[:, np.arange(self.k) % kk]]
        return out


G = {}


def _init():
    z = np.load(os.path.join(OUT, "sdb.npz"))
    G["M"] = Matcher(z["F"], z["ans"], z["na"], K)


class StandIn(Recorder):
    def setup(self, rng):
        self.r = rng
        return self

    def fetch(self, missing):
        self.store.d = {}
        M = G["M"]
        q = list(dict.fromkeys(p for _, p in missing))
        pos = {p: i for i, p in enumerate(q)}
        X = np.array([feats(self.today[p]) for p in q], np.int32)
        nb = M.near(X)
        rows = np.array([pos[p] for _, p in missing])
        src = nb[rows, self.r.integers(0, K, len(rows))]
        v = M.ans[src, self.r.integers(0, M.na[src])].astype(float)
        for (k, _), (a, b) in zip(missing, v):
            self.store.d[k] = dict(final=dict(stay_home=a, precautions=b, normal=1 - a - b))


class Mem:
    def __init__(self):
        self.d, self.duplicates = {}, 0

    def __contains__(self, k):
        return k in self.d

    def __getitem__(self, k):
        return self.d[k]


def one(task):
    sc, seed, rep = task
    from population import build_population
    from shared_world import run_shared_world
    if "pop" not in G:
        G["pop"] = build_population(N=15000, seed=0)
    d = StandIn(NoModel(), Mem(), G["pop"], f"{sc}|15000|{seed}", log=lambda *a: None).setup(
        np.random.default_rng([int(sc[1]), seed, rep, 70]))
    t0 = time.time()
    run_shared_world(N=15000, seed=seed, decision=d, days=600, f_D=G["pop"].vulnerability, window=7,
                     detection_rate=0.7, redecide_prob=0.3, stop_deciding_when_no_infection=True, **SCEN[sc])
    return task, int(np.array(d.days)[:, 3].sum()), time.time() - t0          # requests (answers needed) only


def stats(x):
    x = np.asarray(x, float)
    return (int(round(x.mean())), int(round(x.std(ddof=1))), int(x.min()), int(x.max()))


def main():
    os.makedirs(OUT, exist_ok=True)
    logf = open(os.path.join(OUT, "estimate.log"), "w", encoding="utf-8")

    def log(s=""):
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()
    log("C88 Step 3 - arm-2 S3 request estimate (C75's method). No network; request counts only.")
    t0 = time.time()
    ok = build_pool()
    log(f"CHECK seed-0 replay matches C69 and the 4 Dec pool: {ok} ({time.time() - t0:.0f} s)")
    if not all(ok.values()):
        sys.exit("STOP: the answer pool does not match")
    tasks = [(sc, s, r) for sc in ("S1", "S3") for s in range(3) for r in range(REPEATS)]
    calls = {}
    t0 = time.time()
    with mp.Pool(6, initializer=_init) as pool:
        for (sc, s, r), n, dt in pool.imap_unordered(one, tasks):
            calls.setdefault(f"{sc}|{s}", {})[r] = n
    json.dump({k: [v[r] for r in range(REPEATS)] for k, v in sorted(calls.items())},
              open(os.path.join(OUT, "standin_counts.json"), "w"), indent=1)
    log(f"{len(tasks)} stand-in runs in {(time.time() - t0) / 60:.1f} min")
    st = {k: stats([v[r] for r in range(REPEATS)]) for k, v in calls.items()}
    rep = {f"{sc}|{s}": st[f"{sc}|{s}"] == RECORDED[(sc, s)] for sc, s in RECORDED}
    for (sc, s), want in RECORDED.items():
        log(f"CHECK {sc} seed {s} stand-in mean/SD/min/max {st[f'{sc}|{s}']} == recorded {want}: {rep[f'{sc}|{s}']}")
    if not all(rep.values()):
        sys.exit("STOP: the recovered stand-in does not reproduce the recorded counts")
    m1 = {s: np.mean([calls[f"S1|{s}"][r] for r in range(REPEATS)]) for s in range(3)}
    pooled = sum(REAL_S1.values()) / sum(m1.values())
    for s in range(3):
        log(f"  S1 seed {s}: real {REAL_S1[s]:,} / stand-in mean {m1[s]:,.0f} = {REAL_S1[s] / m1[s]:.3f}")
    log(f"  pooled S1 real / stand-in: {pooled:.4f}")
    cpr = (S1_TOKENS[0] * PRICE[0] + S1_TOKENS[1] * PRICE[1]) / 1e6 / sum(REAL_S1.values())
    rps = sum(REAL_S1.values()) / S1_WALL_S
    log(f"  S1 measured: ${cpr:.8f} per request ($0.15 / $0.47 per M); {rps:.2f} requests per second")
    big = max(REAL_S1[s] / m1[s] for s in range(3))
    tot_est = tot_cap = 0
    est = {}
    for s in range(3):
        x = np.array([calls[f"S3|{s}"][r] for r in range(REPEATS)], float)
        e = int(round(x.mean() * pooled))
        cap = max(CAP_FLOOR, 2 * e)
        est[s] = dict(standin=stats(x), estimate=e, cap=cap, over_cap_scaled_max_ratio=int((x * big > cap).sum()))
        tot_est += e
        tot_cap += cap
        log(f"S3 seed {s}: stand-in mean {stats(x)[0]:,} (SD {stats(x)[1]:,}; {stats(x)[2]:,}-{stats(x)[3]:,}; n {REPEATS}) "
            f"| estimate x{pooled:.3f} = {e:,} requests, ${e * cpr:.2f}, {e / rps / 3600:.1f} h | cap max(1,500,000, 2 x "
            f"{e:,}) = {cap:,} (${cap * cpr:.2f}, {cap / rps / 3600:.1f} h at the cap) | repeats over the cap when "
            f"scaled by the largest S1 ratio {big:.3f}: {est[s]['over_cap_scaled_max_ratio']}/{REPEATS}")
    log(f"S3 total: estimate {tot_est:,} requests, ${tot_est * cpr:.2f}, {tot_est / rps / 3600:.1f} h | all three at "
        f"their caps {tot_cap:,} requests, ${tot_cap * cpr:.2f}, {tot_cap / rps / 3600:.1f} h")
    json.dump(dict(pooled=pooled, cost_per_request=cpr, rps=rps, largest_s1_ratio=big, s3=est,
                   standin_stats={k: v for k, v in st.items()}),
              open(os.path.join(OUT, "estimate.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
