"""Invariants of the K1 clean tables (data/clean/). Skipped if the tables have not been built."""
import os

import pandas as pd
import pytest
import yaml

OUT = "data/clean"
pytestmark = pytest.mark.skipif(not os.path.exists(f"{OUT}/games.parquet"), reason="clean tables not built")


@pytest.fixture(scope="module")
def t():
    return {n: pd.read_parquet(f"{OUT}/{n}.parquet") for n in ("games", "team_games", "player_games", "players")}


def test_keys_unique(t):
    assert t["games"].game_id.is_unique
    assert not t["team_games"].duplicated(["game_id", "team_id"]).any()
    assert not t["player_games"].duplicated(["game_id", "player_id"]).any()
    assert t["players"].player_id.is_unique


def test_regular_season_only_and_seasons(t):
    g = t["games"]
    assert g.game_id.str[:3].eq("002").all()
    cfg = yaml.safe_load(open("configs/seasons.yaml"))["seasons"]
    assert g.season.min() == cfg["first"] and g.season.max() == cfg["last"]


def test_no_neutral_site_games(t):
    excluded = set(pd.read_csv("reports/excluded_neutral_site_games.csv", dtype=str).GAME_ID)
    assert not (set(t["games"].game_id) & excluded)


def test_two_team_rows_per_game_one_home(t):
    tg = t["team_games"]
    assert (tg.groupby("game_id").size() == 2).all()
    assert (tg.groupby("game_id").is_home.sum() == 1).all()
    assert set(tg.game_id) == set(t["games"].game_id)


def test_scores_consistent(t):
    g, tg = t["games"], t["team_games"]
    home = tg[tg.is_home].set_index("game_id")
    assert (home.pts.reindex(g.game_id).values == g.home_pts.values).all()
    assert (home.opp_pts.reindex(g.game_id).values == g.away_pts.values).all()
    assert (tg.win == (tg.pts > tg.opp_pts)).all()
    assert (g.home_pts != g.away_pts).all()


def test_team_points_equal_player_points(t):
    pl = t["player_games"]
    s = pl.groupby(["game_id", "team_id"]).pts.sum()
    tg = t["team_games"].set_index(["game_id", "team_id"])
    assert (s.reindex(tg.index).values == tg.pts.values).all()


def known_starter_games(pl):
    """(game_id, team_id) pairs where every player row has a known starter flag."""
    k = pl.groupby(["game_id", "team_id"]).starter.apply(lambda s: s.notna().all())
    return k[k].index


def test_starters_plus_bench_equal_team(t):
    tg = t["team_games"].set_index(["game_id", "team_id"])
    tg = tg.loc[tg.index.intersection(known_starter_games(t["player_games"]))]
    assert len(tg) > 0
    for c in ("pts", "fga", "fgm", "fta", "ast", "stl", "blk"):
        d = (tg[f"starters_{c}"].fillna(0) + tg[f"bench_{c}"].fillna(0) - tg[c]).abs()
        # the source has a handful of team-games (2022-24) where player rows and team totals differ by 1
        assert d.max() <= 1 and (d > 0).mean() < 0.001, c


def test_five_starters(t):
    pl = t["player_games"]
    idx = known_starter_games(pl)
    n = pl[pl.starter.fillna(False)].groupby(["game_id", "team_id"]).size().reindex(idx, fill_value=0)
    assert (n == 5).all(), n[n != 5].head()


def test_status_values_and_stats_only_for_played(t):
    pl = t["player_games"]
    assert set(pl.status) <= {"played", "coach_decision", "out", "dnp_unknown"}
    assert pl.loc[pl.status != "played", "pts"].isna().all()
    assert pl.loc[pl.status == "played", "pts"].notna().all()
    assert (pl.loc[pl.status == "out", "absence_reason"] != "").all()


def test_every_listed_player_resolved(t):
    """Nearly every non-playing row has a status from a comment or from nba.com's box score (3 rows remain)."""
    pl = t["player_games"]
    assert (pl.status == "dnp_unknown").sum() <= 5
    assert (pl.starter_source == "unknown").sum() == 0


def test_fixed_columns(t):
    pl = t["player_games"]
    played = pl[pl.status == "played"]
    assert not ((played.pct_pts_ft == 1) & (played.pts == 0)).any()
    early = played[played.season <= "2016-17"]
    assert not ((early.reb_pct == 0) & (early.reb > 0)).any()


def test_bubble_flag(t):
    assert t["games"].bubble.sum() == 88


def test_no_gaps_in_team_columns_used_by_features(t):
    """Columns that were empty for whole seasons in Kaggle are filled (see src/clean/kaggle_tables.py)."""
    tg = t["team_games"]
    cols = ["min", "pts_fb", "pts_paint", "pts_2nd_chance", "pts_off_tov"]
    assert tg[cols].isna().sum().sum() == 0, tg[cols].isna().sum()[lambda s: s > 0]
    # team rebound %: empty only where nba.com has a broken 0.0 (2013-14..2016-17), never 0 with rebounds > 0
    reb = ["oreb_pct", "dreb_pct", "reb_pct", "opp_oreb_pct"]
    assert tg.loc[tg.season >= "2017-18", reb].notna().all().all()
    assert (tg.loc[tg.season < "2017-18", reb].isna().mean() < 0.35).all()
    for c, n in (("oreb_pct", "oreb"), ("dreb_pct", "dreb"), ("reb_pct", "reb")):
        assert not ((tg[c] == 0) & (tg[n] > 0)).any(), c


def test_no_team_with_zero_minutes(t):
    pl = t["player_games"]
    tot = pl[pl.status == "played"].groupby(["game_id", "team_id"])["min"].sum()
    assert (tot > 0).all(), tot[tot == 0].head()
