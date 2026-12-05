# K2: strongest correlations between features and the same game's targets

For review: a leak shows up as a feature far more correlated than its peers. Player rows: played or coach's decision (150,000-row sample).

## Game model

### away_pts

| feature | r |
|---|---|
| home_opp_pts_ewm8 | 0.469 |
| home_opp_pts_std | 0.465 |
| away_pts_ewm8 | 0.463 |
| away_pts_std | 0.456 |
| home_opp_pts_l10 | 0.452 |
| away_pts_l10 | 0.449 |
| home_opp_pts_l5 | 0.427 |
| away_pts_l5 | 0.423 |
| home_def_rating_std | 0.422 |
| away_fgm_ewm8 | 0.421 |
| away_fgm_std | 0.421 |
| home_def_rating_ewm8 | 0.420 |
| home_opp_pts_paint_std | 0.412 |
| away_off_rating_ewm8 | 0.408 |
| home_opp_pts_paint_ewm8 | 0.407 |
| away_off_rating_std | 0.405 |
| away_fgm_l10 | 0.400 |
| home_def_rating_l10 | 0.394 |
| home_opp_efg_pct_std | 0.392 |
| away_fg3m_std | 0.390 |

### home_pts

| feature | r |
|---|---|
| home_pts_ewm8 | 0.458 |
| home_pts_std | 0.450 |
| away_opp_pts_ewm8 | 0.447 |
| home_pts_l10 | 0.446 |
| away_opp_pts_std | 0.440 |
| away_opp_pts_l10 | 0.431 |
| home_pts_l5 | 0.421 |
| home_fgm_ewm8 | 0.419 |
| home_fgm_std | 0.417 |
| home_off_rating_ewm8 | 0.411 |
| away_opp_pts_l5 | 0.410 |
| home_off_rating_std | 0.406 |
| home_fgm_l10 | 0.402 |
| away_opp_pts_paint_std | 0.393 |
| home_off_rating_l10 | 0.393 |
| away_opp_pts_paint_ewm8 | 0.391 |
| away_def_rating_ewm8 | 0.391 |
| away_def_rating_std | 0.390 |
| home_efg_pct_ewm8 | 0.390 |
| home_efg_pct_std | 0.390 |

### home_win

| feature | r |
|---|---|
| elo_prob_home | 0.357 |
| elo_diff | 0.356 |
| home_elo | 0.279 |
| home_plus_minus_std | 0.273 |
| home_plus_minus_ewm8 | 0.273 |
| home_net_rating_std | 0.273 |
| home_net_rating_ewm8 | 0.272 |
| home_pie_std | 0.267 |
| home_pie_ewm8 | 0.266 |
| home_win_std | 0.266 |
| home_win_ewm8 | 0.259 |
| home_plus_minus_l10 | 0.252 |
| home_net_rating_l10 | 0.251 |
| home_pie_l10 | 0.245 |
| home_win_l10 | 0.235 |
| away_elo | -0.232 |
| away_net_rating_std | -0.228 |
| away_plus_minus_std | -0.227 |
| away_net_rating_ewm8 | -0.225 |
| away_plus_minus_ewm8 | -0.225 |

### margin

| feature | r |
|---|---|
| elo_diff | 0.406 |
| elo_prob_home | 0.402 |
| home_elo | 0.310 |
| home_plus_minus_ewm8 | 0.305 |
| home_plus_minus_std | 0.304 |
| home_net_rating_ewm8 | 0.303 |
| home_net_rating_std | 0.303 |
| home_pie_ewm8 | 0.294 |
| home_pie_std | 0.293 |
| home_win_std | 0.291 |
| home_win_ewm8 | 0.285 |
| home_plus_minus_l10 | 0.283 |
| home_net_rating_l10 | 0.281 |
| home_pie_l10 | 0.273 |
| away_elo | -0.272 |
| away_plus_minus_ewm8 | -0.269 |
| away_net_rating_ewm8 | -0.269 |
| away_net_rating_std | -0.269 |
| away_plus_minus_std | -0.269 |
| home_win_l10 | 0.261 |

### total

| feature | r |
|---|---|
| home_pts_ewm8 | 0.478 |
| away_pts_ewm8 | 0.478 |
| home_opp_pts_ewm8 | 0.476 |
| home_pts_std | 0.473 |
| away_opp_pts_ewm8 | 0.473 |
| home_opp_pts_std | 0.473 |
| away_pts_std | 0.471 |
| away_opp_pts_std | 0.469 |
| home_pts_l10 | 0.463 |
| away_pts_l10 | 0.461 |
| home_opp_pts_l10 | 0.458 |
| away_opp_pts_l10 | 0.455 |
| away_pace_std | 0.446 |
| away_pace_ewm8 | 0.446 |
| home_pace_std | 0.444 |
| away_poss_std | 0.441 |
| home_pace_ewm8 | 0.440 |
| away_poss_ewm8 | 0.438 |
| home_pts_l5 | 0.437 |
| home_poss_std | 0.437 |

## Player model

### ast

| feature | r |
|---|---|
| ast_ewm8 | 0.723 |
| ast_l10 | 0.719 |
| ast_std | 0.715 |
| ast_l5 | 0.711 |
| ast_last | 0.658 |
| touches_ewm8 | 0.641 |
| touches_l10 | 0.639 |
| touches_l5 | 0.639 |
| passes_made_ewm8 | 0.636 |
| passes_made_l10 | 0.634 |
| passes_made_l5 | 0.633 |
| touches_std | 0.631 |
| ast_pct_ewm8 | 0.631 |
| ast_pct_std | 0.627 |
| passes_made_std | 0.626 |
| ast_pct_l10 | 0.623 |
| pct_ast_ewm8 | 0.605 |
| ast_pct_l5 | 0.604 |
| secondary_ast_std | 0.603 |
| pct_ast_std | 0.602 |

### fg3m

| feature | r |
|---|---|
| fg3a_ewm8 | 0.586 |
| fg3m_ewm8 | 0.585 |
| fg3a_l10 | 0.583 |
| fg3m_std | 0.580 |
| fg3a_std | 0.579 |
| fg3a_l5 | 0.578 |
| fg3m_l10 | 0.576 |
| fg3m_l5 | 0.558 |
| fg3m_last | 0.526 |
| fg3a_last | 0.525 |
| uncontested_fga_ewm8 | 0.497 |
| uncontested_fga_l10 | 0.494 |
| uncontested_fga_std | 0.491 |
| uncontested_fga_l5 | 0.489 |
| pct_fg3m_ewm8 | 0.469 |
| pct_fg3m_std | 0.468 |
| uncontested_fgm_ewm8 | 0.467 |
| uncontested_fgm_std | 0.463 |
| uncontested_fgm_l10 | 0.460 |
| pct_fg3m_l10 | 0.457 |

### min

| feature | r |
|---|---|
| min_l5 | 0.799 |
| poss_l5 | 0.797 |
| dist_miles_l5 | 0.793 |
| min_l10 | 0.792 |
| min_ewm8 | 0.791 |
| poss_l10 | 0.790 |
| poss_ewm8 | 0.789 |
| dist_miles_ewm8 | 0.786 |
| dist_miles_l10 | 0.786 |
| min_std | 0.768 |
| poss_std | 0.766 |
| dist_miles_std | 0.764 |
| opp_pts_paint_ewm8 | 0.763 |
| opp_pts_paint_l5 | 0.761 |
| opp_pts_paint_l10 | 0.761 |
| opp_pts_2nd_chance_ewm8 | 0.744 |
| opp_pts_paint_std | 0.743 |
| opp_pts_off_tov_ewm8 | 0.738 |
| opp_pts_2nd_chance_std | 0.730 |
| opp_pts_2nd_chance_l10 | 0.729 |

### pts

| feature | r |
|---|---|
| pts_ewm8 | 0.719 |
| pts_l10 | 0.715 |
| pts_std | 0.710 |
| fgm_ewm8 | 0.710 |
| fga_ewm8 | 0.707 |
| pts_l5 | 0.706 |
| fga_l10 | 0.704 |
| fgm_l10 | 0.704 |
| fgm_std | 0.702 |
| fga_l5 | 0.701 |
| fga_std | 0.697 |
| fgm_l5 | 0.694 |
| uncontested_fgm_ewm8 | 0.650 |
| pts_off_tov_std | 0.649 |
| uncontested_fgm_std | 0.645 |
| pts_off_tov_ewm8 | 0.644 |
| uncontested_fgm_l10 | 0.640 |
| contested_fga_ewm8 | 0.639 |
| pts_last | 0.639 |
| ftm_ewm8 | 0.639 |

### reb

| feature | r |
|---|---|
| reb_ewm8 | 0.685 |
| reb_l10 | 0.680 |
| reb_std | 0.677 |
| reb_l5 | 0.671 |
| reb_chances_ewm8 | 0.665 |
| dreb_ewm8 | 0.663 |
| reb_chances_l10 | 0.661 |
| reb_chances_std | 0.657 |
| dreb_l10 | 0.657 |
| dreb_chances_ewm8 | 0.655 |
| reb_chances_l5 | 0.654 |
| dreb_std | 0.654 |
| dreb_chances_l10 | 0.649 |
| dreb_chances_std | 0.646 |
| dreb_l5 | 0.645 |
| dreb_chances_l5 | 0.640 |
| reb_last | 0.613 |
| reb_chances_last | 0.594 |
| oreb_chances_ewm8 | 0.594 |
| oreb_chances_std | 0.591 |
