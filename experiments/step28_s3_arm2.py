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

Grading (C89): within 2 SE no evidence either way; beyond 2 SE but not beyond t(0.975, n - 1) weak; beyond it
clear; n = number of usable runs (4.30 at 3, 12.71 at 2, 2.26 at 10); n = 1 not graded. SE = SD / sqrt(n).

Caution: C66's, i.e. C39's (precautions + stay home among S + E deciders) for stand-in (b) and the rules, C55's
S^B share of S + E for arm 1, as stored in their caches (the same arrays C82-C83 and C87 used).

Usage:  py -3.14 experiments/step28_s3_arm2.py --pre
        py -3.14 experiments/step28_s3_arm2.py --info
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


if __name__ == "__main__":
    if "--pre" in sys.argv:
        pre()
    if "--info" in sys.argv:
        info()
