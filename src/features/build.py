"""Phase K2: feature tables from the clean tables.

    python -m src.features.build

Writes data/processed/game_features.parquet (one row per game), data/processed/player_features.parquet (one row per
player listed in a box score), configs/features_manifest.csv and reports/k2_features.md.

Every feature of a game uses only: games on earlier dates; the game's own schedule (date, teams, venue); and the
game's pre-game active/inactive list (who is out). Outcomes of the game itself (scores, minutes, stats, who played or
sat by coach's decision, who started) are labels or targets, never features. tests/test_leakage.py checks this by
rebuilding features with every later row deleted and the game's own outcomes hidden.

build(tables, focus=None) builds everything, or only the rows of the games in `focus` (same values, much faster:
used by the leakage tests, and later for predicting upcoming games).
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd
import yaml

from src.features import availability as av
from src.features.elo import elo_ratings
from src.features.schedule import schedule_features
from src.features.specs import PLAYER, TEAM
from src.features.windows import pregame_windows

CLEAN = "data/clean"
OUT = "data/processed"
TEAM_CONTEXT = ["pace", "off_rating", "def_rating", "net_rating"]   # team windows repeated on player rows
CONTEXT_WINDOWS = ["ewm8", "std"]
GAME_TARGETS = ["home_win", "margin", "total", "home_pts", "away_pts"]
PLAYER_TARGETS = ["min", "pts", "reb", "ast", "fg3m"]
SCHEDULE = ["rest_days", "b2b", "games_last7", "travel_km", "travel_km_last7", "tz_shift", "first_game_of_season"]
AVAIL = ["n_out", "min_lost", "max_min_out"] + [f"min_lost_{p}" for p in av.POS]


def load_tables() -> dict[str, pd.DataFrame]:
    return {n: pd.read_parquet(f"{CLEAN}/{n}.parquet") for n in ("games", "team_games", "player_games", "players")}


def config() -> dict:
    return yaml.safe_load(open("configs/features.yaml"))


def hide_outcomes(tables: dict, game_ids) -> dict:
    """Copy of the tables with the listed games reduced to pre-game information.

    games: scores removed. team_games: every stat removed. player_games: stats, minutes, starter and comment removed;
    status becomes "out" or "active" (coach's decision and played are not known before the game).
    """
    ids = set(game_ids)
    g, tg, pl = tables["games"].copy(), tables["team_games"].copy(), tables["player_games"].copy()
    gm = g.game_id.isin(ids)
    g[["home_pts", "away_pts", "home_win"]] = g[["home_pts", "away_pts", "home_win"]].astype(float)
    g.loc[gm, ["home_pts", "away_pts", "home_win"]] = np.nan
    tm = tg.game_id.isin(ids)
    stat_cols = [c for c in tg.columns if c not in ("game_id", "season", "game_date", "team_id", "opponent_team_id",
                                                    "is_home")]
    tg[stat_cols] = tg[stat_cols].astype(float)
    tg.loc[tm, stat_cols] = np.nan
    pm = pl.game_id.isin(ids)
    keep = {"game_id", "season", "game_date", "team_id", "opponent_team_id", "is_home", "player_id", "first_name",
            "last_name", "status"}
    hide = [c for c in pl.columns if c not in keep]
    def blank(col: pd.Series) -> pd.Series:
        numeric = pd.api.types.is_numeric_dtype(col) and not pd.api.types.is_bool_dtype(col)
        return (col.astype(float) if numeric else col.astype(object)).mask(pm)
    pl = pd.concat([pl.drop(columns=hide), pd.DataFrame({c: blank(pl[c]) for c in hide})], axis=1)[pl.columns]
    pl.loc[pm, "status"] = np.where(pl.loc[pm, "status"].eq("out"), "out", "active")
    return {**tables, "games": g, "team_games": tg, "player_games": pl}


def build(tables: dict, cfg: dict | None = None, focus=None) -> tuple[pd.DataFrame, pd.DataFrame]:
    cfg = cfg or config()
    windows, k = cfg["windows"], cfg["blend_k"]
    g, tg, pl, players = tables["games"], tables["team_games"], tables["player_games"], tables["players"]
    venues = pd.read_csv(cfg["schedule"]["venues"])

    fg = g if focus is None else g[g.game_id.isin(set(focus))]
    ftg = tg[tg.game_id.isin(set(fg.game_id))]
    fpl = pl[pl.game_id.isin(set(fg.game_id))]
    teams = set(ftg.team_id)
    seasons = set(fg.season)
    keep_seasons = seasons | {f"{int(s[:4]) - 1}-{str(int(s[:4]))[2:]}" for s in seasons}   # plus previous season

    # Elo and schedule: cheap, always over every game
    elo = elo_ratings(g, cfg["elo"])
    sched = schedule_features(g, venues, cfg["schedule"])

    # team windows (rows with stats are the played ones; hidden games have none)
    tplayed = tg[tg.pts.notna() & tg.team_id.isin(teams) & tg.season.isin(keep_seasons)].astype({"win": float})
    team_w = pregame_windows(ftg, tplayed, "team_id", TEAM, windows, k)

    # matchup: what each defending team allowed, by position, rolled
    pos_w = av.position_weights(players, pl)
    stats = cfg["matchup_stats"]
    allowed = av.allowed_by_position(pl[pl.opponent_team_id.isin(teams) & pl.season.isin(keep_seasons)], pos_w, stats)
    aspec = {c: ("count",) for c in allowed.columns if c.startswith("allowed_")}
    match_w = pregame_windows(ftg, allowed, "team_id", aspec, windows, k)

    # availability
    focus_players = set(pl.loc[pl.team_id.isin(teams) & pl.season.isin(seasons), "player_id"])
    state = av.minutes_state(pl[pl.player_id.isin(focus_players)], cfg["availability"]["minutes_halflife"])
    outs = av.out_players(ftg, pl[pl.team_id.isin(teams) & pl.season.isin(seasons)], state)
    avail = av.availability_features(ftg, outs, pos_w)

    team = pd.concat([ftg[["game_id", "team_id"]], team_w,
                      match_w.drop(columns=["gp", "has_last_season"])], axis=1)
    team = team.merge(sched, on=["game_id", "team_id"], how="left").merge(avail, on=["game_id", "team_id"], how="left")

    game = game_table(fg, elo, team, season_start=pd.to_datetime(g.game_date).groupby(g.season).min())
    player = player_table(fpl, pl, players, pos_w, team, elo, fg, cfg)
    return game, player


def game_table(g: pd.DataFrame, elo: pd.DataFrame, team: pd.DataFrame, season_start: pd.Series) -> pd.DataFrame:
    out = g[["game_id", "season", "game_date", "home_team_id", "away_team_id", "nba_cup", "bubble"]].copy()
    first_day = g.season.map(season_start)
    out["day_of_season"] = (pd.to_datetime(g.game_date) - first_day).dt.days.astype("float32")
    out["home_win"] = g.home_win.astype(float)
    out["home_pts"], out["away_pts"] = g.home_pts.astype(float), g.away_pts.astype(float)
    out["margin"], out["total"] = out.home_pts - out.away_pts, out.home_pts + out.away_pts
    out = out.merge(elo, on="game_id", how="left")
    tcols = [c for c in team.columns if c not in ("game_id", "team_id") and not c.startswith("allowed_")]
    for side in ("home", "away"):
        t = team[["game_id", "team_id"] + tcols].rename(columns={c: f"{side}_{c}" for c in tcols})
        out = out.merge(t.rename(columns={"team_id": f"{side}_team_id"}), on=["game_id", f"{side}_team_id"], how="left")
    return out.reset_index(drop=True)


def player_table(fpl, pl, players, pos_w, team, elo, g, cfg) -> pd.DataFrame:
    windows, k = cfg["windows"], cfg["blend_k"]
    ids = set(fpl.player_id)
    seasons = set(fpl.season)
    keep_seasons = seasons | {f"{int(s[:4]) - 1}-{str(int(s[:4]))[2:]}" for s in seasons}
    played = pl[(pl.status == "played") & pl.player_id.isin(ids) & pl.season.isin(keep_seasons)]
    played = played.assign(started=played.starter.astype(float))
    pw = pregame_windows(fpl, played, "player_id", PLAYER, windows, k)

    base = fpl[["game_id", "season", "game_date", "player_id", "team_id", "opponent_team_id", "is_home", "status",
                "absence_reason"]].copy()
    for t in PLAYER_TARGETS:
        base[t] = fpl[t].astype(float)
    base.loc[base.status == "coach_decision", "min"] = 0.0   # sat the whole game: 0 minutes (stats stay null)
    bio = players[["player_id", "birth_date", "height_in", "weight_lb", "draft_year"]].copy()
    base = base.merge(bio, on="player_id", how="left").merge(pos_w, on="player_id", how="left")
    base["age"] = ((pd.to_datetime(base.game_date) - pd.to_datetime(base.birth_date)).dt.days / 365.25).astype("float32")
    base["years_since_draft"] = (base.season.str[:4].astype(int) - pd.to_numeric(base.draft_year, errors="coerce")) \
        .astype("float32")
    base = base.drop(columns=["birth_date", "draft_year"])
    base.index = fpl.index
    out = pd.concat([base, pw], axis=1).reset_index(drop=True)

    # own team and opponent context
    ctx = [f"{s}_{w}" for s in TEAM_CONTEXT for w in CONTEXT_WINDOWS]
    tc = team[["game_id", "team_id"] + ctx + SCHEDULE + AVAIL]
    e = elo.merge(g[["game_id", "home_team_id", "away_team_id"]], on="game_id")
    te = pd.concat([e[["game_id", "home_team_id", "home_elo"]].set_axis(["game_id", "team_id", "elo"], axis=1),
                    e[["game_id", "away_team_id", "away_elo"]].set_axis(["game_id", "team_id", "elo"], axis=1)])
    tc = tc.merge(te, on=["game_id", "team_id"], how="left")
    out = out.merge(tc.add_prefix("team_").rename(columns={"team_game_id": "game_id", "team_team_id": "team_id"}),
                    on=["game_id", "team_id"], how="left")
    oc = tc[["game_id", "team_id"] + ctx + AVAIL + ["elo"]]
    out = out.merge(oc.add_prefix("opp_").rename(columns={"opp_game_id": "game_id", "opp_team_id": "opponent_team_id"}),
                    on=["game_id", "opponent_team_id"], how="left")
    # what the opponent allows to this player's position
    acols = [c for c in team.columns if c.startswith("allowed_")]
    al = team[["game_id", "team_id"] + acols].rename(columns={"team_id": "opponent_team_id"})
    m = out[["game_id", "opponent_team_id"] + [f"pos_{p}" for p in av.POS]].merge(al, on=["game_id", "opponent_team_id"],
                                                                                    how="left")
    for s in cfg["matchup_stats"]:
        for w in list(windows) + ["last"]:
            out[f"opp_allowed_{s}_{w}"] = sum(m[f"pos_{p}"].to_numpy() * m[f"allowed_{s}_{p}_{w}"].to_numpy()
                                              for p in av.POS).astype("float32")
    return out


# ------------------------------------------------------------------------------------------------ manifest
ID_COLS = {"game_id", "season", "game_date", "home_team_id", "away_team_id", "player_id", "team_id", "opponent_team_id"}
LABELS = {"status", "absence_reason"}


def describe(col: str, model: str) -> tuple[str, str, str, str]:
    """(role, group, source, window) for a feature-table column."""
    if col in ID_COLS:
        return "id", "id", "", ""
    if col in LABELS:
        return "label", "label", "player_games", ""
    if (model == "game" and col in GAME_TARGETS) or (model == "player" and col in PLAYER_TARGETS):
        return "target", "target", "games" if model == "game" else "player_games", ""
    win = next((w for w in ("l5", "l10", "std", "ewm8", "last") if col.endswith("_" + w)), "")
    name = col
    for pre in (("home_", "away_") if model == "game" else ("team_", "opp_")):
        if name.startswith(pre) and not (model == "player" and pre == "opp_" and name.startswith("opp_pts_")):
            name = name[len(pre):]
            break
    if name.startswith("allowed_"):
        return "feature", "matchup", "player_games by position", win
    if name in ("home_elo", "away_elo", "elo", "elo_diff", "elo_prob_home", "elo_home_adv"):
        return "feature", "elo", "games (earlier results)", ""
    if name in SCHEDULE:
        return "feature", "schedule", "games (schedule, venues)", ""
    if name in AVAIL:
        return "feature", "availability", "player_games (pre-game out list, earlier minutes)", ""
    if name in ("nba_cup", "bubble", "day_of_season", "is_home"):
        return "feature", "context", "games", ""
    if name in ("height_in", "weight_lb", "age", "years_since_draft") or name.startswith("pos_"):
        return "feature", "bio", "players", ""
    base = name.rsplit("_", 1)[0] if win else name
    team_ctx = model == "player" and col.startswith(("team_", "opp_")) and base in TEAM_CONTEXT
    src = "team_games" if model == "game" or team_ctx else "player_games"
    if name in ("gp", "has_last_season"):
        return "feature", "window_meta", src, ""
    grp = ("team" if src == "team_games" else "player") + ("_last_season" if win == "last" else "_window")
    return "feature", grp, src, win


def manifest(game: pd.DataFrame, player: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for model, df in (("game", game), ("player", player)):
        nulls = df.isna().mean()
        for c in df.columns:
            role, group, src, win = describe(c, model)
            rows.append(dict(model=model, column=c, role=role, group=group, source=src, window=win,
                             null_rate=round(float(nulls[c]), 4)))
    return pd.DataFrame(rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    tables = load_tables()
    game, player = build(tables)
    game.to_parquet(f"{OUT}/game_features.parquet", index=False, compression="zstd")
    player.to_parquet(f"{OUT}/player_features.parquet", index=False, compression="zstd")
    man = manifest(game, player)
    man.to_csv("configs/features_manifest.csv", index=False)
    print(f"game_features: {game.shape}, player_features: {player.shape}")
    print(man[man.role == "feature"].groupby(["model", "group"]).size().to_string())


if __name__ == "__main__":
    main()
