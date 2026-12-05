# Phase K1: clean tables

Built by `python -m src.clean.kaggle_tables` from the pinned Kaggle dataset (configs/kaggle_source.yaml). Parquet in `data/clean/`, views in `data/nba.duckdb`.

## 1. Tables

| table | rows | columns |
|---|---|---|
| games | 15983 | 12 |
| team_games | 31966 | 128 |
| player_games | 411803 | 112 |
| players | 6820 | 13 |

| season | games | team rows | player rows | played | NBA Cup games | bubble games |
|---|---|---|---|---|---|---|
| 2013-14 | 1230 | 2460 | 31378 | 25618 | 0 | 0 |
| 2014-15 | 1230 | 2460 | 31412 | 25981 | 0 | 0 |
| 2015-16 | 1230 | 2460 | 31423 | 26078 | 0 | 0 |
| 2016-17 | 1230 | 2460 | 31564 | 26139 | 0 | 0 |
| 2017-18 | 1230 | 2460 | 30980 | 26107 | 0 | 0 |
| 2018-19 | 1230 | 2460 | 30808 | 26101 | 0 | 0 |
| 2019-20 | 1059 | 2118 | 26538 | 22393 | 0 | 88 |
| 2020-21 | 1080 | 2160 | 28859 | 23054 | 0 | 0 |
| 2021-22 | 1230 | 2460 | 31321 | 26039 | 0 | 0 |
| 2022-23 | 1230 | 2460 | 31542 | 25894 | 0 | 0 |
| 2023-24 | 1230 | 2460 | 32385 | 26401 | 66 | 0 |
| 2024-25 | 1225 | 2450 | 32529 | 26188 | 0 | 0 |
| 2025-26 | 1225 | 2450 | 32177 | 26549 | 64 | 0 |
| 2026-27 | 324 | 648 | 8887 | 7158 | 60 | 0 |

Neutral-site games (11) are excluded. 2019-20 and 2020-21 are short seasons (suspension, 72 games).

## 2. Against our LeagueGameLog (all games)

Team rows compared: 31966. Player rows (played) compared: 339700; only in the log: 0; only in ours: 0.

| stat | team_mismatches | player_mismatches |
|---|---|---|
| pts | 0 | 6 |
| fgm | 0 | 2 |
| fga | 1 | 11 |
| fg3m | 0 | 0 |
| fg3a | 4 | 7 |
| ftm | 0 | 4 |
| fta | 0 | 5 |
| oreb | 0 | 11 |
| dreb | 3 | 13 |
| reb | 13 | 22 |
| ast | 1 | 15 |
| stl | 2 | 18 |
| blk | 1 | 9 |
| tov | 10 | 18 |
| pf | 0 | 2 |
| plus_minus | 0 | 4338 |

## 3. Every column against nba.com V3 box scores

Games compared: {'2013-14..2015-16': 2646, '2016-17..2026-27': 110}. Share of rows that agree (to 3 decimals; ratios and percentages on either scale). Columns below 0.99 in either era:

| entity | column | 2013-14..2015-16 | 2016-17..2026-27 |
|---|---|---|---|
| player | plus_minus | 0.9886 | 0.9867 |
| team | pts_2nd_chance | 1.0 | 0.9867 |
| team | tov | 0.5551 | 0.469 |

All 141 compared columns: median agreement {'2013-14..2015-16': 1.0, '2016-17..2026-27': 1.0}.

Full table: `reports/k1_column_agreement.csv`.

## 4. Availability

| season | coach_decision | dnp_unknown | out | played |
|---|---|---|---|---|
| 2013-14 | 4334 | 0 | 1426 | 25618 |
| 2014-15 | 4287 | 0 | 1144 | 25981 |
| 2015-16 | 4214 | 1 | 1130 | 26078 |
| 2016-17 | 4527 | 0 | 898 | 26139 |
| 2017-18 | 4107 | 0 | 766 | 26107 |
| 2018-19 | 4102 | 0 | 605 | 26101 |
| 2019-20 | 3452 | 1 | 692 | 22393 |
| 2020-21 | 4646 | 0 | 1159 | 23054 |
| 2021-22 | 4657 | 0 | 625 | 26039 |
| 2022-23 | 5118 | 0 | 530 | 25894 |
| 2023-24 | 5160 | 1 | 823 | 26401 |
| 2024-25 | 4862 | 0 | 1479 | 26188 |
| 2025-26 | 4295 | 0 | 1333 | 26549 |
| 2026-27 | 1364 | 0 | 365 | 7158 |

Reasons for `out`:

| season | g_league | health_protocols | inactive | injury_illness | injury_management | not_with_team | other | personal | rest | suspension | trade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2013-14 | 0 | 0 | 0 | 1294 | 2 | 11 | 2 | 45 | 25 | 33 | 14 |
| 2014-15 | 0 | 0 | 0 | 1012 | 4 | 6 | 1 | 34 | 38 | 40 | 9 |
| 2015-16 | 3 | 0 | 0 | 1013 | 2 | 2 | 0 | 20 | 65 | 25 | 0 |
| 2016-17 | 1 | 0 | 0 | 737 | 6 | 8 | 2 | 51 | 68 | 22 | 3 |
| 2017-18 | 0 | 0 | 0 | 682 | 0 | 0 | 0 | 24 | 31 | 28 | 1 |
| 2018-19 | 0 | 0 | 0 | 536 | 0 | 0 | 0 | 28 | 17 | 19 | 5 |
| 2019-20 | 0 | 0 | 0 | 616 | 0 | 20 | 0 | 11 | 7 | 38 | 0 |
| 2020-21 | 0 | 66 | 0 | 973 | 0 | 43 | 0 | 16 | 39 | 16 | 6 |
| 2021-22 | 0 | 23 | 0 | 552 | 8 | 14 | 0 | 5 | 13 | 10 | 0 |
| 2022-23 | 0 | 1 | 0 | 470 | 6 | 8 | 0 | 4 | 4 | 36 | 1 |
| 2023-24 | 0 | 0 | 0 | 736 | 5 | 19 | 0 | 6 | 9 | 46 | 2 |
| 2024-25 | 0 | 0 | 155 | 1167 | 15 | 48 | 0 | 12 | 42 | 35 | 5 |
| 2025-26 | 0 | 0 | 130 | 1094 | 4 | 29 | 0 | 11 | 29 | 36 | 0 |
| 2026-27 | 86 | 0 | 0 | 272 | 0 | 2 | 0 | 1 | 2 | 2 | 0 |

Where starters and comments come from (rows):

| season | starter from | comment from |
|---|---|---|
| 2013-14 | {'nba.com': 31378} | {'kaggle': 5760} |
| 2014-15 | {'nba.com': 31412} | {'kaggle': 5431} |
| 2015-16 | {'nba.com': 31423} | {'kaggle': 5344} |
| 2016-17 | {'nba.com': 31564} | {'kaggle': 5425} |
| 2017-18 | {'kaggle': 30980} | {'kaggle': 4873} |
| 2018-19 | {'kaggle': 30733, 'nba.com': 75} | {'kaggle': 4695, 'nba.com': 12} |
| 2019-20 | {'kaggle': 26538} | {'kaggle': 4144} |
| 2020-21 | {'kaggle': 28859} | {'kaggle': 5805} |
| 2021-22 | {'nba.com': 31321} | {'nba.com': 5279, 'kaggle': 3} |
| 2022-23 | {'kaggle': 31542} | {'kaggle': 5648} |
| 2023-24 | {'kaggle': 32385} | {'kaggle': 5983} |
| 2024-25 | {'kaggle': 32529} | {'kaggle': 6186} |
| 2025-26 | {'kaggle': 32177} | {'kaggle': 5498} |
| 2026-27 | {'kaggle': 8887} | {'kaggle': 1726, 'nba.com': 8} |

## 5. Coverage of values filled from nba.com

| season | starter known | player reb% set | player tracking set | team tracking set | dnp_unknown rows |
|---|---|---|---|---|---|
| 2013-14 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2014-15 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2015-16 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| 2016-17 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2017-18 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2018-19 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2019-20 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| 2020-21 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2021-22 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2022-23 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2023-24 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| 2024-25 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2025-26 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
| 2026-27 | 1.0 | 1.0 | 1.0 | 1.0 | 0.0 |
