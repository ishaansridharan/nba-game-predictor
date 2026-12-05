"""Positions, availability (step 3.5) and matchup (step 3.4) features.

Positions: G/F/C weights per player from Players.csv flags (approved 2026-12-06). Two flags: half each. No flag
(24 players): a third each.

Availability: for a team's game, a player is *out* if he played for the team earlier this season, has not played for
another team since (strictly before the game date), and is not active in this game: listed as out, or not in the
box score at all (inactive). "Coach's decision" and unknown statuses count as active. This uses only the pre-game
active/inactive list of the game itself, never who played or for how long. Weight = the player's minutes EWM
(half-life 8 games, across seasons) after his last game before this one.

Matchup: per (game, defending team), what the opposing players scored etc., split by position weight; rolled like
any team stat in src/features/build.py.
"""
from __future__ import annotations

import pandas as pd

POS = ["G", "F", "C"]


def position_weights(players: pd.DataFrame, player_games: pd.DataFrame) -> pd.DataFrame:
    """G/F/C weights per player from the Players.csv flags; no flag: a third each.

    (Not the player's most common starting position: that would use starts after the game being described.)
    """
    flags = players.set_index("player_id")[["guard", "forward", "center"]].astype(float)
    flags.columns = POS
    w = flags.reindex(pd.Index(player_games.player_id.unique())).fillna(0.0)
    w[w.sum(axis=1) == 0] = 1.0
    w = w.div(w.sum(axis=1), axis=0)
    return w.add_prefix("pos_").rename_axis("player_id").reset_index()


def minutes_state(player_games: pd.DataFrame, halflife: float) -> pd.DataFrame:
    """After each played game: the player's minutes EWM (across seasons) and the team he played for."""
    p = player_games[player_games.status == "played"][["player_id", "team_id", "game_date", "min"]].copy()
    p["_d"] = pd.to_datetime(p.game_date)
    p = p.sort_values(["player_id", "_d"])
    p["min_ewm"] = p.groupby("player_id")["min"].transform(lambda s: s.ewm(halflife=halflife).mean())
    return p[["player_id", "team_id", "_d", "min_ewm"]].rename(columns={"team_id": "last_team_id"})


def out_players(team_games: pd.DataFrame, player_games: pd.DataFrame, state: pd.DataFrame) -> pd.DataFrame:
    """(game_id, team_id, player_id, min_ewm) for every player out of a team's game.

    team_games: game_id, team_id, season, game_date (pre-game info only).
    player_games: rows of listed players with status; only `status == "out"` vs anything else is used for the
    game itself, and only `played` rows of earlier games.
    """
    played = player_games[player_games.status == "played"]
    first = (played.assign(_d=pd.to_datetime(played.game_date))
             .groupby(["team_id", "season", "player_id"])._d.min().rename("first_d").reset_index())
    tg = team_games[["game_id", "team_id", "season", "game_date"]].assign(_d=lambda d: pd.to_datetime(d.game_date))
    pool = tg.merge(first, on=["team_id", "season"])
    pool = pool[pool.first_d < pool._d].drop(columns="first_d")
    # last team before the game (strictly earlier date) and minutes state
    pool = pd.merge_asof(pool.sort_values("_d"), state.sort_values("_d"), on="_d", by="player_id",
                         allow_exact_matches=False)
    pool = pool[pool.last_team_id == pool.team_id]
    active = player_games.loc[player_games.status != "out", ["game_id", "player_id"]].assign(_active=True)
    pool = pool.merge(active, on=["game_id", "player_id"], how="left")
    return pool[pool._active.isna()][["game_id", "team_id", "player_id", "min_ewm"]].reset_index(drop=True)


def availability_features(team_games: pd.DataFrame, outs: pd.DataFrame, pos_w: pd.DataFrame) -> pd.DataFrame:
    o = outs.merge(pos_w, on="player_id", how="left")
    for p in POS:
        o[f"min_lost_{p}"] = o.min_ewm * o[f"pos_{p}"]
    agg = o.groupby(["game_id", "team_id"]).agg(
        n_out=("player_id", "size"), min_lost=("min_ewm", "sum"), max_min_out=("min_ewm", "max"),
        **{f"min_lost_{p}": (f"min_lost_{p}", "sum") for p in POS}).reset_index()
    out = team_games[["game_id", "team_id"]].merge(agg, on=["game_id", "team_id"], how="left")
    cols = [c for c in out.columns if c not in ("game_id", "team_id")]
    out[cols] = out[cols].fillna(0.0).astype("float32")
    return out


def allowed_by_position(player_games: pd.DataFrame, pos_w: pd.DataFrame, stats: list[str]) -> pd.DataFrame:
    """Per (game_id, defending team): opposing players' stats split by position. Played rows only."""
    keys = ["game_id", "season", "game_date", "opponent_team_id"]
    p = player_games.loc[player_games.status == "played", keys + ["player_id"] + stats] \
        .merge(pos_w, on="player_id", how="left")
    cols = {}
    for s in stats:
        for pos in POS:
            cols[f"allowed_{s}_{pos}"] = p[s].astype(float) * p[f"pos_{pos}"]
    a = pd.concat([p[keys], pd.DataFrame(cols, index=p.index)], axis=1)
    return a.groupby(keys, as_index=False).sum().rename(columns={"opponent_team_id": "team_id"})
