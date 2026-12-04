# Checkpoint 0: feature registry

`configs/stat_catalog.csv`: 9140 rows, one per (endpoint, variant, data set, raw column).

## Rows per group and keep decision

| group | ? | n | y |
|---|---|---|---|
| 1 | 19 | 94 | 248 |
| 2 | 0 | 16 | 9 |
| 3 | 41 | 393 | 445 |
| 4 | 0 | 7134 | 0 |
| dead | 0 | 137 | 0 |
| drop | 0 | 564 | 0 |
| unassigned | 40 | 0 | 0 |

## Kept stats per model (unique canonical names)

| model | endpoint_group | unique stats |
|---|---|---|
| game | 1 | 82 |
| game | 3 | 162 |
| player | 1 | 96 |
| player | 3 | 161 |

GP and MIN in snapshot rows are kept as denominators (to turn season totals into rates) and are counted above.

## Keep list: model = game

- **group 1 / team / BoxScoreAdvancedV3 / default**: `off_rating`, `def_rating`, `net_rating`, `ast_pct`, `ast_to`, `ast_ratio`, `oreb_pct`, `dreb_pct`, `reb_pct`, `efg_pct`, `ts_pct`, `pace`, `poss`, `pie`
- **group 1 / team / BoxScoreFourFactorsV3 / default**: `fta_rate`, `tm_tov_pct`, `opp_efg_pct`, `opp_fta_rate`, `opp_tov_pct`, `opp_oreb_pct`
- **group 1 / team / BoxScoreMiscV3 / default**: `pts_off_tov`, `pts_2nd_chance`, `pts_fb`, `pts_paint`, `opp_pts_off_tov`, `opp_pts_2nd_chance`, `opp_pts_fb`, `opp_pts_paint`, `blka`, `pfd`
- **group 1 / team / BoxScorePlayerTrackV3 / default**: `dist_miles`, `oreb_chances`, `dreb_chances`, `reb_chances`, `touches`, `secondary_ast`, `ft_ast`, `passes_made`, `contested_fgm`, `contested_fga`, `contested_fg_pct`, `uncontested_fgm`, `uncontested_fga`, `uncontested_fg_pct`, `def_rim_fgm`, `def_rim_fga`, `def_rim_fg_pct`
- **group 1 / team / BoxScoreScoringV3 / default**: `pct_fga_2pt`, `pct_fga_3pt`, `pct_pts_2pt`, `pct_pts_2pt_mr`, `pct_pts_3pt`, `pct_pts_fb`, `pct_pts_ft`, `pct_pts_off_tov`, `pct_pts_paint`, `pct_ast_2pm`, `pct_uast_2pm`, `pct_ast_3pm`, `pct_uast_3pm`, `pct_ast_fgm`, `pct_uast_fgm`
- **group 1 / team / BoxScoreTraditionalV3 / default**: `min`, `fgm`, `fga`, `fg_pct`, `fg3m`, `fg3a`, `fg3_pct`, `ftm`, `fta`, `ft_pct`, `oreb`, `dreb`, `reb`, `ast`, `stl`, `blk`, `tov`, `pf`, `pts`, `plus_minus`
- **group 1 / team_starters_bench / BoxScoreTraditionalV3 / default**: `min`, `fgm`, `fga`, `fg_pct`, `fg3m`, `fg3a`, `fg3_pct`, `ftm`, `fta`, `ft_pct`, `oreb`, `dreb`, `reb`, `ast`, `stl`, `blk`, `tov`, `pf`, `pts`
- **group 3 / team / LeagueDashPtStats / Team / CatchShoot**: `gp`, `min`, `catch_shoot_fgm`, `catch_shoot_fga`, `catch_shoot_fg_pct`, `catch_shoot_pts`, `catch_shoot_fg3m`, `catch_shoot_fg3a`, `catch_shoot_fg3_pct`, `catch_shoot_efg_pct`
- **group 3 / team / LeagueDashPtStats / Team / Drives**: `gp`, `min`, `drives`, `drive_fgm`, `drive_fga`, `drive_fg_pct`, `drive_ftm`, `drive_fta`, `drive_ft_pct`, `drive_pts`, `drive_pts_pct`, `drive_passes`, `drive_passes_pct`, `drive_ast`, `drive_ast_pct`, `drive_tov`, `drive_tov_pct`, `drive_pf`, `drive_pf_pct`
- **group 3 / team / LeagueDashPtStats / Team / Efficiency**: `gp`, `min`
- **group 3 / team / LeagueDashPtStats / Team / ElbowTouch**: `gp`, `min`, `elbow_touch_fgm`, `elbow_touch_fga`, `elbow_touch_fg_pct`, `elbow_touch_ftm`, `elbow_touch_fta`, `elbow_touch_ft_pct`, `elbow_touch_pts`, `elbow_touch_pts_pct`, `elbow_touch_passes`, `elbow_touch_passes_pct`, `elbow_touch_ast`, `elbow_touch_ast_pct`, `elbow_touch_tov`, `elbow_touch_tov_pct`, `elbow_touch_fouls`, `elbow_touch_fouls_pct`
- **group 3 / team / LeagueDashPtStats / Team / PaintTouch**: `gp`, `min`, `paint_touch_fgm`, `paint_touch_fga`, `paint_touch_fg_pct`, `paint_touch_ftm`, `paint_touch_fta`, `paint_touch_ft_pct`, `paint_touch_pts`, `paint_touch_pts_pct`, `paint_touch_passes`, `paint_touch_passes_pct`, `paint_touch_ast`, `paint_touch_ast_pct`, `paint_touch_tov`, `paint_touch_tov_pct`, `paint_touch_fouls`, `paint_touch_fouls_pct`
- **group 3 / team / LeagueDashPtStats / Team / Passing**: `gp`, `min`, `passes_received`, `potential_ast`, `ast_pts_created`, `ast_adj`, `ast_to_pass_pct`, `ast_to_pass_pct_adj`
- **group 3 / team / LeagueDashPtStats / Team / Possessions**: `gp`, `min`, `front_ct_touches`, `time_of_poss`, `avg_sec_per_touch`, `avg_drib_per_touch`, `pts_per_touch`, `elbow_touches`, `post_touches`, `paint_touches`, `pts_per_elbow_touch`, `pts_per_post_touch`, `pts_per_paint_touch`
- **group 3 / team / LeagueDashPtStats / Team / PostTouch**: `gp`, `min`, `post_touch_fgm`, `post_touch_fga`, `post_touch_fg_pct`, `post_touch_ftm`, `post_touch_fta`, `post_touch_ft_pct`, `post_touch_pts`, `post_touch_pts_pct`, `post_touch_passes`, `post_touch_passes_pct`, `post_touch_ast`, `post_touch_ast_pct`, `post_touch_tov`, `post_touch_tov_pct`, `post_touch_fouls`, `post_touch_fouls_pct`
- **group 3 / team / LeagueDashPtStats / Team / PullUpShot**: `gp`, `min`, `pull_up_fgm`, `pull_up_fga`, `pull_up_fg_pct`, `pull_up_pts`, `pull_up_fg3m`, `pull_up_fg3a`, `pull_up_fg3_pct`, `pull_up_efg_pct`
- **group 3 / team / LeagueDashPtStats / Team / Rebounding**: `gp`, `min`, `oreb_contest`, `oreb_uncontest`, `oreb_contest_pct`, `oreb_chance_pct`, `oreb_chance_defer`, `oreb_chance_pct_adj`, `avg_oreb_dist`, `dreb_contest`, `dreb_uncontest`, `dreb_contest_pct`, `dreb_chance_pct`, `dreb_chance_defer`, `dreb_chance_pct_adj`, `avg_dreb_dist`, `reb_contest`, `reb_uncontest`, `reb_contest_pct`, `reb_chance_pct`, `reb_chance_defer`, `reb_chance_pct_adj`, `avg_reb_dist`
- **group 3 / team / LeagueDashPtStats / Team / SpeedDistance**: `gp`, `min`, `dist_miles_off`, `dist_miles_def`, `avg_speed`, `avg_speed_off`, `avg_speed_def`
- **group 3 / team / LeagueDashPtTeamDefend / 2 Pointers**: `gp`, `dfd_fg2_freq`, `dfd_fg2m`, `dfd_fg2a`, `dfd_fg2_pct`, `dfd_ns_fg2_pct`, `dfd_fg2_pct_diff`
- **group 3 / team / LeagueDashPtTeamDefend / 3 Pointers**: `gp`, `dfd_fg3_freq`, `dfd_fg3m`, `dfd_fg3a`, `dfd_fg3_pct`, `dfd_ns_fg3_pct`, `dfd_fg3_pct_diff`
- **group 3 / team / LeagueDashPtTeamDefend / Greater Than 15Ft**: `gp`, `dfd_gt_15_freq`, `dfd_fgm_gt_15`, `dfd_fga_gt_15`, `dfd_gt_15_pct`, `dfd_ns_gt_15_pct`, `dfd_gt_15_pct_diff`
- **group 3 / team / LeagueDashPtTeamDefend / Less Than 10Ft**: `gp`, `dfd_lt_10_freq`, `dfd_fgm_lt_10`, `dfd_fga_lt_10`, `dfd_lt_10_pct`, `dfd_ns_lt_10_pct`, `dfd_lt_10_pct_diff`
- **group 3 / team / LeagueDashPtTeamDefend / Less Than 6Ft**: `gp`, `dfd_lt_06_freq`, `dfd_fgm_lt_06`, `dfd_fga_lt_06`, `dfd_lt_06_pct`, `dfd_ns_lt_06_pct`, `dfd_lt_06_pct_diff`
- **group 3 / team / LeagueDashPtTeamDefend / Overall**: `gp`, `dfd_fg_freq`, `dfd_fgm`, `dfd_fga`, `dfd_fg_pct`, `dfd_ns_fg_pct`, `dfd_fg_pct_diff`
- **group 3 / team / LeagueDashTeamStats / Base**: `gp`, `min`

## Keep list: model = player

- **group 1 / player / BoxScoreAdvancedV3 / default**: `off_rating`, `def_rating`, `net_rating`, `ast_pct`, `ast_to`, `ast_ratio`, `oreb_pct`, `dreb_pct`, `reb_pct`, `tov_ratio`, `efg_pct`, `ts_pct`, `usg_pct`, `pace`, `poss`, `pie`
- **group 1 / player / BoxScoreMiscV3 / default**: `pts_off_tov`, `pts_2nd_chance`, `pts_fb`, `pts_paint`, `opp_pts_off_tov`, `opp_pts_2nd_chance`, `opp_pts_fb`, `opp_pts_paint`, `blka`, `pfd`
- **group 1 / player / BoxScorePlayerTrackV3 / default**: `avg_speed`, `dist_miles`, `oreb_chances`, `dreb_chances`, `reb_chances`, `touches`, `secondary_ast`, `ft_ast`, `passes_made`, `contested_fgm`, `contested_fga`, `contested_fg_pct`, `uncontested_fgm`, `uncontested_fga`, `uncontested_fg_pct`, `def_rim_fgm`, `def_rim_fga`, `def_rim_fg_pct`
- **group 1 / player / BoxScoreScoringV3 / default**: `pct_fga_2pt`, `pct_fga_3pt`, `pct_pts_2pt`, `pct_pts_2pt_mr`, `pct_pts_3pt`, `pct_pts_fb`, `pct_pts_ft`, `pct_pts_off_tov`, `pct_pts_paint`, `pct_ast_2pm`, `pct_uast_2pm`, `pct_ast_3pm`, `pct_uast_3pm`, `pct_ast_fgm`, `pct_uast_fgm`
- **group 1 / player / BoxScoreTraditionalV3 / default**: `min`, `fgm`, `fga`, `fg_pct`, `fg3m`, `fg3a`, `fg3_pct`, `ftm`, `fta`, `ft_pct`, `oreb`, `dreb`, `reb`, `ast`, `stl`, `blk`, `tov`, `pf`, `pts`, `plus_minus`
- **group 1 / player / BoxScoreUsageV3 / default**: `pct_fgm`, `pct_fga`, `pct_fg3m`, `pct_fg3a`, `pct_ftm`, `pct_fta`, `pct_oreb`, `pct_dreb`, `pct_reb`, `pct_ast`, `pct_tov`, `pct_stl`, `pct_blk`, `pct_blka`, `pct_pf`, `pct_pfd`, `pct_pts`
- **group 3 / player / LeagueDashPlayerStats / Base**: `gp`, `min`
- **group 3 / player / LeagueDashPlayerStats / Defense**: `gp`, `min`
- **group 3 / player / LeagueDashPtDefend / 2 Pointers**: `gp`, `dfd_fg2_freq`, `dfd_fg2m`, `dfd_fg2a`, `dfd_fg2_pct`, `dfd_ns_fg2_pct`, `dfd_fg2_pct_diff`
- **group 3 / player / LeagueDashPtDefend / 3 Pointers**: `gp`, `dfd_fg3_freq`, `dfd_fg3m`, `dfd_fg3a`, `dfd_fg3_pct`, `dfd_ns_fg3_pct`, `dfd_fg3_pct_diff`
- **group 3 / player / LeagueDashPtDefend / Greater Than 15Ft**: `gp`, `dfd_gt_15_freq`, `dfd_fgm_gt_15`, `dfd_fga_gt_15`, `dfd_gt_15_pct`, `dfd_ns_gt_15_pct`, `dfd_gt_15_pct_diff`
- **group 3 / player / LeagueDashPtDefend / Less Than 10Ft**: `gp`, `dfd_lt_10_freq`, `dfd_fgm_lt_10`, `dfd_fga_lt_10`, `dfd_lt_10_pct`, `dfd_ns_lt_10_pct`, `dfd_lt_10_pct_diff`
- **group 3 / player / LeagueDashPtDefend / Less Than 6Ft**: `gp`, `dfd_lt_06_freq`, `dfd_fgm_lt_06`, `dfd_fga_lt_06`, `dfd_lt_06_pct`, `dfd_ns_lt_06_pct`, `dfd_lt_06_pct_diff`
- **group 3 / player / LeagueDashPtDefend / Overall**: `gp`, `dfd_fg_freq`, `dfd_fgm`, `dfd_fga`, `dfd_fg_pct`, `dfd_ns_fg_pct`, `dfd_fg_pct_diff`
- **group 3 / player / LeagueDashPtStats / Player / CatchShoot**: `gp`, `min`, `catch_shoot_fgm`, `catch_shoot_fga`, `catch_shoot_fg_pct`, `catch_shoot_pts`, `catch_shoot_fg3m`, `catch_shoot_fg3a`, `catch_shoot_fg3_pct`, `catch_shoot_efg_pct`
- **group 3 / player / LeagueDashPtStats / Player / Drives**: `gp`, `min`, `drives`, `drive_fgm`, `drive_fga`, `drive_fg_pct`, `drive_ftm`, `drive_fta`, `drive_ft_pct`, `drive_pts`, `drive_pts_pct`, `drive_passes`, `drive_passes_pct`, `drive_ast`, `drive_ast_pct`, `drive_tov`, `drive_tov_pct`, `drive_pf`, `drive_pf_pct`
- **group 3 / player / LeagueDashPtStats / Player / Efficiency**: `gp`, `min`
- **group 3 / player / LeagueDashPtStats / Player / ElbowTouch**: `gp`, `min`, `elbow_touch_fgm`, `elbow_touch_fga`, `elbow_touch_fg_pct`, `elbow_touch_ftm`, `elbow_touch_fta`, `elbow_touch_ft_pct`, `elbow_touch_pts`, `elbow_touch_pts_pct`, `elbow_touch_passes`, `elbow_touch_passes_pct`, `elbow_touch_ast`, `elbow_touch_ast_pct`, `elbow_touch_tov`, `elbow_touch_tov_pct`, `elbow_touch_fouls`, `elbow_touch_fouls_pct`
- **group 3 / player / LeagueDashPtStats / Player / PaintTouch**: `gp`, `min`, `paint_touch_fgm`, `paint_touch_fga`, `paint_touch_fg_pct`, `paint_touch_ftm`, `paint_touch_fta`, `paint_touch_ft_pct`, `paint_touch_pts`, `paint_touch_pts_pct`, `paint_touch_passes`, `paint_touch_passes_pct`, `paint_touch_ast`, `paint_touch_ast_pct`, `paint_touch_tov`, `paint_touch_tov_pct`, `paint_touch_fouls`, `paint_touch_fouls_pct`
- **group 3 / player / LeagueDashPtStats / Player / Passing**: `gp`, `min`, `passes_received`, `potential_ast`, `ast_pts_created`, `ast_adj`, `ast_to_pass_pct`, `ast_to_pass_pct_adj`
- **group 3 / player / LeagueDashPtStats / Player / Possessions**: `gp`, `min`, `front_ct_touches`, `time_of_poss`, `avg_sec_per_touch`, `avg_drib_per_touch`, `pts_per_touch`, `elbow_touches`, `post_touches`, `paint_touches`, `pts_per_elbow_touch`, `pts_per_post_touch`, `pts_per_paint_touch`
- **group 3 / player / LeagueDashPtStats / Player / PostTouch**: `gp`, `min`, `post_touch_fgm`, `post_touch_fga`, `post_touch_fg_pct`, `post_touch_ftm`, `post_touch_fta`, `post_touch_ft_pct`, `post_touch_pts`, `post_touch_pts_pct`, `post_touch_passes`, `post_touch_passes_pct`, `post_touch_ast`, `post_touch_ast_pct`, `post_touch_tov`, `post_touch_tov_pct`, `post_touch_fouls`, `post_touch_fouls_pct`
- **group 3 / player / LeagueDashPtStats / Player / PullUpShot**: `gp`, `min`, `pull_up_fgm`, `pull_up_fga`, `pull_up_fg_pct`, `pull_up_pts`, `pull_up_fg3m`, `pull_up_fg3a`, `pull_up_fg3_pct`, `pull_up_efg_pct`
- **group 3 / player / LeagueDashPtStats / Player / Rebounding**: `gp`, `min`, `oreb_contest`, `oreb_uncontest`, `oreb_contest_pct`, `oreb_chance_pct`, `oreb_chance_defer`, `oreb_chance_pct_adj`, `avg_oreb_dist`, `dreb_contest`, `dreb_uncontest`, `dreb_contest_pct`, `dreb_chance_pct`, `dreb_chance_defer`, `dreb_chance_pct_adj`, `avg_dreb_dist`, `reb_contest`, `reb_uncontest`, `reb_contest_pct`, `reb_chance_pct`, `reb_chance_defer`, `reb_chance_pct_adj`, `avg_reb_dist`
- **group 3 / player / LeagueDashPtStats / Player / SpeedDistance**: `gp`, `min`, `dist_miles_off`, `dist_miles_def`, `avg_speed_off`, `avg_speed_def`

## Kept keys and labels

- `gameId` → `game_id` (key)
- `teamId` → `team_id` (key)
- `personId` → `player_id` (key)
- `position` → `position` (label; position (categorical))
- `PLAYER_ID` → `player_id` (key)
- `TEAM_ID` → `team_id` (key)
- `CLOSE_DEF_PERSON_ID` → `close_def_person_id` (key)
- `PLAYER_LAST_TEAM_ID` → `player_last_team_id` (key)
- `PLAYER_POSITION` → `dfd_player_position` (label; position (categorical))
- `GAME_ID` → `game_id` (key)
- `SHOT_TYPE` → `shot_type` (shot_event; used to build By Zone shot stats)
- `SHOT_ZONE_BASIC` → `shot_zone_basic` (shot_event; used to build By Zone shot stats)
- `SHOT_ATTEMPTED_FLAG` → `shot_attempted_flag` (shot_event; used to build By Zone shot stats)
- `SHOT_MADE_FLAG` → `shot_made_flag` (shot_event; used to build By Zone shot stats)
- `GAME_DATE` → `game_date` (key)

## Waiting for your decision (keep = ?)

- **LeagueDashPlayerStats / Base**: `W`, `L`, `W_PCT`  
  derivable from game results; recommend n
- **LeagueDashPlayerStats / Base**: `DD2`  
  double-doubles: derivable per game from box scores; recommend n
- **LeagueDashPlayerStats / Base**: `TD3`  
  triple-doubles: derivable per game from box scores; recommend n
- **LeagueDashPlayerStats / Defense**: `DEF_WS`  
  defensive win shares: no per-game equivalent; recommend y
- **LeagueDashPlayerStats / Defense**: `DEF_WS_RAW`  
  unscaled DEF_WS: recommend n if DEF_WS is kept
- **LeagueDashPtDefend / 2 Pointers**: `G`  
  G next to GP: meaning unclear (games defended?)
- **LeagueDashPtStats / Player / Efficiency**: `EFF_FG_PCT`  
  Likely effective FG% (would duplicate efg_pct) but not confirmed
- **LeagueDashPtStats / Team / Efficiency**: `EFF_FG_PCT`  
  Likely effective FG% (would duplicate efg_pct) but not confirmed
- **LeagueDashPtTeamDefend / 2 Pointers**: `G`  
  G next to GP: meaning unclear
- **LeagueDashTeamPtShot / default**: `FGA_FREQUENCY`, `FG2A_FREQUENCY`, `FG2M`, `FG2A`, `FG2_PCT`, `FG3A_FREQUENCY`  
  unfiltered = all shots, so it repeats box-score FGA/FG3A; its value is in range filters (dribbles, touch time, defender distance, shot clock), which are extra variants. Recommend n unless we add those
- **LeagueDashTeamStats / Base**: `W`, `L`, `W_PCT`  
  derivable from game results; recommend n
- **LeagueDashTeamStats / Opponent**: `GP`, `OPP_FGM`, `OPP_FGA`, `OPP_FG_PCT`, `OPP_FG3M`, `OPP_FG3A`, `OPP_FG3_PCT`, `OPP_FTM`, `OPP_FTA`, `OPP_FT_PCT`, `OPP_OREB`, `OPP_DREB`, `OPP_REB`, `OPP_AST`, `OPP_TOV`, `OPP_STL`, `OPP_BLK`, `OPP_BLKA`, `OPP_PF`, `OPP_PFD`, `OPP_PTS`  
  same numbers as the opponent's row in team_games, per game; recommend n
- **ShotChartLeagueWide / default**: `GRID_TYPE`, `SHOT_ZONE_BASIC`, `SHOT_ZONE_AREA`, `SHOT_ZONE_RANGE`, `FGA`, `FGM`, `FG_PCT`  
  endpoint not in the plan's section 4 table: which group?
- **ShotChartLineupDetail / default**: `GRID_TYPE`, `GAME_ID`, `GAME_EVENT_ID`, `GROUP_ID`, `GROUP_NAME`, `PLAYER_ID`, `PLAYER_NAME`, `TEAM_ID`, `TEAM_NAME`, `PERIOD`, `MINUTES_REMAINING`, `SECONDS_REMAINING`, `EVENT_TYPE`, `ACTION_TYPE`, `SHOT_TYPE`, `SHOT_ZONE_BASIC`, `SHOT_ZONE_AREA`, `SHOT_ZONE_RANGE`, `SHOT_DISTANCE`, `LOC_X`, `LOC_Y`, `SHOT_ATTEMPTED_FLAG`, `SHOT_MADE_FLAG`, `GAME_DATE`, `HTM`, `VTM`, `FGA`, `FGM`, `FG_PCT`  
  endpoint not in the plan's section 4 table: which group?
- **BoxScoreTraditionalV3 / default**: `comment`  
  label outside the drop-rule exceptions, but Phase 2 needs the DNP reason
- **BoxScoreTraditionalV3 / default**: `homeTeamId`, `awayTeamId`  
  label outside the drop-rule exceptions, but home/away cross-check for the box scores
- **BoxScoreFourFactorsV3 / default**: `freeThrowAttemptRate`, `teamTurnoverPercentage`, `oppEffectiveFieldGoalPercentage`, `oppFreeThrowAttemptRate`, `oppTeamTurnoverPercentage`, `oppOffensiveReboundPercentage`  
  Player-level four factors (incl. opp_*) look like team-while-on-court values; differ from player tov_ratio. Keep for player model?
- **LeagueGameLog / T**: `SEASON_ID`  
  label outside the drop-rule exceptions, but season label for the games table
- **LeagueGameLog / T**: `MATCHUP`  
  label outside the drop-rule exceptions, but Phase 2 derives home/away from MATCHUP
- **LeagueGameLog / T**: `WL`  
  label outside the drop-rule exceptions, but game result; needed for targets and Elo
- **LeagueGameLog / P**: `SEASON_ID`  
  label outside the drop-rule exceptions, but season label for the games table
- **LeagueGameLog / P**: `MATCHUP`  
  label outside the drop-rule exceptions, but Phase 2 derives home/away from MATCHUP
- **LeagueGameLog / P**: `WL`  
  label outside the drop-rule exceptions, but game result; needed for targets and Elo

## Canonical name mapping

Every raw name that maps to a different canonical name (alias = hand-written table, manual = override).

| canonical_name | naming | raw_column |
|---|---|---|
| ast | alias | assists |
| ast_pct | alias | assistPercentage |
| ast_ratio | alias | assistRatio |
| ast_to | alias | assistToTurnover |
| avg_speed | alias | speed |
| away_team_id | alias | awayTeamId |
| blk | alias | blocks |
| blka | alias | blocksAgainst |
| contested_fg_pct | alias | contestedFieldGoalPercentage |
| contested_fga | alias | contestedFieldGoalsAttempted |
| contested_fgm | alias | contestedFieldGoalsMade |
| def_rating | alias | defensiveRating |
| def_rim_fg_pct | alias | defendedAtRimFieldGoalPercentage |
| def_rim_fga | alias | defendedAtRimFieldGoalsAttempted |
| def_rim_fgm | alias | defendedAtRimFieldGoalsMade |
| dfd_age | manual | AGE |
| dfd_fg2_freq | manual | FREQ |
| dfd_fg2_pct | manual | FG2_PCT |
| dfd_fg2_pct_diff | manual | PLUSMINUS |
| dfd_fg2a | manual | FG2A |
| dfd_fg2m | manual | FG2M |
| dfd_fg3_freq | manual | FREQ |
| dfd_fg3_pct | manual | FG3_PCT |
| dfd_fg3_pct_diff | manual | PLUSMINUS |
| dfd_fg3a | manual | FG3A |
| dfd_fg3m | manual | FG3M |
| dfd_fg_freq | manual | FREQ |
| dfd_fg_pct | manual | D_FG_PCT |
| dfd_fg_pct_diff | manual | PCT_PLUSMINUS |
| dfd_fga | manual | D_FGA |
| dfd_fga_gt_15 | manual | FGA_GT_15 |
| dfd_fga_lt_06 | manual | FGA_LT_06 |
| dfd_fga_lt_10 | manual | FGA_LT_10 |
| dfd_fgm | manual | D_FGM |
| dfd_fgm_gt_15 | manual | FGM_GT_15 |
| dfd_fgm_lt_06 | manual | FGM_LT_06 |
| dfd_fgm_lt_10 | manual | FGM_LT_10 |
| dfd_gt_15_freq | manual | FREQ |
| dfd_gt_15_pct | manual | GT_15_PCT |
| dfd_gt_15_pct_diff | manual | PLUSMINUS |
| dfd_lt_06_freq | manual | FREQ |
| dfd_lt_06_pct | manual | LT_06_PCT |
| dfd_lt_06_pct_diff | manual | PLUSMINUS |
| dfd_lt_10_freq | manual | FREQ |
| dfd_lt_10_pct | manual | LT_10_PCT |
| dfd_lt_10_pct_diff | manual | PLUSMINUS |
| dfd_ns_fg2_pct | manual | NS_FG2_PCT |
| dfd_ns_fg3_pct | manual | NS_FG3_PCT |
| dfd_ns_fg_pct | manual | NORMAL_FG_PCT |
| dfd_ns_gt_15_pct | manual | NS_GT_15_PCT |
| dfd_ns_lt_06_pct | manual | NS_LT_06_PCT |
| dfd_ns_lt_10_pct | manual | NS_LT_10_PCT |
| dfd_player_last_team_abbreviation | manual | PLAYER_LAST_TEAM_ABBREVIATION |
| dfd_player_name | manual | PLAYER_NAME |
| dfd_player_position | manual | PLAYER_POSITION |
| dfd_team_abbreviation | manual | TEAM_ABBREVIATION |
| dfd_team_name | manual | TEAM_NAME |
| dist_miles | alias | distance |
| dreb | alias | reboundsDefensive |
| dreb_chances | alias | reboundChancesDefensive |
| dreb_pct | alias | defensiveReboundPercentage |
| e_def_rating | alias | estimatedDefensiveRating |
| e_net_rating | alias | estimatedNetRating |
| e_off_rating | alias | estimatedOffensiveRating |
| e_pace | alias | estimatedPace |
| e_tm_tov_pct | alias | estimatedTeamTurnoverPercentage |
| e_usg_pct | alias | estimatedUsagePercentage |
| efg_pct | alias | effectiveFieldGoalPercentage |
| family_name | alias | familyName |
| fg3_pct | alias | threePointersPercentage |
| fg3a | alias | threePointersAttempted |
| fg3m | alias | threePointersMade |
| fg_pct | alias | fieldGoalPercentage, fieldGoalsPercentage |
| fga | alias | fieldGoalsAttempted |
| fgm | alias | fieldGoalsMade |
| first_name | alias | firstName |
| ft_ast | alias | freeThrowAssists |
| ft_pct | alias | freeThrowsPercentage |
| fta | alias | freeThrowsAttempted |
| fta_rate | alias | freeThrowAttemptRate |
| ftm | alias | freeThrowsMade |
| game_id | alias | gameId |
| home_team_id | alias | homeTeamId |
| jersey_num | alias | jerseyNum |
| min | alias | minutes |
| name_i | alias | nameI |
| net_rating | alias | netRating |
| off_rating | alias | offensiveRating |
| opp_efg_pct | alias | oppEffectiveFieldGoalPercentage |
| opp_fta_rate | alias | oppFreeThrowAttemptRate |
| opp_oreb_pct | alias | oppOffensiveReboundPercentage |
| opp_pts_2nd_chance | alias | oppPointsSecondChance |
| opp_pts_fb | alias | oppPointsFastBreak |
| opp_pts_off_tov | alias | oppPointsOffTurnovers |
| opp_pts_paint | alias | oppPointsPaint |
| opp_tov_pct | alias | oppTeamTurnoverPercentage |
| oreb | alias | reboundsOffensive |
| oreb_chances | alias | reboundChancesOffensive |
| oreb_pct | alias | offensiveReboundPercentage |
| pace_per40 | alias | pacePer40 |
| passes_made | alias | passes |
| pct_ast | alias | percentageAssists |
| pct_ast_2pm | alias | percentageAssisted2pt |
| pct_ast_3pm | alias | percentageAssisted3pt |
| pct_ast_fgm | alias | percentageAssistedFGM |
| pct_blk | alias | percentageBlocks |
| pct_blka | alias | percentageBlocksAllowed |
| pct_dreb | alias | percentageReboundsDefensive |
| pct_fg3a | alias | percentageThreePointersAttempted |
| pct_fg3m | alias | percentageThreePointersMade |
| pct_fga | alias | percentageFieldGoalsAttempted |
| pct_fga_2pt | alias | percentageFieldGoalsAttempted2pt |
| pct_fga_3pt | alias | percentageFieldGoalsAttempted3pt |
| pct_fgm | alias | percentageFieldGoalsMade |
| pct_fta | alias | percentageFreeThrowsAttempted |
| pct_ftm | alias | percentageFreeThrowsMade |
| pct_oreb | alias | percentageReboundsOffensive |
| pct_pf | alias | percentagePersonalFouls |
| pct_pfd | alias | percentagePersonalFoulsDrawn |
| pct_pts | alias | percentagePoints |
| pct_pts_2pt | alias | percentagePoints2pt |
| pct_pts_2pt_mr | alias | percentagePointsMidrange2pt |
| pct_pts_3pt | alias | percentagePoints3pt |
| pct_pts_fb | alias | percentagePointsFastBreak |
| pct_pts_ft | alias | percentagePointsFreeThrow |
| pct_pts_off_tov | alias | percentagePointsOffTurnovers |
| pct_pts_paint | alias | percentagePointsPaint |
| pct_reb | alias | percentageReboundsTotal |
| pct_stl | alias | percentageSteals |
| pct_tov | alias | percentageTurnovers |
| pct_uast_2pm | alias | percentageUnassisted2pt |
| pct_uast_3pm | alias | percentageUnassisted3pt |
| pct_uast_fgm | alias | percentageUnassistedFGM |
| pf | alias | foulsPersonal |
| pfd | alias | foulsDrawn |
| player_id | alias | personId |
| player_slug | alias | playerSlug |
| plus_minus | alias | plusMinusPoints |
| poss | alias | possessions |
| pts | alias | points |
| pts | manual | POINTS |
| pts_2nd_chance | alias | pointsSecondChance |
| pts_fb | alias | pointsFastBreak |
| pts_off_tov | alias | pointsOffTurnovers |
| pts_paint | alias | pointsPaint |
| reb | alias | reboundsTotal |
| reb_chances | alias | reboundChancesTotal |
| reb_pct | alias | reboundPercentage |
| secondary_ast | alias | secondaryAssists |
| starters_bench | alias | startersBench |
| stl | alias | steals |
| team_abbreviation | alias | teamTricode |
| team_city | alias | teamCity |
| team_id | alias | teamId |
| team_name | alias | teamName |
| team_slug | alias | teamSlug |
| tm_tov_pct | alias | teamTurnoverPercentage |
| tov | alias | turnovers |
| tov_ratio | alias | turnoverRatio |
| ts_pct | alias | trueShootingPercentage |
| uncontested_fg_pct | alias | uncontestedFieldGoalsPercentage |
| uncontested_fga | alias | uncontestedFieldGoalsAttempted |
| uncontested_fgm | alias | uncontestedFieldGoalsMade |
| usg_pct | alias | usagePercentage |

## Drop reasons

| reason | rows |
|---|---|
| group 4: not collected in this task | 7134 |
| duplicate of a preferred source | 449 |
| _RANK column | 279 |
| identifier/label (not a join key) | 221 |
| endpoint returns empty responses | 137 |
| variant adds no stats beyond group 1 (not snapshotted) | 38 |
| overlapping version (E_* / sp_work_*) | 25 |
| every value is 1.0 at team level (observed) | 19 |
| stored in the raw shots table, not used for features | 13 |
| fantasy points | 5 |
| overlapping version (PACE_PER40) | 4 |
| other zone system (By Zone only) | 4 |
| season-level league averages (leak future games) | 3 |
| per-game copy of FGM/FGA (the box scores have per-game values) | 2 |
| same as dist_miles in feet | 2 |
| always null at team level (observed) | 1 |
| team level equals tm_tov_pct x 100 (observed); kept from BoxScoreFourFactorsV3 | 1 |
| 1.0 for both teams (observed) | 1 |
