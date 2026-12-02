"""Offline tests of experiments/step20_model_check.py with a stand-in client. No network."""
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


def test_bad_format_stops_at_the_cap(tmp_path):
    fake = _Pilot(text="I would stay home.")
    s20.run(fake, out=str(tmp_path))
    assert fake.n == s20.CAP and s20.score(out=str(tmp_path))["valid_first"] == 0
