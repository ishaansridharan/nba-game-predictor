# Phase K0: Kaggle dataset profile

Dataset `eoinamoore/historical-nba-data-and-player-box-scores`, version 566 (pinned; manifest in `data/raw/kaggle/eoinamoore/historical-nba-data-and-player-box-scores/v566/manifest.json`). Only regular-season games (game id prefix 002), seasons 2013-14 to 2026-27.

Licence: CC0: Public Domain. Dataset last updated: 2026-12-04T06:53:06.763Z.

## 1. Games per season

| season | our game log | Games.csv | TeamStatistics | TeamStatisticsExtended | PlayerStatistics | PlayerStatisticsExtended |
|---|---|---|---|---|---|---|
| 2013-14 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2014-15 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2015-16 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2016-17 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2017-18 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2018-19 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2019-20 | 1059 | 1059 | 1059 | 1059 | 1059 | 1059 |
| 2020-21 | 1080 | 1080 | 1080 | 1080 | 1080 | 1080 |
| 2021-22 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2022-23 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2023-24 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2024-25 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2025-26 | 1230 | 1230 | 1230 | 1230 | 1230 | 1230 |
| 2026-27 | 325 | 325 | 325 | 325 | 325 | 325 |
| total | 15994 | 15994 | 15994 | 15994 | 15994 | 15994 |

- Games.csv: missing 0 of our games; 0 games we don't have
- TeamStatistics: missing 0 of our games; 0 games we don't have
- TeamStatisticsExtended: missing 0 of our games; 0 games we don't have
- PlayerStatistics: missing 0 of our games; 0 games we don't have
- PlayerStatisticsExtended: missing 0 of our games; 0 games we don't have
- `gameType` among regular-season ids: {'Regular Season': 15928, 'NBA Emirates Cup': 66}. NBA Cup group games are labelled as the Cup but are regular-season games: filter on the game id, not `gameType`.
- duplicate rows: player (Extended, basic) (np.int64(0), np.int64(0)); team (basic, Extended) (np.int64(0), np.int64(0))

## 2. Values against our LeagueGameLog (every game)

Team rows matched: 31988 of 31988 in our log.

| stat | log | rows | mismatches |
|---|---|---|---|
| teamScore | PTS | 31988 | 1 |
| fieldGoalsMade | FGM | 31988 | 0 |
| fieldGoalsAttempted | FGA | 31988 | 1 |
| threePointersMade | FG3M | 31988 | 0 |
| threePointersAttempted | FG3A | 31988 | 4 |
| freeThrowsMade | FTM | 31988 | 0 |
| freeThrowsAttempted | FTA | 31988 | 0 |
| reboundsOffensive | OREB | 31988 | 0 |
| reboundsDefensive | DREB | 31988 | 3 |
| reboundsTotal | REB | 31988 | 13 |
| assists | AST | 31988 | 1 |
| steals | STL | 31988 | 2 |
| blocks | BLK | 31988 | 1 |
| turnovers | TOV | 31988 | 2960 |
| foulsPersonal | PF | 31988 | 0 |
| plusMinusPoints | PLUS_MINUS | 31988 | 23 |

Team score mismatches:

| gid | season_x | teamName | teamScore | PTS |
|---|---|---|---|---|
| 0021700732 | 2017-18 | Suns | 103 | 102 |

Player rows: Kaggle has 412104 (of which 337288 with minutes; the rest are DNP/inactive rows with a comment), our log has 339944. Matched 339944; in our log only: 0; in Kaggle only with minutes: 0.

| stat | log | rows | mismatches |
|---|---|---|---|
| points | PTS | 339944 | 6 |
| reboundsTotal | REB | 339944 | 22 |
| assists | AST | 339944 | 15 |
| fieldGoalsAttempted | FGA | 339944 | 11 |
| threePointersMade | FG3M | 339944 | 0 |
| freeThrowsAttempted | FTA | 339944 | 5 |
| turnovers | TOV | 339944 | 18 |
| steals | STL | 339944 | 18 |
| blocks | BLK | 339944 | 9 |
| plusMinusPoints | PLUS_MINUS | 339944 | 4338 |
| numMinutes | MIN | 339944 | 5 |

`numMinutes` is decimal minutes; the log's `MIN` is rounded, so a gap over 1 minute counts as a mismatch.

## 3. Every column against the nba_api V3 box scores (2646 cached games)

Player rows compared: 55628; team rows: 5292. Each Kaggle column is paired with the V3 column whose values agree most often (to 3 decimals; ratios and percentages compared on both scales). Full table: `configs/kaggle_column_map.csv`.

| entity | close | exact | no match |
|---|---|---|---|
| player | 2 | 77 | 11 |
| team | 0 | 65 | 24 |

Columns that are not an exact match:

| entity | kaggle_column | v3_endpoint | v3_raw_column | match_rate | rows_compared | kaggle_null_share |
|---|---|---|---|---|---|---|
| player | estimatedPace | BoxScoreAdvancedV3 | estimatedPace | 0.0101 | 55628 | 0.0 |
| player | estimatedNetRating | BoxScoreAdvancedV3 | estimatedNetRating | 0.0185 | 55628 | 0.0 |
| player | estimatedDefensiveRating | BoxScoreAdvancedV3 | estimatedDefensiveRating | 0.0349 | 55628 | 0.0 |
| player | estimatedOffensiveRating | BoxScoreAdvancedV3 | estimatedOffensiveRating | 0.0391 | 55628 | 0.0 |
| player | estimatedUsagePercentage | BoxScoreScoringV3 | percentageUnassisted3pt | 0.3069 | 55628 | 0.0 |
| player | estimatedTurnoverPercentage | BoxScoreAdvancedV3 | turnoverRatio | 0.6206 | 55628 | 0.0 |
| player | defensiveReboundPercentage | BoxScoreAdvancedV3 | defensiveReboundPercentage | 0.8002 | 55628 | 0.0 |
| player | doubleDouble | BoxScoreAdvancedV3 | offensiveReboundPercentage | 0.8701 | 55624 | 0.0001 |
| player | reboundPercentage | BoxScoreAdvancedV3 | reboundPercentage | 0.8739 | 55628 | 0.0 |
| player | percentPointsFreeThrow | BoxScoreScoringV3 | percentagePointsFreeThrow | 0.8851 | 55628 | 0.0 |
| player | tripleDouble | BoxScoreAdvancedV3 | offensiveReboundPercentage | 0.9332 | 55624 | 0.0001 |
| player | offensiveReboundPercentage | BoxScoreAdvancedV3 | offensiveReboundPercentage | 0.9593 | 55628 | 0.0 |
| player | plusMinusPoints | BoxScoreTraditionalV3 | plusMinusPoints | 0.9887 | 55628 | 0.0 |
| team | numMinutes | BoxScoreAdvancedV3 | assistToTurnover | 0.004 | 5292 | 0.0 |
| team | estimatedNetRating | BoxScoreTraditionalV3 | plusMinusPoints | 0.0117 | 5292 | 0.0 |
| team | estimatedOffensiveRating | BoxScoreAdvancedV3 | offensiveRating | 0.0176 | 5292 | 0.0 |
| team | estimatedDefensiveRating | BoxScoreAdvancedV3 | defensiveRating | 0.0176 | 5292 | 0.0 |
| team | estimatedPace | BoxScoreAdvancedV3 | pace | 0.0227 | 5292 | 0.0 |
| team | benchPoints | BoxScoreTraditionalV3 | foulsPersonal | 0.027 | 5292 | 0.0 |
| team | seasonLosses | BoxScoreAdvancedV3 | usagePercentage | 0.0382 | 5292 | 0.0 |
| team | seasonWins | BoxScorePlayerTrackV3 | secondaryAssists | 0.0384 | 5292 | 0.0 |
| team | opponentScore | BoxScoreAdvancedV3 | defensiveRating | 0.0446 | 5292 | 0.0 |
| team | biggestLead | BoxScoreScoringV3 | percentagePointsFastBreak | 0.0506 | 5292 | 0.0 |
| team | q3Points | BoxScoreTraditionalV3 | assists | 0.0527 | 5292 | 0.0 |
| team | q1Points | BoxScoreTraditionalV3 | assists | 0.0529 | 5292 | 0.0 |
| team | q4Points | BoxScoreTraditionalV3 | assists | 0.0546 | 5292 | 0.0 |
| team | q2Points | BoxScoreTraditionalV3 | assists | 0.0588 | 5292 | 0.0 |
| team | ot2Points | BoxScoreTraditionalV3 | steals | 0.0781 | 64 | 0.9879 |
| team | otAllPoints | BoxScoreTraditionalV3 | steals | 0.0828 | 326 | 0.9384 |
| team | biggestScoringRun | BoxScoreTraditionalV3 | steals | 0.0898 | 5292 | 0.0 |
| team | leadChanges | BoxScorePlayerTrackV3 | freeThrowAssists | 0.0901 | 5292 | 0.0 |
| team | reboundsTeam | BoxScoreTraditionalV3 | steals | 0.0915 | 5292 | 0.0 |
| team | ot1Points | BoxScoreTraditionalV3 | steals | 0.0982 | 326 | 0.9384 |
| team | timesTied | BoxScoreAdvancedV3 | usagePercentage | 0.11 | 5292 | 0.0 |
| team | turnoversTeam | BoxScoreScoringV3 | percentagePointsFastBreak | 0.3537 | 5292 | 0.0 |
| team | turnovers | BoxScoreTraditionalV3 | turnovers | 0.5546 | 5292 | 0.0 |
| team | timeoutsRemaining | BoxScoreAdvancedV3 | usagePercentage | 0.5777 | 5292 | 0.0 |

## 4. Coverage of the stats we decided to keep (registry, group 1 box scores)

| endpoint | kept_stats | in_kaggle | missing |
|---|---|---|---|
| BoxScoreAdvancedV3 | 30 | 27 | 3 |
| BoxScoreFourFactorsV3 | 6 | 6 | 0 |
| BoxScoreMiscV3 | 20 | 20 | 0 |
| BoxScorePlayerTrackV3 | 35 | 0 | 35 |
| BoxScoreScoringV3 | 30 | 28 | 2 |
| BoxScoreTraditionalV3 | 59 | 36 | 23 |
| BoxScoreUsageV3 | 17 | 17 | 0 |
| total | 197 | 134 | 63 |

Kept stats the dataset does not have (exact match):

| endpoint | entity | canonical_name |
|---|---|---|
| BoxScoreAdvancedV3 | player | dreb_pct, oreb_pct, reb_pct |
| BoxScorePlayerTrackV3 | player | avg_speed, contested_fg_pct, contested_fga, contested_fgm, def_rim_fg_pct, def_rim_fga, def_rim_fgm, dist_miles, dreb_chances, ft_ast, oreb_chances, passes_made, reb_chances, secondary_ast, touches, uncontested_fg_pct, uncontested_fga, uncontested_fgm |
| BoxScorePlayerTrackV3 | team | contested_fg_pct, contested_fga, contested_fgm, def_rim_fg_pct, def_rim_fga, def_rim_fgm, dist_miles, dreb_chances, ft_ast, oreb_chances, passes_made, reb_chances, secondary_ast, touches, uncontested_fg_pct, uncontested_fga, uncontested_fgm |
| BoxScoreScoringV3 | player | pct_pts_ft |
| BoxScoreScoringV3 | team | pct_ast_fgm |
| BoxScoreTraditionalV3 | player | min, plus_minus |
| BoxScoreTraditionalV3 | team | min, tov |
| BoxScoreTraditionalV3 | team_starters_bench | ast, blk, dreb, fg3_pct, fg3a, fg3m, fg_pct, fga, fgm, ft_pct, fta, ftm, min, oreb, pf, pts, reb, stl, tov |

Group 3 (season-to-date snapshot endpoints, 168 kept stats such as tracking and defence) has no equivalent in the dataset: per-game box scores only.

Kaggle columns with no V3 counterpart: benchPoints, biggestLead, biggestScoringRun, defensiveReboundPercentage, doubleDouble, estimatedDefensiveRating, estimatedNetRating, estimatedOffensiveRating, estimatedPace, estimatedTurnoverPercentage, estimatedUsagePercentage, leadChanges, numMinutes, opponentScore, ot1Points, ot2Points, otAllPoints, percentPointsFreeThrow, q1Points, q2Points, q3Points, q4Points, reboundPercentage, reboundsTeam, seasonLosses, seasonWins, timeoutsRemaining, timesTied, tripleDouble, turnovers, turnoversTeam

## 5. Missing values by season (players with minutes)

| season | rows with minutes | mean null share | columns with any null |
|---|---|---|---|
| 2013-14 | 25295 | 0.0 | 0 |
| 2014-15 | 25702 | 0.0 | 0 |
| 2015-16 | 25873 | 0.0 | 0 |
| 2016-17 | 25933 | 0.0 | 0 |
| 2017-18 | 25889 | 0.0 | 0 |
| 2018-19 | 25895 | 0.0 | 0 |
| 2019-20 | 22215 | 0.0 | 0 |
| 2020-21 | 22841 | 0.0 | 0 |
| 2021-22 | 25826 | 0.0 | 0 |
| 2022-23 | 25687 | 0.0 | 0 |
| 2023-24 | 26095 | 0.0 | 0 |
| 2024-25 | 26302 | 0.0 | 0 |
| 2025-26 | 26648 | 0.0 | 0 |
| 2026-27 | 7087 | 0.0 | 0 |

Columns with the highest null share in any season: points 0.0%, assists 0.0%, reboundsTotal 0.0%, reboundsOffensive 0.0%, reboundsDefensive 0.0%, fieldGoalsMade 0.0%, fieldGoalsAttempted 0.0%, fieldGoalsPercentage 0.0%, threePointersMade 0.0%, threePointersAttempted 0.0%, threePointersPercentage 0.0%, freeThrowsMade 0.0%

Team Extended, highest null share in any season: ot2Points 100.0%, otAllPoints 100.0%, ot1Points 100.0%, reboundsTeam 99.9%, q4Points 99.9%, q1Points 99.9%, q2Points 99.9%, q3Points 99.9%, turnoversTeam 99.9%, timesTied 99.9%

## 6. `comment` field (injury history)

Rows without minutes: 74816. Classified: {'coach_decision': 54489, 'out': 11600, 'played': 8243, 'unclassified': 484}.

| season | coach_decision | out | played | unclassified |
|---|---|---|---|---|
| 2013-14 | 4330 | 1398 | 323 | 32 |
| 2014-15 | 4285 | 1107 | 279 | 39 |
| 2015-16 | 4211 | 1096 | 206 | 37 |
| 2016-17 | 4524 | 855 | 206 | 46 |
| 2017-18 | 4107 | 737 | 218 | 29 |
| 2018-19 | 4090 | 581 | 218 | 24 |
| 2019-20 | 3452 | 682 | 179 | 10 |
| 2020-21 | 4646 | 1097 | 213 | 62 |
| 2021-22 | 3 | 0 | 5492 | 0 |
| 2022-23 | 5118 | 518 | 207 | 12 |
| 2023-24 | 5160 | 811 | 307 | 12 |
| 2024-25 | 4883 | 1266 | 159 | 60 |
| 2025-26 | 4320 | 1175 | 133 | 33 |
| 2026-27 | 1360 | 277 | 103 | 88 |

Unclassified comments (25 distinct, 484 rows), most common:

| comment | rows |
|---|---|
| DND - Rest | 248 |
| Inactive - G League - Two-Way | 86 |
| DNP - Rest | 33 |
| DND-Return to Competition Reconditioning | 20 |
| DND - Personal | 17 |
| DND - rest | 12 |
| DND_HEALTH_AND_SAFETY_PROTOCOLS | 11 |
| DNP - Personal | 8 |
| DND - Rest. | 7 |
| DND - Trade | 7 |
| DNP_PERSONAL | 6 |
| DND - | 5 |
| DNP_TRADE | 4 |
| DND - Trade Pending | 4 |
| DND - Recovery | 4 |
| DND - Planned Recovery Day | 3 |
| DND - Planned recovery day | 1 |
| DND - Rehab Protocol | 1 |
| DND - Maintenance | 1 |
| DND - Allergic Reaction | 1 |
| DND - TRADE COMPLETION | 1 |
| DND - Cold | 1 |
| DND - Migrane | 1 |
| DND - Personal Reasons | 1 |
| DND - REST | 1 |

Rows with no minutes and a blank comment: 8243.

## 7. Other checks

Our 11 neutral-site games, as the dataset describes them:

| gid | gameType | gameSubtype | arenaCity | hometeamName | awayteamName |
|---|---|---|---|---|---|
| 0022400147 | Regular Season |  |  | Wizards | Heat |
| 0022400621 | Regular Season |  |  | Pacers | Spurs |
| 0022400633 | Regular Season |  |  | Spurs | Pacers |
| 0022401229 | Regular Season |  |  | Bucks | Hawks |
| 0022401230 | Regular Season |  |  | Thunder | Rockets |
| 0022500147 | Regular Season | Global Games | Mexico City | Pistons | Mavericks |
| 0022500578 | Regular Season | Global Games | Berlin | Magic | Grizzlies |
| 0022500602 | Regular Season | Global Games | London | Grizzlies | Magic |
| 0022501229 | Regular Season | in-season-knockout | Las Vegas | Magic | Knicks |
| 0022501230 | Regular Season | in-season-knockout | Las Vegas | Thunder | Spurs |
| 0022600189 | Regular Season | Global Games | Mexico City | Pacers | Nuggets |

- `gameSubtype` values: {'': 15864, 'in-season': 120, 'in-season-knockout': 6, 'Global Games': 4}
- game date (Eastern) vs our log's GAME_DATE: 0 differences in 15994 games
- Players.csv: 1765 of 1765 players who played since 2013-14 are listed; position flags set for 1759, height for 1762. Flags are current, not per season.
- `seasonWins + seasonLosses` on each team's first game of a season: {1.0: 390} (1 means the record already includes that game's result). These, with `win`, scores and `plusMinusPoints`, describe the game's outcome: targets only, never features.
- LeagueSchedule26_27.csv: 1296 games; 904 after the last completed date (2026-12-03).

## 8. Data quality by season (dataset only, all games)

| season | player rows | whole-number minutes | reb% = 0 but had rebounds | dreb% = 0 but had dreb | %pts FT = 1 with 0 pts | team tov != log TOV | ... fixed by + turnoversTeam |
|---|---|---|---|---|---|---|---|
| 2013-14 | 25295 | 1.0 | 0.629 | 0.412 | 0.107 | 0.0 | 0.0 |
| 2014-15 | 25702 | 1.0 | 0.627 | 0.411 | 0.102 | 0.0 | 0.0 |
| 2015-16 | 25873 | 1.0 | 0.64 | 0.427 | 0.103 | 0.0 | 0.0 |
| 2016-17 | 25933 | 1.0 | 0.643 | 0.428 | 0.099 | 0.0 | 0.0 |
| 2017-18 | 25889 | 1.0 | 0.0 | 0.0 | 0.099 | 0.0 | 0.0 |
| 2018-19 | 25895 | 1.0 | 0.0 | 0.0 | 0.095 | 0.0 | 0.0 |
| 2019-20 | 22215 | 1.0 | 0.0 | 0.0 | 0.094 | 0.0 | 0.0 |
| 2020-21 | 22841 | 1.0 | 0.0 | 0.0 | 0.105 | 0.0 | 0.0 |
| 2021-22 | 25826 | 1.0 | 0.0 | 0.0 | 0.105 | 0.0 | 0.0 |
| 2022-23 | 25687 | 1.0 | 0.0 | 0.0 | 0.101 | 0.0 | 0.0 |
| 2023-24 | 26095 | 1.0 | 0.0 | 0.0 | 0.114 | 0.0 | 0.0 |
| 2024-25 | 26302 | 0.022 | 0.0 | 0.0 | 0.118 | 0.541 | 1.0 |
| 2025-26 | 26648 | 0.017 | 0.0 | 0.0 | 0.11 | 0.515 | 0.999 |
| 2026-27 | 7087 | 0.022 | 0.0 | 0.0 | 0.117 | 0.555 | 0.994 |

- Minutes are rounded to whole numbers through 2023-24 and decimal from 2024-25.
- Player rebound percentages are 0 for most players with rebounds in 2013-14 to 2016-17: recompute from counts.
- `percentPointsFreeThrow` is 1 for players with 0 points (0/0) in every season: recompute as FTM / PTS.
- From 2024-25, team `turnovers` excludes team turnovers; the official total is `turnovers + turnoversTeam`.
- Kaggle's `estimated*` columns differ from nba.com's (dropped by the registry anyway).
- The column comparison in section 3 uses the cached games, which are almost all from 2013-14 to 2015-16 (by season: {'13': 1230, '14': 1230, '15': 182, '16': 1, '19': 1, '22': 1, '25': 1}).
