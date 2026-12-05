"""Phase K0: profile the Kaggle dataset against what we already have.

    python -m src.checks.kaggle_profile

Compares the pinned eoinamoore dataset with
  - our LeagueGameLog tables (every game and every player row, 2013-14 to 2026-27),
  - the nba_api V3 box scores already cached for 2,648 games (every column, matched by value),
  - the stat registry (which kept stats the dataset covers, and which it lacks).
Writes reports/k0_dataset_profile.md and configs/kaggle_column_map.csv (Kaggle column -> V3 column -> canonical name).
Read-only: makes no network calls.
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np
import pandas as pd

from src.checks.boxscore_sample import md
from src.clean.availability import classify
from src.ingest.collect import BOX_SCORES
from src.ingest.http import Fetcher, result_sets

REF = "eoinamoore/historical-nba-data-and-player-box-scores"
VERSION = 566
K = f"data/raw/kaggle/{REF}/v{VERSION}/"
FIRST, LAST = 13, 26  # season start years 2013 .. 2026
NON_STATS = {"gameId", "gid", "season", "personId", "teamId", "opponentTeamId", "playerteamId", "opponentteamId",
             "coachId", "seriesGameNumber", "seed", "home", "win", "gameDateTimeEst", "gameDate"}


def season_of(gid: pd.Series) -> pd.Series:
    y = gid.str[3:5].astype(int)
    return (2000 + y).astype(str) + "-" + (y + 1).map(lambda v: f"{v % 100:02d}")


def load(name: str) -> pd.DataFrame:
    """Regular-season rows (game id prefix 002) of seasons 2013-14..2026-27; game id padded to 10 digits."""
    parts = []
    for ch in pd.read_csv(K + name, chunksize=200_000, low_memory=False):
        gid = ch["gameId"].astype("int64").astype(str).str.zfill(10)
        keep = (gid.str[2] == "2") & gid.str[3:5].astype(int).between(FIRST, LAST)
        ch = ch[keep.values].copy()
        ch.insert(0, "gid", gid[keep])
        parts.append(ch)
    df = pd.concat(parts, ignore_index=True)
    df.insert(1, "season", season_of(df["gid"]))
    return df


def v3_tables(game_ids: list[str]) -> dict[str, pd.DataFrame]:
    """All cached V3 box scores for these games, one wide table per entity (player, team)."""
    f = Fetcher(client=None)
    frames = {"PlayerStats": [], "TeamStats": []}
    for g in game_ids:
        per = {"PlayerStats": None, "TeamStats": None}
        for ep in BOX_SCORES:
            for name, ds in result_sets(ep, f.fetch(ep, {"game_id": g})).items():
                if name not in per:
                    continue
                d = pd.DataFrame(ds["data"], columns=ds["headers"])
                key = ["gameId", "personId"] if name == "PlayerStats" else ["gameId", "teamId"]
                if name == "PlayerStats" and d.personId.duplicated().any():
                    # 2013-14..2015-16: some V3 endpoints repeat a player as a "ghost" row (ASCII name, blank
                    # minutes, all zeros). Keep the row with minutes.
                    d = d.assign(_blank=d["minutes"].fillna("").astype(str).str.strip().eq("")) \
                        .sort_values("_blank").drop_duplicates("personId").drop(columns="_blank")
                d = d.rename(columns={c: f"{ep}.{c}" for c in d.columns if c not in key})
                per[name] = d if per[name] is None else per[name].merge(d, on=key, how="outer")
        for name in frames:
            frames[name].append(per[name])
    return {n: pd.concat(v, ignore_index=True) for n, v in frames.items()}


def cached_complete_games() -> list[str]:
    f = Fetcher(client=None)
    ids = [os.path.basename(p) for p in glob.glob("data/raw/BoxScoreTraditionalV3/*.json")]
    games = []
    for p in glob.glob("data/raw/BoxScoreTraditionalV3/*.json"):
        g = json.load(open(p))["params"]["game_id"]
        if all(f.is_cached(ep, {"game_id": g}) for ep in BOX_SCORES):
            games.append(g)
    return sorted(set(games)) if ids else []


def match_columns(kag: pd.DataFrame, v3: pd.DataFrame, key: list[str]) -> pd.DataFrame:
    """For each numeric Kaggle column, the V3 column whose values agree most often (rows matched on key)."""
    m = kag.merge(v3, left_on=key[0], right_on=key[1], how="inner", suffixes=("", "__v3"))
    kcols = [c for c in kag.columns if c not in NON_STATS and pd.api.types.is_numeric_dtype(kag[c])]
    vcols = [c for c in v3.columns if "." in c and pd.api.types.is_numeric_dtype(v3[c])]
    V = m[vcols].to_numpy(dtype=float)
    out = []
    for c in kcols:
        x = m[c].to_numpy(dtype=float)[:, None]
        both = ~np.isnan(x) & ~np.isnan(V)
        # agree to 3 decimals, or as ratio vs. percentage (x100) for columns stored on different scales
        eq = (np.abs(x - V) <= 0.0015 + 1e-6 * np.abs(V)) | (np.abs(100 * x - V) <= 0.15) | (np.abs(x - 100 * V) <= 0.15)
        rate = np.where(both.sum(0) > 0, (eq & both).sum(0) / np.maximum(both.sum(0), 1), 0)
        nonzero = (both & (np.abs(V) > 0)).sum(0)
        same_name = np.array([v.split(".", 1)[1].lower() == c.lower() for v in vcols])
        # ties (e.g. V3 offensiveRating often equals estimatedOffensiveRating): prefer the same name, then non-zero
        score = rate + 1e-4 * same_name + 1e-9 * nonzero
        j = int(np.argmax(score))
        out.append(dict(kaggle_column=c, v3_column=vcols[j] if rate[j] > 0 else "", match_rate=round(float(rate[j]), 4),
                        rows_compared=int(both[:, j].sum()), kaggle_null_share=round(float(np.isnan(x).mean()), 4)))
    return pd.DataFrame(out)


def main():
    os.makedirs("reports", exist_ok=True)
    L = [f"# Phase K0: Kaggle dataset profile\n",
         f"Dataset `{REF}`, version {VERSION} (pinned; manifest in `{K}manifest.json`). "
         "Only regular-season games (game id prefix 002), seasons 2013-14 to 2026-27.\n"]
    manifest = json.load(open(K + "manifest.json"))
    L.append(f"Licence: {manifest['license']}. Dataset last updated: {manifest['dataset_last_updated']}.\n")

    games = load("Games.csv")
    ts, tse = load("TeamStatistics.csv"), load("TeamStatisticsExtended.csv")
    ps, pse = load("PlayerStatistics.csv"), load("PlayerStatisticsExtended.csv")
    log_t = pd.read_parquet("data/interim/league_game_log_team.parquet")
    log_p = pd.read_parquet("data/interim/league_game_log_player.parquet")

    # ---------------------------------------------------------------- 1. game coverage per season
    cov = pd.DataFrame({
        "our game log": log_t.groupby("season").GAME_ID.nunique(),
        "Games.csv": games.groupby("season").gid.nunique(),
        "TeamStatistics": ts.groupby("season").gid.nunique(),
        "TeamStatisticsExtended": tse.groupby("season").gid.nunique(),
        "PlayerStatistics": ps.groupby("season").gid.nunique(),
        "PlayerStatisticsExtended": pse.groupby("season").gid.nunique(),
    }).fillna(0).astype(int)
    cov.loc["total"] = cov.sum()
    L += ["## 1. Games per season\n", md(cov.reset_index(names="season")), ""]
    ours = set(log_t.GAME_ID)
    for name, df in [("Games.csv", games), ("TeamStatistics", ts), ("TeamStatisticsExtended", tse),
                     ("PlayerStatistics", ps), ("PlayerStatisticsExtended", pse)]:
        theirs = set(df.gid)
        L.append(f"- {name}: missing {len(ours - theirs)} of our games"
                 + (f" ({', '.join(sorted(ours - theirs)[:15])})" if ours - theirs else "")
                 + f"; {len(theirs - ours)} games we don't have" + (f" ({', '.join(sorted(theirs - ours)[:15])})" if theirs - ours else ""))
    gt = games.gameType.value_counts().to_dict()
    L.append(f"- `gameType` among regular-season ids: {gt}. NBA Cup group games are labelled as the Cup but are "
             "regular-season games: filter on the game id, not `gameType`.")
    dup_p = pse.duplicated(["gid", "personId"]).sum(), ps.duplicated(["gid", "personId"]).sum()
    dup_t = ts.duplicated(["gid", "teamId"]).sum(), tse.duplicated(["gid", "teamId"]).sum()
    L.append(f"- duplicate rows: player (Extended, basic) {dup_p}; team (basic, Extended) {dup_t}\n")

    # ---------------------------------------------------------------- 2. values vs our game log
    L.append("## 2. Values against our LeagueGameLog (every game)\n")
    pairs_t = {"teamScore": "PTS", "fieldGoalsMade": "FGM", "fieldGoalsAttempted": "FGA", "threePointersMade": "FG3M",
               "threePointersAttempted": "FG3A", "freeThrowsMade": "FTM", "freeThrowsAttempted": "FTA",
               "reboundsOffensive": "OREB", "reboundsDefensive": "DREB", "reboundsTotal": "REB", "assists": "AST",
               "steals": "STL", "blocks": "BLK", "turnovers": "TOV", "foulsPersonal": "PF", "plusMinusPoints": "PLUS_MINUS"}
    mt = ts.merge(log_t, left_on=["gid", "teamId"], right_on=["GAME_ID", "TEAM_ID"], how="inner")
    rows = [dict(stat=k, log=v, rows=len(mt), mismatches=int((mt[k].astype(float) != mt[v].astype(float)).sum()))
            for k, v in pairs_t.items()]
    L += [f"Team rows matched: {len(mt)} of {len(log_t)} in our log.\n", md(pd.DataFrame(rows)), ""]
    bad = mt[mt.teamScore != mt.PTS]
    if len(bad):
        L.append("Team score mismatches:\n\n" + md(bad[["gid", "season_x", "teamName", "teamScore", "PTS"]].head(20)) + "\n")

    pairs_p = {"points": "PTS", "reboundsTotal": "REB", "assists": "AST", "fieldGoalsAttempted": "FGA",
               "threePointersMade": "FG3M", "freeThrowsAttempted": "FTA", "turnovers": "TOV", "steals": "STL",
               "blocks": "BLK", "plusMinusPoints": "PLUS_MINUS"}
    mp = ps.merge(log_p, left_on=["gid", "personId"], right_on=["GAME_ID", "PLAYER_ID"], how="outer", indicator=True)
    played = ps[ps.numMinutes.fillna(0) > 0]
    only_log = mp[mp._merge == "right_only"]
    only_kag = mp[(mp._merge == "left_only") & (mp.numMinutes.fillna(0) > 0)]
    both = mp[mp._merge == "both"]
    rows = [dict(stat=k, log=v, rows=len(both),
                 mismatches=int((both[k].astype(float).fillna(-999) != both[v].astype(float).fillna(-999)).sum()))
            for k, v in pairs_p.items()]
    mins = (both.numMinutes.astype(float) - both.MIN.astype(float)).abs()
    rows.append(dict(stat="numMinutes", log="MIN", rows=len(both), mismatches=int((mins > 1).sum())))
    L += [f"Player rows: Kaggle has {len(ps)} (of which {len(played)} with minutes; the rest are DNP/inactive rows "
          f"with a comment), our log has {len(log_p)}. Matched {len(both)}; in our log only: {len(only_log)}; "
          f"in Kaggle only with minutes: {len(only_kag)}.\n",
          md(pd.DataFrame(rows)), "",
          "`numMinutes` is decimal minutes; the log's `MIN` is rounded, so a gap over 1 minute counts as a mismatch.\n"]
    if len(only_log):
        L.append("Sample of rows only in our log:\n\n" + md(only_log[["GAME_ID", "season_y", "PLAYER_NAME", "MIN", "PTS"]]
                                                          .head(10).rename(columns={"season_y": "season"})) + "\n")

    # ---------------------------------------------------------------- 3. every column vs cached V3 box scores
    gids = cached_complete_games()
    L.append(f"## 3. Every column against the nba_api V3 box scores ({len(gids)} cached games)\n")
    cache = {n: f"data/interim/k0_v3_{n}.parquet" for n in ("PlayerStats", "TeamStats")}
    if all(os.path.exists(c) for c in cache.values()):
        v3 = {n: pd.read_parquet(c) for n, c in cache.items()}
    else:
        v3 = v3_tables(gids)
        for n, c in cache.items():
            v3[n].to_parquet(c, index=False)
    v3p, v3t = v3["PlayerStats"], v3["TeamStats"]
    for c in ("gameId",):
        v3p[c] = v3p[c].astype(str)
        v3t[c] = v3t[c].astype(str)
    sub_pse = pse[pse.gid.isin(gids)].copy()
    sub_tse = tse[tse.gid.isin(gids)].copy()
    sub_pse["k"] = sub_pse.gid + "_" + sub_pse.personId.astype(str)
    v3p["k"] = v3p.gameId + "_" + v3p.personId.astype(str)
    sub_tse["k"] = sub_tse.gid + "_" + sub_tse.teamId.astype(str)
    v3t["k"] = v3t.gameId + "_" + v3t.teamId.astype(str)
    mp_ = match_columns(sub_pse.drop(columns=["gid"]), v3p.drop(columns=["gameId", "personId", "teamId"], errors="ignore"), ["k", "k"])
    mt_ = match_columns(sub_tse.drop(columns=["gid"]), v3t.drop(columns=["gameId", "teamId"], errors="ignore"), ["k", "k"])
    mp_.insert(0, "entity", "player")
    mt_.insert(0, "entity", "team")
    cmap = pd.concat([mp_, mt_], ignore_index=True)
    cmap = cmap[cmap.kaggle_column != "k"]
    cmap["v3_endpoint"] = cmap.v3_column.str.split(".").str[0]
    cmap["v3_raw_column"] = cmap.v3_column.str.split(".").str[1]

    reg = pd.read_csv("configs/stat_catalog.csv")
    reg_ent = reg.assign(entity=reg.entity.map({"player": "player", "team": "team"}))
    look = reg_ent[reg_ent.dataset.isin(["PlayerStats", "TeamStats"])].drop_duplicates(["endpoint", "raw_column", "entity"])
    cmap = cmap.merge(look[["endpoint", "raw_column", "entity", "canonical_name", "keep"]],
                      left_on=["v3_endpoint", "v3_raw_column", "entity"], right_on=["endpoint", "raw_column", "entity"],
                      how="left").drop(columns=["endpoint", "raw_column", "v3_column"])
    cmap["status"] = np.select([cmap.match_rate >= 0.995, cmap.match_rate >= 0.95], ["exact", "close"], "no match")
    os.makedirs("configs", exist_ok=True)
    cmap.to_csv("configs/kaggle_column_map.csv", index=False)
    sc = cmap.groupby(["entity", "status"]).size().unstack(fill_value=0)
    L += [f"Player rows compared: {len(sub_pse)}; team rows: {len(sub_tse)}. Each Kaggle column is paired with the V3 "
          "column whose values agree most often (to 3 decimals; ratios and percentages compared on both scales). "
          "Full table: `configs/kaggle_column_map.csv`.\n", md(sc.reset_index()), ""]
    weak = cmap[cmap.status != "exact"].sort_values(["entity", "match_rate"])
    if len(weak):
        L.append("Columns that are not an exact match:\n\n" + md(weak[["entity", "kaggle_column", "v3_endpoint",
                                                                       "v3_raw_column", "match_rate", "rows_compared",
                                                                       "kaggle_null_share"]]) + "\n")

    # ---------------------------------------------------------------- 4. registry coverage
    kept = reg[(reg.keep == "y") & (reg.role == "stat") & (reg.group.astype(str) == "1")]
    covered = set(zip(cmap[cmap.status == "exact"].canonical_name, cmap[cmap.status == "exact"].entity))
    kept = kept.assign(in_kaggle=[(c, e) in covered for c, e in zip(kept.canonical_name, kept.entity)])
    by_ep = kept.groupby("endpoint").agg(kept_stats=("canonical_name", "size"), in_kaggle=("in_kaggle", "sum"))
    by_ep["missing"] = by_ep.kept_stats - by_ep.in_kaggle
    by_ep.loc["total"] = by_ep.sum()
    L += ["## 4. Coverage of the stats we decided to keep (registry, group 1 box scores)\n",
          md(by_ep.reset_index()), ""]
    miss = kept[~kept.in_kaggle].groupby(["endpoint", "entity"]).canonical_name.apply(lambda s: ", ".join(sorted(s)))
    L += ["Kept stats the dataset does not have (exact match):\n", md(miss.reset_index()), ""]
    g3 = reg[(reg.keep == "y") & (reg.group.astype(str) == "3")]
    L.append(f"Group 3 (season-to-date snapshot endpoints, {g3.canonical_name.nunique()} kept stats such as tracking "
             "and defence) has no equivalent in the dataset: per-game box scores only.\n")
    extra = cmap[cmap.status == "no match"]
    L.append(f"Kaggle columns with no V3 counterpart: {', '.join(sorted(set(extra.kaggle_column)))}\n")

    # ---------------------------------------------------------------- 5. missing values by season
    L.append("## 5. Missing values by season (players with minutes)\n")
    pl = pse[pse.numMinutes.fillna(0) > 0]
    statc = [c for c in pse.columns if c not in NON_STATS and pd.api.types.is_numeric_dtype(pse[c])]
    nul = pl.groupby("season")[statc].apply(lambda d: d.isna().mean())
    worst = nul.max().sort_values(ascending=False)
    summ = pd.DataFrame({"rows with minutes": pl.groupby("season").size(),
                         "mean null share": nul.mean(axis=1).round(4),
                         "columns with any null": (nul > 0).sum(axis=1)})
    L += [md(summ.reset_index()), "",
          "Columns with the highest null share in any season: " +
          ", ".join(f"{c} {v:.1%}" for c, v in worst.head(12).items()) + "\n"]
    tnul = tse.groupby("season")[[c for c in tse.columns if c not in NON_STATS and pd.api.types.is_numeric_dtype(tse[c])]]\
        .apply(lambda d: d.isna().mean()).max().sort_values(ascending=False)
    L.append("Team Extended, highest null share in any season: " +
             ", ".join(f"{c} {v:.1%}" for c, v in tnul.head(10).items()) + "\n")

    # ---------------------------------------------------------------- 6. availability comments
    L.append("## 6. `comment` field (injury history)\n")
    com = ps[ps.numMinutes.fillna(0) == 0].comment.fillna("")
    cls = com.map(classify)
    st = cls.str[0].value_counts()
    L.append(f"Rows without minutes: {len(com)}. Classified: {st.to_dict()}.\n")
    per = ps[ps.numMinutes.fillna(0) == 0].assign(status=cls.str[0].values).groupby("season").status.value_counts()\
        .unstack(fill_value=0)
    L += [md(per.reset_index()), ""]
    unc = com[cls.str[0] == "unclassified"].value_counts()
    L.append(f"Unclassified comments ({unc.size} distinct, {unc.sum()} rows), most common:\n")
    L += [md(unc.head(40).rename_axis("comment").reset_index(name="rows")), ""]
    blank = (com == "").sum()
    L.append(f"Rows with no minutes and a blank comment: {blank}.\n")

    # ---------------------------------------------------------------- 7. other checks
    L.append("## 7. Other checks\n")
    neutral = pd.read_csv("reports/excluded_neutral_site_games.csv", dtype=str)
    gsub = games.set_index("gid")
    nn = gsub.reindex(neutral.GAME_ID)[["gameType", "gameSubtype", "arenaCity", "hometeamName", "awayteamName"]]
    L += ["Our 11 neutral-site games, as the dataset describes them:\n", md(nn.reset_index(names="gid")), ""]
    sub = games.gameSubtype.fillna("").value_counts().to_dict()
    L.append(f"- `gameSubtype` values: {sub}")
    d_k = games.set_index("gid").gameDateTimeEst.str[:10]
    d_l = log_t.drop_duplicates("GAME_ID").set_index("GAME_ID").GAME_DATE
    j = pd.concat([d_k, d_l], axis=1, join="inner")
    L.append(f"- game date (Eastern) vs our log's GAME_DATE: {int((j.iloc[:, 0] != j.iloc[:, 1]).sum())} differences "
             f"in {len(j)} games")
    players = pd.read_csv(K + "Players.csv", low_memory=False)
    ids = set(ps[ps.numMinutes.fillna(0) > 0].personId)
    pp = players[players.personId.isin(ids)]
    pos = (pp[["guard", "forward", "center"]].fillna(0).sum(axis=1) > 0)
    L.append(f"- Players.csv: {len(pp)} of {len(ids)} players who played since 2013-14 are listed; position flags set "
             f"for {int(pos.sum())}, height for {int(pp.heightInches.notna().sum())}. Flags are current, not per season.")
    sw = ts[["gid", "teamId", "win", "seasonWins", "seasonLosses"]].copy()
    sw = sw.merge(log_t[["GAME_ID", "TEAM_ID", "GAME_DATE", "WL"]], left_on=["gid", "teamId"],
                  right_on=["GAME_ID", "TEAM_ID"]).sort_values("GAME_DATE")
    first = sw.groupby(["teamId", sw.gid.str[3:5]]).head(1)
    gp = (first.seasonWins + first.seasonLosses)
    L.append(f"- `seasonWins + seasonLosses` on each team's first game of a season: {gp.value_counts().to_dict()} "
             "(1 means the record already includes that game's result). These, with `win`, scores and "
             "`plusMinusPoints`, describe the game's outcome: targets only, never features.")
    sched = pd.read_csv(K + "LeagueSchedule26_27.csv")
    L.append(f"- LeagueSchedule26_27.csv: {len(sched)} games; {int((sched.gameDateTimeEst.str[:10] > '2026-12-03').sum())} "
             "after the last completed date (2026-12-03).\n")

    # ---------------------------------------------------------------- 8. data quality by season
    L.append("## 8. Data quality by season (dataset only, all games)\n")
    pl = pse[pse.numMinutes.fillna(0) > 0]
    g = pl.groupby("season")
    q = pd.DataFrame({
        "player rows": g.size(),
        "whole-number minutes": g.numMinutes.apply(lambda s: (s % 1 == 0).mean()).round(3),
        "reb% = 0 but had rebounds": g.apply(lambda d: ((d.reboundPercentage == 0) & (d.reboundsTotal > 0)).mean()).round(3),
        "dreb% = 0 but had dreb": g.apply(lambda d: ((d.defensiveReboundPercentage == 0) & (d.reboundsDefensive > 0)).mean()).round(3),
        "%pts FT = 1 with 0 pts": g.apply(lambda d: ((d.percentPointsFreeThrow == 1) & (d.points == 0)).mean()).round(3),
    })
    tm = ts.merge(log_t, left_on=["gid", "teamId"], right_on=["GAME_ID", "TEAM_ID"])
    tg = tm.groupby("season_x")
    q["team tov != log TOV"] = tg.apply(lambda d: (d.turnovers != d.TOV).mean()).round(3)
    q["... fixed by + turnoversTeam"] = tg.apply(
        lambda d: ((d.turnovers != d.TOV) & (d.turnovers + d.turnoversTeam == d.TOV)).sum() / max((d.turnovers != d.TOV).sum(), 1)).round(3)
    L += [md(q.reset_index(names="season")), "",
          "- Minutes are rounded to whole numbers through 2023-24 and decimal from 2024-25.",
          "- Player rebound percentages are 0 for most players with rebounds in 2013-14 to 2016-17: recompute from counts.",
          "- `percentPointsFreeThrow` is 1 for players with 0 points (0/0) in every season: recompute as FTM / PTS.",
          "- From 2024-25, team `turnovers` excludes team turnovers; the official total is `turnovers + turnoversTeam`.",
          "- Kaggle's `estimated*` columns differ from nba.com's (dropped by the registry anyway).",
          f"- The column comparison in section 3 uses the cached games, which are almost all from 2013-14 to 2015-16 "
          f"(by season: {pd.Series([x[3:5] for x in gids]).value_counts().sort_index().to_dict()}).\n"]
    open("reports/k0_dataset_profile.md", "w").write("\n".join(L))
    print("wrote reports/k0_dataset_profile.md and configs/kaggle_column_map.csv")


if __name__ == "__main__":
    main()
