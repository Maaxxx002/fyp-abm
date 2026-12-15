"""Offline tests of experiments/step20_model_check.py with a stand-in client. No network."""
import hashlib
import json
import os

import pytest

import qwen_client as qc
import step17_pilot3 as s17
import step18_arm2_run as s18
import step20_model_check as s20

pytestmark = pytest.mark.skipif(not os.path.exists(s20.PILOT_RUN), reason="results/pilot not on this machine")


class _Pilot(s18._FakeKeyed):
    """Replies with the pilot's own repeat number `rep` of the same prompt, or with fixed text."""

    def __init__(self, rep=0, text=None):
        super().__init__()
        d = json.load(open(s20.PILOT_RUN))
        sits = {s["id"]: s["prompt"] for s in s17.load_situations(s17.REP_FILE, s17.REP_SHA)}
        texts = {r["i"]: r["text"] for r in d["requests"]}
        self.reply = {sits[r["key"].split("|")[0]]: text or texts[r["attempts"][-1]]
                      for r in d["results"] if r["key"].endswith(f"|rep{rep}")}
        self.n = 0

    def create(self, **kw):
        with self.lock:
            self.n += 1
        s18._TLS.key = kw["messages"][0]["content"]
        raw, text = super().create(**kw), self.reply[kw["messages"][0]["content"]]
        parse = raw.parse

        def parsed():
            c = parse()
            c.choices[0].message.content = text
            return c
        raw.parse = parsed
        return raw


@pytest.fixture(autouse=True)
def no_real_client(monkeypatch):
    monkeypatch.setattr(qc, "make_client", lambda *a, **k: pytest.fail("a test tried to create a real Qwen client"))


def test_pilot_answers_score_as_unchanged_and_a_second_run_sends_nothing(tmp_path):
    fake = _Pilot(rep=7)
    s20.run(fake, out=str(tmp_path))
    r = s20.score(out=str(tmp_path))
    assert fake.n == 20 and r["valid_first"] == 20 and r["A"]["in_range"] == r["A+B"]["in_range"] == 20
    assert abs(r["A+B"]["mean_diff"]) < 3 * r["A+B"]["se"]
    with pytest.raises(SystemExit):
        s20.run(fake, out=str(tmp_path))
    assert fake.n == 20


def test_a_changed_model_shows_up(tmp_path):
    s20.run(_Pilot(text="A=90, B=10, C=0"), out=str(tmp_path))
    r = s20.score(out=str(tmp_path))
    assert r["A"]["mean_diff"] > 10 * r["A"]["se"] and r["A"]["in_range"] < 10
    assert r["criteria"][2] is False and r["go"] is False


def test_bad_format_stops_at_the_cap(tmp_path):
    fake = _Pilot(text="I would stay home.")
    s20.run(fake, out=str(tmp_path))
    r = s20.score(out=str(tmp_path))
    assert fake.n == s20.CAP and r["valid_first"] == 0 and r["criteria"][0] is False and r["go"] is False


C68_DIR = os.path.join(s20.ROOT, "results", "arm2", "model_check")
C68_RUN_SHA = "a5bbcee2df94ad6b40803207ff484ae206c1491a571830b5098298cd7a714ecb"     # register C68 result


@pytest.mark.skipif(not os.path.exists(os.path.join(C68_DIR, "run.json")), reason="C68's check not on this machine")
def test_the_coded_verdict_reproduces_c68s_go():
    assert hashlib.sha256(open(os.path.join(C68_DIR, "run.json"), "rb").read()).hexdigest() == C68_RUN_SHA
    r = s20.score(out=C68_DIR)
    assert r["go"] is True and r["criteria"] == [True, True, True]
    assert (r["valid_first"], r["same_prompt_tokens"]) == (20, 20)
    assert round(r["A"]["mean_diff"] / r["A"]["se"], 2) == -0.72 and round(r["A+B"]["mean_diff"] / r["A+B"]["se"], 2) == 1.11


def test_the_folders():
    assert s20.OUT == s20.OUTS["S1"] == C68_DIR
    assert s20.OUTS["S2"] == os.path.join(s20.ROOT, "results", "arm2", "model_check_S2")
    assert s20.OUTS["S3"] == os.path.join(s20.ROOT, "results", "arm2", "model_check_S3")
    assert sorted(s20.OUTS) == ["S1", "S2", "S3"]


def test_no_option_is_c68s_folder_and_s2_is_its_own(monkeypatch):
    got = []
    monkeypatch.setattr(s20, "plan", lambda out=None: got.append(("plan", out)))
    monkeypatch.setattr(s20, "run", lambda client=None, out=None: got.append(("run", out)))
    monkeypatch.setattr(s20, "score", lambda out=None, pilot_path=None: got.append(("score", out)))
    s20.main(["--plan", "--run", "--score"])
    s20.main(["--check", "S2", "--plan", "--run", "--score"])
    s20.main(["--check", "S3", "--plan", "--run", "--score"])
    assert got == [(m, s20.OUTS[c]) for c in ("S1", "S2", "S3") for m in ("plan", "run", "score")]
    for bad in (["--check", "S4", "--plan"], ["--check", "s3", "--plan"]):
        with pytest.raises(SystemExit):
            s20.main(bad)


@pytest.mark.parametrize("sc", ["S2", "S3"])
def test_a_later_check_writes_only_its_own_folder(tmp_path, monkeypatch, sc):
    dirs = {c: tmp_path / ("model_check" if c == "S1" else f"model_check_{c}") for c in ("S1", "S2", "S3")}
    earlier = [c for c in ("S1", "S2") if c < sc]                 # finished checks already there (C68, C77)
    for c in earlier:
        dirs[c].mkdir()
        (dirs[c] / "run.json").write_text(c)
    monkeypatch.setattr(s20, "OUTS", {c: str(d) for c, d in dirs.items()})
    fake = _Pilot(rep=3)
    monkeypatch.setattr(qc, "make_client", lambda *a, **k: fake)
    s20.main(["--check", sc, "--run"])
    assert fake.n == 20 and sorted(os.listdir(dirs[sc])) == ["requests.jsonl", "requests.responses.jsonl", "run.json"]
    for c in earlier:
        assert os.listdir(dirs[c]) == ["run.json"] and (dirs[c] / "run.json").read_text() == c
    r = s20.score(out=str(dirs[sc]))
    assert r["valid_first"] == 20 and set(r) >= {"criteria", "go"}
    with pytest.raises(SystemExit):                               # a finished check is never sent again
        s20.main(["--check", sc, "--run"])
    assert fake.n == 20
