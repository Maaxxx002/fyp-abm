"""
Step 21 (register C72-C73): first arm-2 results, S1, seeds 0-2 (C70: 3 runs). NO API CALLS.

Reads only results/arm2/S1_N15000_seed{0,1,2}/outputs.npz and summary.json (settings check), C55's
cache (arm 1 and the no-behaviour controls, results/step7/step12_runs.npz) and C66's cache (the five
Qwen rules, results/step19/arm3_qwen_runs.npz).

Every measure goes through C66's own code; arm 2 has no separate code path:
  step19_arm3_qwen.make_record  stored series of a run; caution as C39 (precautions + stay home among
                                S + E deciders), the same branch as arm 3
  step5_arm3_runs.waves         EpidemicKabu wave count (kernel 18)
  step19_arm3_qwen.score_row    every C66 Part-A measure (step12.summ, step8.per_run_rev = E24 lag-0
                                DR vs the 28-day signal and E26, DR vs the 7-day signal, mean caution,
                                largest stay-home share)
  step19_arm3_qwen.per_run      per-run peak reduction, final S, stretch vs the same-seed control
  step5_arm3_runs.death_resp    per-run E24 DR (the function per_run_rev calls)
  step2_common.pass_a           pass mark (a), A28/A31

  B  arm 2 per seed and mean +/- SE (n = 3); arm 1 and the five rules on seeds 0-2 and 0-9 beside it;
     pass mark (a) against the same-seed controls.
  C  paired differences on seeds 0-2, arm 2 vs arm 1 and vs each rule (peak reduction, final S,
     stretch, E24 DR): |mean| against 2 SE and against t(0.975, df 2) = 4.30 SE (C70). Arms 1 and 3 on
     seeds 0-9 for reference.
  D  ranks of the seven by curve measures (stretch, peak reduction) and by mechanism measures (E24 DR,
     E26 verdict).
  E  EXPLORATORY, NOT PRE-REGISTERED: (1) arm 2's caution on zero-signal days vs top-quarter-signal
     days; (2) arm 2's late low-level phase against C42's plateau mark, and its length.
  F  figures (--figures): results/arm2/figures/.

Usage:  py -3.14 experiments/step21_arm2_s1.py            (B-E; log and JSON in results/arm2/)
        py -3.14 experiments/step21_arm2_s1.py --figures  (F)

S2 (C81): experiments/step23_arm2_s2.py calls Parts B-D and F with the scenario set to S2 (run_dir,
load_arm2 and make_get take the scenario; with none they use SC = "S1", as before).
"""
import json
import os
import sys
import warnings

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import step12_n15k_checks as s12  # noqa: E402
import step19_arm3_qwen as s19  # noqa: E402

SC = "S1"
SEEDS2 = [0, 1, 2]                         # C70
SEEDS10 = list(range(10))
ARMS = ["arm2", "arm1"] + [f"q{k}" for k in s19.RULES]
NAME = {"arm2": "arm 2", "arm1": "arm 1", **{f"q{k}": f"rule {k}" for k in s19.RULES}}
ARM2_DIR = os.path.join(ROOT, "results", "arm2")
FIG_DIR = os.path.join(ARM2_DIR, "figures")
OUT_JSON = os.path.join(ARM2_DIR, "step21_scores.json")
TAIL_FRACS = (0.05, 0.10, 0.20)            # Part E (2), exploratory: I <= this share of the run's own peak I


def run_dir(seed, sc=None):
    return os.path.join(ARM2_DIR, f"{sc or SC}_N{s19.N}_seed{seed}")


def load_arm2(sc=None):
    """Arm 2's stored series per seed, through make_record and waves, after a settings check."""
    from step5_arm3_runs import waves
    sc = sc or SC
    out = {}
    for s in SEEDS2:
        summ = json.load(open(os.path.join(run_dir(s, sc), "summary.json")))
        want = dict(status="complete", scenario=sc, N=s19.N, seed=s, m=3, fallbacks_applied=0)
        assert all(summ[k] == v for k, v in want.items()), f"seed {s}: {[(k, summ[k]) for k in want]}"
        z = np.load(os.path.join(run_dir(s, sc), "outputs.npz"))
        o = {k: z[k] for k in z.files}
        assert all(o[k].shape[0] == 600 for k in s19.FIELDS)
        rec = s19.make_record(o, "arm2")
        rec["m1"] = np.array(waves(rec["incidence"]))
        out[s] = rec
    return out


def make_get(sc=None):
    """get(kind, field, seeds) for one scenario (default SC), fixed when made."""
    sc = sc or SC
    a, c, a2 = dict(np.load(s19.CACHE)), dict(np.load(s19.C55_CACHE)), load_arm2(sc)

    def get(kind, f, seeds):
        if kind == "arm2":
            return np.array([a2[s][f] for s in seeds])
        if kind in ("arm1", "ctrl"):
            return np.array([c[f"arm1|{kind}|{sc}|{s}#{f}"] for s in seeds])
        return np.array([a[f"{kind}|{sc}|{s}#{f}"] for s in seeds])
    return get


def ms(x):
    """mean, SE (ddof 1), n over the finite values."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) == 0:
        return np.nan, np.nan, 0
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else np.nan, len(x)


def fms(x, f=".4f", scale=1.0):
    m, se, n = ms(np.asarray(x, float) * scale)
    return f"{m:{f}} +/- {se:{f}} (n {n})"


def per_seed(get, kind, seeds):
    """Every per-run quantity behind the Part-A row, one value per seed, from the same functions."""
    from step5_arm3_runs import death_resp
    import step3_shape_metrics as sm
    import step8_plateau_followup as s8
    g = lambda f: get(kind, f, seeds)  # noqa: E731
    pr = s19.per_run(lambda kk, f: get(kk, f, seeds), kind, lambda f: get("ctrl", f, seeds))
    inc, prev, exp_, S, cau = g("incidence"), g("prevalence"), g("exposed"), g("S"), g("caution")
    act = (exp_ + prev) > 0
    rows = []
    for i, s in enumerate(seeds):
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore")
            e = s8.per_run_rev(s12.sig28(g("deaths")[i:i + 1]), cau[i:i + 1], prev[i:i + 1], exp_[i:i + 1],
                               S[i:i + 1])
        ac = act[i]
        rows.append(dict(
            seed=s, stretch=float(pr["stretch"][i]), T1090=float(sm.duration(inc[i])),
            peak_red=float(pr["peak_red"][i]), peak_I=float(prev[i].max()), peak_day=int(prev[i].argmax()),
            final_S=float(pr["final_S"][i]), attack=float(1 - S[i, -1]), active_600=bool(ac[-1]),
            last_active=int(np.nonzero(ac)[0].max()) + 1 if ac.any() else 0, waves=float(g("m1")[i]),
            dr0=float(death_resp(s12.sig28(g("deaths")[i:i + 1]), cau[i:i + 1], (exp_ + prev)[i:i + 1])[0]),
            dr7=float(death_resp(g("awareness_signal")[i:i + 1], cau[i:i + 1], (exp_ + prev)[i:i + 1])[0]),
            drL=e["drL_mean"], best_lag=e["lag_median"], caution_sd=e["sd_mean"],
            e26_i=bool(e["pass_iL"]), e26_ii=bool(e["pass_ii"]), e26_iii=bool(e["pass_iii"]),
            e26_all=bool(e["all_rev"]), mean_caution=float(np.nanmean(cau[i][ac])) if ac.any() else np.nan,
            max_stay=float(np.nanmax(g("stay_share")[i])) if kind not in ("arm1", "ctrl") else 0.0))
    return rows


def pass_mark_a(get, kind, seeds):
    import step2_common as c2
    res = {k: {s: dict(peak_I=float(get(k, "prevalence", [s])[0].max()), final_S=float(get(k, "S", [s])[0, -1]))
               for s in seeds} for k in (kind, "ctrl")}
    return c2.pass_a(res, kind, "ctrl", seeds)


def fmt_row(label, r, n):
    e = r["e26"]
    fm = lambda x: "undef" if x is None else f"{x:+.3f}"  # noqa: E731
    return (f"{label} | x{r['stretch']:.2f} [{r['stretch_ci'][0]:.2f}, {r['stretch_ci'][1]:.2f}] | x{r['median']:.2f} | "
            f"{r['gt15']}/{n} | {r['peak_red']:.1f} ({r['peak_sems']:+.1f} SEM) | {r['final_S']:.4f} "
            f"({r['final_S_sd']:.4f}) | {r['attack']:.4f} | {r['active_600']}/{n} | {r['m1']:.2f} | "
            f"{fm(e['dr0_mean'])} ({e['dr0_defined']}/{n}) | {r['dr7']:+.3f} ({r['dr7_n']}/{n}) | "
            f"{fm(e['drL_mean'])} ({e['drL_defined']}/{n}) lag {e['lag_median']} | "
            f"{e['pass_iL']}/{e['pass_ii']}/{e['pass_iii']}/{e['all_rev']} of {n} -> {e['verdict_rev']} | "
            f"{r['mean_caution']:.3f} | {r['max_stay']:.3f} | {r['H_main_mean']:.2f} | "
            f"{'MET' if r['c42_pass'] else 'not met'}")


HEAD = ("arm (seeds) | stretch T10-90 ratio of means [95% bootstrap CI] | median ratio | runs > x1.5 | peak red % "
        "(paired peak-I diff in SEM) | final S (SD) | attack | active d600 | waves | E24 DR lag 0 vs 28-day (n def) | "
        "DR vs 7-day, info (n def) | E26 max-lag DR (n def) best lag | E26 (i)/(ii)/(iii)/all -> verdict | "
        "mean caution | max stay-home share | mean people in H, main phase | C42 mark")


def part_b(get, out):
    from scipy import stats
    print(f"PART B — arm-2 measures, {SC}, N = 15,000. Denominators: arm 2 n = 3 (seeds 0-2); others n = 3 (seeds "
          f"0-2) and n = 10 (seeds 0-9, = C66). Controls: same-seed AlwaysNormal (C55 cache).")
    print(HEAD)
    rows = {}
    for kind in ARMS:
        for seeds in ([SEEDS2] if kind == "arm2" else [SEEDS2, SEEDS10]):
            with warnings.catch_warnings(), np.errstate(all="ignore"):
                warnings.simplefilter("ignore")
                r = s19.score_row(lambda f: get(kind, f, seeds), lambda f: get("ctrl", f, seeds), kind)
            tag = f"{kind}|{len(seeds)}"
            rows[tag] = r
            print(fmt_row(f"{NAME[kind]} ({seeds[0]}-{seeds[-1]})", r, len(seeds)))
    rc = rows["arm1|3"]
    print(f"control, seeds 0-2: final S {rc['final_S_ctrl']:.4f}, T10-90 {rc['m3_ctrl']:.1f} d; seeds 0-9: final S "
          f"{rows['arm1|10']['final_S_ctrl']:.4f}, T10-90 {rows['arm1|10']['m3_ctrl']:.1f} d")
    out["partB_rows"] = rows

    print("\narm 2 per seed (each value from the functions above, one run at a time):")
    ps = per_seed(get, "arm2", SEEDS2)
    keys = ["stretch", "T1090", "peak_red", "peak_I", "peak_day", "final_S", "attack", "active_600", "last_active",
            "waves", "dr0", "dr7", "drL", "best_lag", "caution_sd", "e26_i", "e26_ii", "e26_iii", "e26_all",
            "mean_caution", "max_stay"]
    for k in keys:
        vals = [p[k] for p in ps]
        num = all(isinstance(v, (int, float, bool)) and v is not None for v in vals)
        tail = f" | mean +/- SE {fms(vals)}" if num and not isinstance(vals[0], bool) else (
            f" | {sum(vals)}/{len(vals)}" if isinstance(vals[0], bool) else "")
        print(f"  {k:13s} " + " | ".join(f"seed {p['seed']}: {p[k]}" if not isinstance(p[k], float) else
                                          f"seed {p['seed']}: {p[k]:.4f}" for p in ps) + tail)
    out["partB_arm2_per_seed"] = ps
    ctrl = per_seed(get, "ctrl", SEEDS2)
    print("  control, same seeds: T10-90 " + ", ".join(f"{p['T1090']:.0f}" for p in ctrl) + " d; peak I "
          + ", ".join(f"{p['peak_I']:.0f}" for p in ctrl) + "; final S " + ", ".join(f"{p['final_S']:.4f}" for p in ctrl))

    print("\npass mark (a) (A28/A31): peak I lower and final S higher than the same-seed control, each by > 2 SEM "
          "of the paired difference")
    pa = {}
    for kind in ARMS:
        for seeds in ([SEEDS2] if kind == "arm2" else [SEEDS2, SEEDS10]):
            p = pass_mark_a(get, kind, seeds)
            pa[f"{kind}|{len(seeds)}"] = p
            f = lambda d: f"{d['mean_diff']:+.4f} +/- {d['sem_diff']:.4f} ({d['sems']:+.2f} SEM, n {d['n']})"  # noqa: E731
            print(f"  {NAME[kind]} seeds {seeds[0]}-{seeds[-1]}: peak I {f(p['peak_I'])}; final S {f(p['final_S'])} "
                  f"-> {'PASS' if p['passes'] else 'FAIL'}")
    t2 = stats.t.ppf(0.975, 2)
    p = pa["arm2|3"]
    print(f"  information: arm 2's paired differences against t(0.975, 2) = {t2:.2f} SEM: peak I "
          f"{abs(p['peak_I']['sems']):.2f}, final S {abs(p['final_S']['sems']):.2f}")
    out["partB_pass_a"] = pa
    return ps


def per_run_measures(get, kind, seeds):
    """Per-run peak reduction, final S, stretch (C66 Part B) and E24 DR (lag 0 vs the 28-day signal)."""
    from step5_arm3_runs import death_resp
    pr = s19.per_run(lambda kk, f: get(kk, f, seeds), kind, lambda f: get("ctrl", f, seeds))
    pr["dr"] = death_resp(s12.sig28(get(kind, "deaths", seeds)), get(kind, "caution", seeds),
                          get(kind, "exposed", seeds) + get(kind, "prevalence", seeds))
    return pr


MEAS = ("peak_red", "final_S", "stretch", "dr")


def part_c(get, out):
    from scipy import stats
    t2, t9 = stats.t.ppf(0.975, 2), stats.t.ppf(0.975, 9)
    print(f"\nPART C — paired on seeds 0-2: arm 2 minus each arm; SE = SD of the paired differences (ddof 1) / sqrt(n); "
          f"thresholds 2 SE and t(0.975, 2) = {t2:.4f} SE (C70). Peak reduction and stretch per run vs the same-seed "
          f"control (C66 Part B); dr = E24 lag-0 DR vs the 28-day signal; n = runs on which both are defined.")
    P3 = {k: per_run_measures(get, k, SEEDS2) for k in ARMS}
    P10 = {k: per_run_measures(get, k, SEEDS10) for k in ARMS if k != "arm2"}
    res = {}
    print("measure | arm 2 - X | mean diff | SE | n | |diff|/SE | > 2 SE | > 4.30 SE")
    for m in MEAS:
        for x in ARMS[1:]:
            d = P3["arm2"][m] - P3[x][m]
            mu, se, n = ms(d)
            t = abs(mu) / se if se > 0 else np.nan
            res[f"{m}|{x}"] = dict(mean=mu, se=se, n=n, t=t, beyond2=bool(t > 2), beyond_t=bool(t > t2))
            print(f"{m} | arm 2 - {NAME[x]} | {mu:+.4f} | {se:.4f} | {n} | {t:.2f} | {'YES' if t > 2 else 'no'} | "
                  f"{'YES' if t > t2 else 'no'}")
    out["partC_arm2"] = res
    print("\nreference — each arm's per-run mean +/- SE (n) on seeds 0-2 and on seeds 0-9:")
    for m in MEAS:
        print(f"  {m}: " + "; ".join(f"{NAME[k]} {fms(P3[k][m])}" + (f" | 0-9 {fms(P10[k][m])}" if k in P10 else "")
                                    for k in ARMS))
    print(f"\nreference — arms 1 and 3 on seeds 0-9, paired: arm 1 minus each rule; thresholds 2 SE and t(0.975, 9) = "
          f"{t9:.4f} SE")
    ref = {}
    for m in MEAS:
        for x in ARMS[2:]:
            d = P10["arm1"][m] - P10[x][m]
            mu, se, n = ms(d)
            t = abs(mu) / se if se > 0 else np.nan
            ref[f"{m}|{x}"] = dict(mean=mu, se=se, n=n, t=t)
            d3 = P3["arm1"][m] - P3[x][m]
            mu3, se3, n3 = ms(d3)
            t3 = abs(mu3) / se3 if se3 > 0 else np.nan
            print(f"  {m} | arm 1 - {NAME[x]} | seeds 0-9: {mu:+.4f} (SE {se:.4f}, n {n}) {t:.2f} SE "
                  f"{'>2' if t > 2 else '<=2'}, {'>t9' if t > t9 else '<=t9'} | seeds 0-2: {mu3:+.4f} (SE {se3:.4f}, "
                  f"n {n3}) {t3:.2f} SE {'>2' if t3 > 2 else '<=2'}, {'>4.30' if t3 > t2 else '<=4.30'}")
    out["partC_ref_arm1_vs_rules_10"] = ref
    return P3


def part_d(out):
    rows = out["partB_rows"]
    print("\nPART D — ranks of the seven (1 = largest). Seeds 0-2 for all seven (n = 3 each). Curve: stretch (C66 "
          "headline, ratio of mean T10-90), peak reduction. Mechanism: E24 DR (lag 0 vs 28-day), E26 verdict.")
    res = {}
    for lab, f in (("stretch", lambda r: r["stretch"]), ("peak_red", lambda r: r["peak_red"]),
                   ("E24 DR", lambda r: r["e26"]["dr0_mean"] if r["e26"]["dr0_mean"] is not None else -9),
                   ("E26 max-lag DR (info)", lambda r: r["e26"]["drL_mean"] if r["e26"]["drL_mean"] is not None else -9)):
        for nn, lab2 in ((3, "seeds 0-2"), (10, "arm 2 seeds 0-2, others 0-9")):
            v = {k: f(rows[f"{k}|{3 if k == 'arm2' else nn}"]) for k in ARMS}
            order = sorted(ARMS, key=lambda k: -v[k])
            res[f"{lab}|{nn}"] = dict(order=order, values=v)
            print(f"  {lab} ({lab2}): " + " > ".join(f"{NAME[k]} {v[k]:.3f}" for k in order)
                  + f"  | arm 2 rank {order.index('arm2') + 1}/7")
    for nn, lab2 in ((3, "seeds 0-2"), (10, "arm 2 seeds 0-2, others 0-9")):
        v = {k: rows[f"{k}|{3 if k == 'arm2' else nn}"]["e26"] for k in ARMS}
        print(f"  E26 verdict ({lab2}): " + "; ".join(f"{NAME[k]} {v[k]['verdict_rev']} ({v[k]['all_rev']}/{v[k]['n']})"
                                                     for k in ARMS))
        res[f"E26|{nn}"] = {k: v[k]["verdict_rev"] for k in ARMS}
    out["partD"] = res


def part_e(get, out):
    print("\nPART E — EXPLORATORY, NOT PRE-REGISTERED. Caution = the metric code's own (make_record, C39: precautions "
          "+ stay home among S + E deciders). Days = E24's day set: end-of-day E + I > 0 and caution defined; day t "
          "pairs the 7-day signal at the start of day t (the world's awareness signal, the prompt's field) with "
          "caution at the end of day t.")
    sig, cau = get("arm2", "awareness_signal", SEEDS2), get("arm2", "caution", SEEDS2)
    act = (get("arm2", "exposed", SEEDS2) + get("arm2", "prevalence", SEEDS2)) > 0
    e1 = []
    for i, s in enumerate(SEEDS2):
        m = act[i] & np.isfinite(cau[i])
        q75 = float(np.percentile(sig[i][m], 75))
        first = int(np.flatnonzero(sig[i] > 0)[0])
        zero, top = m & (sig[i] == 0), m & (sig[i] >= q75) & (sig[i] > 0)
        t = np.arange(len(sig[i]))
        z_pre, z_post = zero & (t < first), zero & (t >= first)
        r = dict(seed=s, days=int(m.sum()), q75=q75, first_signal_day=first, n_zero=int(zero.sum()),
                 n_zero_pre=int(z_pre.sum()), n_zero_post=int(z_post.sum()), n_top=int(top.sum()),
                 c_zero=float(cau[i][zero].mean()) if zero.any() else np.nan,
                 c_zero_pre=float(cau[i][z_pre].mean()) if z_pre.any() else np.nan,
                 c_zero_post=float(cau[i][z_post].mean()) if z_post.any() else np.nan,
                 c_top=float(cau[i][top].mean()) if top.any() else np.nan)
        e1.append(r)
        print(f"  (1) seed {s}: {r['days']} days; signal > 0 from day {first}; top quarter = signal >= {q75:.3f}/day. "
              f"Mean caution: signal zero {r['c_zero']:.3f} (n {r['n_zero']} days; before the first reported death "
              f"{r['c_zero_pre']:.3f}, n {r['n_zero_pre']}; later {r['c_zero_post']:.3f}, n {r['n_zero_post']}) | top "
              f"quarter {r['c_top']:.3f} (n {r['n_top']} days) | top minus zero {r['c_top'] - r['c_zero']:+.3f}")
    d = [r["c_top"] - r["c_zero"] for r in e1]
    print(f"      top minus zero over seeds: {fms(d, '.3f')}")
    out["partE1"] = e1

    print(f"  (2) C42 plateau mark (config): stretch >= x10, or > half the runs active at day 600 with peak reduction "
          f">= 80%; per run: ratio >= 10, or active at day 600 with peak reduction >= 80%. Late low-level phase "
          f"(definition chosen here, exploratory): from the first day after the I peak on which I <= f x the run's "
          f"own peak I, to the last day with E + I > 0; f = {TAIL_FRACS}. Arm 1 and the control on the same seeds "
          f"for context.")
    rows = out["partB_rows"]
    print(f"      config (n = 3): arm 2 stretch x{rows['arm2|3']['stretch']:.2f}, active at day 600 "
          f"{rows['arm2|3']['active_600']}/3, peak reduction {rows['arm2|3']['peak_red']:.1f}% -> C42 mark "
          f"{'MET' if rows['arm2|3']['c42_pass'] else 'NOT MET'}")
    e2 = {}
    pr = s19.per_run(lambda kk, f: get(kk, f, SEEDS2), "arm2", lambda f: get("ctrl", f, SEEDS2))
    for kind in ("arm2", "arm1", "ctrl"):
        I, inc = get(kind, "prevalence", SEEDS2), get(kind, "incidence", SEEDS2)
        EI = get(kind, "exposed", SEEDS2) + I
        for i, s in enumerate(SEEDS2):
            pk = int(I[i].argmax())
            last = int(np.flatnonzero(EI[i] > 0).max())
            parts = []
            for f in TAIL_FRACS:
                after = np.flatnonzero((np.arange(600) > pk) & (I[i] <= f * I[i, pk]))
                st = int(after[0]) if len(after) else None
                if st is None or st > last:
                    parts.append(f"f {f}: none")
                    e2[f"{kind}|{s}|{f}"] = None
                    continue
                seg = slice(st, last + 1)
                rec = dict(start=st, end=last, length=last - st + 1, mean_I=float(I[i, seg].mean()),
                           max_I=float(I[i, seg].max()), infections=float(inc[i, seg].sum()),
                           share=float(inc[i, seg].sum() / inc[i].sum()))
                e2[f"{kind}|{s}|{f}"] = rec
                parts.append(f"f {f}: days {st}-{last} ({rec['length']} d), mean I {rec['mean_I']:.1f}, max I "
                             f"{rec['max_I']:.0f}, {rec['infections']:.0f} infections ({100 * rec['share']:.1f}% of the run's)")
            extra = ""
            if kind == "arm2":
                act600, prr, st_ = bool(EI[i, -1] > 0), float(pr["peak_red"][i]), float(pr["stretch"][i])
                meets = st_ >= 10 or (act600 and prr >= 0.8)
                extra = (f" | per-run C42: stretch x{st_:.2f}, active at day 600 {act600}, peak reduction "
                         f"{100 * prr:.1f}% -> {'meets' if meets else 'does not meet'}")
            print(f"      {NAME.get(kind, 'control')} seed {s}: peak I {I[i, pk]:.0f} on day {pk}; last day E + I > 0: "
                  f"{last}{extra}\n          " + "; ".join(parts))
    out["partE2"] = e2


INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"arm2": "#257de0", "arm1": "#f47230", "ctrl": "#00b894"}   # categorical slots 1-3, validated all-pairs


def _style(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.set_xlim(0, 600)


def figures():
    """Part F: per seed, (1) daily infectious I for arm 2, arm 1 and the no-behaviour control; (2) arm 2's
    caution (the metric code's own, C39) with the 7-day death signal in a panel below on the same days."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    get = make_get()
    os.makedirs(FIG_DIR, exist_ok=True)
    days = np.arange(600)
    written = []
    for s in SEEDS2:
        stop = int(json.load(open(os.path.join(run_dir(s), "summary.json")))["last_asking_day"]) + 1   # 600: no A55 stop
        # (1) infectious
        fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
        for kind, lab in (("ctrl", "No-behaviour control"), ("arm1", "Arm 1 (CBF)"), ("arm2", "Arm 2 (LLM)")):
            y = get(kind, "prevalence", [s])[0]
            ax.plot(days, y, color=COL[kind], linewidth=2, solid_joinstyle="round", solid_capstyle="round", label=lab)
            pk = int(y.argmax())
            ax.annotate(f"{lab}: peak {y[pk]:.0f} (day {pk})", xy=(pk, y[pk]), xytext=(pk + 18, y[pk]),
                        fontsize=8.5, color=INK, va="center")
            ax.plot([pk], [y[pk]], "o", color=COL[kind], markersize=5, markeredgecolor="white", markeredgewidth=1.5)
        _style(ax)
        ax.set_ylim(0, None)
        ax.set_xlabel("Day", color=INK2, fontsize=9)
        ax.set_ylabel("Infectious people, I (end of day)", color=INK2, fontsize=9)
        ax.set_title(f"{SC}, seed {s}, N = 15,000: daily infectious", color=INK, fontsize=11, loc="left")
        ax.legend(frameon=False, fontsize=8.5, loc="upper right", labelcolor=INK)
        fig.tight_layout()
        p = os.path.join(FIG_DIR, f"{SC}_seed{s}_infectious.png")
        fig.savefig(p, facecolor="white")
        plt.close(fig)
        written.append(p)
        # (2) caution with the 7-day death signal below
        cau, sig = get("arm2", "caution", [s])[0], get("arm2", "awareness_signal", [s])[0]
        fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 5.6), dpi=150, sharex=True,
                                     gridspec_kw=dict(height_ratios=[3, 2], hspace=0.12))
        a1.plot(days, cau, color=COL["arm2"], linewidth=2, solid_joinstyle="round")
        a1.set_ylim(0, 1)
        a1.set_ylabel("Caution share\n(precautions + stay home\namong S + E deciders)", color=INK2, fontsize=8.5)
        a1.set_title(f"{SC}, seed {s}: arm 2's caution and the 7-day death signal", color=INK, fontsize=11, loc="left")
        a2.plot(days, sig, color=COL["arm1"], linewidth=2, solid_joinstyle="round")
        a2.set_ylim(0, None)
        a2.set_ylabel("7-day mean of reported\ndeaths per day (the prompt's)", color=INK2, fontsize=8.5)
        a2.set_xlabel("Day", color=INK2, fontsize=9)
        for ax in (a1, a2):
            _style(ax)
            if stop < 600:
                ax.axvline(stop, color=INK2, linewidth=1)
        if stop < 600:
            a1.text(stop + 5, 0.06, f"day {stop}: asking stops (A55,\nno one exposed or infectious);\nactions then stay fixed",
                    fontsize=8, color=INK2, va="bottom")
        else:
            a1.text(590, 0.06, "no A55 stop: agents asked\non every day to day 599", fontsize=8, color=INK2, va="bottom",
                    ha="right")
        fig.subplots_adjust(left=0.13, right=0.97, top=0.92, bottom=0.09, hspace=0.12)
        p = os.path.join(FIG_DIR, f"{SC}_seed{s}_caution_signal.png")
        fig.savefig(p, facecolor="white")
        plt.close(fig)
        written.append(p)
    for p in written:
        print("written", os.path.relpath(p, ROOT))


def main():
    get = make_get()
    out = {}
    part_b(get, out)
    part_c(get, out)
    part_d(out)
    part_e(get, out)
    json.dump(out, open(OUT_JSON, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print(f"\nwritten {os.path.relpath(OUT_JSON, ROOT)}")


if __name__ == "__main__":
    figures() if "--figures" in sys.argv else main()
