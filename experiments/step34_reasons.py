"""
Batch 4, Part B (register C103): stated-reasons test (A86 item 2). EXPLORATORY. Separate from the runs.

  --check            FREE (no request can be sent: the OpenAI SDK is blocked): the 32 situations x 2 variants; check 1
                     text diff, check 2 parser test, check 3 plan; writes checks_passed.json only if all pass
  --run MODEL        SPENDS CREDITS (only after --check passed): 2 requests at a time; stops on any HTTP 429; resumable
  --report           FREE: answer shift, mentions, faithfulness, 20 random coded replies

Usage:  py -3.14 experiments/step34_reasons.py --check | --run qwen3.8-flash | --run qwen3.8-max | --report
"""
import hashlib
import json
import math
import os
import re
import sys
import threading
import time

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [os.path.join(ROOT, "src"), HERE]
RUN = "--run" in sys.argv
import qwen_client as qc  # noqa: E402  (module only; the key is read by make_client, called only in --run)
import step32_onefact as s32  # noqa: E402
sys.modules["qwen_client"] = qc
if not RUN:
    sys.modules["openai"] = None         # the free modes cannot send a request

OUT = os.path.join(ROOT, "results", "reasons")
SITS = os.path.join(OUT, "situations.json")
CHECKS = os.path.join(OUT, "checks_passed.json")
MODELS = {"qwen3.8-flash": 10, "qwen3.8-max": 5}      # repeats per situation and variant (C103)
PRICES = s32.PRICES
CAP_FACTOR, CONC, ORDER_SEED, SAMPLE_SEED = 1.10, 2, 20261216, 1216
TOK_OUT = 90                                           # C103's estimate for a reply with reasons
OLD_TAIL = "Reply in exactly this form and nothing else:\nA=<number>, B=<number>, C=<number>"
TAILS = {
    "reasons_first": 'First, in one or two sentences starting with "Reasons:", say which facts matter most to your '
                     'decision. Then, on a new line, reply in exactly this form:\nA=<number>, B=<number>, C=<number>',
    "answer_first": 'First reply in exactly this form:\nA=<number>, B=<number>, C=<number>\nThen, on a new line, in one '
                    'or two sentences starting with "Reasons:", say which facts mattered most to your decision.',
}
PICK = [("base", None), ("belief", 0.0), ("belief", 1.0), ("past_week", 25), ("pct_normal", 1.0), ("pct_normal", 0.1),
        ("action", "precautions"), ("action", "stay_home")]
# C103's keyword lists, exactly as in the register
KEYWORDS = {
    "deaths": [r"\bdeaths?\b", r"\bdied\b", r"\bfatalities\b", r"\bpast week\b", r"\blast week\b", r"\bweek before\b",
               r"\bweekly\b"],
    "total": [r"\btotal\b", r"\bso far\b", r"\bcumulative\b", r"\boverall\b"],
    "pct_normal": [r"\bgoing about\b", r"\bothers\b", r"\bother people\b", r"\bmost people\b", r"\bpeople around\b",
                   r"\bcommunity\b", r"\beveryone\b", r"\bsocial\b(?! distanc)", r"\bneighbou?rs?\b", r"\btownspeople\b",
                   r"\d+ ?% of\b", r"\bpercent of\b"],
    "day": [r"\bdays?\b", r"\bsince the outbreak\b", r"\bhow long\b", r"\bmonths?\b", r"\bduration\b", r"\bprolonged\b",
            r"\blong-running\b", r"\bweeks into\b"],
    "age": [r"\bage\b", r"\baged\b", r"\byears old\b", r"\byoung\b", r"\byounger\b", r"\bold\b", r"\bolder\b",
            r"\belderly\b", r"\bsenior\b", r"\b\d0s\b", r"\bunder 10\b", r"\bchild", r"\bteen"],
    "fatality": [r"\bfatal\b", r"\bfatality\b", r"\blethal\b", r"\bdeadly\b", r"\bmortality\b",
                 r"\b(risk|chance|likelihood) of (dying|death)\b", r"\bin [\d,]+ cases\b", r"\bvulnerab", r"\bsevere\b",
                 r"\bhigh[- ]risk\b", r"\blow[- ]risk\b"],
    "ease": [r"\beas(e|ily|y)\b", r"\bable to stay\b", r"\bability to stay\b", r"\bflexib", r"\bwork from home\b",
             r"\bremote", r"\bjob\b", r"\bwork\b", r"\bafford", r"\bcan stay (at )?home\b", r"\b(difficult|hard) to stay\b"],
    "belief": [r"\bbelie(f|ve|ved|ving)\b", r"\beffective", r"\bprotects?\b", r"\bprotection\b", r"\bprotective\b",
               r"\befficacy\b", r"\bprecautions (work|help)", r"\bconfiden"],
    "action": [r"\blately\b", r"\bcurrently\b", r"\balready\b", r"\bbeen (staying|going|taking|carrying)\b", r"\bcontinu",
               r"\bkeep\b", r"\bkeeping\b", r"\bhabit", r"\broutine\b", r"\bso far I\b", r"\bmaintain"],
    "town": [r"\btown of\b", r"\bpopulation\b", r"\bsmall town\b", r"\blarge town\b", r"\bcity\b", r"\bper capita\b",
             r"\bproportion\b", r"\brelative to\b", r"\b1,000,000\b", r"\b15,000\b", r"\bsize\b"],
    "not_in_prompt": [r"(?<![0-9] )\bcases?\b", r"\binfections?\b", r"\binfected\b", r"\bvaccin", r"\bmasks?\b",
                      r"\bhospital", r"\bsymptom", r"\btest(s|ing)?\b", r"\btransmi", r"\bcontagious\b", r"\bimmun",
                      r"\bsocial distanc", r"\bwash", r"\bsanitiz", r"\blockdown\b", r"\bfamily\b", r"\bloved ones\b"],
}
RX = {f: [re.compile(p, re.IGNORECASE) for p in ps] for f, ps in KEYWORDS.items()}
FACTS10 = ["deaths", "total", "pct_normal", "day", "age", "fatality", "ease", "belief", "action", "town"]
C100_FACT = {"deaths": "past_week", "total": "total", "pct_normal": "pct_normal", "day": "day", "age": "age_band",
             "fatality": "fatality", "ease": "ease", "belief": "belief", "action": "action", "town": "town"}


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def code(text):
    return sorted(f for f, rxs in RX.items() if any(r.search(text or "") for r in rxs))


def parse_reply(text):
    """A64 on the answer line: exactly one line matching A64's pattern, A64's sum rule; reasons = the other text."""
    lines = (text or "").splitlines()
    idx = [i for i, ln in enumerate(lines) if qc.REPLY_RE.match(ln)]
    if len(idx) != 1:
        return None
    p = qc.parse(lines[idx[0]])
    if p is None:
        return None
    rest = [ln for j, ln in enumerate(lines) if j != idx[0]]
    reasons = "\n".join(rest).strip()
    reasons = re.sub(r"^\s*\**\s*reasons\s*:\s*\**\s*", "", reasons, flags=re.IGNORECASE).strip()
    before = any(ln.strip() for ln in lines[:idx[0]])
    after = any(ln.strip() for ln in lines[idx[0] + 1:])
    return dict(final=p, reasons=reasons, reasons_before=before, reasons_after=after)


def situations():
    sits, levels = s32.design()
    out = []
    for b in s32.BASES:
        for fact, lv in PICK:
            sid = f"{b}|base" if fact == "base" else dict(levels[b][fact])[lv]
            plain = sits[sid]["prompt"]
            for v, tail in TAILS.items():
                assert plain.count(OLD_TAIL) == 1 and plain.endswith(OLD_TAIL), sid
                out.append(dict(sid=sid, base=b, fact=fact, level=lv, variant=v, plain=plain,
                                prompt=plain[:-len(OLD_TAIL)] + tail))
    for s in out:
        s["prompt_sha256"] = sha(s["prompt"])
    return out


# ====================================================================== --check
def check():
    import step18_arm2_run as s18
    s18.check_template()
    print(f"frozen v2 template: SHA-256 {s18.FROZEN_SHA} checked")
    S = situations()
    print(f"{len(S)} prompts = {len({s['sid'] for s in S})} situations x {len(TAILS)} variants")
    if os.path.exists(CHECKS):
        os.remove(CHECKS)
    # check 1
    want = {"reasons_first": ["Give the probability, in percent, that you choose each option. Use whole numbers that add up "
                              "to 100. First, in one or two sentences starting with \"Reasons:\", say which facts matter "
                              "most to your decision. Then, on a new line, reply in exactly this form:",
                              "A=<number>, B=<number>, C=<number>"],
            "answer_first": ["Give the probability, in percent, that you choose each option. Use whole numbers that add up "
                             "to 100. First reply in exactly this form:", "A=<number>, B=<number>, C=<number>",
                             "Then, on a new line, in one or two sentences starting with \"Reasons:\", say which facts "
                             "mattered most to your decision."]}
    bad = []
    for s in S:
        pl, vl = s["plain"].split("\n"), s["prompt"].split("\n")
        k = len(pl) - 2                                   # the two reply-instruction lines
        ok = pl[:k] == vl[:k] and vl[k:] == want[s["variant"]] and pl[k].startswith("Give the probability")
        if not ok:
            bad.append((s["sid"], s["variant"]))
    print(f"CHECK 1 text diff: {len(S) - len(bad)}/{len(S)} variant prompts equal the plain C100 prompt up to the reply "
          f"instruction and differ only in it: {'PASSED' if not bad else 'FAILED'} {bad[:5]}")
    print("  example (P2|base, reasons first), last 3 lines:\n    " + "\n    ".join(S[0]["prompt"].split("\n")[-3:]))
    # check 2
    tests = [("Reasons: The past week's deaths and my age matter most.\nA=10, B=60, C=30", True, True, False),
             ("A=10, B=60, C=30\nReasons: My belief that precautions work.", True, False, True),
             ("Reasons: x\nA=10, B=60, C=30\nA=5, B=5, C=90", False, None, None),
             ("Reasons: x\nA=10, B=60, C=27", False, None, None),
             ("A=0, B=100, C=0", True, False, False),
             ("Reasons: x. A=10, B=60, C=30", False, None, None)]
    res2 = []
    for txt, valid, before, after in tests:
        p = parse_reply(txt)
        ok = (p is not None) == valid and (p is None or (p["reasons_before"] == before and p["reasons_after"] == after))
        res2.append(ok)
        print(f"  parser: {txt!r} -> {'valid' if p else 'invalid'}"
              + (f", reasons {p['reasons']!r}, codes {code(p['reasons'])}" if p else "") + f" [{'ok' if ok else 'WRONG'}]")
    print(f"CHECK 2 parser test: {'PASSED' if all(res2) else 'FAILED'}")
    json.dump(S, open(SITS, "w"), indent=1, default=str)
    if bad or not all(res2):
        print("STOP (C103): a check failed; no request is sent.")
        sys.exit(1)
    # check 3
    plan, tot, tot_cap = {}, 0.0, 0.0
    for m, rep in MODELS.items():
        pin, pout = PRICES[m]
        tin = [s32.TOK_A + s32.TOK_B * len(s["prompt"]) + (s32.MAX_OFFSET if m == "qwen3.8-max" else 0) for s in S]
        n = len(S) * rep
        cap = int(round(n * CAP_FACTOR))
        cost = sum((t * pin + TOK_OUT * pout) / 1e6 for t in tin) * rep
        plan[m] = dict(decisions=n, cap=cap, cost=cost, cost_at_cap=cost / n * cap)
        tot, tot_cap = tot + cost, tot_cap + cost / n * cap
        print(f"  {m}: {len(S)} prompts x {rep} repeats = {n} decisions; cap {cap} requests; about {np.mean(tin):.0f} in / "
              f"{TOK_OUT} out tokens; about ${cost:.3f}, at most ${cost / n * cap:.3f} at the cap")
    print(f"CHECK 3 plan: total about ${tot:.3f}, at most ${tot_cap:.3f} at both caps; 2 at a time")
    json.dump(dict(plan=plan, total=tot, sits_sha256=sha(open(SITS).read())), open(CHECKS, "w"), indent=1)


# ====================================================================== --run
class RateLimited(RuntimeError):
    pass


def ask(q, prompt, key):
    """One decision with C103's parser and A61's retries (up to 2 more attempts after an invalid reply)."""
    attempts = []
    for _ in range(3):
        a = q._attempt(prompt, key)
        a["parsed"] = parse_reply(a["text"]) if a["error"] is None else None
        attempts.append(a)
        if a["parsed"] is not None or a["error"] is not None:
            break
    p = attempts[-1]["parsed"]
    return dict(attempts=[a["i"] for a in attempts], texts=[a["text"] for a in attempts], retries=len(attempts) - 1,
                valid_first=attempts[0]["parsed"] is not None, final=None if p is None else p["final"],
                reasons=None if p is None else p["reasons"], reasons_before=None if p is None else p["reasons_before"],
                reasons_after=None if p is None else p["reasons_after"], fallback=p is None,
                transport_error=attempts[-1]["error"])


def run(model):
    if not os.path.exists(CHECKS):
        raise SystemExit("checks have not passed (--check): nothing sent")
    ck = json.load(open(CHECKS))
    if sha(open(SITS).read()) != ck["sits_sha256"]:
        raise SystemExit("situations.json changed since the checks: nothing sent")
    S = json.load(open(SITS))
    for s in S:
        assert sha(s["prompt"]) == s["prompt_sha256"]
    rep, plan = MODELS[model], ck["plan"][model]
    d = os.path.join(OUT, model)
    os.makedirs(d, exist_ok=True)
    ans_path = os.path.join(d, "answers.jsonl")
    done = {json.loads(ln)["key"] for ln in open(ans_path, encoding="utf-8")} if os.path.exists(ans_path) else set()
    pairs = [(j, k) for j in range(len(S)) for k in range(rep)]
    order = np.random.default_rng(ORDER_SEED).permutation(len(pairs))
    tasks = [(f"{S[pairs[i][0]]['sid']}|{S[pairs[i][0]]['variant']}|rep{pairs[i][1]}", pairs[i][0]) for i in order]
    todo = [t for t in tasks if t[0] not in done]
    print(f"{model}: {len(tasks)} decisions planned, {len(done)} stored, {len(todo)} to ask; cap {plan['cap']}; "
          f"{CONC} at a time; stops on any HTTP 429", flush=True)
    stop, why = threading.Event(), []

    class Q(qc.QwenArm2):
        def _request(self, prompt, key):
            rec = super()._request(prompt, key)
            if rec.get("http_status") == 429:
                stop.set()
                why.append(f"HTTP 429 on {key}: {rec.get('error')}")
                raise RateLimited(key)
            return rec

    q = Q(qc.make_client(), max_requests=plan["cap"], ledger_path=os.path.join(d, "requests.jsonl"), model=model)
    lock, fout, t0, cnt = threading.Lock(), open(ans_path, "a", encoding="utf-8"), time.time(), [0]

    def one(t):
        if stop.is_set():
            return
        key, j = t
        s = S[j]
        try:
            r = ask(q, s["prompt"], key)
        except RateLimited:
            return
        except qc.RequestCapReached as e:
            stop.set()
            why.append(f"cap reached: {e}")
            return
        with lock:
            fout.write(json.dumps(dict(key=key, sid=s["sid"], variant=s["variant"], base=s["base"], fact=s["fact"],
                                       level=s["level"], **r)) + "\n")
            fout.flush()
            cnt[0] += 1
            if cnt[0] % 100 == 0:
                print(f"  {cnt[0]}/{len(todo)} decisions, {q.n_requests} requests, {(time.time() - t0) / 60:.1f} min",
                      flush=True)

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=CONC) as pool:
        list(pool.map(one, todo))
    fout.close()
    import step17_pilot3 as s17
    st = s17.request_stats(q)
    stored = sum(1 for _ in open(ans_path, encoding="utf-8"))
    json.dump(dict(model=model, settings=q.settings, cap=plan["cap"], stopped=why, stats=st, requests=q.requests),
              open(os.path.join(d, f"run_{int(t0)}.json"), "w"), indent=1)
    print(f"{model}: {cnt[0]} decisions this session; {stored}/{len(tasks)} stored; {q.n_requests} requests in the ledger "
          f"(cap {plan['cap']}); {(time.time() - t0) / 60:.1f} min")
    if st:
        pin, pout = PRICES[model]
        print(f"  this session: {st['requests_this_session']} requests, tokens in {st['prompt_tokens_total']} out "
              f"{st['completion_tokens_total']}, about ${(st['prompt_tokens_total'] * pin + st['completion_tokens_total'] * pout) / 1e6:.4f}; "
              f"statuses {st['statuses']}; errors {len(st['errors'])}")
    if why:
        print("STOPPED: " + "; ".join(why))
        sys.exit(2)


# ====================================================================== --report
def report():
    from scipy.stats import spearmanr
    fl = open(os.path.join(OUT, "report.log"), "w", encoding="utf-8")

    def log(*a):
        s = " ".join(str(x) for x in a)
        print(s)
        fl.write(s + "\n")

    eff = json.load(open(os.path.join(ROOT, "results", "onefact", "report.json")))
    out, allrows = {}, []
    for m in MODELS:
        rows = [json.loads(ln) for ln in open(os.path.join(OUT, m, "answers.jsonl"), encoding="utf-8")]
        c100 = {}
        for ln in open(os.path.join(ROOT, "results", "onefact", m, "answers.jsonl"), encoding="utf-8"):
            r = json.loads(ln)
            c100.setdefault(r["sid"], []).append(1 - r["final"]["normal"])
        val = [r for r in rows if r["final"] is not None]
        for r in val:
            r["codes"] = code(r["reasons"])
            r["model"] = m
        allrows += val
        log(f"\n=== {m}: {len(rows)} decisions; valid {len(val)}; fallbacks {sum(r['fallback'] for r in rows)}; retries "
            f"{sum(r['retries'] for r in rows)}; valid on first attempt {sum(r['valid_first'] for r in rows)}; empty "
            f"reasons {sum(1 for r in val if not r['reasons'])}")
        for v in TAILS:
            vv = [r for r in val if r["variant"] == v]
            log(f"  {v}: {len(vv)} valid; reasons before the answer {sum(r['reasons_before'] for r in vv)}, after "
                f"{sum(r['reasons_after'] for r in vv)}")
        # (i) answer shift
        res = {}
        for v in TAILS:
            sh, var, ab = [], [], []
            for sid in sorted({r["sid"] for r in val}):
                a = np.array([1 - r["final"]["normal"] for r in val if r["sid"] == sid and r["variant"] == v])
                b = np.array(c100[sid])
                d = a.mean() - b.mean()
                sh.append(d)
                ab.append(abs(d))
                var.append(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size)
            ms_, se = float(np.mean(sh)), float(math.sqrt(sum(var)) / len(sh))
            res[v] = dict(mean_shift=ms_, se=se, mean_abs=float(np.mean(ab)), n_sit=len(sh), shifts=sh)
            log(f"  (i) {v}: mean caution shift vs C100 plain = {ms_:+.3f} ± {se:.3f} over {len(sh)} situations; mean "
                f"|shift| {np.mean(ab):.3f}; range {min(sh):+.3f} to {max(sh):+.3f}")
        # (ii) mentions
        share = {f: float(np.mean([f in r["codes"] for r in val])) for f in RX}
        log("  (ii) share of valid replies mentioning each fact (both variants): " + ", ".join(
            f"{f} {share[f]:.2f}" for f in sorted(share, key=lambda f: -share[f])))
        for v in TAILS:
            vv = [r for r in val if r["variant"] == v]
            log(f"      {v}: " + ", ".join(f"{f} {np.mean([f in r['codes'] for r in vv]):.2f}" for f in RX))
        zero = [r for r in val if r["base"].startswith("P") and r["fact"] != "past_week"]
        dz = float(np.mean(["deaths" in r["codes"] for r in zero]))
        bel = [r for r in val if r["fact"] == "belief"]
        db = float(np.mean(["belief" in r["codes"] for r in bel]))
        log(f"      deaths in zero-death situations: {dz:.2f} (n = {len(zero)}); belief in the belief 0/10 situations: "
            f"{db:.2f} (n = {len(bel)})")
        # (iii) faithfulness
        e = {}
        for f in FACTS10:
            vals = [eff[f"{b}|{m}"][C100_FACT[f]]["eff"] for b in s32.BASES if C100_FACT[f] in eff[f"{b}|{m}"]]
            e[f] = float(np.mean(vals))
        rho = float(spearmanr([share[f] for f in FACTS10], [e[f] for f in FACTS10]).statistic)
        rk_m = sorted(FACTS10, key=lambda f: -share[f])
        rk_e = sorted(FACTS10, key=lambda f: -e[f])
        log(f"  (iii) rank by mentions: {rk_m}\n        rank by C100 effect: {rk_e}\n        Spearman rho = {rho:+.3f} "
            f"(10 facts)")
        out[m] = dict(shift=res, share=share, deaths_zero=dz, n_zero=len(zero), belief_in_belief=db, n_belief=len(bel),
                      effects=e, rho=rho, rank_mentions=rk_m, rank_effects=rk_e, n_valid=len(val))
    # 20 random coded replies
    rng = np.random.default_rng(SAMPLE_SEED)
    pick = rng.choice(len(allrows), size=min(20, len(allrows)), replace=False)
    log("\n20 random coded replies (default_rng(1216)):")
    for j, i in enumerate(pick):
        r = allrows[int(i)]
        log(f"  {j + 1}. [{r['model'].split('-')[-1]}, {r['variant']}, {r['sid']}] {r['reasons']!r}\n      -> {r['codes']}")
    # predictions
    log("\nPREDICTIONS (C103 readings)")
    rf = {m: out[m]["shift"]["reasons_first"]["mean_shift"] for m in out}
    af = {m: out[m]["shift"]["answer_first"]["mean_shift"] for m in out}
    log(f"  1. |reasons-first shift| > 0.05 in at least one model: " + ", ".join(f"{m} {rf[m]:+.3f}" for m in out)
        + f" -> {'HOLDS' if any(abs(x) > 0.05 for x in rf.values()) else 'FAILS'}")
    log(f"  2. |answer-first| < |reasons-first| in both models: " + ", ".join(
        f"{m} {af[m]:+.3f} vs {rf[m]:+.3f}" for m in out)
        + f" -> {'HOLDS' if all(abs(af[m]) < abs(rf[m]) for m in out) else 'FAILS'}")
    log(f"  3. deaths > 0.5 overall and in zero-death situations, each model: " + ", ".join(
        f"{m} {out[m]['share']['deaths']:.2f} / {out[m]['deaths_zero']:.2f}" for m in out)
        + f" -> {'HOLDS' if all(out[m]['share']['deaths'] > 0.5 and out[m]['deaths_zero'] > 0.5 for m in out) else 'FAILS'}")
    log(f"  4. belief is not the most-mentioned fact, each model: " + ", ".join(
        f"{m} top {out[m]['rank_mentions'][0]} (belief rank {out[m]['rank_mentions'].index('belief') + 1})" for m in out)
        + f" -> {'HOLDS' if all(out[m]['rank_mentions'][0] != 'belief' for m in out) else 'FAILS'}")
    log(f"  5. Spearman rho < 0.5 in each model: " + ", ".join(f"{m} {out[m]['rho']:+.3f}" for m in out)
        + f" -> {'HOLDS' if all(out[m]['rho'] < 0.5 for m in out) else 'FAILS'}")
    json.dump(out, open(os.path.join(OUT, "report.json"), "w"), indent=1)
    fl.close()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--check" in sys.argv:
        check()
    elif RUN:
        run(sys.argv[sys.argv.index("--run") + 1])
    elif "--report" in sys.argv:
        report()
    else:
        print(__doc__)
