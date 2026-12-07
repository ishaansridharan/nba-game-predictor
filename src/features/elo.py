"""Team Elo (step 3.3). Settings in configs/features.yaml (approved 2026-12-06).

Games are processed in tip-off order; each game's features are the two ratings *before* it. A team plays at most once
a day, so other games on the same day cannot change them. Bubble games get no home advantage.

Home advantage (home_advantage_mode):
  fixed    home_advantage Elo points for every game (K2-K4).
  rolling  (K5, 2026-12-07) the advantage that makes the Elo-predicted home-win rate over the previous
           home_advantage_window non-bubble games equal the observed one. Only games on earlier dates count, so
           games on the same day share one value. Until the window is full, the fitted value is blended with
           home_advantage in proportion to the games missing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def win_prob(diff: np.ndarray | float) -> np.ndarray | float:
    """Probability that the side with an Elo lead of `diff` (home advantage included) wins."""
    return 1.0 / (1.0 + 10.0 ** (-np.asarray(diff, float) / 400.0))


def mov_multiplier(margin: float, winner_lead: float) -> float:
    return ((abs(margin) + 3.0) ** 0.8) / (7.5 + 0.006 * winner_lead)


def fit_home_advantage(diffs: np.ndarray, home_won: np.ndarray, lo: float = -400.0, hi: float = 600.0,
                       iters: int = 40) -> float:
    """Elo home advantage h with mean(win_prob(diffs + h)) == mean(home_won), by bisection within [lo, hi]
    (the mean is increasing in h; a target outside the reachable range returns the bound)."""
    target = float(np.mean(home_won))
    for _ in range(iters):
        mid = (lo + hi) / 2
        if float(np.mean(win_prob(diffs + mid))) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


class RollingHomeAdvantage:
    def __init__(self, cfg: dict):
        self.prior, self.window = float(cfg["home_advantage"]), int(cfg["home_advantage_window"])
        self.diffs: list[float] = []       # pre-game Elo difference (home - away, no advantage) of past games
        self.won: list[float] = []
        self.pending: list[tuple[float, float]] = []
        self.day = None
        self.fitted = self.prior

    def value(self, day) -> float:
        if day != self.day:                # a new date: add the previous dates' results, refit once
            if self.pending:
                for d, w in self.pending:
                    self.diffs.append(d)
                    self.won.append(w)
                self.diffs, self.won = self.diffs[-self.window:], self.won[-self.window:]
                self.pending = []
                self.fitted = fit_home_advantage(np.array(self.diffs), np.array(self.won))
            self.day = day
        n = len(self.diffs)
        return (n * self.fitted + (self.window - n) * self.prior) / self.window

    def add(self, diff: float, won: bool) -> None:
        self.pending.append((diff, 1.0 if won else 0.0))


def elo_ratings(games: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """One row per game: home_elo, away_elo (pre-game), home_adv used, elo_prob_home.

    games needs game_id, season, game_datetime_et, home/away team ids, home_pts, away_pts, bubble. Games whose
    scores are missing (pre-game rows) get ratings but do not update them.
    """
    g = games.sort_values(["game_datetime_et", "game_id"], kind="stable")
    rating: dict[int, float] = {}
    season_of: dict[int, str] = {}
    rolling = RollingHomeAdvantage(cfg) if cfg.get("home_advantage_mode", "fixed") == "rolling" else None
    rows = []
    for r in g.itertuples(index=False):
        for t in (r.home_team_id, r.away_team_id):
            if t not in rating:
                rating[t], season_of[t] = float(cfg["initial"]), r.season
            elif season_of[t] != r.season:  # first game of a new season: regress toward the mean
                rating[t] = cfg["carryover"] * rating[t] + (1 - cfg["carryover"]) * cfg["mean"]
                season_of[t] = r.season
        h, a = rating[r.home_team_id], rating[r.away_team_id]
        if r.bubble:
            hca = cfg["bubble_home_advantage"]
        elif rolling is not None:
            hca = rolling.value(pd.Timestamp(r.game_datetime_et).date())
        else:
            hca = cfg["home_advantage"]
        p = float(win_prob(h + hca - a))
        rows.append((r.game_id, h, a, hca, p))
        if pd.isna(r.home_pts) or pd.isna(r.away_pts):
            continue
        margin = float(r.home_pts) - float(r.away_pts)
        home_won = margin > 0
        lead = (h + hca - a) if home_won else (a - h - hca)
        shift = cfg["k"] * mov_multiplier(margin, lead) * ((1.0 if home_won else 0.0) - p)
        if rolling is not None and not r.bubble:
            rolling.add(h - a, home_won)
        rating[r.home_team_id], rating[r.away_team_id] = h + shift, a - shift
    out = pd.DataFrame(rows, columns=["game_id", "home_elo", "away_elo", "elo_home_adv", "elo_prob_home"])
    out["elo_diff"] = out.home_elo - out.away_elo
    return out
