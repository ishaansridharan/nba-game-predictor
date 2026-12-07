"""Phase K5: score past predictions against what happened (the 2026-27 live evaluation).

    python -m src.predict.track            # -> reports/k5_live_tracking.md

Reads every prediction log in reports/predictions/ (written by src.predict.run). For each game it keeps the last
prediction made before tip-off, so a game predicted several times counts once, with what was known closest to the
game. Games: home win (log loss, Brier, accuracy; Elo-only shown for comparison), margin and total (MAE, RMSE).
Players: predictions for players who then played or sat by coach's decision (0 stats) against their box score;
players predicted to play who were then out are counted separately.
"""
from __future__ import annotations

import glob
import os
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from src.models import metrics

REPORTS = "reports/predictions"
OUT = "reports/k5_live_tracking.md"
ET = ZoneInfo("America/New_York")
PLAYER_TARGETS = ["min", "pts", "reb", "ast", "fg3m"]


def latest_before_tip(df: pd.DataFrame, keys: list[str], tip: pd.Series) -> pd.DataFrame:
    made = pd.to_datetime(df.made_at, utc=True)
    tip_utc = pd.to_datetime(tip).dt.tz_localize(ET).dt.tz_convert("UTC")
    ok = df[(made < tip_utc).to_numpy()]
    return ok.sort_values("made_at").drop_duplicates(keys, keep="last")


def load_logs(kind: str) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(REPORTS, f"*_{kind}.csv")))
    if not files:
        return pd.DataFrame()
    return pd.concat([pd.read_csv(f, dtype={"game_id": str}) for f in files], ignore_index=True)


def score_games(pred: pd.DataFrame, games: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    p = latest_before_tip(pred, ["game_id"], pred.game_datetime_et)
    done = p.merge(games[["game_id", "home_pts", "away_pts"]], on="game_id")
    done["home_win_actual"] = (done.home_pts > done.away_pts).astype(float)
    done["margin_actual"] = done.home_pts - done.away_pts
    done["total_actual"] = done.home_pts + done.away_pts
    rows = []
    if len(done):
        for name, col in (("model", "home_win"), ("Elo only", "elo_prob_home")):
            rows.append({"target": "home_win", "method": name, **metrics.binary(done.home_win_actual, done[col])})
        for t in ("margin", "total"):
            rows.append({"target": t, "method": "model", **metrics.regression(done[f"{t}_actual"], done[t])})
    return pd.DataFrame(rows), done


def score_players(pred: pd.DataFrame, pg: pd.DataFrame, tips: pd.Series) -> tuple[pd.DataFrame, int]:
    """tips: game_id -> tip-off (US Eastern)."""
    if pred.empty:
        return pd.DataFrame(), 0
    p = latest_before_tip(pred, ["game_id", "player_id"], pred.game_id.map(tips))
    m = p.merge(pg[["game_id", "player_id", "status"] + PLAYER_TARGETS], on=["game_id", "player_id"],
                suffixes=("", "_actual"))
    out_after = int(m.status.eq("out").sum())
    m = m[m.status.isin(["played", "coach_decision"])]
    rows = [{"target": t, **metrics.regression(m[f"{t}_actual"].fillna(0.0), m[t])} for t in PLAYER_TARGETS] \
        if len(m) else []
    return pd.DataFrame(rows), out_after


def main():
    gpred, ppred = load_logs("games"), load_logs("players")
    if gpred.empty:
        raise SystemExit(f"no prediction logs in {REPORTS}")
    games = pd.read_parquet("data/clean/games.parquet")
    pg = pd.read_parquet("data/clean/player_games.parquet",
                         columns=["game_id", "player_id", "status"] + PLAYER_TARGETS)
    tips = gpred.drop_duplicates("game_id").set_index("game_id").game_datetime_et
    gs, done = score_games(gpred, games)
    ps, out_after = score_players(ppred, pg, tips)
    lines = ["# K5 live tracking: predictions made before tip-off, scored after the games", "",
             f"Prediction runs: {gpred.run_id.nunique()}. Games predicted: {gpred.game_id.nunique()}, "
             f"completed and scored: {len(done)} (latest prediction before tip-off for each).", ""]
    if len(gs):
        lines += ["## Games", "", "| target | method | n | log loss | Brier | accuracy | MAE | RMSE |",
                  "|---|---|---|---|---|---|---|---|"]
        for r in gs.itertuples():
            f = lambda v: "" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.3f}"   # noqa: E731
            lines.append(f"| {r.target} | {r.method} | {r.n} | {f(getattr(r, 'log_loss', None))} | "
                         f"{f(getattr(r, 'brier', None))} | {f(getattr(r, 'accuracy', None))} | "
                         f"{f(getattr(r, 'mae', None))} | {f(getattr(r, 'rmse', None))} |")
    if len(ps):
        lines += ["", "## Players (played or coach's decision)", "", "| stat | n | MAE | RMSE | bias |",
                  "|---|---|---|---|---|"]
        lines += [f"| {r.target} | {r.n} | {r.mae:.2f} | {r.rmse:.2f} | {r.bias:+.2f} |" for r in ps.itertuples()]
        lines += ["", f"Players predicted to play who were then out: {out_after}."]
    open(OUT, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
