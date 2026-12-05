"""Phase K1: build the clean tables from the pinned Kaggle dataset.

    python -m src.clean.kaggle_tables

Outputs (data/clean/, also as views in data/nba.duckdb):
  games.parquet         one row per game: date (US Eastern), home/away team, scores, NBA Cup and bubble flags
  team_games.parquet    one row per team per game: registry stats under canonical names, plus starter/bench splits
  player_games.parquet  one row per player listed in a box score: status (played / coach_decision / out / dnp_unknown),
                        absence reason, minutes, registry stats (null when the player did not play)
  players.parquet       biographical data: height, weight, position flags (current, not per season)

Rules (decisions in reports/k0_dataset_profile.md and the K0 checkpoint):
  - regular season only (game id prefix 002), seasons from configs/seasons.yaml; neutral-site games removed
  - columns renamed with configs/kaggle_column_map.csv (exact matches whose registry decision is keep)
  - fixes: team tov = turnovers + turnoversTeam from 2024-25; player pct_pts_ft = ftm / pts;
    team plus_minus = pts - opp_pts; player oreb/dreb/reb pct for 2013-14..2016-17 from cached nba.com
    BoxScoreAdvancedV3 (Kaggle's are broken there); one wrong score fixed via configs/kaggle_corrections.csv
  - gaps filled (K2 review, 2026-12-06): team oreb/dreb/reb pct 2013-14..2016-17 from BoxScoreAdvancedV3 and
    opp_oreb_pct = 1 - dreb_pct, except where nba.com has 0.0 with rebounds > 0 (left empty, ~15 % of those seasons); 2021-22 team pts_fb / pts_paint / pts_2nd_chance from the opponent's opp_ columns;
    team minutes from LeagueGameLog where Kaggle has none; player minutes from BoxScorePlayerTrackV3 where Kaggle
    has 0 for a whole team (4 games in 2026-27)
  - outcome columns (scores, win, plus-minus, season record) are kept for targets and box-score history only;
    features must use them from earlier games only (Phase K2)
"""
from __future__ import annotations

import os

import duckdb
import numpy as np
import pandas as pd
import yaml

from src.clean.availability import classify
from src.ingest.collect import neutral_site_ids
from src.ingest.http import Fetcher, result_sets
from src.ingest.kaggle_source import load, raw_dir

OUT = "data/clean"
DB = "data/nba.duckdb"
REB_PCT_FROM_V3 = ("2013-14", "2014-15", "2015-16", "2016-17")
TOV_PLUS_TEAM_FROM = "2024-25"
MIRRORED = ["pts_fb", "pts_paint", "pts_2nd_chance", "pts_off_tov"]
COUNTS = ["pts", "fgm", "fga", "fg3m", "fg3a", "ftm", "fta", "oreb", "dreb", "reb", "ast", "stl", "blk", "tov", "pf"]


def column_map(entity: str) -> dict[str, str]:
    m = pd.read_csv("configs/kaggle_column_map.csv")
    m = m[(m.entity == entity) & (m.status == "exact") & (m.keep == "y")]
    mapping = dict(zip(m.kaggle_column, m.canonical_name))
    if entity == "team":
        mapping.pop("pointsFromTurnovers", None)            # same stat as pointsOffTurnovers (which matches exactly)
        mapping["percentAssistedFieldGoalsMade"] = "pct_ast_fgm"  # equals ast_pct for teams; registry keeps both names
        mapping.pop("plusMinusPoints", None)                # recomputed as pts - opp_pts
    if entity == "player":
        mapping.pop("percentPointsFreeThrow", None)         # recomputed (Kaggle has 1.0 when pts = 0)
        # broken in 2013-14..2016-17 only (so not an exact match overall); those seasons are replaced from nba.com
        mapping.update({"offensiveReboundPercentage": "oreb_pct", "defensiveReboundPercentage": "dreb_pct",
                        "reboundPercentage": "reb_pct"})
    dup = pd.Series(mapping).value_counts()
    assert (dup == 1).all(), f"two Kaggle columns map to one name: {dup[dup > 1].index.tolist()}"
    return mapping


# ------------------------------------------------------------------------------------------------ games
def build_games(team_log: pd.DataFrame) -> pd.DataFrame:
    g = load("Games.csv")
    cfg = yaml.safe_load(open("configs/seasons.yaml"))
    if cfg.get("exclude_neutral_site"):
        g = g[~g.gid.isin(neutral_site_ids(team_log))]
    bub = cfg["bubble"]
    sub = g.gameSubtype.fillna("").astype(str)
    out = pd.DataFrame({
        "game_id": g.gid, "season": g.season,
        "game_date": pd.to_datetime(g.gameDateTimeEst.str[:10]).dt.date,
        "game_datetime_et": pd.to_datetime(g.gameDateTimeEst),
        "home_team_id": g.hometeamId.astype("int64"), "away_team_id": g.awayteamId.astype("int64"),
        "home_pts": g.homeScore.astype("int64"), "away_pts": g.awayScore.astype("int64"),
        "nba_cup": sub.isin(["in-season", "in-season-knockout"]) | g.gameType.str.contains("Cup", na=False),
    })
    # venue city from nba.com's season schedule (Kaggle has it only from 2024-25); bubble games are listed as Orlando
    venues = venues_from_schedule(sorted(out.season.unique()))
    out["arena_city"] = out.game_id.map(venues)
    assert out.arena_city.notna().all(), f"{out.arena_city.isna().sum()} games without a venue in the cached schedule"
    out["home_win"] = out.home_pts > out.away_pts
    out["bubble"] = (out.season == bub["season"]) & (pd.to_datetime(out.game_date) >= pd.Timestamp(bub["from_date"]))
    return out.sort_values(["game_date", "game_id"]).reset_index(drop=True)


def venues_from_schedule(seasons: list[str]) -> pd.Series:
    """game_id -> arena city, from cached nba.com ScheduleLeagueV2 (one request per season; cache only)."""
    f = Fetcher(client=None)
    out = {}
    for s in seasons:
        params = {"league_id": "00", "season": s}
        assert f.is_cached("ScheduleLeagueV2", params), f"schedule for {s} not cached"
        for day in f.fetch("ScheduleLeagueV2", params)["leagueSchedule"]["gameDates"]:
            for x in day["games"]:
                out[x["gameId"]] = str(x["arenaCity"]).split(",")[0].strip()   # "Mexico City, Mexico" -> "Mexico City"
    return pd.Series(out)


# ------------------------------------------------------------------------------------------------ players
def reb_pct_from_v3(game_ids: list[str]) -> pd.DataFrame:
    """Player oreb/dreb/reb pct from cached BoxScoreAdvancedV3 (cache only, no network). Ghost rows dropped."""
    f = Fetcher(client=None)
    rows = []
    for g in game_ids:
        if not f.is_cached("BoxScoreAdvancedV3", {"game_id": g}):
            continue
        ds = result_sets("BoxScoreAdvancedV3", f.fetch("BoxScoreAdvancedV3", {"game_id": g}))["PlayerStats"]
        d = pd.DataFrame(ds["data"], columns=ds["headers"])
        d = d.assign(_blank=d["minutes"].fillna("").astype(str).str.strip().eq("")) \
            .sort_values("_blank").drop_duplicates("personId")
        rows.append(pd.DataFrame({"game_id": g, "player_id": d.personId.astype("int64"),
                                  "oreb_pct": d.offensiveReboundPercentage, "dreb_pct": d.defensiveReboundPercentage,
                                  "reb_pct": d.reboundPercentage}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(
        columns=["game_id", "player_id", "oreb_pct", "dreb_pct", "reb_pct"])


def traditional_from_v3(game_ids: list[str]) -> pd.DataFrame:
    """Starter slot and comment per player from cached BoxScoreTraditionalV3 (cache only).

    nba.com fills `position` only for the five starters of each team, so a non-blank position means "started".
    """
    f = Fetcher(client=None)
    rows = []
    for g in game_ids:
        if not f.is_cached("BoxScoreTraditionalV3", {"game_id": g}):
            continue
        ds = result_sets("BoxScoreTraditionalV3", f.fetch("BoxScoreTraditionalV3", {"game_id": g}))["PlayerStats"]
        d = pd.DataFrame(ds["data"], columns=ds["headers"])
        d = d.assign(_blank=d["minutes"].fillna("").astype(str).str.strip().eq("")) \
            .sort_values("_blank").drop_duplicates("personId")
        pos = d["position"].fillna("").astype(str).str.strip()
        rows.append(pd.DataFrame({"game_id": g, "player_id": d.personId.astype("int64"),
                                  "v3_position": pos, "v3_comment": d["comment"].fillna("").astype(str).str.strip()}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(
        columns=["game_id", "player_id", "v3_position", "v3_comment"])


def listed_by_v3(game_ids: list[str]) -> pd.DataFrame:
    """Every player nba.com lists in a game's box score, with its comment (cached BoxScorePlayerTrackV3, all games).

    nba.com lists every active player, including those who sat ("DNP - Coach's Decision"); inactive players
    are left out.
    """
    f = Fetcher(client=None)
    rows = []
    for g in game_ids:
        if not f.is_cached("BoxScorePlayerTrackV3", {"game_id": g}):
            continue
        ds = result_sets("BoxScorePlayerTrackV3", f.fetch("BoxScorePlayerTrackV3", {"game_id": g}))["PlayerStats"]
        d = pd.DataFrame(ds["data"], columns=ds["headers"]).drop_duplicates("personId")
        rows.append(pd.DataFrame({"game_id": g, "player_id": d.personId.astype("int64"),
                                  "nba_comment": d["comment"].fillna("").astype(str).str.strip()}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["game_id", "player_id", "nba_comment"])


def kaggle_starters_ok(p: pd.DataFrame) -> pd.Series:
    """Kaggle's startingPosition marks starters only from 2017-18 (not 2021-22), and only where a team has exactly 5."""
    marked = p.starting_position.fillna("").astype(str).str.strip().ne("")
    n = marked.groupby([p.game_id, p.team_id]).transform("sum")
    return (p.season >= "2017-18") & (p.season != "2021-22") & (n == 5)


def build_player_games(games: pd.DataFrame, player_log: pd.DataFrame) -> pd.DataFrame:
    basic = load("PlayerStatistics.csv")
    ext = load("PlayerStatisticsExtended.csv")
    basic = basic[basic.gid.isin(games.game_id)]
    ext = ext[ext.gid.isin(games.game_id)]
    cmap = column_map("player")
    stats = ext[["gid", "personId"] + list(cmap)].rename(columns=cmap)
    stats["plus_minus"] = ext["plusMinusPoints"]

    p = basic[["gid", "season", "personId", "firstName", "lastName", "playerteamId", "opponentteamId", "home",
               "numMinutes", "comment", "startingPosition"]].merge(stats, on=["gid", "personId"], how="left")
    p = p.rename(columns={"gid": "game_id", "personId": "player_id", "playerteamId": "kaggle_team_id",
                          "opponentteamId": "kaggle_opponent_team_id", "numMinutes": "min",
                          "firstName": "first_name", "lastName": "last_name", "startingPosition": "starting_position"})
    p["player_id"] = p.player_id.astype("int64")
    p["is_home"] = p.pop("home").astype(bool)

    # team ids from the game's home/away teams (Kaggle leaves them empty for 2021-22); must agree where Kaggle has them
    gm = games.set_index("game_id")
    home_id, away_id = p.game_id.map(gm.home_team_id), p.game_id.map(gm.away_team_id)
    p["team_id"] = np.where(p.is_home, home_id, away_id).astype("int64")
    p["opponent_team_id"] = np.where(p.is_home, away_id, home_id).astype("int64")
    known = p.kaggle_team_id.notna()
    bad = (p.loc[known, "kaggle_team_id"].astype("int64") != p.loc[known, "team_id"]).sum()
    assert bad == 0, f"{bad} player rows whose team id disagrees with the game's home/away flag"
    p = p.drop(columns=["kaggle_team_id", "kaggle_opponent_team_id"])

    # starters and comments from nba.com where Kaggle lacks them
    v3 = traditional_from_v3(sorted(p.loc[~kaggle_starters_ok(p) | (p.season == "2021-22"), "game_id"].unique()))
    p = p.merge(v3, on=["game_id", "player_id"], how="left")
    ok = kaggle_starters_ok(p)
    p["starter_source"] = np.select([ok, p.v3_position.notna()], ["kaggle", "nba.com"], "unknown")
    p["starter"] = pd.array(np.where(ok, p.starting_position.fillna("").astype(str).str.strip().ne(""),
                                     p.v3_position.fillna("").ne("")), dtype="boolean")
    p.loc[p.starter_source == "unknown", "starter"] = pd.NA
    p["starting_position"] = np.where(ok, p.starting_position, p.v3_position.replace("", pd.NA))
    blank = p.comment.fillna("").astype(str).str.strip().eq("")
    use_v3 = blank & p.v3_comment.fillna("").ne("")
    p["comment_source"] = np.select([~blank, use_v3], ["kaggle", "nba.com"], "")
    p["comment"] = np.where(use_v3, p.v3_comment, p.comment)
    p = p.drop(columns=["v3_position", "v3_comment"])

    # status: minutes, any recorded stat, or a row in nba.com's LeagueGameLog (a few seconds round to 0 minutes) = played
    any_stat = p[["pts", "reb", "ast", "fga", "fta", "stl", "blk", "tov", "pf", "plus_minus"]].fillna(0).ne(0).any(axis=1)
    in_log = pd.MultiIndex.from_frame(p[["game_id", "player_id"]]).isin(
        pd.MultiIndex.from_frame(player_log[["GAME_ID", "PLAYER_ID"]].astype({"PLAYER_ID": "int64"})))
    played = (p["min"].fillna(0) > 0) | any_stat | in_log
    cls = p.comment.map(classify)
    p["status"] = np.where(played, "played", cls.str[0])
    p["absence_reason"] = np.where(played, "", cls.str[1])
    blank = p.comment.fillna("").astype(str).str.strip().eq("")
    p.loc[~played & blank, "status"] = "dnp_unknown"   # listed, no minutes, no stats, not in the log, no comment
    # resolve those with nba.com's own box score: not listed there = inactive (out); listed with a comment = classify it
    unk = p.status == "dnp_unknown"
    nba = listed_by_v3(sorted(p.loc[unk, "game_id"].unique()))
    have = set(nba.game_id)
    p = p.merge(nba, on=["game_id", "player_id"], how="left")
    unlisted = unk & p.game_id.isin(have) & p.nba_comment.isna()
    p.loc[unlisted, ["status", "absence_reason"]] = ["out", "inactive"]
    commented = unk & p.nba_comment.fillna("").ne("")
    cls2 = p.loc[commented, "nba_comment"].map(classify)
    p.loc[commented, "status"], p.loc[commented, "absence_reason"] = cls2.str[0], cls2.str[1]
    p.loc[commented, "comment"], p.loc[commented, "comment_source"] = p.loc[commented, "nba_comment"], "nba.com"
    p = p.drop(columns="nba_comment")
    played = p.status.eq("played")
    p.loc[played, "min"] = p.loc[played, "min"].fillna(0)

    # fixes
    # whole team at 0 minutes (a few 2026-27 games in Kaggle): minutes from nba.com's tracking box score
    tot = p.loc[played].groupby(["game_id", "team_id"])["min"].transform("sum")
    zero_games = sorted(p.loc[played].loc[tot == 0, "game_id"].unique())
    if zero_games:
        mv = minutes_from_v3(zero_games)
        p = p.merge(mv, on=["game_id", "player_id"], how="left")
        fix = p.game_id.isin(zero_games) & played & p.min_v3.notna()
        p.loc[fix, "min"] = p.loc[fix, "min_v3"]
        p = p.drop(columns="min_v3")
        print(f"player minutes filled from nba.com for {len(zero_games)} games ({int(fix.sum())} rows)")
    p["pct_pts_ft"] = np.where(p.pts > 0, p.ftm / p.pts.where(p.pts > 0), 0.0).round(3)
    early = p.season.isin(REB_PCT_FROM_V3)
    v3a = reb_pct_from_v3(sorted(p.loc[early, "game_id"].unique()))
    p = p.merge(v3a.rename(columns={c: f"{c}_v3" for c in ("oreb_pct", "dreb_pct", "reb_pct")}),
                on=["game_id", "player_id"], how="left")
    for c in ("oreb_pct", "dreb_pct", "reb_pct"):
        p[c] = np.where(early, p[f"{c}_v3"], p[c])
        p = p.drop(columns=f"{c}_v3")

    stat_cols = [c for c in stats.columns if c not in ("gid", "personId")] + ["pct_pts_ft"]
    p.loc[p.status != "played", stat_cols + ["min"]] = np.nan
    p = p.merge(games[["game_id", "game_date"]], on="game_id")
    front = ["game_id", "season", "game_date", "team_id", "opponent_team_id", "is_home", "player_id", "first_name",
             "last_name", "starter", "starter_source", "starting_position", "status", "absence_reason", "comment",
             "comment_source", "min"]
    return p[front + [c for c in p.columns if c not in front]].sort_values(["game_date", "game_id", "team_id", "player_id"]) \
        .reset_index(drop=True)


def tracking_from_v3(game_ids: list[str]) -> dict[str, pd.DataFrame]:
    """Kept BoxScorePlayerTrackV3 stats (registry names) for player and team rows, from the cache only."""
    reg = pd.read_csv("configs/stat_catalog.csv")
    reg = reg[(reg.endpoint == "BoxScorePlayerTrackV3") & (reg.keep == "y") & (reg.role == "stat")]
    cols = {ds: dict(zip(d.raw_column, d.canonical_name)) for ds, d in reg.groupby("dataset")}
    f = Fetcher(client=None)
    out = {"PlayerStats": [], "TeamStats": []}
    for g in game_ids:
        if not f.is_cached("BoxScorePlayerTrackV3", {"game_id": g}):
            continue
        sets = result_sets("BoxScorePlayerTrackV3", f.fetch("BoxScorePlayerTrackV3", {"game_id": g}))
        for ds, key, name in (("PlayerStats", "personId", "player_id"), ("TeamStats", "teamId", "team_id")):
            d = pd.DataFrame(sets[ds]["data"], columns=sets[ds]["headers"])
            if ds == "PlayerStats":
                d = d.assign(_blank=d["minutes"].fillna("").astype(str).str.strip().eq("")) \
                    .sort_values("_blank").drop_duplicates("personId")
            d = d[[key] + list(cols[ds])].rename(columns={key: name, **cols[ds]})
            d.insert(0, "game_id", g)
            out[ds].append(d)
    return {ds: (pd.concat(v, ignore_index=True).astype({k: "int64" for k in ("player_id", "team_id") if k in v[0]})
                 if v else None) for ds, v in out.items()}


def minutes_from_v3(game_ids: list[str]) -> pd.DataFrame:
    """Player minutes (decimal) from cached BoxScorePlayerTrackV3 ("MM:SS"), cache only."""
    f = Fetcher(client=None)
    rows = []
    for g in game_ids:
        if not f.is_cached("BoxScorePlayerTrackV3", {"game_id": g}):
            continue
        ds = result_sets("BoxScorePlayerTrackV3", f.fetch("BoxScorePlayerTrackV3", {"game_id": g}))["PlayerStats"]
        d = pd.DataFrame(ds["data"], columns=ds["headers"]).drop_duplicates("personId")
        mm = d["minutes"].fillna("").astype(str).str.extract(r"^(\d+):(\d+)")
        rows.append(pd.DataFrame({"game_id": g, "player_id": d.personId.astype("int64"),
                                  "min_v3": (mm[0].astype(float) + mm[1].astype(float) / 60).round(2)}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["game_id", "player_id", "min_v3"])


def team_reb_pct_from_v3(game_ids: list[str]) -> pd.DataFrame:
    """Team oreb/dreb/reb pct from cached BoxScoreAdvancedV3 (cache only)."""
    f = Fetcher(client=None)
    rows = []
    for g in game_ids:
        if not f.is_cached("BoxScoreAdvancedV3", {"game_id": g}):
            continue
        ds = result_sets("BoxScoreAdvancedV3", f.fetch("BoxScoreAdvancedV3", {"game_id": g}))["TeamStats"]
        d = pd.DataFrame(ds["data"], columns=ds["headers"])
        rows.append(pd.DataFrame({"game_id": g, "team_id": d.teamId.astype("int64"),
                                  "oreb_pct_v3": d.offensiveReboundPercentage, "dreb_pct_v3": d.defensiveReboundPercentage,
                                  "reb_pct_v3": d.reboundPercentage}))
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(
        columns=["game_id", "team_id", "oreb_pct_v3", "dreb_pct_v3", "reb_pct_v3"])


# ------------------------------------------------------------------------------------------------ teams
def build_team_games(games: pd.DataFrame, player_games: pd.DataFrame, team_log: pd.DataFrame) -> pd.DataFrame:
    t = load("TeamStatisticsExtended.csv")
    t = t[t.gid.isin(games.game_id)]
    cmap = column_map("team")
    out = t[["gid", "season", "teamId", "opponentTeamId", "home", "win", "numMinutes"] + list(cmap)].rename(columns=cmap)
    out = out.rename(columns={"gid": "game_id", "teamId": "team_id", "opponentTeamId": "opponent_team_id",
                              "numMinutes": "min"})
    out["is_home"] = out.pop("home").astype(bool)
    out["win"] = out["win"].astype(bool)
    # team turnovers: from 2024-25 Kaggle's `turnovers` leaves out team turnovers
    out["tov"] = np.where(out.season >= TOV_PLUS_TEAM_FROM, t.turnovers + t.turnoversTeam.fillna(0), t.turnovers)
    # gaps: team minutes from nba.com's game log; 2021-22 fast-break / paint / second-chance points from the opponent's
    # "opp_" columns (the same numbers); 2013-14..2016-17 team rebound % from nba.com BoxScoreAdvancedV3
    lt = team_log.assign(game_id=team_log.GAME_ID, team_id=team_log.TEAM_ID.astype("int64")) \
        .set_index(["game_id", "team_id"])["MIN"].astype(float)
    key = pd.MultiIndex.from_frame(out[["game_id", "team_id"]])
    out["min"] = out["min"].fillna(pd.Series(lt.reindex(key).to_numpy(), index=out.index))
    mirror = out[["game_id", "team_id"] + [f"opp_{c}" for c in MIRRORED]].rename(columns={"team_id": "opponent_team_id"})
    m = out[["game_id", "opponent_team_id"]].merge(mirror, on=["game_id", "opponent_team_id"], how="left")
    for c in MIRRORED:
        out[c] = out[c].fillna(pd.Series(m[f"opp_{c}"].to_numpy(), index=out.index))
    need = out[["oreb_pct", "dreb_pct", "reb_pct"]].isna().any(axis=1)
    if need.any():
        v3 = team_reb_pct_from_v3(sorted(out.loc[need, "game_id"].unique()))
        m = out[["game_id", "team_id"]].merge(v3, on=["game_id", "team_id"], how="left")
        for c in ("oreb_pct", "dreb_pct", "reb_pct"):
            out[c] = out[c].fillna(pd.Series(m[f"{c}_v3"].to_numpy(), index=out.index))
    # nba.com itself has 0.0 for these in ~15 % of 2013-14..2016-17 team-games (with rebounds > 0) and so does the
    # opponent's mirror value: unrecoverable (nba.com's rebound % come from play-by-play), so left empty
    for c, n in (("oreb_pct", "oreb"), ("dreb_pct", "dreb"), ("reb_pct", "reb")):
        out.loc[(out[c] == 0) & (out[n] > 0), c] = np.nan
    out["opp_oreb_pct"] = out.opp_oreb_pct.fillna((1 - out.dreb_pct).round(3))
    opp = out[["game_id", "team_id", "pts"]].rename(columns={"team_id": "opponent_team_id", "pts": "opp_pts"})
    out = out.merge(opp, on=["game_id", "opponent_team_id"])
    out["plus_minus"] = out.pts - out.opp_pts

    # starter / bench splits from player rows
    pl = player_games[(player_games.status == "played") & player_games.starter.notna()].astype({"starter": bool})
    agg = pl.groupby(["game_id", "team_id", "starter"])[COUNTS[:-2] + ["tov", "pf", "min"]].sum().reset_index()
    agg["fg_pct"] = (agg.fgm / agg.fga.where(agg.fga > 0)).round(3)
    agg["fg3_pct"] = (agg.fg3m / agg.fg3a.where(agg.fg3a > 0)).round(3)
    agg["ft_pct"] = (agg.ftm / agg.fta.where(agg.fta > 0)).round(3)
    wide = []
    for flag, prefix in ((True, "starters_"), (False, "bench_")):
        a = agg[agg.starter == flag].drop(columns="starter")
        wide.append(a.rename(columns={c: prefix + c for c in a.columns if c not in ("game_id", "team_id")}))
    out = out.merge(wide[0], on=["game_id", "team_id"], how="left").merge(wide[1], on=["game_id", "team_id"], how="left")
    out = out.merge(games[["game_id", "game_date"]], on="game_id")
    front = ["game_id", "season", "game_date", "team_id", "opponent_team_id", "is_home", "win", "pts", "opp_pts",
             "plus_minus", "min"]
    return out[front + [c for c in out.columns if c not in front]].sort_values(["game_date", "game_id", "team_id"]) \
        .reset_index(drop=True)


def build_players() -> pd.DataFrame:
    p = pd.read_csv(raw_dir() + "Players.csv", low_memory=False)
    return pd.DataFrame({
        "player_id": p.personId.astype("int64"), "first_name": p.firstName, "last_name": p.lastName,
        "birth_date": pd.to_datetime(p.birthDate, errors="coerce").dt.date, "country": p.country,
        "height_in": p.heightInches, "weight_lb": p.bodyWeightLbs,
        "guard": p.guard.fillna(0).astype(bool), "forward": p.forward.fillna(0).astype(bool),
        "center": p.center.fillna(0).astype(bool),
        "draft_year": p.draftYear, "draft_round": p.draftRound, "draft_number": p.draftNumber,
    })


def main():
    os.makedirs(OUT, exist_ok=True)
    team_log = pd.read_parquet("data/interim/league_game_log_team.parquet")
    games = build_games(team_log)
    player_games = build_player_games(games, pd.read_parquet("data/interim/league_game_log_player.parquet"))
    team_games = build_team_games(games, player_games, team_log)
    trk = tracking_from_v3(games.game_id.tolist())
    if trk["PlayerStats"] is not None:
        player_games = player_games.merge(trk["PlayerStats"], on=["game_id", "player_id"], how="left")
        tcols = [c for c in trk["PlayerStats"].columns if c not in ("game_id", "player_id")]
        player_games.loc[player_games.status != "played", tcols] = np.nan
        team_games = team_games.merge(trk["TeamStats"], on=["game_id", "team_id"], how="left")
    players = build_players()
    tables = {"games": games, "team_games": team_games, "player_games": player_games, "players": players}
    con = duckdb.connect(DB)
    for name, df in tables.items():
        path = f"{OUT}/{name}.parquet"
        df.to_parquet(path, index=False)
        con.execute(f"CREATE OR REPLACE VIEW {name} AS SELECT * FROM read_parquet('{path}')")
        print(f"{path}: {len(df)} rows, {df.shape[1]} columns")
    con.close()


if __name__ == "__main__":
    main()
