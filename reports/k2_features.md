# Phase K2: features

Built by `python -m src.features.build` (settings: `configs/features.yaml`). One row per game in `data/processed/game_features.parquet`, one row per listed player per game in `data/processed/player_features.parquet`. Every column is described in `configs/features_manifest.csv`.

## 1. Tables

| table | rows | columns | features | targets |
|---|---|---|---|---|
| game_features | 15983 | 1268 | 1258 | home_win, home_pts, away_pts, margin, total |
| player_features | 411803 | 570 | 557 | min, pts, reb, ast, fg3m (labels: status, absence_reason) |

## 2. Features per group

| group | game | player | game mean null rate | player mean null rate |
|---|---|---|---|---|
| availability | 12 | 12 | 0.0 | 0.0 |
| bio | 0 | 7 |  | 0.0 |
| context | 3 | 1 | 0.0 | 0.0 |
| elo | 5 | 2 | 0.0 | 0.0 |
| matchup | 0 | 25 |  | 0.016 |
| player_last_season | 0 | 97 |  | 0.223 |
| player_window | 0 | 388 |  | 0.015 |
| schedule | 14 | 7 | 0.0 | 0.0 |
| team_last_season | 244 | 0 | 0.077 |  |
| team_window | 976 | 16 | 0.001 | 0.001 |
| window_meta | 4 | 2 | 0.0 | 0.0 |

## 3. Null rates by season

Share of missing values, averaged over each group's columns.

| model: group | 2013-14 | 2014-15 | 2015-16 | 2016-17 | 2017-18 | 2018-19 | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 | 2026-27 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| game: team_last_season | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| game: team_window | 0.012 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| player: bio | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.001 | 0.001 |
| player: matchup | 0.21 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| player: player_last_season | 1.0 | 0.154 | 0.138 | 0.168 | 0.19 | 0.157 | 0.171 | 0.166 | 0.167 | 0.147 | 0.148 | 0.161 | 0.15 | 0.132 |
| player: player_window | 0.039 | 0.014 | 0.011 | 0.011 | 0.016 | 0.013 | 0.015 | 0.013 | 0.015 | 0.012 | 0.013 | 0.013 | 0.011 | 0.028 |
| player: team_window | 0.012 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |

Groups not shown have no missing values. Why values are missing:

- 2013-14 has no previous season, so `*_last` is empty and windows are empty until a team or player has played.
- Rookies have no `*_last`; a player's first game of a season has empty windows unless he played last season.
- Rates are empty when the window has no attempts (e.g. 3-point % for a player with no 3-point attempts).
- Player rows include players who did not play (coach's decision, out): their targets are empty except minutes = 0 for coach's decisions.

## 4. Highest null rates

| model | column | group | null_rate |
|---|---|---|---|
| player | pct_ast_3pm_last | player_last_season | 0.3108 |
| player | pct_uast_3pm_last | player_last_season | 0.3108 |
| player | fg3_pct_last | player_last_season | 0.2583 |
| player | ft_pct_last | player_last_season | 0.2285 |
| player | ast_to_last | player_last_season | 0.2257 |
| player | def_rim_fg_pct_last | player_last_season | 0.2237 |
| player | pct_ast_2pm_last | player_last_season | 0.2234 |
| player | pct_uast_2pm_last | player_last_season | 0.2234 |
| player | contested_fg_pct_last | player_last_season | 0.2226 |
| player | pct_uast_fgm_last | player_last_season | 0.2221 |
| player | pct_ast_fgm_last | player_last_season | 0.2221 |
| player | pct_pts_3pt_last | player_last_season | 0.2216 |
| player | pct_pts_off_tov_last | player_last_season | 0.2216 |
| player | pct_pts_ft_last | player_last_season | 0.2216 |
| player | pct_pts_2pt_last | player_last_season | 0.2216 |
