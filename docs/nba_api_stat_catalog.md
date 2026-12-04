# nba_api stat catalog: player and team game data

Every column returned by 24 nba_api stats endpoints, collected by calling each endpoint once per value of its measure-type parameter, because the package's `expected_data` only records the default (`Base` / `SpeedDistance` / `Overall`).

Generated with nba_api 1.12.0 against stats.nba.com, season 2025-26 (PlayerNextNGames: 2026-27). Sample IDs: Cleveland (1610612739) vs Boston (1610612738); the player is the first name on Cleveland's roster.

## Totals

| Kind | Unique columns |
|---|---|
| Stats (measurements) | **342** |
| Shot-location zone stats (22 zones x 6 stats) | 132 |
| `_RANK` columns (league rank of a stat) | 128 |
| Shot-event fields (one row per shot) | 17 |
| Identifiers and split labels | 70 |
| **All unique columns** | **689** |

The full list with the endpoints and variants for each column is in `nba_api_stat_catalog.csv`.

## Unique stats, grouped by where they first appear

A stat is listed once, under the first endpoint/variant (in the order below) that returns it. "Also in" counts the other endpoints that return the same column.

### BoxScoreMiscV3 — default (13 new)

`minutes` (+1), `pointsOffTurnovers`, `pointsSecondChance`, `pointsFastBreak`, `pointsPaint`, `oppPointsOffTurnovers`, `oppPointsSecondChance`, `oppPointsFastBreak`, `oppPointsPaint`, `blocks`, `blocksAgainst`, `foulsPersonal`, `foulsDrawn`

### BoxScorePlayerTrackV3 — default (20 new)

`speed`, `distance`, `reboundChancesOffensive`, `reboundChancesDefensive`, `reboundChancesTotal`, `touches`, `secondaryAssists`, `freeThrowAssists`, `passes`, `assists`, `contestedFieldGoalsMade`, `contestedFieldGoalsAttempted`, `contestedFieldGoalPercentage`, `uncontestedFieldGoalsMade`, `uncontestedFieldGoalsAttempted`, `uncontestedFieldGoalsPercentage`, `fieldGoalPercentage`, `defendedAtRimFieldGoalsMade`, `defendedAtRimFieldGoalsAttempted`, `defendedAtRimFieldGoalPercentage`

### LeagueDashPlayerStats — Base (31 new)

`GP` (+11), `W` (+6), `L` (+6), `W_PCT` (+5), `MIN` (+7), `FGM` (+13), `FGA` (+13), `FG_PCT` (+13), `FG3M` (+12), `FG3A` (+12), `FG3_PCT` (+12), `FTM` (+6), `FTA` (+6), `FT_PCT` (+6), `OREB` (+8), `DREB` (+8), `REB` (+8), `AST` (+8), `TOV` (+6), `STL` (+7), `BLK` (+7), `BLKA` (+7), `PF` (+6), `PFD` (+6), `PTS` (+6), `PLUS_MINUS` (+6), `NBA_FANTASY_PTS` (+2), `DD2` (+2), `TD3` (+2), `WNBA_FANTASY_PTS` (+2), `FP_HIGH_SCORE` (+2)

### LeagueDashPlayerStats — Advanced (29 new)

`E_OFF_RATING` (+5), `OFF_RATING` (+5), `sp_work_OFF_RATING` (+1), `E_DEF_RATING` (+5), `DEF_RATING` (+5), `sp_work_DEF_RATING` (+1), `E_NET_RATING` (+5), `NET_RATING` (+5), `sp_work_NET_RATING` (+1), `AST_PCT` (+5), `AST_TO` (+5), `AST_RATIO` (+5), `OREB_PCT` (+5), `DREB_PCT` (+5), `REB_PCT` (+5), `TM_TOV_PCT` (+5), `E_TOV_PCT` (+2), `EFG_PCT` (+8), `TS_PCT` (+5), `USG_PCT` (+2), `E_USG_PCT` (+2), `E_PACE` (+5), `PACE` (+5), `PACE_PER40` (+5), `sp_work_PACE` (+1), `PIE` (+5), `POSS` (+5), `FGM_PG` (+2), `FGA_PG` (+2)

### LeagueDashPlayerStats — Misc (8 new)

`PTS_OFF_TOV` (+5), `PTS_2ND_CHANCE` (+5), `PTS_FB` (+5), `PTS_PAINT` (+5), `OPP_PTS_OFF_TOV` (+5), `OPP_PTS_2ND_CHANCE` (+5), `OPP_PTS_FB` (+5), `OPP_PTS_PAINT` (+5)

### LeagueDashPlayerStats — Scoring (15 new)

`PCT_FGA_2PT` (+5), `PCT_FGA_3PT` (+5), `PCT_PTS_2PT` (+5), `PCT_PTS_2PT_MR` (+5), `PCT_PTS_3PT` (+5), `PCT_PTS_FB` (+5), `PCT_PTS_FT` (+5), `PCT_PTS_OFF_TOV` (+5), `PCT_PTS_PAINT` (+5), `PCT_AST_2PM` (+6), `PCT_UAST_2PM` (+6), `PCT_AST_3PM` (+6), `PCT_UAST_3PM` (+6), `PCT_AST_FGM` (+6), `PCT_UAST_FGM` (+6)

### LeagueDashPlayerStats — Usage (17 new)

`PCT_FGM` (+2), `PCT_FGA` (+2), `PCT_FG3M` (+2), `PCT_FG3A` (+2), `PCT_FTM` (+2), `PCT_FTA` (+2), `PCT_OREB` (+2), `PCT_DREB` (+2), `PCT_REB` (+2), `PCT_AST` (+2), `PCT_TOV` (+2), `PCT_STL` (+2), `PCT_BLK` (+2), `PCT_BLKA` (+2), `PCT_PF` (+2), `PCT_PFD` (+2), `PCT_PTS` (+2)

### LeagueDashPlayerStats — Defense (2 new)

`DEF_WS`, `DEF_WS_RAW`

### LeagueDashTeamStats — Four Factors (5 new)

`FTA_RATE` (+2), `OPP_EFG_PCT` (+2), `OPP_FTA_RATE` (+2), `OPP_TOV_PCT` (+2), `OPP_OREB_PCT` (+2)

### LeagueDashTeamStats — Opponent (20 new)

`OPP_FGM` (+2), `OPP_FGA` (+2), `OPP_FG_PCT` (+2), `OPP_FG3M` (+2), `OPP_FG3A` (+2), `OPP_FG3_PCT` (+2), `OPP_FTM` (+2), `OPP_FTA` (+2), `OPP_FT_PCT` (+2), `OPP_OREB` (+2), `OPP_DREB` (+2), `OPP_REB` (+2), `OPP_AST` (+2), `OPP_TOV` (+2), `OPP_STL` (+2), `OPP_BLK` (+2), `OPP_BLKA` (+2), `OPP_PF` (+2), `OPP_PFD` (+2), `OPP_PTS` (+2)

### PlayerDashboardByLastNGames — Advanced (4 new)

`SP_WORK_OFF_RATING`, `SP_WORK_DEF_RATING`, `SP_WORK_NET_RATING`, `SP_WORK_PACE`

### TeamDashboardByGeneralSplits — Opponent (1 new)

`OPP_PFD1`

### LeagueDashPtStats — Player / Defense (3 new)

`DEF_RIM_FGM`, `DEF_RIM_FGA`, `DEF_RIM_FG_PCT`

### LeagueDashPtStats — Player / SpeedDistance (7 new)

`DIST_FEET`, `DIST_MILES`, `DIST_MILES_OFF`, `DIST_MILES_DEF`, `AVG_SPEED`, `AVG_SPEED_OFF`, `AVG_SPEED_DEF`

### LeagueDashPtStats — Player / Rebounding (24 new)

`OREB_CONTEST`, `OREB_UNCONTEST`, `OREB_CONTEST_PCT`, `OREB_CHANCES`, `OREB_CHANCE_PCT`, `OREB_CHANCE_DEFER`, `OREB_CHANCE_PCT_ADJ`, `AVG_OREB_DIST`, `DREB_CONTEST`, `DREB_UNCONTEST`, `DREB_CONTEST_PCT`, `DREB_CHANCES`, `DREB_CHANCE_PCT`, `DREB_CHANCE_DEFER`, `DREB_CHANCE_PCT_ADJ`, `AVG_DREB_DIST`, `REB_CONTEST`, `REB_UNCONTEST`, `REB_CONTEST_PCT`, `REB_CHANCES`, `REB_CHANCE_PCT`, `REB_CHANCE_DEFER`, `REB_CHANCE_PCT_ADJ`, `AVG_REB_DIST`

### LeagueDashPtStats — Player / Possessions (13 new)

`POINTS`, `TOUCHES`, `FRONT_CT_TOUCHES`, `TIME_OF_POSS`, `AVG_SEC_PER_TOUCH`, `AVG_DRIB_PER_TOUCH`, `PTS_PER_TOUCH`, `ELBOW_TOUCHES`, `POST_TOUCHES`, `PAINT_TOUCHES`, `PTS_PER_ELBOW_TOUCH`, `PTS_PER_POST_TOUCH`, `PTS_PER_PAINT_TOUCH`

### LeagueDashPtStats — Player / CatchShoot (8 new)

`CATCH_SHOOT_FGM`, `CATCH_SHOOT_FGA`, `CATCH_SHOOT_FG_PCT`, `CATCH_SHOOT_PTS`, `CATCH_SHOOT_FG3M`, `CATCH_SHOOT_FG3A`, `CATCH_SHOOT_FG3_PCT`, `CATCH_SHOOT_EFG_PCT`

### LeagueDashPtStats — Player / PullUpShot (8 new)

`PULL_UP_FGM`, `PULL_UP_FGA`, `PULL_UP_FG_PCT`, `PULL_UP_PTS`, `PULL_UP_FG3M`, `PULL_UP_FG3A`, `PULL_UP_FG3_PCT`, `PULL_UP_EFG_PCT`

### LeagueDashPtStats — Player / Drives (17 new)

`DRIVES`, `DRIVE_FGM`, `DRIVE_FGA`, `DRIVE_FG_PCT`, `DRIVE_FTM`, `DRIVE_FTA`, `DRIVE_FT_PCT`, `DRIVE_PTS`, `DRIVE_PTS_PCT`, `DRIVE_PASSES`, `DRIVE_PASSES_PCT`, `DRIVE_AST`, `DRIVE_AST_PCT`, `DRIVE_TOV`, `DRIVE_TOV_PCT`, `DRIVE_PF`, `DRIVE_PF_PCT`

### LeagueDashPtStats — Player / Passing (9 new)

`PASSES_MADE`, `PASSES_RECEIVED`, `FT_AST`, `SECONDARY_AST`, `POTENTIAL_AST`, `AST_PTS_CREATED`, `AST_ADJ`, `AST_TO_PASS_PCT`, `AST_TO_PASS_PCT_ADJ`

### LeagueDashPtStats — Player / ElbowTouch (16 new)

`ELBOW_TOUCH_FGM`, `ELBOW_TOUCH_FGA`, `ELBOW_TOUCH_FG_PCT`, `ELBOW_TOUCH_FTM`, `ELBOW_TOUCH_FTA`, `ELBOW_TOUCH_FT_PCT`, `ELBOW_TOUCH_PTS`, `ELBOW_TOUCH_PTS_PCT`, `ELBOW_TOUCH_PASSES`, `ELBOW_TOUCH_PASSES_PCT`, `ELBOW_TOUCH_AST`, `ELBOW_TOUCH_AST_PCT`, `ELBOW_TOUCH_TOV`, `ELBOW_TOUCH_TOV_PCT`, `ELBOW_TOUCH_FOULS`, `ELBOW_TOUCH_FOULS_PCT`

### LeagueDashPtStats — Player / PostTouch (16 new)

`POST_TOUCH_FGM`, `POST_TOUCH_FGA`, `POST_TOUCH_FG_PCT`, `POST_TOUCH_FTM`, `POST_TOUCH_FTA`, `POST_TOUCH_FT_PCT`, `POST_TOUCH_PTS`, `POST_TOUCH_PTS_PCT`, `POST_TOUCH_PASSES`, `POST_TOUCH_PASSES_PCT`, `POST_TOUCH_AST`, `POST_TOUCH_AST_PCT`, `POST_TOUCH_TOV`, `POST_TOUCH_TOV_PCT`, `POST_TOUCH_FOULS`, `POST_TOUCH_FOULS_PCT`

### LeagueDashPtStats — Player / PaintTouch (16 new)

`PAINT_TOUCH_FGM`, `PAINT_TOUCH_FGA`, `PAINT_TOUCH_FG_PCT`, `PAINT_TOUCH_FTM`, `PAINT_TOUCH_FTA`, `PAINT_TOUCH_FT_PCT`, `PAINT_TOUCH_PTS`, `PAINT_TOUCH_PTS_PCT`, `PAINT_TOUCH_PASSES`, `PAINT_TOUCH_PASSES_PCT`, `PAINT_TOUCH_AST`, `PAINT_TOUCH_AST_PCT`, `PAINT_TOUCH_TOV`, `PAINT_TOUCH_TOV_PCT`, `PAINT_TOUCH_FOULS`, `PAINT_TOUCH_FOULS_PCT`

### LeagueDashPtStats — Player / Efficiency (1 new)

`EFF_FG_PCT`

### LeagueDashPtDefend — Overall (7 new)

`G` (+6), `FREQ` (+2), `D_FGM` (+2), `D_FGA` (+2), `D_FG_PCT` (+2), `NORMAL_FG_PCT` (+2), `PCT_PLUSMINUS` (+2)

### LeagueDashPtDefend — 3 Pointers (2 new)

`NS_FG3_PCT` (+1), `PLUSMINUS` (+1)

### LeagueDashPtDefend — 2 Pointers (4 new)

`FG2M` (+4), `FG2A` (+4), `FG2_PCT` (+4), `NS_FG2_PCT` (+1)

### LeagueDashPtDefend — Less Than 6Ft (4 new)

`FGM_LT_06` (+1), `FGA_LT_06` (+1), `LT_06_PCT` (+1), `NS_LT_06_PCT` (+1)

### LeagueDashPtDefend — Less Than 10Ft (4 new)

`FGM_LT_10` (+1), `FGA_LT_10` (+1), `LT_10_PCT` (+1), `NS_LT_10_PCT` (+1)

### LeagueDashPtDefend — Greater Than 15Ft (4 new)

`FGM_GT_15` (+1), `FGA_GT_15` (+1), `GT_15_PCT` (+1), `NS_GT_15_PCT` (+1)

### LeagueDashTeamPtShot — default (3 new)

`FGA_FREQUENCY` (+1), `FG2A_FREQUENCY` (+1), `FG3A_FREQUENCY` (+1)

### PlayerDashPtPass — default (2 new)

`FREQUENCY`, `PASS`

### PlayerDashPtReb — default (9 new)

`REB_FREQUENCY`, `C_OREB`, `C_DREB`, `C_REB`, `C_REB_PCT`, `UC_OREB`, `UC_DREB`, `UC_REB`, `UC_REB_PCT`

## Shot-location zone stats

LeagueDashPlayerShotLocations and LeagueDashTeamShotLocations return one column per zone and stat, written here as `Zone::STAT`. `OPP_*` columns come from the Opponent measure type.

Zones (By Zone, 5ft Range and 8ft Range combined): `10-14 ft.`, `15-19 ft.`, `16-24 ft.`, `20-24 ft.`, `24+ ft.`, `25-29 ft.`, `30-34 ft.`, `35-39 ft.`, `40+ ft.`, `5-9 ft.`, `8-16 ft.`, `Above the Break 3`, `Back Court Shot`, `Backcourt`, `Corner 3`, `In The Paint (Non-RA)`, `Left Corner 3`, `Less Than 5 ft.`, `Less Than 8 ft.`, `Mid-Range`, `Restricted Area`, `Right Corner 3`

Stats in every zone: `FGA`, `FGM`, `FG_PCT`, `OPP_FGA`, `OPP_FGM`, `OPP_FG_PCT`

## Shot-event fields

These come one row per shot, from ShotChartDetail and ShotChartLineupDetail.

`ACTION_TYPE`, `EVENT_TYPE`, `GAME_EVENT_ID`, `HTM`, `LOC_X`, `LOC_Y`, `MINUTES_REMAINING`, `PERIOD`, `SECONDS_REMAINING`, `SHOT_ATTEMPTED_FLAG`, `SHOT_DISTANCE`, `SHOT_MADE_FLAG`, `SHOT_TYPE`, `SHOT_ZONE_AREA`, `SHOT_ZONE_BASIC`, `SHOT_ZONE_RANGE`, `VTM`

## Identifiers and split labels

`AGE`, `CLOSE_DEF_DIST_RANGE`, `CLOSE_DEF_PERSON_ID`, `DEFENSE_CATEGORY`, `DESCRIPTION`, `DRIBBLE_RANGE`, `GAME_DATE`, `GAME_ID`, `GAME_RESULT`, `GAME_TIME`, `GRID_TYPE`, `GROUP_ID`, `GROUP_NAME`, `GROUP_SET`, `GROUP_VALUE`, `HOME_TEAM_ABBREVIATION`, `HOME_TEAM_ID`, `HOME_TEAM_NAME`, `HOME_TEAM_NICKNAME`, `HOME_WL`, `NICKNAME`, `OVERALL`, `PASS_FROM`, `PASS_TEAMMATE_PLAYER_ID`, `PASS_TO`, `PASS_TYPE`, `PLAYER_ID`, `PLAYER_LAST_TEAM_ABBREVIATION`, `PLAYER_LAST_TEAM_ID`, `PLAYER_NAME`, `PLAYER_NAME_LAST_FIRST`, `PLAYER_POSITION`, `REB_DIST_RANGE`, `REB_NUM_CONTESTING_RANGE`, `SEASON_MONTH_NAME`, `SEASON_SEGMENT`, `SEASON_YEAR`, `SHOT_CLOCK_RANGE`, `SHOT_DIST_RANGE`, `SHOT_TYPE_RANGE`, `SORT_ORDER`, `TEAM_ABBREVIATION`, `TEAM_COUNT`, `TEAM_DAYS_REST_RANGE`, `TEAM_GAME_LOCATION`, `TEAM_ID`, `TEAM_NAME`, `TITLE_DESCRIPTION`, `TOUCH_TIME_RANGE`, `VISITOR_TEAM_ABBREVIATION`, `VISITOR_TEAM_ID`, `VISITOR_TEAM_NAME`, `VISITOR_TEAM_NICKNAME`, `VISITOR_WL`, `awayTeamId`, `comment`, `familyName`, `firstName`, `gameId`, `homeTeamId`, `jerseyNum`, `nameI`, `personId`, `playerSlug`, `position`, `teamCity`, `teamId`, `teamName`, `teamSlug`, `teamTricode`

## `_RANK` columns

Each is the league rank of the stat with the same name minus `_RANK`.

`AST_PCT_RANK`, `AST_RANK`, `AST_RATIO_RANK`, `AST_TO_RANK`, `BLKA_RANK`, `BLK_RANK`, `DD2_RANK`, `DEF_RATING_RANK`, `DEF_WS_RANK`, `DREB_PCT_RANK`, `DREB_RANK`, `EFG_PCT_RANK`, `E_DEF_RATING_RANK`, `E_NET_RATING_RANK`, `E_OFF_RATING_RANK`, `E_PACE_RANK`, `E_TOV_PCT_RANK`, `E_USG_PCT_RANK`, `FG3A_RANK`, `FG3M_RANK`, `FG3_PCT_RANK`, `FGA_PG_RANK`, `FGA_RANK`, `FGM_PG_RANK`, `FGM_RANK`, `FG_PCT_RANK`, `FP_HIGH_SCORE_RANK`, `FTA_RANK`, `FTA_RATE_RANK`, `FTM_RANK`, `FT_PCT_RANK`, `GP_RANK`, `L_RANK`, `MIN_RANK`, `NBA_FANTASY_PTS_RANK`, `NET_RATING_RANK`, `OFF_RATING_RANK`, `OPP_AST_RANK`, `OPP_BLKA_RANK`, `OPP_BLK_RANK`, `OPP_DREB_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FG3A_RANK`, `OPP_FG3M_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FGA_RANK`, `OPP_FGM_RANK`, `OPP_FG_PCT_RANK`, `OPP_FTA_RANK`, `OPP_FTA_RATE_RANK`, `OPP_FTM_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_PCT_RANK`, `OPP_OREB_RANK`, `OPP_PFD_RANK`, `OPP_PF_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_PAINT_RANK`, `OPP_PTS_RANK`, `OPP_REB_RANK`, `OPP_STL_RANK`, `OPP_TOV_PCT_RANK`, `OPP_TOV_RANK`, `OREB_PCT_RANK`, `OREB_RANK`, `PACE_RANK`, `PCT_AST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_AST_RANK`, `PCT_BLKA_RANK`, `PCT_BLK_RANK`, `PCT_DREB_RANK`, `PCT_FG3A_RANK`, `PCT_FG3M_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_FGA_RANK`, `PCT_FGM_RANK`, `PCT_FTA_RANK`, `PCT_FTM_RANK`, `PCT_OREB_RANK`, `PCT_PFD_RANK`, `PCT_PF_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_PTS_RANK`, `PCT_REB_RANK`, `PCT_STL_RANK`, `PCT_TOV_RANK`, `PCT_UAST_2PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_UAST_FGM_RANK`, `PFD_RANK`, `PF_RANK`, `PIE_RANK`, `PLUS_MINUS_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_OFF_TOV_RANK`, `PTS_PAINT_RANK`, `PTS_RANK`, `REB_PCT_RANK`, `REB_RANK`, `SP_WORK_DEF_RATING_RANK`, `SP_WORK_NET_RATING_RANK`, `SP_WORK_OFF_RATING_RANK`, `SP_WORK_PACE_RANK`, `STL_RANK`, `TD3_RANK`, `TM_TOV_PCT_RANK`, `TOV_RANK`, `TS_PCT_RANK`, `USG_PCT_RANK`, `WNBA_FANTASY_PTS_RANK`, `W_PCT_RANK`, `W_RANK`, `sp_work_DEF_RATING_RANK`, `sp_work_NET_RATING_RANK`, `sp_work_OFF_RATING_RANK`, `sp_work_PACE_RANK`

## Per endpoint

Every data set and its columns, for each variant requested. When several variants return identical columns, they are shown once.

### BoxScoreMiscV3

**default**

- PlayerStats (29): `gameId`, `teamId`, `teamCity`, `teamName`, `teamTricode`, `teamSlug`, `personId`, `firstName`, `familyName`, `nameI`, `playerSlug`, `position`, `comment`, `jerseyNum`, `minutes`, `pointsOffTurnovers`, `pointsSecondChance`, `pointsFastBreak`, `pointsPaint`, `oppPointsOffTurnovers`, `oppPointsSecondChance`, `oppPointsFastBreak`, `oppPointsPaint`, `blocks`, `blocksAgainst`, `foulsPersonal`, `foulsDrawn`, `homeTeamId`, `awayTeamId`
- TeamStats (21): `gameId`, `teamId`, `teamCity`, `teamName`, `teamTricode`, `teamSlug`, `minutes`, `pointsOffTurnovers`, `pointsSecondChance`, `pointsFastBreak`, `pointsPaint`, `oppPointsOffTurnovers`, `oppPointsSecondChance`, `oppPointsFastBreak`, `oppPointsPaint`, `blocks`, `blocksAgainst`, `foulsPersonal`, `foulsDrawn`, `homeTeamId`, `awayTeamId`

### BoxScorePlayerTrackV3

**default**

- PlayerStats (37): `gameId`, `teamId`, `teamCity`, `teamName`, `teamTricode`, `teamSlug`, `personId`, `firstName`, `familyName`, `nameI`, `playerSlug`, `position`, `comment`, `jerseyNum`, `minutes`, `speed`, `distance`, `reboundChancesOffensive`, `reboundChancesDefensive`, `reboundChancesTotal`, `touches`, `secondaryAssists`, `freeThrowAssists`, `passes`, `assists`, `contestedFieldGoalsMade`, `contestedFieldGoalsAttempted`, `contestedFieldGoalPercentage`, `uncontestedFieldGoalsMade`, `uncontestedFieldGoalsAttempted`, `uncontestedFieldGoalsPercentage`, `fieldGoalPercentage`, `defendedAtRimFieldGoalsMade`, `defendedAtRimFieldGoalsAttempted`, `defendedAtRimFieldGoalPercentage`, `homeTeamId`, `awayTeamId`
- TeamStats (29): `gameId`, `teamId`, `teamCity`, `teamName`, `teamTricode`, `teamSlug`, `minutes`, `speed`, `distance`, `reboundChancesOffensive`, `reboundChancesDefensive`, `reboundChancesTotal`, `touches`, `secondaryAssists`, `freeThrowAssists`, `passes`, `assists`, `contestedFieldGoalsMade`, `contestedFieldGoalsAttempted`, `contestedFieldGoalPercentage`, `uncontestedFieldGoalsMade`, `uncontestedFieldGoalsAttempted`, `uncontestedFieldGoalsPercentage`, `fieldGoalPercentage`, `defendedAtRimFieldGoalsMade`, `defendedAtRimFieldGoalsAttempted`, `defendedAtRimFieldGoalPercentage`, `homeTeamId`, `awayTeamId`

### LeagueDashPlayerStats

**Base**

- LeagueDashPlayerStats (69): `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `NBA_FANTASY_PTS`, `DD2`, `TD3`, `WNBA_FANTASY_PTS`, `FP_HIGH_SCORE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`, `NBA_FANTASY_PTS_RANK`, `DD2_RANK`, `TD3_RANK`, `WNBA_FANTASY_PTS_RANK`, `FP_HIGH_SCORE_RANK`, `TEAM_COUNT`

**Advanced**

- LeagueDashPlayerStats (79): `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `sp_work_OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `sp_work_DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `sp_work_NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `E_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `USG_PCT`, `E_USG_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `sp_work_PACE`, `PIE`, `POSS`, `FGM`, `FGA`, `FGM_PG`, `FGA_PG`, `FG_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `E_OFF_RATING_RANK`, `OFF_RATING_RANK`, `sp_work_OFF_RATING_RANK`, `E_DEF_RATING_RANK`, `DEF_RATING_RANK`, `sp_work_DEF_RATING_RANK`, `E_NET_RATING_RANK`, `NET_RATING_RANK`, `sp_work_NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `E_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `USG_PCT_RANK`, `E_USG_PCT_RANK`, `E_PACE_RANK`, `PACE_RANK`, `sp_work_PACE_RANK`, `PIE_RANK`, `FGM_RANK`, `FGA_RANK`, `FGM_PG_RANK`, `FGA_PG_RANK`, `FG_PCT_RANK`, `TEAM_COUNT`

**Misc**

- LeagueDashPlayerStats (43): `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `BLK`, `BLKA`, `PF`, `PFD`, `NBA_FANTASY_PTS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `NBA_FANTASY_PTS_RANK`, `TEAM_COUNT`

**Four Factors, Opponent**


**Scoring**

- LeagueDashPlayerStats (53): `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `FGM`, `FGA`, `FG_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `TEAM_COUNT`

**Usage**

- LeagueDashPlayerStats (53): `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `USG_PCT`, `PCT_FGM`, `PCT_FGA`, `PCT_FG3M`, `PCT_FG3A`, `PCT_FTM`, `PCT_FTA`, `PCT_OREB`, `PCT_DREB`, `PCT_REB`, `PCT_AST`, `PCT_TOV`, `PCT_STL`, `PCT_BLK`, `PCT_BLKA`, `PCT_PF`, `PCT_PFD`, `PCT_PTS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `USG_PCT_RANK`, `PCT_FGM_RANK`, `PCT_FGA_RANK`, `PCT_FG3M_RANK`, `PCT_FG3A_RANK`, `PCT_FTM_RANK`, `PCT_FTA_RANK`, `PCT_OREB_RANK`, `PCT_DREB_RANK`, `PCT_REB_RANK`, `PCT_AST_RANK`, `PCT_TOV_RANK`, `PCT_STL_RANK`, `PCT_BLK_RANK`, `PCT_BLKA_RANK`, `PCT_PF_RANK`, `PCT_PFD_RANK`, `PCT_PTS_RANK`, `TEAM_COUNT`

**Defense**

- LeagueDashPlayerStats (43): `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `DEF_RATING`, `DREB`, `DREB_PCT`, `PCT_DREB`, `STL`, `PCT_STL`, `BLK`, `PCT_BLK`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `DEF_WS`, `DEF_WS_RAW`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `DEF_RATING_RANK`, `DREB_RANK`, `DREB_PCT_RANK`, `PCT_DREB_RANK`, `STL_RANK`, `PCT_STL_RANK`, `BLK_RANK`, `PCT_BLK_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`, `DEF_WS_RANK`

### LeagueDashTeamStats

**Base**

- LeagueDashTeamStats (54): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`

**Advanced**

- LeagueDashTeamStats (46): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `POSS`, `PIE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OFF_RATING_RANK`, `DEF_RATING_RANK`, `NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `PACE_RANK`, `PIE_RANK`

**Misc**

- LeagueDashTeamStats (28): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`

**Four Factors**

- LeagueDashTeamStats (28): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `EFG_PCT`, `FTA_RATE`, `TM_TOV_PCT`, `OREB_PCT`, `OPP_EFG_PCT`, `OPP_FTA_RATE`, `OPP_TOV_PCT`, `OPP_OREB_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `EFG_PCT_RANK`, `FTA_RATE_RANK`, `TM_TOV_PCT_RANK`, `OREB_PCT_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FTA_RATE_RANK`, `OPP_TOV_PCT_RANK`, `OPP_OREB_PCT_RANK`

**Scoring**

- LeagueDashTeamStats (42): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`

**Opponent**

- LeagueDashTeamStats (54): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OPP_FGM_RANK`, `OPP_FGA_RANK`, `OPP_FG_PCT_RANK`, `OPP_FG3M_RANK`, `OPP_FG3A_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FTM_RANK`, `OPP_FTA_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_RANK`, `OPP_DREB_RANK`, `OPP_REB_RANK`, `OPP_AST_RANK`, `OPP_TOV_RANK`, `OPP_STL_RANK`, `OPP_BLK_RANK`, `OPP_BLKA_RANK`, `OPP_PF_RANK`, `OPP_PFD_RANK`, `OPP_PTS_RANK`, `PLUS_MINUS_RANK`

**Defense**

- LeagueDashTeamStats (30): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `DEF_RATING`, `DREB`, `DREB_PCT`, `STL`, `BLK`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `DEF_RATING_RANK`, `DREB_RANK`, `DREB_PCT_RANK`, `STL_RANK`, `BLK_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`

### LeagueDashPlayerClutch

**Base, Four Factors, Opponent, Defense**

- LeagueDashPlayerClutch (70): `GROUP_SET`, `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `NBA_FANTASY_PTS`, `DD2`, `TD3`, `WNBA_FANTASY_PTS`, `FP_HIGH_SCORE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`, `NBA_FANTASY_PTS_RANK`, `DD2_RANK`, `TD3_RANK`, `WNBA_FANTASY_PTS_RANK`, `FP_HIGH_SCORE_RANK`, `TEAM_COUNT`

**Advanced**

- LeagueDashPlayerClutch (80): `GROUP_SET`, `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `sp_work_OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `sp_work_DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `sp_work_NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `E_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `USG_PCT`, `E_USG_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `sp_work_PACE`, `PIE`, `POSS`, `FGM`, `FGA`, `FGM_PG`, `FGA_PG`, `FG_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `E_OFF_RATING_RANK`, `OFF_RATING_RANK`, `sp_work_OFF_RATING_RANK`, `E_DEF_RATING_RANK`, `DEF_RATING_RANK`, `sp_work_DEF_RATING_RANK`, `E_NET_RATING_RANK`, `NET_RATING_RANK`, `sp_work_NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `E_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `USG_PCT_RANK`, `E_USG_PCT_RANK`, `E_PACE_RANK`, `PACE_RANK`, `sp_work_PACE_RANK`, `PIE_RANK`, `FGM_RANK`, `FGA_RANK`, `FGM_PG_RANK`, `FGA_PG_RANK`, `FG_PCT_RANK`, `TEAM_COUNT`

**Misc**

- LeagueDashPlayerClutch (44): `GROUP_SET`, `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `BLK`, `BLKA`, `PF`, `PFD`, `NBA_FANTASY_PTS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `NBA_FANTASY_PTS_RANK`, `TEAM_COUNT`

**Scoring**

- LeagueDashPlayerClutch (54): `GROUP_SET`, `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `FGM`, `FGA`, `FG_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `TEAM_COUNT`

**Usage**

- LeagueDashPlayerClutch (54): `GROUP_SET`, `PLAYER_ID`, `PLAYER_NAME`, `NICKNAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `USG_PCT`, `PCT_FGM`, `PCT_FGA`, `PCT_FG3M`, `PCT_FG3A`, `PCT_FTM`, `PCT_FTA`, `PCT_OREB`, `PCT_DREB`, `PCT_REB`, `PCT_AST`, `PCT_TOV`, `PCT_STL`, `PCT_BLK`, `PCT_BLKA`, `PCT_PF`, `PCT_PFD`, `PCT_PTS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `USG_PCT_RANK`, `PCT_FGM_RANK`, `PCT_FGA_RANK`, `PCT_FG3M_RANK`, `PCT_FG3A_RANK`, `PCT_FTM_RANK`, `PCT_FTA_RANK`, `PCT_OREB_RANK`, `PCT_DREB_RANK`, `PCT_REB_RANK`, `PCT_AST_RANK`, `PCT_TOV_RANK`, `PCT_STL_RANK`, `PCT_BLK_RANK`, `PCT_BLKA_RANK`, `PCT_PF_RANK`, `PCT_PFD_RANK`, `PCT_PTS_RANK`, `TEAM_COUNT`

### LeagueDashTeamClutch

**Base, Usage, Defense**

- LeagueDashTeamClutch (54): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`

**Advanced**

- LeagueDashTeamClutch (46): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `POSS`, `PIE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OFF_RATING_RANK`, `DEF_RATING_RANK`, `NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `PACE_RANK`, `PIE_RANK`

**Misc**

- LeagueDashTeamClutch (28): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`

**Four Factors**

- LeagueDashTeamClutch (28): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `EFG_PCT`, `FTA_RATE`, `TM_TOV_PCT`, `OREB_PCT`, `OPP_EFG_PCT`, `OPP_FTA_RATE`, `OPP_TOV_PCT`, `OPP_OREB_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `EFG_PCT_RANK`, `FTA_RATE_RANK`, `TM_TOV_PCT_RANK`, `OREB_PCT_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FTA_RATE_RANK`, `OPP_TOV_PCT_RANK`, `OPP_OREB_PCT_RANK`

**Scoring**

- LeagueDashTeamClutch (42): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`

**Opponent**

- LeagueDashTeamClutch (54): `TEAM_ID`, `TEAM_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OPP_FGM_RANK`, `OPP_FGA_RANK`, `OPP_FG_PCT_RANK`, `OPP_FG3M_RANK`, `OPP_FG3A_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FTM_RANK`, `OPP_FTA_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_RANK`, `OPP_DREB_RANK`, `OPP_REB_RANK`, `OPP_AST_RANK`, `OPP_TOV_RANK`, `OPP_STL_RANK`, `OPP_BLK_RANK`, `OPP_BLKA_RANK`, `OPP_PF_RANK`, `OPP_PFD_RANK`, `OPP_PTS_RANK`, `PLUS_MINUS_RANK`

### PlayerDashboardByLastNGames

**Base, Four Factors, Opponent**

- OverallPlayerDashboard, Last5PlayerDashboard, Last10PlayerDashboard, Last15PlayerDashboard, Last20PlayerDashboard, GameNumberPlayerDashboard (65): `GROUP_SET`, `GROUP_VALUE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `NBA_FANTASY_PTS`, `DD2`, `TD3`, `WNBA_FANTASY_PTS`, `FP_HIGH_SCORE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`, `NBA_FANTASY_PTS_RANK`, `DD2_RANK`, `TD3_RANK`, `WNBA_FANTASY_PTS_RANK`, `FP_HIGH_SCORE_RANK`, `TEAM_COUNT`

**Advanced**

- OverallPlayerDashboard, Last5PlayerDashboard, Last10PlayerDashboard, Last15PlayerDashboard, Last20PlayerDashboard, GameNumberPlayerDashboard (75): `GROUP_SET`, `GROUP_VALUE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `SP_WORK_OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `SP_WORK_DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `SP_WORK_NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `E_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `USG_PCT`, `E_USG_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `SP_WORK_PACE`, `PIE`, `POSS`, `FGM`, `FGA`, `FGM_PG`, `FGA_PG`, `FG_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `E_OFF_RATING_RANK`, `OFF_RATING_RANK`, `SP_WORK_OFF_RATING_RANK`, `E_DEF_RATING_RANK`, `DEF_RATING_RANK`, `SP_WORK_DEF_RATING_RANK`, `E_NET_RATING_RANK`, `NET_RATING_RANK`, `SP_WORK_NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `E_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `USG_PCT_RANK`, `E_USG_PCT_RANK`, `E_PACE_RANK`, `PACE_RANK`, `SP_WORK_PACE_RANK`, `PIE_RANK`, `FGM_RANK`, `FGA_RANK`, `FGM_PG_RANK`, `FGA_PG_RANK`, `FG_PCT_RANK`, `TEAM_COUNT`

**Misc**

- OverallPlayerDashboard, Last5PlayerDashboard, Last10PlayerDashboard, Last15PlayerDashboard, Last20PlayerDashboard, GameNumberPlayerDashboard (39): `GROUP_SET`, `GROUP_VALUE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `BLK`, `BLKA`, `PF`, `PFD`, `NBA_FANTASY_PTS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `NBA_FANTASY_PTS_RANK`, `TEAM_COUNT`

**Scoring**

- OverallPlayerDashboard, Last5PlayerDashboard, Last10PlayerDashboard, Last15PlayerDashboard, Last20PlayerDashboard, GameNumberPlayerDashboard (49): `GROUP_SET`, `GROUP_VALUE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `FGM`, `FGA`, `FG_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `TEAM_COUNT`

**Usage**

- OverallPlayerDashboard, Last5PlayerDashboard, Last10PlayerDashboard, Last15PlayerDashboard, Last20PlayerDashboard, GameNumberPlayerDashboard (49): `GROUP_SET`, `GROUP_VALUE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `USG_PCT`, `PCT_FGM`, `PCT_FGA`, `PCT_FG3M`, `PCT_FG3A`, `PCT_FTM`, `PCT_FTA`, `PCT_OREB`, `PCT_DREB`, `PCT_REB`, `PCT_AST`, `PCT_TOV`, `PCT_STL`, `PCT_BLK`, `PCT_BLKA`, `PCT_PF`, `PCT_PFD`, `PCT_PTS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `USG_PCT_RANK`, `PCT_FGM_RANK`, `PCT_FGA_RANK`, `PCT_FG3M_RANK`, `PCT_FG3A_RANK`, `PCT_FTM_RANK`, `PCT_FTA_RANK`, `PCT_OREB_RANK`, `PCT_DREB_RANK`, `PCT_REB_RANK`, `PCT_AST_RANK`, `PCT_TOV_RANK`, `PCT_STL_RANK`, `PCT_BLK_RANK`, `PCT_BLKA_RANK`, `PCT_PF_RANK`, `PCT_PFD_RANK`, `PCT_PTS_RANK`, `TEAM_COUNT`

### TeamDashboardByGeneralSplits

**Base**

- OverallTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `SEASON_YEAR`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`
- LocationTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `TEAM_GAME_LOCATION`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`
- WinsLossesTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `GAME_RESULT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`
- MonthTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `SEASON_MONTH_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`
- PrePostAllStarTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `SEASON_SEGMENT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`
- DaysRestTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `TEAM_DAYS_REST_RANGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `FTM_RANK`, `FTA_RANK`, `FT_PCT_RANK`, `OREB_RANK`, `DREB_RANK`, `REB_RANK`, `AST_RANK`, `TOV_RANK`, `STL_RANK`, `BLK_RANK`, `BLKA_RANK`, `PF_RANK`, `PFD_RANK`, `PTS_RANK`, `PLUS_MINUS_RANK`

**Advanced**

- OverallTeamDashboard (47): `GROUP_SET`, `GROUP_VALUE`, `SEASON_YEAR`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `POSS`, `PIE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OFF_RATING_RANK`, `DEF_RATING_RANK`, `NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `PACE_RANK`, `PIE_RANK`
- LocationTeamDashboard (47): `GROUP_SET`, `GROUP_VALUE`, `TEAM_GAME_LOCATION`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `POSS`, `PIE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OFF_RATING_RANK`, `DEF_RATING_RANK`, `NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `PACE_RANK`, `PIE_RANK`
- WinsLossesTeamDashboard (47): `GROUP_SET`, `GROUP_VALUE`, `GAME_RESULT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `POSS`, `PIE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OFF_RATING_RANK`, `DEF_RATING_RANK`, `NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `PACE_RANK`, `PIE_RANK`
- MonthTeamDashboard (47): `GROUP_SET`, `GROUP_VALUE`, `SEASON_MONTH_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `POSS`, `PIE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OFF_RATING_RANK`, `DEF_RATING_RANK`, `NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `PACE_RANK`, `PIE_RANK`
- PrePostAllStarTeamDashboard (47): `GROUP_SET`, `GROUP_VALUE`, `SEASON_SEGMENT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `POSS`, `PIE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OFF_RATING_RANK`, `DEF_RATING_RANK`, `NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `PACE_RANK`, `PIE_RANK`
- DaysRestTeamDashboard (47): `GROUP_SET`, `GROUP_VALUE`, `TEAM_DAYS_REST_RANGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `E_OFF_RATING`, `OFF_RATING`, `E_DEF_RATING`, `DEF_RATING`, `E_NET_RATING`, `NET_RATING`, `AST_PCT`, `AST_TO`, `AST_RATIO`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `TM_TOV_PCT`, `EFG_PCT`, `TS_PCT`, `E_PACE`, `PACE`, `PACE_PER40`, `POSS`, `PIE`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OFF_RATING_RANK`, `DEF_RATING_RANK`, `NET_RATING_RANK`, `AST_PCT_RANK`, `AST_TO_RANK`, `AST_RATIO_RANK`, `OREB_PCT_RANK`, `DREB_PCT_RANK`, `REB_PCT_RANK`, `TM_TOV_PCT_RANK`, `EFG_PCT_RANK`, `TS_PCT_RANK`, `PACE_RANK`, `PIE_RANK`

**Misc**

- OverallTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `SEASON_YEAR`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`
- LocationTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `TEAM_GAME_LOCATION`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`
- WinsLossesTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `GAME_RESULT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`
- MonthTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `SEASON_MONTH_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`
- PrePostAllStarTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `SEASON_SEGMENT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`
- DaysRestTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `TEAM_DAYS_REST_RANGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PTS_OFF_TOV`, `PTS_2ND_CHANCE`, `PTS_FB`, `PTS_PAINT`, `OPP_PTS_OFF_TOV`, `OPP_PTS_2ND_CHANCE`, `OPP_PTS_FB`, `OPP_PTS_PAINT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PTS_OFF_TOV_RANK`, `PTS_2ND_CHANCE_RANK`, `PTS_FB_RANK`, `PTS_PAINT_RANK`, `OPP_PTS_OFF_TOV_RANK`, `OPP_PTS_2ND_CHANCE_RANK`, `OPP_PTS_FB_RANK`, `OPP_PTS_PAINT_RANK`

**Four Factors**

- OverallTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `SEASON_YEAR`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `EFG_PCT`, `FTA_RATE`, `TM_TOV_PCT`, `OREB_PCT`, `OPP_EFG_PCT`, `OPP_FTA_RATE`, `OPP_TOV_PCT`, `OPP_OREB_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `EFG_PCT_RANK`, `FTA_RATE_RANK`, `TM_TOV_PCT_RANK`, `OREB_PCT_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FTA_RATE_RANK`, `OPP_TOV_PCT_RANK`, `OPP_OREB_PCT_RANK`
- LocationTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `TEAM_GAME_LOCATION`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `EFG_PCT`, `FTA_RATE`, `TM_TOV_PCT`, `OREB_PCT`, `OPP_EFG_PCT`, `OPP_FTA_RATE`, `OPP_TOV_PCT`, `OPP_OREB_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `EFG_PCT_RANK`, `FTA_RATE_RANK`, `TM_TOV_PCT_RANK`, `OREB_PCT_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FTA_RATE_RANK`, `OPP_TOV_PCT_RANK`, `OPP_OREB_PCT_RANK`
- WinsLossesTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `GAME_RESULT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `EFG_PCT`, `FTA_RATE`, `TM_TOV_PCT`, `OREB_PCT`, `OPP_EFG_PCT`, `OPP_FTA_RATE`, `OPP_TOV_PCT`, `OPP_OREB_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `EFG_PCT_RANK`, `FTA_RATE_RANK`, `TM_TOV_PCT_RANK`, `OREB_PCT_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FTA_RATE_RANK`, `OPP_TOV_PCT_RANK`, `OPP_OREB_PCT_RANK`
- MonthTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `SEASON_MONTH_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `EFG_PCT`, `FTA_RATE`, `TM_TOV_PCT`, `OREB_PCT`, `OPP_EFG_PCT`, `OPP_FTA_RATE`, `OPP_TOV_PCT`, `OPP_OREB_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `EFG_PCT_RANK`, `FTA_RATE_RANK`, `TM_TOV_PCT_RANK`, `OREB_PCT_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FTA_RATE_RANK`, `OPP_TOV_PCT_RANK`, `OPP_OREB_PCT_RANK`
- PrePostAllStarTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `SEASON_SEGMENT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `EFG_PCT`, `FTA_RATE`, `TM_TOV_PCT`, `OREB_PCT`, `OPP_EFG_PCT`, `OPP_FTA_RATE`, `OPP_TOV_PCT`, `OPP_OREB_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `EFG_PCT_RANK`, `FTA_RATE_RANK`, `TM_TOV_PCT_RANK`, `OREB_PCT_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FTA_RATE_RANK`, `OPP_TOV_PCT_RANK`, `OPP_OREB_PCT_RANK`
- DaysRestTeamDashboard (29): `GROUP_SET`, `GROUP_VALUE`, `TEAM_DAYS_REST_RANGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `EFG_PCT`, `FTA_RATE`, `TM_TOV_PCT`, `OREB_PCT`, `OPP_EFG_PCT`, `OPP_FTA_RATE`, `OPP_TOV_PCT`, `OPP_OREB_PCT`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `EFG_PCT_RANK`, `FTA_RATE_RANK`, `TM_TOV_PCT_RANK`, `OREB_PCT_RANK`, `OPP_EFG_PCT_RANK`, `OPP_FTA_RATE_RANK`, `OPP_TOV_PCT_RANK`, `OPP_OREB_PCT_RANK`

**Scoring**

- OverallTeamDashboard (43): `GROUP_SET`, `GROUP_VALUE`, `SEASON_YEAR`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`
- LocationTeamDashboard (43): `GROUP_SET`, `GROUP_VALUE`, `TEAM_GAME_LOCATION`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`
- WinsLossesTeamDashboard (43): `GROUP_SET`, `GROUP_VALUE`, `GAME_RESULT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`
- MonthTeamDashboard (43): `GROUP_SET`, `GROUP_VALUE`, `SEASON_MONTH_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`
- PrePostAllStarTeamDashboard (43): `GROUP_SET`, `GROUP_VALUE`, `SEASON_SEGMENT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`
- DaysRestTeamDashboard (43): `GROUP_SET`, `GROUP_VALUE`, `TEAM_DAYS_REST_RANGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `PCT_FGA_2PT`, `PCT_FGA_3PT`, `PCT_PTS_2PT`, `PCT_PTS_2PT_MR`, `PCT_PTS_3PT`, `PCT_PTS_FB`, `PCT_PTS_FT`, `PCT_PTS_OFF_TOV`, `PCT_PTS_PAINT`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `PCT_FGA_2PT_RANK`, `PCT_FGA_3PT_RANK`, `PCT_PTS_2PT_RANK`, `PCT_PTS_2PT_MR_RANK`, `PCT_PTS_3PT_RANK`, `PCT_PTS_FB_RANK`, `PCT_PTS_FT_RANK`, `PCT_PTS_OFF_TOV_RANK`, `PCT_PTS_PAINT_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`

**Opponent**

- OverallTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `SEASON_YEAR`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OPP_FGM_RANK`, `OPP_FGA_RANK`, `OPP_FG_PCT_RANK`, `OPP_FG3M_RANK`, `OPP_FG3A_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FTM_RANK`, `OPP_FTA_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_RANK`, `OPP_DREB_RANK`, `OPP_REB_RANK`, `OPP_AST_RANK`, `OPP_TOV_RANK`, `OPP_STL_RANK`, `OPP_BLK_RANK`, `OPP_BLKA_RANK`, `OPP_PF_RANK`, `OPP_PFD1`, `OPP_PTS_RANK`, `PLUS_MINUS_RANK`
- LocationTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `TEAM_GAME_LOCATION`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OPP_FGM_RANK`, `OPP_FGA_RANK`, `OPP_FG_PCT_RANK`, `OPP_FG3M_RANK`, `OPP_FG3A_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FTM_RANK`, `OPP_FTA_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_RANK`, `OPP_DREB_RANK`, `OPP_REB_RANK`, `OPP_AST_RANK`, `OPP_TOV_RANK`, `OPP_STL_RANK`, `OPP_BLK_RANK`, `OPP_BLKA_RANK`, `OPP_PF_RANK`, `OPP_PFD1`, `OPP_PTS_RANK`, `PLUS_MINUS_RANK`
- WinsLossesTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `GAME_RESULT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OPP_FGM_RANK`, `OPP_FGA_RANK`, `OPP_FG_PCT_RANK`, `OPP_FG3M_RANK`, `OPP_FG3A_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FTM_RANK`, `OPP_FTA_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_RANK`, `OPP_DREB_RANK`, `OPP_REB_RANK`, `OPP_AST_RANK`, `OPP_TOV_RANK`, `OPP_STL_RANK`, `OPP_BLK_RANK`, `OPP_BLKA_RANK`, `OPP_PF_RANK`, `OPP_PFD1`, `OPP_PTS_RANK`, `PLUS_MINUS_RANK`
- MonthTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `SEASON_MONTH_NAME`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OPP_FGM_RANK`, `OPP_FGA_RANK`, `OPP_FG_PCT_RANK`, `OPP_FG3M_RANK`, `OPP_FG3A_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FTM_RANK`, `OPP_FTA_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_RANK`, `OPP_DREB_RANK`, `OPP_REB_RANK`, `OPP_AST_RANK`, `OPP_TOV_RANK`, `OPP_STL_RANK`, `OPP_BLK_RANK`, `OPP_BLKA_RANK`, `OPP_PF_RANK`, `OPP_PFD1`, `OPP_PTS_RANK`, `PLUS_MINUS_RANK`
- PrePostAllStarTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `SEASON_SEGMENT`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OPP_FGM_RANK`, `OPP_FGA_RANK`, `OPP_FG_PCT_RANK`, `OPP_FG3M_RANK`, `OPP_FG3A_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FTM_RANK`, `OPP_FTA_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_RANK`, `OPP_DREB_RANK`, `OPP_REB_RANK`, `OPP_AST_RANK`, `OPP_TOV_RANK`, `OPP_STL_RANK`, `OPP_BLK_RANK`, `OPP_BLKA_RANK`, `OPP_PF_RANK`, `OPP_PFD1`, `OPP_PTS_RANK`, `PLUS_MINUS_RANK`
- DaysRestTeamDashboard (55): `GROUP_SET`, `GROUP_VALUE`, `TEAM_DAYS_REST_RANGE`, `GP`, `W`, `L`, `W_PCT`, `MIN`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`, `PLUS_MINUS`, `GP_RANK`, `W_RANK`, `L_RANK`, `W_PCT_RANK`, `MIN_RANK`, `OPP_FGM_RANK`, `OPP_FGA_RANK`, `OPP_FG_PCT_RANK`, `OPP_FG3M_RANK`, `OPP_FG3A_RANK`, `OPP_FG3_PCT_RANK`, `OPP_FTM_RANK`, `OPP_FTA_RANK`, `OPP_FT_PCT_RANK`, `OPP_OREB_RANK`, `OPP_DREB_RANK`, `OPP_REB_RANK`, `OPP_AST_RANK`, `OPP_TOV_RANK`, `OPP_STL_RANK`, `OPP_BLK_RANK`, `OPP_BLKA_RANK`, `OPP_PF_RANK`, `OPP_PFD1`, `OPP_PTS_RANK`, `PLUS_MINUS_RANK`

### TeamDashboardByShootingSplits

**Base, Advanced, Misc, Four Factors, Scoring, Opponent, Usage, Defense**

- OverallTeamDashboard, Shot5FTTeamDashboard, Shot8FTTeamDashboard, ShotAreaTeamDashboard, AssitedShotTeamDashboard, ShotTypeTeamDashboard (30): `GROUP_SET`, `GROUP_VALUE`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `EFG_PCT`, `BLKA`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `EFG_PCT_RANK`, `BLKA_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`
- AssistedBy (31): `GROUP_SET`, `PLAYER_ID`, `PLAYER_NAME`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `EFG_PCT`, `BLKA`, `PCT_AST_2PM`, `PCT_UAST_2PM`, `PCT_AST_3PM`, `PCT_UAST_3PM`, `PCT_AST_FGM`, `PCT_UAST_FGM`, `FGM_RANK`, `FGA_RANK`, `FG_PCT_RANK`, `FG3M_RANK`, `FG3A_RANK`, `FG3_PCT_RANK`, `EFG_PCT_RANK`, `BLKA_RANK`, `PCT_AST_2PM_RANK`, `PCT_UAST_2PM_RANK`, `PCT_AST_3PM_RANK`, `PCT_UAST_3PM_RANK`, `PCT_AST_FGM_RANK`, `PCT_UAST_FGM_RANK`

### TeamAndPlayersVsPlayers

_Columns from the package's `expected_data`; the live request failed._

**default (expected_data)**

- PlayersVsPlayers, TeamVsPlayers, TeamVsPlayersOff (25): `GROUP_SET`, `TITLE_DESCRIPTION`, `DESCRIPTION`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`
- TeamPlayersVsPlayersOff, TeamPlayersVsPlayersOn (26): `GROUP_SET`, `TITLE_DESCRIPTION`, `PLAYER_ID`, `PLAYER_NAME`, `MIN`, `FGM`, `FGA`, `FG_PCT`, `FG3M`, `FG3A`, `FG3_PCT`, `FTM`, `FTA`, `FT_PCT`, `OREB`, `DREB`, `REB`, `AST`, `TOV`, `STL`, `BLK`, `BLKA`, `PF`, `PFD`, `PTS`, `PLUS_MINUS`

### LeagueDashPtStats

**Player / Defense**

- LeagueDashPtStats (14): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `STL`, `BLK`, `DREB`, `DEF_RIM_FGM`, `DEF_RIM_FGA`, `DEF_RIM_FG_PCT`

**Player / SpeedDistance**

- LeagueDashPtStats (15): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `DIST_FEET`, `DIST_MILES`, `DIST_MILES_OFF`, `DIST_MILES_DEF`, `AVG_SPEED`, `AVG_SPEED_OFF`, `AVG_SPEED_DEF`

**Player / Rebounding**

- LeagueDashPtStats (35): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `OREB`, `OREB_CONTEST`, `OREB_UNCONTEST`, `OREB_CONTEST_PCT`, `OREB_CHANCES`, `OREB_CHANCE_PCT`, `OREB_CHANCE_DEFER`, `OREB_CHANCE_PCT_ADJ`, `AVG_OREB_DIST`, `DREB`, `DREB_CONTEST`, `DREB_UNCONTEST`, `DREB_CONTEST_PCT`, `DREB_CHANCES`, `DREB_CHANCE_PCT`, `DREB_CHANCE_DEFER`, `DREB_CHANCE_PCT_ADJ`, `AVG_DREB_DIST`, `REB`, `REB_CONTEST`, `REB_UNCONTEST`, `REB_CONTEST_PCT`, `REB_CHANCES`, `REB_CHANCE_PCT`, `REB_CHANCE_DEFER`, `REB_CHANCE_PCT_ADJ`, `AVG_REB_DIST`

**Player / Possessions**

- LeagueDashPtStats (21): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `POINTS`, `TOUCHES`, `FRONT_CT_TOUCHES`, `TIME_OF_POSS`, `AVG_SEC_PER_TOUCH`, `AVG_DRIB_PER_TOUCH`, `PTS_PER_TOUCH`, `ELBOW_TOUCHES`, `POST_TOUCHES`, `PAINT_TOUCHES`, `PTS_PER_ELBOW_TOUCH`, `PTS_PER_POST_TOUCH`, `PTS_PER_PAINT_TOUCH`

**Player / CatchShoot**

- LeagueDashPtStats (16): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `CATCH_SHOOT_FGM`, `CATCH_SHOOT_FGA`, `CATCH_SHOOT_FG_PCT`, `CATCH_SHOOT_PTS`, `CATCH_SHOOT_FG3M`, `CATCH_SHOOT_FG3A`, `CATCH_SHOOT_FG3_PCT`, `CATCH_SHOOT_EFG_PCT`

**Player / PullUpShot**

- LeagueDashPtStats (16): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `PULL_UP_FGM`, `PULL_UP_FGA`, `PULL_UP_FG_PCT`, `PULL_UP_PTS`, `PULL_UP_FG3M`, `PULL_UP_FG3A`, `PULL_UP_FG3_PCT`, `PULL_UP_EFG_PCT`

**Player / Drives**

- LeagueDashPtStats (25): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `DRIVES`, `DRIVE_FGM`, `DRIVE_FGA`, `DRIVE_FG_PCT`, `DRIVE_FTM`, `DRIVE_FTA`, `DRIVE_FT_PCT`, `DRIVE_PTS`, `DRIVE_PTS_PCT`, `DRIVE_PASSES`, `DRIVE_PASSES_PCT`, `DRIVE_AST`, `DRIVE_AST_PCT`, `DRIVE_TOV`, `DRIVE_TOV_PCT`, `DRIVE_PF`, `DRIVE_PF_PCT`

**Player / Passing**

- LeagueDashPtStats (18): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `PASSES_MADE`, `PASSES_RECEIVED`, `AST`, `FT_AST`, `SECONDARY_AST`, `POTENTIAL_AST`, `AST_PTS_CREATED`, `AST_ADJ`, `AST_TO_PASS_PCT`, `AST_TO_PASS_PCT_ADJ`

**Player / ElbowTouch**

- LeagueDashPtStats (26): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `TOUCHES`, `ELBOW_TOUCHES`, `ELBOW_TOUCH_FGM`, `ELBOW_TOUCH_FGA`, `ELBOW_TOUCH_FG_PCT`, `ELBOW_TOUCH_FTM`, `ELBOW_TOUCH_FTA`, `ELBOW_TOUCH_FT_PCT`, `ELBOW_TOUCH_PTS`, `ELBOW_TOUCH_PTS_PCT`, `ELBOW_TOUCH_PASSES`, `ELBOW_TOUCH_PASSES_PCT`, `ELBOW_TOUCH_AST`, `ELBOW_TOUCH_AST_PCT`, `ELBOW_TOUCH_TOV`, `ELBOW_TOUCH_TOV_PCT`, `ELBOW_TOUCH_FOULS`, `ELBOW_TOUCH_FOULS_PCT`

**Player / PostTouch**

- LeagueDashPtStats (26): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `TOUCHES`, `POST_TOUCHES`, `POST_TOUCH_FGM`, `POST_TOUCH_FGA`, `POST_TOUCH_FG_PCT`, `POST_TOUCH_FTM`, `POST_TOUCH_FTA`, `POST_TOUCH_FT_PCT`, `POST_TOUCH_PTS`, `POST_TOUCH_PTS_PCT`, `POST_TOUCH_PASSES`, `POST_TOUCH_PASSES_PCT`, `POST_TOUCH_AST`, `POST_TOUCH_AST_PCT`, `POST_TOUCH_TOV`, `POST_TOUCH_TOV_PCT`, `POST_TOUCH_FOULS`, `POST_TOUCH_FOULS_PCT`

**Player / PaintTouch**

- LeagueDashPtStats (26): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `TOUCHES`, `PAINT_TOUCHES`, `PAINT_TOUCH_FGM`, `PAINT_TOUCH_FGA`, `PAINT_TOUCH_FG_PCT`, `PAINT_TOUCH_FTM`, `PAINT_TOUCH_FTA`, `PAINT_TOUCH_FT_PCT`, `PAINT_TOUCH_PTS`, `PAINT_TOUCH_PTS_PCT`, `PAINT_TOUCH_PASSES`, `PAINT_TOUCH_PASSES_PCT`, `PAINT_TOUCH_AST`, `PAINT_TOUCH_AST_PCT`, `PAINT_TOUCH_TOV`, `PAINT_TOUCH_TOV_PCT`, `PAINT_TOUCH_FOULS`, `PAINT_TOUCH_FOULS_PCT`

**Player / Efficiency**

- LeagueDashPtStats (22): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `GP`, `W`, `L`, `MIN`, `POINTS`, `DRIVE_PTS`, `DRIVE_FG_PCT`, `CATCH_SHOOT_PTS`, `CATCH_SHOOT_FG_PCT`, `PULL_UP_PTS`, `PULL_UP_FG_PCT`, `PAINT_TOUCH_PTS`, `PAINT_TOUCH_FG_PCT`, `POST_TOUCH_PTS`, `POST_TOUCH_FG_PCT`, `ELBOW_TOUCH_PTS`, `ELBOW_TOUCH_FG_PCT`, `EFF_FG_PCT`

**Team / Defense**

- LeagueDashPtStats (13): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `STL`, `BLK`, `DREB`, `DEF_RIM_FGM`, `DEF_RIM_FGA`, `DEF_RIM_FG_PCT`

**Team / SpeedDistance**

- LeagueDashPtStats (14): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `DIST_FEET`, `DIST_MILES`, `DIST_MILES_OFF`, `DIST_MILES_DEF`, `AVG_SPEED`, `AVG_SPEED_OFF`, `AVG_SPEED_DEF`

**Team / Rebounding**

- LeagueDashPtStats (34): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `OREB`, `OREB_CONTEST`, `OREB_UNCONTEST`, `OREB_CONTEST_PCT`, `OREB_CHANCES`, `OREB_CHANCE_PCT`, `OREB_CHANCE_DEFER`, `OREB_CHANCE_PCT_ADJ`, `AVG_OREB_DIST`, `DREB`, `DREB_CONTEST`, `DREB_UNCONTEST`, `DREB_CONTEST_PCT`, `DREB_CHANCES`, `DREB_CHANCE_PCT`, `DREB_CHANCE_DEFER`, `DREB_CHANCE_PCT_ADJ`, `AVG_DREB_DIST`, `REB`, `REB_CONTEST`, `REB_UNCONTEST`, `REB_CONTEST_PCT`, `REB_CHANCES`, `REB_CHANCE_PCT`, `REB_CHANCE_DEFER`, `REB_CHANCE_PCT_ADJ`, `AVG_REB_DIST`

**Team / Possessions**

- LeagueDashPtStats (20): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `POINTS`, `TOUCHES`, `FRONT_CT_TOUCHES`, `TIME_OF_POSS`, `AVG_SEC_PER_TOUCH`, `AVG_DRIB_PER_TOUCH`, `PTS_PER_TOUCH`, `ELBOW_TOUCHES`, `POST_TOUCHES`, `PAINT_TOUCHES`, `PTS_PER_ELBOW_TOUCH`, `PTS_PER_POST_TOUCH`, `PTS_PER_PAINT_TOUCH`

**Team / CatchShoot**

- LeagueDashPtStats (15): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `CATCH_SHOOT_FGM`, `CATCH_SHOOT_FGA`, `CATCH_SHOOT_FG_PCT`, `CATCH_SHOOT_PTS`, `CATCH_SHOOT_FG3M`, `CATCH_SHOOT_FG3A`, `CATCH_SHOOT_FG3_PCT`, `CATCH_SHOOT_EFG_PCT`

**Team / PullUpShot**

- LeagueDashPtStats (15): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `PULL_UP_FGM`, `PULL_UP_FGA`, `PULL_UP_FG_PCT`, `PULL_UP_PTS`, `PULL_UP_FG3M`, `PULL_UP_FG3A`, `PULL_UP_FG3_PCT`, `PULL_UP_EFG_PCT`

**Team / Drives**

- LeagueDashPtStats (24): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `DRIVES`, `DRIVE_FGM`, `DRIVE_FGA`, `DRIVE_FG_PCT`, `DRIVE_FTM`, `DRIVE_FTA`, `DRIVE_FT_PCT`, `DRIVE_PTS`, `DRIVE_PTS_PCT`, `DRIVE_PASSES`, `DRIVE_PASSES_PCT`, `DRIVE_AST`, `DRIVE_AST_PCT`, `DRIVE_TOV`, `DRIVE_TOV_PCT`, `DRIVE_PF`, `DRIVE_PF_PCT`

**Team / Passing**

- LeagueDashPtStats (17): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `PASSES_MADE`, `PASSES_RECEIVED`, `AST`, `FT_AST`, `SECONDARY_AST`, `POTENTIAL_AST`, `AST_PTS_CREATED`, `AST_ADJ`, `AST_TO_PASS_PCT`, `AST_TO_PASS_PCT_ADJ`

**Team / ElbowTouch**

- LeagueDashPtStats (25): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `TOUCHES`, `ELBOW_TOUCHES`, `ELBOW_TOUCH_FGM`, `ELBOW_TOUCH_FGA`, `ELBOW_TOUCH_FG_PCT`, `ELBOW_TOUCH_FTM`, `ELBOW_TOUCH_FTA`, `ELBOW_TOUCH_FT_PCT`, `ELBOW_TOUCH_PTS`, `ELBOW_TOUCH_PTS_PCT`, `ELBOW_TOUCH_PASSES`, `ELBOW_TOUCH_PASSES_PCT`, `ELBOW_TOUCH_AST`, `ELBOW_TOUCH_AST_PCT`, `ELBOW_TOUCH_TOV`, `ELBOW_TOUCH_TOV_PCT`, `ELBOW_TOUCH_FOULS`, `ELBOW_TOUCH_FOULS_PCT`

**Team / PostTouch**

- LeagueDashPtStats (25): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `TOUCHES`, `POST_TOUCHES`, `POST_TOUCH_FGM`, `POST_TOUCH_FGA`, `POST_TOUCH_FG_PCT`, `POST_TOUCH_FTM`, `POST_TOUCH_FTA`, `POST_TOUCH_FT_PCT`, `POST_TOUCH_PTS`, `POST_TOUCH_PTS_PCT`, `POST_TOUCH_PASSES`, `POST_TOUCH_PASSES_PCT`, `POST_TOUCH_AST`, `POST_TOUCH_AST_PCT`, `POST_TOUCH_TOV`, `POST_TOUCH_TOV_PCT`, `POST_TOUCH_FOULS`, `POST_TOUCH_FOULS_PCT`

**Team / PaintTouch**

- LeagueDashPtStats (25): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `TOUCHES`, `PAINT_TOUCHES`, `PAINT_TOUCH_FGM`, `PAINT_TOUCH_FGA`, `PAINT_TOUCH_FG_PCT`, `PAINT_TOUCH_FTM`, `PAINT_TOUCH_FTA`, `PAINT_TOUCH_FT_PCT`, `PAINT_TOUCH_PTS`, `PAINT_TOUCH_PTS_PCT`, `PAINT_TOUCH_PASSES`, `PAINT_TOUCH_PASSES_PCT`, `PAINT_TOUCH_AST`, `PAINT_TOUCH_AST_PCT`, `PAINT_TOUCH_TOV`, `PAINT_TOUCH_TOV_PCT`, `PAINT_TOUCH_FOULS`, `PAINT_TOUCH_FOULS_PCT`

**Team / Efficiency**

- LeagueDashPtStats (21): `TEAM_ID`, `TEAM_ABBREVIATION`, `TEAM_NAME`, `GP`, `W`, `L`, `MIN`, `POINTS`, `DRIVE_PTS`, `DRIVE_FG_PCT`, `CATCH_SHOOT_PTS`, `CATCH_SHOOT_FG_PCT`, `PULL_UP_PTS`, `PULL_UP_FG_PCT`, `PAINT_TOUCH_PTS`, `PAINT_TOUCH_FG_PCT`, `POST_TOUCH_PTS`, `POST_TOUCH_FG_PCT`, `ELBOW_TOUCH_PTS`, `ELBOW_TOUCH_FG_PCT`, `EFF_FG_PCT`

### LeagueDashPtDefend

**Overall**

- LeagueDashPTDefend (14): `CLOSE_DEF_PERSON_ID`, `PLAYER_NAME`, `PLAYER_LAST_TEAM_ID`, `PLAYER_LAST_TEAM_ABBREVIATION`, `PLAYER_POSITION`, `AGE`, `GP`, `G`, `FREQ`, `D_FGM`, `D_FGA`, `D_FG_PCT`, `NORMAL_FG_PCT`, `PCT_PLUSMINUS`

**3 Pointers**

- LeagueDashPTDefend (14): `CLOSE_DEF_PERSON_ID`, `PLAYER_NAME`, `PLAYER_LAST_TEAM_ID`, `PLAYER_LAST_TEAM_ABBREVIATION`, `PLAYER_POSITION`, `AGE`, `GP`, `G`, `FREQ`, `FG3M`, `FG3A`, `FG3_PCT`, `NS_FG3_PCT`, `PLUSMINUS`

**2 Pointers**

- LeagueDashPTDefend (14): `CLOSE_DEF_PERSON_ID`, `PLAYER_NAME`, `PLAYER_LAST_TEAM_ID`, `PLAYER_LAST_TEAM_ABBREVIATION`, `PLAYER_POSITION`, `AGE`, `GP`, `G`, `FREQ`, `FG2M`, `FG2A`, `FG2_PCT`, `NS_FG2_PCT`, `PLUSMINUS`

**Less Than 6Ft**

- LeagueDashPTDefend (14): `CLOSE_DEF_PERSON_ID`, `PLAYER_NAME`, `PLAYER_LAST_TEAM_ID`, `PLAYER_LAST_TEAM_ABBREVIATION`, `PLAYER_POSITION`, `AGE`, `GP`, `G`, `FREQ`, `FGM_LT_06`, `FGA_LT_06`, `LT_06_PCT`, `NS_LT_06_PCT`, `PLUSMINUS`

**Less Than 10Ft**

- LeagueDashPTDefend (14): `CLOSE_DEF_PERSON_ID`, `PLAYER_NAME`, `PLAYER_LAST_TEAM_ID`, `PLAYER_LAST_TEAM_ABBREVIATION`, `PLAYER_POSITION`, `AGE`, `GP`, `G`, `FREQ`, `FGM_LT_10`, `FGA_LT_10`, `LT_10_PCT`, `NS_LT_10_PCT`, `PLUSMINUS`

**Greater Than 15Ft**

- LeagueDashPTDefend (14): `CLOSE_DEF_PERSON_ID`, `PLAYER_NAME`, `PLAYER_LAST_TEAM_ID`, `PLAYER_LAST_TEAM_ABBREVIATION`, `PLAYER_POSITION`, `AGE`, `GP`, `G`, `FREQ`, `FGM_GT_15`, `FGA_GT_15`, `GT_15_PCT`, `NS_GT_15_PCT`, `PLUSMINUS`

### LeagueDashPtTeamDefend

**Overall**

- LeagueDashPtTeamDefend (11): `TEAM_ID`, `TEAM_NAME`, `TEAM_ABBREVIATION`, `GP`, `G`, `FREQ`, `D_FGM`, `D_FGA`, `D_FG_PCT`, `NORMAL_FG_PCT`, `PCT_PLUSMINUS`

**3 Pointers**

- LeagueDashPtTeamDefend (11): `TEAM_ID`, `TEAM_NAME`, `TEAM_ABBREVIATION`, `GP`, `G`, `FREQ`, `FG3M`, `FG3A`, `FG3_PCT`, `NS_FG3_PCT`, `PLUSMINUS`

**2 Pointers**

- LeagueDashPtTeamDefend (11): `TEAM_ID`, `TEAM_NAME`, `TEAM_ABBREVIATION`, `GP`, `G`, `FREQ`, `FG2M`, `FG2A`, `FG2_PCT`, `NS_FG2_PCT`, `PLUSMINUS`

**Less Than 6Ft**

- LeagueDashPtTeamDefend (11): `TEAM_ID`, `TEAM_NAME`, `TEAM_ABBREVIATION`, `GP`, `G`, `FREQ`, `FGM_LT_06`, `FGA_LT_06`, `LT_06_PCT`, `NS_LT_06_PCT`, `PLUSMINUS`

**Less Than 10Ft**

- LeagueDashPtTeamDefend (11): `TEAM_ID`, `TEAM_NAME`, `TEAM_ABBREVIATION`, `GP`, `G`, `FREQ`, `FGM_LT_10`, `FGA_LT_10`, `LT_10_PCT`, `NS_LT_10_PCT`, `PLUSMINUS`

**Greater Than 15Ft**

- LeagueDashPtTeamDefend (11): `TEAM_ID`, `TEAM_NAME`, `TEAM_ABBREVIATION`, `GP`, `G`, `FREQ`, `FGM_GT_15`, `FGA_GT_15`, `GT_15_PCT`, `NS_GT_15_PCT`, `PLUSMINUS`

### LeagueDashTeamPtShot

**default**

- LeagueDashPTShots (18): `TEAM_ID`, `TEAM_NAME`, `TEAM_ABBREVIATION`, `GP`, `G`, `FGA_FREQUENCY`, `FGM`, `FGA`, `FG_PCT`, `EFG_PCT`, `FG2A_FREQUENCY`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3A_FREQUENCY`, `FG3M`, `FG3A`, `FG3_PCT`

### PlayerDashPtPass

**default**

- PassesMade (21): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `TEAM_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `PASS_TYPE`, `G`, `PASS_TO`, `PASS_TEAMMATE_PLAYER_ID`, `FREQUENCY`, `PASS`, `AST`, `FGM`, `FGA`, `FG_PCT`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3M`, `FG3A`, `FG3_PCT`
- PassesReceived (21): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `TEAM_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `PASS_TYPE`, `G`, `PASS_FROM`, `PASS_TEAMMATE_PLAYER_ID`, `FREQUENCY`, `PASS`, `AST`, `FGM`, `FGA`, `FG_PCT`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3M`, `FG3A`, `FG3_PCT`

### PlayerDashPtReb

**default**

- OverallRebounding (16): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `G`, `OVERALL`, `REB_FREQUENCY`, `OREB`, `DREB`, `REB`, `C_OREB`, `C_DREB`, `C_REB`, `C_REB_PCT`, `UC_OREB`, `UC_DREB`, `UC_REB`, `UC_REB_PCT`
- ShotTypeRebounding (17): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `G`, `SHOT_TYPE_RANGE`, `REB_FREQUENCY`, `OREB`, `DREB`, `REB`, `C_OREB`, `C_DREB`, `C_REB`, `C_REB_PCT`, `UC_OREB`, `UC_DREB`, `UC_REB`, `UC_REB_PCT`
- NumContestedRebounding (17): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `G`, `REB_NUM_CONTESTING_RANGE`, `REB_FREQUENCY`, `OREB`, `DREB`, `REB`, `C_OREB`, `C_DREB`, `C_REB`, `C_REB_PCT`, `UC_OREB`, `UC_DREB`, `UC_REB`, `UC_REB_PCT`
- ShotDistanceRebounding (17): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `G`, `SHOT_DIST_RANGE`, `REB_FREQUENCY`, `OREB`, `DREB`, `REB`, `C_OREB`, `C_DREB`, `C_REB`, `C_REB_PCT`, `UC_OREB`, `UC_DREB`, `UC_REB`, `UC_REB_PCT`
- RebDistanceRebounding (17): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `G`, `REB_DIST_RANGE`, `REB_FREQUENCY`, `OREB`, `DREB`, `REB`, `C_OREB`, `C_DREB`, `C_REB`, `C_REB_PCT`, `UC_OREB`, `UC_DREB`, `UC_REB`, `UC_REB_PCT`

### PlayerDashPtShotDefend

_Columns from the package's `expected_data`; the live request failed._

**default (expected_data)**

- DefendingShots (10): `CLOSE_DEF_PERSON_ID`, `GP`, `G`, `DEFENSE_CATEGORY`, `FREQ`, `D_FGM`, `D_FGA`, `D_FG_PCT`, `NORMAL_FG_PCT`, `PCT_PLUSMINUS`

### PlayerDashPtShots

**default**

- Overall, GeneralShooting (19): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `GP`, `G`, `SHOT_TYPE`, `FGA_FREQUENCY`, `FGM`, `FGA`, `FG_PCT`, `EFG_PCT`, `FG2A_FREQUENCY`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3A_FREQUENCY`, `FG3M`, `FG3A`, `FG3_PCT`
- ShotClockShooting (19): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `GP`, `G`, `SHOT_CLOCK_RANGE`, `FGA_FREQUENCY`, `FGM`, `FGA`, `FG_PCT`, `EFG_PCT`, `FG2A_FREQUENCY`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3A_FREQUENCY`, `FG3M`, `FG3A`, `FG3_PCT`
- DribbleShooting (19): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `GP`, `G`, `DRIBBLE_RANGE`, `FGA_FREQUENCY`, `FGM`, `FGA`, `FG_PCT`, `EFG_PCT`, `FG2A_FREQUENCY`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3A_FREQUENCY`, `FG3M`, `FG3A`, `FG3_PCT`
- ClosestDefenderShooting, ClosestDefender10ftPlusShooting (19): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `GP`, `G`, `CLOSE_DEF_DIST_RANGE`, `FGA_FREQUENCY`, `FGM`, `FGA`, `FG_PCT`, `EFG_PCT`, `FG2A_FREQUENCY`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3A_FREQUENCY`, `FG3M`, `FG3A`, `FG3_PCT`
- TouchTimeShooting (19): `PLAYER_ID`, `PLAYER_NAME_LAST_FIRST`, `SORT_ORDER`, `GP`, `G`, `TOUCH_TIME_RANGE`, `FGA_FREQUENCY`, `FGM`, `FGA`, `FG_PCT`, `EFG_PCT`, `FG2A_FREQUENCY`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3A_FREQUENCY`, `FG3M`, `FG3A`, `FG3_PCT`

### LeagueDashPlayerShotLocations

**By Zone / Base**

- ShotLocations (30): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `NICKNAME`, `Restricted Area::FGM`, `Restricted Area::FGA`, `Restricted Area::FG_PCT`, `In The Paint (Non-RA)::FGM`, `In The Paint (Non-RA)::FGA`, `In The Paint (Non-RA)::FG_PCT`, `Mid-Range::FGM`, `Mid-Range::FGA`, `Mid-Range::FG_PCT`, `Left Corner 3::FGM`, `Left Corner 3::FGA`, `Left Corner 3::FG_PCT`, `Right Corner 3::FGM`, `Right Corner 3::FGA`, `Right Corner 3::FG_PCT`, `Above the Break 3::FGM`, `Above the Break 3::FGA`, `Above the Break 3::FG_PCT`, `Backcourt::FGM`, `Backcourt::FGA`, `Backcourt::FG_PCT`, `Corner 3::FGM`, `Corner 3::FGA`, `Corner 3::FG_PCT`

**By Zone / Opponent**

- ShotLocations (30): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `NICKNAME`, `Restricted Area::OPP_FGM`, `Restricted Area::OPP_FGA`, `Restricted Area::OPP_FG_PCT`, `In The Paint (Non-RA)::OPP_FGM`, `In The Paint (Non-RA)::OPP_FGA`, `In The Paint (Non-RA)::OPP_FG_PCT`, `Mid-Range::OPP_FGM`, `Mid-Range::OPP_FGA`, `Mid-Range::OPP_FG_PCT`, `Left Corner 3::OPP_FGM`, `Left Corner 3::OPP_FGA`, `Left Corner 3::OPP_FG_PCT`, `Right Corner 3::OPP_FGM`, `Right Corner 3::OPP_FGA`, `Right Corner 3::OPP_FG_PCT`, `Above the Break 3::OPP_FGM`, `Above the Break 3::OPP_FGA`, `Above the Break 3::OPP_FG_PCT`, `Backcourt::OPP_FGM`, `Backcourt::OPP_FGA`, `Backcourt::OPP_FG_PCT`, `Corner 3::OPP_FGM`, `Corner 3::OPP_FGA`, `Corner 3::OPP_FG_PCT`

**5ft Range / Base**

- ShotLocations (33): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `NICKNAME`, `Less Than 5 ft.::FGM`, `Less Than 5 ft.::FGA`, `Less Than 5 ft.::FG_PCT`, `5-9 ft.::FGM`, `5-9 ft.::FGA`, `5-9 ft.::FG_PCT`, `10-14 ft.::FGM`, `10-14 ft.::FGA`, `10-14 ft.::FG_PCT`, `15-19 ft.::FGM`, `15-19 ft.::FGA`, `15-19 ft.::FG_PCT`, `20-24 ft.::FGM`, `20-24 ft.::FGA`, `20-24 ft.::FG_PCT`, `25-29 ft.::FGM`, `25-29 ft.::FGA`, `25-29 ft.::FG_PCT`, `30-34 ft.::FGM`, `30-34 ft.::FGA`, `30-34 ft.::FG_PCT`, `35-39 ft.::FGM`, `35-39 ft.::FGA`, `35-39 ft.::FG_PCT`, `40+ ft.::FGM`, `40+ ft.::FGA`, `40+ ft.::FG_PCT`

**5ft Range / Opponent**

- ShotLocations (33): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `NICKNAME`, `Less Than 5 ft.::OPP_FGM`, `Less Than 5 ft.::OPP_FGA`, `Less Than 5 ft.::OPP_FG_PCT`, `5-9 ft.::OPP_FGM`, `5-9 ft.::OPP_FGA`, `5-9 ft.::OPP_FG_PCT`, `10-14 ft.::OPP_FGM`, `10-14 ft.::OPP_FGA`, `10-14 ft.::OPP_FG_PCT`, `15-19 ft.::OPP_FGM`, `15-19 ft.::OPP_FGA`, `15-19 ft.::OPP_FG_PCT`, `20-24 ft.::OPP_FGM`, `20-24 ft.::OPP_FGA`, `20-24 ft.::OPP_FG_PCT`, `25-29 ft.::OPP_FGM`, `25-29 ft.::OPP_FGA`, `25-29 ft.::OPP_FG_PCT`, `30-34 ft.::OPP_FGM`, `30-34 ft.::OPP_FGA`, `30-34 ft.::OPP_FG_PCT`, `35-39 ft.::OPP_FGM`, `35-39 ft.::OPP_FGA`, `35-39 ft.::OPP_FG_PCT`, `40+ ft.::OPP_FGM`, `40+ ft.::OPP_FGA`, `40+ ft.::OPP_FG_PCT`

**8ft Range / Base**

- ShotLocations (21): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `NICKNAME`, `Less Than 8 ft.::FGM`, `Less Than 8 ft.::FGA`, `Less Than 8 ft.::FG_PCT`, `8-16 ft.::FGM`, `8-16 ft.::FGA`, `8-16 ft.::FG_PCT`, `16-24 ft.::FGM`, `16-24 ft.::FGA`, `16-24 ft.::FG_PCT`, `24+ ft.::FGM`, `24+ ft.::FGA`, `24+ ft.::FG_PCT`, `Back Court Shot::FGM`, `Back Court Shot::FGA`, `Back Court Shot::FG_PCT`

**8ft Range / Opponent**

- ShotLocations (21): `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_ABBREVIATION`, `AGE`, `NICKNAME`, `Less Than 8 ft.::OPP_FGM`, `Less Than 8 ft.::OPP_FGA`, `Less Than 8 ft.::OPP_FG_PCT`, `8-16 ft.::OPP_FGM`, `8-16 ft.::OPP_FGA`, `8-16 ft.::OPP_FG_PCT`, `16-24 ft.::OPP_FGM`, `16-24 ft.::OPP_FGA`, `16-24 ft.::OPP_FG_PCT`, `24+ ft.::OPP_FGM`, `24+ ft.::OPP_FGA`, `24+ ft.::OPP_FG_PCT`, `Back Court Shot::OPP_FGM`, `Back Court Shot::OPP_FGA`, `Back Court Shot::OPP_FG_PCT`

### LeagueDashTeamShotLocations

**By Zone / Base**

- ShotLocations (26): `TEAM_ID`, `TEAM_NAME`, `Restricted Area::FGM`, `Restricted Area::FGA`, `Restricted Area::FG_PCT`, `In The Paint (Non-RA)::FGM`, `In The Paint (Non-RA)::FGA`, `In The Paint (Non-RA)::FG_PCT`, `Mid-Range::FGM`, `Mid-Range::FGA`, `Mid-Range::FG_PCT`, `Left Corner 3::FGM`, `Left Corner 3::FGA`, `Left Corner 3::FG_PCT`, `Right Corner 3::FGM`, `Right Corner 3::FGA`, `Right Corner 3::FG_PCT`, `Above the Break 3::FGM`, `Above the Break 3::FGA`, `Above the Break 3::FG_PCT`, `Backcourt::FGM`, `Backcourt::FGA`, `Backcourt::FG_PCT`, `Corner 3::FGM`, `Corner 3::FGA`, `Corner 3::FG_PCT`

**By Zone / Opponent**

- ShotLocations (26): `TEAM_ID`, `TEAM_NAME`, `Restricted Area::OPP_FGM`, `Restricted Area::OPP_FGA`, `Restricted Area::OPP_FG_PCT`, `In The Paint (Non-RA)::OPP_FGM`, `In The Paint (Non-RA)::OPP_FGA`, `In The Paint (Non-RA)::OPP_FG_PCT`, `Mid-Range::OPP_FGM`, `Mid-Range::OPP_FGA`, `Mid-Range::OPP_FG_PCT`, `Left Corner 3::OPP_FGM`, `Left Corner 3::OPP_FGA`, `Left Corner 3::OPP_FG_PCT`, `Right Corner 3::OPP_FGM`, `Right Corner 3::OPP_FGA`, `Right Corner 3::OPP_FG_PCT`, `Above the Break 3::OPP_FGM`, `Above the Break 3::OPP_FGA`, `Above the Break 3::OPP_FG_PCT`, `Backcourt::OPP_FGM`, `Backcourt::OPP_FGA`, `Backcourt::OPP_FG_PCT`, `Corner 3::OPP_FGM`, `Corner 3::OPP_FGA`, `Corner 3::OPP_FG_PCT`

**5ft Range / Base**

- ShotLocations (29): `TEAM_ID`, `TEAM_NAME`, `Less Than 5 ft.::FGM`, `Less Than 5 ft.::FGA`, `Less Than 5 ft.::FG_PCT`, `5-9 ft.::FGM`, `5-9 ft.::FGA`, `5-9 ft.::FG_PCT`, `10-14 ft.::FGM`, `10-14 ft.::FGA`, `10-14 ft.::FG_PCT`, `15-19 ft.::FGM`, `15-19 ft.::FGA`, `15-19 ft.::FG_PCT`, `20-24 ft.::FGM`, `20-24 ft.::FGA`, `20-24 ft.::FG_PCT`, `25-29 ft.::FGM`, `25-29 ft.::FGA`, `25-29 ft.::FG_PCT`, `30-34 ft.::FGM`, `30-34 ft.::FGA`, `30-34 ft.::FG_PCT`, `35-39 ft.::FGM`, `35-39 ft.::FGA`, `35-39 ft.::FG_PCT`, `40+ ft.::FGM`, `40+ ft.::FGA`, `40+ ft.::FG_PCT`

**5ft Range / Opponent**

- ShotLocations (29): `TEAM_ID`, `TEAM_NAME`, `Less Than 5 ft.::OPP_FGM`, `Less Than 5 ft.::OPP_FGA`, `Less Than 5 ft.::OPP_FG_PCT`, `5-9 ft.::OPP_FGM`, `5-9 ft.::OPP_FGA`, `5-9 ft.::OPP_FG_PCT`, `10-14 ft.::OPP_FGM`, `10-14 ft.::OPP_FGA`, `10-14 ft.::OPP_FG_PCT`, `15-19 ft.::OPP_FGM`, `15-19 ft.::OPP_FGA`, `15-19 ft.::OPP_FG_PCT`, `20-24 ft.::OPP_FGM`, `20-24 ft.::OPP_FGA`, `20-24 ft.::OPP_FG_PCT`, `25-29 ft.::OPP_FGM`, `25-29 ft.::OPP_FGA`, `25-29 ft.::OPP_FG_PCT`, `30-34 ft.::OPP_FGM`, `30-34 ft.::OPP_FGA`, `30-34 ft.::OPP_FG_PCT`, `35-39 ft.::OPP_FGM`, `35-39 ft.::OPP_FGA`, `35-39 ft.::OPP_FG_PCT`, `40+ ft.::OPP_FGM`, `40+ ft.::OPP_FGA`, `40+ ft.::OPP_FG_PCT`

**8ft Range / Base**

- ShotLocations (17): `TEAM_ID`, `TEAM_NAME`, `Less Than 8 ft.::FGM`, `Less Than 8 ft.::FGA`, `Less Than 8 ft.::FG_PCT`, `8-16 ft.::FGM`, `8-16 ft.::FGA`, `8-16 ft.::FG_PCT`, `16-24 ft.::FGM`, `16-24 ft.::FGA`, `16-24 ft.::FG_PCT`, `24+ ft.::FGM`, `24+ ft.::FGA`, `24+ ft.::FG_PCT`, `Back Court Shot::FGM`, `Back Court Shot::FGA`, `Back Court Shot::FG_PCT`

**8ft Range / Opponent**

- ShotLocations (17): `TEAM_ID`, `TEAM_NAME`, `Less Than 8 ft.::OPP_FGM`, `Less Than 8 ft.::OPP_FGA`, `Less Than 8 ft.::OPP_FG_PCT`, `8-16 ft.::OPP_FGM`, `8-16 ft.::OPP_FGA`, `8-16 ft.::OPP_FG_PCT`, `16-24 ft.::OPP_FGM`, `16-24 ft.::OPP_FGA`, `16-24 ft.::OPP_FG_PCT`, `24+ ft.::OPP_FGM`, `24+ ft.::OPP_FGA`, `24+ ft.::OPP_FG_PCT`, `Back Court Shot::OPP_FGM`, `Back Court Shot::OPP_FGA`, `Back Court Shot::OPP_FG_PCT`

### ShotChartDetail

**default**

- Shot_Chart_Detail (24): `GRID_TYPE`, `GAME_ID`, `GAME_EVENT_ID`, `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_NAME`, `PERIOD`, `MINUTES_REMAINING`, `SECONDS_REMAINING`, `EVENT_TYPE`, `ACTION_TYPE`, `SHOT_TYPE`, `SHOT_ZONE_BASIC`, `SHOT_ZONE_AREA`, `SHOT_ZONE_RANGE`, `SHOT_DISTANCE`, `LOC_X`, `LOC_Y`, `SHOT_ATTEMPTED_FLAG`, `SHOT_MADE_FLAG`, `GAME_DATE`, `HTM`, `VTM`
- LeagueAverages (7): `GRID_TYPE`, `SHOT_ZONE_BASIC`, `SHOT_ZONE_AREA`, `SHOT_ZONE_RANGE`, `FGA`, `FGM`, `FG_PCT`

### ShotChartLeagueWide

**default**

- League_Wide (7): `GRID_TYPE`, `SHOT_ZONE_BASIC`, `SHOT_ZONE_AREA`, `SHOT_ZONE_RANGE`, `FGA`, `FGM`, `FG_PCT`

### ShotChartLineupDetail

**default**

- ShotChartLineupDetail (26): `GRID_TYPE`, `GAME_ID`, `GAME_EVENT_ID`, `GROUP_ID`, `GROUP_NAME`, `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_NAME`, `PERIOD`, `MINUTES_REMAINING`, `SECONDS_REMAINING`, `EVENT_TYPE`, `ACTION_TYPE`, `SHOT_TYPE`, `SHOT_ZONE_BASIC`, `SHOT_ZONE_AREA`, `SHOT_ZONE_RANGE`, `SHOT_DISTANCE`, `LOC_X`, `LOC_Y`, `SHOT_ATTEMPTED_FLAG`, `SHOT_MADE_FLAG`, `GAME_DATE`, `HTM`, `VTM`
- ShotChartLineupLeagueAverage (7): `GRID_TYPE`, `SHOT_ZONE_BASIC`, `SHOT_ZONE_AREA`, `SHOT_ZONE_RANGE`, `FGA`, `FGM`, `FG_PCT`

### PlayerNextNGames

**default**

- NextNGames (13): `GAME_ID`, `GAME_DATE`, `HOME_TEAM_ID`, `VISITOR_TEAM_ID`, `HOME_TEAM_NAME`, `VISITOR_TEAM_NAME`, `HOME_TEAM_ABBREVIATION`, `VISITOR_TEAM_ABBREVIATION`, `HOME_TEAM_NICKNAME`, `VISITOR_TEAM_NICKNAME`, `GAME_TIME`, `HOME_WL`, `VISITOR_WL`

## Columns in `expected_data` that the live API no longer returns

- LeagueDashPlayerStats: `CFID`, `CFPARAMS`
- LeagueDashTeamStats: `CFID`, `CFPARAMS`
- LeagueDashPlayerClutch: `CFID`, `CFPARAMS`
- LeagueDashTeamClutch: `CFID`, `CFPARAMS`
- PlayerDashboardByLastNGames: `CFID`, `CFPARAMS`
- TeamDashboardByGeneralSplits: `CFID`, `CFPARAMS`
- TeamDashboardByShootingSplits: `CFID`, `CFPARAMS`

## Requests the server did not answer

These requests returned an empty body. The team Usage and team-dashboard Usage/Defense combinations are views nba.com does not offer for teams. TeamAndPlayersVsPlayers (also empty for 2024-25) and PlayerDashPtShotDefend appear to be no longer served; their columns above come from the package's `expected_data` instead, and only their Base request was tried.

- TeamAndPlayersVsPlayers {'measure_type_detailed_defense': 'Base'}: `EmptyResponse('empty body')`
- LeagueDashTeamStats {'measure_type_detailed_defense': 'Usage'}: `EmptyResponse('empty body')`
- TeamDashboardByGeneralSplits {'measure_type_detailed_defense': 'Usage'}: `EmptyResponse('empty body')`
- TeamDashboardByGeneralSplits {'measure_type_detailed_defense': 'Defense'}: `EmptyResponse('empty body')`
- PlayerDashPtShotDefend : `EmptyResponse('empty body')`
