"""Unit tests for the K2 feature parts (toy data), plus the rate rules against the real clean tables."""
import os

import numpy as np
import pandas as pd
import pytest

from src.features import availability as av
from src.features.elo import elo_ratings, win_prob
from src.features.schedule import schedule_features
from src.features.specs import PLAYER, TEAM
from src.features.windows import components, derive, pregame_windows, window_means

WINDOWS = {"l5": 5, "l10": 10, "std": None, "ewm8": 8}
ELO = {"k": 20, "home_advantage": 100, "bubble_home_advantage": 0, "carryover": 0.75, "mean": 1505, "initial": 1505}


def test_window_means_match_pandas():
    rng = np.random.default_rng(0)
    codes = np.repeat([0, 1, 2], [7, 30, 12])
    x = rng.normal(size=len(codes))
    x[[3, 20, 21]] = np.nan
    vals = pd.DataFrame({"x": np.nan_to_num(x)})
    mask = pd.DataFrame({"x": (~np.isnan(x)).astype(float)})
    got = window_means(vals, mask, codes, WINDOWS)
    s = pd.Series(x)
    g = s.groupby(codes)
    ref = {"l5": g.transform(lambda v: v.rolling(5, min_periods=1).mean()),
           "l10": g.transform(lambda v: v.rolling(10, min_periods=1).mean()),
           "std": g.transform(lambda v: v.expanding().mean()),
           "ewm8": g.transform(lambda v: v.ewm(halflife=8).mean())}
    for w, r in ref.items():
        np.testing.assert_allclose(got[w]["x"].to_numpy(), r.to_numpy(), rtol=1e-9, atol=1e-12, err_msg=w)


def test_ratio_is_ratio_of_totals_not_mean_of_ratios():
    df = pd.DataFrame({"fgm": [1.0, 9.0], "fga": [1.0, 20.0]})
    spec = {"fg_pct": ("ratio", {"fgm": 1.0}, {"fga": 1.0})}
    vals, mask = components(df, spec)
    wm = window_means(vals, mask, np.zeros(2, int), {"std": None})
    assert derive(wm["std"], spec).fg_pct.iloc[-1] == pytest.approx(10 / 21)   # not (1.0 + 0.45) / 2


def _toy_games():
    rows = []
    for season, start in (("2013-14", "2013-11-01"), ("2014-15", "2014-11-01")):
        for i in range(6):
            rows.append(dict(entity=1, season=season, game_date=(pd.Timestamp(start) + pd.Timedelta(days=2 * i)).date(),
                             pts=float(100 + i + (10 if season == "2014-15" else 0))))
    return pd.DataFrame(rows)


def test_pregame_windows_use_only_earlier_games_and_blend():
    p = _toy_games()
    out = pregame_windows(p, p, "entity", {"pts": ("count",)}, WINDOWS, k=10)
    s1 = out[p.season == "2013-14"]
    assert np.isnan(s1.pts_l5.iloc[0]) and s1.gp.iloc[0] == 0          # first game ever: nothing before it
    assert s1.pts_std.iloc[3] == pytest.approx(np.mean([100, 101, 102]))  # games 0-2 only, game 3 excluded
    s2 = out[p.season == "2014-15"]
    last = np.mean([100, 101, 102, 103, 104, 105])
    assert s2.pts_last.iloc[0] == pytest.approx(last)
    assert s2.pts_std.iloc[0] == pytest.approx(last)                     # no game yet: last season's value
    assert s2.pts_std.iloc[2] == pytest.approx((2 * np.mean([110, 111]) + 10 * last) / 12)


def test_pregame_windows_skip_non_played_rows():
    p = _toy_games()
    p = p[p.season == "2013-14"].reset_index(drop=True)
    targets = pd.concat([p, pd.DataFrame([dict(entity=1, season="2013-14", game_date=pd.Timestamp("2013-11-04").date(),
                                               pts=np.nan)])], ignore_index=True)
    out = pregame_windows(targets, p, "entity", {"pts": ("count",)}, WINDOWS, k=10)
    assert out.pts_std.iloc[-1] == pytest.approx(100.5)  # DNP row on 11-04: games of 11-01 and 11-03
    assert out.gp.iloc[-1] == 2


@pytest.mark.parametrize("name, spec, table", [("team", TEAM, "team_games"), ("player", PLAYER, "player_games")])
def test_ratio_rules_reproduce_single_game_values(name, spec, table):
    if not os.path.exists(f"data/clean/{table}.parquet"):
        pytest.skip("clean tables not built")
    df = pd.read_parquet(f"data/clean/{table}.parquet")
    if table == "player_games":
        df = df[df.status == "played"].sample(50000, random_state=0)
    for stat, rule in spec.items():
        if rule[0] != "ratio":
            continue
        vals, mask = components(df, {stat: rule})
        d = vals[f"{stat}|d"].where(mask[f"{stat}|d"] > 0)
        x = vals[f"{stat}|n"] / d.where(d != 0)
        y = df[stat].astype(float)
        ok = x.notna() & y.notna() & np.isfinite(x)
        tol = 0.006 if stat == "ast_to" else 0.0015   # nba.com rounds ast_to to 2 decimals
        assert ((x[ok] - y[ok]).abs() <= tol).mean() >= 0.999, stat


def test_elo_basics():
    g = pd.DataFrame(dict(game_id=["1", "2", "3"], season=["2013-14", "2013-14", "2014-15"],
                          game_datetime_et=pd.to_datetime(["2013-11-01", "2013-11-03", "2014-11-01"]),
                          home_team_id=[1, 2, 1], away_team_id=[2, 1, 2], home_pts=[110, 100, np.nan],
                          away_pts=[100, 101, np.nan], bubble=[False, True, False]))
    e = elo_ratings(g, ELO).set_index("game_id")
    assert e.loc["1", "home_elo"] == e.loc["1", "away_elo"] == 1505
    assert e.loc["1", "elo_prob_home"] == pytest.approx(win_prob(100))
    assert e.loc["2", "elo_home_adv"] == 0                                    # bubble
    assert e.loc["2", "home_elo"] + e.loc["2", "away_elo"] == pytest.approx(2 * 1505)   # zero-sum
    assert e.loc["2", "away_elo"] > 1505                                       # team 1 won game 1
    r1 = e.loc["2", "away_elo"]
    # after game 2 (team 1 won away), carried 75 % toward the mean into 2014-15
    shift = e.loc["3", "home_elo"] - 1505
    assert 0 < shift < r1 - 1505 + 20


def test_schedule_features():
    g = pd.DataFrame(dict(game_id=["a", "b", "c"], season="2013-14",
                          game_date=pd.to_datetime(["2013-11-01", "2013-11-02", "2013-11-10"]).date,
                          home_team_id=[1, 2, 1], away_team_id=[2, 1, 3],
                          arena_city=["Boston", "New York", "Boston"]))
    v = pd.DataFrame(dict(city=["Boston", "New York"], lat=[42.366, 40.751], lon=[-71.062, -73.993],
                          utc_offset_std=[-5, -5]))
    s = schedule_features(g, v, {"rest_cap_days": 7, "recent_days": 7}).set_index(["game_id", "team_id"])
    assert s.loc[("a", 1), "first_game_of_season"] and s.loc[("a", 1), "travel_km"] == 0
    assert s.loc[("b", 1), "rest_days"] == 1 and s.loc[("b", 1), "b2b"]
    assert 290 < s.loc[("b", 1), "travel_km"] < 320                              # Boston -> New York
    assert s.loc[("c", 1), "rest_days"] == 7 and s.loc[("c", 1), "games_last7"] == 0  # 8 days later: capped
    assert s.loc[("b", 1), "games_last7"] == 1


def test_out_players_rules():
    d = pd.to_datetime
    pg = pd.DataFrame(dict(
        game_id=["g1", "g1", "g1", "g2", "g3", "g3", "g4"],
        season="2013-14",
        game_date=d(["2013-11-01", "2013-11-01", "2013-11-01", "2013-11-03", "2013-11-05", "2013-11-05",
                     "2013-11-07"]).date,
        team_id=[1, 1, 1, 9, 1, 1, 1],
        player_id=[10, 11, 12, 12, 10, 11, 10],
        status=["played", "played", "played", "played", "coach_decision", "out", "played"],
        min=[30.0, 20.0, 10.0, 15.0, np.nan, np.nan, 30.0]))
    team_games = pd.DataFrame(dict(game_id=["g3", "g4"], team_id=[1, 1], season="2013-14",
                                   game_date=d(["2013-11-05", "2013-11-07"]).date))
    st = av.minutes_state(pg, 8)
    outs = av.out_players(team_games, pg, st)
    got = set(map(tuple, outs[["game_id", "player_id"]].to_numpy()))
    # g3: 10 coach's decision (active), 11 listed out, 12 moved to team 9 -> only 11 is out
    # g4: 11 not in the box score -> out (inactive); 10 played
    assert got == {("g3", 11), ("g4", 11)}
    assert outs.min_ewm.iloc[0] == pytest.approx(20.0)


def test_rolling_home_advantage_follows_the_league_and_ignores_same_day_results():
    from src.features.elo import fit_home_advantage
    d = np.random.default_rng(0).normal(0, 100, 2000)
    won = np.random.default_rng(1).uniform(size=2000) < win_prob(d + 60)
    assert fit_home_advantage(d, won) == pytest.approx(60, abs=12)
    cfg = {**ELO, "home_advantage_mode": "rolling", "home_advantage_window": 4}
    days = pd.to_datetime(["2013-11-01 19:00", "2013-11-01 22:00", "2013-11-02 19:00", "2013-11-03 19:00", "2013-11-04 19:00"])
    g = pd.DataFrame(dict(game_id=list("abcde"), season="2013-14", game_datetime_et=days,
                          home_team_id=[1, 3, 2, 4, 1], away_team_id=[2, 4, 1, 3, 3],
                          home_pts=[90, 90, 90, 90, np.nan], away_pts=[100, 100, 100, 100, np.nan], bubble=False))
    e = elo_ratings(g, cfg).set_index("game_id")
    assert e.loc["a", "elo_home_adv"] == e.loc["b", "elo_home_adv"] == 100      # same day: nothing known yet
    assert e.loc["c", "elo_home_adv"] < 100                                      # home teams lost on 11-01
    assert e.loc["e", "elo_home_adv"] < e.loc["d", "elo_home_adv"] < e.loc["c", "elo_home_adv"]
