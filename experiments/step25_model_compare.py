"""
Step 25 (register C84): model comparison across Qwen model sizes, requested by the supervisor at Meeting 5
(A75 (3)): the same frozen-v2 prompts, the same client and A79 settings, different models.

Part A (this file so far):
  --check  SPENDS CREDITS: one request each to qwen3.8-plus and qwen3.8-max with the first model-check prompt
           (results/pilot/situations_repeat.json, situation 0; hash checked), the unchanged client and A79
           settings (only the model name differs). One raw request per model: no A61 retry and no transport
           retry, so at most 2 requests; the shared ledger results/model_compare/availability/requests.jsonl
           has a hard cap of 3 (Max's approval for Part A).
  --plan   no network: the planned comparison calls and cost per model (C84).

SECURITY: the key is read by qwen_client at run time only and is never printed, logged or written.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import step17_pilot3 as s17  # noqa: E402

OUT = os.path.join(ROOT, "results", "model_compare")
AVAIL = os.path.join(OUT, "availability")
MODELS_NEW = ("qwen3.8-plus", "qwen3.8-max")
CAP_CHECK = 3
# Listed pay-as-you-go prices, US$ per million input / output tokens: Model Studio pricing page
# (https://www.alibabacloud.com/help/en/model-studio/model-pricing), read 12 Dec 2026; no last-updated date
# shown. "International" scope as C57 used for flash; "Global" scope beside it. qwen3.8-plus is not listed.
PRICES = {"qwen3.8-flash": dict(international=(0.15, 0.47), global_=(0.113, 0.382)),
          "qwen3.8-max": dict(international=(2.0, 6.0), global_=(1.650, 4.951)),
          "qwen3.8-plus": None,
          # qwen3.8-27b (added by Max, 12 Dec 2026): Singapore section, International scope; the page lists no Global
          # row for it (China (Beijing): $0.424 / $1.696, not applicable)
          "qwen3.8-27b": dict(international=(0.5, 3.0), global_=None)}


def check(client=None):
    import qwen_client as qc
    path = os.path.join(AVAIL, "run.json")
    if os.path.exists(path):
        raise SystemExit(f"{path} already exists: nothing sent")
    sit = s17.load_situations(s17.REP_FILE, s17.REP_SHA)[0]
    print(f"availability check: {len(MODELS_NEW)} requests (one per model: {', '.join(MODELS_NEW)}), prompt "
          f"'{sit['id']}' (SHA-256 {sit['prompt_sha256'][:16]}...), A79 settings, no retries; ledger cap {CAP_CHECK}")
    print("  expected cost about $0.0009 at listed prices (qwen3.8-max ~$0.0007 for ~320 in / ~14 out tokens; "
          "qwen3.8-plus unlisted, ~$0.0002 if priced like qwen-plus); at most ~$0.007 if a reply ran to max_tokens")
    c = client if client is not None else qc.make_client()
    led = os.path.join(AVAIL, "requests.jsonl")
    out = []
    for m in MODELS_NEW:
        q = qc.QwenArm2(c, max_requests=CAP_CHECK, ledger_path=led, model=m)
        rec = q._request(sit["prompt"], key=f"{sit['id']}|avail|{m}")
        rec["parsed"] = qc.parse(rec["text"]) if rec["error"] is None else None
        out.append(dict(model_requested=m, **rec))
        u = rec.get("usage") or {}
        print(f"\n{m}: HTTP {rec['http_status']}, error {rec['error']}, model returned {rec.get('model')}, "
              f"finish {rec.get('finish_reason')}, {rec['seconds']:.2f} s")
        print(f"  reply {rec['text']!r} -> valid (A64) {rec['parsed'] is not None}; reasoning text chars "
              f"{rec.get('reasoning_text_chars')}; tokens in {u.get('prompt_tokens')} out {u.get('completion_tokens')}; "
              f"completion_tokens_details {u.get('completion_tokens_details')}")
    json.dump(dict(prompt_id=sit["id"], prompt_sha256=sit["prompt_sha256"], results=out), open(path, "w"), indent=1)
    print(f"\n{qc.Ledger(led).n} requests in the ledger; {os.path.relpath(path, ROOT)}")


def check_one(model, client=None):
    """The spare Part-A availability request (Max, 12 Dec 2026: qwen3.8-27b): one raw request, same prompt and
    settings as --check, in the same ledger (cap 3 in all, so at most the third request)."""
    import qwen_client as qc
    path = os.path.join(AVAIL, f"run_{model}.json")
    if os.path.exists(path):
        raise SystemExit(f"{path} already exists: nothing sent")
    sit = s17.load_situations(s17.REP_FILE, s17.REP_SHA)[0]
    led = os.path.join(AVAIL, "requests.jsonl")
    pr = PRICES[model]["international"]
    print(f"availability check: 1 request to {model}, prompt '{sit['id']}', A79 settings, no retries; ledger "
          f"{qc.Ledger(led).n} of {CAP_CHECK} used; about ${(306 * pr[0] + 13 * pr[1]) / 1e6:.5f} at the listed price")
    q = qc.QwenArm2(client if client is not None else qc.make_client(), max_requests=CAP_CHECK, ledger_path=led,
                    model=model)
    rec = q._request(sit["prompt"], key=f"{sit['id']}|avail|{model}")
    rec["parsed"] = qc.parse(rec["text"]) if rec["error"] is None else None
    u = rec.get("usage") or {}
    print(f"{model}: HTTP {rec['http_status']}, error {rec['error']}, model returned {rec.get('model')}, finish "
          f"{rec.get('finish_reason')}, {rec['seconds']:.2f} s\n  reply {rec['text']!r} -> valid (A64) "
          f"{rec['parsed'] is not None}; reasoning text chars {rec.get('reasoning_text_chars')}; tokens in "
          f"{u.get('prompt_tokens')} out {u.get('completion_tokens')}; completion_tokens_details "
          f"{u.get('completion_tokens_details')}")
    json.dump(dict(prompt_id=sit["id"], prompt_sha256=sit["prompt_sha256"], results=[dict(model_requested=model, **rec)]),
              open(path, "w"), indent=1)
    print(f"{qc.Ledger(led).n} requests in the ledger; {os.path.relpath(path, ROOT)}")


# ---------------------------------------------------------------- Part B design (C84)
REPEATS_NEW = 10
CAP_FACTOR = 1.10                                  # Max: hard cap = planned calls + 10% for retries
CONC_NEW = 4
ORDER_SEED = 20261212
FLASH_REF = {"repeat": os.path.join(s17.step_dir("3c"), "run.json"),          # C62 step 3c: 20 repeats per prompt
             "a62": os.path.join(s17.step_dir("3a_rescore"), "run.json")}     # C63: 20 fresh repeats per prompt


def prompts():
    """The 34 comparison prompts: the 20 repeat-pilot (model-check) prompts, then the 14 A62 situations; both
    files hash-checked and every prompt re-rendered and compared (s17.load_situations)."""
    rep = [dict(s, set="repeat") for s in s17.load_situations(s17.REP_FILE, s17.REP_SHA)]
    a62 = [dict(s, set="a62") for s in s17.load_situations(s17.A62_FILE, s17.A62_SHA)]
    return rep + a62


def flash_tokens():
    """Flash's prompt tokens per prompt id, from the reference ledgers (first attempt of each decision)."""
    out = {}
    for path in FLASH_REF.values():
        d = json.load(open(path))
        req = {r["i"]: r for r in d["requests"]}
        for r in d["results"]:
            u = req[r["attempts"][0]].get("usage") or {}
            out.setdefault(r["key"].split("|")[0], set()).add(u.get("prompt_tokens"))
    return {k: max(v) for k, v in out.items()}


def plan(models=("qwen3.8-max",)):
    ps = prompts()
    ft = flash_tokens()
    av = json.load(open(os.path.join(AVAIL, "run.json")))
    mx = next(r for r in av["results"] if r["model_requested"] == "qwen3.8-max")
    offset = mx["usage"]["prompt_tokens"] - ft[av["prompt_id"]]          # same prompt, max vs flash
    tin = sum(ft[p["id"]] + offset for p in ps) / len(ps)
    tout = 13.5                                                            # flash 12-14; max's check reply 13
    n = len(ps) * REPEATS_NEW
    cap = int(round(n * CAP_FACTOR))
    print(f"PLAN (C84): {len(ps)} prompts (20 model-check + 14 A62) x {REPEATS_NEW} repeats = {n} decisions per new model, "
          f"one request each if every reply is valid; hard cap {cap} requests per model (+10% for A61 and transport "
          f"retries); concurrency {CONC_NEW}; order default_rng({ORDER_SEED}).permutation. No new flash calls.")
    print(f"  token estimate per call: in {tin:.1f} (flash's per-prompt count {offset:+d}, measured on "
          f"'{av['prompt_id']}': max {mx['usage']['prompt_tokens']} vs flash {ft[av['prompt_id']]}), out {tout}")
    tot = [0.0, 0.0]
    for m in models:
        pr = PRICES[m]
        per = [(tin * pr[s][0] + tout * pr[s][1]) / 1e6 for s in ("international", "global_")]
        tot = [tot[0] + per[0] * n, tot[1] + per[1] * n]
        print(f"  {m}: {n} calls (cap {cap}); per call ${per[0]:.6f} International / ${per[1]:.6f} Global; "
              f"${per[0] * n:.3f} / ${per[1] * n:.3f} for {n}, at most ${per[0] * cap:.3f} / ${per[1] * cap:.3f} at the cap")
    print(f"  TOTAL ({', '.join(models)}): ${tot[0]:.3f} International / ${tot[1]:.3f} Global for {n * len(models)} calls")
    pf = PRICES["qwen3.8-flash"]["international"]
    print(f"  (flash for comparison: ${(tin - offset) * pf[0] / 1e6 + tout * pf[1] / 1e6:.6f} per call International)")


# ---------------------------------------------------------------- Part B: run
def model_dir(model, base=None):
    return os.path.join(base or OUT, model)


def tasks():
    """340 (key, prompt) pairs in C84's fixed order: (prompt, repeat) listed prompt by prompt, permuted by
    default_rng(ORDER_SEED)."""
    import numpy as np
    pairs = [(p, k) for p in prompts() for k in range(REPEATS_NEW)]
    order = np.random.default_rng(ORDER_SEED).permutation(len(pairs))
    return [(f"{pairs[i][0]['id']}|rep{pairs[i][1]}", pairs[i][0]["prompt"]) for i in order], order


def run_model(model, client=None, base=None):
    """SPENDS CREDITS: 340 decisions (C84), hard cap 374 requests in <model>/requests.jsonl."""
    import qwen_client as qc
    d = model_dir(model, base)
    path = os.path.join(d, "run.json")
    if os.path.exists(path):
        raise SystemExit(f"{path} already exists: nothing sent")
    ts, order = tasks()
    cap = int(round(len(ts) * CAP_FACTOR))
    if base is None:
        plan((model,))
    q = qc.QwenArm2(client if client is not None else qc.make_client(), max_requests=cap,
                    ledger_path=os.path.join(d, "requests.jsonl"), model=model)
    res = s17.ask_all(q, ts, conc=CONC_NEW)
    json.dump(dict(model=model, settings=q.settings, cap=cap, order_seed=ORDER_SEED, order=order.tolist(), results=res,
                   requests=q.requests, stats=s17.request_stats(q)), open(path, "w"), indent=1)
    print(f"{model}: {q.n_requests} requests in the ledger (cap {cap}); {len(res)} decisions; {path}")


# ---------------------------------------------------------------- Part B: score (C84's measures)
MODELS_RUN = ("qwen3.8-max",)          # qwen3.8-plus and qwen3.8-27b: model_not_found (Part A)
COL = {"qwen3.8-flash": "#257de0", "qwen3.8-max": "#f47230"}     # categorical slots 1-2 (step21, validated)


def load(model, base=None):
    """results + requests of a model: flash from its two reference runs (C62 3c, C63), others from run.json."""
    if model == "qwen3.8-flash":
        ds = [json.load(open(p)) for p in FLASH_REF.values()]
        return dict(results=[r for d in ds for r in d["results"]], requests=[r for d in ds for r in d["requests"]],
                    settings=[d["settings"] for d in ds])
    d = json.load(open(os.path.join(model_dir(model, base), "run.json")))
    return dict(results=d["results"], requests=d["requests"], settings=[d["settings"]])


def per_prompt(L, ids):
    import numpy as np
    by = {}
    for r in L["results"]:
        by.setdefault(r["key"].split("|")[0], []).append(r)
    out = {}
    for pid in ids:
        fin = [r["final"] for r in by.get(pid, []) if r.get("final")]
        A = np.array([f["stay_home"] for f in fin])
        C = np.array([1 - f["normal"] for f in fin])          # caution c = 1 - P(normal), as step17.score_3a
        out[pid] = dict(n=len(fin), N=len(by.get(pid, [])), A=A.tolist(), C=C.tolist(),
                        mA=float(A.mean()) if len(A) else None, mC=float(C.mean()) if len(C) else None,
                        sdA=float(A.std(ddof=1)) if len(A) > 1 else None, sdC=float(C.std(ddof=1)) if len(C) > 1 else None)
    return out


def validity(L):
    import numpy as np
    rs, req = L["results"], L["requests"]
    u = [r["usage"] for r in req if r.get("usage")]
    return dict(decisions=len(rs), valid_first=sum(bool(r.get("valid_first")) for r in rs),
                valid_final=sum(r.get("final") is not None for r in rs), retries=sum(r.get("retries", 0) for r in rs),
                fallbacks=sum(bool(r.get("fallback")) for r in rs),
                transport_errors_final=sum(r.get("transport_error") is not None for r in rs),
                cap_reached=sum("cap_reached" in r for r in rs), requests=len(req),
                request_errors=[dict(status=r.get("http_status"), error=r.get("error")) for r in req if r.get("error")],
                statuses=sorted({str(r.get("http_status")) for r in req}),
                finish=sorted({str(r.get("finish_reason")) for r in req}),
                models=sorted({str(r.get("model")) for r in req}),
                reasoning_chars=sorted({r.get("reasoning_text_chars", 0) for r in req}),
                reasoning_details=sorted({str(x.get("completion_tokens_details")) for x in u}),
                prompt_tokens_mean=float(np.mean([x["prompt_tokens"] for x in u])),
                completion_tokens_mean=float(np.mean([x["completion_tokens"] for x in u])),
                prompt_tokens_total=int(sum(x["prompt_tokens"] for x in u)),
                completion_tokens_total=int(sum(x["completion_tokens"] for x in u)),
                completion_tokens_range=[min(x["completion_tokens"] for x in u), max(x["completion_tokens"] for x in u)],
                seconds_median=float(np.median([r["seconds"] for r in req])) if req else None,
                wall_s=(max(r["t_end"] for r in req) - min(r["t_start"] for r in req)) if req else None)


def a62_effects(L, model, base=None):
    """C84 measure 4: step17.score_3a itself (the A62 checks, C59/C63) on the model's A62 replies; its own JSON goes
    to <model>/a62_score_3a.json under results/model_compare, never into the pilot folders."""
    d = model_dir(model, base)
    os.makedirs(d, exist_ok=True)
    rows, crit = s17.score_3a(results=L["results"], quiet=True, path=os.path.join(d, "run.json"), out_name="a62_score_3a.json")
    eff = {}
    for name, (x, y) in s17.comparisons().items():
        dd, se = s17.diff_se(rows[x]["cs"], rows[y]["cs"])
        eff[name] = dict(diff=dd, se=se, n=[len(rows[x]["cs"]), len(rows[y]["cs"])])
    eff["_age_ge0"] = crit["ii_count"]
    eff["_c"] = {k: v["c"] for k, v in rows.items()}
    return eff


def score(base=None, models=MODELS_RUN):
    import numpy as np
    from scipy import stats
    ps = prompts()
    ids = [p["id"] for p in ps]
    a62_ids = [p["id"] for p in ps if p["set"] == "a62"]
    allm = ("qwen3.8-flash",) + tuple(models)
    L = {m: load(m, base) for m in allm}
    pp = {m: per_prompt(L[m], ids) for m in allm}
    out = dict(models=allm, per_prompt=pp)
    print("C84 — MODEL COMPARISON (descriptive only; no pass/fail). flash: reference repeats (20 per prompt; C62 step 3c "
          "and C63); " + ", ".join(models) + f": {REPEATS_NEW} per prompt. 34 prompts (20 model-check + 14 A62).")
    print("\n1. VALIDITY")
    val = {}
    for m in allm:
        v = validity(L[m])
        val[m] = v
        print(f"  {m}: valid first time {v['valid_first']}/{v['decisions']}; valid in the end {v['valid_final']}; retries "
              f"{v['retries']}; fallbacks {v['fallbacks']}; transport errors (final) {v['transport_errors_final']}; cap "
              f"{v['cap_reached']}; requests {v['requests']} (errors {len(v['request_errors'])}: {v['request_errors'][:3]}); "
              f"HTTP {v['statuses']}; finish {v['finish']}; model {v['models']}; reasoning chars {v['reasoning_chars']}; "
              f"reasoning details {v['reasoning_details']}; tokens in {v['prompt_tokens_mean']:.1f} out "
              f"{v['completion_tokens_mean']:.2f} per request (out range {v['completion_tokens_range']}); median "
              f"{v['seconds_median']:.2f} s; settings {L[m]['settings'][0]}")
    out["validity"] = val
    print("\n2-3. PER PROMPT: mean A (SD) | mean A+B (SD) | n, per model")
    for pid in ids:
        print(f"  {pid:9s} " + " || ".join(f"{m.split('.')[-1].split('-')[-1]}: {pp[m][pid]['mA']:.3f} ({pp[m][pid]['sdA']:.3f}) | "
                                           f"{pp[m][pid]['mC']:.3f} ({pp[m][pid]['sdC']:.3f}) | {pp[m][pid]['n']}" for m in allm))
    sp = {}
    for m in allm:
        sA = np.array([pp[m][i]["sdA"] for i in ids])
        sC = np.array([pp[m][i]["sdC"] for i in ids])
        sp[m] = dict(sdA_mean=float(sA.mean()), sdA_median=float(np.median(sA)), sdC_mean=float(sC.mean()),
                     sdC_median=float(np.median(sC)),
                     mC_all=float(np.mean([pp[m][i]["mC"] for i in ids])), mA_all=float(np.mean([pp[m][i]["mA"] for i in ids])))
        print(f"  {m}: spread across repeats, SD of A mean {sA.mean():.4f} median {np.median(sA):.4f}; SD of A+B mean "
              f"{sC.mean():.4f} median {np.median(sC):.4f} (over 34 prompts); mean over prompts of mean A "
              f"{sp[m]['mA_all']:.4f}, of mean A+B {sp[m]['mC_all']:.4f}")
    out["spread"] = sp
    print("\n4. A62 EFFECTS (as the A62 checks: difference in mean caution, SE = sqrt(s1^2/n1 + s2^2/n2)); "
          "between models: new - flash, SE = sqrt(SE_new^2 + SE_flash^2)")
    eff = {m: a62_effects(L[m], m, base) for m in allm}
    for m in allm:                                     # score_3a's c must equal the per-prompt mean caution above
        assert all(abs(eff[m]["_c"][i] - pp[m][i]["mC"]) < 1e-12 for i in a62_ids) and len(eff[m]["_c"]) == 14
    for name in s17.comparisons():
        line = " | ".join(f"{m.split('-')[-1]} {eff[m][name]['diff']:+.3f} ({eff[m][name]['se']:.3f})" for m in allm)
        extra = ""
        for m in models:
            dd = eff[m][name]["diff"] - eff["qwen3.8-flash"][name]["diff"]
            se = float(np.hypot(eff[m][name]["se"], eff["qwen3.8-flash"][name]["se"]))
            eff[m][name]["vs_flash"] = dict(diff=dd, se=se)
            extra += f" || {m.split('-')[-1]} - flash {dd:+.3f} ({se:.3f}, {abs(dd) / se:.2f} SE)"
        print(f"  {name:28s} {line}{extra}")
    for m in allm:
        print(f"  {m}: age, band 8 - band 2 >= 0 in {eff[m]['_age_ge0']}/7 histories")
    out["a62_effects"] = eff
    print("\n5. AGREEMENT WITH FLASH (34 prompts)")
    ag = {}
    for m in models:
        r = {}
        for lab, k in (("A+B", "mC"), ("A", "mA")):
            x = np.array([pp["qwen3.8-flash"][i][k] for i in ids])
            y = np.array([pp[m][i][k] for i in ids])
            pr, ps_ = stats.pearsonr(x, y), stats.spearmanr(x, y)
            r[lab] = dict(pearson=float(pr.statistic), pearson_p=float(pr.pvalue), spearman=float(ps_.statistic),
                          mean_diff=float((y - x).mean()), sd_diff=float((y - x).std(ddof=1)),
                          max_abs_diff=float(np.abs(y - x).max()), argmax=ids[int(np.abs(y - x).argmax())])
            print(f"  {m} vs flash, per-prompt mean {lab}: Pearson r {pr.statistic:.3f} (p {pr.pvalue:.1e}), Spearman rho "
                  f"{ps_.statistic:.3f}; mean (new - flash) {r[lab]['mean_diff']:+.4f} (SD over prompts {r[lab]['sd_diff']:.4f}); "
                  f"largest |diff| {r[lab]['max_abs_diff']:.3f} ({r[lab]['argmax']})")
        ag[m] = r
    out["agreement"] = ag
    print("\n6. COST PER CALL (mean tokens per request x listed price; US$)")
    co = {}
    for m in allm:
        v = val[m]
        c = {}
        for sc in ("international", "global_"):
            pr = PRICES[m][sc]
            if pr is None:
                continue
            per = (v["prompt_tokens_mean"] * pr[0] + v["completion_tokens_mean"] * pr[1]) / 1e6
            tot = (v["prompt_tokens_total"] * pr[0] + v["completion_tokens_total"] * pr[1]) / 1e6
            c[sc] = dict(per_call=per, total=tot)
        co[m] = c
        print(f"  {m}: per call ${c['international']['per_call']:.6f} International / ${c['global_']['per_call']:.6f} Global; "
              f"this {'reference set' if m == 'qwen3.8-flash' else 'run'} ({v['requests']} requests) "
              f"${c['international']['total']:.4f} / ${c['global_']['total']:.4f}")
    for m in models:
        print(f"  {m} / flash per call (International): x{co[m]['international']['per_call'] / co['qwen3.8-flash']['international']['per_call']:.1f}")
    out["cost"] = co
    path = os.path.join(base or OUT, "scores.json")
    json.dump(out, open(path, "w"), indent=1)
    print(f"\nwritten {path}")
    return out


def chart(base=None, models=MODELS_RUN):
    """C84's slide chart: (left) mean caution per prompt for every model, prompts ordered by flash's caution;
    (right) the death-level effect c(D125) - c(D0) per model and band, +/- 1.96 SE."""
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import step21_arm2_s1 as s21
    sc = json.load(open(os.path.join(base or OUT, "scores.json")))
    allm = ("qwen3.8-flash",) + tuple(models)
    pp = sc["per_prompt"]
    ids = sorted(pp["qwen3.8-flash"], key=lambda i: pp["qwen3.8-flash"][i]["mC"])
    nrep = {"qwen3.8-flash": 20}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.33, 5.6), dpi=150, gridspec_kw=dict(width_ratios=[3.2, 1]))
    x = np.arange(len(ids))
    for j, m in enumerate(allm):
        off = (j - (len(allm) - 1) / 2) * 0.18
        a1.plot(x + off, [pp[m][i]["mC"] for i in ids], "o", markersize=6, color=COL[m], markeredgecolor="white",
                markeredgewidth=1, label=f"{m} ({nrep.get(m, REPEATS_NEW)} repeats per prompt)")
    a1.set_xticks(x)
    a1.set_xticklabels(ids, rotation=90, fontsize=7.5, color=s21.INK2)
    a1.set_ylim(0, 1)
    a1.set_xlim(-0.7, len(ids) - 0.3)
    a1.set_ylabel("Mean caution per prompt\n(stay home + precautions, A + B)", color=s21.INK2, fontsize=9)
    a1.set_title("Same 34 prompts, two Qwen 3.8 models: mean caution per prompt", color=s21.INK, fontsize=11, loc="left")
    a1.legend(frameon=False, fontsize=8.5, loc="lower right", labelcolor=s21.INK)
    eff = sc["a62_effects"]
    for j, m in enumerate(allm):
        for k, b in enumerate((2, 8)):
            e = eff[m][f"(i) D125 - D0, band {b}"]
            xx = k + (j - (len(allm) - 1) / 2) * 0.22
            a2.errorbar([xx], [e["diff"]], yerr=[1.96 * e["se"]], fmt="o", color=COL[m], markersize=7, capsize=4,
                        elinewidth=2, markeredgecolor="white", markeredgewidth=1)
    a2.axhline(0, color=s21.INK2, linewidth=1)
    a2.set_xticks([0, 1])
    a2.set_xticklabels(["age band 2", "age band 8"], fontsize=9, color=s21.INK2)
    a2.set_xlim(-0.6, 1.6)
    a2.set_ylabel("Caution at 125 deaths minus at 0\n(+/- 1.96 SE)", color=s21.INK2, fontsize=9)
    a2.set_title("Death-level effect", color=s21.INK, fontsize=11, loc="left")
    for ax in (a1, a2):
        for sp_ in ("top", "right"):
            ax.spines[sp_].set_visible(False)
        for sp_ in ("left", "bottom"):
            ax.spines[sp_].set_color(s21.GRID)
        ax.grid(axis="y", color=s21.GRID, linewidth=1)
        ax.set_axisbelow(True)
        ax.tick_params(colors=s21.INK2, labelsize=8.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.text(0.01, 0.01, "Frozen v2 prompts (20 model-check + 14 A62 situations), identical settings (A79; thinking off). "
             "Prompts ordered by qwen3.8-flash's caution. qwen3.8-plus and qwen3.8-27b: not available on the endpoint "
             "(model_not_found).", fontsize=7.5, color=s21.INK2, ha="left", va="bottom")
    p = os.path.join(base or OUT, "model_compare_caution.png")
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    print("written", p)


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    if "--run-max" in sys.argv:
        run_model("qwen3.8-max")
    if "--score" in sys.argv:
        score()
    if "--chart" in sys.argv:
        chart()
    if "--plan" in sys.argv:
        plan()
    if "--check-27b" in sys.argv:
        check_one("qwen3.8-27b")
