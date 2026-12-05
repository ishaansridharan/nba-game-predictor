import pandas as pd

from src.ingest.collect import game_ids, neutral_site_ids


def log():
    return pd.DataFrame({
        "GAME_ID": ["1", "1", "2", "2"], "season": ["s"] * 4, "GAME_DATE": ["d"] * 4,
        "MATCHUP": ["AAA vs. BBB", "BBB @ AAA", "CCC @ DDD", "DDD @ CCC"]})


def test_neutral_site_games_are_detected_and_excluded():
    assert neutral_site_ids(log()) == {"2"}
    assert game_ids(log()).GAME_ID.tolist() == ["1"]  # configs/seasons.yaml has exclude_neutral_site: true


class _FlakyFetcher:
    """Fails the first `n_fail` calls, then succeeds."""
    def __init__(self, n_fail):
        self.n_fail, self.calls, self.stats = n_fail, 0, {}

    def is_cached(self, e, p):
        return False

    def fetch(self, e, p):
        from src.ingest.http import RequestFailed
        self.calls += 1
        if self.calls <= self.n_fail:
            raise RequestFailed("down")
        return {"ok": p["game_id"]}


def test_local_network_outage_waits_instead_of_pausing():
    from src.ingest.collect import run
    net = {"up": True, "checks": 0}

    def probe():                       # network drops at the 2nd request and returns after 5 checks
        net["checks"] += 1
        if net["checks"] > 5:
            net["up"] = True
        return net["up"]

    class Fetcher(_FlakyFetcher):
        def fetch(self, e, p):
            from src.ingest.http import RequestFailed
            self.calls += 1
            if self.calls == 2:
                net["up"] = False
            if not net["up"]:
                raise RequestFailed("cannot resolve")
            return {"ok": p["game_id"]}

    slept = []
    jobs = [("X", {"game_id": str(i)}) for i in range(4)]
    out, failed = run(Fetcher(0), jobs, "t", probe=probe, sleep=slept.append)
    assert len(out) == 4 and failed == [] and len(slept) == 4


def test_server_failures_still_pause():
    import pytest
    from src.ingest.collect import Paused, run
    f = _FlakyFetcher(n_fail=99)
    jobs = [("X", {"game_id": str(i)}) for i in range(5)]
    with pytest.raises(Paused):
        run(f, jobs, "t", probe=lambda: True, sleep=lambda s: None)
