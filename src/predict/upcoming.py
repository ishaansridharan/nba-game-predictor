"""Phase K5: feature rows for upcoming games.

The clean tables hold completed games only. For each upcoming game this adds the pre-game information the features
use (teams, date, tip-off, venue, who is out) as rows without outcomes, then builds the features of those games with
src.features.build.build(focus=...): the same code path the leakage tests check for hidden games.

Upcoming games: nba.com ScheduleLeagueV2 for the current season (refreshed by src.ingest.update), games not started,
regular season (game id 002...), not at a neutral site (neutral-site games are excluded from training too).
Who is out: configs/predict.yaml (injury report + the player's latest listing).
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd

from src.ingest.http import Fetcher

ACTIVE_LISTINGS = {"played", "coach_decision"}


def schedule_games(season: str, start: date, days: int, fetcher: Fetcher | None = None) -> tuple[pd.DataFrame, list]:
    """(upcoming games in the clean `games` layout, skipped games with the reason)."""
    f = fetcher or Fetcher()
    data = f.fetch("ScheduleLeagueV2", {"league_id": "00", "season": season})
    rows, skipped = [], []
    end = start + timedelta(days=days)
    for day in data["leagueSchedule"]["gameDates"]:
        for g in day["games"]:
            when = pd.Timestamp(g["gameDateTimeEst"].rstrip("Z"))
            if not (start <= when.date() < end):
                continue
            why = ("not regular season" if not g["gameId"].startswith("002") else
                   "neutral site" if g.get("isNeutral") else
                   "already started or finished" if g["gameStatus"] != 1 else
                   "postponed" if g.get("postponedStatus") not in (None, "", "N") else None)
            if why:
                skipped.append({"game_id": g["gameId"], "date": str(when.date()), "reason": why,
                                "matchup": f"{g['awayTeam']['teamTricode']}@{g['homeTeam']['teamTricode']}"})
                continue
            rows.append({"game_id": g["gameId"], "season": season, "game_date": when.date(),
                         "game_datetime_et": when, "home_team_id": int(g["homeTeam"]["teamId"]),
                         "away_team_id": int(g["awayTeam"]["teamId"]), "home_pts": np.nan, "away_pts": np.nan,
                         "nba_cup": "Cup" in (g.get("gameLabel") or ""), "arena_city": g["arenaCity"],
                         "home_win": np.nan, "bubble": False,
                         "home_tricode": g["homeTeam"]["teamTricode"], "away_tricode": g["awayTeam"]["teamTricode"]})
    return pd.DataFrame(rows), skipped


def team_rows(games: pd.DataFrame) -> pd.DataFrame:
    h = pd.DataFrame({"game_id": games.game_id, "season": games.season, "game_date": games.game_date,
                      "team_id": games.home_team_id, "opponent_team_id": games.away_team_id, "is_home": True})
    a = h.assign(team_id=games.away_team_id.to_numpy(), opponent_team_id=games.home_team_id.to_numpy(), is_home=False)
    return pd.concat([h, a], ignore_index=True)


def pool(player_games: pd.DataFrame, team_id: int, season: str, before: date) -> pd.DataFrame:
    """Players who played for the team this season before `before` and have not played for another team since."""
    pg = player_games[(player_games.season == season) & (player_games.game_date < before)]
    played = pg[pg.status == "played"]
    last = played.sort_values(["game_date", "game_id"]).groupby("player_id").tail(1)
    ids = last[last.team_id == team_id].player_id
    return pg[pg.player_id.isin(ids)].drop_duplicates("player_id", keep="last")[["player_id", "first_name",
                                                                                "last_name"]]


def availability(player_games: pd.DataFrame, upcoming: pd.DataFrame, injuries: pd.DataFrame, cfg: dict,
                 source: str) -> pd.DataFrame:
    """One row per (upcoming game, pool player): status active/out, the reason, and any injury-report status."""
    out_st = set(cfg["injuries"]["out_statuses"].get(source, []))
    unc_st = set(cfg["injuries"]["uncertain_statuses"].get(source, []))
    inj = injuries.dropna(subset=["player_id"])
    if source == "nbacom":     # the report names the game date
        rep = {(int(p), d): st for p, d, st in zip(inj.player_id, inj.game_date, inj.status)}
        lookup = lambda pid, d: rep.get((pid, d))          # noqa: E731
    else:                      # Sportradar: current injuries, no game
        rep = {int(p): st for p, st in zip(inj.player_id, inj.status)}
        lookup = lambda pid, d: rep.get(pid)               # noqa: E731
    rows = []
    for t in team_rows(upcoming).itertuples(index=False):
        p = pool(player_games, t.team_id, t.season, t.game_date)
        recent_ids = (player_games[(player_games.team_id == t.team_id) & (player_games.season == t.season) &
                                   (player_games.game_date < t.game_date)]
                      .drop_duplicates("game_id").sort_values("game_date").game_id.tail(cfg["recent_games"]))
        listed = player_games[player_games.game_id.isin(recent_ids) & (player_games.team_id == t.team_id)]
        latest = listed.sort_values("game_date").drop_duplicates("player_id", keep="last").set_index("player_id")
        for r in p.itertuples(index=False):
            report = lookup(int(r.player_id), t.game_date)
            if report in out_st:                       # the injury report decides first
                status, reason = "out", f"injury report: {report}"
            elif report is not None:                   # on the report but not out (day to day, questionable, ...)
                status, reason = "active", f"injury report: {report}"
            elif r.player_id not in latest.index:
                status, reason = "out", "not listed in recent games"
            elif (latest.at[r.player_id, "status"] == "out"
                  and latest.at[r.player_id, "absence_reason"] in cfg["keep_out_reasons"]):
                status, reason = "out", f"latest listing: {latest.at[r.player_id, 'absence_reason']}"
            else:
                status, reason = "active", ""
            rows.append({"game_id": t.game_id, "season": t.season, "game_date": t.game_date, "team_id": t.team_id,
                         "opponent_team_id": t.opponent_team_id, "is_home": t.is_home, "player_id": r.player_id,
                         "first_name": r.first_name, "last_name": r.last_name, "status": status,
                         "absence_reason": reason, "injury_status": report,
                         "uncertain": bool(report in unc_st)})
    return pd.DataFrame(rows)


def with_upcoming(tables: dict, games: pd.DataFrame, players: pd.DataFrame) -> dict:
    """Clean tables plus the upcoming games' pre-game rows (no outcomes)."""
    g = pd.concat([tables["games"], games[tables["games"].columns]], ignore_index=True)
    tg = pd.concat([tables["team_games"], team_rows(games)], ignore_index=True)
    keep = [c for c in players.columns if c in tables["player_games"].columns]
    pl = pd.concat([tables["player_games"], players[keep]], ignore_index=True)
    return {**tables, "games": g, "team_games": tg, "player_games": pl}
