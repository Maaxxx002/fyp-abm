"""
C89 (PRE-REGISTERED, 16 Dec 2026): arm 2 in S3. No API calls.

--pre   the parts that do not use arm 2's S3 runs (allowed by C89 once committed, while arm 2's S3 seeds run):
        * Part A's first prediction: stand-in (b)'s S3 runs (step22 --sim --scenario S3) bit-identical to its S1 runs
          in incidence, prevalence, exposed, S, recovered, caution (and the other stored series except those that
          depend on deaths), with equal decisions and answers drawn. If not: stop.
        * Part A for stand-in (b) (seeds 0-2; 0-9 information), arm 1 (seeds 0-2 graded; 0-9 information) and the
          five Qwen rules (seeds 0-9, information): caution averaged over days 0-60 (and 0-120, information), all days;
          Delta(s) = S3 - S1, same seed.
        * Part C's stand-in rows: stand-in (b) in S3, seeds 0-9, E24 (lag-0 DR) and E26 (C50 version) under the
          28-day and the 7-day death signal, with C87's code.
        Nothing under results/arm2/S3_N15000_seed* is opened, and step21.make_get (which loads arm 2's runs) is not
        called for S3.
--info  information only, no grading (Max, 16 Dec, after C89 results part 1): arm 1, seeds 0-9, one line per seed for
        S1 and S3 from C55's cache: day of the first reported death, reported deaths by day 60 (0.7 x realised,
        A25, days 0-60 inclusive), caution on days 30, 45 and 60, and the days 0-60 mean caution.
--replay  Part D's data: each S3 run replayed from its stored answers (0 requests), bit for bit against outputs.npz.
--score   Parts A-D for arm 2, run only after all three S3 seeds finished (C88's seed 2 note, f249962): Part B is C81's
        code (step23.parts_bcd with the scenario S3), E24/E26 under both signals are C87's, Part D is C76's regression.

Grading (C89): within 2 SE no evidence either way; beyond 2 SE but not beyond t(0.975, n - 1) weak; beyond it
clear; n = number of usable runs (4.30 at 3, 12.71 at 2, 2.26 at 10); n = 1 not graded. SE = SD / sqrt(n).

Caution: C66's, i.e. C39's (precautions + stay home among S + E deciders) for stand-in (b) and the rules, C55's
S^B share of S + E for arm 1, as stored in their caches (the same arrays C82-C83 and C87 used).

Usage:  py -3.14 experiments/step28_s3_arm2.py --pre
        py -3.14 experiments/step28_s3_arm2.py --info | --replay | --score
"""
import json
import os
import sys

import numpy as np

sys.modules["qwen_client"] = None        # no API path can be reached from this script
sys.modules["openai"] = None
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]

OUT = os.path.join(ROOT, "results", "arm2", "s3_plan")
NR = os.path.join(ROOT, "results", "arm2", "noreaction")
C55 = os.path.join(ROOT, "results", "step7", "step12_runs.npz")
Q19 = os.path.join(ROOT, "results", "step19", "arm3_qwen_runs.npz")
WINDOWS = {"0-60": 61, "0-120": 121}                 # days 0..60 inclusive (main), 0..120 (information)
SEEDS3, SEEDS10 = range(3), range(10)
DEATH_DEPENDENT = {"deaths", "awareness_signal", "H_eod"}


class Tee:
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, s=""):
        print(s, flush=True)
        self.f.write(s + "\n")
        self.f.flush()


def grade(m, se, n):
    from scipy.stats import t as tdist
    if n < 2 or not np.isfinite(se):
        return dict(t=None, hi=None, grade="not graded (n < 2)")
    t = abs(m) / se if se > 0 else float("inf")
    hi = float(tdist.ppf(0.975, n - 1))
    g = "no evidence either way" if t <= 2 else ("weak" if t <= hi else "clear")
    return dict(t=t, hi=hi, grade=g)


def ms(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    return (float(x.mean()) if n else np.nan, float(x.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan, n)


def window_mean(cau, w):
    """Mean caution over days 0..w-1, all days; days with no deciders (NaN) are skipped and counted."""
    c = np.asarray(cau, float)[:, :w]
    fin = np.isfinite(c)
    return np.where(fin.any(1), np.nansum(np.where(fin, c, 0), 1) / np.maximum(fin.sum(1), 1), np.nan), int((~fin).sum())


def standin_identity(log):
    a, b = np.load(os.path.join(NR, "runs.npz")), np.load(os.path.join(NR, "runs_S3.npz"))
    ia = json.load(open(os.path.join(NR, "runs_info.json")))
    ib = json.load(open(os.path.join(NR, "runs_info_S3.json")))
    fields = sorted({k.split("#")[1] for k in b.files})
    differ = {}
    for s in SEEDS10:
        for f in fields:
            x, y = a[f"nb|{s}#{f}"], b[f"nb|{s}#{f}"]
            if not (x.dtype == y.dtype and x.shape == y.shape and x.tobytes() == y.tobytes()):
                differ.setdefault(f, []).append(s)
    same_counts = all(ia[f"nb|{s}"][k] == ib[f"nb|{s}"][k] for s in SEEDS10 for k in ("decisions", "drawn"))
    ok = set(differ) <= DEATH_DEPENDENT and same_counts
    log("PART A, FIRST PREDICTION - stand-in (b): S3 runs vs its S1 runs (C74), seeds 0-9, all 600 days")
    log(f"  stored series compared: {fields}")
    log(f"  bit-identical: {[f for f in fields if f not in differ]}")
    log(f"  differ (seeds): {differ}  <- expected only for the death-dependent series {sorted(DEATH_DEPENDENT)}")
    log(f"  total decisions and answers drawn equal in all 10 runs: {same_counts}")
    log(f"  (daily decision counts are not stored for stand-in runs; only totals are compared)")
    log(f"  => prediction 'Delta exactly 0' {'HOLDS' if ok else 'FAILS - STOP'}")
    return ok, dict(fields=fields, differ=differ, same_counts=same_counts)


def part_a(log):
    c55, q = np.load(C55), np.load(Q19)
    nb1, nb3 = np.load(os.path.join(NR, "runs.npz")), np.load(os.path.join(NR, "runs_S3.npz"))

    def cau(kind, sc, seeds):
        if kind == "arm1":
            return np.array([c55[f"arm1|arm1|{sc}|{s}#caution"] for s in seeds])
        if kind == "nb":
            z = nb1 if sc == "S1" else nb3
            return np.array([z[f"nb|{s}#caution"] for s in seeds])
        return np.array([q[f"{kind}|{sc}|{s}#caution"] for s in seeds])
    rows = [("stand-in (b)", "nb", SEEDS3, "graded"), ("arm 1", "arm1", SEEDS3, "graded (positive control)")]
    rows += [("stand-in (b)", "nb", SEEDS10, "information"), ("arm 1", "arm1", SEEDS10, "information")]
    rows += [(f"rule {k}", f"q{k}", SEEDS10, "information") for k in range(1, 6)]
    out = {}
    for wl, w in WINDOWS.items():
        log(f"\nPART A - mean caution over days {wl} (all days), Delta(s) = S3 - S1, same seed"
            + ("" if wl == "0-60" else " [information]"))
        for lab, kind, seeds, role in rows:
            m1, n1 = window_mean(cau(kind, "S1", seeds), w)
            m3, n3 = window_mean(cau(kind, "S3", seeds), w)
            d = m3 - m1
            m, se, n = ms(d)
            g = grade(m, se, n)
            key = f"{lab}|{seeds[0]}-{seeds[-1]}|{wl}"
            out[key] = dict(S1=m1.tolist(), S3=m3.tolist(), delta=d.tolist(), mean=m, se=se, n=n, nan_days=n1 + n3,
                            role=role, **g)
            tx = "" if g["t"] is None else f"|mean|/SE {g['t']:.2f} vs 2 and {g['hi']:.2f} -> {g['grade']}"
            if se == 0 and m == 0:
                tx = "exactly 0 in every run (not graded: SE 0)"
            per = (" | Delta " + " ".join(f"{v:+.4f}" for v in d)) if len(seeds) == 3 else ""
            log(f"  {lab:13s} seeds {seeds[0]}-{seeds[-1]} ({role}): mean Delta {m:+.4f} +/- {se:.4f} (n {n}; "
                f"days with no deciders skipped {n1 + n3}){per} | {tx}")
    return out


def part_c_standin(log):
    import step26_methods as m26
    b = np.load(os.path.join(NR, "runs_S3.npz"))
    d = {k: np.array([b[f"nb|{s}#{k}"] for s in SEEDS10]) for k in ("deaths", "awareness_signal", "caution",
                                                                     "prevalence", "exposed", "S")}
    act = (d["exposed"] + d["prevalence"]) > 0
    ok7 = bool(np.allclose(m26.sig(d["deaths"], 7)[act], d["awareness_signal"][act], rtol=0, atol=1e-12))
    case = dict(sig28=m26.sig(d["deaths"], 28), sig7=d["awareness_signal"], cau=d["caution"], prev=d["prevalence"],
                exp=d["exposed"], S=d["S"])
    _, r = m26._score_case(("stand-in (b), S3", case))
    log("\nPART C - stand-in (b) in S3, seeds 0-9: E24 (lag-0 DR) and E26 (C50 version) under both death signals")
    log(f"  CHECK 7-day signal rebuilt from deaths == the world's stored signal on every active day: {ok7}")
    out = dict(check_7day=ok7)
    for w in ("28", "7"):
        dr = [x for x in r[w]["dr"] if x is not None]
        e = r[w]["e26"]
        log(f"  {w}-day: E24 DR mean {np.mean(dr):+.3f} (defined {len(dr)}/10) | E26 runs meeting (i) {e['pass_iL']}, "
            f"(ii) {e['pass_ii']}, (iii) {e['pass_iii']}, all {e['all_rev']} of {e['n']} -> {e['verdict_rev']} | "
            f"max-lag DR mean {e['drL_mean']:+.3f}, best lag median {e['lag_median']:+.1f} d")
        out[w] = dict(e24_mean=float(np.mean(dr)), e24_n=len(dr), e24_runs=r[w]["dr"], e26=e)
    return out


def pre():
    os.makedirs(OUT, exist_ok=True)
    log = Tee(os.path.join(OUT, "pre.log"))
    log("C89 --pre: parts that do not use arm 2's S3 runs. No API calls; nothing under results/arm2/S3_N15000_seed* "
        "is opened.")
    ok, ident = standin_identity(log)
    if not ok:
        log("STOP (C89): stand-in (b)'s S3 runs are not identical to its S1 runs. Nothing else is computed.")
        json.dump(dict(identity=ident, stopped=True), open(os.path.join(OUT, "pre.json"), "w"), indent=1)
        sys.exit(1)
    a = part_a(log)
    c = part_c_standin(log)
    json.dump(dict(identity=ident, part_a=a, part_c_standin=c), open(os.path.join(OUT, "pre.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    log(f"\nwritten {os.path.relpath(os.path.join(OUT, 'pre.json'), ROOT)}")


DETECTION_RATE = 0.7          # A25: reported = 0.7 x realised, plain multiplier (CLAUDE.md, Sourcing Pack)


def info():
    """Arm 1 timing, information only (no grading): why seed 0's Part A Delta is large and seeds 1-2's small."""
    os.makedirs(OUT, exist_ok=True)
    log = Tee(os.path.join(OUT, "info_arm1_timing.log"))
    c55 = np.load(C55)
    w = WINDOWS["0-60"]
    log("Arm 1, seeds 0-9, C55's cache (7-day signal, N = 15,000). Information only, no grading.")
    log("first death = first day with a realised (hence reported) death; reported by d60 = 0.7 x realised deaths, "
        "days 0-60 inclusive; caution = C55's S^B share of S + E on that day; mean 0-60 = Part A's window.")
    log(f"{'seed':>4} {'sc':>3} {'1st death':>9} {'rep by d60':>10} {'cau d30':>8} {'cau d45':>8} {'cau d60':>8} "
        f"{'mean 0-60':>9} | {'S3-S1 1st death':>15} {'Delta 0-60':>10}")
    rows = {}
    for s in SEEDS10:
        r = {}
        for sc in ("S1", "S3"):
            g = lambda f: c55[f"arm1|arm1|{sc}|{s}#{f}"]
            dth, cau = g("deaths"), g("caution")
            nz = np.flatnonzero(dth > 0)
            r[sc] = dict(first=int(nz[0]) if nz.size else None, rep60=float(DETECTION_RATE * dth[:w].sum()),
                         c30=float(cau[30]), c45=float(cau[45]), c60=float(cau[60]),
                         m060=float(window_mean(cau[None, :], w)[0][0]))
        for sc in ("S1", "S3"):
            x = r[sc]
            tail = ""
            if sc == "S3":
                dd = (None if r["S1"]["first"] is None or x["first"] is None else x["first"] - r["S1"]["first"])
                tail = f" | {('n/a' if dd is None else f'{dd:+d} d'):>15} {x['m060'] - r['S1']['m060']:+10.4f}"
            log(f"{s:>4} {sc:>3} {str(x['first']):>9} {x['rep60']:10.2f} {x['c30']:8.4f} {x['c45']:8.4f} "
                f"{x['c60']:8.4f} {x['m060']:9.4f}{tail}")
        rows[s] = r
    json.dump(rows, open(os.path.join(OUT, "info_arm1_timing.json"), "w"), indent=1)
    log(f"\nwritten {os.path.relpath(os.path.join(OUT, 'info_arm1_timing.json'), ROOT)}")


# ------------------------------------------------------------------ arm 2's S3 runs (after all three seeds finished)
# C89 Parts A-D with C81's code (step23 -> step21) and C87's E24/E26 code (step26). 0 requests: answers come only from
# each run's answers.jsonl, and a missing answer is an error.

ANS3 = os.path.join(OUT, "answers_table_S3.npz")
A_ARMS = ("arm2", "arm1", "nb") + tuple(f"q{k}" for k in range(1, 6))
A_NAME = {"arm2": "arm 2", "arm1": "arm 1", "nb": "stand-in (b)", **{f"q{k}": f"rule {k}" for k in range(1, 6)}}


def _dreplay(seed):
    """Part D's replay: step23's recorder, with step18's fetch replaced by one that cannot reach an API."""
    import step23_arm2_s2 as s23

    class Rec(s23._Recorder):
        def fetch(self, missing):
            if missing:
                raise RuntimeError(f"{len(missing)} answers not in store")
    s23._Recorder = Rec
    same, n_store, rows = s23._replay("S3", seed)
    return seed, same, n_store, rows


def replay():
    import multiprocessing as mp
    import time
    import step23_arm2_s2 as s23
    log = Tee(os.path.join(OUT, "partD_replay.log"))
    t0 = time.time()
    with mp.Pool(3) as p:
        res = p.map(_dreplay, list(SEEDS3), chunksize=1)
    ok = True
    for seed, same, n_store, rows in res:
        used = len(rows) == n_store
        ok &= same and used
        log(f"S3 seed {seed}: replay from stored answers bit-identical to outputs.npz: {same}; stored answers {n_store:,}, "
            f"every one used once: {used}; x = 0 on {int((rows[:, 3] == 0).sum()):,}")
    if not ok:
        log("STOP (C89 Part D): a replay is not bit-identical, or answers were left unused.")
        sys.exit(1)
    A = np.concatenate([r[3] for r in res])
    np.savez_compressed(ANS3, **{c: A[:, j] for j, c in enumerate(s23.COLS)})
    log(f"{len(A):,} answers; 0 requests; {time.time() - t0:.0f} s; written {os.path.relpath(ANS3, ROOT)}")


def _caution_all():
    """kind -> scenario -> caution, seeds 0-2 (C66's caution: make_record for arm 2; the stored series for the others)."""
    import step21_arm2_s1 as s21
    c55, q = np.load(C55), np.load(Q19)
    nb = {"S1": np.load(os.path.join(NR, "runs.npz")), "S3": np.load(os.path.join(NR, "runs_S3.npz"))}
    out = {k: {} for k in A_ARMS}
    for sc in ("S1", "S3"):
        a2 = s21.load_arm2(sc)
        out["arm2"][sc] = np.array([a2[s]["caution"] for s in SEEDS3])
        out["arm1"][sc] = np.array([c55[f"arm1|arm1|{sc}|{s}#caution"] for s in SEEDS3])
        out["nb"][sc] = np.array([nb[sc][f"nb|{s}#caution"] for s in SEEDS3])
        for k in range(1, 6):
            out[f"q{k}"][sc] = np.array([q[f"q{k}|{sc}|{s}#caution"] for s in SEEDS3])
    return out


def _pline(log, lab, per, g, m, se, n):
    log(f"  {lab}: " + " / ".join(f"{v:+.4f}" for v in per) + f" | mean {m:+.4f} +/- {se:.4f} (n {n}) | "
        + (g["grade"] if g["t"] is None else f"|mean|/SE {g['t']:.2f} vs 2 and {g['hi']:.2f} -> {g['grade']}"))


def arm2_part_a(log):
    C = _caution_all()
    pre_ = json.load(open(os.path.join(OUT, "pre.json")))["part_a"]
    out = {}
    log("PART A - arm 2, caution averaged over days 0-60 (main) and 0-120 (information), Delta(s) = S3 - S1, seeds 0-2.")
    log("  *** NOT INTERPRETED (Max's note on C89): the positive control, arm 1, is not beyond 2 SE on seeds 0-2. ***")
    for wl, w in WINDOWS.items():
        d = {}
        for k in ("arm2", "arm1", "nb"):
            m1, n1 = window_mean(C[k]["S1"], w)
            m3, n3 = window_mean(C[k]["S3"], w)
            d[k] = m3 - m1
            m, se, n = ms(d[k])
            g = grade(m, se, n)
            log(f"  days {wl}, {A_NAME[k]}: S1 " + " / ".join(f"{v:.4f}" for v in m1) + " | S3 "
                + " / ".join(f"{v:.4f}" for v in m3) + f" | days with no deciders skipped {n1 + n3}")
            if not (m == 0 and se == 0):
                _pline(log, f"days {wl}, {A_NAME[k]} Delta", d[k], g, m, se, n)
            out[f"{k}|{wl}"] = dict(S1=m1.tolist(), S3=m3.tolist(), delta=d[k].tolist(), mean=m, se=se, n=n, **g)
        for k, lab in (("arm1", "arm 1"), ("nb", "stand-in (b)")):      # this code gives part 1's numbers again
            assert np.array_equal(np.array(pre_[f"{lab}|0-2|{wl}"]["delta"]), d[k]), (k, wl)
        share = float(d["arm2"].mean() / d["arm1"].mean())
        out[f"share|{wl}"] = share
        log(f"  days {wl}: arm 2's mean Delta / arm 1's mean Delta (seeds 0-2) = {share:+.4f} ({100 * share:+.1f}%)")
    a = out["arm2|0-60"]
    log(f"  PREDICTION |Delta| < 0.05 and within 2 SE of zero: |mean| {abs(a['mean']):.4f}, {a['t']:.2f} SE -> "
        f"{'HOLDS' if abs(a['mean']) < 0.05 and a['t'] <= 2 else 'FAILS'} (reported, not interpreted)")
    out["pred"] = bool(abs(a["mean"]) < 0.05 and a["t"] <= 2)
    plot_a(C, log)
    return out


def plot_a(C, log):
    import csv
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import step29_free_batch1 as s29
    days = np.arange(201)
    D = {k: np.nanmean(C[k]["S3"][:, :201] - C[k]["S1"][:, :201], 0) for k in A_ARMS}
    n_nan = {k: int((~np.isfinite(C[k]["S3"][:, :201] - C[k]["S1"][:, :201])).sum()) for k in A_ARMS}
    log(f"  plot: S3 - S1 caution by day, days 0-200, mean over seeds 0-2 (n = 3 per day; undefined seed-days {n_nan})")
    for k in A_ARMS:
        j = int(np.nanargmin(D[k]))
        log(f"    {A_NAME[k]}: min {D[k][j]:+.4f} on day {j}; max {np.nanmax(D[k]):+.4f} on day {int(np.nanargmax(D[k]))}")
    fig, axs = plt.subplots(2, 1, figsize=(9.6, 7.2), dpi=150, sharex=True, gridspec_kw=dict(hspace=0.22))
    for ax, kinds, title in ((axs[0], ("arm1", "arm2", "nb"), "Arm 1, arm 2 and stand-in (b)"),
                             (axs[1], ("q1", "q2", "q3", "q4", "q5"), "Arm 3, rules 1-5")):
        ax.axhline(0, color=s29.INK2, lw=0.8)
        for k in kinds:
            ax.plot(days, D[k], color=s29.COLOUR[k], lw=2, label=A_NAME[k] + (" (exactly 0)" if k == "nb" else ""))
        s29._style(ax, 200)
        ax.set_title(title, loc="left", fontsize=9.5, color=s29.INK)
        ax.set_ylabel("Share being careful,\nS3 minus S1", color=s29.INK2, fontsize=9)
        ax.legend(frameon=False, fontsize=8.5, loc="lower right", ncol=3, labelcolor=s29.INK)
    lo = min(np.nanmin(v) for v in D.values())
    hi = max(np.nanmax(v) for v in D.values())
    axs[0].set_ylim(1.08 * lo, max(1.25 * hi, 0.05))
    axs[1].set_ylim(1.08 * lo, max(1.25 * hi, 0.05))
    axs[1].set_xlabel("Day", color=s29.INK2, fontsize=9)
    fig.suptitle("Change in caution when deaths come later (S3 minus S1), mean of seeds 0-2", x=0.1, ha="left",
                 fontsize=11, color=s29.INK)
    fig.subplots_adjust(left=0.11, right=0.97, top=0.91, bottom=0.07)
    p = os.path.join(OUT, "partA_S3_minus_S1_caution")
    fig.savefig(p + ".png", facecolor="white")
    plt.close(fig)
    with open(p + ".csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["day"] + [A_NAME[k] for k in A_ARMS])
        for t in days:
            w.writerow([t] + [f"{D[k][t]:.6g}" for k in A_ARMS])
    log(f"  written {os.path.relpath(p, ROOT)}.png and .csv")


def _scored(get, kind, seeds):
    """E24 and E26 under both signals (C87's code), with the 7-day rebuild check."""
    import step26_methods as m26
    d = {f: get(kind, f, seeds) for f in ("deaths", "awareness_signal", "caution", "prevalence", "exposed", "S")}
    act = (d["exposed"] + d["prevalence"]) > 0
    ok7 = bool(np.allclose(m26.sig(d["deaths"], 7)[act], d["awareness_signal"][act], rtol=0, atol=1e-12))
    _, r = m26._score_case((kind, dict(sig28=m26.sig(d["deaths"], 28), sig7=d["awareness_signal"], cau=d["caution"],
                                       prev=d["prevalence"], exp=d["exposed"], S=d["S"])))
    return ok7, r


def _with_nb3(get):
    b = np.load(os.path.join(NR, "runs_S3.npz"))
    return lambda kind, f, seeds: (np.array([b[f"nb|{s}#{f}"] for s in seeds]) if kind == "nb" else get(kind, f, seeds))


def _pair(a, b):
    d = np.asarray([np.nan if v is None else v for v in a], float) - np.asarray([np.nan if v is None else v for v in b],
                                                                                 float)
    m, se, n = ms(d)
    return dict(per=d.tolist(), mean=m, se=se, n=n, **grade(m, se, n))


def arm2_part_b(log, out):
    """C81's Parts B-D (step23.parts_bcd with the scenario S3), regraded with the bar set by n; then both signals."""
    import contextlib
    import io
    import step21_arm2_s1 as s21
    import step23_arm2_s2 as s23
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        get = s23.parts_bcd(out, "S3")
    log(buf.getvalue().rstrip())
    get = _with_nb3(get)
    log("\nPART B, paired differences graded by C89 (the clear bar set by n: 4.30 at n = 3, 12.71 at n = 2; n = 1 not "
        "graded). This replaces the fixed 4.30 bar printed just above.")
    reg = {}
    for k, r in out["partC_arm2"].items():
        m, x = k.split("|")
        g = grade(r["mean"], r["se"], r["n"])
        reg[k] = dict(mean=r["mean"], se=r["se"], n=r["n"], **g)
        log(f"  {m} | arm 2 - {s21.NAME[x]} | {r['mean']:+.4f} (SE {r['se']:.4f}, n {r['n']}) -> " + (g["grade"] if
            g["t"] is None else f"{g['t']:.2f} SE vs 2 and {g['hi']:.2f} -> {g['grade']}"))
    out["partB_graded"] = reg
    log("\nPART B, E24 (lag-0 DR) and E26 (C50 version) under both death signals, seeds 0-2 (C87's code):")
    sc = {}
    for kind in s21.ARMS + ["nb"]:
        ok7, r = _scored(get, kind, SEEDS3)
        sc[kind] = r
        assert ok7, f"{kind}: 7-day signal rebuilt from deaths differs from the stored signal"
        for w in ("28", "7"):
            dr = [x for x in r[w]["dr"] if x is not None]
            e = r[w]["e26"]
            log(f"  {A_NAME[kind]:12s} {w:>2}-day: E24 " + " / ".join("undef" if x is None else f"{x:+.3f}" for x in
                r[w]["dr"]) + (f" | mean {np.mean(dr):+.3f}" if dr else "") + f" (defined {len(dr)}/3) | E26 (i) "
                f"{e['pass_iL']}, (ii) {e['pass_ii']}, (iii) {e['pass_iii']}, all {e['all_rev']} of {e['n']} -> "
                f"{e['verdict_rev']}" + (f" | max-lag DR {e['drL_mean']:+.3f}, best lag {e['lag_median']:+.1f} d"
                                        if e["drL_mean"] is not None else ""))
    log("  CHECK 7-day signal rebuilt from deaths == the world's stored signal on every active day: True (8 arms)")
    out["both_signals"] = sc
    log("  E24, 7-day signal, arm 2 - X, paired on seeds 0-2:")
    out["dr7_pairs"] = {}
    for x in s21.ARMS[1:]:
        p = _pair(sc["arm2"]["7"]["dr"], sc[x]["7"]["dr"])
        out["dr7_pairs"][x] = p
        if p["n"] < 1:
            log(f"    arm 2 - {A_NAME[x]}: undefined in all runs")
        else:
            log(f"    arm 2 - {A_NAME[x]}: {p['mean']:+.4f} (SE {p['se']:.4f}, n {p['n']}) -> " + (p["grade"] if
                p["t"] is None else f"{p['t']:.2f} SE vs 2 and {p['hi']:.2f} -> {p['grade']}"))
    pa, row = out["partB_pass_a"]["arm2|3"], out["partB_rows"]["arm2|3"]
    log("\nPART B, PREDICTIONS:")
    log(f"  pass mark (a) passes: {'HOLDS' if pa['passes'] else 'FAILS'}")
    s1 = json.load(open(s21.OUT_JSON))["partB_rows"]["arm2|3"]["peak_red"]
    log(f"  peak reduction within 10 points of S1's: S1 {s1:.1f}%, S3 {row['peak_red']:.1f}%, difference "
        f"{row['peak_red'] - s1:+.1f} points -> {'HOLDS' if abs(row['peak_red'] - s1) <= 10 else 'FAILS'}")
    v = [sc["arm2"][w]["e26"]["verdict_rev"] for w in ("28", "7")]
    log(f"  E26 passes under both signals: 28-day {v[0]}, 7-day {v[1]} -> "
        f"{'HOLDS' if all(x.startswith('PASS') for x in v) else 'FAILS'}")
    return get, sc


def arm2_part_c(log, out, get, sc):
    import step21_arm2_s1 as s21
    log("\nPART C - placebo comparison, paired on seeds 0-2:")
    P = {k: s21.per_run_measures(get, k, list(SEEDS3)) for k in ("arm2", "nb")}
    res = {f"E24 {w}-day, stand-in (b) - arm 2": _pair(sc["nb"][w]["dr"], sc["arm2"][w]["dr"]) for w in ("28", "7")}
    res["peak reduction, arm 2 - stand-in (b)"] = _pair(P["arm2"]["peak_red"], P["nb"]["peak_red"])
    res["final S, arm 2 - stand-in (b)"] = _pair(P["arm2"]["final_S"], P["nb"]["final_S"])
    for k, p in res.items():
        _pline(log, k, p["per"], p, p["mean"], p["se"], p["n"])
    log("PART C, PREDICTIONS:")
    r = [res[f"E24 {w}-day, stand-in (b) - arm 2"] for w in ("28", "7")]
    log(f"  stand-in (b) - arm 2 on E24 within 2 SE under both signals: 28-day {r[0]['t']:.2f}, 7-day {r[1]['t']:.2f} -> "
        f"{'HOLDS' if all(x['t'] <= 2 for x in r) else 'FAILS'}")
    r = [res["peak reduction, arm 2 - stand-in (b)"], res["final S, arm 2 - stand-in (b)"]]
    log(f"  arm 2 beats stand-in (b) on peak reduction and final S beyond 2 SE: {r[0]['t']:.2f}, {r[1]['t']:.2f} -> "
        f"{'HOLDS' if all(x['t'] > 2 and x['mean'] > 0 for x in r) else 'FAILS'}")
    out["partC_placebo"] = res


def arm2_part_d(log, out):
    import step23_arm2_s2 as s23
    z = np.load(ANS3)
    A = {c: z[c] for c in s23.COLS}
    y, x = A["stay"] + A["prec"], A["x"]
    cell = A["action"] * 10 + A["band"]
    log(f"\nPART D - answer-level slope, S3: {len(y):,} stored answers, each counted once (per seed "
        + " / ".join(f"{int((A['seed'] == s).sum()):,}" for s in SEEDS3) + f"); {len(np.unique(cell))} cells; "
        f"answers on days 0-6 {int((A['day'] < 7).sum()):,}; undefined outcomes {int(np.isnan(y).sum())}")
    log(f"  x: mean {x.mean():.3f}, median {np.median(x):.0f}, max {x.max():.0f}")
    res = {}
    b, se, n, G = s23.fe_ols(y, x, cell, A["seed"])
    g = grade(b[0], se[0], G)
    res["slope"] = dict(b=float(b[0]), se=float(se[0]), n=n, G=G, **g)
    log(f"  SLOPE {b[0]:+.6f} per death in the past week (CR1 SE {se[0]:.6f}, G = {G}, n = {n:,}); {g['t']:.2f} SE vs 2 "
        f"and {g['hi']:.2f} -> {g['grade']}")
    zero = x == 0
    res["zero"] = dict(n=int(zero.sum()), mean=float(y[zero].mean()),
                       per_seed=[float(y[zero & (A["seed"] == s)].mean()) for s in SEEDS3])
    log(f"  ZERO DEATHS: {int(zero.sum()):,} answers ({100 * zero.mean():.1f}%), mean stated caution {y[zero].mean():.4f} "
        f"(per seed " + " / ".join(f"{v:.4f}" for v in res["zero"]["per_seed"]) + ")")
    names = ("x", "xprev", "cum", "norm", "day", "occ", "eff")
    bb, ss, nn, gg = s23.fe_ols(y, np.column_stack([A[c] for c in names]), cell, A["seed"])
    res["slope_controls"] = {c: dict(b=float(bb[j]), se=float(ss[j])) for j, c in enumerate(names)}
    log(f"  WITH THE PROMPT'S OTHER NUMBERS (G = {gg}, n = {nn:,}): " + "; ".join(
        f"{c} {bb[j]:+.6f} (SE {ss[j]:.6f}, {abs(bb[j]) / ss[j]:.2f} SE)" for j, c in enumerate(names)))
    q90 = float(np.percentile(x, 90))
    top = x >= q90
    m2 = zero | top
    bl, sel, nl, Gl = s23.fe_ols(y[m2], top[m2].astype(float), cell[m2], A["seed"][m2])
    res["levels"] = dict(q90=q90, n_top=int(top.sum()), mean_top=float(y[top].mean()), adj=float(bl[0]),
                         adj_se=float(sel[0]), n=nl, G=Gl)
    log(f"  LEVELS (information): 90th percentile of x = {q90:g}; x >= {q90:g}: {int(top.sum()):,} answers "
        f"({100 * top.mean():.1f}%), mean {y[top].mean():.4f}; raw difference {y[top].mean() - y[zero].mean():+.4f}; "
        f"cell-adjusted {bl[0]:+.4f} (CR1 SE {sel[0]:.4f}, G = {Gl}, n = {nl:,}, {abs(bl[0]) / sel[0]:.2f} SE)")
    log("PART D, PREDICTIONS:")
    log(f"  slope +0.010 to +0.025: {b[0]:+.4f} -> {'HOLDS' if 0.010 <= b[0] <= 0.025 else 'FAILS'}")
    z0 = float(y[zero].mean())
    log(f"  zero-death caution 0.70-0.74: {z0:.4f} -> {'HOLDS' if 0.70 <= z0 <= 0.74 else 'FAILS'}")
    log(f"  with the other numbers the slope shrinks but stays positive: {bb[0]:+.4f} against {b[0]:+.4f} -> "
        f"{'HOLDS' if 0 < bb[0] < b[0] else 'FAILS'}")
    out["partD_slope"] = res


def score():
    log = Tee(os.path.join(OUT, "score.log"))
    log("C89 --score: arm 2 in S3 (seeds 0-2, all finished; blinding ended with C88's seed 2 note). No API calls.")
    if not os.path.exists(ANS3):
        log("Part D's replay has not passed; run --replay first.")
        sys.exit(1)
    out = {"partA": arm2_part_a(log)}
    log("")
    get, sc = arm2_part_b(log, out)
    arm2_part_c(log, out, get, sc)
    arm2_part_d(log, out)
    json.dump(out, open(os.path.join(OUT, "score.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    log(f"\nwritten {os.path.relpath(os.path.join(OUT, 'score.json'), ROOT)}")


if __name__ == "__main__":
    if "--pre" in sys.argv:
        pre()
    if "--info" in sys.argv:
        info()
    if "--replay" in sys.argv:
        replay()
    if "--score" in sys.argv:
        score()
