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
          "qwen3.8-plus": None}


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


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    if "--plan" in sys.argv:
        plan()
