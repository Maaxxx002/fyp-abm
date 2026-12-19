"""
Scoring for the few-shot variant of arm 3 (register A88, C112). EXPLORATORY. No API calls: step39_fewshot blocks the
OpenAI SDK in every mode that uses this file. Run through step39_fewshot.py (--match, --profile, --runs, --report, --side).
Written 19 Dec 2026 while the extra rules were being generated, before any few-shot rule's behaviour was looked at.
"""
import json
import multiprocessing as mp
import os
import sys
import time
import warnings

import numpy as np

import step39_fewshot as s39
from step39_fewshot import OUT, ROOT, RULE_DIR, RULES, RUNS, SCS, SEEDS3, SEEDS10, Tee, est, gaps, sha, targets

FEW, ZERO = [f"f{k}" for k in RULES], [f"q{k}" for k in RULES]
NAME = {**{f"f{k}": f"few-shot {k}" for k in RULES}, **{f"q{k}": f"zero-shot {k}" for k in RULES}, "arm1": "arm 1",
        "nb": "placebo (b)", "arm2": "arm 2", "F": "few-shot average", "Q": "zero-shot average"}
ARM2_PEAK = 84.9                                  # % (C73)
PDIR = os.path.join(RULE_DIR, "percent_replies")
PERCENT = ("rule_3_attempt_1", "rule_3_attempt_3", "rule_3_attempt_5", "rule_4_attempt_2", "rule_4_attempt_3",
           "rule_4_attempt_4", "rule_5_attempt_3")   # the 7 replies of C112's side check


def check_frozen():
    man = json.load(open(os.path.join(RULE_DIR, "manifest.json"), encoding="utf-8"))
    for r in man["rules"]:
        assert sha(s39.read(os.path.join(ROOT, r["file"]))) == r["code_sha256"]
    assert man["prompt_sha256"] == sha(s39.read(s39.INSTR)) and man["examples_sha256"] == sha(s39.read(s39.EXAMPLES))
    return [(r["rule"], r["code_sha256"][:16]) for r in man["rules"]]


def rule(kind):
    import arm3
    return arm3.load_rule(int(kind[1:]), RULE_DIR if kind[0] == "f" else arm3.RULE_DIR_QWEN_V2)


def probs(f, fields):
    from perception import PerceptionV2
    o = f(PerceptionV2(**fields))
    return o["stay_home"], o["precautions"], o["normal"]


def ms(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    return (float(x.mean()) if n else np.nan, float(x.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan, n)


def grade(d):
    """C70, bar by n: N within 2 SE, W beyond 2 SE, C beyond t(0.975, n - 1)."""
    from scipy.stats import t as tdist
    m, se, n = ms(d)
    if n < 2:
        return dict(mean=m, se=se, n=n, t=np.nan, g="not graded")
    t = abs(m) / se if se > 0 else (0.0 if m == 0 else np.inf)
    return dict(mean=m, se=se, n=n, t=t, g="N" if t <= 2 else ("W" if t <= tdist.ppf(0.975, n - 1) else "C"))


def dump(obj, name):
    json.dump(obj, open(os.path.join(OUT, name), "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


# ====================================================================== (a) match to arm 2
def cells_b():
    import step22_noreaction as s22
    from arm3 import ACTION_STR
    s22._init()
    return {(ACTION_STR[c[0]], c[1]): v.mean(0) for c, v in s22._G["cells"].items() if c[0] != "any"}


def load_samples():
    return {sc: v["U"] for sc, v in json.load(open(os.path.join(OUT, "match_samples.json"))).items()}


def match():
    log = Tee("match.log")
    log(f"C112 (a) - match to arm 2. EXPLORATORY. Few-shot rules {check_frozen()}. Weighted by askings; SE over situations "
        "(stratified linearisation, C104).")
    S, cell = load_samples(), cells_b()
    fn = {k: rule(k) for k in FEW + ZERO}
    out = {}
    for sc in SCS:
        U = S[sc]
        T = targets(U)
        P = {k: np.array([probs(f, u["fields"]) for u in U]) for k, f in fn.items()}
        P["nb"] = np.array([cell[(u["fields"]["current_action"], u["fields"]["age_band"])] for u in U])
        G = {k: gaps(p, T) for k, p in P.items()}
        A = {k: (np.abs(c), np.abs(s)) for k, (c, s) in G.items()}
        for lab, ks in (("F", FEW), ("Q", ZERO)):
            G[lab] = tuple(np.mean([G[k][i] for k in ks], 0) for i in (0, 1))
            A[lab] = tuple(np.mean([A[k][i] for k in ks], 0) for i in (0, 1))
        n = np.array([len(u["ans"]) for u in U])
        two = n >= 2
        log(f"\n=== {sc}{'-unseen' if sc == 'S1' else ''}: {len(U)} situations, {two.sum()} with at least 2 stored answers; arm 2's "
            f"own weighted means: caution {est(U, T[:, 0] + T[:, 1])[0]:.3f}, stay home {est(U, T[:, 0])[0]:.3f}")
        log("| | caution gap | stay-home gap | signed caution | signed stay home | caution gap, situations with >= 2 answers | "
            "stay-home gap, same |\n|---|---|---|---|---|---|---|")
        R = {}
        for k in FEW + ["F"] + ZERO + ["Q", "nb"]:
            r = dict(cau=est(U, A[k][0]), stay=est(U, A[k][1]), scau=est(U, G[k][0]), sstay=est(U, G[k][1]),
                     cau2=est(U, A[k][0], two), stay2=est(U, A[k][1], two))
            R[k] = r
            log(f"| {NAME[k]} | " + " | ".join(f"{r[x][0]:{f}} ± {r[x][1]:.3f}" for x, f in (
                ("cau", ".3f"), ("stay", ".3f"), ("scau", "+.3f"), ("sstay", "+.3f"), ("cau2", ".3f"), ("stay2", ".3f"))) + " |")
        # noise floor: each answer against the mean of the others
        loo = np.zeros((len(U), 2))
        for j, u in enumerate(U):
            if n[j] >= 2:
                a = np.array(u["ans"], float)
                x = np.column_stack([a[:, 0] + a[:, 1], a[:, 0]])
                loo[j] = np.abs(x - (x.sum(0) - x) / (n[j] - 1)).mean(0)
        scale = np.sqrt(np.maximum(n - 1, 0)) / n
        R["floor"] = dict(cau2=est(U, loo[:, 0], two), stay2=est(U, loo[:, 1], two))
        R["perfect"] = dict(cau2=est(U, loo[:, 0] * scale, two), stay2=est(U, loo[:, 1] * scale, two))
        for k, lab in (("floor", "arm 2, one answer against the mean of its others"),
                       ("perfect", "a perfect copy against the mean of n answers (scaled)")):
            log(f"| {lab} | | | | | {R[k]['cau2'][0]:.3f} ± {R[k]['cau2'][1]:.3f} | {R[k]['stay2'][0]:.3f} ± {R[k]['stay2'][1]:.3f} |")
        D = {m: est(U, A["F"][i] - A["Q"][i]) for i, m in enumerate(("cau", "stay"))}
        Db = {m: est(U, A["F"][i] - A["nb"][i]) for i, m in enumerate(("cau", "stay"))}
        sp = {lab: [R[k]["cau"][0] for k in ks] for lab, ks in (("F", FEW), ("Q", ZERO))}
        log("few-shot minus zero-shot average (same situations): caution gap {:+.4f} ± {:.4f}; stay-home gap {:+.4f} ± {:.4f}".format(
            *D["cau"][:2], *D["stay"][:2]))
        log("few-shot average minus placebo (b)'s cells: caution gap {:+.4f} ± {:.4f}; stay-home gap {:+.4f} ± {:.4f}".format(
            *Db["cau"][:2], *Db["stay"][:2]))
        a, b = np.array(sp["F"]), np.array(sp["Q"])
        log(f"spread over the 5 rules (caution gap): few-shot {a.min():.3f}-{a.max():.3f} (SD {a.std(ddof=1):.3f}); zero-shot "
            f"{b.min():.3f}-{b.max():.3f} (SD {b.std(ddof=1):.3f}); difference of means {a.mean() - b.mean():+.3f} with SE over rules "
            f"{np.sqrt(a.var(ddof=1) / 5 + b.var(ddof=1) / 5):.3f}; few-shot rule better than zero-shot rule in "
            f"{int((a[:, None] < b[None]).sum())} of 25 pairs")
        log("caution gap by lately / age group (few-shot average, zero-shot average, placebo (b)):")
        for x in ("normal", "precautions", "stay_home", "0-3", "4-6", "7-9", "pre_death", "rising_high", "tail"):
            d = np.array([x in u["h"].split("|") for u in U])
            log(f"  {x} (n {d.sum()}): " + ", ".join(f"{est(U, A[k][0], d)[0]:.3f}" for k in ("F", "Q", "nb")))
        R.update(diff=D, diff_b=Db)
        out[sc] = R
    ok = {sc: out[sc]["diff"]["cau"][0] < -2 * out[sc]["diff"]["cau"][1] for sc in SCS}
    log(f"\nP1 (caution gap, few-shot minus zero-shot average < 0 beyond 2 SE in S1-unseen, S2, S3): {ok} -> "
        f"{'HOLDS' if all(ok.values()) else 'FAILS'}")
    out["P1"] = bool(all(ok.values()))
    dump(out, "match.json")


# ====================================================================== side check: the percent replies
def side():
    """C112's side check, information only: the 7 percent-format replies, divided by exactly 100, on score (a) only."""
    import shutil
    import step17_pilot3 as s17
    log = Tee("side.log")
    log(f"C112 side check - INFORMATION ONLY, never part of the main result. Main rules frozen: {check_frozen()}")
    g5, pts, _ = s17.arm3_checker()
    load0 = g5.load
    g5.load = lambda code: (lambda f: lambda p: {k: v / 100 for k, v in f(p).items()})(load0(code))
    os.makedirs(PDIR, exist_ok=True)
    att = {f"rule_{e['rule']}_attempt_{e['attempt']}": e for e in json.load(open(os.path.join(s39.GEN_DIR, "run.json")))["attempts"]}
    man = []
    for nm in PERCENT:
        src = os.path.join(s39.GEN_DIR, "staged", f"rejected_{nm}_reply.txt")
        code = g5.extract_code(s39.read(src))
        assert sha(code) == att[nm]["code_sha256"] and sha(s39.read(src)) == att[nm]["reply_sha256"]
        ok, chk = g5.mechanical_checks(code, pts)
        log(f"{nm}: request {att[nm]['i']}, code SHA-256 {sha(code)}; all A53 checks after dividing by exactly 100: "
            f"{'PASS' if ok else 'FAIL ' + str(chk)}")
        shutil.copyfile(src, os.path.join(PDIR, f"{nm}_reply.txt"))
        with open(os.path.join(PDIR, f"{nm}.py"), "w", encoding="utf-8", newline="") as f:
            f.write(code)
        man.append(dict(name=nm, request=att[nm]["i"], code_sha256=sha(code), reply_sha256=att[nm]["reply_sha256"], passes=ok))
    with open(os.path.join(PDIR, "manifest.json"), "w", encoding="utf-8", newline="") as f:
        json.dump(dict(note="C112 side check, information only: rejected replies that return percents. The code is unchanged; the "
                            "scorer divides by 100. Not few-shot rules of the variant.", replies=man), f, indent=2)
    keep = [m["name"] for m in man if m["passes"]]
    S, out = load_samples(), {}
    pf = {nm: g5.load(s39.read(os.path.join(PDIR, f"{nm}.py"))) for nm in keep}
    fw = {k: rule(k) for k in FEW}
    for sc in SCS:
        U = S[sc]
        T = targets(U)
        A = {k: [np.abs(x) for x in gaps(np.array([probs(f, u["fields"]) for u in U]), T)] for k, f in {**pf, **fw}.items()}
        av = {lab: [np.mean([A[k][i] for k in ks], 0) for i in (0, 1)] for lab, ks in (("percent", keep), ("main", FEW))}
        log(f"\n=== {sc}: caution gap / stay-home gap")
        for k in keep:
            log(f"  {k}: {est(U, A[k][0])[0]:.3f} ± {est(U, A[k][0])[1]:.3f} / {est(U, A[k][1])[0]:.3f} ± {est(U, A[k][1])[1]:.3f}")
        p, m = ([est(U, A[k][0])[0] for k in ks] for ks in (keep, FEW))
        d = [est(U, av["percent"][i] - av["main"][i]) for i in (0, 1)]
        log(f"  average of the {len(keep)} percent replies {np.mean(p):.3f} (range {min(p):.3f}-{max(p):.3f}) / "
            f"{est(U, av['percent'][1])[0]:.3f}; the 5 main rules {np.mean(m):.3f} (range {min(m):.3f}-{max(m):.3f}) / "
            f"{est(U, av['main'][1])[0]:.3f}")
        log(f"  percent minus main: caution gap {d[0][0]:+.4f} ± {d[0][1]:.4f}; stay-home gap {d[1][0]:+.4f} ± {d[1][1]:.4f}; SE over "
            f"rules (caution gap) {np.sqrt(np.var(p, ddof=1) / len(p) + np.var(m, ddof=1) / 5):.3f}")
        out[sc] = dict(percent=p, main=m, diff=d)
    dump(out, "side.json")


# ====================================================================== (b) one-fact profile; (d) zero-death values
def _zero(k):
    from population import build_population
    from step30_free_batch2 import careful, perc
    pop, f, row = build_population(N=15000, seed=0), rule(k), {}
    tr = list(zip(pop.age_band, pop.vulnerability, pop.occupation_flex, pop.response_efficacy))
    for act in ("normal", "precautions", "stay_home"):
        for n in (1.0, 0.9, 0.7, 0.5):
            o = [f(perc(10, n, act, *x)) for x in tr]
            row[f"{act}|{n}"] = (float(np.mean([careful(x) for x in o])), float(np.mean([x["stay_home"] for x in o])))
    base = [careful(f(perc(10, 0.9, "normal", *x))) for x in tr[::50]]
    row["day"] = {d: float(np.max(np.abs(np.array([careful(f(perc(d, 0.9, "normal", *x))) for x in tr[::50]]) - base)))
                  for d in (0, 3, 30, 60, 300)}
    return k, row


def profile():
    log = Tee("profile.log")
    log(f"C112 (b) - C100's one-fact situations. EXPLORATORY. Few-shot rules {check_frozen()}. One evaluation per situation, no SE.")
    of = os.path.join(ROOT, "results", "onefact")
    D, A, Q = (json.load(open(os.path.join(of, f))) for f in ("design.json", "arms13.json", "report.json"))
    sits = {s["id"]: s for s in D["situations"]}
    V = {k: {i: probs(f, s["fields"]) for i, s in sits.items()} for k, f in ((k, rule(k)) for k in FEW + ZERO)}
    same = all(abs((1.0 - V[k][i][2]) - A[k][i]["caution"]) == 0 for k in ZERO for i in sits)
    log(f"CHECK the zero-shot rules reproduce C100's stored values exactly ({len(sits)} distinct prompts x 5): {same}")
    if not same:
        sys.exit(1)
    cau = {k: {i: 1.0 - v[2] for i, v in d.items()} for k, d in V.items()}
    B, out = list(D["levels"]), {}
    facts = list(dict.fromkeys(f for b in B for f in D["levels"][b]))
    eff = {}
    for fact in facts:
        for b in B:
            if fact not in D["levels"][b]:
                continue
            ids = [i for _, i in D["levels"][b][fact]]
            fl = Q[f"{b}|qwen3.8-flash"].get(fact)
            if fact == "day_early" or fl is None:
                continue
            for k in FEW + ZERO:
                v = [cau[k][i] for i in ids]
                eff[(fact, b, k)] = (max(v) - min(v), v[-1] - v[0])
            eff[(fact, b, "flash")] = (fl["eff"], fl["signed"], fl["se"], fl["signed_se"])
    log("\nEffect on caution: highest minus lowest level; each cell is the range over C100's bases (last minus first, signed, "
        "in brackets)")
    log("| fact | flash | " + " | ".join(NAME[k] for k in FEW) + " | few-shot mean | zero-shot mean | zero-shot range over rules |\n"
        + "|---" * 10 + "|")
    for fact in facts:
        bs = [b for b in B if (fact, b, "flash") in eff]
        if not bs:
            continue

        def cell(k):
            e, s = [eff[(fact, b, k)][0] for b in bs], [eff[(fact, b, k)][1] for b in bs]
            return f"{min(e):.2f}–{max(e):.2f} ({min(s):+.2f} to {max(s):+.2f})"
        mf, mq = (np.mean([eff[(fact, b, k)][0] for b in bs for k in ks]) for ks in (FEW, ZERO))
        zq = [np.mean([eff[(fact, b, k)][0] for b in bs]) for k in ZERO]
        log(f"| {fact} | {cell('flash')} | " + " | ".join(cell(k) for k in FEW) + f" | {mf:.3f} | {mq:.3f} | {min(zq):.2f}–{max(zq):.2f} |")
        out[fact] = {f"{b}|{k}": eff[(fact, b, k)] for b in bs for k in FEW + ZERO + ["flash"]}
    log("\nP2: caution at x past-week deaths minus caution at 0")
    res = {}
    for hi, lab in ((25, "P2's reading"), (5, "second comparison (note of 19 Dec)"), (2, "information, inside the examples' range")):
        log(f"--- 0 to {hi} ({lab}); signed per rule; mean of absolute values\n| base | few-shot 1–5 | mean abs | zero-shot 1–5 | mean abs "
            "| flash | few-shot smaller |\n|---|---|---|---|---|---|---|")
        res[hi] = {}
        for b in B:
            L = {lv: i for lv, i in D["levels"][b]["past_week"]}
            d = {k: cau[k][L[hi]] - cau[k][L[0]] for k in FEW + ZERO}
            m = {lv: (x, se) for lv, x, se in Q[f"{b}|qwen3.8-flash"]["past_week"]["means"]}
            fl = m[hi][0] - m[0][0], float(np.hypot(m[hi][1], m[0][1]))
            f, q = (float(np.mean([abs(d[k]) for k in ks])) for ks in (FEW, ZERO))
            res[hi][b] = dict(few=[d[k] for k in FEW], zero=[d[k] for k in ZERO], few_mean=f, zero_mean=q, flash=fl)
            log(f"| {b} | " + " / ".join(f"{d[k]:+.3f}" for k in FEW) + f" | {f:.3f} | " + " / ".join(f"{d[k]:+.3f}" for k in ZERO)
                + f" | {q:.3f} | {fl[0]:+.3f} ± {fl[1]:.3f} | {f < q} |")
        ok = all(v["few_mean"] < v["zero_mean"] for v in res[hi].values())
        log(f"smaller for few-shot in all four bases: {ok}" + (f" -> P2 {'HOLDS' if ok else 'FAILS'}" if hi == 25 else ""))
    out["deaths"] = res
    log("\n(d) C94's values at zero deaths: mean chance of stay home + precautions over all 15,000 agents, day 10 (stay home in "
        "brackets)")
    with mp.Pool(5) as p:
        Z = dict(p.map(_zero, FEW, chunksize=1))
    log("| rule | from normal at 100 / 90 / 70 / 50% normal | from precautions | from stay home | largest change with the day "
        "(0, 3, 30, 60, 300 against 10) |\n|---|---|---|---|---|")
    for k in FEW:
        log(f"| {NAME[k]} | " + " | ".join(" / ".join(f"{Z[k][f'{a}|{n}'][0]:.3f} ({Z[k][f'{a}|{n}'][1]:.3f})" for n in (
            1.0, 0.9, 0.7, 0.5)) for a in ("normal", "precautions", "stay_home")) + f" | {max(Z[k]['day'].values()):.3f} |")
    out["zero"] = Z
    dump(out, "profile.json")


# ====================================================================== (c) epidemic runs
def runs():
    log, t0 = Tee("runs.log"), time.time()
    log(f"C112 (c): 150 runs, few-shot rules {check_frozen()}, S1-S3, seeds 0-9, C66's world; 8 workers")
    assert not os.path.exists(RUNS), "runs.npz exists"
    tt = [(k, sc, s) for sc in SCS for k in FEW for s in SEEDS10]
    arr, sec = {}, []
    with mp.Pool(s39.WORKERS) as p:
        for t, rec, dt in p.imap_unordered(s39._run, tt):
            arr.update({f"{t[0]}|{t[1]}|{t[2]}#{f}": v for f, v in rec.items()})
            sec.append(dt)
            if len(sec) % 25 == 0:
                log(f"  {len(sec)}/{len(tt)} ({(time.time() - t0) / 60:.1f} min)")
    np.savez_compressed(RUNS, **arr)
    log(f"{len(tt)} runs, {np.sum(sec) / 60:.0f} CPU-min, {(time.time() - t0) / 60:.1f} min")


MEAS = (("peak_red", "peak reduction", ".3f"), ("final_S", "final S", ".4f"), ("stretch", "stretch", ".2f"),
        ("e24_28", "E24 28-day", "+.3f"), ("e24_7", "E24 7-day", "+.3f"), ("mean_caution", "mean caution", ".3f"))
FIELDS = ("caution", "stay_share", "deaths", "awareness_signal", "exposed", "prevalence", "S", "incidence")


def _get(kind, sc, seeds):
    import step29_free_batch1 as s29
    s29.A2S3 = True                                  # arm 2's S3 runs finished on 18 Dec 2026
    if kind[0] == "f":
        z = np.load(RUNS)
        return {f: np.array([z[f"{kind}|{sc}|{s}#{f}"] for s in seeds]) for f in FIELDS}
    D = s29.Data()
    want = ("prevalence", "incidence", "S") if kind == "ctrl" else [f for f in FIELDS if (kind, f) != ("arm1", "stay_share")]
    R = {f: D.get(kind, f, sc, seeds) for f in want}
    if kind == "arm1":
        R["stay_share"] = np.zeros_like(R["caution"])           # arm 1 never stays home; C55's cache does not store it
    return R


def _measure(task):
    import step19_arm3_qwen as s19
    if sys.modules.get("qwen_client", 1) is None:    # step37 imports the module only to disable it; openai stays blocked
        del sys.modules["qwen_client"]
    import step37_batch6 as s37
    kind, sc = task
    seeds = SEEDS3 if kind == "arm2" else SEEDS10
    R, C = _get(kind, sc, seeds), _get("ctrl", sc, seeds)
    with warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore")
        M = s37._t1_measures(R, C)
        M["stretch"] = s19.per_run(lambda k, f: R[f], kind, lambda f: C[f])["stretch"]
    M["active"] = [s for s, e, i in zip(seeds, R["exposed"], R["prevalence"]) if e[-1] + i[-1] > 0]
    M["max_stay"] = float(np.nanmax(R["stay_share"]))
    return task, M


def report():
    log = Tee("report.log")
    log(f"C112 (c) - epidemic runs. EXPLORATORY. N = 15,000. Few-shot rules {check_frozen()}. Seeds 0-9 (arm 2: 0-2). Mean ± SE; "
        "stretch is the mean of per-run ratios; T = TRUNCATED (A35).")
    kinds = FEW + ZERO + ["arm1", "nb", "arm2"]
    with mp.Pool(s39.WORKERS) as p:
        M = dict(p.map(_measure, [(k, sc) for sc in SCS for k in kinds], chunksize=1))
    old = json.load(open(os.path.join(ROOT, "results", "free_batch1", "s4_sweep.json")))["scores"]
    chk = all(M[(k, sc)][m].mean() == old[f"{k}|{sc}|0.3"][m][0] for k in ZERO for sc in SCS for m in ("peak_red", "final_S",
              "stretch")) and all(M[(k, sc)][f"e26_{w}"]["all_rev"] == old[f"{k}|{sc}|0.3"][f"e26_{w}"][1]
                                  for k in ZERO for sc in SCS for w in ("28", "7"))
    log(f"CHECK the zero-shot rows equal C93's stored values at p = 0.3 (peak reduction, final S, stretch, E26 counts): {chk}")
    out = dict(measures={}, pairs={}, pred={})
    avg = {}
    for sc in SCS:
        log(f"\n=== {sc}\n| | " + " | ".join(l for _, l, _ in MEAS) + " | E26 28-day | E26 7-day | active d600 | max stay-home share |\n"
            + "|---" * 11 + "|")
        for k in kinds:
            m = M[(k, sc)]
            tr = "T " if m["active"] else ""

            def c(key, f):
                a, se, n = ms(m[key])
                nn = len(m["final_S"])
                return f"{tr if key == 'stretch' else ''}{a:{f}} ± {se:{f.replace('+', '')}}" + (f" (n {n})" if n != nn else "")
            e = {w: m[f"e26_{w}"] for w in ("28", "7")}
            log(f"| {NAME[k]} | " + " | ".join(c(key, f) for key, _, f in MEAS) + " | " + " | ".join(
                f"{e[w]['verdict_rev']} {e[w]['all_rev']}/{e[w]['n']} ({e[w]['pass_iL']}/{e[w]['pass_ii']}/{e[w]['pass_iii']})"
                for w in ("28", "7")) + f" | {len(m['active'])}/{len(m['final_S'])} {m['active'] or ''} | {m['max_stay']:.3f} |")
            out["measures"][f"{k}|{sc}"] = {**{key: m[key].tolist() for key, _, _ in MEAS}, "active": m["active"],
                                            "e26_28": e["28"], "e26_7": e["7"], "max_stay": m["max_stay"]}
        for lab, ks in (("F", FEW), ("Q", ZERO)):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                avg[(lab, sc)] = {key: np.nanmean([M[(k, sc)][key] for k in ks], 0) for key, _, _ in MEAS}
            rm = {key: [ms(M[(k, sc)][key])[0] for k in ks] for key, _, _ in MEAS}
            log(f"| {NAME[lab]}; range over the 5 rules | " + " | ".join(
                f"{np.mean(rm[key]):{f}} ({min(rm[key]):{f}} to {max(rm[key]):{f}})" for key, _, f in MEAS) + " | | | | |")
            out["measures"][f"{lab}|{sc}"] = rm

    def pairs(x, y, sc, n, gx, gy):
        r = {}
        for key, _, _ in MEAS:
            r[key] = grade(gx[key][:n] - gy[key][:n])
        out["pairs"][f"{x}-{y}|{sc}"] = r
        return f"| {NAME[x]} − {NAME[y]} (n {n}) | " + " | ".join(
            f"{r[key]['mean']:{'+' + f.replace('+', '')}} ± {r[key]['se']:{f.replace('+', '')}}, {r[key]['t']:.1f} {r[key]['g']}"
            + (f" (n {r[key]['n']})" if r[key]["n"] != n else "") for key, _, f in MEAS) + " |"
    for sc in SCS:
        log(f"\nPAIRED, {sc} (mean ± SE, |mean|/SE, grade: N no evidence, W weak, C clear)\n| | " + " | ".join(l for _, l, _ in MEAS)
            + " |\n" + "|---" * 7 + "|")
        log(pairs("F", "Q", sc, 10, avg[("F", sc)], avg[("Q", sc)]))
        for x in ("F", "Q"):
            log(pairs(x, "arm2", sc, 3, avg[(x, sc)], M[("arm2", sc)]))
        for y, n in (("arm2", 3), ("arm1", 10), ("nb", 10)):
            for k in FEW:
                log(pairs(k, y, sc, n, M[(k, sc)], M[(y, sc)]))
    # predictions
    pk = {lab: [100 * ms(M[(k, "S1")]["peak_red"])[0] for k in ks] for lab, ks in (("F", FEW), ("Q", ZERO))}
    p3 = {lab: max(v) - min(v) for lab, v in pk.items()}
    sd = {lab: float(np.std(v, ddof=1)) for lab, v in pk.items()}
    a2 = 100 * M[("arm2", "S1")]["peak_red"].mean()
    log(f"\nPREDICTIONS. S1 peak reduction per rule (%), seeds 0-9: few-shot {[round(v, 1) for v in pk['F']]}, zero-shot "
        f"{[round(v, 1) for v in pk['Q']]}; arm 2 {a2:.1f} (seeds 0-2)")
    log(f"P3: range over rules few-shot {p3['F']:.1f} points (SD {sd['F']:.1f}), zero-shot {p3['Q']:.1f} (SD {sd['Q']:.1f}) -> "
        f"{'HOLDS' if p3['F'] < p3['Q'] else 'FAILS'}")
    dist = {lab: abs(np.mean(v) - ARM2_PEAK) for lab, v in pk.items()}
    p3s = {lab: [100 * M[(k, "S1")]["peak_red"][:3].mean() for k in ks] for lab, ks in (("F", FEW), ("Q", ZERO))}
    log(f"P4: mean few-shot {np.mean(pk['F']):.1f}% ({dist['F']:.1f} points from {ARM2_PEAK}), zero-shot {np.mean(pk['Q']):.1f}% "
        f"({dist['Q']:.1f}) -> {'HOLDS' if dist['F'] < dist['Q'] else 'FAILS'}; information, seeds 0-2: {np.mean(p3s['F']):.1f}% "
        f"({abs(np.mean(p3s['F']) - ARM2_PEAK):.1f}) and {np.mean(p3s['Q']):.1f}% ({abs(np.mean(p3s['Q']) - ARM2_PEAK):.1f})")
    out["pred"] = dict(peak=pk, range=p3, sd=sd, dist=dist, seeds3=p3s)
    log("A35: TRUNCATED configs: " + (", ".join(f"{NAME[k]} {sc} (seeds {M[(k, sc)]['active']})" for sc in SCS for k in kinds
                                                if M[(k, sc)]["active"]) or "none"))
    dump(out, "report.json")
