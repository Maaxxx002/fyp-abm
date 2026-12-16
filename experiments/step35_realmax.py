"""
Batch 4, Part C (register C104): qwen3.8-max vs qwen3.8-flash on real arm-2 situations (A86 item 3). EXPLORATORY.

  --check            FREE (no request can be sent: the OpenAI SDK is blocked): replays arm 2's S1 and S2 runs (seeds
                     0-2; 0 requests; bit-for-bit check), counts every distinct prompt's occurrences, stratifies, samples
                     1,000 prompts, checks each sampled prompt's SHA-256 against its run's stored answer keys, prints
                     the allocation and the plan; writes checks_passed.json only if all pass
  --run MODEL        SPENDS CREDITS (only after --check passed): 3 fresh answers per sampled prompt; 2 requests at a
                     time; stops on any HTTP 429; resumable
  --report           FREE: weighted max - flash, overall, by stratum, by age band, by past-week deaths shown

Never opens results/arm2/S3_N15000_seed*. Usage:  py -3.14 experiments/step35_realmax.py --check | --run MODEL | --report
"""
import hashlib
import json
import math
import multiprocessing as mp
import os
import sys
import threading
import time

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
RUN = "--run" in sys.argv
if not RUN:
    sys.modules["qwen_client"] = None    # the free modes cannot reach any API path
    sys.modules["openai"] = None
import render_v2 as r2  # noqa: E402
from perception import PerceptionV2  # noqa: E402

OUT = os.path.join(ROOT, "results", "realmax")
POOLF = os.path.join(OUT, "prompt_pool.json")
SAMPLEF = os.path.join(OUT, "sample.json")
CHECKS = os.path.join(OUT, "checks_passed.json")
MODELS = ("qwen3.8-flash", "qwen3.8-max")
REPEATS = 3
N_SAMPLE, FLOOR = 1000, 20
PRICES = {"qwen3.8-flash": (0.15, 0.47), "qwen3.8-max": (2.0, 6.0)}
TOK_A, TOK_B, MAX_OFFSET, TOK_OUT = 53.03404024, 0.26350173, -13, 13.5       # as step32 (C84's measurements)
CAP_FACTOR, CONC, ORDER_SEED, SAMPLE_SEED = 1.10, 2, 20261216, 1216
PHASES = ("pre_death", "rising_high", "tail")
ACTS = ("normal", "precautions", "stay_home")
AGES = ("0-3", "4-6", "7-9")
DBINS = ((0, 0), (1, 9), (10, 29), (30, 99), (100, 10 ** 9))
FIELDS = ("deaths_7day_mean", "deaths_cumulative", "deaths_7day_mean_7d_ago", "current_action", "social_norm",
          "age_band", "vulnerability", "occupation_flex", "response_efficacy", "population", "day")


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def age_group(b):
    return AGES[0] if b <= 3 else (AGES[1] if b <= 6 else AGES[2])


def shown_past_week(f):
    return r2.half_up(min(7, f["day"]) * f["deaths_7day_mean"])


# ====================================================================== replay
def _replay(task):
    import step18_arm2_run as s18
    import step19_arm3_qwen as s19
    import step21_arm2_s1 as s21
    import step22_noreaction as s22
    from population import build_population
    from shared_world import run_shared_world
    sc, seed = task

    class Rec(s18.Arm2LLM):
        def fetch(self, missing):
            if missing:
                raise RuntimeError(f"{len(missing)} answers not in store")

        def prompts_for(self, day, agents, view):
            prompts = super().prompts_for(day, agents, view)
            rep = view["reported_deaths"]
            m7, t7 = float(view["awareness_signal"]), day - 7
            m7a = float(rep[max(0, t7 - 7):t7].mean()) if t7 > 0 else 0.0
            cum, norm, act, pop = float(rep.sum()), float(view["social_norm"]), view["action"], self.pop
            for p, i in zip(prompts, agents):
                h = sha(p)
                e = self.seen.get(h)
                if e is None:
                    f = dict(deaths_7day_mean=m7, deaths_cumulative=cum, deaths_7day_mean_7d_ago=m7a,
                             current_action=s18.ACT_NAME[int(act[i])], social_norm=norm, age_band=int(pop.age_band[i]),
                             vulnerability=float(pop.vulnerability[i]), occupation_flex=float(pop.occupation_flex[i]),
                             response_efficacy=float(pop.response_efficacy[i]), population=int(view["N"]), day=int(day))
                    e = self.seen[h] = dict(fields=f, occ=0)
                e["occ"] += 1
            return prompts

    s18.check_template()
    d = s21.run_dir(seed, sc)
    store = s22._ReadOnlyStore(os.path.join(d, "answers.jsonl"))
    pop = build_population(N=s19.N, seed=0)
    dec = Rec(s22._NoModel(), store, pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
    dec.seen = {}
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=s18.DAYS, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=s18.P_REDECIDE, stop_deciding_when_no_infection=True,
                         **s18.SCENARIOS[sc])
    z = np.load(os.path.join(d, "outputs.npz"))
    mine = {k: np.asarray(v) for k, v in o.items() if k != "N"}
    mine["day_stats"] = np.array(dec.days, np.int64).reshape(-1, 5)
    same = set(z.files) == set(mine) and all(z[k].dtype == mine[k].dtype and z[k].shape == mine[k].shape
                                             and z[k].tobytes() == mine[k].tobytes() for k in z.files)
    prev = np.asarray(o["prevalence"], float)
    pk = int(np.argmax(prev))
    for h, e in dec.seen.items():
        f, t = e["fields"], e["fields"]["day"]
        if r2.half_up(f["deaths_cumulative"]) == 0:
            e["phase"] = "pre_death"
        elif t <= pk or prev[t] >= 0.5 * prev[pk]:
            e["phase"] = "rising_high"
        else:
            e["phase"] = "tail"
    keys = {k.split("|")[3] for k in store.d}
    return task, same, dec.seen, keys, pk


# ====================================================================== --check
def allocate(avail, weight):
    """C104: min(FLOOR, available) each, the rest in proportion to occurrences (largest remainder, capped)."""
    n = {h: min(FLOOR, a) for h, a in avail.items()}
    while True:
        rest = N_SAMPLE - sum(n.values())
        open_ = [h for h in avail if n[h] < avail[h]]
        if rest <= 0 or not open_:
            return n
        W = sum(weight[h] for h in open_)
        share = {h: rest * weight[h] / W for h in open_}
        add = {h: min(int(math.floor(share[h])), avail[h] - n[h]) for h in open_}
        left = rest - sum(add.values())
        for h in sorted(open_, key=lambda h: -(share[h] - math.floor(share[h]))):
            if left <= 0:
                break
            if n[h] + add[h] < avail[h]:
                add[h] += 1
                left -= 1
        if sum(add.values()) == 0:
            return n
        for h in open_:
            n[h] += add[h]


def check():
    import step18_arm2_run as s18
    s18.check_template()
    print(f"frozen v2 template: SHA-256 {s18.FROZEN_SHA} checked")
    if os.path.exists(CHECKS):
        os.remove(CHECKS)
    t0 = time.time()
    tasks = [(sc, s) for sc in ("S1", "S2") for s in (0, 1, 2)]
    with mp.Pool(6) as p:
        res = p.map(_replay, tasks)
    print(f"replays: {len(res)} runs in {(time.time() - t0) / 60:.1f} min")
    ok = all(r[1] for r in res)
    print(f"CHECK replays reproduce outputs.npz bit for bit: {ok} {[(r[0], r[1]) for r in res]}")
    if not ok:
        print("STOP (C104): replay check failed; no request is sent.")
        sys.exit(1)
    pool, keys = {}, {}
    for (sc, s), _, seen, ks, pk in res:
        keys[(sc, s)] = ks
        print(f"  {sc} seed {s}: {len(seen)} distinct prompts, {sum(e['occ'] for e in seen.values())} askings; peak day {pk}")
        for h, e in seen.items():
            q = pool.setdefault(h, dict(sha=h, fields=e["fields"], occ=0, phase_occ={}, runs=[]))
            q["occ"] += e["occ"]
            q["phase_occ"][e["phase"]] = q["phase_occ"].get(e["phase"], 0) + e["occ"]
            q["runs"].append(f"{sc}|{s}")
    for q in pool.values():
        q["phase"] = max(q["phase_occ"], key=lambda k: q["phase_occ"][k])
        f = q["fields"]
        q["stratum"] = f"{q['phase']}|{f['current_action']}|{age_group(f['age_band'])}"
    multi = sum(1 for q in pool.values() if len(q["phase_occ"]) > 1)
    print(f"distinct prompts over the six runs: {len(pool)}; askings {sum(q['occ'] for q in pool.values())}; prompts in "
          f"more than one run {sum(1 for q in pool.values() if len(q['runs']) > 1)}; in more than one phase {multi}")
    strata = [f"{p}|{a}|{g}" for p in PHASES for a in ACTS for g in AGES]
    avail = {h: 0 for h in strata}
    weight = {h: 0 for h in strata}
    for q in pool.values():
        avail[q["stratum"]] += 1
        weight[q["stratum"]] += q["occ"]
    n = allocate(avail, weight)
    rng = np.random.default_rng(SAMPLE_SEED)
    by = {h: sorted(k for k, q in pool.items() if q["stratum"] == h) for h in strata}
    sample = []
    totw = sum(weight.values())
    print(f"\n| Stratum (phase, action, age) | distinct prompts | askings (share) | sampled |\n|---|---|---|---|")
    for h in strata:
        pick = rng.choice(len(by[h]), size=n[h], replace=False) if n[h] else []
        for i in sorted(pick):
            q = pool[by[h][int(i)]]
            sample.append(dict(sha=q["sha"], fields=q["fields"], occ=q["occ"], stratum=h, runs=q["runs"]))
        print(f"| {h} | {avail[h]} | {weight[h]} ({weight[h] / totw:.3f}) | {n[h]} |")
    print(f"sampled {len(sample)} prompts")
    bad = []
    for s in sample:
        p = r2.render(PerceptionV2(**s["fields"]))
        if sha(p) != s["sha"] or not any(s["sha"] in keys[tuple([r.split("|")[0], int(r.split("|")[1])])]
                                         for r in s["runs"]):
            bad.append(s["sha"][:12])
        s["prompt"] = p
    print(f"CHECK every sampled prompt re-renders to its SHA-256 and that SHA is among its run's stored answer keys: "
          f"{not bad} {bad[:5]}")
    json.dump(dict(strata=strata, avail=avail, weight=weight, n=n), open(POOLF, "w"), indent=1)
    json.dump(sample, open(SAMPLEF, "w"), indent=1)
    if bad or len(sample) != N_SAMPLE:
        print("STOP (C104): a check failed; no request is sent.")
        sys.exit(1)
    plan, tot, tot_cap = {}, 0.0, 0.0
    for m in MODELS:
        pin, pout = PRICES[m]
        tin = [TOK_A + TOK_B * len(s["prompt"]) + (MAX_OFFSET if m == "qwen3.8-max" else 0) for s in sample]
        dn = len(sample) * REPEATS
        cap = int(round(dn * CAP_FACTOR))
        cost = sum((t * pin + TOK_OUT * pout) / 1e6 for t in tin) * REPEATS
        plan[m] = dict(decisions=dn, cap=cap, cost=cost, cost_at_cap=cost / dn * cap)
        tot, tot_cap = tot + cost, tot_cap + cost / dn * cap
        print(f"  {m}: {len(sample)} prompts x {REPEATS} = {dn} decisions; cap {cap} requests; about {np.mean(tin):.0f} in / "
              f"{TOK_OUT} out tokens; about ${cost:.3f}, at most ${cost / dn * cap:.3f} at the cap")
    print(f"PLAN: total about ${tot:.3f}, at most ${tot_cap:.3f} at both caps; 2 at a time; about "
          f"{len(sample) * REPEATS * 2 * 1.1 / CONC / 60:.0f} min at ~1.1 s per request")
    json.dump(dict(plan=plan, total=tot, sample_sha256=sha(open(SAMPLEF).read())), open(CHECKS, "w"), indent=1)


# ====================================================================== --run
class RateLimited(RuntimeError):
    pass


def run(model):
    import qwen_client as qc
    if not os.path.exists(CHECKS):
        raise SystemExit("checks have not passed (--check): nothing sent")
    ck = json.load(open(CHECKS))
    if sha(open(SAMPLEF).read()) != ck["sample_sha256"]:
        raise SystemExit("sample.json changed since the checks: nothing sent")
    S = json.load(open(SAMPLEF))
    for s in S:
        assert sha(s["prompt"]) == s["sha"]
    plan = ck["plan"][model]
    d = os.path.join(OUT, model)
    os.makedirs(d, exist_ok=True)
    ans_path = os.path.join(d, "answers.jsonl")
    done = {json.loads(ln)["key"] for ln in open(ans_path, encoding="utf-8")} if os.path.exists(ans_path) else set()
    pairs = [(j, k) for j in range(len(S)) for k in range(REPEATS)]
    order = np.random.default_rng(ORDER_SEED).permutation(len(pairs))
    tasks = [(f"{S[pairs[i][0]]['sha']}|rep{pairs[i][1]}", pairs[i][0]) for i in order]
    todo = [t for t in tasks if t[0] not in done]
    print(f"{model}: {len(tasks)} decisions planned, {len(done)} stored, {len(todo)} to ask; cap {plan['cap']}; "
          f"{CONC} at a time; stops on any HTTP 429", flush=True)
    stop, why = threading.Event(), []

    class Q(qc.QwenArm2):
        def _request(self, prompt, key):
            rec = super()._request(prompt, key)
            if rec.get("http_status") == 429:
                stop.set()
                why.append(f"HTTP 429 on {key}: {rec.get('error')}")
                raise RateLimited(key)
            return rec

    q = Q(qc.make_client(), max_requests=plan["cap"], ledger_path=os.path.join(d, "requests.jsonl"), model=model)
    lock, fout, t0, cnt = threading.Lock(), open(ans_path, "a", encoding="utf-8"), time.time(), [0]

    def one(t):
        if stop.is_set():
            return
        key, j = t
        try:
            r = q.ask(S[j]["prompt"], key=key)
        except RateLimited:
            return
        except qc.RequestCapReached as e:
            stop.set()
            why.append(f"cap reached: {e}")
            return
        with lock:
            fout.write(json.dumps(dict(key=key, sha=S[j]["sha"], **r)) + "\n")
            fout.flush()
            cnt[0] += 1
            if cnt[0] % 300 == 0:
                print(f"  {cnt[0]}/{len(todo)} decisions, {q.n_requests} requests, {(time.time() - t0) / 60:.1f} min",
                      flush=True)

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=CONC) as pool:
        list(pool.map(one, todo))
    fout.close()
    import step17_pilot3 as s17
    st = s17.request_stats(q)
    stored = sum(1 for _ in open(ans_path, encoding="utf-8"))
    json.dump(dict(model=model, settings=q.settings, cap=plan["cap"], stopped=why, stats=st, requests=q.requests),
              open(os.path.join(d, f"run_{int(t0)}.json"), "w"), indent=1)
    print(f"{model}: {cnt[0]} decisions this session; {stored}/{len(tasks)} stored; {q.n_requests} requests in the ledger "
          f"(cap {plan['cap']}); {(time.time() - t0) / 60:.1f} min")
    if st:
        pin, pout = PRICES[model]
        print(f"  this session: {st['requests_this_session']} requests, tokens in {st['prompt_tokens_total']} out "
              f"{st['completion_tokens_total']}, about ${(st['prompt_tokens_total'] * pin + st['completion_tokens_total'] * pout) / 1e6:.4f}; "
              f"statuses {st['statuses']}; errors {len(st['errors'])}")
    if why:
        print("STOPPED: " + "; ".join(why))
        sys.exit(2)


# ====================================================================== --report
def report():
    fl = open(os.path.join(OUT, "report.log"), "w", encoding="utf-8")

    def log(*a):
        s = " ".join(str(x) for x in a)
        print(s)
        fl.write(s + "\n")

    S = json.load(open(SAMPLEF))
    P = json.load(open(POOLF))
    ans = {}
    for m in MODELS:
        rows = [json.loads(ln) for ln in open(os.path.join(OUT, m, "answers.jsonl"), encoding="utf-8")]
        log(f"{m}: {len(rows)} decisions; fallbacks {sum(r['fallback'] for r in rows)}; retries "
            f"{sum(r['retries'] for r in rows)}")
        for r in rows:
            if r["final"] is not None:
                ans.setdefault((m, r["sha"]), []).append((1 - r["final"]["normal"], r["final"]["stay_home"]))
    samp_occ = {}
    for s in S:
        samp_occ[s["stratum"]] = samp_occ.get(s["stratum"], 0) + s["occ"]
    U = []
    for s in S:
        a, b = ans.get(("qwen3.8-max", s["sha"])), ans.get(("qwen3.8-flash", s["sha"]))
        if not a or not b:
            continue
        a, b = np.array(a), np.array(b)
        f = s["fields"]
        U.append(dict(h=s["stratum"], w=s["occ"] * P["weight"][s["stratum"]] / samp_occ[s["stratum"]],
                      cm=a[:, 0].mean(), cf=b[:, 0].mean(), sm=a[:, 1].mean(), sf=b[:, 1].mean(),
                      band=f["age_band"], age=age_group(f["age_band"]), pw=shown_past_week(f),
                      phase=s["stratum"].split("|")[0], act=f["current_action"]))
    log(f"prompts with both models answered: {len(U)}/{len(S)}")

    def est(dom, y):
        D = [u for u in U if dom(u)]
        if not D:
            return float("nan"), float("nan"), 0
        W = sum(u["w"] for u in D)
        R = sum(u["w"] * y(u) for u in D) / W
        var = 0.0
        for h in {u["h"] for u in U}:
            Z = np.array([(u["w"] * (y(u) - R) / W) if dom(u) else 0.0 for u in U if u["h"] == h])
            if Z.size > 1:
                var += Z.size / (Z.size - 1) * ((Z - Z.mean()) ** 2).sum()
        return R, math.sqrt(var), len(D)

    ys = {"max caution": lambda u: u["cm"], "flash caution": lambda u: u["cf"], "max − flash caution": lambda u: u["cm"] - u["cf"],
          "max stay": lambda u: u["sm"], "flash stay": lambda u: u["sf"], "max − flash stay": lambda u: u["sm"] - u["sf"]}
    out = {}

    def row(label, dom):
        r = {k: est(dom, y) for k, y in ys.items()}
        out[label] = r
        n = r["max caution"][2]
        log(f"| {label} | {n} | {r['flash caution'][0]:.3f} | {r['max caution'][0]:.3f} | "
            f"{r['max − flash caution'][0]:+.3f} ± {r['max − flash caution'][1]:.3f} | {r['flash stay'][0]:.3f} | "
            f"{r['max stay'][0]:.3f} | {r['max − flash stay'][0]:+.3f} ± {r['max − flash stay'][1]:.3f} |")

    hdr = ("| Domain | prompts | flash caution | max caution | max − flash caution ± SE | flash stay | max stay | "
           "max − flash stay ± SE |\n|---|---|---|---|---|---|---|---|")
    log("\nweighted by occurrence in the runs (C104); SE stratified linearisation, prompt as the unit\n" + hdr)
    row("overall", lambda u: True)
    for g in AGES:
        row(f"age {g}", lambda u, g=g: u["age"] == g)
    for p in PHASES:
        row(f"phase {p}", lambda u, p=p: u["phase"] == p)
    for a in ACTS:
        row(f"action {a}", lambda u, a=a: u["act"] == a)
    log("\nby age band\n" + hdr)
    for b in range(10):
        row(f"band {b}", lambda u, b=b: u["band"] == b)
    log("\nby past-week deaths shown\n" + hdr)
    for lo, hi in DBINS:
        row(f"deaths {lo}-{hi if hi < 10 ** 9 else '+'}", lambda u, lo=lo, hi=hi: lo <= u["pw"] <= hi)
    log("\nby stratum\n" + hdr)
    for h in P["strata"]:
        row(h, lambda u, h=h: u["h"] == h)
    log("\nPREDICTIONS (C104 readings)")
    y, o = out["age 0-3"]["max − flash caution"], out["age 7-9"]["max − flash caution"]
    ok1 = y[0] < -2 * y[1] and o[0] > 2 * o[1]
    log(f"  1. bands 0-3 max − flash < 0 beyond 2 SE ({y[0]:+.3f} ± {y[1]:.3f}, n {y[2]}) and bands 7-9 > 0 beyond 2 SE "
        f"({o[0]:+.3f} ± {o[1]:.3f}, n {o[2]}) -> {'HOLDS' if ok1 else 'FAILS'}")
    ov = out["overall"]["max − flash caution"]
    log(f"  2. overall weighted max − flash caution within ±0.05: {ov[0]:+.3f} ± {ov[1]:.3f} (n {ov[2]}) -> "
        f"{'HOLDS' if abs(ov[0]) <= 0.05 else 'FAILS'}")
    json.dump({k: {kk: list(vv) for kk, vv in v.items()} for k, v in out.items()},
              open(os.path.join(OUT, "report.json"), "w"), indent=1)
    fl.close()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--check" in sys.argv:
        check()
    elif RUN:
        run(sys.argv[sys.argv.index("--run") + 1])
    elif "--report" in sys.argv:
        report()
    else:
        print(__doc__)
