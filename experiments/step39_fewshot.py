"""
Few-shot rules for arm 3 ("arm 3, few-shot"; register A88, C112). EXPLORATORY: a separate variant, not arm 3.

  --replay    FREE: replays arm 2's nine runs (S1-S3, seeds 0-2) from stored answers, bit-for-bit check; keeps every
              distinct prompt with its phase (C104), askings, first-asked agent's fields and stored answers
  --pick      FREE: draws the 30 examples from S1 and writes examples.json and the instruction (refuses to overwrite)
  --check     FREE: C112's Step 1 checks 1-4; writes checks_passed.json only if all pass
  --check5    FREE: check 5 (C66's 150 runs again); writes check5_passed.json only if it passes. Can run beside --check
  --plan      FREE: the number of requests, the cost and the time
  --generate  SPENDS CREDITS: at most 15 requests (only after --check passed); freezes the 5 rules
  --extend    SPENDS CREDITS (C112's note of 19 Dec 2026): up to 45 more requests (60 in the ledger), at most $0.20 in
              total; keeps rules 1 and 2 and the next 3 passes; freezes the 5 rules. Resumable
  --match     FREE: score (a), match to arm 2 (scoring code: step39_score.py)
  --side      FREE: the side check on the 7 percent-format replies, score (a) only; information
  --profile   FREE: score (b), C100's one-fact situations; and C94's values at zero deaths for (d)
  --runs      FREE: score (c), 150 epidemic runs
  --report    FREE: score (c) measures, comparisons and C112's predictions

Everything the variant owns is in src/arm3_rules/qwen_v2_fewshot/ (examples, instruction, rules, manifest) and
results/fewshot/. Nothing else in src/, prompts/ or step18 is changed. Pools use 8 processes.

Usage:  py -3.14 experiments/step39_fewshot.py --replay | --pick | --check | --plan | --generate | --match | ...
"""
import datetime
import difflib
import hashlib
import json
import math
import multiprocessing as mp
import os
import pickle
import shutil
import sys
import time
import warnings

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
GEN = "--generate" in sys.argv or "--extend" in sys.argv
if not GEN:                                        # the free modes cannot reach any API path
    sys.modules["openai"] = None
    sys.modules["qwen_client"] = None

OUT = os.path.join(ROOT, "results", "fewshot")
RULE_DIR = os.path.join(ROOT, "src", "arm3_rules", "qwen_v2_fewshot")
REL_DIR = "src/arm3_rules/qwen_v2_fewshot"
EXAMPLES = os.path.join(RULE_DIR, "examples.json")
INSTR = os.path.join(RULE_DIR, "arm3_instruction_fewshot.txt")
FROZEN_INSTR = os.path.join(ROOT, "prompts", "frozen_v2", "arm3_instruction_v2.txt")
CHECKS = os.path.join(OUT, "checks_passed.json")
CHECK5 = os.path.join(OUT, "check5_passed.json")
GEN_DIR = os.path.join(OUT, "generation")
RUNS = os.path.join(OUT, "runs.npz")
SCS, SEEDS3, SEEDS10, RULES = ("S1", "S2", "S3"), [0, 1, 2], list(range(10)), (1, 2, 3, 4, 5)
SEED, N_SAMPLE, N_EXTRA, CAP, CAP_TOTAL, WORKERS = 1219, 1000, 3, 15, 60, 8
PRICE_IN, PRICE_OUT, BUDGET = 0.15e-6, 0.47e-6, 0.20
LEAD = ("Examples of decisions in this town. Each line shows a situation and the split between A, B and C (in %) chosen "
        "for it.")
ANCHOR = "Rules for the function:\n"
SHOW = ("population", "day", "deaths_7day_mean", "deaths_7day_mean_7d_ago", "deaths_cumulative", "social_norm", "age_band",
        "vulnerability", "occupation_flex", "response_efficacy", "current_action")
CMP = ("incidence", "prevalence", "exposed", "S", "awareness_signal", "recovered", "deaths", "caution", "stay_share", "H_eod",
       "m1")
_G = {}


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def read(path):
    return open(path, encoding="utf-8", newline="").read()


class Tee:
    def __init__(self, name):
        os.makedirs(OUT, exist_ok=True)
        self.f = open(os.path.join(OUT, name), "w", encoding="utf-8")

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


# ====================================================================== --replay
def rep_path(sc, seed):
    return os.path.join(OUT, f"replay_{sc}_{seed}.pkl")


def _rep(task):
    import step21_arm2_s1 as s21
    import step35_realmax as s35
    sc, seed = task
    _, same, seen, _, peak = s35._replay(task)
    ans = {}
    with open(os.path.join(s21.run_dir(seed, sc), "answers.jsonl"), encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            _, _, _, h, a = r["key"].split("|")
            v = r["final"]
            ans.setdefault(h, {}).setdefault(int(a), None if v is None else (v["stay_home"], v["precautions"], v["normal"]))
    out = {h: (tuple(e["fields"].items()), e["occ"], e["phase"], [ans[h][a] for a in sorted(ans[h])])
           for h, e in seen.items()}
    n_ans, n_none = sum(len(v[3]) for v in out.values()), sum(x is None for v in out.values() for x in v[3])
    full = set(ans) == set(seen) and all(len(v[3]) == min(3, v[1]) for v in out.values())
    pickle.dump(out, open(rep_path(sc, seed), "wb"), protocol=5)
    return task, same, full, len(out), sum(v[1] for v in out.values()), n_ans, n_none, peak


def replay():
    log, t0 = Tee("replay.log"), time.time()
    with mp.Pool(5) as p:                           # large answer stores: 5 at a time
        res = p.map(_rep, [(sc, s) for sc in SCS for s in SEEDS3], chunksize=1)
    ok = True
    for (sc, s), same, full, n, occ, na, nn, pk in res:
        ok &= same and full and nn == 0
        log(f"{sc} seed {s}: replay == outputs.npz bit for bit {same}; every stored answer matched to its prompt, min(3, "
            f"askings) each {full}; {n:,} distinct prompts, {occ:,} askings, {na:,} answers ({nn} fallbacks); peak day {pk}")
    log(f"ALL PASS: {ok} ({(time.time() - t0) / 60:.1f} min)")
    if not ok:
        sys.exit(1)
    open(os.path.join(OUT, "replay_ok"), "w").write("ok")


def pool(sc):
    """One scenario's distinct prompts over seeds 0-2: fields (first run that has it), askings, phase (most askings),
    stored answers (all runs), stratum (C104)."""
    from step35_realmax import age_group
    assert os.path.exists(os.path.join(OUT, "replay_ok")), "run --replay first"
    out = {}
    for s in SEEDS3:
        for h, (f, occ, ph, a) in pickle.load(open(rep_path(sc, s), "rb")).items():
            e = out.get(h)
            if e is None:
                out[h] = e = [f, 0, {}, [], []]
            e[1] += occ
            e[2][ph] = e[2].get(ph, 0) + occ
            e[3].extend(a)
            e[4].append(s)
    for e in out.values():
        f = dict(e[0])
        ph = max(e[2], key=lambda k: e[2][k])
        e.append(f"{ph}|{f['current_action']}|{age_group(f['age_band'])}")
    return out                                      # sha -> [fields, askings, phase askings, answers, seeds, stratum]


def strata():
    from step35_realmax import ACTS, AGES, PHASES
    return [f"{p}|{a}|{g}" for p in PHASES for a in ACTS for g in AGES]


# ====================================================================== --pick
def percents(m):
    """Whole percents summing to 100 (largest remainder; ties in the order A, B, C)."""
    x = [100 * v / sum(m) for v in m]
    lo = [math.floor(v + 1e-9) for v in x]
    for i in sorted(range(3), key=lambda i: (-(round(x[i] - lo[i], 9)), i))[:100 - sum(lo)]:
        lo[i] += 1
    return lo


def show(v, d):
    return f'"{v}"' if isinstance(v, str) else (str(v) if isinstance(v, int) else f"{v:.{d}g}")


def line_fields(line):
    out = {}
    for part in line.rsplit(": A=", 1)[0].split(", "):
        k, v = part.split("=", 1)
        k = k[2:]
        out[k] = v.strip('"') if v.startswith('"') else (int(v) if k in ("population", "day", "age_band") else float(v))
    return out


def render(fields):
    import render_v2 as r2
    from perception import PerceptionV2
    return r2.render(PerceptionV2(**fields))


def draw_examples():
    P = pool("S1")
    rng = np.random.default_rng([SEED, 0])
    by = {h: [] for h in strata()}
    for k in sorted(P):
        by[P[k][5]].append(k)
    picked = [(k[int(rng.integers(len(k)))], h) for h, k in by.items()]
    have = {k for k, _ in picked}
    rest = [k for k in sorted(P) if k not in have]
    picked += [(rest[int(i)], "random") for i in rng.choice(len(rest), size=N_EXTRA, replace=False)]
    picked = [picked[int(i)] for i in rng.permutation(len(picked))]
    ex = []
    for k, how in picked:
        f, occ, _, ans, seeds, stratum = P[k]
        f = dict(f)
        mean = np.mean(np.array(ans), 0)
        a, b, c = percents(mean)
        for d in range(4, 18):                      # 4 significant digits; more only if the prompt would change
            ln = ", ".join(f"p.{n}={show(f[n], d)}" for n in SHOW) + f": A={a}, B={b}, C={c}"
            if sha(render(line_fields(ln))) == k:
                break
        ex.append(dict(prompt_sha256=k, picked_by=how, stratum=stratum, seeds=seeds, askings=occ, n_answers=len(ans),
                       answers=[list(x) for x in ans], mean=mean.tolist(), percents=[a, b, c], digits=d, fields=f, line=ln))
    return ex, {h: len(v) for h, v in by.items()}


def examples_text(ex):
    return json.dumps(dict(source="arm 2, S1, N = 15,000, seeds 0-2, stored answers", seed=[SEED, 0], examples=ex), indent=1) + "\n"


def build_instruction(ex):
    t = read(FROZEN_INSTR)
    assert t.count(ANCHOR) == 1
    block = LEAD + "\n" + "\n".join(e["line"] for e in ex) + "\n\n"
    return t.replace(ANCHOR, block + ANCHOR, 1)


def pick():
    log = Tee("pick.log")
    assert not os.path.exists(EXAMPLES) and not os.path.exists(INSTR), "the example set exists; it is never redrawn"
    ex, sizes = draw_examples()
    os.makedirs(RULE_DIR, exist_ok=True)
    for path, text in ((EXAMPLES, examples_text(ex)), (INSTR, build_instruction(ex))):
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        log(f"written {os.path.relpath(path, ROOT)}  SHA-256 {sha(text)}")
    log(f"distinct S1 prompts {sum(sizes.values()):,}; smallest stratum {min(sizes.values()):,}")
    log("# | picked by (stratum) | seeds | askings | answers | A/B/C % | line")
    for i, e in enumerate(ex, 1):
        log(f"{i} | {e['picked_by']}{' (' + e['stratum'] + ')' if e['picked_by'] == 'random' else ''} | {e['seeds']} | "
            f"{e['askings']} | {e['n_answers']} | {'/'.join(map(str, e['percents']))} | {e['line']}")
    n = np.array([e["n_answers"] for e in ex])
    log(f"answers behind each example: {np.bincount(n)[1:].tolist()} examples with 1, 2, ... answers; total {n.sum()}")


# ====================================================================== match to arm 2: sample and estimator
def allocate(avail, weight):
    import step35_realmax as s35
    assert s35.N_SAMPLE == N_SAMPLE
    return s35.allocate(avail, weight)


def draw_sample(sc, exclude):
    """C104's stratified sample within one scenario, without the example prompts. Weights: askings x (stratum askings /
    sampled askings in the stratum)."""
    P = {k: v for k, v in pool(sc).items() if k not in exclude}
    S = strata()
    by, avail, weight = {h: [] for h in S}, {h: 0 for h in S}, {h: 0 for h in S}
    for k in sorted(P):
        h = P[k][5]
        by[h].append(k)
        avail[h] += 1
        weight[h] += P[k][1]
    n = allocate(avail, weight)
    rng = np.random.default_rng([SEED, SCS.index(sc) + 1])
    out = []
    for h in S:
        if not n[h]:
            continue
        ks = [by[h][int(i)] for i in sorted(rng.choice(len(by[h]), size=n[h], replace=False))]
        so = sum(P[k][1] for k in ks)
        out += [dict(sha=k, h=h, w=P[k][1] * weight[h] / so, occ=P[k][1], fields=dict(P[k][0]),
                     ans=[list(a) for a in P[k][3]]) for k in ks]
    return out, dict(avail=avail, weight=weight, n=n, prompts=len(P), askings=sum(weight.values()))


def est(U, y, dom=None):
    """Weighted mean and its stratified-linearisation SE (C104); dom: boolean mask over situations."""
    w = np.array([u["w"] for u in U])
    y = np.asarray(y, float)
    d = np.ones(len(U), bool) if dom is None else np.asarray(dom, bool)
    W = w[d].sum()
    R = (w[d] * y[d]).sum() / W
    h = np.array([u["h"] for u in U])
    z = np.zeros(len(U))
    z[d] = w[d] * (y[d] - R) / W
    var = 0.0
    for s in np.unique(h):
        x = z[h == s]
        if x.size > 1:
            var += x.size / (x.size - 1) * ((x - x.mean()) ** 2).sum()
    return float(R), float(math.sqrt(var)), int(d.sum())


def gaps(pred, target):
    """Per-situation signed differences (caution, stay home); pred, target: (n, 3) stay / precautions / normal."""
    p, t = np.asarray(pred, float), np.asarray(target, float)
    return (p[:, 0] + p[:, 1]) - (t[:, 0] + t[:, 1]), p[:, 0] - t[:, 0]


def targets(U):
    return np.array([np.mean(np.array(u["ans"], float), 0) for u in U])


# ====================================================================== epidemic runs (C66's world)
def _run(task):
    import step19_arm3_qwen as s19
    from arm3 import Arm3RuleV2, RULE_DIR_QWEN_V2
    from population import build_population
    from shared_world import run_shared_world
    from step5_arm3_runs import waves
    kind, sc, seed = task                           # q1-q5 zero-shot, f1-f5 few-shot
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop_, t0 = _G["pop"], time.time()
    dec = Arm3RuleV2(int(kind[1:]), pop_, rule_dir=RULE_DIR_QWEN_V2 if kind[0] == "q" else RULE_DIR)
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=600, f_D=pop_.vulnerability, window=7, detection_rate=0.7,
                         redecide_prob=0.3, stop_deciding_when_no_infection=True, **s19.SCEN[sc])
    rec = s19.make_record(o, kind)
    rec["m1"] = np.array(waves(rec["incidence"]))
    return task, rec, time.time() - t0


def same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()


# ====================================================================== --check
def check():
    log, t0, ok = Tee("check.log"), time.time(), {}
    if os.path.exists(CHECKS):
        os.remove(CHECKS)
    # 1-2
    ex, _ = draw_examples()
    stored, instr = read(EXAMPLES), read(INSTR)
    ok["1 picker"] = examples_text(ex) == stored
    log(f"1. replays bit for bit (replay.log); the picker, re-run in this process, gives the stored set: {ok['1 picker']} "
        f"(SHA-256 {sha(stored)})")
    E = json.loads(stored)["examples"]
    ok["2 lines"] = all(sha(render(line_fields(e["line"]))) == e["prompt_sha256"] for e in E) and len(
        {e["prompt_sha256"] for e in E}) == 30
    ok["2 percents"] = all(sum(e["percents"]) == 100 and e["line"].endswith(
        ": A={}, B={}, C={}".format(*e["percents"])) and np.abs(np.array(e["percents"]) - 100 * np.mean(e["answers"], 0)).max() < 1
        for e in E)
    ok["2 strata"] = {e["picked_by"] for e in E} == set(strata()) | {"random"}
    log(f"2. 30 distinct lines, each renders to the prompt whose answers it carries: {ok['2 lines']}; percents sum to 100 and "
        f"are within 1 point of the mean answer: {ok['2 percents']}; all 27 strata + 3 random: {ok['2 strata']}; digits used "
        f"{sorted({e['digits'] for e in E})}")
    # 3
    frozen = read(FROZEN_INSTR)
    from step17_pilot3 import ARM3_V2_SHA
    d = list(difflib.unified_diff(frozen.split("\n"), instr.split("\n"), "frozen_v2/arm3_instruction_v2.txt",
                                  "qwen_v2_fewshot/arm3_instruction_fewshot.txt", lineterm="", n=1))
    removed = [x for x in d if x.startswith("-") and not x.startswith("---")]
    added = [x[1:] for x in d if x.startswith("+") and not x.startswith("+++")]
    want = [LEAD] + [e["line"] for e in E] + [""]
    ok["3 diff"] = sha(frozen) == ARM3_V2_SHA and not removed and added == want and instr == build_instruction(E)
    log(f"3. frozen instruction's hash checked; the diff removes nothing and adds only the examples block: {ok['3 diff']}; "
        f"instruction SHA-256 {sha(instr)}; {len(frozen)} -> {len(instr)} characters")
    for x in d:
        log("   " + x)
    # 4
    excl = {e["prompt_sha256"] for e in E}
    samples = {}
    for sc in SCS:
        U, info = draw_sample(sc, excl)
        samples[sc] = dict(U=U, info=info)
        t = targets(U)
        gc, gs = gaps(t, t)
        z = est(U, np.abs(gc)), est(U, np.abs(gs))
        ok[f"4 {sc}"] = z[0][:2] == (0.0, 0.0) and z[1][:2] == (0.0, 0.0) and len(U) == N_SAMPLE
        na = np.array([len(u["ans"]) for u in U])
        log(f"4. {sc}: {len(U)} situations from {info['prompts']:,} distinct prompts ({info['askings']:,} askings) in "
            f"{sum(v > 0 for v in info['avail'].values())} of 27 strata; arm 2 against itself: caution gap {z[0][0]}, stay-home "
            f"gap {z[1][0]} -> {ok[f'4 {sc}']}; situations with >= 2 answers {int((na >= 2).sum())}")
        # the estimator reproduces the pool's own weighted mean within sampling error
        log(f"     weighted mean stored caution in the sample {est(U, 1 - t[:, 2])[0]:.4f} ± {est(U, 1 - t[:, 2])[1]:.4f}")
    json.dump(samples, open(os.path.join(OUT, "match_samples.json"), "w"))
    log(f"CHECKS 1-4 PASS: {all(ok.values())} {ok if not all(ok.values()) else ''} ({(time.time() - t0) / 60:.1f} min)")
    if not all(ok.values()):
        sys.exit(1)
    json.dump(dict(examples_sha256=sha(stored), instruction_sha256=sha(instr)), open(CHECKS, "w"), indent=1)


def check5():
    import step19_arm3_qwen as s19
    log, t0 = Tee("check5.log"), time.time()
    if os.path.exists(CHECK5):
        os.remove(CHECK5)
    log(f"zero-shot rule hashes: {s19.check_rules()}")
    z, tt, bad, sec = np.load(s19.CACHE), [(f"q{k}", sc, s) for sc in SCS for k in RULES for s in SEEDS10], [], []
    with mp.Pool(WORKERS) as p:
        for t, rec, dt in p.imap_unordered(_run, tt):
            sec.append(dt)
            bad += [(t, f) for f in CMP if not same(rec[f], z[f"{s19.key(t)}#{f}"])]
    log(f"5. the zero-shot rules through this script reproduce C66's 150 runs bit for bit ({len(CMP)} series each): {not bad} "
        f"{bad[:5]} ({np.sum(sec) / 60:.0f} CPU-min)")
    log(f"CHECK 5 PASS: {not bad} ({(time.time() - t0) / 60:.1f} min)")
    if bad:
        sys.exit(1)
    json.dump(dict(runs=len(tt), cpu_s=float(np.sum(sec))), open(CHECK5, "w"), indent=1)


# ====================================================================== --plan / --generate
def plan():
    log, instr = Tee("plan.log"), read(INSTR)
    assert os.path.exists(CHECK5), "check 5 has not passed"
    ck = json.load(open(CHECKS))
    assert ck["instruction_sha256"] == sha(instr) and ck["examples_sha256"] == sha(read(EXAMPLES))
    c62 = json.load(open(os.path.join(ROOT, "results", "pilot", "step3b", "run.json")))["stats"]
    per_char = c62["prompt_tokens_total"] / c62["requests_this_session"] / len(read(FROZEN_INSTR))
    # digits and field names take more tokens per character than prose, so the examples are counted at 1 token per 2 characters
    tin = per_char * len(read(FROZEN_INSTR)) + (len(instr) - len(read(FROZEN_INSTR))) / 2
    tout = c62["completion_tokens_total"] / c62["requests_this_session"]
    one, worst = tin * PRICE_IN + tout * PRICE_OUT, tin * PRICE_IN + 8192 * PRICE_OUT
    log(f"PLAN: at least 5 requests, at most {CAP} (hard cap in the ledger); about {tin:,.0f} tokens in and {tout:,.0f} out per "
        f"request (C62's mean output)")
    log(f"  cost at $0.15 / $0.47 per M: ${5 * one:.4f} for 5 requests, ${CAP * one:.4f} for {CAP}; at most ${CAP * worst:.3f} if "
        f"every reply ran to 8,192 tokens; approved ${BUDGET:.2f}")
    log(f"  time: C62's 15 requests took {c62['wall_s']:.0f} s; about 1-3 min here")
    assert CAP * worst < BUDGET


def generate():
    import qwen_client as qc
    import step17_pilot3 as s17
    ck, instr = json.load(open(CHECKS)), read(INSTR)
    assert ck["instruction_sha256"] == sha(instr) and ck["examples_sha256"] == sha(read(EXAMPLES)), "changed since the checks"
    assert os.path.exists(CHECK5), "check 5 has not passed"
    assert s17.CAP["3b"] == CAP and s17.K_RULES == len(RULES)
    assert not os.path.exists(os.path.join(RULE_DIR, "manifest.json")), "rules already frozen"
    g5, pts, n_a = s17.arm3_checker()
    print(f"grid: {len(pts)} points ({n_a} structured + {len(pts) - n_a} random)", flush=True)
    stage = os.path.join(GEN_DIR, "staged")
    q = qc.QwenArm2(qc.make_client(), max_requests=CAP, ledger_path=os.path.join(GEN_DIR, "requests.jsonl"),
                    max_tokens=s17.ARM3_MAX_TOKENS)
    assert q.n_requests == 0, "requests were already sent"
    done, pending, alog, stop = s17.generate_rules(q, instr, g5, pts, stage, log=lambda s: print(s, flush=True))
    st = s17.request_stats(q)
    cost = st["prompt_tokens_total"] * PRICE_IN + st["completion_tokens_total"] * PRICE_OUT
    json.dump(dict(settings=q.settings, done=done, pending=pending, stop=stop, attempts=alog, stats=st, cost=cost,
                   requests=q.requests), open(os.path.join(GEN_DIR, "run.json"), "w"), indent=1)
    print(f"requests {q.n_requests} (cap {CAP}); statuses {st['statuses']}; errors {len(st['errors'])}; finish "
          f"{st['finish_reasons']}; tokens in {st['prompt_tokens_total']:,} out {st['completion_tokens_total']:,}; reasoning "
          f"characters {st['reasoning_text_chars']}; about ${cost:.4f}; wall {st['wall_s']:.0f} s")
    if pending:
        print(f"STOP (C112): rules {pending} still fail after {q.n_requests} requests; {len(done)} passed; nothing is frozen, "
              f"scored or simulated")
        sys.exit(2)
    freeze(q.settings, done, {k: os.path.join(stage, f"rule_{k}") for k in RULES}, alog, len(pts))


def freeze(settings, done, stem, alog, n_pts):
    """Copies the 5 passing replies (stem[k] + .py / _reply.txt) into RULE_DIR and writes the manifest (A54)."""
    instr = read(INSTR)
    man = dict(variant="arm 3, few-shot (A88, C112): EXPLORATORY, not arm 3", rules=[],
               prompt_file=f"{REL_DIR}/arm3_instruction_fewshot.txt", prompt_sha256=sha(instr),
               examples_file=f"{REL_DIR}/examples.json", examples_sha256=sha(read(EXAMPLES)),
               model_requested=settings["model"], settings=settings, system_prompt=None, grid_points=n_pts,
               requests=len(alog), passes=sum(e["ok"] for e in alog), generation_log=alog,
               frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    for k in RULES:
        for suf in (".py", "_reply.txt"):
            dst = os.path.join(RULE_DIR, f"rule_{k}{suf}")
            assert not os.path.exists(dst), f"{dst} exists: frozen rules are never rewritten"
            shutil.copyfile(stem[k] + suf, dst)
        code, e = read(os.path.join(RULE_DIR, f"rule_{k}.py")), done[k]
        assert sha(code) == e["code_sha256"]
        man["rules"].append(dict(rule=k, file=f"{REL_DIR}/rule_{k}.py", code_sha256=sha(code),
                                 reply_file=f"{REL_DIR}/rule_{k}_reply.txt", reply_sha256=e["reply_sha256"],
                                 request=e["i"], utc=e["utc"], model_served=e["model_served"],
                                 response_id=e["response_id"], usage=e["usage"], finish_reason=e["finish_reason"]))
        print(f"rule {k}: request {e['i']}, code SHA-256 {sha(code)}")
    with open(os.path.join(RULE_DIR, "manifest.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(man, f, indent=2)
    print(f"frozen 5 rules in {REL_DIR}/")


def extend():
    """C112's note: rounds of as many requests as passes are still needed, same instruction, settings and checks."""
    import qwen_client as qc
    import step17_pilot3 as s17
    from concurrent.futures import ThreadPoolExecutor
    instr, first = read(INSTR), json.load(open(os.path.join(GEN_DIR, "run.json")))
    assert sha(instr) == json.load(open(CHECKS))["instruction_sha256"] and sorted(first["done"]) == ["1", "2"]
    assert not os.path.exists(os.path.join(RULE_DIR, "manifest.json")), "rules already frozen"
    stage, state_path = os.path.join(GEN_DIR, "staged"), os.path.join(GEN_DIR, "run_extend.json")
    S = json.load(open(state_path)) if os.path.exists(state_path) else dict(attempts=[], cost=first["cost"], n=CAP)
    q = qc.QwenArm2(qc.make_client(), max_requests=CAP_TOTAL, ledger_path=os.path.join(GEN_DIR, "requests.jsonl"),
                    max_tokens=s17.ARM3_MAX_TOKENS)
    assert q.n_requests == S["n"] and q.settings == first["settings"], "ledger and stored state differ"
    g5, pts, _ = s17.arm3_checker()
    tin = max(e["usage"]["prompt_tokens"] for e in first["attempts"])
    worst = tin * PRICE_IN + s17.ARM3_MAX_TOKENS * PRICE_OUT
    print(f"PLAN: up to {CAP_TOTAL - q.n_requests} more requests (cap {CAP_TOTAL}); spent so far ${S['cost']:.4f}, stop at "
          f"${BUDGET:.2f}; about ${first['cost'] / CAP:.4f} per request, at most ${worst:.4f}; about 1 min per round", flush=True)
    t0, why = time.time(), None
    while True:
        need = 3 - sum(e["ok"] for e in S["attempts"])
        n = min(need, CAP_TOTAL - q.n_requests, int((BUDGET - S["cost"]) / worst))
        if n <= 0:
            why = "3 more passes" if need == 0 else ("request cap" if q.n_requests >= CAP_TOTAL else "budget")
            break
        base = q.n_requests
        with ThreadPoolExecutor(max_workers=n) as ex:
            recs = list(ex.map(lambda j: q._attempt(instr, key=f"extra|round{base}|{j}"), range(n)))
        for rec in sorted(recs, key=lambda r: r["i"]):
            u = rec.get("usage") or {}
            e = dict(i=rec["i"], utc=datetime.datetime.fromtimestamp(rec["t_start"], datetime.timezone.utc).isoformat(
                timespec="seconds"), http_status=rec.get("http_status"), finish_reason=rec.get("finish_reason"),
                model_served=rec.get("model"), response_id=rec.get("response_id"), usage=rec.get("usage"), error=rec.get("error"))
            if rec.get("error"):
                ok, checks = False, dict(transport_error=rec["error"])
            elif rec["finish_reason"] != "stop":
                ok, checks = False, dict(finish_reason=f"{rec['finish_reason']} (failed generation)")
            else:
                code = g5.extract_code(rec["text"])
                ok, checks = g5.mechanical_checks(code, pts)
                e.update(code_sha256=sha(code), reply_sha256=sha(rec["text"]))
            e.update(ok=ok, checks=checks)
            stem = os.path.join(stage, f"extra_{rec['i']:02d}")
            if rec.get("text") is not None:
                with open(stem + "_reply.txt", "w", encoding="utf-8", newline="") as f:
                    f.write(rec["text"])
            if ok:
                with open(stem + ".py", "w", encoding="utf-8", newline="") as f:
                    f.write(code)
            S["attempts"].append(e)
            print(f"request {rec['i']}: {'PASS' if ok else 'FAIL ' + str({k: v for k, v in checks.items() if v not in (None, 'pass')})[:110]}"
                  f" tokens {u.get('prompt_tokens')}/{u.get('completion_tokens')}", flush=True)
        # a request without token counts (an error) is charged at the worst case
        S["cost"] += sum((r["usage"]["prompt_tokens"] * PRICE_IN + r["usage"]["completion_tokens"] * PRICE_OUT)
                         if r.get("usage") else worst for r in q.requests if r["i"] > base)
        S["n"] = q.n_requests
        json.dump(S, open(state_path, "w"), indent=1)
        print(f"  {q.n_requests} requests, ${S['cost']:.4f}, {sum(e['ok'] for e in S['attempts'])} of 3 more passes, "
              f"{(time.time() - t0) / 60:.1f} min", flush=True)
    p = [e for e in S["attempts"] if e["ok"]]
    print(f"stopped: {why}; {q.n_requests} requests in all (cap {CAP_TOTAL}), {2 + len(p)} passes; about ${S['cost']:.4f} in all")
    if len(p) < 3:
        print(f"STOP (C112): {2 + len(p)} of 5 rules; nothing is frozen, scored or simulated")
        sys.exit(2)
    done = {**{k: first["done"][str(k)] for k in (1, 2)}, **{k: e for k, e in zip((3, 4, 5), p)}}
    stem = {**{k: os.path.join(stage, f"rule_{k}") for k in (1, 2)},
            **{k: os.path.join(stage, f"extra_{e['i']:02d}") for k, e in zip((3, 4, 5), p)}}
    freeze(q.settings, done, stem, first["attempts"] + S["attempts"], len(pts))


if __name__ == "__main__":
    mp.freeze_support()
    modes = {"--replay": replay, "--pick": pick, "--check": check, "--check5": check5, "--plan": plan, "--generate": generate, "--extend": extend}
    from step39_score import match, profile, report, runs, side
    modes.update({"--match": match, "--side": side, "--profile": profile, "--runs": runs, "--report": report})
    run = [fn for flag, fn in modes.items() if flag in sys.argv]
    if len(run) != 1:
        raise SystemExit(__doc__)
    run[0]()
