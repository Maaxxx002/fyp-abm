"""
Free analysis batch 1 (register C90-C93; A86 item 4). EXPLORATORY. NO API CALLS.

  --s2-s3 | --s3b-s3 | --s3a-s3   arm 2's S3 additions to C91 and C92 (18 Dec 2026, after all three S3 seeds
               finished): the same code with arm 2's S3 runs included, from the saved runs; own _S3arm2 logs/JSON
  --s2-labels  C91's S1 and S2 comparison figures redrawn with the shortened y-label (batch 7); nothing else is
               written
  --s1         C90 thinning check: controls, S1 vs S3, seeds 0-9 (C55's cache; no runs)
  --s2         C91 per-arm figures (cached runs only; arm 2's S3 figures wait for its S3 runs)
  --s3b        C92 3b what-if runs (checks first, then W1 / W2 / stand-in (a) in S2-S3) and their report
  --s3a        C92 3a protection over time (re-runs arm 1 and the control with C55's calls; uses --s3b's runs)
  --s4-timing  C93 time estimate (seed 0, every rule at p = 1.0 and 0.1 in S1, stand-in (b) at p = 1.0)
  --s4         C93 re-decide-rate runs (resumable) and their report
  --s4-report  C93 report only, from the saved runs

Arm 2's S3 runs (results/arm2/S3_N15000_seed*) are opened only by the -s3 modes; without them any request for arm 2
in S3 raises. Nothing the arm-2 runner uses is edited; step18/step22's classes are imported unchanged.
Pools use at most WORKERS processes (6-core / 12-thread PC; at least 2 cores left for arm 2's S3 run).

Usage:  py -3.14 experiments/step29_free_batch1.py --s1 | --s2 | --s3b | --s3a | --s4-timing | --s4
"""
import json
import multiprocessing as mp
import os
import sys
import time
import warnings

import numpy as np

sys.modules["qwen_client"] = None        # no API path can be reached from this script
sys.modules["openai"] = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
import step12_n15k_checks as s12  # noqa: E402
import step19_arm3_qwen as s19  # noqa: E402

OUT = os.path.join(ROOT, "results", "free_batch1")
NR = os.path.join(ROOT, "results", "arm2", "noreaction")
WORKERS = 8
SCS = ("S1", "S2", "S3")
SEEDS3, SEEDS10 = [0, 1, 2], list(range(10))
DET = 0.7                                         # A25
PS = (0.1, 0.2, 0.3, 0.5, 1.0)                    # C93
RUNS3B = os.path.join(OUT, "s3b_runs.npz")
RUNS3A = os.path.join(OUT, "s3a_reruns.npz")
RUNS4 = os.path.join(OUT, "s4_runs.npz")
CMP_FIELDS = ("incidence", "prevalence", "exposed", "S", "awareness_signal", "recovered", "deaths", "caution",
              "stay_share", "H_eod")
NAME = {"ctrl": "control", "arm1": "arm 1", "arm2": "arm 2", **{f"q{k}": f"rule {k}" for k in s19.RULES},
        "na": "stand-in (a)", "nb": "stand-in (b)", "W1": "W1", "W2": "W2"}
_G = {}
A2S3 = False                                      # True only in the -s3 modes (arm 2's S3 runs finished 18 Dec 2026)


class Tee:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, s=""):
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def ms(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    return (float(x.mean()) if n else np.nan, float(x.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan, n)


def fms(x, f=".4f"):
    m, se, n = ms(x)
    return f"{m:{f}} +/- {se:{f}} (n {n})"


def same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()


# ------------------------------------------------------------------ one getter for every cached run

class Data:
    """get(kind, field, sc, seeds): stored series, one row per seed. Arm 2 only for S1 and S2."""

    def __init__(self, extra=()):
        self.c55, self.q = np.load(s19.C55_CACHE), np.load(s19.CACHE)
        self.nb = {sc: np.load(os.path.join(NR, f)) for sc, f in
                   (("S1", "runs.npz"), ("S2", "runs_S2.npz"), ("S3", "runs_S3.npz"))}
        self.extra = [np.load(p) for p in extra if os.path.exists(p)]
        self.a2 = {}

    def get(self, kind, f, sc, seeds):
        if kind in ("arm1", "ctrl"):
            return np.array([self.c55[f"arm1|{kind}|{sc}|{s}#{f}"] for s in seeds])
        if kind.startswith("q"):
            return np.array([self.q[f"{kind}|{sc}|{s}#{f}"] for s in seeds])
        if kind == "arm2":
            if sc not in ("S1", "S2") and not A2S3:
                raise RuntimeError("arm 2's S3 runs are not opened until all three S3 seeds have finished")
            if sc not in self.a2:
                import step21_arm2_s1 as s21
                self.a2[sc] = s21.load_arm2(sc)
            return np.array([self.a2[sc][s][f] for s in seeds])
        if kind == "nb":
            return np.array([self.nb[sc][f"nb|{s}#{f}"] for s in seeds])
        if kind == "na" and sc == "S1":
            return np.array([self.nb["S1"][f"na|{s}#{f}"] for s in seeds])
        for z in self.extra:                                            # 3b runs: na in S2/S3, W1, W2
            k0 = f"{kind}|{sc}|{seeds[0]}#{f}"
            if k0 in z.files:
                return np.array([z[f"{kind}|{sc}|{s}#{f}"] for s in seeds])
        raise KeyError((kind, f, sc))


def per_run(D, kind, sc, seeds):
    """C66's per-run measures vs the same-seed control (step19.per_run)."""
    return s19.per_run(lambda kk, f: D.get(kk, f, sc, seeds), kind, lambda f: D.get("ctrl", f, sc, seeds))


# ------------------------------------------------------------------ section 1 (C90)

def section1():
    log = Tee(os.path.join(OUT, "s1_thinning.log"))
    c = np.load(s19.C55_CACHE)
    g = lambda sc, s, f: c[f"arm1|ctrl|{sc}|{s}#{f}"]  # noqa: E731
    log("C90 - thinning check. No-behaviour controls, S1 vs S3, seeds 0-9, C55's cache. EXPLORATORY.")
    # code check
    src = open(os.path.join(ROOT, "src", "shared_world.py"), encoding="utf-8").read().splitlines()
    hit = [f"    src/shared_world.py:{i + 1}: {ln.strip()}" for i, ln in enumerate(src)
           if "p_h_to_d" in ln or ("rng.random(N)" in ln and "drng" not in ln)
           or "rng = np.random.default_rng(seed)" in ln or "drng = np.random.default_rng" in ln]
    log("CODE CHECK - every line that draws from the disease stream or uses the H -> D probability:")
    for h in hit:
        log(h)
    # implication check: identical earlier history -> per-agent death time in S3 >= in S1 -> cumulative S3 <= S1
    ident = all(same(g("S1", s, f), g("S3", s, f)) for s in SEEDS10
                for f in ("incidence", "prevalence", "exposed", "S", "recovered"))
    dom = all(np.all(np.cumsum(g("S3", s, "deaths")) <= np.cumsum(g("S1", s, "deaths"))) for s in SEEDS10)
    log(f"CHECK S1 and S3 controls bit-identical in incidence, prevalence, exposed, S, recovered (seeds 0-9): {ident}")
    log(f"CHECK implied by shared per-agent numbers: S3's cumulative deaths <= S1's on every day, every seed: {dom}")
    rows, cut = {}, (20, 30, 40, 60)
    log("\nseed | first death S1 -> S3 (same day?) | reported deaths by day " + " / ".join(map(str, cut))
        + "  S1 ; S3")
    for s in SEEDS10:
        r = {}
        for sc in ("S1", "S3"):
            d = g(sc, s, "deaths")
            nz = np.flatnonzero(d > 0)
            r[sc] = dict(first=int(nz[0]) if nz.size else None, by={k: float(DET * d[:k + 1].sum()) for k in cut})
        sd = r["S1"]["first"] == r["S3"]["first"]
        log(f"{s:4d} | {r['S1']['first']} -> {r['S3']['first']} ({'same' if sd else 'differs'}) | "
            + " / ".join(f"{r['S1']['by'][k]:.1f}" for k in cut) + " ; " + " / ".join(f"{r['S3']['by'][k]:.1f}" for k in cut))
        rows[s] = dict(r, same_day=sd)
    n_same = sum(v["same_day"] for v in rows.values())
    log(f"first death on the same day in S1 and S3: {n_same} of 10 seeds")
    for sc in ("S1", "S3"):
        log(f"  {sc}: mean reported deaths by day " + ", ".join(
            f"{k}: {np.mean([rows[s][sc]['by'][k] for s in SEEDS10]):.2f}" for k in cut))
    wins = {"0-30": (0, 30), "31-60": (31, 60), "61-90": (61, 90), "91-120": (91, 120)}
    ratio = {}
    log("\nS3/S1 ratio of realised daily deaths, pooled over seeds 0-9 (sum S3 / sum S1 over the window):")
    for w, (a, b) in wins.items():
        n1 = sum(g("S1", s, "deaths")[a:b + 1].sum() for s in SEEDS10)
        n3 = sum(g("S3", s, "deaths")[a:b + 1].sum() for s in SEEDS10)
        ratio[w] = dict(S1=float(n1), S3=float(n3), ratio=float(n3 / n1) if n1 else None)
        log(f"  days {w}{'' if w == '0-30' else ' (information)'}: S3 {n3:.0f} / S1 {n1:.0f} = "
            f"{n3 / n1 if n1 else float('nan'):.3f}")
    r0 = ratio["0-30"]["ratio"]
    p1 = 0.4 <= r0 <= 0.6
    p1b = all(ratio[w]["ratio"] > r0 for w in ("31-60", "61-90", "91-120"))
    log(f"\nPREDICTION 1 (early ratio near 0.5, i.e. 0.4-0.6, and rises later): near 0.5 {p1} ({r0:.3f}); rises in every "
        f"later window {p1b} -> {'HOLDS' if p1 and p1b else 'FAILS'}")
    log(f"PREDICTION 2 (first death same day in >= 5 of 10 seeds): {n_same}/10 -> {'HOLDS' if n_same >= 5 else 'FAILS'}")
    json.dump(dict(code_lines=hit, identical=ident, dominance=dom, rows=rows, ratio=ratio, n_same=n_same),
              open(os.path.join(OUT, "s1_thinning.json"), "w"), indent=1)


# ------------------------------------------------------------------ section 2 (C91): figures

FIG = os.path.join(ROOT, "results", "figures_c91")
INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
# dataviz reference palette, categorical slots 1-8 in fixed order (validated for adjacent pairs); control neutral grey
COLOUR = {"arm1": "#257de0", "arm2": "#f47230", "q1": "#00b894", "q2": "#f2a600", "q3": "#ee7fac", "q4": "#008a17",
          "q5": "#6a4ce2", "nb": "#ec4647", "ctrl": "#8a8a8a"}
LONG = {"ctrl": "No-behaviour control", "arm1": "Arm 1 (rule-based: CBF)", "arm2": "Arm 2 (LLM decides each time)",
        **{f"q{k}": f"Arm 3, rule {k} (rule written once by the LLM)" for k in s19.RULES},
        "nb": "Stand-in (b) (arm 2's answers, no reaction to deaths)"}
ORDER2 = ["ctrl", "arm1", "arm2"] + [f"q{k}" for k in s19.RULES] + ["nb"]
STAY_KINDS = {"arm2", "nb"} | {f"q{k}" for k in s19.RULES}


def _style(ax, xmax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK2, labelsize=8.5)
    ax.set_xlim(0, xmax)


def _csv(path, cols):
    import csv
    names = list(cols)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(names)
        for i in range(len(cols[names[0]])):
            w.writerow([("" if not np.isfinite(cols[c][i]) else f"{cols[c][i]:.6g}") for c in names])


def section2(scs=SCS, logname="s2_figures.log", comparison_only=False):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import step26_methods as m26
    log = Tee(os.path.join(OUT, logname))
    D = Data()
    days = np.arange(600)
    log("C91 - per-arm figures. " + ("S1 and S2 comparison figures only, with the shortened y-label."
        if comparison_only else "S3 redrawn with arm 2 included, and the S3 comparison figures." if A2S3 else
        "Arm 2's S3 figures and the S3 comparison figures wait for arm 2's S3 runs."))
    written = 0
    for sc in scs:
        kinds = [k for k in ORDER2 if not (k == "arm2" and sc == "S3" and not A2S3)]
        seedsets = {k: ([SEEDS3] if k == "arm2" else [SEEDS3, SEEDS10]) for k in kinds}
        ser = {(k, len(sd)): {f: D.get(k, f, sc, sd) for f in ("prevalence", "caution", "awareness_signal", "deaths",
                                                                 "exposed") + (("stay_share",) if k in STAY_KINDS else ())}
               for k in kinds for sd in seedsets[k]}
        # checks
        n600 = all(v.shape[1] == 600 for d in ser.values() for v in d.values())
        sig_ok = all(np.allclose(m26.sig(d["deaths"], 7)[(d["exposed"] + d["prevalence"]) > 0],
                                 d["awareness_signal"][(d["exposed"] + d["prevalence"]) > 0], rtol=0, atol=1e-12)
                     for d in ser.values())
        log(f"{sc}: CHECK every series has 600 days: {n600}; CHECK signal panel == 7-day mean of 0.7 x deaths on "
            f"every active day: {sig_ok}")
        if not (n600 and sig_ok):
            log("STOP (C91): a check failed.")
            sys.exit(1)
        ymax_i = 1.05 * max(d["prevalence"].max() for d in ser.values())
        ymax_s = 1.05 * max(d["awareness_signal"].max() for d in ser.values())
        os.makedirs(os.path.join(FIG, sc), exist_ok=True)
        for (k, n), d in ({} if comparison_only else ser).items():
            fig, axs = plt.subplots(3, 1, figsize=(9, 7.2), dpi=150, sharex=True,
                                    gridspec_kw=dict(height_ratios=[1, 1, 1], hspace=0.14))
            col, lw, al = COLOUR[k], (1.6 if n == 3 else 1.1), (0.9 if n == 3 else 0.55)
            cols = {"day": days.astype(float)}
            for j, s in enumerate(SEEDS3 if n == 3 else SEEDS10):
                axs[0].plot(days, d["prevalence"][j], color=col, lw=lw, alpha=al)
                axs[1].plot(days, d["caution"][j], color=col, lw=lw, alpha=al,
                            label="being careful" if j == 0 else None)
                cols[f"infectious_seed{s}"] = d["prevalence"][j]
                cols[f"share_careful_seed{s}"] = d["caution"][j]
                if k in STAY_KINDS:
                    axs[1].plot(days, d["stay_share"][j], color=col, lw=lw, alpha=al, ls=(0, (3, 2)),
                                label="staying home" if j == 0 else None)
                    cols[f"share_staying_home_seed{s}"] = d["stay_share"][j]
                axs[2].plot(days, d["awareness_signal"][j], color=col, lw=lw, alpha=al)
                cols[f"reported_deaths_7day_avg_seed{s}"] = d["awareness_signal"][j]
            axs[0].set_ylim(0, ymax_i)
            axs[1].set_ylim(0, 1)
            axs[2].set_ylim(0, ymax_s)
            axs[0].set_ylabel("People infectious\n(out of 15,000)", color=INK2, fontsize=9)
            axs[1].set_ylabel("Share of never-ill\npeople being careful", color=INK2, fontsize=9)
            axs[2].set_ylabel("Reported deaths per day\n(7-day average)", color=INK2, fontsize=9)
            axs[2].set_xlabel("Day", color=INK2, fontsize=9)
            for ax in axs:
                _style(ax, 600)
            if k in STAY_KINDS:
                axs[1].legend(frameon=False, fontsize=8.5, loc="upper right", labelcolor=INK)
            if k == "arm1":
                axs[1].text(595, 0.04, "arm 1 never stays home: careful = taking precautions", ha="right",
                            fontsize=8, color=INK2)
            fig.suptitle(f"{sc}: {LONG[k]}, seeds {'0-2' if n == 3 else '0-9'} (one line per seed)", x=0.08,
                         ha="left", color=INK, fontsize=11)
            fig.subplots_adjust(left=0.13, right=0.97, top=0.93, bottom=0.07)
            stem = os.path.join(FIG, sc, f"{sc}_{k}_seeds{'0-2' if n == 3 else '0-9_appendix'}")
            fig.savefig(stem + ".png", facecolor="white")
            plt.close(fig)
            _csv(stem + ".csv", cols)
            written += 1
        if sc == "S3" and not A2S3:
            continue                                                   # the comparison figures include arm 2
        for xmax in (600, 120):
            fig, (a1, a2) = plt.subplots(2, 1, figsize=(9.6, 6.4), dpi=150, sharex=True,
                                         gridspec_kw=dict(height_ratios=[3, 2], hspace=0.12))
            cols = {"day": days[:xmax + 1].astype(float)}
            for k in kinds:
                d = ser[(k, 3)]
                cm, sm_ = np.nanmean(d["caution"], 0), d["awareness_signal"].mean(0)
                if k != "ctrl":
                    a1.plot(days, cm, color=COLOUR[k], lw=2, label=LONG[k])
                    cols[f"mean_share_careful_{k}"] = cm[:xmax + 1]
                a2.plot(days, sm_, color=COLOUR[k], lw=2, label=LONG[k] if k == "ctrl" else None)
                cols[f"mean_reported_deaths_7day_avg_{k}"] = sm_[:xmax + 1]
            a1.set_ylim(0, 1)
            a2.set_ylim(0, None)
            a1.set_ylabel("Share of never-ill people being careful\n(mean of seeds 0-2)", color=INK2, fontsize=9)
            a2.set_ylabel("Reported deaths per day\n(7-day average)", color=INK2, fontsize=9)
            a2.set_xlabel("Day", color=INK2, fontsize=9)
            for ax in (a1, a2):
                _style(ax, xmax)
            h1, l1 = a1.get_legend_handles_labels()
            h2, l2 = a2.get_legend_handles_labels()
            fig.legend(h1 + h2, l1 + l2, frameon=False, fontsize=8, loc="lower center", ncol=2, labelcolor=INK)
            fig.suptitle(f"{sc}: every arm's caution and its death signal, days 0-{xmax}", x=0.08, ha="left",
                         color=INK, fontsize=11)
            fig.subplots_adjust(left=0.13, right=0.97, top=0.94, bottom=0.25)
            stem = os.path.join(FIG, sc, f"{sc}_comparison_days0-{xmax}")
            fig.savefig(stem + ".png", facecolor="white")
            plt.close(fig)
            _csv(stem + ".csv", cols)
            written += 1
    log(f"written {written} figures (each with a CSV of the plotted numbers) to {os.path.relpath(FIG, ROOT)}")


# ------------------------------------------------------------------ what-if runs (C92 3b)

def _init_mix():
    import step22_noreaction as s22
    s22._init()
    _G["mix"] = s22._G["mix"]
    _G["s22"] = s22


def protection_counts(o):
    """1 - mean susceptibility multiplier among S + E deciders (stay 0, precautions 0.5, normal 1)."""
    from shared_world import NORMAL, PRECAUTIONS
    n = o["S_by_action"].sum(1) + o["E_by_action"].sum(1)
    m = (o["S_by_action"][:, NORMAL] + o["E_by_action"][:, NORMAL]
         + 0.5 * (o["S_by_action"][:, PRECAUTIONS] + o["E_by_action"][:, PRECAUTIONS]))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, 1 - m / np.where(n > 0, n, 1), np.nan)


def _run_mix(task):
    from population import build_population
    from shared_world import run_shared_world
    kind, sc, seed, mix = task
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop, t0 = _G["pop"], time.time()
    dec = _G["s22"].ConstantMix(mix[0], mix[1])
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=600, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=0.3, stop_deciding_when_no_infection=True, **s19.SCEN[sc])
    rec = s19.make_record(o, "na")
    rec["prot_counts"] = protection_counts(o)
    return task[:3], rec, time.time() - t0


def mixes():
    """(kind -> (stay home, precautions, normal)) per scenario, C92."""
    A, B, C = _G["mix"]
    sc_c = json.load(open(os.path.join(s19.OUT, "scores.json")))
    out = {}
    for sc in SCS:
        c = sc_c[f"arm1|{sc}"]["mean_caution"]
        out[sc] = dict(na=(A, B, C), null=(0.0, 0.0, 1.0), W1=(0.0, c, 1 - c),
                       W2=(c * A / (A + B), c * B / (A + B), 1 - c), c=c)
    return out


def section3b():
    log = Tee(os.path.join(OUT, "s3b_whatif.log"))
    _init_mix()
    M = mixes()
    log("C92 3b - what-if runs (NOT models of any arm). C74's ConstantMix, p = 0.3, everyone starts normal, A55 stop.")
    log(f"stand-in (a)'s exact pool mix: stay home {M['S1']['na'][0]!r}, precautions {M['S1']['na'][1]!r}, "
        f"normal {M['S1']['na'][2]!r}")
    for sc in SCS:
        log(f"  {sc}: c (arm 1 mean caution, C66) {M[sc]['c']:.6f}; W1 {tuple(round(x, 6) for x in M[sc]['W1'])}; "
            f"W2 {tuple(round(x, 6) for x in M[sc]['W2'])}")
    tasks = [("na", "S1", s, M["S1"]["na"]) for s in SEEDS10]
    tasks += [("null", sc, s, M[sc]["null"]) for sc in SCS for s in SEEDS10]
    tasks += [(k, sc, s, M[sc][k]) for k in ("W1", "W2") for sc in SCS for s in SEEDS10]
    tasks += [("na", sc, s, M[sc]["na"]) for sc in ("S2", "S3") for s in SEEDS10]
    t0, res = time.time(), {}
    with mp.Pool(WORKERS, initializer=_init_mix) as p:
        for (k, sc, s), rec, dt in p.imap_unordered(_run_mix, tasks):
            res[(k, sc, s)] = rec
    log(f"{len(tasks)} runs, {(time.time() - t0) / 60:.1f} min ({WORKERS} workers)")
    # checks
    D0 = Data()
    ok_a = all(same(res[("na", "S1", s)][f], D0.get("na", f, "S1", [s])[0]) for s in SEEDS10 for f in CMP_FIELDS)
    ok_0 = all(same(res[("null", sc, s)][f], D0.get("ctrl", f, sc, [s])[0]) for sc in SCS for s in SEEDS10
               for f in ("incidence", "prevalence", "exposed", "S", "recovered", "deaths"))
    pc = [np.allclose(np.nan_to_num(r["prot_counts"], nan=-1),
                      np.nan_to_num(0.5 * r["caution"] + 0.5 * r["stay_share"], nan=-1), rtol=0, atol=1e-12)
          for r in res.values()]
    log(f"CHECK mix (A, B, C) reproduces stand-in (a) (C74, S1, seeds 0-9) bit for bit in {CMP_FIELDS}: {ok_a}")
    log(f"CHECK mix (0, 0, 1) reproduces the control bit for bit (S1-S3, seeds 0-9; incidence, prevalence, exposed, S, "
        f"recovered, deaths): {ok_0}")
    log(f"CHECK share formula 0.5 x caution + 0.5 x stay share == count formula within 1e-12: {sum(pc)}/{len(pc)} runs")
    arr = {f"{k}|{sc}|{s}#{f}": v for (k, sc, s), rec in res.items() if k != "null" and not (k == "na" and sc == "S1")
           for f, v in rec.items()}
    np.savez(RUNS3B, **arr)
    if not (ok_a and ok_0 and all(pc)):
        log("STOP (C92): a check failed; nothing else in 3b is computed.")
        sys.exit(1)
    report3b(log)


def report3b(log):
    from scipy.stats import t as tdist
    D = Data(extra=[RUNS3B])
    out = {}
    log("\nMEASURES vs the same-seed control (C66 code): mean +/- SE (n) of per-run values")
    kinds = ["arm1", "W1", "W2", "na", "nb", "arm2"]
    PR = {}
    for sc in SCS:
        log(f"=== {sc}")
        for k in kinds:
            for seeds in ([SEEDS3] if k == "arm2" else [SEEDS3, SEEDS10]):
                if k == "arm2" and sc == "S3" and not A2S3:
                    continue
                pr = per_run(D, k, sc, seeds)
                PR[(sc, k, len(seeds))] = pr
                log(f"  {NAME[k]:13s} seeds 0-{seeds[-1]}: peak reduction {fms(pr['peak_red'])} | final S "
                    f"{fms(pr['final_S'])} | stretch {fms(pr['stretch'], '.3f')}")
    out["measures"] = {"|".join(map(str, k)): {m: v.tolist() for m, v in pr.items()} for k, pr in PR.items()}
    log("\nPREDICTIONS (paired by seed, seeds 0-9, peak reduction; SE = SD of paired differences / sqrt(n)):")
    pred = {}
    for sc in SCS:
        for lab, x, y, kind in (("W1 beats arm 1 by > 2 SE", "W1", "arm1", "gt"),
                                ("W2 beats W1 by > 2 SE", "W2", "W1", "gt"),
                                ("W2 within 5 points of stand-in (a)", "W2", "na", "within")):
            d = PR[(sc, x, 10)]["peak_red"] - PR[(sc, y, 10)]["peak_red"]
            m, se, n = ms(d)
            t = m / se
            ok = (t > 2) if kind == "gt" else (abs(m) < 0.05)
            pred[f"{sc}|{lab}"] = dict(mean=m, se=se, n=n, t=t, holds=bool(ok))
            log(f"  {sc} | {lab}: {x} - {y} = {100 * m:+.2f} points +/- {100 * se:.2f} (n {n}; mean/SE {t:+.2f}; "
                f"t(0.975, {n - 1}) = {tdist.ppf(0.975, n - 1):.2f}) -> {'HOLDS' if ok else 'FAILS'}")
    log("\nDECOMPOSITION of the arm 1 -> arm 2 gap in peak reduction (mean per-run values; points; share of the gap):")
    dec = {}
    for sc in (SCS if A2S3 else ("S1", "S2")):
        for n in (3, 10):
            steps = ["arm1", "W1", "W2", "na", "nb", "arm2"]
            v = {k: float(np.mean(PR[(sc, k, 3 if k == "arm2" else n)]["peak_red"])) for k in steps}
            gap = v["arm2"] - v["arm1"]
            lab = {"W1": "starting early", "W2": "stay home at the same level", "na": "level",
                   "nb": "habits", "arm2": "the rest"}
            parts = [(f"{NAME[a]} -> {NAME[b]} ({lab[b]})", v[b] - v[a]) for a, b in zip(steps, steps[1:])]
            share_w2 = (v["W2"] - v["arm1"]) / gap
            dec[f"{sc}|{n}"] = dict(values=v, gap=gap, steps=[(a, d, d / gap) for a, d in parts], share_w2=share_w2)
            log(f"  {sc}, seeds 0-{n - 1}{'' if n == 3 else ' (information; arm 2 still seeds 0-2)'}: "
                + ", ".join(f"{NAME[k]} {100 * x:.1f}%" for k, x in v.items()) + f"; gap {100 * gap:+.1f} points")
            for a, d in parts:
                log(f"      {a}: {100 * d:+.1f} points ({100 * d / gap:+.1f}% of the gap)")
            if n == 3:
                pred[f"{sc}|early + stay home > half of the gap"] = dict(share=share_w2, holds=bool(share_w2 > 0.5))
                log(f"    {'INFORMATION (C92 predicts S1 and S2 only):' if sc == 'S3' else 'PREDICTION'} starting early + stay home (arm 1 -> W2) explain > half: {100 * share_w2:.1f}% -> "
                    f"{'HOLDS' if share_w2 > 0.5 else 'FAILS'}")
    out.update(predictions=pred, decomposition=dec)
    json.dump(out, open(os.path.join(OUT, f"s3b_whatif{'_S3arm2' if A2S3 else ''}.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


# ------------------------------------------------------------------ protection over time (C92 3a)

def _run_c55(task):
    """C55's exact calls (step19.run_one / step12.run_arm1), keeping the full output."""
    from population import build_population
    from shared_world import run_shared_world, AlwaysNormal, CBFArm1
    kind, sc, seed = task
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop = _G["pop"]
    o = run_shared_world(N=s19.N, seed=seed, decision=CBFArm1() if kind == "arm1" else AlwaysNormal(), days=600,
                         f_D=pop.vulnerability, window=7, detection_rate=0.7, **s19.SCEN[sc])
    rec = s19.make_record(o, kind)
    rec["prot_counts"] = protection_counts(o)
    return task, rec


def section3a():
    log = Tee(os.path.join(OUT, f"s3a_protection{'_S3arm2' if A2S3 else ''}.log"))
    log("C92 3a - protection(t) = 1 - mean susceptibility multiplier among S + E deciders (stay 0, precautions 0.5, "
        "normal 1; arm 1's S^B 0.5)")
    if not os.path.exists(RUNS3A):
        tasks = [(k, sc, s) for k in ("arm1", "ctrl") for sc in SCS for s in SEEDS10]
        t0, res = time.time(), {}
        with mp.Pool(WORKERS) as p:
            for t, rec in p.imap_unordered(_run_c55, tasks):
                res[t] = rec
        log(f"re-ran arm 1 and the control with C55's calls: {len(tasks)} runs, {(time.time() - t0) / 60:.1f} min")
        c = np.load(s19.C55_CACHE)
        bad = [(t, f) for t, rec in res.items() for f in ("incidence", "prevalence", "exposed", "S", "awareness_signal",
                                                           "recovered", "deaths", "H_eod", "caution")
               if not np.array_equal(rec[f], c[f"arm1|{t[0]}|{t[1]}|{t[2]}#{f}"], equal_nan=True)]
        log(f"CHECK re-runs equal C55's cache bit for bit (every stored series, 60 runs): {not bad} {bad[:5]}")
        if bad:
            log("STOP (C92 3a): re-runs differ from C55's cache.")
            sys.exit(1)
        np.savez(RUNS3A, **{f"{k}|{sc}|{s}#prot": rec["prot_counts"] for (k, sc, s), rec in res.items()})
    R = np.load(RUNS3A)
    D = Data(extra=[RUNS3B])

    def prot(kind, sc, seeds):
        if kind in ("arm1", "ctrl"):
            return np.array([R[f"{kind}|{sc}|{s}#prot"] for s in seeds])
        if kind in ("W1", "W2") or (kind == "na" and sc != "S1"):
            return D.get(kind, "prot_counts", sc, seeds)
        return 0.5 * D.get(kind, "caution", sc, seeds) + 0.5 * D.get(kind, "stay_share", sc, seeds)

    ctrl0 = all(np.nanmax(np.abs(prot("ctrl", sc, SEEDS10))) == 0 for sc in SCS)
    na = prot("na", "S1", SEEDS10)
    lvl = float(np.nanmean(na[:, 15:31]))
    log(f"CHECK control's protection is 0 on every day (S1-S3, seeds 0-9): {ctrl0}")
    log(f"CHECK stand-in (a), S1, seeds 0-9: mean protection days 15-30 = {lvl:.4f}; within 0.41-0.44: "
        f"{0.41 <= lvl <= 0.44} (0.1465 + 0.5 x 0.5630 = 0.4280)")
    log("  information, stand-in (a) S1 mean protection by window: " + ", ".join(
        f"days {a}-{b} {np.nanmean(na[:, a:b + 1]):.4f}" for a, b in ((0, 14), (15, 30), (31, 60), (61, 120),
                                                                      (121, 200), (201, 599))))
    if not (ctrl0 and 0.41 <= lvl <= 0.44):
        log("STOP (C92 3a): a check failed.")
        sys.exit(1)
    kinds = ["ctrl", "arm1", "arm2"] + [f"q{k}" for k in s19.RULES] + ["na", "nb", "W1", "W2"]
    out = {}
    log("\nmean protection over days with deciders, per run, then mean +/- SE (n) over runs:")
    log("  (i) days 0..first death day d (signal still 0) | (ii) days 0..same-seed control's peak day | "
        "(iii) days with E + I > 0")
    for sc in SCS:
        log(f"=== {sc}")
        cpk = D.get("ctrl", "prevalence", sc, SEEDS10).argmax(1)
        for k in kinds:
            for seeds in ([SEEDS3] if k == "arm2" else [SEEDS3, SEEDS10]):
                if k == "arm2" and sc == "S3" and not A2S3:
                    continue
                P = prot(k, sc, seeds)
                dth = D.get(k, "deaths", sc, seeds)
                act = (D.get(k, "exposed", sc, seeds) + D.get(k, "prevalence", sc, seeds)) > 0
                w = {"i": [], "ii": [], "iii": []}
                for j, s in enumerate(seeds):
                    nz = np.flatnonzero(dth[j] > 0)                 # a run with no death: (i) undefined, counted
                    w["i"].append(np.nanmean(P[j, :int(nz[0]) + 1]) if nz.size else np.nan)
                    w["ii"].append(np.nanmean(P[j, :cpk[s] + 1]))
                    w["iii"].append(np.nanmean(P[j][act[j]]))
                out[f"{sc}|{k}|{len(seeds)}"] = {a: [float(x) for x in v] for a, v in w.items()}
                log(f"  {NAME[k]:13s} seeds 0-{seeds[-1]}: (i) {fms(w['i'])} | (ii) {fms(w['ii'])} | "
                    f"(iii) {fms(w['iii'])}")
    json.dump(out, open(os.path.join(OUT, f"s3a_protection{'_S3arm2' if A2S3 else ''}.json"), "w"), indent=1)


def _old_rows_same(log, name, pick):
    """The S3 additions recompute every earlier row from the same saved runs; each must equal the earlier JSON."""
    a = json.load(open(os.path.join(OUT, f"{name}.json")))
    b = json.load(open(os.path.join(OUT, f"{name}_S3arm2.json")))
    a, b = pick(a), pick(b)
    same_ = all(json.dumps(b.get(k)) == json.dumps(v) for k, v in a.items())
    log(f"CHECK every earlier row ({len(a)}) unchanged in the recomputation: {same_}; rows added: "
        f"{sorted(set(b) - set(a))}")
    if not same_:
        log("STOP: an earlier row changed.")
        sys.exit(1)


def s3_figures():
    global A2S3
    A2S3 = True
    section2(("S3",), "s2_figures_S3arm2.log")


def comparison_labels():
    section2(("S1", "S2"), "s2_figures_labels.log", comparison_only=True)


def s3_whatif():
    global A2S3
    A2S3 = True
    log = Tee(os.path.join(OUT, "s3b_whatif_S3arm2.log"))
    log("C92 3b with arm 2's S3 runs, from the saved what-if runs (s3b_runs.npz); no new runs.")
    report3b(log)
    for part in ("measures", "decomposition", "predictions"):
        _old_rows_same(log, "s3b_whatif", lambda d, part=part: d[part])


def s3_protection():
    global A2S3
    A2S3 = True
    section3a()
    _old_rows_same(print, "s3a_protection", lambda d: d)


# ------------------------------------------------------------------ re-decide-rate test (C93)

def _init4():
    import step22_noreaction as s22
    s22._init()
    _G["s22"] = s22


def _run4(task):
    from population import build_population
    from shared_world import run_shared_world
    from arm3 import Arm3RuleV2
    kind, sc, seed, p = task
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop, t0 = _G["pop"], time.time()
    if kind.startswith("q"):                                    # step19.run_one's call, p varied
        dec = Arm3RuleV2(int(kind[1:]), pop)
    else:                                                       # step22._run's stand-in (b), p varied
        s22 = _G["s22"]
        dec = s22.Matched(s22._NoModel(), s22._MemStore(), pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
        dec.setup(s22._G["cells"], np.random.default_rng([seed, s22.STREAM]))
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=600, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=p, stop_deciding_when_no_infection=True, **s19.SCEN[sc])
    rec = s19.make_record(o, kind)
    info = dict(seconds=time.time() - t0)
    if kind == "nb":
        info.update(drawn=dec.drawn, decisions=int(np.array(dec.days)[:, 1].sum()), fallback_cells=dec.fallback_cells)
    return task, rec, info


def key4(t):
    return f"{t[0]}|{t[1]}|{t[2]}|p{t[3]}"


def s4_timing():
    log = Tee(os.path.join(OUT, "s4_timing.log"))
    tasks = [(f"q{k}", "S1", 0, p) for p in (1.0, 0.1) for k in s19.RULES] + [("nb", "S1", 0, 1.0)]
    t0, sec = time.time(), {}
    with mp.Pool(WORKERS, initializer=_init4) as pool:
        for t, rec, info in pool.imap_unordered(_run4, tasks):
            sec[t] = info["seconds"]
            log(f"  {t}: {info['seconds']:.0f} s")
    wall = time.time() - t0
    q1 = np.mean([sec[(f"q{k}", "S1", 0, 1.0)] for k in s19.RULES])
    q01 = np.mean([sec[(f"q{k}", "S1", 0, 0.1)] for k in s19.RULES])
    # time per run taken as linear in p between the two measured ends
    per_p = {p: q01 + (q1 - q01) * (p - 0.1) / 0.9 for p in PS}
    cpu_q = sum(per_p[p] for p in PS) * 5 * 3 * 10
    cpu_nb = sec[("nb", "S1", 0, 1.0)] * 10 * len(PS)            # upper bound: every p at p = 1.0's time
    log(f"wall {wall:.0f} s for {len(tasks)} runs. Rule run, S1 seed 0: mean {q01:.0f} s at p = 0.1, {q1:.0f} s at "
        f"p = 1.0; stand-in (b) at p = 1.0 {sec[('nb', 'S1', 0, 1.0)]:.0f} s")
    log(f"ESTIMATE (linear in p; S2/S3 taken as S1): rules {cpu_q / 60:.0f} CPU-min, stand-in (b) <= {cpu_nb / 60:.0f} "
        f"CPU-min; over {WORKERS} workers ~ {(cpu_q + cpu_nb) / WORKERS / 60:.0f} min wall")


def section4():
    log = Tee(os.path.join(OUT, "s4_sweep_run.log"))
    tasks = [(f"q{k}", sc, s, p) for p in PS for sc in SCS for k in s19.RULES for s in SEEDS10]
    tasks += [("nb", "S1", s, p) for p in PS for s in SEEDS10]
    arr, info = {}, {}
    if os.path.exists(RUNS4):                                  # resume
        z = np.load(RUNS4)
        arr = {k: z[k] for k in z.files}
        info = json.load(open(RUNS4 + ".info.json"))
    todo = [t for t in tasks if key4(t) not in info]
    log(f"C93 runs: {len(tasks)} in all, {len(tasks) - len(todo)} already done, {len(todo)} to run ({WORKERS} workers)")
    # slowest first (p = 1.0) keeps the pool busy at the end
    todo.sort(key=lambda t: -t[3])
    t0, n = time.time(), 0
    with mp.Pool(WORKERS, initializer=_init4) as pool:
        for t, rec, inf in pool.imap_unordered(_run4, todo):
            for f, v in rec.items():
                arr[f"{key4(t)}#{f}"] = v
            info[key4(t)] = inf
            n += 1
            if n % 40 == 0 or n == len(todo):
                np.savez(RUNS4, **arr)
                json.dump(info, open(RUNS4 + ".info.json", "w"))
                log(f"  {n}/{len(todo)} done, {(time.time() - t0) / 60:.1f} min")
    report4()


def report4():
    import step26_methods as m26
    log = Tee(os.path.join(OUT, "s4_sweep.log"))
    z = np.load(RUNS4)
    info = json.load(open(RUNS4 + ".info.json"))
    D = Data()
    g = lambda kind, sc, p, f, seeds=SEEDS10: np.array([z[f"{kind}|{sc}|{s}|p{p}#{f}"] for s in seeds])  # noqa: E731
    log("C93 - re-decide-rate test (A41's E2), arm 3's five Qwen rules; stand-in (b) as a placebo check of the measures "
        "(not a stand-in for arm 2). EXPLORATORY.")
    # checks
    bad = [(k, sc, s, f) for k in [f"q{r}" for r in s19.RULES] for sc in SCS for s in SEEDS10 for f in CMP_FIELDS
           if not same(z[f"{k}|{sc}|{s}|p0.3#{f}"], D.get(k, f, sc, [s])[0])]
    log(f"CHECK p = 0.3 reproduces C66's runs bit for bit (150 runs; {CMP_FIELDS}): {not bad} {bad[:5]}")
    ninfo = json.load(open(os.path.join(NR, "runs_info.json")))
    bad_nb = [(s, f) for s in SEEDS10 for f in CMP_FIELDS if not same(z[f"nb|S1|{s}|p0.3#{f}"], D.get("nb", f, "S1", [s])[0])]
    bad_nb += [(s, k) for s in SEEDS10 for k in ("drawn", "decisions") if info[f"nb|S1|{s}|p0.3"][k] != ninfo[f"nb|{s}"][k]]
    log(f"CHECK p = 0.3 reproduces C74's stand-in (b) runs bit for bit (10 runs; same fields, answers drawn, decisions): "
        f"{not bad_nb} {bad_nb[:5]}")
    if bad or bad_nb:
        log("STOP (C93): a check failed.")
        sys.exit(1)

    def score(kind, sc, p):
        ctrl = lambda f: D.get("ctrl", f, sc, SEEDS10)  # noqa: E731
        pr = s19.per_run(lambda kk, f: g(kind, sc, p, f), kind, ctrl)
        deaths = g(kind, sc, p, "deaths")
        case = dict(sig28=m26.sig(deaths, 28), sig7=g(kind, sc, p, "awareness_signal"), cau=g(kind, sc, p, "caution"),
                    prev=g(kind, sc, p, "prevalence"), exp=g(kind, sc, p, "exposed"), S=g(kind, sc, p, "S"))
        with warnings.catch_warnings(), np.errstate(all="ignore"):
            warnings.simplefilter("ignore")
            _, r = m26._score_case((kind, case))
        res = dict(peak_red=ms(pr["peak_red"]), final_S=ms(pr["final_S"]), stretch=ms(pr["stretch"]))
        for w in ("28", "7"):
            dr = [x for x in r[w]["dr"] if x is not None]
            e = r[w]["e26"]
            res[f"e24_{w}"] = (float(np.mean(dr)) if dr else None, len(dr))
            res[f"e26_{w}"] = (e["verdict_rev"], e["all_rev"], e["n"])
        return res

    out = {}
    for sc in SCS:
        log(f"\n=== {sc}: per rule and p; mean (n = 10 runs; E24 mean over runs where defined, n in brackets); "
            f"E26 verdict (runs meeting all three / n)")
        log("rule | p | peak reduction % | final S | stretch | E24 28-day | E26 28-day | E24 7-day | E26 7-day")
        for k in [f"q{r}" for r in s19.RULES]:
            for p in PS:
                r = score(k, sc, p)
                out[f"{k}|{sc}|{p}"] = r
                log(f"{NAME[k]} | {p} | {100 * r['peak_red'][0]:.1f} | {r['final_S'][0]:.4f} | x{r['stretch'][0]:.2f} | "
                    f"{r['e24_28'][0]:+.3f} ({r['e24_28'][1]}) | {r['e26_28'][0]} ({r['e26_28'][1]}/{r['e26_28'][2]}) | "
                    f"{r['e24_7'][0]:+.3f} ({r['e24_7'][1]}) | {r['e26_7'][0]} ({r['e26_7'][1]}/{r['e26_7'][2]})")
    log("\nE26 verdict changes with p (against p = 0.3), per rule, scenario and signal:")
    changes = []
    for sc in SCS:
        for k in [f"q{r}" for r in s19.RULES]:
            for w in ("28", "7"):
                v = {p: out[f"{k}|{sc}|{p}"][f"e26_{w}"][0] for p in PS}
                if len(set(v.values())) > 1:
                    changes.append(f"{sc} {NAME[k]} {w}-day: " + ", ".join(f"p {p} {x}" for p, x in v.items()))
    for c in changes:
        log("  " + c)
    log(f"  {len(changes)} of 30 (rule, scenario, signal) cases change verdict somewhere in p = 0.1-1.0")
    log("\nRules' order (highest first) on mean stretch and on mean E24, per scenario and p; '*' = differs from p = 0.3:")
    orders = {}
    for sc in SCS:
        for m in ("stretch", "e24_28", "e24_7"):
            base = None
            for p in (0.3,) + tuple(x for x in PS if x != 0.3):
                vals = {k: out[f"{k}|{sc}|{p}"][m][0] for k in [f"q{r}" for r in s19.RULES]}
                order = [NAME[k][-1] for k in sorted(vals, key=lambda k: -(vals[k] if vals[k] is not None else -9))]
                base = base or order
                orders[f"{sc}|{m}|{p}"] = order
                log(f"  {sc} {m:8s} p {p}: {' > '.join(order)}{' *' if order != base else ''}")
    log("\nPLACEBO CHECK OF THE MEASURES - stand-in (b) (not a stand-in for arm 2), S1, seeds 0-9:")
    log("p | peak reduction % | E24 28-day | E26 28-day | E24 7-day | E26 7-day | answers drawn (min-max) | decisions")
    for p in PS:
        r = score("nb", "S1", p)
        out[f"nb|S1|{p}"] = r
        dr = [info[f"nb|S1|{s}|p{p}"]["drawn"] for s in SEEDS10]
        dc = [info[f"nb|S1|{s}|p{p}"]["decisions"] for s in SEEDS10]
        log(f"{p} | {100 * r['peak_red'][0]:.1f} | {r['e24_28'][0]:+.3f} ({r['e24_28'][1]}) | {r['e26_28'][0]} "
            f"({r['e26_28'][1]}/{r['e26_28'][2]}) | {r['e24_7'][0]:+.3f} ({r['e24_7'][1]}) | {r['e26_7'][0]} "
            f"({r['e26_7'][1]}/{r['e26_7'][2]}) | {min(dr):,}-{max(dr):,} | {min(dc):,}-{max(dc):,}")
    log("\nPREDICTIONS:")
    log(f"  (1) at least one rule's E26 verdict changes between p = 0.1 and 1.0: {len(changes)} cases -> "
        f"{'HOLDS' if changes else 'FAILS'}")
    for w in ("28", "7"):
        e = [out[f"nb|S1|{p}"][f"e24_{w}"][0] for p in PS]
        mono = all(b < a for a, b in zip(e, e[1:]))
        log(f"  (2) stand-in (b)'s E24 ({w}-day) falls at every step up in p: " + " -> ".join(f"{x:+.3f}" for x in e)
            + f" -> {'HOLDS' if mono else 'FAILS'}")
    for w in ("28", "7"):
        v = {p: out[f"nb|S1|{p}"][f"e26_{w}"][0] for p in (0.2, 0.5)}
        log(f"  (3) stand-in (b) passes E26 ({w}-day) at p = 0.2 and 0.5: {v} -> "
            f"{'HOLDS' if all(x == 'PASS' for x in v.values()) else 'FAILS'}")
    json.dump(dict(scores=out, e26_changes=changes, orders=orders), open(os.path.join(OUT, "s4_sweep.json"), "w"),
              indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


if __name__ == "__main__":
    mp.freeze_support()
    os.makedirs(OUT, exist_ok=True)
    for flag, fn in (("--s2-s3", s3_figures), ("--s3b-s3", s3_whatif), ("--s3a-s3", s3_protection),
                     ("--s2-labels", comparison_labels),
                     ("--s1", section1), ("--s2", section2), ("--s3b", section3b), ("--s3a", section3a), ("--s4-timing", s4_timing),
                     ("--s4", section4), ("--s4-report", report4)):
        if flag in sys.argv:
            fn()
