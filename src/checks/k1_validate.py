"""Phase K1 check: the clean tables against our nba_api data.

    python -m src.checks.k1_validate

  1. sizes per season
  2. traditional stats against our LeagueGameLog (every game and player)
  3. every registry column against nba.com V3 box scores: 2013-14..2015-16 (cached) and the validation sample
     of 10 games per season from 2016-17 (reports/k1_validation_games.txt)
  4. availability: status and absence reasons by season; where starters and comments come from
Writes reports/k1_clean_tables.md. Cache only: no network calls.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

from src.checks.boxscore_sample import md
from src.checks.kaggle_profile import v3_tables
from src.ingest.collect import BOX_SCORES
from src.ingest.http import Fetcher

C = "data/clean"
EXTRA = {  # clean column -> V3 column, for columns not in the exact-match map
    ("player", "oreb_pct"): "BoxScoreAdvancedV3.offensiveReboundPercentage",
    ("player", "dreb_pct"): "BoxScoreAdvancedV3.defensiveReboundPercentage",
    ("player", "reb_pct"): "BoxScoreAdvancedV3.reboundPercentage",
    ("player", "pct_pts_ft"): "BoxScoreScoringV3.percentagePointsFreeThrow",
    ("player", "plus_minus"): "BoxScoreTraditionalV3.plusMinusPoints",
    ("team", "tov"): "BoxScoreTraditionalV3.turnovers",
    ("team", "plus_minus"): "BoxScoreTraditionalV3.plusMinusPoints",
    ("team", "pct_ast_fgm"): "BoxScoreScoringV3.percentageAssistedFGM",
}


def v3_column_for(entity: str) -> dict[str, str]:
    m = pd.read_csv("configs/kaggle_column_map.csv")
    m = m[(m.entity == entity) & (m.status == "exact") & m.canonical_name.notna()]
    out = dict(zip(m.canonical_name, m.v3_endpoint + "." + m.v3_raw_column))
    out.update({c: v for (e, c), v in EXTRA.items() if e == entity})
    return out


def agree(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return (np.abs(x - y) <= 0.0015 + 1e-6 * np.abs(y)) | (np.abs(100 * x - y) <= 0.15) | (np.abs(x - 100 * y) <= 0.15)


def compare(clean: pd.DataFrame, v3: pd.DataFrame, key: list[str], entity: str) -> pd.DataFrame:
    m = clean.merge(v3, left_on=key, right_on=["gameId", key[1].replace("player_id", "personId").replace("team_id", "teamId")])
    m["era"] = np.where(m.season <= "2015-16", "2013-14..2015-16", "2016-17..2026-27")
    rows = []
    for col, v in v3_column_for(entity).items():
        if col not in m or v not in m:
            continue
        for era, d in m.groupby("era"):
            x, y = d[col].astype(float).to_numpy(), d[v].astype(float).to_numpy()
            ok = ~np.isnan(x) & ~np.isnan(y)
            if ok.sum() == 0:
                continue
            rows.append(dict(entity=entity, column=col, era=era, rows=int(ok.sum()),
                             match=round(float(agree(x[ok], y[ok]).mean()), 4)))
    return pd.DataFrame(rows)


def main():
    t = {n: pd.read_parquet(f"{C}/{n}.parquet") for n in ("games", "team_games", "player_games", "players")}
    g, tg, pl = t["games"], t["team_games"], t["player_games"]
    L = ["# Phase K1: clean tables\n",
         "Built by `python -m src.clean.kaggle_tables` from the pinned Kaggle dataset (configs/kaggle_source.yaml). "
         "Parquet in `data/clean/`, views in `data/nba.duckdb`.\n"]

    # 1 sizes
    L.append("## 1. Tables\n")
    L.append(md(pd.DataFrame([dict(table=n, rows=len(d), columns=d.shape[1]) for n, d in t.items()])) + "\n")
    per = pd.DataFrame({"games": g.groupby("season").size(), "team rows": tg.groupby("season").size(),
                        "player rows": pl.groupby("season").size(),
                        "played": pl[pl.status == "played"].groupby("season").size(),
                        "NBA Cup games": g[g.nba_cup].groupby("season").size(),
                        "bubble games": g[g.bubble].groupby("season").size()}).fillna(0).astype(int)
    L += [md(per.reset_index(names="season")), "",
          "Neutral-site games (11) are excluded. 2019-20 and 2020-21 are short seasons (suspension, 72 games).\n"]

    # 2 vs LeagueGameLog
    L.append("## 2. Against our LeagueGameLog (all games)\n")
    lt = pd.read_parquet("data/interim/league_game_log_team.parquet")
    lp = pd.read_parquet("data/interim/league_game_log_player.parquet")
    lt, lp = lt[lt.GAME_ID.isin(g.game_id)], lp[lp.GAME_ID.isin(g.game_id)]  # neutral-site games are excluded
    pairs = {"pts": "PTS", "fgm": "FGM", "fga": "FGA", "fg3m": "FG3M", "fg3a": "FG3A", "ftm": "FTM", "fta": "FTA",
             "oreb": "OREB", "dreb": "DREB", "reb": "REB", "ast": "AST", "stl": "STL", "blk": "BLK", "tov": "TOV",
             "pf": "PF", "plus_minus": "PLUS_MINUS"}
    mt = tg.merge(lt, left_on=["game_id", "team_id"], right_on=["GAME_ID", "TEAM_ID"])
    mp = pl[pl.status == "played"].merge(lp, left_on=["game_id", "player_id"], right_on=["GAME_ID", "PLAYER_ID"], how="outer",
                                         indicator=True)
    both = mp[mp._merge == "both"]
    rows = []
    for k, v in pairs.items():
        rows.append(dict(stat=k, team_mismatches=int((mt[k].astype(float) != mt[v].astype(float)).sum()),
                         player_mismatches=int((both[k].astype(float) != both[v].astype(float)).sum())))
    L += [f"Team rows compared: {len(mt)}. Player rows (played) compared: {len(both)}; only in the log: "
          f"{int((mp._merge == 'right_only').sum())}; only in ours: {int((mp._merge == 'left_only').sum())}.\n",
          md(pd.DataFrame(rows)), ""]
    lo = mp[mp._merge == "right_only"]
    if len(lo):
        lo2 = lo[["GAME_ID", "PLAYER_ID", "PLAYER_NAME", "MIN", "PTS"]].merge(
            pl[["game_id", "player_id", "status", "comment"]], left_on=["GAME_ID", "PLAYER_ID"],
            right_on=["game_id", "player_id"], how="left")
        L.append("Players in the log but not marked as played here (they have 0 minutes and no stats in the log too, "
                 "or are listed with another status):\n\n" + md(lo2[["GAME_ID", "PLAYER_NAME", "MIN", "PTS", "status", "comment"]].head(15)) + "\n")

    # 3 vs V3
    L.append("## 3. Every column against nba.com V3 box scores\n")
    f = Fetcher(client=None)
    sample = open("reports/k1_validation_games.txt").read().split()
    sample = [x for x in sample if all(f.is_cached(e, {"game_id": x}) for e in BOX_SCORES if e != "BoxScorePlayerTrackV3")]
    v3s = v3_tables_nontracking(sample)
    old = {n: pd.read_parquet(f"data/interim/k0_v3_{n}.parquet") for n in ("PlayerStats", "TeamStats")}
    v3p = pd.concat([old["PlayerStats"], v3s["PlayerStats"]], ignore_index=True)
    v3t = pd.concat([old["TeamStats"], v3s["TeamStats"]], ignore_index=True)
    for d in (v3p, v3t):
        d["gameId"] = d.gameId.astype(str)
    v3p = v3p.drop_duplicates(["gameId", "personId"])
    v3t = v3t.drop_duplicates(["gameId", "teamId"])
    res = pd.concat([compare(pl[pl.status == "played"], v3p, ["game_id", "player_id"], "player"),
                     compare(tg, v3t, ["game_id", "team_id"], "team")], ignore_index=True)
    piv = res.pivot_table(index=["entity", "column"], columns="era", values="match").reset_index()
    n_games = {"2013-14..2015-16": int(old["TeamStats"].gameId.nunique()), "2016-17..2026-27": len(sample)}
    L.append(f"Games compared: {n_games}. Share of rows that agree (to 3 decimals; ratios and percentages on "
             "either scale). Columns below 0.99 in either era:\n")
    low = piv[(piv.drop(columns=["entity", "column"]) < 0.99).any(axis=1)]
    L += [md(low) if len(low) else "(none)", ""]
    L.append(f"All {len(piv)} compared columns: median agreement "
             f"{piv.drop(columns=['entity', 'column']).median().round(4).to_dict()}.\n")
    piv.to_csv("reports/k1_column_agreement.csv", index=False)
    L.append("Full table: `reports/k1_column_agreement.csv`.\n")

    # 4 availability
    L.append("## 4. Availability\n")
    st = pl.groupby("season").status.value_counts().unstack(fill_value=0)
    L += [md(st.reset_index()), ""]
    rs = pl[pl.status == "out"].groupby("season").absence_reason.value_counts().unstack(fill_value=0)
    L += ["Reasons for `out`:\n", md(rs.reset_index()), ""]
    src = pd.DataFrame({"starter from": pl.groupby("season").starter_source.agg(lambda s: s.value_counts().to_dict()),
                        "comment from": pl[pl.comment_source != ""].groupby("season").comment_source.agg(
                            lambda s: s.value_counts().to_dict())})
    L += ["Where starters and comments come from (rows):\n", md(src.reset_index(names="season")), ""]

    # 5 coverage of values filled from nba.com
    L.append("## 5. Coverage of values filled from nba.com\n")
    played = pl[pl.status == "played"]
    cov = pd.DataFrame({
        "starter known": pl.groupby("season").starter.apply(lambda s: s.notna().mean()),
        "player reb% set": played.groupby("season").reb_pct.apply(lambda s: s.notna().mean()),
        "player tracking set": played.groupby("season").touches.apply(lambda s: s.notna().mean()),
        "team tracking set": tg.groupby("season").touches.apply(lambda s: s.notna().mean()),
        "dnp_unknown rows": pl[pl.status == "dnp_unknown"].groupby("season").size(),
    }).fillna(0).round(3)
    L += [md(cov.reset_index(names="season")), ""]
    open("reports/k1_clean_tables.md", "w").write("\n".join(L))
    print("wrote reports/k1_clean_tables.md")


def v3_tables_nontracking(ids):
    """v3_tables for the validation sample (tracking is collected separately and may not be cached yet)."""
    import src.checks.kaggle_profile as kp
    saved = kp.BOX_SCORES
    kp.BOX_SCORES = [e for e in BOX_SCORES if e != "BoxScorePlayerTrackV3"]
    try:
        return v3_tables(ids)
    finally:
        kp.BOX_SCORES = saved


if __name__ == "__main__":
    main()
