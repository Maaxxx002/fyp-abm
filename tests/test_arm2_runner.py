"""
Offline tests of experiments/step18_arm2_run.py's plumbing for C67: arguments, one folder per run,
cap per run, stop/resume for any seed, and the step-4 pilot replayed from its stored answers. No network.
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


def go(out, seed, cap=100_000, fake=None, q_class=None):
    fake = fake or s18._FakeKeyed()
    s = s18.run(fake, out_dir=str(out), n=NT, seed=seed, cap=cap, sleep=quiet, log=quiet,
                q_class=q_class or s18._keyed_q_class())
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
