"""
Batch 3, Part B (register C100): one-fact-at-a-time test of Qwen (A75 item 2; A86 item 1). EXPLORATORY.

  --check   FREE (the Qwen client is blocked from import in this mode): builds the 198 situations from the frozen v2
            template, then the checks in C100's order, stopping at the first that fails:
              1. text diff: each test prompt differs from its base only in the line meant to change
              2. arms 1 and 3 on the whole design: zero effect on every fact that changes only fields the function
                 does not read; rules 1 and 2 more careful at 10% than at 100% normal in every base
              3. plan: calls and cost per model, caps 10% above
  (the request and report modes are added only after the checks pass and Max has seen them)

Usage:  py -3.14 experiments/step32_onefact.py --check
"""
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
if "--check" in sys.argv:
    sys.modules["qwen_client"] = None    # the free mode cannot reach any API path
    sys.modules["openai"] = None
import render_v2 as r2  # noqa: E402
from perception import PerceptionV2  # noqa: E402

OUT = os.path.join(ROOT, "results", "onefact")
MODELS = {"qwen3.8-flash": 20, "qwen3.8-max": 10}       # repeats per situation (C100)
CAP_FACTOR = 1.10
VUL = [1.61e-05, 6.95e-05, 0.000309, 0.000309, 0.000844, 0.00161, 0.00595, 0.0193, 0.0428, 0.078]
WHATIF = "In the past week, {x:,} new cases were reported in your town."
BASES = {"P2": ("P", 2), "P8": ("P", 8), "M2": ("M", 2), "M8": ("M", 8)}
# fact -> (levels in listed order, bases it applies to)
FACTS = {
    "past_week": ([0, 1, 2, 5, 10, 25], "PM"),
    "week_before": ([0, 2, 5, 10], "M"),
    "total": ([0, 10, 50, 200], "PM"),                     # added to the base total
    "pct_normal": ([1.0, 0.9, 0.7, 0.5, 0.3, 0.1], "PM"),
    "day": ([3, 10, 30, 60, 120, 300], "PM"),
    "age_band": (list(range(10)), "PM"),
    "fatality": ([1e-4, 1e-3, 1e-2, 0.1], "PM"),
    "ease": ([0.0, 0.2, 0.5, 0.8, 1.0], "PM"),
    "belief": ([0.0, 0.2, 0.5, 0.8, 1.0], "PM"),
    "action": (["normal", "precautions", "stay_home"], "PM"),
    "town": ([1_000, 15_000, 1_000_000], "PM"),
    "whatif": ([None, 0, 10, 100, 1_000], "PM"),           # None = the base (no line)
}
# the template line each fact is meant to change (by the placeholder it fills)
FACT_PLACEHOLDER = {"past_week": "{deaths_recent}", "week_before": "{deaths_recent}", "total": "{deaths_recent}",
                    "pct_normal": "{social_norm}", "day": "{day}", "age_band": "{age_band}",
                    "fatality": "{vulnerability}", "ease": "{occupation_flex}", "belief": "{response_efficacy}",
                    "action": "{current_action}", "town": "{population}", "whatif": "{deaths_recent}"}
ARM1_READS = {"deaths_7day_mean", "social_norm", "current_action"}     # step26.arm1_probs


def base_fields(kind, band):
    if kind == "P":
        d = dict(day=10, deaths_7day_mean=0.0, deaths_7day_mean_7d_ago=0.0, deaths_cumulative=0.0, social_norm=0.5)
    else:
        d = dict(day=60, deaths_7day_mean=5 / 7, deaths_7day_mean_7d_ago=5 / 7, deaths_cumulative=20.0,
                 social_norm=0.3)
    return dict(d, population=15_000, age_band=band, vulnerability=VUL[band], occupation_flex=0.5,
                response_efficacy=0.5, current_action="normal")


def shown(kind):
    """The base's shown weekly counts (past week, week before)."""
    return (0, 0) if kind == "P" else (5, 5)


def apply(kind, base, fact, lv):
    f, whatif = dict(base), None
    pw, wb = shown(kind)
    if fact == "past_week":
        f["deaths_7day_mean"] = lv / 7
        f["deaths_cumulative"] = float(max(base["deaths_cumulative"], lv + wb))
    elif fact == "week_before":
        f["deaths_7day_mean_7d_ago"] = lv / 7
        f["deaths_cumulative"] = float(max(base["deaths_cumulative"], pw + lv))
    elif fact == "total":
        f["deaths_cumulative"] = base["deaths_cumulative"] + lv
    elif fact == "pct_normal":
        f["social_norm"] = lv
    elif fact == "day":
        f["day"] = lv
    elif fact == "age_band":
        f["age_band"], f["vulnerability"] = lv, VUL[lv]
    elif fact == "fatality":
        f["vulnerability"] = lv
    elif fact == "ease":
        f["occupation_flex"] = lv
    elif fact == "belief":
        f["response_efficacy"] = lv
    elif fact == "action":
        f["current_action"] = lv
    elif fact == "town":
        f["population"] = lv
    elif fact == "whatif":
        whatif = lv
    return f, whatif


def render(fields, whatif):
    text = r2.render(PerceptionV2(**fields))
    if whatif is None:
        return text
    lines = text.split("\n")
    i = death_line()
    lines[i] = WHATIF.format(x=whatif) + " " + lines[i]
    return "\n".join(lines)


def tline(ph):
    idx = [i for i, ln in enumerate(r2.TEMPLATE.split("\n")) if ph in ln]
    assert len(idx) == 1, ph
    return idx[0]


def death_line():
    return tline("{deaths_recent}")


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def design():
    """Unique situations (by prompt) and, per base and fact, the situation id of each level."""
    sits, by_prompt, levels = {}, {}, {}
    for b, (kind, band) in BASES.items():                     # the four bases first, so each keeps its own id
        f = base_fields(kind, band)
        p = render(f, None)
        by_prompt[p] = f"{b}|base"
        sits[f"{b}|base"] = dict(id=f"{b}|base", base=b, fields=f, whatif=None, prompt=p, prompt_sha256=sha(p))
    for b, (kind, band) in BASES.items():
        base = base_fields(kind, band)
        for fact, (lvls, where) in FACTS.items():
            if kind not in where:
                continue
            for lv in lvls:
                f, w = apply(kind, base, fact, lv)
                if fact == "total" and lv == 0 or fact == "whatif" and lv is None:
                    f, w = dict(base), None
                p = render(f, w)
                sid = by_prompt.get(p)
                if sid is None:
                    sid = f"{b}|base" if (f == base and w is None) else f"{b}|{fact}={lv}"
                    by_prompt[p] = sid
                    sits[sid] = dict(id=sid, base=b, fields=f, whatif=w, prompt=p, prompt_sha256=sha(p))
                levels.setdefault(b, {}).setdefault(fact, []).append((lv, sid))
    return sits, levels


def rule_reads():
    out = {}
    for k in (1, 2, 3, 4, 5):
        src = open(os.path.join(ROOT, "src", "arm3_rules", "qwen_v2", f"rule_{k}.py"), encoding="utf-8").read()
        out[f"q{k}"] = set(re.findall(r"\b(?:p|perception)\.([a-z_0-9]+)", src)) & set(PerceptionV2.__dataclass_fields__)
    out["arm1"] = set(ARM1_READS)
    return out


def check():
    import step18_arm2_run as s18
    s18.check_template()                                     # frozen v2 fingerprint (SHA-256) == the renderer's template
    print(f"frozen v2 template: SHA-256 {s18.FROZEN_SHA} checked (step18.check_template)")
    sits, levels = design()
    per = {b: len({sid for lst in levels[b].values() for _, sid in lst}) for b in BASES}
    print(f"situations: {sum(per.values())} per-base situations {per}; {len(sits)} unique prompts (a prompt that "
          f"occurs in two bases, e.g. P2's age band 8 = P8's base, is asked once and its answers serve both)")

    # shown counts equal the intended levels
    bad_n = []
    for b, facts in levels.items():
        for fact in ("past_week", "week_before"):
            for lv, sid in facts.get(fact, []):
                f = sits[sid]["fields"]
                n = r2.half_up(min(7, f["day"]) * (f["deaths_7day_mean"] if fact == "past_week"
                                                    else f["deaths_7day_mean_7d_ago"]))
                if n != lv:
                    bad_n.append((sid, lv, n))
    print(f"shown weekly counts equal the levels: {not bad_n} {bad_n}")

    # ---- check 1: text diff
    print("\nCHECK 1 - text diff (line by line against the base prompt):")
    fails = []
    for b, facts in levels.items():
        bl = sits[f"{b}|base"]["prompt"].split("\n")
        for fact, lst in facts.items():
            want = tline(FACT_PLACEHOLDER[fact])
            for lv, sid in lst:
                if sid == f"{b}|base":
                    continue
                tl = sits[sid]["prompt"].split("\n")
                diff = [i for i in range(max(len(bl), len(tl))) if i >= len(bl) or i >= len(tl) or bl[i] != tl[i]]
                ok = len(bl) == len(tl) and diff == [want]
                if ok and fact == "whatif":
                    ok = tl[want] == WHATIF.format(x=lv) + " " + bl[want]
                if not ok:
                    fails.append((sid, diff, want))
    n_test = sum(1 for s in sits if not s.endswith("|base"))
    print(f"  {n_test - len(fails)}/{n_test} test prompts change only their intended line")
    for sid, diff, want in fails:
        b = sid.split("|")[0]
        bl, tl = sits[f"{b}|base"]["prompt"].split("\n"), sits[sid]["prompt"].split("\n")
        extra = [i for i in diff if i != want]
        print(f"  FAIL {sid}: lines changed {diff} (intended {want}); unintended line {extra[0]}:\n"
              f"      base: {bl[extra[0]]}\n      test: {tl[extra[0]]}")
    # flag (not a check): P-base totals that contradict the weekly figures
    print("\n  flagged, not a check: P-base total levels where total > past week + earlier figure shown:")
    for b, facts in levels.items():
        if not b.startswith("P"):
            continue
        for lv, sid in facts["total"]:
            f = sits[sid]["fields"]
            if f["deaths_cumulative"] > 0:
                print(f"    {sid}: {render(f, None).split(chr(10))[death_line()]}")
    print("  fatality 0.1 renders as: " + r2.natural_frequency(0.1))
    json.dump(dict(situations=list(sits.values()), levels=levels), open(os.path.join(OUT, "design.json"), "w"),
              indent=1, default=str)
    if fails or bad_n:
        print(f"\nSTOP (C100): check 1 failed on {len(fails)} of {n_test} test prompts; checks 2-3 are not run and no "
              f"request is sent. Situations written to results/onefact/design.json.")
        sys.exit(1)
    print("check 1 passed")
    # checks 2 and 3 follow only after check 1 passes (C100); written once Max has decided check 1's failures


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--check" in sys.argv:
        check()
    else:
        print(__doc__)
