"""
Offline tests of experiments/step18_arm2_run.py's plumbing for C67, C75 and C88: arguments, one folder per run,
cap per run, stop/resume for any seed, the scenario option (S1 default, S2, S3), the step-4 pilot and arm-2 S1
seed 0 replayed from their stored answers, and the S2 and S3 worlds against arms 1 and 3 (C66). No network.
"""
import json
import os
import shutil

import numpy as np
import pytest

import qwen_client as qc
import step18_arm2_run as s18

NT = 500                                          # small town, few days: plumbing only


def quiet(*a):
    pass


@pytest.fixture(autouse=True)
def no_real_client(monkeypatch):
    def refuse(*a, **k):
        raise AssertionError("a test tried to create a real Qwen client")
    monkeypatch.setattr(qc, "make_client", refuse)


@pytest.fixture
def short(monkeypatch):
    monkeypatch.setattr(s18, "DAYS", 5)


def go(out, seed, cap=100_000, fake=None, q_class=None, **kw):
    fake = fake or s18._FakeKeyed()
    s = s18.run(fake, out_dir=str(out), n=NT, seed=seed, cap=cap, sleep=quiet, log=quiet,
                q_class=q_class or s18._keyed_q_class(), **kw)
    return s, fake


def arrays(d):
    z = np.load(os.path.join(str(d), "outputs.npz"))
    return {k: z[k] for k in z.files}


def same(a, b):
    return a.keys() == b.keys() and all(np.array_equal(a[k], b[k]) for k in a)


# ---------------------------------------------------------------- arguments and folders
def called(monkeypatch, argv):
    got = {}
    monkeypatch.setattr(s18, "run", lambda **k: got.update(k))
    s18.main(argv)
    return got


def test_no_arguments_is_the_step4_pilot(monkeypatch):
    assert called(monkeypatch, ["--run"]) == dict(out_dir=s18.OUT, cap=50_000, n=1_000, seed=0)


def test_c67_arguments_give_one_folder_per_seed(monkeypatch):
    got = [called(monkeypatch, ["--run", "--n", "15000", "--seed", str(k), "--cap", "123"]) for k in range(5)]
    assert [(g["n"], g["seed"], g["cap"]) for g in got] == [(15_000, k, 123) for k in range(5)]
    assert [os.path.basename(g["out_dir"]) for g in got] == [f"S1_N15000_seed{k}" for k in range(5)]
    assert s18.OUT not in [g["out_dir"] for g in got]


@pytest.mark.parametrize("argv", [["--run", "--n", "15000", "--seed", "0"],            # no cap
                                  ["--run", "--n", "15000", "--cap", "10"],            # no seed
                                  ["--run", "--seed", "1", "--cap", "10"],             # no n
                                  ["--run", "--n", "15000", "--see", "1", "--cap", "10"]])
def test_incomplete_commands_are_refused(monkeypatch, argv):
    monkeypatch.setattr(s18, "run", lambda **k: pytest.fail("run was started"))
    with pytest.raises(SystemExit):
        s18.main(argv)


# ---------------------------------------------------------------- runs
def test_seed_reaches_the_world_and_the_keys(short, tmp_path):
    (s0, f0), (s1, f1) = go(tmp_path / "0", 0), go(tmp_path / "1", 1)
    assert (s0["seed"], s1["seed"]) == (0, 1) and s0["status"] == s1["status"] == "complete"
    assert all(k.startswith(f"S1|{NT}|0|") for k in f0.calls) and all(k.startswith(f"S1|{NT}|1|") for k in f1.calls)
    assert not same(arrays(tmp_path / "0"), arrays(tmp_path / "1"))


def test_a_folder_of_another_run_is_refused_before_any_request(short, tmp_path):
    go(tmp_path, 0)
    n, fake = len(open(tmp_path / "requests.jsonl").readlines()), s18._FakeKeyed()
    with pytest.raises(ValueError, match="another run"):
        go(tmp_path, 1, fake=fake)
    assert not fake.calls and len(open(tmp_path / "requests.jsonl").readlines()) == n


def test_cap_then_stop_file_then_resume_equals_an_uninterrupted_run(short, tmp_path):
    a, fa = go(tmp_path / "A", 3)
    total, out = a["requests_in_ledger"], tmp_path / "B"
    s, f1 = go(out, 3, cap=total // 3)
    assert s["status"] == "paused" and "cap" in s["pause_reason"] and s["requests_in_ledger"] == total // 3
    open(out / "STOP", "w").close()
    s, f2 = go(out, 3)
    assert s["pause_reason"] == "stop file" and not (out / "STOP").exists()
    s, f3 = go(out, 3)
    assert s["status"] == "complete" and same(arrays(tmp_path / "A"), arrays(out))
    calls = [f.calls for f in (f1, f2, f3)]
    assert sum(len(c) for c in calls) == total and set().union(*calls) == set(fa.calls)   # each key exactly once
    assert s18.check_ledger(str(out)) == []


def test_session_totals_survive_dropping_the_request_records(short, tmp_path):
    seen = []

    class Keep(s18._keyed_q_class()):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            seen.append(self)
    s, _ = go(tmp_path, 0, fake=s18._FakeKeyed(fail_key_at=5, fail_times=1), q_class=Keep)
    n = s["answers_stored"]
    assert s["requests_in_ledger"] == n + 1 and s["tokens_this_session"] == dict(prompt=315 * n, completion=13 * n)
    assert [e["code"] for e in s["errors_this_session"]] == ["ServiceUnavailable"] and seen[0].requests == []
    resp = [json.loads(x) for x in open(tmp_path / "requests.responses.jsonl", encoding="utf-8")]
    assert len(resp) == n + 1                                   # every record is still on disk


def test_step4_pilot_replays_bit_identically_from_its_stored_answers(tmp_path):
    if not os.path.exists(os.path.join(s18.OUT, "outputs.npz")):
        pytest.skip("results/pilot/step4 not on this machine")
    shutil.copyfile(os.path.join(s18.OUT, "answers.jsonl"), tmp_path / "answers.jsonl")
    fake = s18._FakeKeyed()
    s = s18.run(fake, out_dir=str(tmp_path), sleep=quiet, log=quiet)
    assert s["status"] == "complete" and not fake.calls and s["requests_in_ledger"] == 0
    assert same(arrays(s18.OUT), arrays(tmp_path))


# ---------------------------------------------------------------- scenario option (C75)
class StoredOnly:
    """No client and no ledger: every answer must already be stored (0 requests)."""

    def __init__(self, *a, **k):
        self.n_requests, self.requests = 0, []

    def ask(self, *a, **k):
        raise AssertionError("an answer was missing from the store")


def test_no_scenario_gives_the_same_call_as_before(monkeypatch):
    import inspect
    assert inspect.signature(s18.run).parameters["scenario"].default == "S1"
    assert inspect.signature(s18.plan).parameters["scenario"].default == "S1"
    assert s18.SCEN == s18.SCENARIOS["S1"] == dict(R0=3.0, T_H=14.0)
    got = called(monkeypatch, ["--run", "--n", "15000", "--seed", "1", "--cap", "123"])
    assert got == dict(out_dir=s18.out_dir_for(15_000, 1), cap=123, n=15_000, seed=1)       # no scenario passed
    assert os.path.basename(got["out_dir"]) == "S1_N15000_seed1"


@pytest.mark.parametrize("sc, params", [("S2", dict(R0=2.0, T_H=14.0)), ("S3", dict(R0=3.0, T_H=28.0))])
def test_s2_and_s3_get_their_own_folders_and_parameters(monkeypatch, sc, params):
    got = [called(monkeypatch, ["--run", "--scenario", sc, "--n", "15000", "--seed", str(k), "--cap", "1500000"])
           for k in range(3)]
    assert [(g["scenario"], g["n"], g["seed"], g["cap"]) for g in got] == [(sc, 15_000, k, 1_500_000) for k in range(3)]
    assert [os.path.basename(g["out_dir"]) for g in got] == [f"{sc}_N15000_seed{k}" for k in range(3)]
    assert s18.SCENARIOS[sc] == params                                       # Scenario_Spec section 3
    assert sorted(s18.SCENARIOS) == ["S1", "S2", "S3"]


@pytest.mark.parametrize("argv", [["--run", "--scenario", "S2"],                                  # pilot is S1 only
                                  ["--run", "--scenario", "S3"],                                  # pilot is S1 only
                                  ["--run", "--scenario", "S4", "--n", "15000", "--seed", "0", "--cap", "1"],
                                  ["--run", "--scenario", "s3", "--n", "15000", "--seed", "0", "--cap", "1"]])
def test_other_scenarios_are_refused(monkeypatch, argv):
    monkeypatch.setattr(s18, "run", lambda **k: pytest.fail("run was started"))
    with pytest.raises(SystemExit):
        s18.main(argv)


def test_scenario_reaches_the_world_and_the_keys(short, tmp_path):
    (a, fa), (b, fb) = go(tmp_path / "S1", 0), go(tmp_path / "S2", 0, scenario="S2")
    assert (a["scenario"], b["scenario"]) == ("S1", "S2") and a["status"] == b["status"] == "complete"
    assert all(k.startswith(f"S1|{NT}|0|") for k in fa.calls) and all(k.startswith(f"S2|{NT}|0|") for k in fb.calls)
    assert not same(arrays(tmp_path / "S1"), arrays(tmp_path / "S2"))
    (c, fc) = go(tmp_path / "S1again", 0, scenario="S1")                     # explicit S1 = default
    assert same(arrays(tmp_path / "S1"), arrays(tmp_path / "S1again")) and set(fc.calls) == set(fa.calls)
    (d, fd) = go(tmp_path / "S3", 0, scenario="S3")                          # C88
    assert d["scenario"] == "S3" and d["status"] == "complete" and all(k.startswith(f"S3|{NT}|0|") for k in fd.calls)
    assert not same(arrays(tmp_path / "S1"), arrays(tmp_path / "S3")) and not same(arrays(tmp_path / "S2"), arrays(tmp_path / "S3"))


@pytest.mark.parametrize("stored, asked", [("S1", "S2"), ("S1", "S3"), ("S2", "S3"), ("S3", "S1"), ("S3", "S2")])
def test_answers_of_another_scenario_are_refused(short, tmp_path, stored, asked):
    go(tmp_path, 0, scenario=stored)
    fake = s18._FakeKeyed()
    with pytest.raises(ValueError, match="another run"):
        go(tmp_path, 0, fake=fake, scenario=asked)
    assert not fake.calls


class _Captured(Exception):
    pass


def capture_world(monkeypatch, fn):
    """The keyword arguments a call makes to run_shared_world (stopped before the world runs)."""
    import shared_world
    got = {}

    def cap(**k):
        got.update(k)
        raise _Captured
    monkeypatch.setattr(shared_world, "run_shared_world", cap)
    with pytest.raises(_Captured):
        fn()
    return got


@pytest.mark.parametrize("sc", ["S1", "S2", "S3"])
def test_arm2_world_is_the_world_of_arm3(monkeypatch, tmp_path, sc):
    import step12_n15k_checks as s12
    import step19_arm3_qwen as s19
    assert s18.SCENARIOS[sc] == s12.SCEN[sc] == s19.SCEN[sc]
    a2 = capture_world(monkeypatch, lambda: s18.run(object(), out_dir=str(tmp_path), n=15_000, seed=2, cap=1,
                                                    q_class=StoredOnly, log=quiet, **({"scenario": sc} if sc != "S1" else {})))
    a3 = capture_world(monkeypatch, lambda: s19.run_one(("q1", sc, 2)))
    a2.pop("decision"), a3.pop("decision")
    f2, f3 = a2.pop("f_D"), a3.pop("f_D")
    assert a2 == a3 and np.array_equal(f2, f3)
    assert a2 == dict(N=15_000, seed=2, days=600, window=7, detection_rate=0.7, redecide_prob=0.3,
                      stop_deciding_when_no_infection=True, **s12.SCEN[sc])


@pytest.mark.parametrize("sc", ["S2", "S3"])
def test_world_reproduces_the_c55_controls_when_everyone_acts_normal(monkeypatch, tmp_path, sc):
    """Disease and decisions use separate random streams, so an arm-2 world in which every answer is
    'normal' must give exactly the same-seed no-behaviour control of C55/C66 (seeds 0-2)."""
    import shared_world
    import step12_n15k_checks as s12
    if not os.path.exists(s12.CACHE):
        pytest.skip("C55 cache not on this machine")
    c = np.load(s12.CACHE)
    real = shared_world.run_shared_world

    class AllNormal(shared_world.DecisionFunction):
        mode, redecides = "discrete", True

        def decide(self, day, agents, view, rng):
            rng.random(len(agents))
            return np.full(len(agents), shared_world.NORMAL, dtype=np.int8)
    for seed in range(3):
        k = capture_world(monkeypatch, lambda: s18.run(object(), out_dir=str(tmp_path / str(seed)), n=15_000, seed=seed,
                                                       cap=1, q_class=StoredOnly, log=quiet, scenario=sc))
        k["decision"] = AllNormal()
        o = real(**k)
        for f in ("incidence", "prevalence", "exposed", "S", "awareness_signal", "recovered", "deaths"):
            assert np.array_equal(np.asarray(o[f], float), c[f"arm1|ctrl|{sc}|{seed}#{f}"]), (sc, seed, f)


S1_SEED0 = os.path.join(s18.ROOT, "results", "arm2", "S1_N15000_seed0")


def test_arm2_s1_seed0_replays_bit_identically_from_its_stored_answers(tmp_path):
    if not os.path.exists(os.path.join(S1_SEED0, "outputs.npz")):
        pytest.skip("results/arm2/S1_N15000_seed0 not on this machine")
    shutil.copyfile(os.path.join(S1_SEED0, "answers.jsonl"), tmp_path / "answers.jsonl")
    ref = np.load(os.path.join(S1_SEED0, "outputs.npz"))
    for kw in ({}, {"scenario": "S1"}):                                     # default, then explicit S1
        s = s18.run(object(), out_dir=str(tmp_path), n=15_000, seed=0, cap=1, q_class=StoredOnly, log=quiet, **kw)
        assert s["status"] == "complete" and s["requests_this_session"] == 0 and s["scenario"] == "S1"
        z = np.load(tmp_path / "outputs.npz")
        assert set(z.files) == set(ref.files)
        assert all(z[k].dtype == ref[k].dtype and z[k].shape == ref[k].shape and z[k].tobytes() == ref[k].tobytes()
                   for k in ref.files)
