"""
Batch 5 (register C105-C107). EXPLORATORY. NO API CALLS: the OpenAI SDK is blocked and the client's make_client
raises, so no mode can send a request.

  --p1check   C105 checks: parser test (one sentence that should match and one that should not, for each fix) and the
              original 20 printed replies re-coded; writes p1_checks_passed.json only if all pass
  --p1        C105: re-code all 960 stored C103 replies (only after --p1check passed); old vs new; fresh 20
  --p2        C106 re-weighting by belief + C107(c) death figures shown: arm 2 S1/S2 seeds 0-2 replayed (0 requests)
  --p3        C107(a) "% normal" restatements in the 960 replies; C107(b) C100's death effects within 0-7

Never opens results/arm2/S3_N15000_seed*. Nothing the arm-2 runner uses is edited. Pools use at most 8 processes.
Usage:  py -3.14 experiments/step36_batch5.py --p1check | --p1 | --p2 | --p3
"""
import copy
import json
import math
import multiprocessing as mp
import os
import re
import sys
import time

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.modules["openai"] = None                     # no request can be sent from this script
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
import qwen_client as _qc  # noqa: E402  (module only; make_client is disabled below)


def _no_client(*a, **k):
    raise RuntimeError("batch 5 sends no request")


_qc.make_client = _no_client
OUT = os.path.join(ROOT, "results", "batch5")
REASONS = os.path.join(ROOT, "results", "reasons")
MODELS = ("qwen3.8-flash", "qwen3.8-max")
SEED = 1216


class Tee:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        print(s)
        self.f.write(s + "\n")
        self.f.flush()


# ====================================================================== Part 1 (C105): corrected keyword lists
def new_keywords():
    import step34_reasons as s34
    K = copy.deepcopy(s34.KEYWORDS)

    def swap(fact, old, new):
        assert K[fact].count(old) == 1, (fact, old)
        i = K[fact].index(old)
        K[fact][i:i + 1] = new

    # fix 1: "community" about infection -> not in the prompt, not % normal
    swap("pct_normal", r"\bcommunity\b",
         [r"\bcommunity\b(?! (prevalence|transmission|spread|infections?|cases?|outbreak|exposure)\b)"])
    K["not_in_prompt"].append(r"\bcommunity (prevalence|transmission|spread|infections?|cases?|outbreak|exposure)\b")
    # fix 2: "population" is town size only when about the town's size
    swap("town", r"\bpopulation\b",
         [r"\bpopulation (of|size)\b", r"\b(town|town['’]s|our|its) population\b",
          r"\b(small|large|big|tiny|modest) population\b"])
    # fix 3: local "mortality/death rate" -> deaths; age-specific uses stay fatality
    local = ("zero", "no", "local", "town", "town's", "town’s", "community", "current", "recent")
    swap("fatality", r"\bmortality\b",
         ["".join(f"(?<!{w} )" for w in local)
          + r"\bmortality\b(?! (rate |figures? |count )?(in|of|for) (the |our |my )?(town|community|area)\b)",
          r"\b(age[- ]specific|age group['’]?s|age bracket['’]?s|my) death rate\b",
          r"\bdeath rate (for|of|among|in) (my|people (of|in) my|someone (of|in) my|those (of|in) my)\b"])
    K["deaths"] += [r"\b(zero|no|local|town['’]?s?|community|current|recent) (mortality|death)\b",
                    r"\b(mortality|death) (rate|toll|count|figures?) (in|of|for) (the |our |my )?(town|community|area)\b"]
    # fix 4: "precautions work" is belief only
    swap("ease", r"\bwork\b",
         ["".join(f"(?<!{w} )" for w in ("precautions", "precaution", "measures", "they", "precautions will",
                                          "precautions do", "precautions can", "precautions would",
                                          "precautions really", "precautions actually"))
          + r"\bwork\b"])
    # fix 5: missed ease phrasings
    K["ease"] += [r"\b(moderate|moderately|limited|low|high|some|little|reduced|poor|good|full|average|medium|"
                  r"decent|partial) (ability|capacity)\b",
                  r"\bstay(ing)? (at )?home is (\w+ )?(difficult|hard|easy|challenging|tough|feasible|manageable|"
                  r"impractical|possible)\b",
                  r"\b(can|could) only (\w+ )?stay (at )?home\b",
                  r"\b(difficult|hard|challenging|tough) for me to stay\b"]
    # fix 6: "currently" only about the person's own behaviour
    swap("action", r"\bcurrently\b",
         [r"\b(I|I['’]m|I am|I['’]ve|I have been|my)\s+(\w+\s+){0,2}currently\b", r"\bcurrently\s+(I|I['’]m)\b"])
    # fix 7: missed totals
    K["total"] += [r"\bdeaths? already\b", r"\balready [\d,]+ (people )?(deaths?|died)\b",
                   r"\b(deaths|died|fatalities)\b[^.;]{0,40}\bover (the )?(past |last |first )?(?!7\b)\d+ days\b",
                   r"\bto date\b"]
    # fix 8: a percentage is % normal only when it is about what people are doing
    pct = (r"\b\d+(\.\d+)? ?(%|percent\b)( of (the )?(people|town|townspeople|residents|population|community|locals|"
           r"others|everyone|neighbou?rs|my town|our town)\b)?((\s+|^)(are|is|were|was|already|currently|still|now|"
           r"seem|seems|to be|being))*\s+(normal|normally|going about|carrying on|out\b|acting|living|isolat|staying|"
           r"stay|complian|complying|compliant|taking precautions|behaving|cautious|careful|following|adher|unaffected)")
    swap("pct_normal", r"\d+ ?% of\b", [pct])
    swap("pct_normal", r"\bpercent of\b", [])
    return K


def make_coder(K):
    RX = {f: [re.compile(p, re.IGNORECASE) for p in ps] for f, ps in K.items()}
    return lambda text: sorted(f for f, rxs in RX.items() if any(r.search(text or "") for r in rxs))


# (fix, sentence, fact, should match)
P1_TESTS = [
    (1, "The low community prevalence reduces immediate fear.", "pct_normal", False),
    (1, "The low community prevalence reduces immediate fear.", "not_in_prompt", True),
    (1, "The 30% compliance rate suggests community transmission is high.", "not_in_prompt", True),
    (1, "Most of my community is going about life as usual.", "pct_normal", True),
    (1, "The community seems relaxed.", "pct_normal", True),
    (2, "The disease poses a low threat to the general population.", "town", False),
    (2, "The local mortality rate is 0.13% of the population.", "town", False),
    (2, "With 25 deaths in a town of 15,000, the outbreak is serious.", "town", True),
    (2, "In our small town, deaths are rare.", "town", True),
    (2, "A population of 15,000 is small.", "town", True),
    (3, "The zero mortality rate reduces urgency.", "deaths", True),
    (3, "The zero mortality rate reduces urgency.", "fatality", False),
    (3, "The low local mortality rate (0.13% of the population) is reassuring.", "deaths", True),
    (3, "The low local mortality rate (0.13% of the population) is reassuring.", "fatality", False),
    (3, "My age group's mortality is high.", "fatality", True),
    (3, "The low mortality rate for my age group (3 in 10,000) matters.", "fatality", True),
    (3, "My age group's death rate is high.", "fatality", True),
    (4, "I moderately believe precautions work.", "ease", False),
    (4, "I doubt the precautions will work.", "ease", False),
    (4, "I still need to go to work.", "ease", True),
    (5, "My moderate ability and belief keep me cautious.", "ease", True),
    (5, "My limited ability to stay home matters.", "ease", True),
    (5, "Staying home is moderately difficult for me.", "ease", True),
    (5, "Since staying home is hard, I go out.", "ease", True),
    (5, "I can only moderately stay home.", "ease", True),
    (5, "My moderate belief in precautions matters.", "ease", False),
    (6, "I am currently taking precautions.", "action", True),
    (6, "My currently cautious behaviour is fine.", "action", True),
    (6, "The threat is currently minimal.", "action", False),
    (6, "Only 30% of the town is currently isolating.", "action", False),
    (7, "With 20 deaths already in our small town, it is dangerous.", "total", True),
    (7, "There have been 12 deaths over 60 days.", "total", True),
    (7, "There were 5 deaths in the past week.", "total", False),
    (7, "There were 5 deaths over the past 7 days.", "total", False),
    (8, "The local mortality rate (0.13% of the population) is low.", "pct_normal", False),
    (8, "My age group's 4% fatality rate and belief in precautions matter.", "pct_normal", False),
    (8, "30% of the town is already acting normally.", "pct_normal", True),
    (8, "The 30% compliance rate is low.", "pct_normal", True),
    (8, "Only 30% of the town is currently isolating.", "pct_normal", True),
    (8, "100% of people are living normally.", "pct_normal", True),
]


def load_replies():
    rows = []
    for m in MODELS:
        for ln in open(os.path.join(REASONS, m, "answers.jsonl"), encoding="utf-8"):
            r = json.loads(ln)
            if r["final"] is not None:
                r["model"] = m
                rows.append(r)
    return rows


def draws(n):
    """C105: default_rng(1216); the first draw reproduces C103's 20; the same generator then draws 20 fresh ones from
    the rest."""
    rng = np.random.default_rng(SEED)
    orig = [int(i) for i in rng.choice(n, size=20, replace=False)]
    rest = sorted(set(range(n)) - set(orig))
    fresh = [rest[int(i)] for i in rng.choice(len(rest), size=20, replace=False)]
    return orig, fresh


def part1_check():
    import step34_reasons as s34
    log = Tee(os.path.join(OUT, "p1_check.log"))
    ckf = os.path.join(OUT, "p1_checks_passed.json")
    if os.path.exists(ckf):
        os.remove(ckf)
    K = new_keywords()
    new = make_coder(K)
    ok_all = True
    log("C105 check 1: parser test (new lists)")
    fixes_seen = {}
    for fix, txt, fact, want in P1_TESTS:
        got = fact in new(txt)
        ok = got == want
        ok_all &= ok
        fixes_seen.setdefault(fix, set()).add(want)
        log(f"  fix {fix}: {txt!r} -> {fact} {'matched' if got else 'not matched'} (want "
            f"{'match' if want else 'no match'}) [{'ok' if ok else 'WRONG'}]; old lists: "
            f"{'matched' if fact in s34.code(txt) else 'not matched'}")
    both = all(fixes_seen.get(f) == {True, False} for f in range(1, 9))
    log(f"CHECK 1: {sum(1 for f, t, c, w in P1_TESTS if (c in new(t)) == w)}/{len(P1_TESTS)} as intended; every fix has "
        f"a should-match and a should-not sentence: {both} -> {'PASSED' if ok_all and both else 'FAILED'}")
    ok_all &= both
    # check 2: the original 20
    rows = load_replies()
    orig, fresh = draws(len(rows))
    printed = re.findall(r"^\s+\d+\. \[(\w+), (\w+), ([^\]]+)\] (.*)$",
                         open(os.path.join(REASONS, "report.log"), encoding="utf-8").read(), re.M)
    same = len(printed) == 20 and all(
        rows[i]["model"].split("-")[-1] == p[0] and rows[i]["variant"] == p[1] and rows[i]["sid"] == p[2]
        and repr(rows[i]["reasons"]) == p[3] for i, p in zip(orig, printed))
    log(f"\nC105 check 2: the original 20 (default_rng(1216), first draw); reproduce C103's printed 20: {same}")
    ok_all &= same
    log("| # | model, variant, situation | old codes | new codes | removed | added |\n|---|---|---|---|---|---|")
    for j, i in enumerate(orig):
        r = rows[i]
        o, nw = s34.code(r["reasons"]), new(r["reasons"])
        log(f"| {j + 1} | {r['model'].split('-')[-1]}, {r['variant']}, {r['sid']} | {', '.join(o)} | {', '.join(nw)} | "
            f"{', '.join(sorted(set(o) - set(nw))) or '–'} | {', '.join(sorted(set(nw) - set(o))) or '–'} |")
    expect = {1: ("-", "pct_normal"), 2: ("-", "town"), 5: ("-", "action"), 7: ("+", "total"), 11: ("+", "ease"),
              12: ("+", "ease"), 15: ("-", "action"), 17: ("-", "town"), 19: ("+", "deaths")}
    exp17 = [("+", "deaths"), ("-", "fatality")]
    res = []
    for k, v in list(expect.items()) + [(17, e) for e in exp17] + [(1, ("+", "not_in_prompt"))]:
        r = rows[orig[k - 1]]
        o, nw = set(s34.code(r["reasons"])), set(new(r["reasons"]))
        good = (v[1] in nw and v[1] not in o) if v[0] == "+" else (v[1] in o and v[1] not in nw)
        res.append(good)
        log(f"  #{k}: {v[0]}{v[1]} {'ok' if good else 'NOT AS EXPECTED'}")
    # fix 8 on #17 (the 0.13% no longer gives % normal; "30% of the town is already acting normally" still does), #12
    r17, r12 = rows[orig[16]]["reasons"], rows[orig[11]]["reasons"]
    rx8 = re.compile(K["pct_normal"][-1], re.I)
    f8 = [m.group(0) for m in rx8.finditer(r17)], [m.group(0) for m in rx8.finditer(r12)]
    log(f"  fix 8 on #17: % pattern matches {f8[0]}; on #12: {f8[1]}")
    res.append(f8[0] == ["30% of the town is already acting"] and f8[1] == ["30% complian"])
    log(f"CHECK 2: {sum(res)}/{len(res)} expected changes on the original 20 -> {'PASSED' if all(res) else 'FAILED'}")
    ok_all &= all(res)
    log("\nfinal patterns (the changed facts):")
    for f in K:
        if K[f] != s34.KEYWORDS[f]:
            log(f"  {f}: added {[p for p in K[f] if p not in s34.KEYWORDS[f]]}; removed "
                f"{[p for p in s34.KEYWORDS[f] if p not in K[f]]}")
    log(f"fresh-20 indices (same generator, from the {len(rows) - 20} others): {fresh}")
    json.dump(K, open(os.path.join(OUT, "p1_keywords.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if not ok_all:
        log("STOP (C105): a check failed; nothing re-coded.")
        sys.exit(1)
    json.dump(dict(keywords=K, fresh=fresh, orig=orig), open(ckf, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def p1_measures(rows, coder, eff):
    """C103's (ii)/(iii) measures with a given coder."""
    from scipy.stats import spearmanr
    import step34_reasons as s34
    out = {}
    for m in MODELS:
        val = [r for r in rows if r["model"] == m]
        codes = [set(coder(r["reasons"])) for r in val]
        facts = list(s34.KEYWORDS)
        share = {f: float(np.mean([f in c for c in codes])) for f in facts}
        zero = [c for r, c in zip(val, codes) if r["base"].startswith("P") and r["fact"] != "past_week"]
        bel = [c for r, c in zip(val, codes) if r["fact"] == "belief"]
        e = eff[m]
        rho = float(spearmanr([share[f] for f in s34.FACTS10], [e[f] for f in s34.FACTS10]).statistic)
        out[m] = dict(n=len(val), share=share, deaths_zero=float(np.mean(["deaths" in c for c in zero])),
                      n_zero=len(zero), belief_in_belief=float(np.mean(["belief" in c for c in bel])), n_belief=len(bel),
                      rank=sorted(s34.FACTS10, key=lambda f: -share[f]), rho=rho,
                      rank_eff=sorted(s34.FACTS10, key=lambda f: -e[f]))
    return out


def verdicts(o):
    v3 = all(o[m]["share"]["deaths"] > 0.5 and o[m]["deaths_zero"] > 0.5 for m in MODELS)
    v4 = all(o[m]["rank"][0] != "belief" for m in MODELS)
    v5 = all(o[m]["rho"] < 0.5 for m in MODELS)
    return {"deaths in more than half": v3, "belief mentioned less than its effect suggests": v4, "rho < 0.5 in each": v5}


def part1():
    import step34_reasons as s34
    ckf = os.path.join(OUT, "p1_checks_passed.json")
    if not os.path.exists(ckf):
        raise SystemExit("C105 checks have not passed (--p1check)")
    ck = json.load(open(ckf, encoding="utf-8"))
    assert ck["keywords"] == new_keywords(), "patterns changed since the checks"
    log = Tee(os.path.join(OUT, "p1_recode.log"))
    rows = load_replies()
    log(f"C105: re-coding {len(rows)} stored C103 replies (no requests); "
        + ", ".join(f"{m} {sum(r['model'] == m for r in rows)}" for m in MODELS))
    c103 = json.load(open(os.path.join(REASONS, "report.json")))
    eff = {m: c103[m]["effects"] for m in MODELS}
    old = p1_measures(rows, s34.code, eff)
    for m in MODELS:              # the old coder must reproduce C103's committed numbers
        assert all(abs(old[m]["share"][f] - c103[m]["share"][f]) < 1e-12 for f in old[m]["share"])
        assert abs(old[m]["rho"] - c103[m]["rho"]) < 1e-12
    log("old coder reproduces C103's report.json (shares, rho): True")
    new = p1_measures(rows, make_coder(ck["keywords"]), eff)
    facts = sorted(s34.KEYWORDS, key=lambda f: -old["qwen3.8-flash"]["share"][f])
    log("\n(ii) share of valid replies mentioning each fact; C103 coding (primary) -> new coding (changed after the "
        "spot check)\n| Model | " + " | ".join(facts) + " |\n|---|" + "---|" * len(facts))
    for m in MODELS:
        log(f"| {m.split('-')[-1]} (n {old[m]['n']}) | " + " | ".join(
            f"{old[m]['share'][f]:.2f} → {new[m]['share'][f]:.2f}" for f in facts) + " |")
    for m in MODELS:
        log(f"\n{m}:\n  deaths share in zero-death situations: {old[m]['deaths_zero']:.3f} → {new[m]['deaths_zero']:.3f} "
            f"(n {new[m]['n_zero']}); belief share in belief 0/10 situations: {old[m]['belief_in_belief']:.3f} → "
            f"{new[m]['belief_in_belief']:.3f} (n {new[m]['n_belief']})")
        log(f"  rank by mentions, C103: {old[m]['rank']}\n  rank by mentions, new:  {new[m]['rank']}\n"
            f"  rank by C100 effect (unchanged): {new[m]['rank_eff']}\n"
            f"  Spearman rho: {old[m]['rho']:+.3f} → {new[m]['rho']:+.3f} (10 facts)")
    vo, vn = verdicts(old), verdicts(new)
    log("\nC103's three mention-based predictions, C103 coding -> new coding:")
    for k in vo:
        log(f"  {k}: {'HOLDS' if vo[k] else 'FAILS'} -> {'HOLDS' if vn[k] else 'FAILS'}")
    log("\nC105 predictions (Max):")
    p1 = {m: (new[m]["share"]["town"] < old[m]["share"]["town"], new[m]["share"]["pct_normal"] < old[m]["share"]["pct_normal"],
              new[m]["share"]["deaths"] > old[m]["share"]["deaths"]) for m in MODELS}
    for m in MODELS:
        log(f"  {m}: town falls {p1[m][0]}, % normal falls {p1[m][1]}, deaths rises {p1[m][2]} "
            f"(town {old[m]['share']['town']:.3f}→{new[m]['share']['town']:.3f}; % normal "
            f"{old[m]['share']['pct_normal']:.3f}→{new[m]['share']['pct_normal']:.3f}; deaths "
            f"{old[m]['share']['deaths']:.3f}→{new[m]['share']['deaths']:.3f})")
    log(f"  1. town and % normal fall, deaths rises, in each model -> "
        f"{'HOLDS' if all(all(v) for v in p1.values()) else 'FAILS'}")
    keep = vn == {"deaths in more than half": True, "belief mentioned less than its effect suggests": False,
                  "rho < 0.5 in each": False}
    log(f"  2. the three verdicts stay (holds / fails / fails) -> {'HOLDS' if keep else 'FAILS'}")
    # replies whose codes changed, counted per fact
    coder = make_coder(ck["keywords"])
    ch = {}
    for r in rows:
        o, nw = set(s34.code(r["reasons"])), set(coder(r["reasons"]))
        for f in o - nw:
            ch.setdefault(f, [0, 0])[0] += 1
        for f in nw - o:
            ch.setdefault(f, [0, 0])[1] += 1
    log("\nreplies whose code changed, per fact (lost / gained): "
        + ", ".join(f"{f} −{a}/+{b}" for f, (a, b) in sorted(ch.items())))
    # information only (Max, 16 Dec): fatality coded only through the generic risk patterns
    generic = [r"\bvulnerab", r"\bsevere\b", r"\bhigh[- ]risk\b", r"\blow[- ]risk\b"]
    gen_only = {}
    for lab, fl in (("old", s34.KEYWORDS["fatality"]), ("new", ck["keywords"]["fatality"])):
        assert all(p in fl for p in generic)
        hit = lambda t, ps: [p for p in ps if re.search(p, t or "", re.I)]
        for m in MODELS:
            val = [r for r in rows if r["model"] == m]
            fat = [r for r in val if hit(r["reasons"], fl)]
            only = [r for r in fat if not hit(r["reasons"], [p for p in fl if p not in generic])]
            gen_only[f"{lab}|{m}"] = dict(n=len(val), fatality=len(fat), generic_only=len(only))
            log(f"  fatality only through generic risk patterns ({lab} coding), {m}: {len(only)} of {len(fat)} "
                f"fatality-coded replies ({len(val)} valid)")
    log(f"\n20 fresh replies (default_rng(1216), drawn after the original 20 from the other {len(rows) - 20}):")
    for j, i in enumerate(ck["fresh"]):
        r = rows[i]
        log(f"  {j + 1}. [{r['model'].split('-')[-1]}, {r['variant']}, {r['sid']}] {r['reasons']!r}\n"
            f"      -> {coder(r['reasons'])}   (C103 coding: {s34.code(r['reasons'])})")
    json.dump(dict(old=old, new=new, verdict_old=vo, verdict_new=vn, changed=ch, generic_only=gen_only), open(os.path.join(OUT, "p1_recode.json"),
              "w"), indent=1)


# ====================================================================== Part 2 (C106) + C107(c)
TARGETS = {"B22": None, "B32": (3, 2), "B23": (2, 3)}
PHASES = ("pre_death", "rising_high", "tail")


def shown_levels(pop):
    import render_v2 as r2
    return np.array([r2.half_up(10 * x) for x in pop.response_efficacy], int)


def weights(k):
    import step33_batch4 as s33
    share = np.bincount(k, minlength=11) / k.size
    W = {"B22": np.ones(k.size)}
    for t, ab in TARGETS.items():
        if ab:
            p = s33.shown_probs(*ab)
            W[t] = (p / share)[k]
    return W, share


def _replay(task):
    import render_v2 as r2
    import step18_arm2_run as s18
    import step19_arm3_qwen as s19
    import step21_arm2_s1 as s21
    import step22_noreaction as s22
    from population import build_population
    from shared_world import run_shared_world, NEVER_ILL, NORMAL
    sc, seed = task
    pop = build_population(N=s19.N, seed=0)
    W, _ = weights(shown_levels(pop))

    class RecStore(s22._ReadOnlyStore):
        def __getitem__(self, key):
            v = super().__getitem__(key)
            self.used.append(v["final"])
            return v

    class Rec(s18.Arm2LLM):
        def fetch(self, missing):
            if missing:
                raise RuntimeError(f"{len(missing)} answers not in store")

        def decide(self, day, agents, view, rng):
            if self.refs is None:
                fl = sys._getframe(1).f_locals
                self.refs = (fl["state"], fl["action"])
            ni = view["own_health"] == NEVER_ILL                     # start of day t = end of day t - 1
            care = view["action"] != NORMAL
            self.eod[day - 1] = self.snap(ni, view["action"], care)
            self.store.used = []
            out = super().decide(day, agents, view, rng)
            assert len(self.store.used) == len(agents)
            rep = view["reported_deaths"]
            pw = r2.half_up(min(7, day) * float(view["awareness_signal"]))
            tot = r2.half_up(float(rep.sum()))
            self.ask.append((day, pw, tot, np.asarray(agents, np.int32), view["action"][agents].copy(),
                             [(np.nan, np.nan, np.nan) if f is None else (f["stay_home"], f["precautions"], f["normal"])
                              for f in self.store.used]))
            return out

        def snap(self, ni, act, care):
            cnt = np.bincount(act[ni], minlength=3)
            return cnt, {t: float((w[ni] * care[ni]).sum() / w[ni].sum()) for t, w in W.items()}

    s18.check_template()
    d = s21.run_dir(seed, sc)
    store = RecStore(os.path.join(d, "answers.jsonl"))
    dec = Rec(s22._NoModel(), store, pop, f"{sc}|{s19.N}|{seed}", log=lambda *a: None)
    dec.refs, dec.eod, dec.ask = None, {}, []
    o = run_shared_world(N=s19.N, seed=seed, decision=dec, days=s18.DAYS, f_D=pop.vulnerability, window=7,
                         detection_rate=0.7, redecide_prob=s18.P_REDECIDE, stop_deciding_when_no_infection=True,
                         **s18.SCENARIOS[sc])
    z = np.load(os.path.join(d, "outputs.npz"))
    mine = {k: np.asarray(v) for k, v in o.items() if k != "N"}
    mine["day_stats"] = np.array(dec.days, np.int64).reshape(-1, 5)
    same = set(z.files) == set(mine) and all(z[k].dtype == mine[k].dtype and z[k].shape == mine[k].shape
                                             and z[k].tobytes() == mine[k].tobytes() for k in z.files)
    # end-of-day series: days before the last decision day from the snapshots, later days from the final state
    state, action = dec.refs
    from shared_world import own_health_of
    fin = dec.snap(own_health_of(state) == NEVER_ILL, action, action != NORMAL)
    days = len(o["S"])
    last = max(dec.eod) if dec.eod else -1
    ser = {t: np.zeros(days) for t in W}
    cnt_ok = True
    stored = np.asarray(o["S_by_action"]) + np.asarray(o["E_by_action"])
    for t in range(days):
        c, v = dec.eod[t] if (t <= last and t in dec.eod) else fin
        cnt_ok &= bool(np.array_equal(c, stored[t]))
        for k in W:
            ser[k][t] = v[k]
    active = (np.asarray(o["exposed"]) + np.asarray(o["prevalence"])) > 0
    prev = np.asarray(o["prevalence"], float)
    pk = int(np.argmax(prev))
    # askings
    day = np.concatenate([np.full(len(a[3]), a[0], np.int32) for a in dec.ask])
    pw = np.concatenate([np.full(len(a[3]), a[1], np.int32) for a in dec.ask])
    tot = np.concatenate([np.full(len(a[3]), a[2], np.int32) for a in dec.ask])
    ag = np.concatenate([a[3] for a in dec.ask])
    cur = np.concatenate([a[4] for a in dec.ask])
    ans = np.concatenate([np.array(a[5], float).reshape(-1, 3) for a in dec.ask])
    phase = np.where(tot == 0, 0, np.where((day <= pk) | (prev[day] >= 0.5 * prev[pk]), 1, 2))
    ok = ~np.isnan(ans[:, 0])
    caution = 1 - ans[:, 2]
    stay = ans[:, 0]
    res = dict(n_ask=int(ag.size), n_fallback=int((~ok).sum()), peak=pk)
    doms = {"all": ok}
    for j, p in enumerate(PHASES):
        doms[f"phase {p}"] = ok & (phase == j)
    doms["lately normal"] = ok & (cur == NORMAL)
    doms["lately careful"] = ok & (cur != NORMAL)
    for t, w in W.items():
        wa = w[ag]
        r = {}
        for dn, m in doms.items():
            sw = wa[m].sum()
            c, s = float((wa[m] * caution[m]).sum() / sw), float((wa[m] * stay[m]).sum() / sw)
            r[dn] = dict(n=int(m.sum()), caution=c, stay=s, protection=0.5 * (c + s))
        r["series_active_mean"] = float(ser[t][active].mean()) if active.any() else float("nan")
        r["series_active_days"] = int(active.sum())
        for dd in (7, 14, 21, 28):
            r[f"series_day{dd}"] = float(ser[t][dd])
        res[t] = r
    # C107(c): death figures shown, unweighted counts over askings
    figs = {}
    for name, x in (("past_week", pw), ("total", tot)):
        for dn, m in [("all", np.ones(ag.size, bool))] + [(p, phase == j) for j, p in enumerate(PHASES)]:
            v, c = np.unique(x[m], return_counts=True)
            figs[f"{name}|{dn}"] = dict(zip(map(int, v), map(int, c)))
    return task, same, cnt_ok, res, figs, ser["B22"].tolist()


def ms(x):
    x = np.asarray(x, float)
    return float(x.mean()), (float(x.std(ddof=1) / math.sqrt(x.size)) if x.size > 1 else float("nan")), int(x.size)


def part2():
    from population import build_population
    import step19_arm3_qwen as s19
    log = Tee(os.path.join(OUT, "p2_reweight.log"))
    pop = build_population(N=s19.N, seed=0)
    k = shown_levels(pop)
    W, share = weights(k)
    log("C106: re-weighting arm 2's real decisions by belief. NO EPIDEMIC FEEDBACK: each agent's path is as it happened "
        "under Beta(2,2).")
    log(f"frozen population N {k.size}; shown belief share by level 0..10: " + ", ".join(f"{s:.4f}" for s in share))
    for t, w in W.items():
        log(f"  {t}: weight by level " + ", ".join(f"{x:.3f}" for x in ([1.0] * 11 if t == "B22" else
            [w[k == j][0] if (k == j).any() else float('nan') for j in range(11)]))
            + f"; Kish ESS {w.sum() ** 2 / (w ** 2).sum():.0f} of {w.size}; weighted mean shown "
            f"{(w * k).sum() / w.sum():.3f}")
    r_age = float(np.corrcoef(pop.response_efficacy, pop.age_band)[0, 1])
    r_flex = float(np.corrcoef(pop.response_efficacy, pop.occupation_flex)[0, 1])
    r_age_k = float(np.corrcoef(k, pop.age_band)[0, 1])
    r_flex_k = float(np.corrcoef(k, pop.occupation_flex)[0, 1])
    flag = lambda r: " FLAG |r| > 0.05" if abs(r) > 0.05 else ""
    log(f"belief vs age band: r {r_age:+.4f} (shown level {r_age_k:+.4f}){flag(r_age)}{flag(r_age_k)}")
    log(f"belief vs ease of staying home (occupation_flex): r {r_flex:+.4f} (shown level {r_flex_k:+.4f})"
        f"{flag(r_flex)}{flag(r_flex_k)}")
    t0 = time.time()
    tasks = [(sc, s) for sc in ("S1", "S2") for s in (0, 1, 2)]
    with mp.Pool(6) as p:
        res = p.map(_replay, tasks)
    log(f"replays: {len(res)} runs in {(time.time() - t0) / 60:.1f} min")
    ok = all(r[1] for r in res) and all(r[2] for r in res)
    log(f"CHECK replays reproduce outputs.npz bit for bit: {[(r[0], r[1]) for r in res]}")
    log(f"CHECK end-of-day counts by action among S + E equal stored S_by_action + E_by_action on all 600 days: "
        f"{[(r[0], r[2]) for r in res]}")
    if not ok:
        log("STOP (C106): a check failed.")
        sys.exit(1)
    R = {f"{sc}|{s}": r for (sc, s), _, _, r, _, _ in res}
    for kk, r in R.items():
        log(f"  {kk}: askings {r['n_ask']}, fallbacks left out {r['n_fallback']}, peak day {r['peak']}")
    json.dump(dict(R=R, figs={f"{sc}|{s}": f for (sc, s), _, _, _, f, _ in res},
                   series={f"{sc}|{s}": se for (sc, s), _, _, _, _, se in res}),
              open(os.path.join(OUT, "p2_replay.json"), "w"), indent=1)
    note = "(no epidemic feedback; each agent's path as it happened under Beta(2,2))"
    measures = [("all", "caution"), ("all", "stay"), ("all", "protection")]
    measures += [(f"phase {p}", "caution") for p in PHASES] + [("lately normal", "caution"), ("lately careful", "caution")]
    measures += [(None, "series_active_mean")] + [(None, f"series_day{d}") for d in (7, 14, 21, 28)]

    def get(r, dom, m):
        return r[dom][m] if dom else r[m]

    out = {}
    for sc in ("S1", "S2"):
        runs = [f"{sc}|{s}" for s in (0, 1, 2)]
        log(f"\n### {sc} {note}\n| Measure | n askings (3 runs) | Beta(2,2) mean ± SE | Beta(3,2) Δ ± SE | Beta(2,3) Δ ± SE |"
            f" per run (Beta(2,2); Δ Beta(3,2); Δ Beta(2,3)) |\n|---|---|---|---|---|---|")
        for dom, m in measures:
            base = [get(R[k]["B22"], dom, m) for k in runs]
            d32 = [get(R[k]["B32"], dom, m) - b for k, b in zip(runs, base)]
            d23 = [get(R[k]["B23"], dom, m) - b for k, b in zip(runs, base)]
            n = sum(R[k]["B22"][dom]["n"] for k in runs) if dom else "–"
            mb, m32, m23 = ms(base), ms(d32), ms(d23)
            out[f"{sc}|{dom}|{m}"] = dict(base=mb, d32=m32, d23=m23, runs=[base, d32, d23])
            label = f"{dom}: {m}" if dom else m
            log(f"| {label} | {n} | {mb[0]:.3f} ± {mb[1]:.3f} | {m32[0]:+.3f} ± {m32[1]:.3f} | {m23[0]:+.3f} ± "
                f"{m23[1]:.3f} | " + "; ".join(f"s{j}: {base[j]:.3f}, {d32[j]:+.3f}, {d23[j]:+.3f}" for j in range(3)) + " |")
    log(f"\nper-phase and per-action n askings by run: " + "; ".join(
        f"{k}: " + ", ".join(f"{d.split()[-1]} {R[k]['B22'][d]['n']}" for d in R[k]['B22'] if isinstance(R[k]['B22'][d], dict))
        for k in R))
    log("\nC106 prediction (Max): |Δ (i)| < 0.076 for Beta(3,2) and Beta(2,3), in S1 and in S2")
    okp = True
    for sc in ("S1", "S2"):
        x = out[f"{sc}|all|caution"]
        for t in ("d32", "d23"):
            okp &= abs(x[t][0]) < 0.076
            log(f"  {sc} {t}: {x[t][0]:+.4f} ± {x[t][1]:.4f} (n 3 runs)")
    log(f"  -> {'HOLDS' if okp else 'FAILS'}")
    json.dump(out, open(os.path.join(OUT, "p2_reweight.json"), "w"), indent=1)
    # C107(c)
    log2 = Tee(os.path.join(OUT, "p3c_deaths_shown.log"))
    log2("C107(c): death figures shown in arm 2's prompts, all askings, S1 and S2 seeds 0-2 (unweighted counts)")
    figs = {f"{sc}|{s}": f for (sc, s), _, _, _, f, _ in res}
    c107c = {}
    for sc in ("S1", "S2"):
        for name in ("past_week", "total"):
            for dn in ("all",) + PHASES:
                agg = {}
                for s in (0, 1, 2):
                    for v, c in figs[f"{sc}|{s}"][f"{name}|{dn}"].items():
                        agg[int(v)] = agg.get(int(v), 0) + c
                n = sum(agg.values())
                c107c[f"{sc}|{name}|{dn}"] = agg
                if n == 0:
                    log2(f"  {sc} {name} {dn}: no askings")
                    continue
                vals = np.repeat(np.array(sorted(agg)), [agg[v] for v in sorted(agg)])
                log2(f"  {sc} {name} {dn}: n {n}; max {max(agg)}; median {np.median(vals):.0f}; share 0 {agg.get(0, 0) / n:.3f}; "
                     f"share ≥ 10 {sum(c for v, c in agg.items() if v >= 10) / n:.3f}\n    "
                     + ", ".join(f"{v}: {c} ({c / n:.3f})" for v, c in sorted(agg.items())))
    json.dump(c107c, open(os.path.join(OUT, "p3c_deaths_shown.json"), "w"), indent=1)


# ====================================================================== Part 3 (C107 a, b)
SPLIT = re.compile(r"[.!?;:](?=\s|$)|,\s|[()\[\]]|\s[—–-]\s|[—–]|\b(?:but|while|whereas|although|though|however|yet)\b",
                   re.I)
PCT = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)\s?(?:%|percent\b)", re.I)
NORMAL_W = re.compile(r"\b(normal|normally|normalcy|as usual|usual|carrying on|carry on|going about|go about|"
                      r"business as usual)\b", re.I)
CAREFUL_W = re.compile(r"\b(isolat\w*|stay(ing)? (at )?home|staying in|comply|complying|compliance|compliant|"
                       r"tak(e|ing) precautions|precautions?|precautionary|cautious|careful|quarantin\w*|distancing|"
                       r"adher\w*)\b", re.I)
CANT = "can't tell"
NEG = re.compile(r"\b(not|no longer|never)\b|n['’]t\b", re.I)


def restatements(text, N):
    """C107(a): each percentage equal to N or 100 - N, classified by the behaviour words in its clause."""
    out = []
    for cl in SPLIT.split(text or ""):
        if not cl:
            continue
        for m in PCT.finditer(cl):
            v = float(m.group(1))
            if v not in (N, 100 - N):
                continue
            nw, cw = list(NORMAL_W.finditer(cl)), list(CAREFUL_W.finditer(cl))
            if N == 50:
                cls = "can't tell"
            elif (nw and cw) or not (nw or cw):
                cls = "unclear"
            else:
                first = (nw or cw)[0].start()
                if NEG.search(cl[:first]):
                    cls = "unclear"
                elif v == N:
                    cls = "consistent" if nw else "reversed"
                else:
                    cls = "consistent" if cw else "reversed"
            out.append(dict(value=v, clause=cl.strip(), cls=cls))
    return out


def part3():
    log = Tee(os.path.join(OUT, "p3_checks.log"))
    log("C107(a) classifier test (N = 30):")
    tests = [("Only 30% of the town is currently isolating.", "reversed"), ("The 30% compliance rate is low.", "reversed"),
             ("30% of the town is already acting normally.", "consistent"),
             ("30% of town is already out normally.", "consistent")]
    okt = True
    for txt, want in tests:
        got = [r["cls"] for r in restatements(txt, 30)]
        okt &= got == [want]
        log(f"  {txt!r} -> {got} (want {want}) [{'ok' if got == [want] else 'WRONG'}]")
    log(f"CHECK classifier test: {'PASSED' if okt else 'FAILED'}")
    if not okt:
        log("STOP (C107 a): classifier test failed.")
    else:
        S = {(s["sid"], s["variant"]): s for s in json.load(open(os.path.join(REASONS, "situations.json")))}
        rows = load_replies()
        allr = []
        for r in rows:
            N = float(re.search(r"About (\d+)% of people in your town", S[(r["sid"], r["variant"])]["prompt"]).group(1))
            for x in restatements(r["reasons"], N):
                allr.append(dict(x, model=r["model"].split("-")[-1], variant=r["variant"], sid=r["sid"], N=N,
                                 reasons=r["reasons"]))
        log(f"\nC107(a): {len(rows)} replies; {len(allr)} restatements of N or 100 − N, in "
            f"{len({(a['model'], a['reasons']) for a in allr})} replies")
        log("| Model | Variant | consistent | reversed | unclear | can't tell (N = 50) | reversed / classifiable |\n"
            "|---|---|---|---|---|---|---|")
        cnt = {}
        for m in ("flash", "max"):
            for v in ("reasons_first", "answer_first", "both"):
                A = [a for a in allr if a["model"] == m and (v == "both" or a["variant"] == v)]
                c = {k: sum(a["cls"] == k for a in A) for k in ("consistent", "reversed", "unclear", "can't tell")}
                cl = c["consistent"] + c["reversed"]
                cnt[f"{m}|{v}"] = dict(c, rate=c["reversed"] / cl if cl else None)
                rate = f"{c['reversed'] / cl:.3f} ({c['reversed']}/{cl})" if cl else "undefined (0)"
                log(f"| {m} | {v} | {c['consistent']} | {c['reversed']} | {c['unclear']} | {c[CANT]} | {rate} |")
        by_n = {}
        for a in allr:
            by_n.setdefault((a["model"], a["N"]), {}).setdefault(a["cls"], 0)
            by_n[(a["model"], a["N"])][a["cls"]] += 1
        log("by model and shown N: " + "; ".join(f"{m} N={int(n)}: {d}" for (m, n), d in sorted(by_n.items())))
        log("\nevery reversed restatement:")
        for a in [a for a in allr if a["cls"] == "reversed"]:
            log(f"  [{a['model']}, {a['variant']}, {a['sid']}, N {a['N']:.0f}, value {a['value']:.0f}] clause: "
                f"{a['clause']!r}\n      reasons: {a['reasons']!r}")
        cons = [a for a in allr if a["cls"] == "consistent"]
        pick = np.random.default_rng(SEED).choice(len(cons), size=min(10, len(cons)), replace=False)
        log("\n10 random consistent ones (default_rng(1216)):")
        for i in pick:
            a = cons[int(i)]
            log(f"  [{a['model']}, {a['variant']}, {a['sid']}, N {a['N']:.0f}, value {a['value']:.0f}] {a['clause']!r}")
        unc = [a for a in allr if a["cls"] == "unclear"]
        log(f"\nall unclear ones ({len(unc)}), clause only:")
        for a in unc:
            log(f"  [{a['model']}, {a['variant']}, {a['sid']}, N {a['N']:.0f}, value {a['value']:.0f}] {a['clause']!r}")
        rf, rm = cnt["flash|both"]["rate"], cnt["max|both"]["rate"]
        log(f"\nC107(a) prediction (Max): flash reversed share ≥ 0.10 and max < 0.05: flash "
            f"{rf if rf is None else round(rf, 3)}, max {rm if rm is None else round(rm, 3)} -> "
            f"{'HOLDS' if (rf is not None and rf >= 0.10 and rm is not None and rm < 0.05) else 'FAILS (or undefined)'}")
        json.dump(dict(counts=cnt, restatements=allr), open(os.path.join(OUT, "p3a_restatements.json"), "w"), indent=1)
    # (b)
    rep = json.load(open(os.path.join(ROOT, "results", "onefact", "report.json")))
    log("\nC107(b): C100's stored mean caution at past-week deaths 0-7 (tested: 0, 1, 2, 5), and 0 -> 5 beside 0 -> 25")
    log("| Model | Base | 0 | 1 | 2 | 5 | 0 → 5 | 0 → 25 |\n|---|---|---|---|---|---|---|---|")
    outb = {}
    for m in MODELS:
        for b in ("P2", "P8", "M2", "M8"):
            mm = {int(lv): (mu, se) for lv, mu, se in rep[f"{b}|{m}"]["past_week"]["means"]}
            d5 = mm[5][0] - mm[0][0]
            d25 = mm[25][0] - mm[0][0]
            s5 = math.hypot(mm[5][1], mm[0][1])
            s25 = math.hypot(mm[25][1], mm[0][1])
            outb[f"{b}|{m}"] = dict(means={k: v for k, v in mm.items()}, d5=(d5, s5), d25=(d25, s25))
            log(f"| {m.split('-')[-1]} | {b} | " + " | ".join(f"{mm[k][0]:.3f}" for k in (0, 1, 2, 5))
                + f" | {d5:+.3f} ± {s5:.3f} | {d25:+.3f} ± {s25:.3f} |")
    json.dump(outb, open(os.path.join(OUT, "p3b_deaths_0to7.json"), "w"), indent=1)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--p1check" in sys.argv:
        part1_check()
    elif "--p1" in sys.argv:
        part1()
    elif "--p2" in sys.argv:
        part2()
    elif "--p3" in sys.argv:
        part3()
    else:
        print(__doc__)
