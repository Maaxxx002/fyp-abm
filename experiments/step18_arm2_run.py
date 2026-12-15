"""
Pilot step 4 (register C59 Step 4; build notes C65): one end-to-end arm-2 run.

S1, N = 1,000 (its own frozen quota population, build_population(N=1000, seed=0)), seed 0, 10
initial infected, 7-day window, p = 0.3, A55 stop, 600-day cap, frozen v2 prompt, A79 settings
(src/qwen_client.py, unchanged). Days run in order; within a day the missing answers are requested
at concurrency 8.

Reuse (A78/A81, m = 3; A80): on each day the asked agents are grouped by their exact v2 prompt; a
prompt shared by k agents gets min(3, k) answers, stored under the key
"scenario|N|seed|SHA-256(prompt)|answer index". After all of the day's answers are present, each
asked agent (ascending agent index, the order run_shared_world passes them) draws its answer index
from the decision stream, then one uniform for its action (A52/A56: stay home if u < P(A), else
precautions if u < P(A) + P(B), else normal). An answer that is still invalid after A61's attempts
is stored as a fallback: every agent assigned to it keeps its current action (A61). Because all
draws happen after the day's answers are complete, and in a fixed order, neither arrival order
under concurrency nor a restart can change the outcome.

Store results/pilot/step4/answers.jsonl: one line per answer key, appended, flushed and fsynced as
each reply arrives. Ledger results/pilot/step4/requests.jsonl (cap 50,000 HTTP requests, retries
included, counted across restarts). The run PAUSES (resumable) when the cap is reached, when a
transport error survives the client's retries (ask()'s transport_error; never an A61 fallback), or
on Ctrl+C (requests already in flight are finished and stored first), or at the end of a simulated
day on which the file results/pilot/step4/STOP exists (graceful stop: the day's replies are all
stored, the STOP file is deleted, "PAUSED: stop file" is printed and the script exits normally).
Resume = run the same command again: the run is replayed from day 0 with stored answers and only
answers not yet stored are sent.

Outputs: results/pilot/step4/outputs.npz (per-day world series and per-day arm-2 counts) and
summary.json.

Modes: --offline, --plan, --run, --summary, --check-ledger.
Options (C67; plumbing only, the decision method is the same for every run): --n, --seed, --cap,
--out, --scenario (C75: S1 or S2; C88: S3; Scenario_Spec section 3; default S1). With none of them every mode
is the step-4 pilot (N = 1,000, seed 0, cap 50,000, the folder above; S1 only). Any other run must
name its --seed, and --run also its --cap; its folder is results/arm2/<scenario>_N<n>_seed<seed>
unless --out is given. A folder holds one run only: answers stored for another scenario, N or seed
are refused (the answer key starts with "scenario|N|seed", A80).
Usage:  py -3.14 experiments/step18_arm2_run.py --run
        py -3.14 experiments/step18_arm2_run.py --run --n 15000 --seed 0 --cap <approved cap>
        py -3.14 experiments/step18_arm2_run.py --run --scenario S2 --n 15000 --seed 0 --cap <approved cap>
        py -3.14 experiments/step18_arm2_run.py --run --scenario S3 --n 15000 --seed 0 --cap <approved cap>
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import random
import sys
import threading
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)
import render_v2 as r2  # noqa: E402
from perception import PerceptionV2  # noqa: E402
from shared_world import DecisionFunction, NORMAL, PRECAUTIONS, STAY_HOME  # noqa: E402

SC, N, SEED = "S1", 1_000, 0
SCENARIOS = {"S1": dict(R0=3.0, T_H=14.0),                  # Scenario_Spec section 3
             "S2": dict(R0=2.0, T_H=14.0),                  # C75
             "S3": dict(R0=3.0, T_H=28.0)}                  # C88: arm 2 in S3 after all (A85, reversing C75)
SCEN = SCENARIOS[SC]
P_REDECIDE, M, CONC, CAP, DAYS = 0.3, 3, 8, 50_000, 600
RPS_C60 = 7.44                                               # C60, concurrency 8
PAYG_PER_CALL = 0.00005304                                   # C57
OUT = os.path.join(ROOT, "results", "pilot", "step4")
FROZEN = os.path.join(ROOT, "prompts", "frozen_v2", "arm2_template_v2.txt")
FROZEN_SHA = "fc75ff228eec760454b2a63f98a09a7be756791a50d6b54395f5029152533259"
ACT_NAME = {NORMAL: "normal", PRECAUTIONS: "precautions", STAY_HOME: "stay_home"}


class Pause(Exception):
    pass


HINT_QUOTA = "Credits exhausted: ask the key owner to top up, then run the same command to resume"
HINT_RATE = "Rate limited: wait a few minutes, then resume"
HINT_OTHER = "Transport error: check the connection or the service status, then run the same command to resume"


def transport_pause_text(status, err):
    """HTTP status, Alibaba's error code and message (never the key) and a one-line hint."""
    code, msg = (err or {}).get("code"), (err or {}).get("message")
    text = f"{code} {msg}".lower()
    if "insufficient_quota" in text or ("quota" in text and "exhausted" in text):
        hint = HINT_QUOTA
    elif status == 429:
        hint = HINT_RATE
    else:
        hint = HINT_OTHER
    return f"HTTP {status}, code {code!r}, message {msg!r}", hint


def check_template():
    b = open(FROZEN, "rb").read()
    assert hashlib.sha256(b).hexdigest() == FROZEN_SHA and b.decode("utf-8") == r2.TEMPLATE, \
        "renderer template != frozen v2"


class AnswerStore:
    """Append-only JSONL, one line per answer key; the first line for a key wins."""

    def __init__(self, path):
        self.path, self.lock, self.d, self.duplicates = path, threading.Lock(), {}, 0
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        if os.path.exists(path):
            data = open(path, "rb").read()
            if data and not data.endswith(b"\n"):              # a line torn by a crash is dropped
                data = data[:data.rfind(b"\n") + 1]
                open(path, "wb").write(data)
            for line in data.split(b"\n"):
                if line.strip():
                    rec = json.loads(line)
                    if rec["key"] in self.d:
                        self.duplicates += 1
                    else:
                        self.d[rec["key"]] = rec

    def __contains__(self, key):
        return key in self.d

    def __getitem__(self, key):
        return self.d[key]

    def put(self, rec):
        with self.lock:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
                f.flush()
                os.fsync(f.fileno())
            self.d.setdefault(rec["key"], rec)


class Arm2LLM(DecisionFunction):
    """Arm 2 with the LLM, reuse m (A78/A81), answers stored per A80."""
    mode = "discrete"
    redecides = True

    def __init__(self, q, store, pop, run_key, conc=CONC, m=M, log=print):
        self.q, self.store, self.pop, self.run_key, self.conc, self.m, self.log = q, store, pop, run_key, conc, m, log
        self.stop_event = threading.Event()
        self.fetch_s, self.sent, self.days, self.sent_by_day = 0.0, 0, [], []
        self.hints = []
        self.errors, self.tokens = [], dict(prompt=0, completion=0)
        self.stop_path = None                                   # set by run(): <out_dir>/STOP

    def prompts_for(self, day, agents, view):
        rep = view["reported_deaths"]
        m7 = float(view["awareness_signal"])
        t7 = day - 7
        m7a = float(rep[max(0, t7 - 7):t7].mean()) if t7 > 0 else 0.0
        cum, norm, act, pop = float(rep.sum()), float(view["social_norm"]), view["action"], self.pop
        out = []
        for i in agents:
            p = PerceptionV2(deaths_7day_mean=m7, deaths_cumulative=cum, deaths_7day_mean_7d_ago=m7a,
                             current_action=ACT_NAME[int(act[i])], social_norm=norm, age_band=int(pop.age_band[i]),
                             vulnerability=float(pop.vulnerability[i]), occupation_flex=float(pop.occupation_flex[i]),
                             response_efficacy=float(pop.response_efficacy[i]), population=int(view["N"]), day=int(day))
            out.append(r2.render(p))
        return out

    def fold_requests(self):
        """Keep the session's totals and drop the client's in-memory request records (each is already
        in the ledger's responses file); without this a full-scale run holds them all in memory."""
        for r in self.q.requests:
            u = r.get("usage") or {}
            self.tokens["prompt"] += u.get("prompt_tokens", 0)
            self.tokens["completion"] += u.get("completion_tokens", 0)
            if r.get("error"):
                self.errors.append(r["error"])
        self.q.requests.clear()

    def fetch(self, missing):
        """Request the missing (key, prompt) answers at concurrency; store each as it arrives."""
        import qwen_client as qc
        if not missing:
            return
        reasons, t0 = [], time.time()

        def work(item):
            if self.stop_event.is_set():
                return
            key, prompt = item
            try:
                r = self.q.ask(prompt, key=key)
            except qc.RequestCapReached as e:
                reasons.append(f"request cap: {e}")
                self.stop_event.set()
                return
            if r["transport_error"] is not None:                # never an A61 fallback (C59)
                last = next((x for x in reversed(self.q.requests) if x["i"] == r["attempts"][-1]), {})
                detail, hint = transport_pause_text(last.get("http_status"), r["transport_error"])
                reasons.append(f"transport error after the client's retries: {detail}")
                self.hints.append(hint)
                self.stop_event.set()
                return
            self.store.put(dict(key=key, final=r["final"], fallback=r["fallback"], retries=r["retries"],
                                valid_first=r["valid_first"], request_ids=r["attempts"]))
            self.sent += 1

        ex = cf.ThreadPoolExecutor(max_workers=self.conc)
        futs = [ex.submit(work, it) for it in missing]
        try:
            pending = set(futs)
            while pending:
                _, pending = cf.wait(pending, timeout=0.5)
        except KeyboardInterrupt:
            self.stop_event.set()
            for f in futs:
                f.cancel()
            cf.wait(futs)                                       # requests in flight finish and are stored
            reasons.append("stopped by Ctrl+C")
        finally:
            ex.shutdown(wait=True)
            self.fetch_s += time.time() - t0
            self.fold_requests()
        if reasons or any(k not in self.store for k, _ in missing):
            raise Pause("; ".join(reasons) or "answers missing")

    def decide(self, day, agents, view, rng):
        prompts = self.prompts_for(day, agents, view)
        shas = [hashlib.sha256(p.encode("utf-8")).hexdigest() for p in prompts]
        size, first = {}, {}
        for j, h in enumerate(shas):
            size[h] = size.get(h, 0) + 1
            first.setdefault(h, j)
        n_ans = {h: min(self.m, k) for h, k in size.items()}
        keys_needed = [(f"{self.run_key}|{h}|{a}", prompts[first[h]]) for h in size for a in range(n_ans[h])]
        missing = [kp for kp in keys_needed if kp[0] not in self.store]
        self.fetch(missing)
        # every draw below happens after the day's answers are complete, in ascending agent order
        pick = rng.integers(0, np.array([n_ans[h] for h in shas]))
        u = rng.random(len(agents))
        act = view["action"]
        out = np.empty(len(agents), np.int8)
        n_fb = 0
        for j, i in enumerate(agents):
            f = self.store[f"{self.run_key}|{shas[j]}|{int(pick[j])}"]["final"]
            if f is None:                                       # A61 fallback: keep the current action
                out[j] = act[i]
                n_fb += 1
            else:
                out[j] = STAY_HOME if u[j] < f["stay_home"] else (
                    PRECAUTIONS if u[j] < f["stay_home"] + f["precautions"] else NORMAL)
        self.days.append((day, len(agents), len(size), len(keys_needed), n_fb))     # deterministic per run
        self.sent_by_day.append((day, len(missing)))                                  # depends on the store
        if day % 10 == 0 or missing:
            self.log(f"day {day}: asked {len(agents)}, prompts {len(size)}, answers needed {len(keys_needed)}, "
                     f"sent {len(missing)}, fallbacks applied {n_fb}; requests in ledger {self.q.n_requests}")
        if self.stop_path and os.path.exists(self.stop_path):   # graceful stop: the day's replies are stored
            os.remove(self.stop_path)
            raise Pause("stop file")
        return out


def out_dir_for(n, seed, scenario=SC):
    """One folder per run; the step-4 pilot keeps its own (C65)."""
    return OUT if (n, seed, scenario) == (N, SEED, SC) else os.path.join(ROOT, "results", "arm2",
                                                                         f"{scenario}_N{n}_seed{seed}")


def run(client=None, out_dir=OUT, cap=CAP, conc=CONC, n=N, sleep=time.sleep, log=print, q_class=None, seed=SEED,
        scenario=SC):
    import qwen_client as qc
    from population import build_population
    from shared_world import run_shared_world
    check_template()
    run_key = f"{scenario}|{n}|{seed}"
    store = AnswerStore(os.path.join(out_dir, "answers.jsonl"))
    other = next((k for k in store.d if not k.startswith(run_key + "|")), None)
    if other is not None:
        raise ValueError(f"{out_dir} holds answers of another run ({other.rsplit('|', 2)[0]}), not {run_key}")
    pop = build_population(N=n, seed=0)
    q = (q_class or qc.QwenArm2)(client if client is not None else qc.make_client(), max_requests=cap,
                                 ledger_path=os.path.join(out_dir, "requests.jsonl"), sleep=sleep)
    start_req, start_ans = q.n_requests, len(store.d)
    dec = Arm2LLM(q, store, pop, run_key, conc=conc, log=log)
    dec.stop_path = os.path.join(out_dir, "STOP")
    log(f"start: {start_ans} answers stored, {start_req} requests in ledger (cap {cap}); to stop gracefully, "
        f"create the file {dec.stop_path}")
    t0 = time.time()
    status, reason, o = "complete", None, None
    try:
        o = run_shared_world(N=n, seed=seed, decision=dec, days=DAYS, f_D=pop.vulnerability, window=7,
                             detection_rate=0.7, redecide_prob=P_REDECIDE, stop_deciding_when_no_infection=True,
                             **SCENARIOS[scenario])
    except Pause as e:
        status, reason = "paused", str(e)
    except KeyboardInterrupt:                                   # Ctrl+C outside a fetch: nothing in flight
        status, reason = "paused", "stopped by Ctrl+C (between requests)"
    wall = time.time() - t0
    dec.fold_requests()
    days = np.array(dec.days, np.int64).reshape(-1, 5)
    summ = dict(status=status, pause_reason=reason, scenario=scenario, N=n, seed=seed, m=M, concurrency=conc, cap=cap,
                last_asking_day=int(days[-1, 0]) if len(days) else None,
                requests_in_ledger=q.n_requests, requests_this_session=q.n_requests - start_req,
                answers_stored=len(store.d), answers_sent_this_session=dec.sent, store_duplicates=store.duplicates,
                decisions=int(days[:, 1].sum()) if len(days) else 0, fallbacks_applied=int(days[:, 4].sum()) if len(days) else 0,
                pause_hint=dec.hints[0] if dec.hints else None,
                sent_by_day_this_session=[list(x) for x in dec.sent_by_day if x[1]],
                wall_s_this_session=wall, fetch_s_this_session=dec.fetch_s,
                sustained_rps_this_session=(q.n_requests - start_req) / dec.fetch_s if dec.fetch_s > 0 else None,
                errors_this_session=dec.errors, tokens_this_session=dec.tokens)
    if o is not None:
        EI = np.asarray(o["exposed"]) + np.asarray(o["prevalence"])
        summ.update(final_S=float(o["S"][-1]), last_day_E_plus_I=int(np.flatnonzero(EI > 0)[-1]) if EI.any() else None,
                    peak_prevalence=float(np.max(o["prevalence"])), peak_day=int(np.argmax(o["prevalence"])),
                    total_infected=int(o["total_infected"]))
        np.savez_compressed(os.path.join(out_dir, "outputs.npz"), day_stats=days,
                            **{k: np.asarray(v) for k, v in o.items() if k != "N"})
    json.dump(summ, open(os.path.join(out_dir, "summary.json" if status == "complete" else "summary_paused.json"), "w"),
              indent=1)
    log(f"{status.upper()}{': ' + reason if reason else ''}; requests in ledger {q.n_requests} "
        f"(+{q.n_requests - start_req} this session); answers stored {len(store.d)}; wall {wall:.0f}s")
    for h in dict.fromkeys(dec.hints):
        log(f"HINT: {h}")
    return summ


# ---------------------------------------------------------------- offline checks
_TLS = threading.local()


class _FakeKeyed:
    """Offline stand-in for openai.OpenAI: the reply is a fixed function of the answer key (so a
    resumed run can be compared bit for bit), random delays, optional injected 503s for one key."""

    def __init__(self, fail_key_at=None, fail_times=3, error=(503, "ServiceUnavailable", "x")):
        import httpx2 as httpx
        import openai
        self.httpx, self.openai = httpx, openai
        self.chat = self.completions = self.with_raw_response = self
        self.lock, self.calls, self.seen = threading.Lock(), {}, []
        self.fail_key_at, self.fail_times, self.fail_key, self.error = fail_key_at, fail_times, None, error

    def create(self, **kw):
        key = _TLS.key
        with self.lock:
            if key not in self.calls:
                self.seen.append(key)
                if self.fail_key_at is not None and len(self.seen) == self.fail_key_at:
                    self.fail_key = key
            self.calls[key] = self.calls.get(key, 0) + 1
            n_call = self.calls[key]
        time.sleep(random.random() * 0.003)
        req = self.httpx.Request("POST", "https://example.invalid/chat/completions")
        if key == self.fail_key and n_call <= self.fail_times:
            status, code, message = self.error
            resp = self.httpx.Response(status, request=req, json={"error": {"code": code, "message": message}})
            cls = self.openai.RateLimitError if status == 429 else self.openai.InternalServerError
            raise cls(message, response=resp, body=resp.json())
        h = int(hashlib.sha256(key.encode()).hexdigest(), 16)
        a, b = h % 8, (h >> 8) % 30                              # mostly normal: keeps the fake epidemic short
        body = {"id": "f", "object": "chat.completion", "created": 0, "model": "qwen3.8-flash",
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": f"A={a}, B={b}, C={100 - a - b}"}}],
                "usage": {"prompt_tokens": 315, "completion_tokens": 13, "total_tokens": 328}}
        headers = self.httpx.Headers({"x-request-id": "f"})

        class Raw:
            status_code = 200

            def __init__(self):
                self.headers = headers

            def parse(_self):
                from openai.types.chat import ChatCompletion
                return ChatCompletion.model_validate(body)
        return Raw()


def _keyed_q_class():
    import qwen_client as qc

    class KeyedQwen(qc.QwenArm2):
        def _request(self, prompt, key):
            _TLS.key = key
            return super()._request(prompt, key)
    return KeyedQwen


def offline(n=N):
    import tempfile
    quiet = lambda *a: None  # noqa: E731
    kq = _keyed_q_class()
    nosleep = lambda s: None  # noqa: E731

    def outputs(d):
        z = np.load(os.path.join(d, "outputs.npz"))
        return {k: z[k] for k in z.files}

    with tempfile.TemporaryDirectory() as tmp:
        t0 = time.time()
        # A: uninterrupted
        fa = _FakeKeyed()
        sa = run(fa, out_dir=os.path.join(tmp, "A"), n=n, sleep=nosleep, log=quiet, q_class=kq)
        assert sa["status"] == "complete" and all(c == 1 for c in fa.calls.values())
        assert sa["answers_stored"] == len(fa.calls) == sa["requests_in_ledger"]
        A = outputs(os.path.join(tmp, "A"))
        print(f"A uninterrupted: {sa['requests_in_ledger']} requests, {sa['decisions']} decisions, last asking day "
              f"{sa['last_asking_day']}, final S {sa['final_S']:.4f} ({time.time() - t0:.0f}s)")
        # B: a transport error survives the client's retries -> pause; resume completes
        fb1 = _FakeKeyed(fail_key_at=sa["requests_in_ledger"] // 3)
        sb1 = run(fb1, out_dir=os.path.join(tmp, "B"), n=n, sleep=nosleep, log=quiet, q_class=kq)
        assert sb1["status"] == "paused" and "transport error" in sb1["pause_reason"]
        assert fb1.calls[fb1.fail_key] == 3                     # 1 attempt + 2 client retries, all 503
        fb2 = _FakeKeyed()
        sb2 = run(fb2, out_dir=os.path.join(tmp, "B"), n=n, sleep=nosleep, log=quiet, q_class=kq)
        assert sb2["status"] == "complete"
        B = outputs(os.path.join(tmp, "B"))
        assert A.keys() == B.keys() and all(np.array_equal(A[k], B[k]) for k in A),             f"B differs from A in {[k for k in A if not np.array_equal(A[k], B[k])]}"
        allb = {k: fb1.calls.get(k, 0) + fb2.calls.get(k, 0) for k in set(fb1.calls) | set(fb2.calls)}
        assert set(allb) == set(fa.calls)
        assert all(c == 1 for k, c in allb.items() if k != fb1.fail_key) and allb[fb1.fail_key] == 4
        succ = {k: (fb1.calls.get(k, 0) - (3 if k == fb1.fail_key else 0)) + fb2.calls.get(k, 0) for k in allb}
        assert all(c == 1 for c in succ.values()) and check_ledger(os.path.join(tmp, "B")) == []
        print(f"B transport error at key #{sa['requests_in_ledger'] // 3}: paused on day {sb1['last_asking_day']}; "
              f"resumed and completed; outputs bit-identical to A; every key answered exactly once "
              f"(the failing key was sent 3 times, all 503, then once more on resume)")
        # C: cap pauses; resume (same cap counted from the ledger, then a raised cap) completes
        capc = sa["requests_in_ledger"] // 2
        fc1 = _FakeKeyed()
        sc1 = run(fc1, out_dir=os.path.join(tmp, "C"), n=n, cap=capc, sleep=nosleep, log=quiet, q_class=kq)
        assert sc1["status"] == "paused" and "cap" in sc1["pause_reason"] and sc1["requests_in_ledger"] == capc
        fc2 = _FakeKeyed()
        sc2 = run(fc2, out_dir=os.path.join(tmp, "C"), n=n, cap=capc, sleep=nosleep, log=quiet, q_class=kq)
        assert sc2["status"] == "paused" and sum(fc2.calls.values()) == 0     # same cap: nothing more is sent
        fc3 = _FakeKeyed()
        sc3 = run(fc3, out_dir=os.path.join(tmp, "C"), n=n, cap=CAP, sleep=nosleep, log=quiet, q_class=kq)
        assert sc3["status"] == "complete"
        C = outputs(os.path.join(tmp, "C"))
        assert all(np.array_equal(A[k], C[k]) for k in A), "C differs from A"
        allc = {}
        for f in (fc1, fc2, fc3):
            for k, c in f.calls.items():
                allc[k] = allc.get(k, 0) + c
        assert set(allc) == set(fa.calls) and all(c == 1 for c in allc.values())
        assert check_ledger(os.path.join(tmp, "C")) == []
        print(f"C cap {capc}: paused on day {sc1['last_asking_day']}; a restart under the same cap sent 0 requests; "
              f"raised cap -> completed; outputs bit-identical to A; every key requested exactly once")
        # D: stop requested mid-day (the Ctrl+C path without the signal) -> pause; resume completes
        fd1 = _FakeKeyed()
        timer = {}

        class StopAfter(kq):
            def _request(self, prompt, key):
                timer["n"] = timer.get("n", 0) + 1
                if timer["n"] == sa["requests_in_ledger"] // 4:
                    timer["dec"].stop_event.set()
                return super()._request(prompt, key)
        orig = Arm2LLM.__init__

        def init(self, *a, **k):
            orig(self, *a, **k)
            timer["dec"] = self
        Arm2LLM.__init__ = init
        try:
            sd1 = run(fd1, out_dir=os.path.join(tmp, "D"), n=n, sleep=nosleep, log=quiet, q_class=StopAfter)
        finally:
            Arm2LLM.__init__ = orig
        assert sd1["status"] == "paused"
        fd2 = _FakeKeyed()
        sd2 = run(fd2, out_dir=os.path.join(tmp, "D"), n=n, sleep=nosleep, log=quiet, q_class=kq)
        D = outputs(os.path.join(tmp, "D"))
        assert sd2["status"] == "complete" and all(np.array_equal(A[k], D[k]) for k in A)
        alld = {k: fd1.calls.get(k, 0) + fd2.calls.get(k, 0) for k in set(fd1.calls) | set(fd2.calls)}
        assert all(c == 1 for c in alld.values()) and set(alld) == set(fa.calls)
        assert check_ledger(os.path.join(tmp, "D")) == []
        print(f"D stop flag mid-run: paused; in-flight replies stored; resume completed; bit-identical; every key "
              f"exactly once")
        # E: Credits exhausted (429 insufficient_quota) -> pause with the quota hint; resume completes
        lines = []
        fe1 = _FakeKeyed(fail_key_at=200, fail_times=10 ** 9,
                         error=(429, "insufficient_quota", "Your token-plan quota has been exhausted."))
        se1 = run(fe1, out_dir=os.path.join(tmp, "E"), n=n, sleep=nosleep, log=lines.append, q_class=kq)
        assert se1["status"] == "paused" and se1["pause_hint"] == HINT_QUOTA
        assert "HTTP 429" in se1["pause_reason"] and "insufficient_quota" in se1["pause_reason"]
        assert f"HINT: {HINT_QUOTA}" in lines and any(x.startswith("PAUSED: transport error") for x in lines)
        se2 = run(_FakeKeyed(), out_dir=os.path.join(tmp, "E"), n=n, sleep=nosleep, log=quiet, q_class=kq)
        E = outputs(os.path.join(tmp, "E"))
        assert se2["status"] == "complete" and all(np.array_equal(A[k], E[k]) for k in A)
        print(f"E 429 insufficient_quota: {[x for x in lines if x.startswith(('PAUSED', 'HINT'))]}; resume completed, "
              f"bit-identical")
        # F: rate limited (429, another code) -> pause with the rate-limit hint
        lines = []
        ff = _FakeKeyed(fail_key_at=200, fail_times=10 ** 9, error=(429, "Throttling.RateQuota", "Requests rate limit exceeded"))
        sf = run(ff, out_dir=os.path.join(tmp, "F"), n=n, sleep=nosleep, log=lines.append, q_class=kq)
        assert sf["status"] == "paused" and sf["pause_hint"] == HINT_RATE and f"HINT: {HINT_RATE}" in lines
        print(f"F 429 rate limit: {[x for x in lines if x.startswith(('PAUSED', 'HINT'))]}")
        # G: graceful stop file created mid-run -> pause at the end of that day; resume completes
        lines, gdir = [], os.path.join(tmp, "G")
        made = {}

        class MakeStop(kq):
            def _request(self, prompt, key):
                if self.ledger.n + 1 >= sa["requests_in_ledger"] // 3 and "made" not in made:
                    open(os.path.join(gdir, "STOP"), "w").close()
                    made["made"] = self.ledger.n + 1
                return super()._request(prompt, key)
        fg1 = _FakeKeyed()
        sg1 = run(fg1, out_dir=gdir, n=n, sleep=nosleep, log=lines.append, q_class=MakeStop)
        assert sg1["status"] == "paused" and sg1["pause_reason"] == "stop file" and made
        assert not os.path.exists(os.path.join(gdir, "STOP"))
        assert any(x.startswith("PAUSED: stop file") for x in lines)
        assert sg1["requests_in_ledger"] == sg1["answers_stored"]  # every in-flight reply was stored
        fg2 = _FakeKeyed()
        sg2 = run(fg2, out_dir=gdir, n=n, sleep=nosleep, log=quiet, q_class=kq)
        G = outputs(gdir)
        assert sg2["status"] == "complete" and all(np.array_equal(A[k], G[k]) for k in A)
        allg = {k: fg1.calls.get(k, 0) + fg2.calls.get(k, 0) for k in set(fg1.calls) | set(fg2.calls)}
        assert set(allg) == set(fa.calls) and all(c == 1 for c in allg.values())
        assert check_ledger(gdir) == []
        print(f"G stop file created at request {made['made']}: paused after asking day {sg1['last_asking_day']} "
              f"({sg1['requests_in_ledger']} requests, all stored; STOP deleted); resume completed; bit-identical; "
              f"every key requested exactly once")
    print(f"offline step-4 check OK ({time.time() - t0:.0f}s)")


def plan(n=N, seed=SEED, cap=CAP, out_dir=OUT, scenario=SC):
    import step16_reuse_groups as s16
    import step11_prompt_reuse as s11
    from population import build_population
    from shared_world import run_shared_world
    pop = build_population(N=n, seed=0)
    print(f"{'step 4' if (n, seed) == (N, SEED) else 'C67'} plan: {scenario}, N = {n:,}, seed {seed}, m = {M}, concurrency {CONC}, "
          f"cap {cap if cap is None else format(cap, ',')} (ledger "
          f"{os.path.relpath(out_dir, ROOT)}{os.sep}requests.jsonl)")
    for stub, probs in s11.STUBS.items():
        d = s16.V2Stub(probs, pop)
        run_shared_world(N=n, seed=seed, decision=d, days=DAYS, f_D=pop.vulnerability, window=7, detection_rate=0.7,
                         redecide_prob=P_REDECIDE, stop_deciding_when_no_infection=True, **SCENARIOS[scenario])
        keys = np.concatenate(d.keys)
        _, k = np.unique(keys, return_counts=True)
        calls = {m: int(np.minimum(k, m).sum()) for m in (1, 3)}
        print(f"  stub {stub}: decisions {len(keys):,}; asking days {len(d.days)}; distinct (day, prompt) {len(k):,}; "
              f"calls m=1 {calls[1]:,}, m=3 {calls[3]:,}; at {RPS_C60} req/s: {calls[3] / RPS_C60 / 60:.1f} min; "
              f"pay-as-you-go ${calls[3] * PAYG_PER_CALL:.2f}")
    print("  (estimates from stub dry runs; Qwen's answers change the epidemic, so the live count will differ; "
          "A61 retries add requests)")


def check_ledger(out_dir=OUT):
    """Live check (C59): keys with more than one ledger line, split into A61 / transport retries
    (an earlier line for the key got an invalid reply or an error) and true repeats (an earlier
    line got a valid reply, i.e. the key was sent again after it had been answered)."""
    import qwen_client as qc
    by, resp, n_led = {}, {}, 0                                  # line by line: these files are large at full scale
    for x in open(os.path.join(out_dir, "requests.jsonl"), encoding="utf-8"):
        if x.strip():
            line = json.loads(x)
            by.setdefault(line["key"], []).append(line["i"])
            n_led += 1
    for x in open(os.path.join(out_dir, "requests.responses.jsonl"), encoding="utf-8"):
        if x.strip():
            r = json.loads(x)
            resp[r["i"]] = r.get("error") is None and qc.parse(r.get("text")) is not None       # valid answer?
    multi = {k: v for k, v in by.items() if len(v) > 1}
    repeats, retries = [], 0
    for k, ids in multi.items():
        for i in ids[:-1]:
            if resp.get(i):
                repeats.append(k)
                break
        else:
            retries += 1
    print(f"ledger lines {n_led:,}; distinct keys {len(by):,}; keys with more than one line {len(multi):,} "
          f"(A61 or transport retries {retries:,}; REPEATED after a valid answer {len(repeats):,}); ledger lines "
          f"without a recorded response (in flight when stopped) {sum(i not in resp for v in by.values() for i in v):,}")
    return repeats


def summary(out_dir=OUT):
    for name in ("summary.json", "summary_paused.json"):
        p = os.path.join(out_dir, name)
        if os.path.exists(p):
            print(name, json.dumps(json.load(open(p)), indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Arm-2 run with the LLM (C65, C67)", allow_abbrev=False)
    for flag in ("--offline", "--plan", "--run", "--summary", "--check-ledger"):
        ap.add_argument(flag, action="store_true")
    for opt in ("--n", "--seed", "--cap"):
        ap.add_argument(opt, type=int)
    ap.add_argument("--out")
    ap.add_argument("--scenario", choices=sorted(SCENARIOS))
    a = ap.parse_args(argv)
    pilot = a.n is None and a.seed is None
    if not pilot and (a.n is None or a.seed is None):
        ap.error("a run other than the step-4 pilot needs both --n and --seed")
    if pilot and a.scenario not in (None, SC):
        ap.error(f"the step-4 pilot is {SC} only")
    n, seed = (N, SEED) if pilot else (a.n, a.seed)
    cap = CAP if pilot and a.cap is None else a.cap
    out = os.path.abspath(a.out) if a.out else out_dir_for(n, seed, a.scenario or SC)
    sc = {} if a.scenario is None else dict(scenario=a.scenario)     # no --scenario: the calls of before (S1)
    if a.run and cap is None:
        ap.error("--run needs --cap (the approved request cap of this run)")
    if a.offline:
        offline()
    if a.plan:
        plan(n, seed, cap, out, **sc)
    if a.run:
        run(out_dir=out, cap=cap, n=n, seed=seed, **sc)
    if a.summary:
        summary(out)
    if a.check_ledger:
        check_ledger(out)


if __name__ == "__main__":
    main()
