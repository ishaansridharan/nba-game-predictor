"""Caching, pacing and retry logic of src/ingest/http.py, with a mocked client (no network)."""
import json

import pytest

from src.ingest.http import Fetcher, RawResponse, RequestFailed, cache_key, cache_path

GOOD = json.dumps({"resultSets": [{"name": "X", "headers": ["A"], "rowSet": [[1]]}]})


class FakeClock:
    def __init__(self):
        self.t = 0.0
        self.sleeps = []

    def clock(self):
        return self.t

    def sleep(self, s):
        self.sleeps.append(s)
        self.t += s


class FakeClient:
    """Returns the queued outcomes in order; an Exception instance is raised instead of returned."""

    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.calls = []

    def __call__(self, endpoint, params, timeout):
        self.calls.append((endpoint, params, timeout))
        o = self.outcomes.pop(0)
        if isinstance(o, Exception):
            raise o
        return o


def ok(text=GOOD, status=200):
    return RawResponse(text=text, status_code=status, url="http://x")


@pytest.fixture
def make(tmp_path):
    def _make(*outcomes, **kw):
        clock, client = FakeClock(), FakeClient(*outcomes)
        f = Fetcher(client=client, raw_dir=str(tmp_path), sleep=clock.sleep, clock=clock.clock, **kw)
        return f, client, clock
    return _make


def test_cache_key_ignores_parameter_order():
    assert cache_key("E", {"a": 1, "b": "x"}) == cache_key("E", {"b": "x", "a": 1})
    assert cache_key("E", {"a": 1}) != cache_key("E", {"a": 2})
    assert cache_key("E", {"a": 1}) != cache_key("F", {"a": 1})


def test_success_is_cached_and_second_call_skips_the_client(make, tmp_path):
    f, client, _ = make(ok())
    first = f.fetch("LeagueGameLog", {"season": "2024-25"})
    second = f.fetch("LeagueGameLog", {"season": "2024-25"})
    assert first == second == json.loads(GOOD)
    assert len(client.calls) == 1
    saved = json.load(open(cache_path("LeagueGameLog", {"season": "2024-25"}, str(tmp_path))))
    assert saved["params"] == {"season": "2024-25"} and saved["response"] == json.loads(GOOD)
    assert f.stats == {"cached": 1, "fetched": 1, "failed": 0, "retries": 0, "empty": 0}


def test_cache_survives_a_new_fetcher(make, tmp_path):
    f, _, _ = make(ok())
    f.fetch("E", {"a": 1})
    f2 = Fetcher(client=FakeClient(), raw_dir=str(tmp_path))  # a client with no outcomes would fail if called
    assert f2.fetch("E", {"a": 1}) == json.loads(GOOD)


def test_retries_with_exponential_backoff_then_succeeds(make):
    f, client, clock = make(TimeoutError("t"), ok(text=""), ok(status=503), ok())
    assert f.fetch("E", {"a": 1}) == json.loads(GOOD)
    assert len(client.calls) == 4
    backoffs = [s for s in clock.sleeps if s >= 2]
    assert backoffs == [2.0, 4.0, 8.0]
    assert f.stats["retries"] == 3


def test_gives_up_after_five_retries_and_logs(make, tmp_path):
    f, client, _ = make(*[TimeoutError("t")] * 6)
    with pytest.raises(RequestFailed):
        f.fetch("E", {"a": 1})
    assert len(client.calls) == 6  # 1 try + 5 retries
    log = [json.loads(line) for line in open(tmp_path / "failures.jsonl")]
    assert log[0]["endpoint"] == "E" and log[0]["params"] == {"a": 1} and log[0]["attempts"] == 6
    assert "TimeoutError" in log[0]["error"]
    assert not f.is_cached("E", {"a": 1})


def test_error_object_is_not_retried_or_cached(make, tmp_path):
    f, client, _ = make(ok(text='{"GROUP_ID": ["Invalid parameters"]}'))
    with pytest.raises(RequestFailed):
        f.fetch("E", {"a": 1})
    assert len(client.calls) == 1
    assert not f.is_cached("E", {"a": 1})
    assert "NonRetryable" in open(tmp_path / "failures.jsonl").read()


def test_bad_bodies_are_never_cached(make):
    f, _, _ = make(*[ok(text="<html>blocked</html>")] * 6)
    with pytest.raises(RequestFailed):
        f.fetch("E", {"a": 1})
    assert not f.is_cached("E", {"a": 1})


def test_pacing_keeps_calls_at_least_min_interval_apart(make):
    f, _, clock = make(ok(), ok(), ok())
    for i in range(3):
        f.fetch("E", {"i": i})
    assert clock.sleeps == [pytest.approx(0.8), pytest.approx(0.8)]


def test_cache_hits_are_not_paced(make):
    f, _, clock = make(ok())
    f.fetch("E", {"a": 1})
    for _ in range(5):
        f.fetch("E", {"a": 1})
    assert clock.sleeps == []


def test_v3_box_score_bodies_are_valid(make):
    f, _, _ = make(ok(text=json.dumps({"meta": {}, "boxScoreTraditional": {"gameId": "1"}})))
    assert "boxScoreTraditional" in f.fetch("BoxScoreTraditionalV3", {"game_id": "1"})


def test_empty_v3_box_score_is_returned_but_not_cached(make, tmp_path):
    empty = {"meta": {}, "boxScorePlayerTrack": {"gameId": "1", "homeTeam": {}, "awayTeam": {}}}
    full = {"meta": {}, "boxScorePlayerTrack": {"gameId": "1", "homeTeam": {"players": [{"personId": 7}]},
                                                 "awayTeam": {"players": [{"personId": 8}]}}}
    f, client, _ = make(ok(text=json.dumps(empty)), ok(text=json.dumps(full)))
    assert f.fetch("BoxScorePlayerTrackV3", {"game_id": "1"}) == empty
    assert not f.is_cached("BoxScorePlayerTrackV3", {"game_id": "1"})
    assert f.stats["empty"] == 1 and "not published yet" in open(tmp_path / "failures.jsonl").read()
    assert f.fetch("BoxScorePlayerTrackV3", {"game_id": "1"}) == full          # the next run asks again
    assert f.is_cached("BoxScorePlayerTrackV3", {"game_id": "1"})
    assert len(client.calls) == 2
