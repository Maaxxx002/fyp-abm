"""
Step 26 (register C85-C87): three free analyses for the methods chapter. NO API CALLS: the Qwen client and
the OpenAI SDK are blocked from import below, so no key can be read.

  --panel   C85  A75 panel: arms 1 and 3 on arm 2's fixed situations (the 14 A62 situations and the 20
                 repeat-pilot situations = the 34 C84 prompts). The 5 frozen Qwen v2 rules (hash checked) and
                 arm 1 (CBF) put on a per-decision scale: (a) one-day switching probability (scored),
                 (b) the same over 1/p days and (c) the settled share (information). A62 checks (i)-(iv) as
                 C59/C63, every pass marked strict or tie; D0 -> D125 caution change beside flash and max (C84).
  --passb   C86  pass mark (b) (A31) for arm 1 at N = 15,000 with the 7-day signal: S1-S3, 900 days, seeds 0-29
                 as a screen, seeds 30-89 for any scenario above 6%; DDE reference with a 7-day window.
  --e26     C87  E24 and E26 (C50 version) against the 28-day and the 7-day death signal, from stored series,
                 every arm and scenario, the C74 stand-ins and the C50 known cases (plus C54).

Usage:  py -3.14 experiments/step26_methods.py --panel | --passb | --e26
"""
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
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
OUT = os.path.join(ROOT, "results", "methods")
P_REASK = 0.3                            # A41 (provisional, unsourced): only for C85's information version (b)
TIE_TOL = 1e-12                          # C85: |difference| <= 1e-12 counts as a tie (float noise), as written in C85


class Tee:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        print(s)
        self.f.write(s + "\n")
        self.f.flush()


# ====================================================================== C85: the A75 panel
def situations():
    import step17_pilot3 as s17
    a62 = [dict(s, set="a62") for s in s17.load_situations(s17.A62_FILE, s17.A62_SHA)]
    rep = [dict(s, set="repeat") for s in s17.load_situations(s17.REP_FILE, s17.REP_SHA)]
    return a62 + rep


def arm1_probs(f, version):
    """CBF (shared_world.CBFArm1's parameters and rates) on one situation; None if CBF has no such state.
    a = beta_B (1 - exp(-gamma_beh D)), m = mu_B n (per day); D = deaths_7day_mean (the world's awareness signal),
    n = social_norm (A44: CBF's relaxation term). (a) one day, (b) 1/p days: from normal P(precautions) =
    1 - exp(-a T); from precautions P(precautions) = exp(-m T). (c) settled share a / (a + m), any state."""
    from shared_world import CBFArm1
    cb = CBFArm1()
    act = f["current_action"]
    if act == "stay_home":
        return None
    a = cb.beta_B * (1.0 - math.exp(-cb.gamma_beh * f["deaths_7day_mean"]))
    m = cb.mu_B * f["social_norm"]
    if version in ("a", "b"):
        T = 1.0 if version == "a" else 1.0 / P_REASK
        pc = 1.0 - math.exp(-a * T) if act == "normal" else math.exp(-m * T)
    else:
        pc = a / (a + m)
    return dict(stay_home=0.0, precautions=pc, normal=1.0 - pc)


def arm1_end_of_day(f):
    """Information (Max's remark on (a)): the two-state chain started in normal, P(careful) at the end of one day."""
    from shared_world import CBFArm1
    cb = CBFArm1()
    a = cb.beta_B * (1.0 - math.exp(-cb.gamma_beh * f["deaths_7day_mean"]))
    m = cb.mu_B * f["social_norm"]
    return a / (a + m) * (1.0 - math.exp(-(a + m)))


def valid(o):
    """A53 (2): three probabilities, finite, >= 0, summing to 1 (within 1e-9)."""
    if not isinstance(o, dict) or set(o) != {"stay_home", "precautions", "normal"}:
        return False
    v = [o["stay_home"], o["precautions"], o["normal"]]
    return all(isinstance(x, (int, float)) and math.isfinite(x) and x >= 0 for x in v) and abs(sum(v) - 1) <= 1e-9


def mark(d, strict_only=False):
    if abs(d) <= TIE_TOL:
        return "tie (FAIL)" if strict_only else "tie"
    return "strict" if d > 0 else "FAIL"


def checks(c):
    """C59 (i)-(iii) on caution c (dict situation id -> c), every comparison marked strict / tie / FAIL."""
    import step17_pilot3 as s17
    out = {}
    for b in (2, 8):
        d = c[f"D125_b{b}"] - c[f"D0_b{b}"]
        out[f"(i) D125 - D0, band {b}"] = dict(diff=d, mark=mark(d, strict_only=True))
    for h in s17.HISTS:
        d = c[f"{h}_b8"] - c[f"{h}_b2"]
        out[f"(ii) band 8 - band 2, {h}"] = dict(diff=d, mark=mark(d))
    for b in (2, 8):
        d = c[f"Trise_b{b}"] - c[f"Tfall_b{b}"]
        out[f"(iii) Trise - Tfall, band {b}"] = dict(diff=d, mark=mark(d))
    v = {}
    for k in ("(i)", "(ii)", "(iii)"):
        ms = [x["mark"] for n, x in out.items() if n.startswith(k + " ")]
        ok = all(m_ in ("strict", "tie") for m_ in ms)
        v[k] = dict(passes=ok, n=len(ms), strict=ms.count("strict"), tie=sum(m_.startswith("tie") for m_ in ms),
                    fail=sum("FAIL" in m_ for m_ in ms))
    return out, v


def panel():
    import arm3
    log = Tee(os.path.join(OUT, "c85.log"))
    sits = situations()
    ids = [s["id"] for s in sits]
    a62 = [s["id"] for s in sits if s["set"] == "a62"]
    man = json.load(open(os.path.join(arm3.RULE_DIR_QWEN_V2, "manifest.json"), encoding="utf-8"))
    rules = {r["rule"]: arm3.load_rule(r["rule"], arm3.RULE_DIR_QWEN_V2) for r in man["rules"]}   # hash checked
    from perception import PerceptionV2
    funcs, probs, ok = {}, {}, {}
    for k, f in rules.items():
        funcs[f"rule {k}"] = lambda fields, f=f: f(PerceptionV2(**fields))
    for ver in ("a", "b", "c"):
        funcs[f"arm 1 ({ver})"] = lambda fields, ver=ver: arm1_probs(fields, ver)
    for name, fn in funcs.items():
        probs[name], ok[name] = {}, {}
        for s in sits:
            try:
                o = fn(dict(s["fields"]))
                probs[name][s["id"]] = None if o is None else {k: float(o[k]) for k in ("stay_home", "precautions", "normal")}
                ok[name][s["id"]] = None if o is None else valid(o)
            except Exception as e:                                       # (iv): an error is a failure
                probs[name][s["id"]], ok[name][s["id"]] = None, f"error: {type(e).__name__}: {e}"
    cau = {n: {i: (None if p is None else 1.0 - p["normal"]) for i, p in probs[n].items()} for n in funcs}
    log("C85 — A75 PANEL: arms 1 and 3 on arm 2's fixed situations. No API calls (client import blocked).")
    log(f"34 situations ({len(a62)} A62 + {len(ids) - len(a62)} repeat-pilot), both files hash checked and every prompt "
        "re-rendered from its fields (step17.load_situations); 5 frozen Qwen v2 rules, code hashes checked (arm3.load_rule).")
    log("Arms 1 and 3 are deterministic: ONE evaluation per situation, no repeats, no SE. Caution c = 1 - P(normal).")
    log("Arm 1 (CBF): (a) one-day switching probability [SCORED]; (b) over 1/p = 3.33 days; (c) settled share a/(a+m) "
        "[information]. Arm 1 is '-' on situations starting from stay home (CBF has no such state). Arm 1's numbers are a "
        "different quantity from arms 2-3's stated shares: compare arm 1 with arms 2 and 3 by DIRECTION only.\n")

    # ---- (iv)
    log("(iv) validity (A53 (2): three probabilities, finite, >= 0, sum 1 within 1e-9; an error fails):")
    for n in funcs:
        vals = [v for v in ok[n].values() if v is not None]
        errs = [f"{i}: {v}" for i, v in ok[n].items() if isinstance(v, str)]
        na = sum(v is None for v in ok[n].values())
        log(f"  {n}: valid on {sum(v is True for v in vals)}/{len(vals)} defined situations (A62: "
            f"{sum(ok[n][i] is True for i in a62)}/14); not defined {na}; errors {errs}")
    # ---- (i)-(iii)
    import step17_pilot3 as s17
    fl = json.load(open(os.path.join(ROOT, "results", "pilot", "step3a_rescore", "scores.json")))
    mx = json.load(open(os.path.join(ROOT, "results", "model_compare", "scores.json")))
    res = dict(probs=probs, valid=ok, caution=cau, checks={}, verdicts={})
    log("\n(i)-(iii), C59/C63 definitions on the 14 A62 situations; each comparison: difference, then strict / tie "
        f"(|difference| <= {TIE_TOL:g}) / FAIL ((i) needs strict). Arm 2 = C63 (qwen3.8-flash, 20 repeats, mean (SE)).")
    names = [f"rule {k}" for k in rules] + ["arm 1 (a)", "arm 1 (b)", "arm 1 (c)"]
    for n in names:
        res["checks"][n], res["verdicts"][n] = checks({i: cau[n][i] for i in a62})
    for comp in s17.comparisons():
        x, y = s17.comparisons()[comp]
        dfl = fl["differences"][comp]
        line = " | ".join(f"{n.replace('rule ', 'r')} {res['checks'][n][comp]['diff']:+.4f} {res['checks'][n][comp]['mark']}"
                          for n in names if not n.endswith("(b)") and not n.endswith("(c)"))
        log(f"  {comp:28s} {line} || flash {dfl['diff']:+.3f} ({dfl['se']:.3f})")
    log("  verdicts (passes: strict / tie / FAIL comparisons):")
    for n in names:
        v = res["verdicts"][n]
        allok = all(v[k]["passes"] for k in v) and all(ok[n][i] is True for i in a62)
        log(f"    {n:10s} " + "; ".join(f"{k} {'PASS' if v[k]['passes'] else 'FAIL'} ({v[k]['strict']}/{v[k]['tie']}/{v[k]['fail']})"
                                     for k in v) + f"; (iv) {'PASS' if all(ok[n][i] is True for i in a62) else 'FAIL'}; all four: "
            f"{'PASS' if allok else 'FAIL'}")
    cr = fl["criteria"]
    log(f"    arm 2 (C63, flash): (i) {'PASS' if cr['i'] else 'FAIL'}; (ii) {'PASS' if cr['ii'] else 'FAIL'} "
        f"({cr['ii_count']}/7); (iii) {'PASS' if cr['iii'] else 'FAIL'}; (iv) {'PASS' if cr['iv'] else 'FAIL'}; all four "
        f"{'PASS' if cr['all_pass'] else 'FAIL'}")
    same = all(res["verdicts"]["arm 1 (a)"][k]["passes"] == res["verdicts"][f"arm 1 ({v_})"][k]["passes"]
               for v_ in ("b", "c") for k in ("(i)", "(ii)", "(iii)"))
    log(f"  Arm 1: the (i)-(iii) verdicts are the same under (a), (b) and (c): {same}")
    res["arm1_same_verdicts"] = same
    eod = {i: arm1_end_of_day(next(s for s in sits if s["id"] == i)["fields"]) for i in ("D125_b2", "D125_b8")}
    log("  Information (Max's remark on (a)): at D125, (a) = chance of at least one switch in the day; P(careful at the "
        "end of the day) is lower by " + ", ".join(f"{i} {cau['arm 1 (a)'][i] - eod[i]:.5f}" for i in eod))
    res["end_of_day_D125"] = eod
    # ---- D0 -> D125
    log("\nCaution change D0 -> D125 per band (c(D125) - c(D0)); arm 1 by direction only:")
    res["d125"] = {}
    for b in (2, 8):
        comp = f"(i) D125 - D0, band {b}"
        row = {n: res["checks"][n][comp]["diff"] for n in names}
        row["flash"] = fl["differences"][comp]
        row["max"] = {k: mx["a62_effects"]["qwen3.8-max"][comp][k] for k in ("diff", "se")}
        res["d125"][b] = row
        log(f"  band {b}: " + " | ".join(f"{n} {row[n]:+.4f}" for n in names) + f" || flash {row['flash']['diff']:+.3f} "
            f"({row['flash']['se']:.3f}) | max {row['max']['diff']:+.3f} ({row['max']['se']:.3f})")
    # ---- per situation
    fpp, mpp = mx["per_prompt"]["qwen3.8-flash"], mx["per_prompt"]["qwen3.8-max"]
    log("\nPer situation, caution c = 1 - P(normal) [P(stay home)] for rules 1-5; arm 2's mean caution (C84: flash 20, "
        "max 10 repeats):")
    for i in ids:
        log(f"  {i:9s} " + " ".join(f"{cau[f'rule {k}'][i]:.3f} [{probs[f'rule {k}'][i]['stay_home']:.3f}]" for k in rules)
            + f" || flash {fpp[i]['mC']:.3f} max {mpp[i]['mC']:.3f}")
    log("\nPer situation, arm 1 (CBF; P(stay home) = 0 always): current action | c under (a) | (b) | (c):")
    for i in ids:
        s = next(x for x in sits if x["id"] == i)
        f_ = s["fields"]
        cs = [cau[f"arm 1 ({v_})"][i] for v_ in "abc"]
        log(f"  {i:9s} {f_['current_action']:11s} D {f_['deaths_7day_mean']:.4f} norm {f_['social_norm']:.4f} | "
            + (" | ".join(f"{x:.4f}" for x in cs) if cs[0] is not None else "- | - | -"))
    json.dump(res, open(os.path.join(OUT, "c85.json"), "w"), indent=1)
    log(f"\nwritten {os.path.join(OUT, 'c85.json')}")


# ====================================================================== C86: pass mark (b), arm 1, N = 15,000, 7-day
N15 = 15_000
SCEN = {"S1": dict(R0=3.0, T_H=14.0), "S2": dict(R0=2.0, T_H=14.0), "S3": dict(R0=3.0, T_H=28.0)}   # = step12.SCEN
DAYS_B = 900                             # A32: the DDE-comparison convention
SEEDS_SCREEN, SEEDS_EXTRA = range(30), range(30, 90)
_POP = {}


def passb_run(task):
    sc, seed = task
    from population import build_population
    from shared_world import run_shared_world, CBFArm1
    if N15 not in _POP:
        _POP[N15] = build_population(N=N15, seed=0)
    t0 = time.time()
    o = run_shared_world(N=N15, seed=seed, decision=CBFArm1(), days=DAYS_B, f_D=_POP[N15].vulnerability, window=7,
                         detection_rate=0.7, **SCEN[sc])
    rec = {k: np.asarray(o[k], float) for k in ("incidence", "prevalence", "exposed", "S", "recovered", "deaths")}
    return task, rec, time.time() - t0


def dde_refs():
    """C18/C23's DDE (cbf_real_mechanism_test.ode_final_S) with a 7-day window: CBF's own parameters, r = the
    shared world's precaution multiplier, detection 0.7, f_D = the frozen N = 15,000 population's mean per-agent f_D,
    N = 15,000, R0 / T_H per scenario. 'continuous' = the reference; 'daily' = diagnostic (C23)."""
    import cbf_real_mechanism_test as crm
    from population import build_population
    from shared_world import CBFArm1, PRECAUTION_MULTIPLIER
    cb = CBFArm1()
    fD = float(build_population(N=N15, seed=0).vulnerability.mean())
    out = dict(f_D=fD)
    s0, _ = crm.ode_final_S(N=100_000, beta_B=0.0, days=900, window=7)
    out["sanity_beta0"] = s0
    for sc, p in SCEN.items():
        for upd in ("continuous", "daily"):
            for days in (DAYS_B, 600):
                out[f"{sc}|{upd}|{days}"] = crm.ode_final_S(
                    N=N15, beta_B=cb.beta_B, mu_B=cb.mu_B, r_factor=PRECAUTION_MULTIPLIER, gamma_beh=cb.gamma_beh,
                    window=7, days=days, f_D=fD, detection_rate=0.7, signal_update=upd, R0=p["R0"], T_H=p["T_H"])[0]
    return out


def a31(x, ref):
    x = np.asarray(x, float)
    m, se = float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))
    rel, gap = abs(m - ref) / ref, (m - ref) / se
    return dict(n=len(x), mean=m, sem=se, rel=rel, gap=gap)


def passb():
    log = Tee(os.path.join(OUT, "c86.log"))
    log("C86 — PASS MARK (b) (A31), arm 1 (CBF), N = 15,000, 7-day signal of 70%-reported deaths, per-agent f_D, "
        f"{DAYS_B} days (A32). No API calls.")
    t0 = time.time()
    ref = dde_refs()
    log(f"DDE check, behaviour off (beta_B 0), window 7, N 100,000, 900 days: final S {ref['sanity_beta0']:.5f} (Test 1 "
        f"0.05952; {abs(ref['sanity_beta0'] - 0.05952) / 0.05952 * 100:.4f}%). f_D in the DDE = the frozen population's mean "
        f"per-agent f_D {ref['f_D']:.6f}. ({time.time() - t0:.1f} s)")
    c55 = np.load(os.path.join(ROOT, "results", "step7", "step12_runs.npz"))
    runs = {}

    def simulate(tasks):
        t1 = time.time()
        with mp.Pool(10) as pool:
            for task, rec, dt in pool.imap_unordered(passb_run, tasks):
                runs[task] = rec
        log(f"  {len(tasks)} runs in {time.time() - t1:.1f} s (10 workers)")
    simulate([(sc, s) for sc in SCEN for s in SEEDS_SCREEN])
    same = {sc: all(np.array_equal(runs[(sc, s)][k][:600], c55[f"arm1|arm1|{sc}|{s}#{k}"]) for s in range(10)
                    for k in ("incidence", "prevalence", "exposed", "S", "recovered", "deaths")) for sc in SCEN}
    log(f"  days 0-599 of seeds 0-9 bit-identical to C55's stored arm-1 runs: {same}")
    res = dict(dde=ref, verdicts={}, identical_c55=same)
    log("\nA31: relative error = |ABM mean final S - DDE| / DDE; gap = (ABM mean - DDE) / SEM (SEM = SD/sqrt(n)). "
        "n = 30 screen: <= 6% PASS, else seeds 30-89; n = 90 verdict: FAIL only if > 6% AND |gap| > 2 SEM.")
    for sc in SCEN:
        dde = ref[f"{sc}|continuous|{DAYS_B}"]
        r30 = a31([runs[(sc, s)]["S"][-1] for s in SEEDS_SCREEN], dde)
        rows = [("30", r30)]
        if r30["rel"] > 0.06:
            simulate([(sc, s) for s in SEEDS_EXTRA])
            r90 = a31([runs[(sc, s)]["S"][-1] for s in list(SEEDS_SCREEN) + list(SEEDS_EXTRA)], dde)
            rows.append(("90", r90))
            verdict = "FAIL" if (r90["rel"] > 0.06 and abs(r90["gap"]) > 2) else "PASS"
        else:
            verdict = "PASS"
        seeds = list(SEEDS_SCREEN) + (list(SEEDS_EXTRA) if len(rows) > 1 else [])
        last = [int(np.nonzero((runs[(sc, s)]["exposed"] + runs[(sc, s)]["prevalence"]) > 0)[0].max()) + 1 for s in seeds]
        s600 = a31([runs[(sc, s)]["S"][599] for s in seeds], dde)
        changed = int(sum(bool(runs[(sc, s)]["S"][599] != runs[(sc, s)]["S"][-1]) for s in seeds))
        dd = ref[f"{sc}|daily|{DAYS_B}"]
        res["verdicts"][sc] = dict(dde=dde, dde_daily=dd, dde_600=ref[f"{sc}|continuous|600"], rows=dict(rows),
                                   verdict=verdict, last_active_max=max(last), s600=s600, s600_changed=changed,
                                   daily=a31([runs[(sc, s)]["S"][-1] for s in seeds], dd))
        for n_, r in rows:
            log(f"  {sc} n = {n_}: ABM final S {r['mean']:.5f} +/- {r['sem']:.5f} vs DDE {dde:.5f}: relative error "
                f"{r['rel'] * 100:.2f}%, gap {r['gap']:+.2f} SEM -> " + ("PASS (<= 6%)" if n_ == "30" and r["rel"] <= 0.06
                                                                        else ("screen > 6%: seeds 30-89" if n_ == "30"
                                                                              else verdict)))
        log(f"     verdict {verdict}. Information: final S at day 600 {s600['mean']:.5f} ({changed} of {len(seeds)} runs "
            f"change after day 600; latest last active day {max(last)}); DDE to 600 days {ref[f'{sc}|continuous|600']:.5f}; "
            f"diagnostic DDE with the signal held within each day {dd:.5f} (relative error "
            f"{res['verdicts'][sc]['daily']['rel'] * 100:.2f}%, gap {res['verdicts'][sc]['daily']['gap']:+.2f} SEM)")
    np.savez_compressed(os.path.join(OUT, "c86_runs.npz"), **{f"{sc}|{s}#{k}": v for (sc, s), rec in runs.items()
                                                              for k, v in rec.items()})
    json.dump(res, open(os.path.join(OUT, "c86.json"), "w"), indent=1)
    log(f"written c86.json, c86_runs.npz ({len(runs)} runs); total {time.time() - t0:.1f} s")


# ====================================================================== C87: E24 and E26 with both death signals
def sig(deaths, window):
    """The world's signal convention (step8.signal28): mean of 0.7 x realised deaths over the `window` days strictly
    before today (the days so far if fewer), rounded to 12 decimals as C50 did for recomputed signals."""
    import step8_plateau_followup as s8
    return np.round(np.array([s8.signal28(d, window=window) for d in np.atleast_2d(deaths)]), 12)


def rule2_rerun(task):
    """C39 rule 2 (Haiku v1 rule, N = 3,000, 28-day, p = 0.3, A55 stop), re-run exactly as step5_arm3_runs.run_one,
    keeping the daily deaths that the C39 cache did not store."""
    sc, seed = task
    import step5_arm3_runs as s5
    from population import build_population
    from shared_world import run_shared_world, PRECAUTIONS, STAY_HOME
    from arm3 import Arm3Rule
    if "pop3k" not in _POP:
        _POP["pop3k"] = build_population(N=s5.N, seed=0)
    pop = _POP["pop3k"]
    o = run_shared_world(N=s5.N, seed=seed, days=s5.DAYS, f_D=pop.vulnerability, window=28, detection_rate=0.7,
                         decision=Arm3Rule(2, pop), redecide_prob=s5.P_REASK, stop_deciding_when_no_infection=True,
                         social_norm_def="cbf", **s5.SCEN[sc])
    rec = {k: np.asarray(o[k], float) for k in s5.KEEP + ("deaths",)}
    dec = o["S_by_action"].sum(1) + o["E_by_action"].sum(1)
    cz = (o["S_by_action"][:, PRECAUTIONS] + o["S_by_action"][:, STAY_HOME] + o["E_by_action"][:, PRECAUTIONS]
          + o["E_by_action"][:, STAY_HOME])
    with np.errstate(invalid="ignore", divide="ignore"):
        rec["caution_fresh"] = np.where(dec > 0, cz / np.where(dec > 0, dec, 1), np.nan)
    return task, rec


def ceiling_rerun(task):
    """C31 ceiling (everyone in precautions from day 0), re-run exactly as step7_real_plateau_check.run_ceiling,
    keeping the daily deaths that its cache did not store (C87 note: the cache has no H or R)."""
    sc, seed = task
    from population import build_population
    from shared_world import run_shared_world, ForcedPrecautions, STAY_HOME, PRECAUTIONS
    import step7_real_plateau_check as rp
    if "pop3k" not in _POP:
        _POP["pop3k"] = build_population(N=3000, seed=0)
    pop = _POP["pop3k"]
    o = run_shared_world(N=3000, seed=seed, decision=ForcedPrecautions(), days=600, f_D=pop.vulnerability, window=28,
                         detection_rate=0.7, **rp.SCEN[sc])
    rec = {k: np.asarray(o[k], float) for k in ("prevalence", "exposed", "S", "awareness_signal", "deaths")}
    dec = o["S_by_action"].sum(1) + o["E_by_action"].sum(1)
    cz = (o["S_by_action"][:, STAY_HOME] + o["S_by_action"][:, PRECAUTIONS] + o["E_by_action"][:, STAY_HOME]
          + o["E_by_action"][:, PRECAUTIONS])
    with np.errstate(invalid="ignore", divide="ignore"):
        rec["caution"] = np.where(dec > 0, cz / np.where(dec > 0, dec, 1), np.nan)
    return task, rec


def e26_cases(log):
    """Every C87 case: label -> dict(sig28, sig7, cau, prev, exp, S, group, seeds, ref, checks)."""
    import step7_real_plateau_check as rp
    import step8_plateau_followup as s8
    import step19_arm3_qwen as s19
    cases, chk = {}, {}

    def add(label, group, d, seeds, ref=None):
        cases[label] = dict(d, group=group, seeds=list(seeds), ref=ref)
    # ---- N = 15,000 worlds (7-day): the 28-day signal rebuilt from deaths (as C55/C66), the 7-day = the world's own
    a = np.load(os.path.join(ROOT, "results", "step7", "step12_runs.npz"))
    q = np.load(os.path.join(ROOT, "results", "step19", "arm3_qwen_runs.npz"))
    sc19 = json.load(open(os.path.join(ROOT, "results", "step19", "scores.json")))
    n7 = {}

    def world7(get, seeds):
        d = {k: np.array([get(s, k) for s in seeds]) for k in ("deaths", "awareness_signal", "caution", "prevalence",
                                                                "exposed", "S")}
        act = (d["exposed"] + d["prevalence"]) > 0
        re7 = sig(d["deaths"], 7)
        n7[len(n7)] = bool(np.allclose(re7[act], d["awareness_signal"][act], rtol=0, atol=1e-12))
        return dict(sig28=sig(d["deaths"], 28), sig7=d["awareness_signal"], cau=d["caution"], prev=d["prevalence"],
                    exp=d["exposed"], S=d["S"])
    for sc in SCEN:
        add(f"arm 1, {sc}", "arm 1", world7(lambda s, k: a[f"arm1|arm1|{sc}|{s}#{k}"], range(10)), range(10),
            dict(sc19[f"arm1|{sc}"]["e26"], dr7=sc19[f"arm1|{sc}"]["dr7"]))
        for k in range(1, 6):
            add(f"rule {k}, {sc}", "arm 3", world7(lambda s, kk: q[f"q{k}|{sc}|{s}#{kk}"], range(10)), range(10),
                dict(sc19[f"q{k}|{sc}"]["e26"], dr7=sc19[f"q{k}|{sc}"]["dr7"]))
    for sc, f in (("S1", "step21_scores.json"), ("S2", "step23_scores.json")):
        recs = {}
        for s in range(3):
            dd = os.path.join(ROOT, "results", "arm2", f"{sc}_N15000_seed{s}")
            summ = json.load(open(os.path.join(dd, "summary.json")))
            want = dict(status="complete", scenario=sc, N=N15, seed=s, m=3, fallbacks_applied=0)
            assert all(summ[k_] == v for k_, v in want.items()), (sc, s)
            z = np.load(os.path.join(dd, "outputs.npz"))
            recs[s] = s19.make_record({k_: z[k_] for k_ in z.files}, "arm2")
        b = json.load(open(os.path.join(ROOT, "results", "arm2", f)))["partB_rows"]["arm2|3"]
        add(f"arm 2, {sc}", "arm 2", world7(lambda s, k: recs[s][k], range(3)), range(3), dict(b["e26"], dr7=b["dr7"]))
    nr = np.load(os.path.join(ROOT, "results", "arm2", "noreaction", "runs.npz"))
    nrs = json.load(open(os.path.join(ROOT, "results", "arm2", "noreaction", "scores.json")))["rows"]
    for k, lab in (("na", "(a) constant mix"), ("nb", "(b) matched resampling")):
        add(f"stand-in {lab}, S1", "C74 stand-in", world7(lambda s, kk: nr[f"{k}|{s}#{kk}"], range(10)), range(10),
            dict(nrs[f"{k}|10"]["e26"], dr7=nrs[f"{k}|10"]["dr7"]))
    nr2 = np.load(os.path.join(ROOT, "results", "arm2", "noreaction", "runs_S2.npz"))
    add("stand-in (b) matched resampling, S2 (C76)", "C74 stand-in", world7(lambda s, kk: nr2[f"nb|{s}#{kk}"], range(10)),
        range(10), None)
    p1 = "p1|C|15000|None|0.07500000000000001|{s}|7|0.3"
    add("SHOULD PASS: Weitz test rule, step C, 7-day, S1, N = 15,000, p = 0.3 (C54)", "known case",
        world7(lambda s, k: a[f"{p1.format(s=s)}#{k}"], range(10)), range(10),
        json.load(open(os.path.join(ROOT, "results", "step7", "step12_scores.json")))["part1_p0.3"]["e26"])
    chk["7-day world signal == 7-day signal rebuilt from deaths on every active day (all N = 15,000 cases)"] = all(n7.values())
    # ---- C50 known cases (28-day worlds): deaths rebuilt from stored compartments (C43, ceilings) or a re-run (rule 2)
    k8 = json.load(open(os.path.join(ROOT, "results", "step7", "step8_e26.json")))
    rpc = np.load(rp.CACHE)
    match28 = {}

    def rebuilt(prefix, seeds, n):
        g = lambda k: np.array([rpc[f"{prefix}{s}#{k}"] for s in seeds])  # noqa: E731
        S, E, I, H, R = g("S"), g("exposed"), g("prevalence"), g("H_eod"), g("recovered")
        dcum = n - np.rint(S * n) - E - I - H - R
        deaths = np.diff(np.concatenate([np.zeros((len(seeds), 1)), dcum], axis=1), axis=1)
        assert np.allclose(deaths, np.rint(deaths)) and deaths.min() >= 0, prefix
        act = (E + I) > 0
        s28 = sig(deaths, 28)
        match28[prefix] = bool(np.allclose(s28[act], g("awareness_signal")[act], rtol=0, atol=1e-12))
        cau = np.array([s8.convert(cc, ss, ee, n)[0] for cc, ss, ee in zip(g("caution"), S, E)])
        return dict(sig28=s28, sig7=sig(deaths, 7), cau=cau, prev=I, exp=E, S=S)
    add("SHOULD PASS: Weitz rule N = 30,000 (C43 step B)", "known case", rebuilt("c43|", range(10), 30_000), range(10),
        k8["SHOULD PASS: Weitz rule N = 30,000 (C43 step B)"])
    t0 = time.time()
    with mp.Pool(10) as pool:
        cr = dict(pool.map(ceiling_rerun, [(sc, s) for sc in ("S1", "S2") for s in range(30)]))
    log(f"  C31 ceiling re-run: 60 runs in {time.time() - t0:.1f} s")
    ident_c = {}
    for sc, lab in (("S1", "SHOULD FAIL: C31 ceiling (a) S1"), ("S2", "SHOULD FAIL: C31 ceiling (c) S2")):
        pre = f"ceil|{sc}|"
        g = lambda k: np.array([cr[(sc, s)][k] for s in range(30)])  # noqa: E731
        st = lambda k: np.array([rpc[f"{pre}{s}#{k}"] for s in range(30)])  # noqa: E731
        E, I, S = st("exposed"), st("prevalence"), st("S")
        # the cache predates the C49 whole-agent fix: compare fresh caution with the converted stored caution, as for rule 2
        conv_c = np.array([s8.convert(cc, ss, ee, 3000)[0] for cc, ss, ee in zip(st("caution"), S, E)])
        ident_c[sc] = (all(np.array_equal(g(k), st(k)) for k in ("prevalence", "exposed", "S", "awareness_signal"))
                       and np.array_equal(np.nan_to_num(g("caution"), nan=-1), np.nan_to_num(conv_c, nan=-1)))
        act = (E + I) > 0
        s28 = sig(g("deaths"), 28)
        match28[pre] = bool(np.allclose(s28[act], st("awareness_signal")[act], rtol=0, atol=1e-12))
        cau = np.array([s8.convert(cc, ss, ee, 3000)[0] for cc, ss, ee in zip(st("caution"), S, E)])
        add(lab, "known case", dict(sig28=s28, sig7=sig(g("deaths"), 7), cau=cau, prev=I, exp=E, S=S), range(30), k8[lab])
    chk["ceiling re-run bit-identical to the stored C46 runs (prevalence, exposed, S, awareness signal; converted caution)"] = ident_c
    c39 = dict(np.load(rp.C39_CACHE))
    t0 = time.time()
    with mp.Pool(10) as pool:
        rr = dict(pool.map(rule2_rerun, [(sc, s) for sc in SCEN for s in range(30)]))
    log(f"  rule 2 (C39) re-run: 90 runs in {time.time() - t0:.1f} s")
    ident = {}
    for sc in SCEN:
        nm = f"rule2|{sc}"
        g = lambda k: np.array([rr[(sc, s)][k] for s in range(30)])  # noqa: E731
        same = all(np.array_equal(g(k), c39[f"{nm}#{k}"]) for k in ("incidence", "prevalence", "exposed", "S",
                                                                       "awareness_signal"))
        conv = np.array([s8.convert(cc, ss, ee, 3000)[0] for cc, ss, ee in zip(c39[f"{nm}#caution"], c39[f"{nm}#S"],
                                                                               c39[f"{nm}#exposed"])])
        same_c = np.array_equal(np.nan_to_num(conv, nan=-1), np.nan_to_num(g("caution_fresh"), nan=-1))
        ident[sc] = (same, same_c)
        E, I = g("exposed"), g("prevalence")
        act = (E + I) > 0
        s28 = sig(g("deaths"), 28)
        match28[nm] = bool(np.allclose(s28[act], c39[f"{nm}#awareness_signal"][act], rtol=0, atol=1e-12))
        add(f"SHOULD FAIL: C39 rule 2, {sc}", "known case", dict(sig28=s28, sig7=sig(g("deaths"), 7), cau=conv, prev=I,
                                                                exp=E, S=g("S")), range(30), k8[f"SHOULD FAIL: C39 rule 2, {sc}"])
    chk["rule 2 re-run bit-identical to the C39 cache (incidence, prevalence, exposed, S, awareness signal; caution)"] = ident
    chk["rebuilt 28-day signal == stored world signal on every active day of every run"] = match28
    return cases, chk


def _score_case(item):
    import step8_plateau_followup as s8
    from step5_arm3_runs import death_resp
    label, d = item
    out = {}
    for w in ("28", "7"):
        s_ = d[f"sig{w}"]
        dr = death_resp(s_, d["cau"], d["exp"] + d["prev"])
        e = s8.per_run_rev(s_, d["cau"], d["prev"], d["exp"], d["S"])
        out[w] = dict(dr=[None if not np.isfinite(x) else float(x) for x in dr], e26=e)
    return label, out


def grade(t, hi):
    return "N" if t <= 2 else ("W" if t <= hi else "C")


def paired(x, y, family):
    """C73/C81/C74 paired difference x - y over runs where both are defined; graded as the register first did:
    seeds 0-2 against 2 SE and 4.30 SE (also when n = 2, as C81); seeds 0-9 against 2 SE and t(0.975, n - 1)
    (2.26 at n = 10), with 4.30 as information."""
    from scipy.stats import t as tdist
    dx = [a_ - b_ for a_, b_ in zip(x, y) if a_ is not None and b_ is not None]
    n = len(dx)
    if n < 2:
        return dict(n=n, mean=None, se=None, t=None, grade="undefined")
    m, se = float(np.mean(dx)), float(np.std(dx, ddof=1) / np.sqrt(n))
    t = abs(m) / se if se > 0 else float("inf")
    hi = 4.30 if family == 3 else float(tdist.ppf(0.975, n - 1))
    return dict(n=n, mean=m, se=se, t=t, hi=hi, grade=grade(t, hi), grade_430=grade(t, 4.30))


def e26_both():
    log = Tee(os.path.join(OUT, "c87.log"))
    log("C87 — E24 (lag-0 DR) and E26 (C50 version) against the 28-day and the 7-day mean of 70%-reported deaths. "
        "No API calls. Thresholds unchanged: (i) max-lag DR >= 0.3 over lags -42..+42; (ii) caution SD >= 0.05; "
        "(iii) attack >= 0.10; PASS if more than half of the runs meet all three.")
    t0 = time.time()
    cases, chk = e26_cases(log)
    for k, v in chk.items():
        log(f"CHECK {k}: {v}")
    with mp.Pool(10) as pool:
        sc_ = dict(pool.map(_score_case, [(lab, {k: v for k, v in d.items() if k in ("sig28", "sig7", "cau", "prev", "exp",
                                                                                     "S")}) for lab, d in cases.items()]))
    log(f"scored {sum(len(d['seeds']) for d in cases.values())} runs in {len(cases)} cases, both signals, "
        f"{time.time() - t0:.1f} s")
    # ---- reproduction of the stored 28-day values (3 decimals)
    log("\nREPRODUCTION of the stored 28-day E26 rows (and the stored 7-day lag-0 E24, information), 3 decimals:")
    rep = {}
    for lab, d in cases.items():
        ref = d["ref"]
        if ref is None:
            log(f"  {lab}: no stored row (never scored before)")
            continue
        e = sc_[lab]["28"]["e26"]
        bad = []
        for k in ("drL_mean", "dr0_mean", "sd_mean", "attack_mean"):
            a_, b_ = e[k], ref[k]
            if (a_ is None) != (b_ is None) or (a_ is not None and abs(a_ - b_) > 5e-4):
                bad.append(f"{k} {a_} vs {b_}")
        for k in ("drL_defined", "dr0_defined", "pass_iL", "pass_ii", "pass_iii", "all_rev", "verdict_rev"):
            if e[k] != ref[k]:
                bad.append(f"{k} {e[k]} vs {ref[k]}")
        if "dr7" in ref:
            m7 = e7 = sc_[lab]["7"]["e26"]["dr0_mean"]
            if m7 is None or abs(m7 - ref["dr7"]) > 5e-4:
                bad.append(f"7-day lag-0 DR {e7} vs {ref['dr7']}")
        rep[lab] = bad
        log(f"  {lab}: {'reproduced' if not bad else 'DIFFERS: ' + '; '.join(bad)}")
    known = [l_ for l_ in cases if cases[l_]["group"] == "known case" and "C54" not in l_]
    accept = (all(all(v) if isinstance(v, (list, tuple)) else v for v in chk["rule 2 re-run bit-identical to the C39 cache (incidence, prevalence, exposed, S, awareness signal; caution)"].values())
              and all(chk["ceiling re-run bit-identical to the stored C46 runs (prevalence, exposed, S, awareness signal; converted caution)"].values())
              and all(chk["rebuilt 28-day signal == stored world signal on every active day of every run"].values())
              and all(not rep[l_] for l_ in known))
    log(f"REBUILD ACCEPTED (signal match on every active day of every run AND C50's known-case rows reproduced): {accept}")
    # ---- side-by-side table
    log("\nCASE | n | E24 DR 28-day (n def) | E24 DR 7-day (n def) || E26 28-day: max-lag DR mean (best lag median) | "
        "runs (i)/(ii)/(iii)/all | verdict || E26 7-day: same")
    rows, changes = {}, []
    fm = lambda x: "undef" if x is None else f"{x:+.3f}"  # noqa: E731
    for lab, d in cases.items():
        r28, r7 = sc_[lab]["28"]["e26"], sc_[lab]["7"]["e26"]
        rows[lab] = dict(group=d["group"], n=len(d["seeds"]), e24_28=r28["dr0_mean"], e24_28_n=r28["dr0_defined"],
                         e24_7=r7["dr0_mean"], e24_7_n=r7["dr0_defined"], e26_28=r28, e26_7=r7)
        log(f"  {lab} | {len(d['seeds'])} | {fm(r28['dr0_mean'])} ({r28['dr0_defined']}) | {fm(r7['dr0_mean'])} "
            f"({r7['dr0_defined']}) || {fm(r28['drL_mean'])} ({r28['lag_median']}) | {r28['pass_iL']}/{r28['pass_ii']}/"
            f"{r28['pass_iii']}/{r28['all_rev']} | {r28['verdict_rev']} || {fm(r7['drL_mean'])} ({r7['lag_median']}) | "
            f"{r7['pass_iL']}/{r7['pass_ii']}/{r7['pass_iii']}/{r7['all_rev']} | {r7['verdict_rev']}")
        if r28["verdict_rev"] != r7["verdict_rev"]:
            changes.append(f"E26 {lab}: {r28['verdict_rev']} -> {r7['verdict_rev']}")
        assert r28["pass_ii"] == r7["pass_ii"] and r28["pass_iii"] == r7["pass_iii"]       # (ii), (iii) do not read the signal
    # ---- E24 comparisons
    log("\nE24 COMPARISONS (paired per run, mean (SE) |mean|/SE grade; N no evidence (<= 2 SE), W weak, C clear):")
    dr = {lab: {w: sc_[lab][w]["dr"] for w in ("28", "7")} for lab in cases}
    comps = []
    for sc in ("S1", "S2"):
        for x in ["arm 1"] + [f"rule {k}" for k in range(1, 6)]:
            comps.append((f"arm 2 - {x}, {sc} (seeds 0-2)", f"arm 2, {sc}", f"{x}, {sc}", 3, range(3)))
    for sc in SCEN:
        for k in range(1, 6):
            comps.append((f"arm 1 - rule {k}, {sc} (seeds 0-9)", f"arm 1, {sc}", f"rule {k}, {sc}", 10, range(10)))
    comps += [("stand-in (a) - arm 2, S1 (seeds 0-2)", "stand-in (a) constant mix, S1", "arm 2, S1", 3, range(3)),
              ("stand-in (b) - arm 2, S1 (seeds 0-2)", "stand-in (b) matched resampling, S1", "arm 2, S1", 3, range(3)),
              ("stand-in (b) - arm 2, S2 (seeds 0-2)", "stand-in (b) matched resampling, S2 (C76)", "arm 2, S2", 3, range(3))]
    cres = {}
    for name, xa, ya, fam, seeds in comps:
        cres[name] = {}
        for w in ("28", "7"):
            x = [dr[xa][w][cases[xa]["seeds"].index(s)] for s in seeds]
            y = [dr[ya][w][cases[ya]["seeds"].index(s)] for s in seeds]
            cres[name][w] = paired(x, y, fam)
        a_, b_ = cres[name]["28"], cres[name]["7"]
        f_ = lambda r: ("undefined" if r["mean"] is None else f"{r['mean']:+.3f} ({r['se']:.3f}) {r['t']:.2f} {r['grade']}"  # noqa: E731
                        + (f" [4.30: {r['grade_430']}]" if fam == 10 else "") + f" (n {r['n']})")
        log(f"  {name}: 28-day {f_(a_)} || 7-day {f_(b_)}")
        if a_["grade"] != b_["grade"]:
            changes.append(f"E24 grade {name}: {a_['grade']} -> {b_['grade']}")
    refc = {}
    for sc, f in (("S1", "step21_scores.json"), ("S2", "step23_scores.json")):
        b = json.load(open(os.path.join(ROOT, "results", "arm2", f)))
        for x, kk in [("arm 1", "dr|arm1")] + [(f"rule {k}", f"dr|q{k}") for k in range(1, 6)]:
            refc[f"arm 2 - {x}, {sc} (seeds 0-2)"] = b["partC_arm2"][kk]
        for k in range(1, 6):
            refc[f"arm 1 - rule {k}, {sc} (seeds 0-9)"] = b["partC_ref_arm1_vs_rules_10"][f"dr|q{k}"]
    pr = json.load(open(os.path.join(ROOT, "results", "arm2", "noreaction", "scores.json")))["paired"]
    refc["stand-in (a) - arm 2, S1 (seeds 0-2)"], refc["stand-in (b) - arm 2, S1 (seeds 0-2)"] = pr["na|dr"], pr["nb|dr"]
    repc = {}
    for name, r in refc.items():
        m = cres[name]["28"]
        repc[name] = (m["n"] == r["n"] and abs(m["mean"] - r["mean"]) <= 5e-4 and abs(m["se"] - r["se"]) <= 5e-4)
    log(f"\nREPRODUCTION of the stored 28-day paired E24 differences (C73, C81, C74; mean, SE, n to 3 decimals): "
        f"{sum(repc.values())}/{len(repc)} reproduced" + ("" if all(repc.values()) else
                                                          f"; differ: {[k for k, v in repc.items() if not v]}")
        + f". Not stored before (no reproduction target): {[c[0] for c in comps if c[0] not in refc]}")
    log("\nCHANGES between the two signals (E26 verdicts; E24 comparison grades):")
    for c in changes or ["none"]:
        log(f"  {c}")
    json.dump(dict(checks={k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items()}) for k, v in chk.items()},
                   reproduction=rep, reproduction_pairs=repc, accepted=accept, rows=rows, comparisons=cres, changes=changes,
                   per_run_dr=dr), open(os.path.join(OUT, "c87.json"), "w"), indent=1, default=str)
    log(f"\nwritten c87.json; total {time.time() - t0:.1f} s")


if __name__ == "__main__":
    mp.freeze_support()
    if "--panel" in sys.argv:
        panel()
    if "--passb" in sys.argv:
        passb()
    if "--e26" in sys.argv:
        e26_both()
