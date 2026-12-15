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
--score also prints C68's go/no-go verdict (register C68, fixed before the S1 runs): GO only if
  1. 20/20 replies valid first time (A64) and no reasoning text on any reply (a request re-sent by the
     client after a transport error is not an invalid reply);
  2. prompt token counts equal the pilot's for the same prompt, 20/20;
  3. the shift in mean A and the shift in mean A + B are each within 2 SE of 0 (SE as above).
Cap 25 HTTP requests per check, counted in the check's own ledger (<folder>/requests.jsonl).

Folders (--check; one check per folder, and a folder holding a finished check is never written again):
  S1  results/arm2/model_check/      C68's check before the S1 runs (the default, as before)
  S2  results/arm2/model_check_S2/  the second check, before the S2 runs (C75): the same 20 prompts,
                                    client, comparison and go/no-go criteria
  S3  results/arm2/model_check_S3/  the third check, before the S3 runs (C88, A85): the same again

  --plan   planned calls and rough cost, no network
  --run    SPENDS CREDITS: 20 requests (refused if a finished check is already in the folder)
  --score  compare with the pilot and print the go/no-go verdict, no network

Usage:  py -3.14 experiments/step20_model_check.py --plan | --run | --score
        py -3.14 experiments/step20_model_check.py --check S2 --plan | --run | --score
        py -3.14 experiments/step20_model_check.py --check S3 --plan | --run | --score
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import step17_pilot3 as s17  # noqa: E402

OUTS = {"S1": os.path.join(ROOT, "results", "arm2", "model_check"),        # C68, before the S1 runs
        "S2": os.path.join(ROOT, "results", "arm2", "model_check_S2"),     # the second check, before the S2 runs
        "S3": os.path.join(ROOT, "results", "arm2", "model_check_S3")}     # the third check, before the S3 runs (C88)
OUT = OUTS["S1"]
PILOT_RUN = os.path.join(ROOT, "results", "pilot", "step3c", "run.json")
CAP = 25


def plan(out=OUT):
    n = len(s17.load_situations(s17.REP_FILE, s17.REP_SHA))
    print(f"model check: {n} pilot prompts x 1 = {n} requests if every reply is valid; hard cap {CAP}; pay-as-you-go "
          f"${n * s17.PAYG_PER_CALL:.4f} for {n}, ${CAP * s17.PAYG_PER_CALL:.4f} at the cap")
    state = ("a finished check is already there: --run would send nothing" if os.path.exists(os.path.join(out, "run.json"))
             else "no finished check there yet")
    print(f"  folder {os.path.relpath(out, ROOT)}{os.sep} ({state})")


def run(client=None, out=OUT):
    import qwen_client as qc
    sits = s17.load_situations(s17.REP_FILE, s17.REP_SHA)
    path = os.path.join(out, "run.json")
    if os.path.exists(path):
        raise SystemExit(f"{path} already exists: nothing sent")
    plan(out)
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
    out_.update(go_no_go(out_, d["stats"]))
    return out_


def go_no_go(r, stats):
    """C68's criteria 1-3 on score()'s numbers; prints each and the verdict."""
    n = r["n"]
    reason0 = stats.get("reasoning_text_chars") == [0]
    shift = {lab: r[lab]["n"] == n and abs(r[lab]["mean_diff"]) <= 2 * r[lab]["se"] if lab in r else False
             for lab in ("A", "A+B")}
    crit = [n == 20 and r["valid_first"] == n and reason0, r["same_prompt_tokens"] == n, shift["A"] and shift["A+B"]]
    sh = ", ".join(f"{lab} {r[lab]['mean_diff'] / r[lab]['se']:+.2f} SE" if lab in r and r[lab]["se"] else f"{lab} undefined"
                   for lab in ("A", "A+B"))
    print("\nGO/NO-GO (C68 criteria):\n"
          f"  1. valid first time {r['valid_first']}/{n}, reasoning text 0 on every reply {reason0}: "
          f"{'holds' if crit[0] else 'FAILS'}\n"
          f"  2. prompt tokens equal to the pilot's {r['same_prompt_tokens']}/{n}: {'holds' if crit[1] else 'FAILS'}\n"
          f"  3. shifts {sh}, each within 2 SE: {'holds' if crit[2] else 'FAILS'}\n"
          f"VERDICT: {'GO' if all(crit) else 'NO-GO: report and stop'}")
    return dict(criteria=crit, go=all(crit))


def main(argv=None):
    ap = argparse.ArgumentParser(description="20-call model check (C68)", allow_abbrev=False)
    for flag in ("--plan", "--run", "--score"):
        ap.add_argument(flag, action="store_true")
    ap.add_argument("--check", choices=sorted(OUTS), default="S1",
                    help="S1: C68's check, results/arm2/model_check (default); S2: the second check, results/arm2/model_check_S2; S3: the third check, results/arm2/model_check_S3")
    a = ap.parse_args(argv)
    out = OUTS[a.check]
    if a.plan:
        plan(out)
    if a.run:
        run(out=out)
    if a.score:
        score(out=out)


if __name__ == "__main__":
    main()
