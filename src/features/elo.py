"""Team Elo (step 3.3). Settings in configs/features.yaml (approved 2026-12-06).

Games are processed in tip-off order; each game's features are the two ratings *before* it. A team plays at most once
a day, so other games on the same day cannot change them. Bubble games get no home advantage.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def win_prob(diff: np.ndarray | float) -> np.ndarray | float:
    """Probability that the side with an Elo lead of `diff` (home advantage included) wins."""
    return 1.0 / (1.0 + 10.0 ** (-np.asarray(diff, float) / 400.0))


def mov_multiplier(margin: float, winner_lead: float) -> float:
    return ((abs(margin) + 3.0) ** 0.8) / (7.5 + 0.006 * winner_lead)


def elo_ratings(games: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """One row per game: home_elo, away_elo (pre-game), home_adv used, elo_prob_home.

    games needs game_id, season, game_datetime_et, home/away team ids, home_pts, away_pts, bubble. Games whose
    scores are missing (pre-game rows) get ratings but do not update them.
    """
    g = games.sort_values(["game_datetime_et", "game_id"], kind="stable")
    rating: dict[int, float] = {}
    season_of: dict[int, str] = {}
    rows = []
    for r in g.itertuples(index=False):
        for t in (r.home_team_id, r.away_team_id):
            if t not in rating:
                rating[t], season_of[t] = float(cfg["initial"]), r.season
            elif season_of[t] != r.season:  # first game of a new season: regress toward the mean
                rating[t] = cfg["carryover"] * rating[t] + (1 - cfg["carryover"]) * cfg["mean"]
                season_of[t] = r.season
        h, a = rating[r.home_team_id], rating[r.away_team_id]
        hca = cfg["bubble_home_advantage"] if r.bubble else cfg["home_advantage"]
        p = float(win_prob(h + hca - a))
        rows.append((r.game_id, h, a, hca, p))
        if pd.isna(r.home_pts) or pd.isna(r.away_pts):
            continue
        margin = float(r.home_pts) - float(r.away_pts)
        home_won = margin > 0
        lead = (h + hca - a) if home_won else (a - h - hca)
        shift = cfg["k"] * mov_multiplier(margin, lead) * ((1.0 if home_won else 0.0) - p)
        rating[r.home_team_id], rating[r.away_team_id] = h + shift, a - shift
    out = pd.DataFrame(rows, columns=["game_id", "home_elo", "away_elo", "elo_home_adv", "elo_prob_home"])
    out["elo_diff"] = out.home_elo - out.away_elo
    return out
