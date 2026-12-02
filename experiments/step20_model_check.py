"""
Model check before the C67 runs: is the served qwen3.8-flash still answering as it did in the pilot?

Re-sends the 20 repeat-pilot prompts (C59/C62 step 3c, results/pilot/situations_repeat.json, hash
checked) once each, with the unchanged client (A79 settings), and compares them with the pilot's 20
repeats of the same prompts (results/pilot/step3c/run.json):
  format   valid at the first attempt, finish reason, reasoning text, model name, token counts
           (prompt tokens must equal the pilot's for the same prompt)
  spread   per prompt, the new stay-home share A and cautious share A + B against the pilot's mean, SD
           and range; over the 20 prompts, the mean difference and its SE if nothing has changed,
           SE = sqrt(sum sd_i^2 (1 + 1/n_i)) / 20
It reports; it sets no pass mark. Cap 25 HTTP requests in results/arm2/model_check/requests.jsonl.

  --plan   planned calls and rough cost, no network
  --run    SPENDS CREDITS: 20 requests (refused if a finished check is already in the folder)
  --score  compare with the pilot, no network

Usage:  py -3.14 experiments/step20_model_check.py --plan | --run | --score
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import step17_pilot3 as s17  # noqa: E402

OUT = os.path.join(ROOT, "results", "arm2", "model_check")
PILOT_RUN = os.path.join(ROOT, "results", "pilot", "step3c", "run.json")
CAP = 25


def plan():
    n = len(s17.load_situations(s17.REP_FILE, s17.REP_SHA))
    print(f"model check: {n} pilot prompts x 1 = {n} requests if every reply is valid; hard cap {CAP}; pay-as-you-go "
          f"${n * s17.PAYG_PER_CALL:.4f} for {n}, ${CAP * s17.PAYG_PER_CALL:.4f} at the cap")


def run(client=None, out=OUT):
    import qwen_client as qc
    sits = s17.load_situations(s17.REP_FILE, s17.REP_SHA)
    path = os.path.join(out, "run.json")
    if os.path.exists(path):
        raise SystemExit(f"{path} already exists: nothing sent")
    plan()
    q = qc.QwenArm2(client if client is not None else qc.make_client(), max_requests=CAP,
                    ledger_path=os.path.join(out, "requests.jsonl"))
    res = s17.ask_all(q, [(f"{s['id']}|check", s["prompt"]) for s in sits])
    json.dump(dict(settings=q.settings, results=res, requests=q.requests, stats=s17.request_stats(q)),
              open(path, "w"), indent=1)
    print(f"{q.n_requests} requests in the ledger; {path}")


def by_situation(d):
    """{situation: [(final or None, the answering request)]}"""
    req = {r["i"]: r for r in d["requests"]}
    out = {}
    for r in d["results"]:
        out.setdefault(r["key"].split("|")[0], []).append(
            (r.get("final"), req[r["attempts"][-1]] if r.get("attempts") else None))
    return out


def score(out=OUT, pilot_path=PILOT_RUN):
    d, p = json.load(open(os.path.join(out, "run.json"))), json.load(open(pilot_path))
    new, old = by_situation(d), by_situation(p)
    n, valid = len(d["results"]), sum(bool(r.get("valid_first")) for r in d["results"])
    tok = lambda r: (r or {}).get("usage") or {}  # noqa: E731
    same_tok = sum(tok(new[s][0][1]).get("prompt_tokens") in {tok(x).get("prompt_tokens") for _, x in old[s]} for s in new)
    print(f"FORMAT: valid at the first attempt {valid}/{n}; settings equal to the pilot's {d['settings'] == p['settings']}; "
          f"prompt tokens equal to the pilot's for the same prompt {same_tok}/{n}")
    for lab, x in (("check", d), ("pilot", p)):
        st = x["stats"]
        print(f"  {lab}: model {sorted({str(r.get('model')) for r in x['requests']})}, HTTP {st['statuses']}, finish "
              f"{st['finish_reasons']}, reasoning chars {st['reasoning_text_chars']}, reasoning details "
              f"{st['reasoning_details']}, completion tokens {st['completion_tokens']}, errors {len(st['errors'])}, "
              f"median {st['seconds_median']:.2f}s")
    print("\nSPREAD: prompt | pilot n | A pilot mean (SD) [range] -> new | A+B pilot mean (SD) [range] -> new")
    res = {"A": [], "A+B": []}
    for s in new:
        f = new[s][0][0]
        row = []
        for lab, g in (("A", lambda v: v["stay_home"]), ("A+B", lambda v: v["stay_home"] + v["precautions"])):
            o = np.array([g(v) for v, _ in old[s] if v])
            if f is None:
                row.append("no valid answer")
                continue
            x, sd = g(f), o.std(ddof=1)
            res[lab].append((x - o.mean(), sd ** 2 * (1 + 1 / len(o)), o.min() - 1e-9 <= x <= o.max() + 1e-9))
            row.append(f"{o.mean():.3f} ({sd:.3f}) [{o.min():.2f}, {o.max():.2f}] -> {x:.2f}{'' if res[lab][-1][2] else ' OUTSIDE'}")
        print(f"{s:9s} | {len(old[s])} | " + " | ".join(row))
    out_ = dict(valid_first=valid, n=n, same_prompt_tokens=same_tok)
    for lab, v in res.items():
        if not v:
            continue
        m, se, k = np.mean([a for a, _, _ in v]), np.sqrt(sum(b for _, b, _ in v)) / len(v), sum(bool(c) for _, _, c in v)
        out_[lab] = dict(mean_diff=float(m), se=float(se), in_range=k, n=len(v))
        print(f"{lab}: mean new - pilot {m:+.4f} (SE if unchanged {se:.4f}, {m / se if se else 0:+.2f} SE); inside the pilot's "
              f"range {k}/{len(v)} (with 20 repeats and no ties, 19/21 = 90% are expected inside if unchanged)")
    return out_


if __name__ == "__main__":
    for flag, fn in (("--plan", plan), ("--run", run), ("--score", score)):
        if flag in sys.argv:
            fn()
