"""
Step 15 (register C66): arm 3 with the Qwen v2 rules at N = 15,000, the arm-2 run-count check, the
mixed-reuse count. NO API CALLS.

  Part A  the 5 frozen Qwen rules (src/arm3_rules/qwen_v2/, hashes checked) as Arm3RuleV2 in the
          shared world: S1/S2/S3, N = 15,000 (build_population(N=15000, seed=0)), seeds 0-9, 7-day
          window of 70%-reported deaths, per-agent f_D, p = 0.3, A55 stop, 600 days. Arm 1 and the
          AlwaysNormal controls come from C55's cache (results/step7/step12_runs.npz) after a
          settings check and a bit-identity re-run of seed 0 in each scenario. Scored as C55.
  Part B  per scenario and metric (peak reduction, final S, stretch; per run, vs the same-seed
          control): between-run SD per arm; for every pair of the 6 arms the paired difference,
          its SE and |mean| > 2 SE, with seeds 0-9 and 0-4. Max's rule (C66) on S1.
  Part C  calls per stub for m = 1, m = 3, and m = 3 for stay-home groups only (C61's groups).

Usage:  py -3.14 experiments/step19_arm3_qwen.py --timing | --sim | --score
"""
import hashlib
import itertools
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import step12_n15k_checks as s12  # noqa: E402
import step8_plateau_followup as s8  # noqa: E402

N, SEEDS, SCEN = s12.N, s12.SEEDS, s12.SCEN
RULES = (1, 2, 3, 4, 5)
OUT = os.path.join(ROOT, "results", "step19")
CACHE = os.path.join(OUT, "arm3_qwen_runs.npz")
C55_CACHE = s12.CACHE
FIELDS = ("incidence", "prevalence", "exposed", "S", "awareness_signal", "recovered", "deaths")
_POP = {}


def check_rules():
    import arm3
    man = json.load(open(os.path.join(arm3.RULE_DIR_QWEN_V2, "manifest.json"), encoding="utf-8"))
    for r in man["rules"]:
        code = open(os.path.join(ROOT, r["file"]), "rb").read()
        assert hashlib.sha256(code).hexdigest() == r["code_sha256"], f"rule {r['rule']} hash mismatch"
    return [(r["rule"], r["code_sha256"][:16]) for r in man["rules"]]


def run_one(task):
    kind, sc, seed = task
    from population import build_population
    from shared_world import run_shared_world, AlwaysNormal, CBFArm1
    from arm3 import Arm3RuleV2
    if N not in _POP:
        _POP[N] = build_population(N=N, seed=0)
    pop = _POP[N]
    t0 = time.time()
    if kind.startswith("q"):
        o = run_shared_world(N=N, seed=seed, decision=Arm3RuleV2(int(kind[1:]), pop), days=600, f_D=pop.vulnerability,
                             window=7, detection_rate=0.7, redecide_prob=0.3, stop_deciding_when_no_infection=True,
                             **SCEN[sc])
    else:                                                       # C55's exact calls (step12.run_arm1)
        o = run_shared_world(N=N, seed=seed, decision=CBFArm1() if kind == "arm1" else AlwaysNormal(), days=600,
                             f_D=pop.vulnerability, window=7, detection_rate=0.7, **SCEN[sc])
    return task, make_record(o, kind), time.time() - t0


def make_record(o, kind):
    """The stored series of one run (o: run_shared_world's output, or a saved copy of it). Caution:
    arm 1 and the control as C55 (S^B share of S + E deciders); every other kind (arm 3, arm 2) as C39
    (precautions + stay home, realised, among S + E deciders)."""
    from shared_world import PRECAUTIONS, STAY_HOME
    rec = {k: np.asarray(o[k], float) for k in FIELDS}
    dec = o["S_by_action"].sum(1) + o["E_by_action"].sum(1)        # whole agents (C49)
    cautious = o["S_by_action"][:, PRECAUTIONS] + o["E_by_action"][:, PRECAUTIONS]
    if kind not in ("arm1", "ctrl"):                            # C39: precautions + stay home
        cautious = cautious + o["S_by_action"][:, STAY_HOME] + o["E_by_action"][:, STAY_HOME]
    else:                                                       # C55: S^B share of S + E deciders
        cautious = o["S_by_action"][:, PRECAUTIONS]
    with np.errstate(invalid="ignore", divide="ignore"):
        rec["caution"] = np.where(dec > 0, cautious / np.where(dec > 0, dec, 1), np.nan)
        rec["stay_share"] = np.where(dec > 0, (o["S_by_action"][:, STAY_HOME] + o["E_by_action"][:, STAY_HOME])
                                     / np.where(dec > 0, dec, 1), np.nan)
    rec["H_eod"] = (N - np.rint(o["S"] * N) - o["exposed"] - o["prevalence"] - o["recovered"] - np.cumsum(o["deaths"]))
    return rec


def a3_tasks(seeds=SEEDS):
    return [(f"q{k}", sc, s) for sc in SCEN for k in RULES for s in seeds]


def check_tasks():
    return [(k, sc, 0) for sc in SCEN for k in ("arm1", "ctrl")]


def key(t):
    return "|".join(str(x) for x in t)


def verify_c55(results):
    """Settings are C55's (same calls as step12.run_arm1); outputs must equal the cache bit for bit."""
    c = np.load(C55_CACHE)
    ok = True
    for (kind, sc, s), rec, _ in results:
        for f in ("incidence", "prevalence", "exposed", "S", "awareness_signal", "recovered", "deaths", "H_eod"):
            same = np.array_equal(rec[f], c[f"arm1|{kind}|{sc}|{s}#{f}"])
            ok &= same
            if not same:
                print(f"  MISMATCH {kind} {sc} seed {s} {f}")
        same = np.array_equal(rec["caution"], c[f"arm1|{kind}|{sc}|{s}#caution"], equal_nan=True)
        ok &= same
    return ok


def timing():
    print("rule hashes OK:", check_rules())
    tt = check_tasks() + a3_tasks(seeds=[0])
    t0 = time.time()
    with mp.Pool(16) as pool:
        out = pool.map(run_one, tt)
    wall = time.time() - t0
    print(f"C55 cache bit-identical for seed 0 of arm 1 and control in S1/S2/S3: {verify_c55(out[:6])}")
    per = {}
    for (kind, sc, s), rec, dt in out[6:]:
        act = rec["exposed"] + rec["prevalence"]
        last = int(np.nonzero(act > 0)[0].max()) + 1 if (act > 0).any() else 0
        per[(kind, sc)] = dt
        print(f"  {kind} {sc} seed 0: {dt:6.1f}s, last active day {last}, final S {rec['S'][-1]:.4f}, "
              f"peak I {rec['prevalence'].max():.0f}")
    total = sum(per.values()) * len(SEEDS)
    proj = total / 16
    print(f"seed-0 wall {wall:.0f}s for {len(tt)} runs; projected full arm-3 simulation {total / 60:.1f} CPU-min over "
          f"16 workers ~ {proj / 60:.1f} min (longest single run {max(per.values()):.0f}s), plus wave counts")
    print("PROJECTION OVER 60 MIN: STOP" if proj > 3600 else "projection within 60 min")


def simulate():
    from step5_arm3_runs import waves
    check_rules()
    tt = a3_tasks()
    arr, t0, times = {}, time.time(), []
    with mp.Pool(16) as pool:
        for t, rec, dt in pool.imap_unordered(run_one, tt):
            for k, v in rec.items():
                arr[f"{key(t)}#{k}"] = v
            times.append(dt)
    print(f"{len(tt)} arm-3 runs {(time.time() - t0) / 60:.1f} min (per run {min(times):.0f}-{max(times):.0f}s)")
    t0 = time.time()
    with mp.Pool(16) as pool:
        m1 = pool.map(waves, [arr[f"{key(t)}#incidence"] for t in tt])
    for t, w in zip(tt, m1):
        arr[f"{key(t)}#m1"] = np.array(w)
    print(f"wave counts {(time.time() - t0) / 60:.1f} min")
    os.makedirs(OUT, exist_ok=True)
    np.savez_compressed(CACHE, **arr)


# ------------------------------------------------------------------ scoring

def per_run(get, kind, ctrl):
    """Per-run metrics vs the same-seed control: peak reduction, final S, stretch."""
    import step3_shape_metrics as sm
    prev, prevc = get(kind, "prevalence"), ctrl("prevalence")
    m3 = np.array([sm.duration(y) for y in get(kind, "incidence")])
    m3c = np.array([sm.duration(y) for y in ctrl("incidence")])
    return dict(peak_red=1 - prev.max(1) / prevc.max(1), final_S=get(kind, "S")[:, -1], stretch=m3 / m3c)


def score_row(g, gc, kind):
    """Every C66 Part-A measure of one arm in one scenario. g(field) / gc(field): the arm's / the
    same-seed controls' stored series, one row per seed (same seeds, same order)."""
    from step5_arm3_runs import death_resp
    r = s12.summ(g("incidence"), g("prevalence"), g("exposed"), g("S"), gc("incidence"), gc("prevalence"), gc("S"),
                 g("H_eod"))
    cau, prev, exp_ = g("caution"), g("prevalence"), g("exposed")
    e = s8.per_run_rev(s12.sig28(g("deaths")), cau, prev, exp_, g("S"))
    dr7 = death_resp(g("awareness_signal"), cau, exp_ + prev)
    act = (exp_ + prev) > 0
    mc = float(np.nanmean([np.nanmean(x[ac]) for x, ac in zip(cau, act) if ac.any()]))
    ms = float(np.nanmax(g("stay_share"))) if kind != "arm1" else 0.0
    w = g("m1")
    r.update(e26=e, m1=float(w.mean()), dr7=float(np.nanmean(dr7)), dr7_n=int(np.isfinite(dr7).sum()),
             mean_caution=mc, max_stay=ms)
    return r


def score():
    a, c = dict(np.load(CACHE)), dict(np.load(C55_CACHE))

    def get(kind, f, sc, seeds=SEEDS):
        if kind in ("arm1", "ctrl"):
            return np.array([c[f"arm1|{kind}|{sc}|{s}#{f}"] for s in seeds])
        return np.array([a[f"{kind}|{sc}|{s}#{f}"] for s in seeds])

    out, fm = {}, (lambda x: "undef" if x is None else f"{x:+.3f}")
    arms = ["arm1"] + [f"q{k}" for k in RULES]
    print("PART A — arm 3 (Qwen v2 rules) and arm 1, N = 15,000, 7-day signal, 10 seeds each (denominator n = 10)")
    for sc in SCEN:
        print(f"\n=== {sc}")
        print("arm | stretch [95% CI] | median | >x1.5 | peak red % (SEM) | final S (SD) | attack | active d600 | "
              "waves | E24 DR (n def) | DR vs 7-day (n def) | E26 (i)/(ii)/(iii)/all -> verdict | mean caution | "
              "max stay-home share")
        for kind in arms:
            r = score_row(lambda f: get(kind, f, sc), lambda f: get("ctrl", f, sc), kind)
            e, mc, ms = r["e26"], r["mean_caution"], r["max_stay"]
            out[f"{kind}|{sc}"] = r
            print(f"{kind} | x{r['stretch']:.2f} [{r['stretch_ci'][0]:.2f}, {r['stretch_ci'][1]:.2f}] | x{r['median']:.2f} | "
                  f"{r['gt15']}/10 | {r['peak_red']:.1f} ({r['peak_sems']:+.1f}) | {r['final_S']:.4f} ({r['final_S_sd']:.4f}) | "
                  f"{r['attack']:.4f} | {r['active_600']}/10 | {r['m1']:.2f} | {fm(e['dr0_mean'])} ({e['dr0_defined']}) | "
                  f"{r['dr7']:+.3f} ({r['dr7_n']}) | {e['pass_iL']}/{e['pass_ii']}/{e['pass_iii']}/{e['all_rev']} -> "
                  f"{e['verdict_rev']} | {mc:.3f} | {ms:.3f}")
        rows = [out[f"q{k}|{sc}"] for k in RULES]
        print(f"arm 3 over the 5 rules (A51): " + "; ".join(
            f"{lab} mean {np.mean(v):.3f} SD {np.std(v, ddof=1):.3f} range {min(v):.3f}-{max(v):.3f}"
            for lab, v in (("stretch", [x["stretch"] for x in rows]), ("peak red %", [x["peak_red"] for x in rows]),
                           ("final S", [x["final_S"] for x in rows]), ("attack", [x["attack"] for x in rows]),
                           ("E24 DR", [x["e26"]["dr0_mean"] for x in rows if x["e26"]["dr0_mean"] is not None])))
              + f"; active at day 600 {sum(x['active_600'] for x in rows)}/50; C42 met by {sum(x['c42_pass'] for x in rows)}/5")
        print(f"control final S {out['arm1|' + sc]['final_S_ctrl']:.4f}, T10-90 {out['arm1|' + sc]['m3_ctrl']:.1f} d")

    # ---------------- Part B
    print("\nPART B — between-run SD and paired separation (|mean diff| > 2 SE); n = 10 (seeds 0-9) and n = 5 (seeds 0-4)")
    verdicts = {}
    for sc in SCEN:
        pr = {k: per_run(lambda kk, f: get(kk, f, sc), k, lambda f: get("ctrl", f, sc)) for k in arms}
        print(f"\n=== {sc}: between-run SD (n = 10)")
        for m in ("peak_red", "final_S", "stretch"):
            print(f"  {m}: " + ", ".join(f"{k} {np.std(pr[k][m], ddof=1):.4f}" for k in arms))
        lost, n10 = [], 0
        print(f"  pairs: metric | pair | diff10 (SE10) sep10 | diff5 (SE5) sep5")
        for m in ("peak_red", "final_S", "stretch"):
            for x, y in itertools.combinations(arms, 2):
                d10 = pr[x][m] - pr[y][m]
                d5 = d10[:5]
                s10 = d10.std(ddof=1) / np.sqrt(10)
                s5 = d5.std(ddof=1) / np.sqrt(5)
                sep10 = abs(d10.mean()) > 2 * s10
                sep5 = abs(d5.mean()) > 2 * s5
                n10 += sep10
                if sep10 and not sep5:
                    lost.append(f"{m} {x}-{y}")
                print(f"  {m} | {x}-{y} | {d10.mean():+.4f} ({s10:.4f}) {'SEP' if sep10 else '-'} | {d5.mean():+.4f} "
                      f"({s5:.4f}) {'SEP' if sep5 else '-'}")
        verdicts[sc] = dict(separated_10=int(n10), lost_with_5=lost, five_ok=not lost)
        print(f"  {sc}: separated with 10 seeds {n10}/45; of these NOT separated with seeds 0-4: {len(lost)} {lost}")
    v = "5 runs" if verdicts["S1"]["five_ok"] else "10 runs"
    print(f"\nMax's rule (C66, S1, all three metrics): arm 2 uses {v} per scenario. "
          f"Same check, information only: S2 {'5' if verdicts['S2']['five_ok'] else '10'}, "
          f"S3 {'5' if verdicts['S3']['five_ok'] else '10'}.")
    print("Caveat: arm 2's own gaps are unknown; arm 1 and arm 3 stand in for them.")
    out["partB"] = verdicts

    # ---------------- Part C
    import step16_reuse_groups as s16
    from step14_pilot_inputs import PHASES
    groups, info, acts = s16.load_groups(with_act=True)
    print("\nPART C — calls per stub over C61's 10 runs (information only)")
    pc = {}
    for stub in groups:
        k = np.concatenate([groups[stub][p] for p in PHASES])
        act = np.concatenate([acts[stub][p] for p in PHASES])
        m1, m3 = int(len(k)), int(np.minimum(k, 3).sum())             # sum min(1, k) = number of groups
        mixed = int(np.where(act == 2, np.minimum(k, 3), 1).sum())
        assert m1 == info[stub]["c53_b"]
        pc[stub] = dict(m1=m1, m3=m3, mixed=mixed, stay_groups=int((act == 2).sum()))
        print(f"  {stub}: m = 1 {m1:,}; m = 3 {m3:,} (x{m3 / m1:.3f}); m = 3 for stay-home groups only {mixed:,} "
              f"(x{mixed / m1:.3f}); stay-home groups {pc[stub]['stay_groups']:,} of {len(k):,}")
    c64 = json.load(open(os.path.join(ROOT, "results", "pilot", "step3c", "c64.json")))
    print("  C64(a) R(1) without the stay-home situations: " + "; ".join(
        f"{k} {v['a_R1']:.3f}" for k, v in c64.items()))
    out["partC"] = pc
    json.dump(out, open(os.path.join(OUT, "scores.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


if __name__ == "__main__":
    mp.freeze_support()
    for flag, fn in (("--timing", timing), ("--sim", simulate), ("--score", score)):
        if flag in sys.argv:
            fn()
