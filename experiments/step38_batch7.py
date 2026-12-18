"""
Batch 7, Part 1 (register C111): stand-in (c), a belief-matched placebo. EXPLORATORY. NO API CALLS.

Stand-in (c) = stand-in (b) (step22.Matched: arm 2's decision code, answers resampled from arm 2's S1 answers given at
a zero 7-day death figure, stream (seed, 74)) with the cells split by the shown belief level: current action x age band
x belief 0-10. Small cells are merged by C111's rule.

  --check   the pool's shown belief (C81's answer table) lined up row by row with C74's pool; the merges; and, with the
            belief split switched off, stand-in (b)'s stored S1 runs (seeds 0-9) reproduced bit for bit
  --runs    stand-in (c): S1 and S3, seeds 0-9, and C108's settled start (variant B) in S1, seeds 0-9; needs --check
  --report  measures, paired comparisons (C70 grading) and C111's predictions
  --info    added after seeing the report (information only): does the belief split work? Caution by shown belief on day
            60 and how long people keep their action, in (b), (c) and arm 2 (replays, 0 requests), S1, seeds 0-2; caution
            on day 7, before any death in arm 2's runs

Importing step37 blocks the OpenAI SDK and disables the Qwen client, so no request can be sent. Nothing in src/ or
prompts/ and none of step18 is changed. Pools use 8 processes.

Usage:  py -3.14 experiments/step38_batch7.py --check | --runs | --report | --info
"""
import json
import multiprocessing as mp
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
import step37_batch6 as s37  # noqa: E402  (blocks every API path)
import step19_arm3_qwen as s19  # noqa: E402
import step22_noreaction as s22  # noqa: E402
import step23_arm2_s2 as s23  # noqa: E402
from shared_world import NORMAL, PRECAUTIONS, STAY_HOME  # noqa: E402

OUT = os.path.join(ROOT, "results", "batch7")
RUNS = os.path.join(OUT, "c_runs.npz")
CHECKS = os.path.join(OUT, "c_checks.json")
SEEDS3, SEEDS10 = [0, 1, 2], list(range(10))
LEVELS, MIN_CELL = 11, 50                                  # C111: belief 0-10; the cell-size rule
WORKERS = 8
DEATH_DEPENDENT = {"deaths", "awareness_signal", "H_eod"}
ACTS = (NORMAL, PRECAUTIONS, STAY_HOME)
ACT_LAB = {NORMAL: "normal", PRECAUTIONS: "precautions", STAY_HOME: "stay home"}
_G = {}
Tee, ms = s37.Tee, s37.ms


# ------------------------------------------------------------------ pool with the shown belief

def pool_with_belief():
    """C74's zero-signal pool, plus each answer's shown belief from C81's table (same rows, same order)."""
    _, P = s22.load_pool()
    z = np.load(s23.ANS_TABLE)
    m = z["scen"] == 0
    T = {c: z[c][m] for c in ("seed", "day", "x", "action", "band", "stay", "prec", "normal", "eff")}
    same = {c: len(T[c]) == len(P[c]) and bool(np.array_equal(T[c], P[c])) for c in ("seed", "day", "action", "band",
                                                                                      "stay", "prec", "normal")}
    same["zero signal == shown weekly figure 0"] = bool(np.array_equal(T["x"] == 0, P["zero"] == 1))
    k = P["zero"] == 1
    return {**{c: P[c][k] for c in ("action", "band", "stay", "prec", "normal")}, "eff": T["eff"][k].astype(int)}, same


def build_cells(Z, split):
    """(action, band, level) -> answers (n x 3), in pool order. split False: one level 0 = stand-in (b)'s 30 cells.
    Merge rule (C111): a cell under MIN_CELL adds the levels 1, 2, ... steps away on both sides until it has enough;
    the neighbours keep their own cells."""
    A = np.column_stack([Z["stay"], Z["prec"], Z["normal"]])
    cells, merges = {}, []
    lev = Z["eff"] if split else np.zeros(len(A), int)
    for act in ACTS:
        for b in range(10):
            ab = (Z["action"] == act) & (Z["band"] == b)
            n = np.bincount(lev[ab], minlength=LEVELS)
            for L in range(LEVELS if split else 1):
                lo = hi = L
                while n[lo:hi + 1].sum() < MIN_CELL and (lo > 0 or hi < LEVELS - 1):
                    lo, hi = max(lo - 1, 0), min(hi + 1, LEVELS - 1)
                cells[(act, b, L)] = A[ab & (lev >= lo) & (lev <= hi)]
                if split and (lo, hi) != (L, L):
                    merges.append(dict(action=int(act), band=b, level=L, own=int(n[L]), lo=lo, hi=hi,
                                       size=int(n[lo:hi + 1].sum())))
    return cells, merges


class MatchedBelief(s22.Matched):
    """Stand-in (b)'s code; the cell of a prompt also holds its shown belief level (0 for all when the split is off)."""

    def setup(self, cells, rng, split, merged=()):
        super().setup(cells, rng)
        from render_v2 import half_up
        self.level = np.array([half_up(10 * e) for e in self.pop.response_efficacy]) if split else \
            np.zeros(len(self.pop.response_efficacy), int)
        self.split, self.merged, self.drawn_merged = split, set(merged), {}
        return self

    def prompts_for(self, day, agents, view):
        prompts = super().prompts_for(day, agents, view)       # fills self._cell with (action, band)
        for p, i in zip(prompts, agents):
            c = self._cell[p]
            if len(c) == 2:
                self._cell[p] = c + (int(self.level[i]),)
                if self.split:
                    assert s23.parse(p)[6] == self.level[i], (day, i)      # the level is the prompt's own number
        return prompts

    def fetch(self, missing):
        super().fetch(missing)
        for _, prompt in missing:
            c = self._cell[prompt]
            if c in self.merged:
                self.drawn_merged[c] = self.drawn_merged.get(c, 0) + 1


def _init():
    Z, _ = pool_with_belief()
    for split in (False, True):
        cells, merges = build_cells(Z, split)
        _G[split] = (cells, [(m["action"], m["band"], m["level"]) for m in merges])


def _run(task):
    """(split, scenario, seed, variant) -> record; step22._run's calls (stand-in (b)), C99's 1 - m_bar added."""
    import step31_batch3 as s31
    from population import build_population
    from shared_world import run_shared_world
    from step5_arm3_runs import waves
    split, sc, seed, var = task
    if "pop" not in _G:
        _G["pop"] = build_population(N=s19.N, seed=0)
    pop, t0 = _G["pop"], time.time()
    cells, merged = _G[split]
    dec = MatchedBelief(s22._NoModel(), s22._MemStore(), pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
    dec.setup(cells, np.random.default_rng([seed, s22.STREAM]), split, merged)
    inner = dec
    if var == "B":
        dec = s37.Settled(inner, p=0.3, pre_key=f"{sc}|{s19.N}|{seed}|pre")
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=600, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=0.3, stop_deciding_when_no_infection=True, **s19.SCEN[sc])
    rec = s19.make_record(o, "nb")
    rec["m1"] = np.array(waves(rec["incidence"]))
    info = dict(drawn=inner.drawn, fallback=inner.fallback_cells, prot_w=1 - s31.summary(o)["mbar"],
                drawn_merged=[[list(k), v] for k, v in inner.drawn_merged.items()])
    if var == "B":
        info.update(start=dec.start, pre_caution=dec.pre_caution.tolist())
    return task, rec, info, time.time() - t0


def _same(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()


# ------------------------------------------------------------------ --check

def check():
    from population import build_population
    from render_v2 import half_up
    log = Tee(os.path.join(OUT, "c_check.log"))
    log("C111 --check. EXPLORATORY. No API calls.")
    Z, same = pool_with_belief()
    ok_pool = all(same.values())
    log(f"CHECK C81's answer table, S1 rows == C74's pool file row by row: {ok_pool} {same}")
    if not ok_pool:
        log("STOP (C111): the two tables do not line up.")
        sys.exit(1)
    n = len(Z["eff"])
    log(f"pool: {n:,} zero-signal answers; shown belief 0-10: "
        + ", ".join(f"{L}: {int((Z['eff'] == L).sum()):,}" for L in range(LEVELS)))
    pop = build_population(N=s19.N, seed=0)
    lev = np.array([half_up(10 * e) for e in pop.response_efficacy])
    log("people per shown belief level: " + ", ".join(f"{L}: {int((lev == L).sum()):,}" for L in range(LEVELS)))
    cells, merges = build_cells(Z, True)
    own = {k: 0 for k in cells}
    for a, b, e in zip(Z["action"].astype(int), Z["band"].astype(int), Z["eff"]):
        own[(a, b, int(e))] += 1
    big = [v for v in own.values() if v >= MIN_CELL]
    log(f"\n{len(cells)} cells; {len(big)} with at least {MIN_CELL} answers (smallest {min(big):,}, median "
        f"{int(np.median(big)):,}); {len(merges)} merged:")
    log("| current action | age band | belief level | own answers | levels used | answers after merging | people with this "
        "band and level |\n|---|---|---|---|---|---|---|")
    for m in merges:
        m["people"] = int(((lev == m["level"]) & (pop.age_band == m["band"])).sum())
        log(f"| {ACT_LAB[m['action']]} | {m['band']} | {m['level']} | {m['own']} | {m['lo']}-{m['hi']} | {m['size']:,} | "
            f"{m['people']} |")
    short = [m for m in merges if m["size"] < MIN_CELL]
    log(f"cells still under {MIN_CELL} after merging every level: {len(short)}")
    z = np.load(s22.RUNS)
    fields = sorted({k.split("#")[1] for k in z.files if k.startswith("nb|0#")})
    info_b = json.load(open(s22.RUN_FILES["S1"][1]))
    t0, bad = time.time(), []
    with mp.Pool(WORKERS, initializer=_init) as p:
        for (_, _, s, _), rec, info, _ in p.imap_unordered(_run, [(False, "S1", s, "A") for s in SEEDS10]):
            bad += [(s, f) for f in fields if not _same(rec[f], z[f"nb|{s}#{f}"])]
            if info["drawn"] != info_b[f"nb|{s}"]["drawn"]:
                bad.append((s, "drawn"))
    ok = not bad
    log(f"\nCHECK belief split off == stand-in (b)'s stored S1 runs, bit for bit ({len(fields)} fields {fields}, and the "
        f"answers drawn, x 10 seeds): {ok} {bad[:6]} ({time.time() - t0:.0f} s)")
    json.dump(dict(pool=same, split_off_identical=ok, merges=merges, n_cells=len(cells)), open(CHECKS, "w"), indent=1)
    if not ok:
        log("STOP (C111): the split-off check failed.")
        sys.exit(1)


# ------------------------------------------------------------------ --runs

def runs():
    c = json.load(open(CHECKS))
    assert c["split_off_identical"] and all(c["pool"].values()), "--check has not passed"
    log = Tee(os.path.join(OUT, "c_runs.log"))
    tasks = [(True, sc, s, "A") for sc in ("S1", "S3") for s in SEEDS10] + [(True, "S1", s, "B") for s in SEEDS10]
    t0, arr, info = time.time(), {}, {}
    with mp.Pool(WORKERS, initializer=_init) as p:
        for (_, sc, s, v), rec, inf, dt in p.imap_unordered(_run, tasks):
            arr.update({f"{sc}|{v}|{s}#{f}": x for f, x in rec.items()})
            info[f"{sc}|{v}|{s}"] = inf
    np.savez_compressed(RUNS, **arr)
    json.dump(info, open(os.path.join(OUT, "c_runs_info.json"), "w"), indent=1)
    log(f"C111: {len(tasks)} runs of stand-in (c), {(time.time() - t0) / 60:.1f} min, {WORKERS} workers; 0 requests")


# ------------------------------------------------------------------ --report

def grade(m, se, n):
    """C70, bar by n (as C89)."""
    from scipy.stats import t as tdist
    if n < 2 or not np.isfinite(se):
        return np.nan, np.nan, "not graded"
    t = abs(m) / se if se > 0 else (0.0 if m == 0 else np.inf)
    hi = float(tdist.ppf(0.975, n - 1))
    return t, hi, "N" if t <= 2 else ("W" if t <= hi else "C")


def windows(P, deaths, exposed, prev, ctrl_prev):
    """C92 3a's three windows, one value per run (step29.section3a's definitions)."""
    out = {"i": [], "ii": [], "iii": []}
    for j in range(len(P)):
        nz = np.flatnonzero(deaths[j] > 0)
        out["i"].append(np.nanmean(P[j, :int(nz[0]) + 1]) if nz.size else np.nan)
        out["ii"].append(np.nanmean(P[j, :int(ctrl_prev[j].argmax()) + 1]))
        out["iii"].append(np.nanmean(P[j][(exposed[j] + prev[j]) > 0]))
    return {k: np.array(v, float) for k, v in out.items()}


MEAS = [("mean_caution", "mean caution", ".3f"), ("peak_red", "peak reduction", ".3f"), ("final_S", "final S", ".4f"),
        ("stretch", "stretch", ".2f"), ("e24_28", "E24 28-day", "+.3f"), ("e24_7", "E24 7-day", "+.3f"),
        ("i", "protection (i) to first death", ".3f"), ("ii", "protection (ii) to control's peak", ".3f"),
        ("iii", "protection (iii) infection days", ".3f"), ("prot_w", "1 - m_bar (infection-weighted)", ".4f")]
FIELDS = ("caution", "stay_share", "deaths", "awareness_signal", "exposed", "prevalence", "S", "incidence")


def report():
    import step21_arm2_s1 as s21
    import step26_methods as m26
    log = Tee(os.path.join(OUT, "c_report.log"))
    log("C111 - stand-in (c), the belief-matched placebo. EXPLORATORY. No API calls. N = 15,000.")
    C, info = np.load(RUNS), json.load(open(os.path.join(OUT, "c_runs_info.json")))
    chk = json.load(open(CHECKS))
    nb = {"S1": np.load(s22.RUNS), "S3": np.load(s22.RUN_FILES["S3"][0])}
    c55 = np.load(s19.C55_CACHE)
    a2 = {sc: s21.load_arm2(sc) for sc in ("S1", "S3")}
    b3 = os.path.join(ROOT, "results", "batch3")
    fs, fs3 = (json.load(open(os.path.join(b3, f))) for f in ("a2_final_size.json", "a2_final_size_S3arm2.json"))
    pw = json.load(open(os.path.join(ROOT, "results", "free_batch1", "s3a_protection_S3arm2.json")))

    # ---- identity S3 == S1
    fl = sorted({k.split("#")[1] for k in C.files})
    diff = {}
    for s in SEEDS10:
        for f in fl:
            if not _same(C[f"S1|A|{s}#{f}"], C[f"S3|A|{s}#{f}"]):
                diff.setdefault(f, []).append(s)
    ok = set(diff) <= DEATH_DEPENDENT and all(info[f"S1|A|{s}"]["drawn"] == info[f"S3|A|{s}"]["drawn"] for s in SEEDS10)
    log(f"CHECK (c)'s S3 runs == its S1 runs except {sorted(DEATH_DEPENDENT)}, bit for bit, seeds 0-9: {ok}; fields that "
        f"differ (seeds): {diff}")
    if not ok:
        log("STOP (C111): (c)'s S3 runs are not its S1 runs; no S3 comparison is made.")
        sys.exit(1)
    start = all(info[f"S1|B|{s}"]["start"] == dict(S=14990, I=10, other=0) for s in SEEDS10)
    pc = np.array([info[f"S1|B|{s}"]["pre_caution"] for s in SEEDS10])
    log(f"CHECK settled start: every B run starts the world with 10 infected and 14,990 susceptible: {start}; caution at "
        f"seeding {pc[:, 60].mean():.4f} (range {pc[:, 60].min():.4f}-{pc[:, 60].max():.4f}), largest change days 53 -> 60 "
        f"{np.abs(pc[:, 60] - pc[:, 53]).max():.4f} (C108's limit 0.01)")
    dr = {}
    for s in SEEDS10:
        for k, v in info[f"S1|A|{s}"]["drawn_merged"]:
            dr[tuple(k)] = dr.get(tuple(k), 0) + v
    tot = sum(info[f"S1|A|{s}"]["drawn"] for s in SEEDS10)
    log(f"S1 runs, seeds 0-9: {tot:,} answers drawn, {sum(dr.values()):,} of them ({100 * sum(dr.values()) / tot:.2f}%) from "
        f"the {len(chk['merges'])} merged cells ({len(dr)} of these were used); fallback cells used "
        f"{sum(info[f'S1|A|{s}']['fallback'] for s in SEEDS10)}")
    log("  answers drawn per merged cell (action, band, level): "
        + "; ".join(f"{ACT_LAB[k[0]]}/{k[1]}/{k[2]}: {v:,}" for k, v in sorted(dr.items())))

    # ---- series and measures
    def series(kind, sc, seeds):
        if kind == "c":
            return {f: np.array([C[f"{sc}|A|{s}#{f}"] for s in seeds]) for f in FIELDS}
        if kind == "b":
            return {f: np.array([nb[sc][f"nb|{s}#{f}"] for s in seeds]) for f in FIELDS}
        return {f: np.array([a2[sc][s][f] for s in seeds]) for f in FIELDS}

    def measures(kind, sc, seeds):
        R = series(kind, sc, seeds)
        ctrl = {f: np.array([c55[f"arm1|ctrl|{sc}|{s}#{f}"] for s in seeds]) for f in ("prevalence", "incidence")}
        act = (R["exposed"] + R["prevalence"]) > 0
        assert np.allclose(m26.sig(R["deaths"], 7)[act], R["awareness_signal"][act], rtol=0, atol=1e-12), (kind, sc)
        M = s37._t1_measures(R, ctrl)
        M["stretch"] = s19.per_run(lambda k, f: R[f], kind, lambda f: ctrl[f])["stretch"]
        w = windows(0.5 * R["caution"] + 0.5 * R["stay_share"], R["deaths"], R["exposed"], R["prevalence"],
                    ctrl["prevalence"])
        key = {"b": "nb", "arm2": "arm2"}.get(kind)
        if key:                                                  # my windows == C92's stored ones
            st = pw[f"{sc}|{key}|{len(seeds)}"]
            assert all(np.allclose(w[k], st[k], rtol=0, atol=1e-12, equal_nan=True) for k in w), (kind, sc)
            rows = {r["seed"]: r["prot"] for r in (fs3 if (sc, key) == ("S3", "arm2") else fs)[f"{sc}|{key}"]}
            w["prot_w"] = np.array([rows[s] for s in seeds])
        else:
            w["prot_w"] = np.array([info[f"{sc}|A|{s}"]["prot_w"] for s in seeds])
        M.update(w)
        return M

    M = {}
    for sc in ("S1", "S3"):
        for kind in ("arm2", "b", "c"):
            for seeds in ([SEEDS3] if kind == "arm2" else [SEEDS3, SEEDS10]):
                M[(kind, sc, len(seeds))] = measures(kind, sc, seeds)
    log("CHECK the 7-day signal rebuilt from deaths == the stored signal on every active day, and the protection windows "
        "reproduce C92's stored values for (b) and arm 2: True")

    nm = {"arm2": "arm 2", "b": "stand-in (b)", "c": "stand-in (c)"}

    def f1(x, f):
        m, se, n = ms(x)
        return f"{m:{f}} ± {se:{f.replace('+', '')}}" + (f" (n {n})" if n not in (3, 10) else "")

    def e26(M_, w):
        e = M_[f"e26_{w}"]
        return f"{e['pass_iL']}/{e['pass_ii']}/{e['pass_iii']}/{e['all_rev']} of {e['n']} {e['verdict_rev']}"
    out = dict(measures={}, pairs={}, pred={})
    for sc in ("S1", "S3"):
        cols = [("b", 10), ("c", 10), ("b", 3), ("c", 3), ("arm2", 3)]
        log(f"\nMEASURES, {sc} (mean ± SE)\n| measure | " + " | ".join(f"{nm[k]}, seeds 0-{n - 1}" for k, n in cols) + " |\n"
            + "|---" * (len(cols) + 1) + "|")
        for key, lab, f in MEAS:
            log(f"| {lab} | " + " | ".join(f1(M[(k, sc, n)][key], f) for k, n in cols) + " |")
        log("| caution SD | " + " | ".join(f1(M[(k, sc, n)]["sd"], ".3f") for k, n in cols) + " |")
        for w in ("28", "7"):
            log(f"| E26 {w}-day, (i)/(ii)/(iii)/all | " + " | ".join(e26(M[(k, sc, n)], w) for k, n in cols) + " |")
        for k, n in cols:
            m = M[(k, sc, n)]
            out["measures"][f"{k}|{sc}|{n}"] = {**{key: np.asarray(m[key]).tolist() for key, _, _ in MEAS},
                                                "sd": m["sd"].tolist(), "e26_28": m["e26_28"], "e26_7": m["e26_7"]}

    # ---- paired comparisons
    def pairs(x, y, sc, n, lab):
        log(f"\n{lab}, {sc}, paired on seeds 0-{n - 1} (N no evidence either way, W weak, C clear)\n"
            "| measure | per seed | mean | SE | n | mean/SE | bar | grade |\n|---|---|---|---|---|---|---|---|")
        for key, l2, _ in MEAS:
            d = np.asarray(M[(x, sc, n)][key], float) - np.asarray(M[(y, sc, n)][key], float)
            m, se, k = ms(d)
            t, hi, g = grade(m, se, k)
            out["pairs"][f"{x}-{y}|{sc}|{n}|{key}"] = dict(per=d.tolist(), mean=m, se=se, n=k, t=t, hi=hi, grade=g)
            per = " / ".join(f"{v:+.4f}" for v in d) if n == 3 else "(in JSON)"
            log(f"| {l2} | {per} | {m:+.4f} | {se:.4f} | {k} | {t:.2f} | {hi:.2f} | {g} |")
    pairs("c", "b", "S1", 10, "stand-in (c) - stand-in (b)")
    pairs("c", "b", "S3", 10, "INFORMATION (only the death-dependent rows differ from S1): stand-in (c) - stand-in (b)")
    pairs("arm2", "c", "S1", 3, "arm 2 - stand-in (c)")
    pairs("arm2", "c", "S3", 3, "arm 2 - stand-in (c)")

    # ---- share of the gap
    log("\nSHARE OF THE (b) -> ARM 2 GAP CLOSED BY (c): [mean (c) - mean (b)] / [mean arm 2 - mean (b)]")
    sh = {}
    for sc in ("S1", "S3"):
        for n in (3, 10):
            for key, lab in (("peak_red", "peak reduction"), ("final_S", "final S"), ("stretch", "stretch")):
                b, c_, a = (float(np.mean(M[(k, sc, v)][key])) for k, v in (("b", n), ("c", n), ("arm2", 3)))
                sh[f"{sc}|{n}|{key}"] = (c_ - b) / (a - b)
                log(f"  {sc}, (b) and (c) on seeds 0-{n - 1}{'' if n == 3 else ' (information)'}, {lab}: (b) {b:.4f}, (c) "
                    f"{c_:.4f}, arm 2 {a:.4f} -> {100 * sh[f'{sc}|{n}|{key}']:.1f}%")
    out["share"] = sh

    # ---- settled start
    R = {f: np.array([C[f"S1|B|{s}#{f}"] for s in SEEDS10]) for f in FIELDS}
    B = s37._t1_measures(R, dict(prevalence=np.array([c55[f"arm1|ctrl|S1|{s}#prevalence"] for s in SEEDS10])))
    t1 = json.load(open(os.path.join(ROOT, "results", "batch6", "t1.json")))
    t1 = t1.get("table", t1)
    log("\nSETTLED START (C108 variant B), S1, seeds 0-9. INFORMATION except the prediction below.")
    for lab, m in (("(c), variant A", M[("c", "S1", 10)]), ("(c), variant B", B)):
        log(f"  {lab}: E24 28-day {f1(m['e24_28'], '+.3f')}, 7-day {f1(m['e24_7'], '+.3f')} | E26 28-day {e26(m, '28')}, "
            f"7-day {e26(m, '7')} | caution SD {f1(m['sd'], '.4f')} (range {m['sd'].min():.4f}-{m['sd'].max():.4f}) | mean "
            f"caution {f1(m['mean_caution'], '.3f')} | peak reduction {f1(m['peak_red'], '.3f')} | final S "
            f"{f1(m['final_S'], '.4f')}")
    log(f"  (b), variant B (C108's stored row): {json.dumps(t1.get('nb|S1|B'))}")
    out["settled"] = dict(e24_28=B["e24_28"].tolist(), e24_7=B["e24_7"].tolist(), sd=B["sd"].tolist(), e26_28=B["e26_28"],
                          e26_7=B["e26_7"], all_28=B["all_28"].tolist(), all_7=B["all_7"].tolist())

    # ---- predictions
    log("\nPREDICTIONS (Max; C111's readings)")
    s1, s3 = sh["S1|3|peak_red"], sh["S3|3|peak_red"]
    p1 = s1 >= 0.5 and s3 >= 0.5
    log(f"  1. (c) closes at least half of the peak-reduction gap, seeds 0-2: S1 {100 * s1:.1f}%, S3 {100 * s3:.1f}% -> "
        f"{'HOLDS' if p1 else 'FAILS'}")
    c, b = M[("c", "S1", 10)], M[("b", "S1", 10)]
    v = [c[f"e26_{w}"]["verdict_rev"] for w in ("28", "7")]
    p2 = all(x.startswith("PASS") for x in v)
    log(f"  2a. (c) passes E26 under both signals, S1 seeds 0-9: {v} -> {'HOLDS' if p2 else 'FAILS'}; S3 (information) "
        f"{[M[('c', 'S3', 10)][f'e26_{w}']['verdict_rev'] for w in ('28', '7')]}")
    e = {w: (ms(c[f"e24_{w}"])[0], ms(b[f"e24_{w}"])[0]) for w in ("28", "7")}
    p2b = all(x >= y for x, y in e.values())
    log("  2b. (c)'s mean E24 >= (b)'s, S1 seeds 0-9: " + ", ".join(f"{w}-day {x:+.3f} vs {y:+.3f}" for w, (x, y) in
        e.items()) + f" -> {'HOLDS' if p2b else 'FAILS'}; S3 (information) " + ", ".join(
            f"{w}-day {ms(M[('c', 'S3', 10)][f'e24_{w}'])[0]:+.3f} vs {ms(M[('b', 'S3', 10)][f'e24_{w}'])[0]:+.3f}"
            for w in ("28", "7")))
    nf = {w: int((~np.asarray(B[f"all_{w}"])).sum()) for w in ("28", "7")}
    log(f"  3. settled start: (c) fails E26 in {nf['28']} of 10 runs (28-day) and {nf['7']} of 10 (7-day); at least 6 -> "
        f"28-day {'HOLDS' if nf['28'] >= 6 else 'FAILS'}, 7-day {'HOLDS' if nf['7'] >= 6 else 'FAILS'}")
    out["pred"] = dict(p1=bool(p1), p2a=bool(p2), p2b=bool(p2b), p3=nf)
    json.dump(out, open(os.path.join(OUT, "c_report.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


# ------------------------------------------------------------------ --info (after the report; information only)

SNAP = (60, 90)
BANDS = ((0, 2), (3, 4), (5, 6), (7, 8), (9, 10))


def _snap(task):
    """One S1 run with the actions and health at the start of days 60 and 90 kept."""
    import step18_arm2_run as s18
    import step21_arm2_s1 as s21
    from population import build_population
    from render_v2 import half_up
    from shared_world import run_shared_world
    kind, seed = task
    pop = build_population(N=s19.N, seed=0)
    if kind == "arm2":
        class Rec(s18.Arm2LLM):
            def fetch(self, missing):
                if missing:
                    raise RuntimeError("answer not in store")
        dec = Rec(s22._NoModel(), s22._ReadOnlyStore(os.path.join(s21.run_dir(seed, "S1"), "answers.jsonl")), pop,
                  f"S1|{s19.N}|{seed}", log=lambda *a: None)
    else:
        cells, merged = _G[kind == "c"]
        dec = MatchedBelief(s22._NoModel(), s22._MemStore(), pop, f"S1|{s19.N}|{seed}", log=lambda *a: None)
        dec.setup(cells, np.random.default_rng([seed, s22.STREAM]), kind == "c", merged)
    snap, orig = {}, dec.decide

    def decide(day, agents, view, rng):
        if day in SNAP:
            snap[day] = (view["action"].copy(), np.asarray(view["own_health"]).copy())
        return orig(day, agents, view, rng)
    dec.decide = decide
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=600, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=0.3, stop_deciding_when_no_infection=True, **s19.SCEN["S1"])
    if kind == "arm2":
        ref = np.load(os.path.join(s21.run_dir(seed, "S1"), "outputs.npz"))["incidence"]
    elif kind == "c":
        ref = np.load(RUNS)[f"S1|A|{seed}#incidence"]
    else:
        ref = np.load(s22.RUNS)[f"nb|{seed}#incidence"]
    same = bool(np.array_equal(np.asarray(o["incidence"], float), np.asarray(ref, float)))
    from shared_world import NEVER_ILL
    lev = np.array([half_up(10 * e) for e in pop.response_efficacy])
    (a0, h0), (a1, h1) = snap[SNAP[0]], snap[SNAP[1]]
    nv = h0 == NEVER_ILL
    by = [float(np.mean(a0[nv & (lev >= lo) & (lev <= hi)] != NORMAL)) for lo, hi in BANDS]
    both = nv & (h1 == NEVER_ILL)
    c0, c1 = a0[both] != NORMAL, a1[both] != NORMAL
    rec = s19.make_record(o, "nb")
    return task, same, by, float(c1[c0].mean() - c1[~c0].mean()), float(rec["caution"][7]), \
        int(np.flatnonzero(o["deaths"] > 0)[0])


def info():
    log = Tee(os.path.join(OUT, "c_info.log"))
    log("C111 --info. INFORMATION, added after seeing the report. S1, seeds 0-2. 0 requests.")
    tasks = [(k, s) for k in ("b", "c", "arm2") for s in SEEDS3]
    with mp.Pool(WORKERS, initializer=_init) as p:
        res = {t: r for t, *r in p.imap_unordered(_snap, tasks)}
    ok = all(r[0] for r in res.values())
    log(f"CHECK every run's incidence == its stored run: {ok}")
    if not ok:
        sys.exit(1)
    log("| | share careful on day 60 among never-ill people, by shown belief " + " / ".join(f"{a}-{b}" for a, b in BANDS)
        + " | careful on day 90: careful on day 60 minus not careful | caution, day 7 | first death day |\n|---|---|---|---|---|")
    for k, lab in (("b", "stand-in (b)"), ("c", "stand-in (c)"), ("arm2", "arm 2")):
        R = [res[(k, s)] for s in SEEDS3]
        log(f"| {lab} | " + " / ".join(f"{np.mean([r[1][j] for r in R]):.3f}" for j in range(len(BANDS))) + " | "
            + f"{ms([r[2] for r in R])[0]:+.3f} ± {ms([r[2] for r in R])[1]:.3f} | {ms([r[3] for r in R])[0]:.3f} ± "
            f"{ms([r[3] for r in R])[1]:.3f} | " + " / ".join(str(r[4]) for r in R) + " |")
    json.dump({"|".join(map(str, t)): r for t, r in res.items()}, open(os.path.join(OUT, "c_info.json"), "w"), indent=1)
    Z, _ = pool_with_belief()
    cau, norm_ = Z["stay"] + Z["prec"], Z["action"] == NORMAL
    log("pool, by shown belief " + " / ".join(f"{a}-{b}" for a, b in BANDS) + ": chance an asked normal person turns "
        "careful " + " / ".join(f"{cau[norm_ & (Z['eff'] >= a) & (Z['eff'] <= b)].mean():.3f}" for a, b in BANDS)
        + "; chance an asked careful person stays careful "
        + " / ".join(f"{cau[~norm_ & (Z['eff'] >= a) & (Z['eff'] <= b)].mean():.3f}" for a, b in BANDS))


if __name__ == "__main__":
    mp.freeze_support()
    for flag, fn in (("--check", check), ("--runs", runs), ("--report", report), ("--info", info)):
        if flag in sys.argv:
            fn()
