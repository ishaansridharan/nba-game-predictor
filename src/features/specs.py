"""How each clean-table stat is rolled (step 3.1: rates from rolled totals, never averaged percentages).

  ("count",)              per-game mean over the window
  ("ratio", num, den)     sum(num) / sum(den) over the window; num and den are linear combinations of count columns.
                          Used where the formula reproduces the single-game value (checked in tests/test_features.py).
  ("wmean", weight)       sum(rate * weight) / sum(weight): nba.com rates whose exact formula we can't rebuild from the
                          box score (ratings, rebound %, usage shares, ...). Weighted by the rate's natural base
                          (possessions, minutes, points, made shots), which equals rolling its totals.
"""
from __future__ import annotations

C = ("count",)


def R(num, den):
    return ("ratio", num if isinstance(num, dict) else {num: 1.0}, den if isinstance(den, dict) else {den: 1.0})


def W(weight):
    return ("wmean", weight if isinstance(weight, dict) else {weight: 1.0})


TS_DEN = {"fga": 1.0, "fta": 0.44}
TWO_PM = {"fgm": 1.0, "fg3m": -1.0}

SHOOTING = {
    "fg_pct": R("fgm", "fga"), "fg3_pct": R("fg3m", "fg3a"), "ft_pct": R("ftm", "fta"),
    "efg_pct": R({"fgm": 1.0, "fg3m": 0.5}, "fga"), "ts_pct": R({"pts": 0.5}, TS_DEN),
    "pct_fga_2pt": R({"fga": 1.0, "fg3a": -1.0}, "fga"), "pct_fga_3pt": R("fg3a", "fga"),
    "pct_pts_2pt": R({"fgm": 2.0, "fg3m": -2.0}, "pts"), "pct_pts_3pt": R({"fg3m": 3.0}, "pts"),
    "pct_pts_ft": R("ftm", "pts"), "pct_pts_fb": R("pts_fb", "pts"), "pct_pts_paint": R("pts_paint", "pts"),
    "pct_pts_off_tov": R("pts_off_tov", "pts"), "pct_pts_2pt_mr": W("pts"),
    "pct_ast_2pm": W(TWO_PM), "pct_uast_2pm": W(TWO_PM), "pct_ast_3pm": W("fg3m"), "pct_uast_3pm": W("fg3m"),
    "ast_to": R("ast", "tov"),
    "contested_fg_pct": R("contested_fgm", "contested_fga"),
    "uncontested_fg_pct": R("uncontested_fgm", "uncontested_fga"),
    "def_rim_fg_pct": R("def_rim_fgm", "def_rim_fga"),
    "off_rating": W("poss"), "def_rating": W("poss"), "net_rating": W("poss"), "ast_ratio": W("poss"),
    "oreb_pct": W("poss"), "dreb_pct": W("poss"), "reb_pct": W("poss"), "pie": W("poss"), "pace": W("min"),
}
COMMON_COUNTS = ["pts", "ast", "reb", "oreb", "dreb", "fgm", "fga", "fg3m", "fg3a", "ftm", "fta", "stl", "blk", "blka",
                 "tov", "pf", "pfd", "poss", "min", "plus_minus", "pts_off_tov", "pts_2nd_chance", "pts_fb", "pts_paint",
                 "opp_pts_off_tov", "opp_pts_2nd_chance", "opp_pts_fb", "opp_pts_paint", "dist_miles", "oreb_chances",
                 "dreb_chances", "reb_chances", "touches", "secondary_ast", "ft_ast", "passes_made", "contested_fgm",
                 "contested_fga", "uncontested_fgm", "uncontested_fga", "def_rim_fgm", "def_rim_fga"]
SPLIT_COUNTS = ["pts", "fgm", "fga", "fg3m", "fg3a", "ftm", "fta", "oreb", "dreb", "reb", "ast", "stl", "blk", "tov",
                "pf", "min"]

TEAM = {c: C for c in COMMON_COUNTS + ["win", "opp_pts"]}
TEAM.update(SHOOTING)
TEAM.update({
    "fta_rate": R("fta", "fga"), "ast_pct": R("ast", "fgm"), "pct_ast_fgm": R("ast", "fgm"),
    "pct_uast_fgm": R({"fgm": 1.0, "ast": -1.0}, "fgm"),
    "tm_tov_pct": W("poss"), "opp_efg_pct": W("poss"), "opp_fta_rate": W("poss"), "opp_tov_pct": W("poss"),
    "opp_oreb_pct": W("poss"),
})
for side in ("starters_", "bench_"):
    TEAM.update({side + c: C for c in SPLIT_COUNTS})
    TEAM.update({side + "fg_pct": R(side + "fgm", side + "fga"), side + "fg3_pct": R(side + "fg3m", side + "fg3a"),
                 side + "ft_pct": R(side + "ftm", side + "fta")})

PLAYER = {c: C for c in COMMON_COUNTS + ["started"]}
PLAYER.update(SHOOTING)
PLAYER.update({
    "ast_pct": W("poss"), "tov_ratio": W("poss"), "usg_pct": W("poss"), "avg_speed": W("min"),
    "pct_ast_fgm": W("fgm"), "pct_uast_fgm": W("fgm"),
    **{f"pct_{c}": W("poss") for c in ("fgm", "fga", "fg3m", "fg3a", "ftm", "fta", "oreb", "dreb", "reb", "ast", "tov",
                                       "stl", "blk", "blka", "pf", "pfd", "pts")},
})

# clean-table columns that are not rolled: keys, labels, and same-game context
NOT_ROLLED = {"game_id", "season", "game_date", "team_id", "opponent_team_id", "is_home", "player_id", "first_name",
              "last_name", "starter", "starter_source", "starting_position", "status", "absence_reason", "comment",
              "comment_source"}
