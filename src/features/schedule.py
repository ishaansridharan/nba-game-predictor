"""Rest, back-to-backs, games and travel in the last week, time-zone change (step 3.3).

Per team-game, from the team's own schedule (dates and venues are known before the game):
  rest_days        days since the team's previous game this season, capped (first game of a season = the cap)
  b2b              rest_days == 1
  games_last7      team games in the 7 days before this one
  travel_km        great-circle km from the previous game's venue to this one (0 for the first game of a season)
  travel_km_last7  km travelled for the games in the last 7 days, this trip included
  tz_shift         this venue's UTC offset minus the previous venue's (hours; standard time)
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def schedule_features(games: pd.DataFrame, venues: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """games: game_id, season, game_date, home_team_id, away_team_id, arena_city. Returns one row per (game, team)."""
    v = venues.set_index("city")
    missing = set(games.arena_city) - set(v.index)
    assert not missing, f"venues without coordinates: {missing}"
    tg = pd.concat([games.assign(team_id=games.home_team_id), games.assign(team_id=games.away_team_id)])
    tg = tg[["game_id", "season", "game_date", "team_id", "arena_city"]].copy()
    tg["_d"] = pd.to_datetime(tg.game_date)
    tg = tg.sort_values(["team_id", "_d", "game_id"]).reset_index(drop=True)
    lat, lon, tz = (tg.arena_city.map(v[c]) for c in ("lat", "lon", "utc_offset_std"))
    same = (tg.team_id.eq(tg.team_id.shift())) & (tg.season.eq(tg.season.shift()))
    cap = cfg["rest_cap_days"]
    rest = (tg._d - tg._d.shift()).dt.days.where(same)
    tg["rest_days"] = rest.clip(upper=cap).fillna(cap).astype("float32")
    tg["b2b"] = tg.rest_days.eq(1)
    tg["first_game_of_season"] = ~same
    tg["travel_km"] = np.where(same, haversine_km(lat.shift(), lon.shift(), lat, lon), 0.0).astype("float32")
    tg["tz_shift"] = np.where(same, tz - tz.shift(), 0.0).astype("float32")
    days = cfg["recent_days"]
    g_last, km_last = [], []
    for _, d in tg.groupby(["team_id", "season"], sort=False):
        t = d._d.to_numpy()
        km = d.travel_km.to_numpy(float)
        lo = np.searchsorted(t, t - np.timedelta64(days, "D"), side="left")   # games on or after D - 7 days
        idx = np.arange(len(t))
        g_last.append(pd.Series(idx - lo, index=d.index))                      # games in [D-7, D), this one excluded
        ckm = np.r_[0.0, np.cumsum(km)]
        lo6 = np.searchsorted(t, t - np.timedelta64(days - 1, "D"), side="left")
        km_last.append(pd.Series(ckm[idx + 1] - ckm[lo6], index=d.index))   # trips for games in (D-7, D]
    tg["games_last7"] = pd.concat(g_last).astype("float32")
    tg["travel_km_last7"] = pd.concat(km_last).astype("float32")
    return tg.drop(columns=["_d", "arena_city", "season", "game_date"])
