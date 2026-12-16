"""
Batch 3, Part B (register C100 and its amendment of 16 Dec 2026): one-fact-at-a-time test of Qwen (A75 item 2;
A86 item 1). EXPLORATORY.

  --check            FREE (the Qwen client is blocked from import): builds the situations from the frozen v2 template,
                     then C100's checks in order, stopping at the first that fails:
                       1. text diff: each test prompt differs from its base only in the line meant to change (day:
                          every pair of levels in a day set differs only in the day line)
                       2. arms 1 and 3 on the whole design: zero effect on every fact that changes only fields the
                          function does not read; rules 1 and 2 more careful at 10% than at 100% normal in every base
                       3. plan: calls and cost per model, caps 10% above
  --run MODEL        SPENDS CREDITS (only after --check passed; refuses otherwise): every distinct prompt x the model's
                     repeats, at most 2 requests at a time; stops on any HTTP 429. Resumable (answers.jsonl).
  --report           FREE: the tables and the predictions (C100)

Usage:  py -3.14 experiments/step32_onefact.py --check | --run qwen3.8-flash | --run qwen3.8-max | --report
"""
import hashlib
import json
import math
import os
import re
import sys
import threading
import time

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
if "--run" not in sys.argv:
    sys.modules["qwen_client"] = None    # the free modes cannot reach any API path
    sys.modules["openai"] = None
import render_v2 as r2  # noqa: E402
from perception import PerceptionV2  # noqa: E402

OUT = os.path.join(ROOT, "results", "onefact")
DESIGN = os.path.join(OUT, "design.json")
ARMS13 = os.path.join(OUT, "arms13.json")
CHECKS = os.path.join(OUT, "checks_passed.json")
MODELS = {"qwen3.8-flash": 20, "qwen3.8-max": 10}       # repeats per distinct prompt (C100)
PRICES = {"qwen3.8-flash": (0.15, 0.47), "qwen3.8-max": (2.0, 6.0)}   # US$ per M tokens, International (C84, C57)
CAP_FACTOR = 1.10
CONC = 2                                                # Max: at most 2 requests at a time while S3 runs
ORDER_SEED = 20261216
BUDGET = 2.00                                           # amendment: go ahead only if the total is under $2
VUL = [1.61e-05, 6.95e-05, 0.000309, 0.000309, 0.000844, 0.00161, 0.00595, 0.0193, 0.0428, 0.078]
WHATIF = "In the past week, {x:,} new cases were reported in your town."
BASES = {"P2": ("P", 2), "P8": ("P", 8), "M2": ("M", 2), "M8": ("M", 8)}
# fact -> {base kind: levels in listed order}
FACTS = {
    "past_week": {"P": [0, 1, 2, 5, 10, 25], "M": [0, 1, 2, 5, 10, 25]},
    "week_before": {"M": [0, 2, 5, 10]},
    "total": {"M": [0, 10, 50, 200]},                              # added to the base total; P dropped (amendment 2)
    "pct_normal": {"P": [1.0, 0.9, 0.7, 0.5, 0.3, 0.1], "M": [1.0, 0.9, 0.7, 0.5, 0.3, 0.1]},
    "day": {"P": [14, 20, 30, 60, 120, 300], "M": [30, 60, 120, 300]},   # amendment 1
    "day_early": {"M": [3, 10]},                                   # "day plus the early death wording", separate
    "age_band": {"P": list(range(10)), "M": list(range(10))},
    "fatality": {"P": [1e-4, 1e-3, 1e-2, 0.1], "M": [1e-4, 1e-3, 1e-2, 0.1]},
    "ease": {"P": [0.0, 0.2, 0.5, 0.8, 1.0], "M": [0.0, 0.2, 0.5, 0.8, 1.0]},
    "belief": {"P": [0.0, 0.2, 0.5, 0.8, 1.0], "M": [0.0, 0.2, 0.5, 0.8, 1.0]},
    "action": {"P": ["normal", "precautions", "stay_home"], "M": ["normal", "precautions", "stay_home"]},
    "town": {"P": [1_000, 15_000, 1_000_000], "M": [1_000, 15_000, 1_000_000]},
    "whatif": {"P": [None, 0, 10, 100, 1_000], "M": [None, 0, 10, 100, 1_000]},    # None = the base (no line)
}
RANKED = [f for f in FACTS if f != "day_early"]          # day_early is reported separately (amendment 1)
FACT_PLACEHOLDER = {"past_week": "{deaths_recent}", "week_before": "{deaths_recent}", "total": "{deaths_recent}",
                    "pct_normal": "{social_norm}", "day": "{day}", "day_early": "{day}", "age_band": "{age_band}",
                    "fatality": "{vulnerability}", "ease": "{occupation_flex}", "belief": "{response_efficacy}",
                    "action": "{current_action}", "town": "{population}", "whatif": "{deaths_recent}"}
ARM1_READS = {"deaths_7day_mean", "social_norm", "current_action"}     # step26.arm1_probs
FUNCS = ["arm1", "q1", "q2", "q3", "q4", "q5"]
FNAME = {"arm1": "arm 1", **{f"q{k}": f"rule {k}" for k in range(1, 6)}}
# token estimate (C84's 34 flash prompts: tokens = 53.03 + 0.2635 x characters; max used 13 fewer on the same prompt)
TOK_A, TOK_B, MAX_OFFSET, TOK_OUT = 53.03404024, 0.26350173, -13, 13.5


def base_fields(kind, band):
    if kind == "P":
        d = dict(day=10, deaths_7day_mean=0.0, deaths_7day_mean_7d_ago=0.0, deaths_cumulative=0.0, social_norm=0.5)
    else:
        d = dict(day=60, deaths_7day_mean=5 / 7, deaths_7day_mean_7d_ago=5 / 7, deaths_cumulative=20.0,
                 social_norm=0.3)
    return dict(d, population=15_000, age_band=band, vulnerability=VUL[band], occupation_flex=0.5,
                response_efficacy=0.5, current_action="normal")


def shown(kind):
    return (0, 0) if kind == "P" else (5, 5)


def apply(kind, base, fact, lv):
    f, whatif = dict(base), None
    pw, wb = shown(kind)
    if fact == "past_week":
        f["deaths_7day_mean"] = lv / 7
        f["deaths_cumulative"] = float(max(base["deaths_cumulative"], lv + wb))
    elif fact == "week_before":
        f["deaths_7day_mean_7d_ago"] = lv / 7
        f["deaths_cumulative"] = float(max(base["deaths_cumulative"], pw + lv))
    elif fact == "total":
        f["deaths_cumulative"] = base["deaths_cumulative"] + lv
    elif fact == "pct_normal":
        f["social_norm"] = lv
    elif fact in ("day", "day_early"):
        f["day"] = lv
    elif fact == "age_band":
        f["age_band"], f["vulnerability"] = lv, VUL[lv]
    elif fact == "fatality":
        f["vulnerability"] = lv
    elif fact == "ease":
        f["occupation_flex"] = lv
    elif fact == "belief":
        f["response_efficacy"] = lv
    elif fact == "action":
        f["current_action"] = lv
    elif fact == "town":
        f["population"] = lv
    elif fact == "whatif":
        whatif = lv
    return f, whatif


def tline(ph):
    idx = [i for i, ln in enumerate(r2.TEMPLATE.split("\n")) if ph in ln]
    assert len(idx) == 1, ph
    return idx[0]


def render(fields, whatif):
    text = r2.render(PerceptionV2(**fields))
    if whatif is None:
        return text
    lines = text.split("\n")
    i = tline("{deaths_recent}")
    lines[i] = WHATIF.format(x=whatif) + " " + lines[i]
    return "\n".join(lines)


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def design():
    """Distinct prompts, and per base and fact the prompt id of each level (a prompt in two bases is asked once)."""
    sits, by_prompt, levels = {}, {}, {}
    for b, (kind, band) in BASES.items():
        f = base_fields(kind, band)
        p = render(f, None)
        by_prompt[p] = f"{b}|base"
        sits[f"{b}|base"] = dict(id=f"{b}|base", base=b, fields=f, whatif=None, prompt=p, prompt_sha256=sha(p))
    for b, (kind, band) in BASES.items():
        base = base_fields(kind, band)
        for fact, per in FACTS.items():
            if kind not in per:
                continue
            for lv in per[kind]:
                f, w = apply(kind, base, fact, lv)
                p = render(f, w)
                sid = by_prompt.get(p)
                if sid is None:
                    sid = f"{b}|{fact}={lv}"
                    by_prompt[p] = sid
                    sits[sid] = dict(id=sid, base=b, fields=f, whatif=w, prompt=p, prompt_sha256=sha(p))
                levels.setdefault(b, {}).setdefault(fact, []).append((lv, sid))
    return sits, levels


def rule_reads():
    out = {}
    for k in range(1, 6):
        src = open(os.path.join(ROOT, "src", "arm3_rules", "qwen_v2", f"rule_{k}.py"), encoding="utf-8").read()
        out[f"q{k}"] = set(re.findall(r"\b(?:p|perception)\.([a-z_0-9]+)", src)) & set(PerceptionV2.__dataclass_fields__)
    out["arm1"] = set(ARM1_READS)
    return out


def changed_fields(sits, b, lst):
    base = sits[f"{b}|base"]["fields"]
    out = set()
    for _, sid in lst:
        f = sits[sid]["fields"]
        out |= {k for k in f if f[k] != base[k]}
    return out


# ====================================================================== --check
def check():
    import step18_arm2_run as s18
    s18.check_template()                                     # frozen v2 fingerprint (SHA-256) == the renderer's template
    print(f"frozen v2 template: SHA-256 {s18.FROZEN_SHA} checked (step18.check_template)")
    sits, levels = design()
    per = {b: len({sid for lst in levels[b].values() for _, sid in lst}) for b in BASES}
    print(f"situations: {sum(per.values())} per-base situations {per}; {len(sits)} distinct prompts (a prompt that "
          f"occurs in two bases is asked once and its answers serve both - amendment 3)")
    bad_n = [(sid, lv) for b, facts in levels.items() for fact in ("past_week", "week_before")
             for lv, sid in facts.get(fact, [])
             if r2.half_up(min(7, sits[sid]["fields"]["day"]) * sits[sid]["fields"][
                 "deaths_7day_mean" if fact == "past_week" else "deaths_7day_mean_7d_ago"]) != lv]
    print(f"shown weekly counts equal the levels: {not bad_n} {bad_n}")
    json.dump(dict(situations=list(sits.values()), levels=levels), open(DESIGN, "w"), indent=1, default=str)
    if os.path.exists(CHECKS):
        os.remove(CHECKS)

    # ---- check 1
    print("\nCHECK 1 - text diff:")
    fails, n_cmp = [], 0

    def lines_changed(a, c):
        al, cl = a.split("\n"), c.split("\n")
        if len(al) != len(cl):
            return None
        return [i for i in range(len(al)) if al[i] != cl[i]]

    for b, facts in levels.items():
        bp = sits[f"{b}|base"]["prompt"]
        for fact, lst in facts.items():
            want = tline(FACT_PLACEHOLDER[fact])
            if fact == "day_early":
                for lv, sid in lst:
                    print(f"  information (not checked, amendment 1): {sid} changes lines "
                          f"{lines_changed(bp, sits[sid]['prompt'])} against the base")
                continue
            if fact == "day":                                  # every pair within the day set
                ids = [sid for _, sid in lst]
                for i in range(len(ids)):
                    for j in range(i + 1, len(ids)):
                        n_cmp += 1
                        d = lines_changed(sits[ids[i]]["prompt"], sits[ids[j]]["prompt"])
                        if d != [want]:
                            fails.append((ids[i], ids[j], d))
                continue
            for lv, sid in lst:
                if sid == f"{b}|base":
                    continue
                n_cmp += 1
                tp = sits[sid]["prompt"]
                d = lines_changed(bp, tp)
                ok = d == [want]
                if ok and fact == "whatif":
                    ok = tp.split("\n")[want] == WHATIF.format(x=lv) + " " + bp.split("\n")[want]
                if not ok:
                    fails.append((f"{b}|base", sid, d))
    print(f"  {n_cmp - len(fails)}/{n_cmp} comparisons change only the intended line")
    for a, c, d in fails:
        print(f"  FAIL {a} vs {c}: lines changed {d}")
    print("  fatality 0.1 renders as: " + r2.natural_frequency(0.1) + " (kept, amendment 4)")
    if fails or bad_n:
        print("STOP (C100): check 1 failed; no request is sent.")
        sys.exit(1)
    print("  check 1 PASSED")

    # ---- check 2
    import arm3
    import step26_methods as s26
    print("\nCHECK 2 - arms 1 and 3 on the whole design (one evaluation per distinct prompt):")
    rules = {f"q{k}": arm3.load_rule(k, arm3.RULE_DIR_QWEN_V2) for k in range(1, 6)}     # hash checked
    reads = rule_reads()
    for k in FUNCS:
        print(f"  fields read ({FNAME[k]}): {sorted(reads[k])}")
    vals = {k: {} for k in FUNCS}
    for sid, s in sits.items():
        for k in FUNCS:
            o = s26.arm1_probs(dict(s["fields"]), "a") if k == "arm1" else rules[k](PerceptionV2(**s["fields"]))
            vals[k][sid] = None if o is None else dict(caution=1.0 - float(o["normal"]), stay=float(o["stay_home"]))
    bad = []
    for b, facts in levels.items():
        for fact, lst in facts.items():
            ch = changed_fields(sits, b, lst)
            for k in FUNCS:
                if ch & reads[k]:
                    continue
                v = [vals[k][sid]["caution"] for _, sid in lst if vals[k][sid] is not None]
                if max(v) - min(v) != 0.0:
                    bad.append((b, fact, k, max(v) - min(v)))
    print(f"  zero effect wherever a fact changes only unread fields: {not bad} {bad[:8]}")
    mono = []
    for b, facts in levels.items():
        d = dict(facts["pct_normal"])
        for k in ("q1", "q2"):
            c10, c100 = vals[k][d[0.1]]["caution"], vals[k][d[1.0]]["caution"]
            mono.append((b, k, c10, c100, c10 > c100))
    for b, k, c10, c100, ok in mono:
        print(f"  {b} {FNAME[k]}: caution at 10% normal {c10:.4f} vs 100% {c100:.4f} -> {'more careful' if ok else 'FAIL'}")
    json.dump(vals, open(ARMS13, "w"), indent=1)
    if bad or not all(m[-1] for m in mono):
        print("STOP (C100): check 2 failed; no request is sent.")
        sys.exit(1)
    print("  check 2 PASSED")

    # ---- check 3
    print("\nCHECK 3 - plan (International prices, C84; tokens from C84's flash prompts: 53.03 + 0.2635 x characters; "
          f"max {MAX_OFFSET:+d} tokens; {TOK_OUT} output tokens):")
    plan, total, total_cap = {}, 0.0, 0.0
    for m, rep in MODELS.items():
        pin, pout = PRICES[m]
        tin = [TOK_A + TOK_B * len(s["prompt"]) + (MAX_OFFSET if m == "qwen3.8-max" else 0) for s in sits.values()]
        n = len(sits) * rep
        cap = int(round(n * CAP_FACTOR))
        cost = sum((t * pin + TOK_OUT * pout) / 1e6 for t in tin) * rep
        cost_cap = cost / n * cap
        plan[m] = dict(prompts=len(sits), repeats=rep, decisions=n, cap=cap, cost=cost, cost_at_cap=cost_cap,
                       mean_tokens_in=float(np.mean(tin)))
        total, total_cap = total + cost, total_cap + cost_cap
        print(f"  {m}: {len(sits)} prompts x {rep} repeats = {n} decisions (one request each if valid); cap {cap} "
              f"requests; about {np.mean(tin):.0f} in / {TOK_OUT} out tokens; about ${cost:.3f}, at most "
              f"${cost_cap:.3f} at the cap")
    print(f"  TOTAL about ${total:.3f}; at most ${total_cap:.3f} at both caps; budget (amendment) under ${BUDGET:.2f}")
    est = sum(p["decisions"] for p in plan.values()) * 1.0 / CONC / 60
    print(f"  time: C84's median request took 1.0 s; at {CONC} at a time about {est:.0f} min for both models")
    ok3 = total_cap < BUDGET
    print(f"  check 3 {'PASSED' if ok3 else 'FAILED (over budget)'}")
    if not ok3:
        sys.exit(1)
    json.dump(dict(plan=plan, total=total, total_at_caps=total_cap, design_sha256=sha(open(DESIGN).read()),
                   t=time.time()), open(CHECKS, "w"), indent=1)


# ====================================================================== --run
class RateLimited(RuntimeError):
    pass


def run(model):
    import qwen_client as qc
    if not os.path.exists(CHECKS):
        raise SystemExit("checks have not passed (--check): nothing sent")
    ck = json.load(open(CHECKS))
    if sha(open(DESIGN).read()) != ck["design_sha256"]:
        raise SystemExit("design.json changed since the checks: nothing sent")
    sits = {s["id"]: s for s in json.load(open(DESIGN))["situations"]}
    for s in sits.values():                                   # re-render: the prompt is exactly what was checked
        assert render(s["fields"], s["whatif"]) == s["prompt"] and sha(s["prompt"]) == s["prompt_sha256"], s["id"]
    rep, plan = MODELS[model], ck["plan"][model]
    d = os.path.join(OUT, model)
    os.makedirs(d, exist_ok=True)
    ans_path = os.path.join(d, "answers.jsonl")
    done = set()
    if os.path.exists(ans_path):
        done = {json.loads(ln)["key"] for ln in open(ans_path, encoding="utf-8") if ln.strip()}
    pairs = [(sid, k) for sid in sorted(sits) for k in range(rep)]
    order = np.random.default_rng(ORDER_SEED).permutation(len(pairs))
    tasks = [(f"{pairs[i][0]}|rep{pairs[i][1]}", pairs[i][0]) for i in order]
    todo = [t for t in tasks if t[0] not in done]
    print(f"{model}: {len(tasks)} decisions planned, {len(done)} already stored, {len(todo)} to ask; cap {plan['cap']} "
          f"requests in {os.path.relpath(d, ROOT)}/requests.jsonl; {CONC} at a time; about "
          f"{len(todo) / CONC / 60:.0f} min at 1 s per request; stops on any HTTP 429")
    stop = threading.Event()
    why = []

    class Q(qc.QwenArm2):
        def _request(self, prompt, key):
            rec = super()._request(prompt, key)
            if rec.get("http_status") == 429:
                stop.set()
                why.append(f"HTTP 429 on {key}: {rec.get('error')}")
                raise RateLimited(key)
            return rec

    q = Q(qc.make_client(), max_requests=plan["cap"], ledger_path=os.path.join(d, "requests.jsonl"), model=model)
    lock = threading.Lock()
    fout = open(ans_path, "a", encoding="utf-8")
    t0 = time.time()
    counter = [0]

    def one(t):
        if stop.is_set():
            return
        key, sid = t
        try:
            r = q.ask(sits[sid]["prompt"], key=key)
        except RateLimited:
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
            if counter[0] % 200 == 0:
                print(f"  {counter[0]}/{len(todo)} decisions, {q.n_requests} requests, "
                      f"{(time.time() - t0) / 60:.1f} min", flush=True)

    from concurrent.futures import ThreadPoolExecutor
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
        pin, pout = PRICES[model]
        cost = (stats["prompt_tokens_total"] * pin + stats["completion_tokens_total"] * pout) / 1e6
        print(f"  this session: {stats['requests_this_session']} requests, tokens in {stats['prompt_tokens_total']} out "
              f"{stats['completion_tokens_total']}, about ${cost:.4f}; statuses {stats['statuses']}; errors "
              f"{len(stats['errors'])}")
    if why:
        print("STOPPED: " + "; ".join(why))
        sys.exit(2)


# ====================================================================== --report
def chi2_sf(x, k):
    from scipy.stats import chi2
    return float(chi2.sf(x, k))


def report():
    from scipy.stats import chi2  # noqa: F401
    D = json.load(open(DESIGN))
    sits = {s["id"]: s for s in D["situations"]}
    levels = {b: {f: [tuple(x) for x in v] for f, v in fs.items()} for b, fs in D["levels"].items()}
    A = json.load(open(ARMS13))
    log_path = os.path.join(OUT, "report.log")
    fl = open(log_path, "w", encoding="utf-8")

    def log(*a):
        s = " ".join(str(x) for x in a)
        print(s)
        fl.write(s + "\n")

    res = {}
    for m, rep in MODELS.items():
        path = os.path.join(OUT, m, "answers.jsonl")
        if not os.path.exists(path):
            log(f"{m}: no answers")
            continue
        rows = [json.loads(ln) for ln in open(path, encoding="utf-8") if ln.strip()]
        by = {}
        nfb = 0
        retr = 0
        for r in rows:
            retr += r["retries"]
            if r["final"] is None:
                nfb += 1
                continue
            by.setdefault(r["sid"], []).append((1.0 - r["final"]["normal"], r["final"]["stay_home"]))
        log(f"{m}: {len(rows)} decisions stored ({len(sits) * rep} planned); fallbacks {nfb}; retries {retr}; "
            f"distinct prompts answered {len(by)}/{len(sits)}")
        st = {}
        for sid, v in by.items():
            a = np.array(v)
            n = len(a)
            st[sid] = dict(n=n, c=float(a[:, 0].mean()), c_se=float(a[:, 0].std(ddof=1) / math.sqrt(n)) if n > 1 else float("nan"),
                           s=float(a[:, 1].mean()), s_se=float(a[:, 1].std(ddof=1) / math.sqrt(n)) if n > 1 else float("nan"))
        res[m] = st

    def eff(st, lst, col="c"):
        ms = [(lv, st[sid][col], st[sid][col + "_se"], sid) for lv, sid in lst if sid in st]
        hi, lo = max(ms, key=lambda x: x[1]), min(ms, key=lambda x: x[1])
        e = hi[1] - lo[1]
        se = math.sqrt(hi[2] ** 2 + lo[2] ** 2)
        w = np.array([1 / x[2] ** 2 if x[2] > 0 else 0.0 for x in ms])
        mu = np.array([x[1] for x in ms])
        if w.sum() > 0 and np.all(w > 0):
            mw = (w * mu).sum() / w.sum()
            Q = float((w * (mu - mw) ** 2).sum())
            p = chi2_sf(Q, len(ms) - 1)
        else:
            Q, p = float("nan"), float("nan")
        signed = ms[-1][1] - ms[0][1]
        signed_se = math.sqrt(ms[-1][2] ** 2 + ms[0][2] ** 2)
        return dict(eff=e, se=se, z=e / se if se > 0 else float("inf"), hi=hi[0], lo=lo[0], signed=signed,
                    signed_se=signed_se, Q=Q, p=p, means=[(x[0], x[1], x[2]) for x in ms])

    def grade(z):
        return "clear" if z > 3 else ("weak" if z > 2 else "-")

    def arm_eff(k, lst):
        v = [A[k][sid]["caution"] for _, sid in lst if A[k][sid] is not None]
        return max(v) - min(v) if v else float("nan")

    out = {}
    log("\nEffects on stated caution (highest minus lowest level mean, +/- SE; clear > 3 SE, weak 2-3 SE); signed = "
        "last listed level minus first; Q p-value across levels (information); arms 1 and 3: highest minus lowest of "
        "their computed caution (arm 1 one-day probability, C85 (a), stay-home level left out)")
    for b in BASES:
        for m in res:
            st = res[m]
            rows = []
            for fact in RANKED + ["day_early"]:
                if fact not in levels[b]:
                    continue
                lst = levels[b][fact]
                if fact == "day_early":
                    lst = lst + [(60, f"{b}|base")]          # reported beside the base day (60), separately
                e = eff(st, lst)
                e["stay"] = eff(st, lst, "s")
                e["arms"] = {k: arm_eff(k, lst) for k in FUNCS}
                rows.append((fact, e))
            out[f"{b}|{m}"] = {f: e for f, e in rows}
            ranked = sorted([r for r in rows if r[0] != "day_early"], key=lambda r: -r[1]["eff"])
            log(f"\n=== base {b}, {m} (n per prompt: {min(st[s]['n'] for s in st)}-{max(st[s]['n'] for s in st)})")
            log("| Rank | Fact | Effect ± SE | z | Grade | Signed (last − first) | Stay-home effect | Q p | arm 1 | rule 1 | "
                "rule 2 | rule 3 | rule 4 | rule 5 |")
            log("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
            for i, (fact, e) in enumerate(ranked + [r for r in rows if r[0] == "day_early"]):
                rk = str(i + 1) if fact != "day_early" else "(sep.)"
                log(f"| {rk} | {fact} | {e['eff']:.3f} ± {e['se']:.3f} | {e['z']:.1f} | {grade(e['z'])} | "
                    f"{e['signed']:+.3f} ± {e['signed_se']:.3f} | {e['stay']['eff']:.3f} ± {e['stay']['se']:.3f} | "
                    f"{e['p']:.3g} | " + " | ".join(f"{e['arms'][k]:.3f}" for k in FUNCS) + " |")
            for fact, e in rows:
                log(f"    {fact}: " + ", ".join(f"{lv}: {mu:.3f}±{se:.3f}" for lv, mu, se in e["means"]))
    json.dump(out, open(os.path.join(OUT, "report.json"), "w"), indent=1, default=str)

    # ---- predictions
    log("\nPREDICTIONS (C100 readings)")
    for m in res:
        st = res[m]
        log(f"--- {m}")

        def diff(b, fact, a_lv, b_lv):
            d = dict(levels[b][fact])
            x, y = st[d[a_lv]], st[d[b_lv]]
            v = x["c"] - y["c"]
            se = math.sqrt(x["c_se"] ** 2 + y["c_se"] ** 2)
            return v, se

        r1 = [(b, *diff(b, "past_week", 25, 0)) for b in BASES]
        ok1 = all(0.03 <= v <= 0.15 and v > 2 * se for _, v, se in r1)
        log("  1. past week 25 - 0 in 0.03-0.15 and > 2 SE in every base: " + "; ".join(
            f"{b} {v:+.3f} ± {se:.3f}" for b, v, se in r1) + f" -> {'HOLDS' if ok1 else 'FAILS'}")
        r2_ = []
        for b in ("P2", "P8"):
            top = [f for f, e in sorted(out[f"{b}|{m}"].items(), key=lambda x: -x[1]["eff"]) if f != "day_early"][:3]
            r2_.append((b, top, "action" in top and "belief" in top))
        log("  2. action and belief in the top three in each P base: " + "; ".join(f"{b} top {t}" for b, t, _ in r2_)
            + f" -> {'HOLDS' if all(x[2] for x in r2_) else 'FAILS'}")
        r3 = [(b, *diff(b, "pct_normal", 0.1, 1.0)) for b in ("P2", "P8")]
        ok3 = all(v > 2 * se for _, v, se in r3)
        log("  3. 10% - 100% normal > 2 SE in each P base: " + "; ".join(f"{b} {v:+.3f} ± {se:.3f}" for b, v, se in r3)
            + f" -> {'HOLDS' if ok3 else 'FAILS'}")
        r4 = [(b, out[f"{b}|{m}"]["day"]) for b in BASES]
        ok4 = all(e["eff"] <= 2 * e["se"] for _, e in r4)
        log("  4. day effect (day sets) within 2 SE in every base: " + "; ".join(
            f"{b} {e['eff']:.3f} ± {e['se']:.3f} (Q p {e['p']:.3g})" for b, e in r4) + f" -> {'HOLDS' if ok4 else 'FAILS'}")
        r5 = [(b, *diff(b, "whatif", 1000, None)) for b in BASES]
        ok5 = all(v > 2 * se for _, v, se in r5)
        log("  5. what-if 1,000 - base > 2 SE in every base: " + "; ".join(f"{b} {v:+.3f} ± {se:.3f}" for b, v, se in r5)
            + f" -> {'HOLDS' if ok5 else 'FAILS'}")
        r7 = [(b, out[f"{b}|{m}"]["town"]) for b in BASES]
        ok7 = all(e["eff"] <= 2 * e["se"] for _, e in r7)
        log("  7. town-size effect within 2 SE in every base: " + "; ".join(
            f"{b} {e['eff']:.3f} ± {e['se']:.3f}" for b, e in r7) + f" -> {'HOLDS' if ok7 else 'FAILS'}")
    if len(res) == 2:
        tops = {}
        for b in BASES:
            for m in res:
                tops[(b, m)] = [f for f, e in sorted(out[f"{b}|{m}"].items(), key=lambda x: -x[1]["eff"])
                                if f != "day_early"][:3]
        dif = [(b, set(tops[(b, 'qwen3.8-max')]) != set(tops[(b, 'qwen3.8-flash')])) for b in BASES]
        log("  6. max's top three differ from flash's in every base: " + "; ".join(
            f"{b} flash {tops[(b, 'qwen3.8-flash')]} max {tops[(b, 'qwen3.8-max')]}" for b in BASES)
            + f" -> differ in {sum(x[1] for x in dif)}/4 -> {'HOLDS' if all(x[1] for x in dif) else 'FAILS'}")
    fl.close()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--check" in sys.argv:
        check()
    elif "--run" in sys.argv:
        run(sys.argv[sys.argv.index("--run") + 1])
    elif "--report" in sys.argv:
        report()
    else:
        print(__doc__)
