# K6 final stage

Run 2026-12-08 16:14 UTC. Versions: {"python": "3.13.18", "pandas": "2.3.3", "numpy": "2.1.3", "sklearn": "1.6.1", "lightgbm": "4.6.0", "torch": "2.11.0+cpu"}.

Seasons read: 2013-14, 2014-15, 2015-16, 2016-17, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22, 2022-23, 2023-24, 2024-25, 2025-26, 2026-27.

| split | seasons |
|---|---|
| train | 2013-14, 2014-15, 2015-16, 2016-17, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22 |
| validation | 2022-23 |
| test | 2023-24, 2024-25, 2025-26 |
| live | 2026-27 |

## Game model

1258 built features; inputs per target: home_win diff, margin diff, total raw. Fit rows: 15,659 games (2013-14 to 2025-26). live: 335.

### home_win (probability)

logistic: C = 0.0003 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.2, 'min_child_samples': 20, 'num_leaves': 4}, 'rounds': 663, 'n_train': 10749, 'refit_rounds': 966}. Network: {'combo': {'depth': 1, 'dropout': 0.3, 'weight_decay': 1.0, 'width': 32}, 'epochs': 32, 'n_train': 10749}.

**live**

| method | n | log_loss | brier | accuracy | ece |
|---|---|---|---|---|---|
| home_rate | 335 | 0.6977 | 0.2522 | 0.5164 | 0.0502 |
| elo | 335 | 0.6285 | 0.2199 | 0.6507 | 0.0607 |
| logistic | 335 | 0.6259 | 0.2191 | 0.6537 | 0.0632 |
| lightgbm | 335 | 0.6234 | 0.2180 | 0.6597 | 0.0632 |
| nn | 335 | 0.6220 | 0.2178 | 0.6478 | 0.0728 |
| nn+k5 | 335 | 0.6234 | 0.2182 | 0.6597 | 0.0801 |

Calibration on live (games, mean predicted and observed home-win rate, by predicted-probability bin):

| bin | elo games | elo predicted | elo observed | logistic games | logistic predicted | logistic observed | lightgbm games | lightgbm predicted | lightgbm observed | nn games | nn predicted | nn observed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.1-0.2 | 15 | 0.158 | 0.133 | 11 | 0.170 | 0.182 | 9 | 0.181 | 0.000 | 11 | 0.164 | 0.091 |
| 0.2-0.3 | 41 | 0.256 | 0.244 | 26 | 0.250 | 0.231 | 32 | 0.252 | 0.250 | 31 | 0.256 | 0.194 |
| 0.3-0.4 | 37 | 0.351 | 0.351 | 43 | 0.346 | 0.372 | 46 | 0.352 | 0.348 | 41 | 0.352 | 0.415 |
| 0.4-0.5 | 32 | 0.456 | 0.469 | 48 | 0.452 | 0.354 | 37 | 0.449 | 0.378 | 45 | 0.447 | 0.400 |
| 0.5-0.6 | 59 | 0.553 | 0.593 | 45 | 0.554 | 0.578 | 47 | 0.548 | 0.553 | 54 | 0.550 | 0.574 |
| 0.6-0.7 | 62 | 0.648 | 0.516 | 70 | 0.652 | 0.557 | 54 | 0.652 | 0.593 | 54 | 0.650 | 0.481 |
| 0.7-0.8 | 50 | 0.751 | 0.620 | 59 | 0.747 | 0.644 | 71 | 0.745 | 0.592 | 62 | 0.745 | 0.661 |
| 0.8-0.9 | 38 | 0.846 | 0.895 | 31 | 0.844 | 0.871 | 38 | 0.836 | 0.895 | 32 | 0.842 | 0.875 |
| 0.9-1.0 | 1 | 0.900 | 1.000 | 2 | 0.918 | 1.000 | 1 | 0.934 | 1.000 | 5 | 0.930 | 1.000 |

Top LightGBM features by gain (home_win):

| feature | gain | share |
|---|---|---|
| diff_elo | 10221.341 | 0.132 |
| diff_net_rating_std | 6458.986 | 0.084 |
| elo_diff | 5694.326 | 0.074 |
| diff_plus_minus_ewm8 | 3743.025 | 0.048 |
| elo_prob_home | 3490.614 | 0.045 |
| diff_pie_std | 3356.628 | 0.043 |
| diff_min_lost | 3285.977 | 0.043 |
| diff_plus_minus_std | 2650.257 | 0.034 |
| diff_net_rating_ewm8 | 2526.442 | 0.033 |
| diff_win_std | 2486.061 | 0.032 |
| diff_plus_minus_l10 | 1297.674 | 0.017 |
| diff_min_lost_G | 1239.239 | 0.016 |
| diff_pie_ewm8 | 1046.235 | 0.014 |
| diff_b2b | 804.745 | 0.010 |
| diff_def_rim_fgm_ewm8 | 677.565 | 0.009 |

### margin (points)

ridge: alpha = 10000.0 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.5, 'min_child_samples': 20, 'num_leaves': 4}, 'rounds': 668, 'n_train': 10749, 'refit_rounds': 973}. Network: {'combo': {'depth': 1, 'dropout': 0.3, 'weight_decay': 1.0, 'width': 64}, 'epochs': 15, 'n_train': 10749}.

**live**

| method | n | mae | rmse | r2 | bias | win_accuracy |
|---|---|---|---|---|---|---|
| constant | 335 | 12.3747 | 15.3884 | -0.0036 | 0.9172 | 0.5164 |
| elo | 335 | 11.1007 | 14.2998 | 0.1334 | 0.3332 | 0.6507 |
| ridge | 335 | 11.0225 | 14.1661 | 0.1495 | 0.6765 | 0.6537 |
| lightgbm | 335 | 10.9818 | 14.0944 | 0.1581 | 0.6936 | 0.6507 |
| nn | 335 | 11.0456 | 14.2152 | 0.1436 | 0.4862 | 0.6478 |
| nn+k5 | 335 | 11.0266 | 14.1852 | 0.1472 | 0.5814 | 0.6448 |

Top LightGBM features by gain (margin):

| feature | gain | share |
|---|---|---|
| diff_elo | 2202100.918 | 0.116 |
| diff_plus_minus_std | 1797960.043 | 0.095 |
| diff_plus_minus_ewm8 | 1631541.050 | 0.086 |
| diff_net_rating_std | 1597759.033 | 0.084 |
| diff_min_lost | 1331879.651 | 0.070 |
| elo_prob_home | 1084156.886 | 0.057 |
| elo_diff | 1011986.190 | 0.053 |
| diff_net_rating_ewm8 | 976507.605 | 0.051 |
| diff_pie_std | 489819.287 | 0.026 |
| diff_pie_ewm8 | 296921.651 | 0.016 |
| diff_min_lost_G | 285965.850 | 0.015 |
| diff_b2b | 274958.501 | 0.014 |
| diff_def_rim_fgm_ewm8 | 203718.747 | 0.011 |
| diff_min_lost_F | 158892.109 | 0.008 |
| diff_def_rim_fgm_l5 | 114990.229 | 0.006 |

### total (points)

ridge: alpha = 10000.0 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.5, 'min_child_samples': 100, 'num_leaves': 4}, 'rounds': 662, 'n_train': 10749, 'refit_rounds': 964}. Network: {'combo': {'depth': 2, 'dropout': 0.5, 'weight_decay': 0.01, 'width': 64}, 'epochs': 10, 'n_train': 10749}.

**live**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 335 | 16.1257 | 20.5217 | -0.1319 | -7.0044 |
| season_pts | 335 | 15.9501 | 19.9874 | -0.0737 | 4.0247 |
| ridge | 335 | 15.3059 | 19.1409 | 0.0153 | 4.6534 |
| lightgbm | 335 | 15.1602 | 18.9311 | 0.0368 | 3.3353 |
| nn | 335 | 15.0351 | 18.8617 | 0.0438 | 3.4251 |
| nn+k5 | 335 | 15.1493 | 18.9828 | 0.0315 | 4.0392 |

Top LightGBM features by gain (total):

| feature | gain | share |
|---|---|---|
| away_pts_ewm8 | 7729755.506 | 0.117 |
| home_pts_ewm8 | 6895052.243 | 0.105 |
| away_opp_pts_ewm8 | 5785868.621 | 0.088 |
| away_pts_std | 5053649.640 | 0.077 |
| home_pts_std | 4312160.799 | 0.066 |
| home_opp_pts_std | 4291905.219 | 0.065 |
| home_opp_pts_ewm8 | 3589126.679 | 0.055 |
| away_pace_ewm8 | 2672028.290 | 0.041 |
| home_pace_ewm8 | 2412002.391 | 0.037 |
| home_pts_l10 | 1490751.502 | 0.023 |
| away_pts_l10 | 1077389.278 | 0.016 |
| home_pace_std | 939330.522 | 0.014 |
| away_poss_ewm8 | 875134.609 | 0.013 |
| home_opp_pts_l10 | 631937.470 | 0.010 |
| away_opp_pts_std | 554730.483 | 0.008 |

## Player model

557 features. Rows: players available for the game (played or coach_decision; coach's decision counts as 0). Fit rows: 390,303. live: 8,801.

### min

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'regression'}, 'rounds': 1084, 'n_train': 265836, 'refit_rounds': 1592}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

**live**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 8801 | 10.7236 | 12.4782 | -0.0027 | 0.6501 |
| ewm8 | 8801 | 6.4270 | 8.3649 | 0.5494 | 2.4237 |
| ridge | 8801 | 5.6661 | 7.3555 | 0.6516 | 0.1618 |
| lightgbm | 8801 | 5.0697 | 6.6518 | 0.7151 | 0.0573 |
| nn | 8801 | 5.1816 | 6.8954 | 0.6938 | 0.0644 |
| nn+k5 | 8801 | 5.0839 | 6.7056 | 0.7104 | 0.0608 |

Top LightGBM features by gain (min):

| feature | gain | share |
|---|---|---|
| min_l5 | 141984009.685 | 0.356 |
| poss_l5 | 73389733.908 | 0.184 |
| min_l10 | 28028607.518 | 0.070 |
| dist_miles_l5 | 19687844.431 | 0.049 |
| min_ewm8 | 18779296.744 | 0.047 |
| poss_l10 | 16476390.211 | 0.041 |
| dist_miles_ewm8 | 15155629.352 | 0.038 |
| dist_miles_l10 | 10399843.077 | 0.026 |
| team_min_lost | 4905377.637 | 0.012 |
| gp | 3753286.094 | 0.009 |

### pts

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 1272, 'n_train': 265836, 'refit_rounds': 1868}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

**live**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 8801 | 7.0566 | 8.7262 | -0.0004 | 0.1822 |
| ewm8 | 8801 | 4.7041 | 5.9656 | 0.5324 | 1.2677 |
| ridge | 8801 | 4.2804 | 5.6590 | 0.5793 | 0.3330 |
| lightgbm | 8801 | 4.0966 | 5.5260 | 0.5988 | 0.1886 |
| nn | 8801 | 4.1444 | 5.5702 | 0.5924 | 0.3640 |
| nn+k5 | 8801 | 4.1065 | 5.5291 | 0.5983 | 0.2763 |

Top LightGBM features by gain (pts):

| feature | gain | share |
|---|---|---|
| pts_ewm8 | 8032063.572 | 0.459 |
| pts_l10 | 1912933.677 | 0.109 |
| pts_l5 | 1063666.097 | 0.061 |
| fgm_l10 | 721276.856 | 0.041 |
| fgm_std | 530861.476 | 0.030 |
| fgm_ewm8 | 505207.596 | 0.029 |
| dist_miles_l5 | 345165.479 | 0.020 |
| fga_l5 | 344152.646 | 0.020 |
| poss_l5 | 320413.128 | 0.018 |
| min_l5 | 254794.176 | 0.015 |

### reb

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 15, 'objective': 'poisson'}, 'rounds': 2299, 'n_train': 265836, 'refit_rounds': 3375}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

**live**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 8801 | 2.6819 | 3.3607 | -0.0034 | 0.1966 |
| ewm8 | 8801 | 1.9756 | 2.5495 | 0.4225 | 0.5093 |
| ridge | 8801 | 1.8087 | 2.4093 | 0.4843 | 0.1143 |
| lightgbm | 8801 | 1.7136 | 2.3264 | 0.5192 | -0.0330 |
| nn | 8801 | 1.7306 | 2.3462 | 0.5110 | 0.0442 |
| nn+k5 | 8801 | 1.7170 | 2.3274 | 0.5187 | 0.0056 |

Top LightGBM features by gain (reb):

| feature | gain | share |
|---|---|---|
| reb_ewm8 | 1706984.855 | 0.264 |
| reb_l10 | 947939.746 | 0.147 |
| reb_l5 | 890171.784 | 0.138 |
| reb_chances_l5 | 407358.352 | 0.063 |
| reb_chances_ewm8 | 301129.438 | 0.047 |
| dreb_ewm8 | 237631.772 | 0.037 |
| reb_std | 204519.000 | 0.032 |
| dreb_chances_ewm8 | 160347.543 | 0.025 |
| dist_miles_l5 | 119467.361 | 0.018 |
| team_min_lost | 93128.836 | 0.014 |

### ast

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 674, 'n_train': 265836, 'refit_rounds': 990}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

**live**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 8801 | 1.8660 | 2.4739 | -0.0005 | -0.0558 |
| ewm8 | 8801 | 1.3236 | 1.7797 | 0.4822 | 0.2774 |
| ridge | 8801 | 1.2336 | 1.7168 | 0.5182 | 0.0968 |
| lightgbm | 8801 | 1.1808 | 1.6839 | 0.5365 | 0.0214 |
| nn | 8801 | 1.1895 | 1.6822 | 0.5374 | 0.0379 |
| nn+k5 | 8801 | 1.1826 | 1.6787 | 0.5393 | 0.0297 |

Top LightGBM features by gain (ast):

| feature | gain | share |
|---|---|---|
| ast_l10 | 2095809.111 | 0.395 |
| ast_ewm8 | 1571401.955 | 0.296 |
| touches_l5 | 260433.185 | 0.049 |
| ast_std | 198360.799 | 0.037 |
| ast_l5 | 168729.284 | 0.032 |
| touches_l10 | 79072.450 | 0.015 |
| touches_ewm8 | 70833.536 | 0.013 |
| dist_miles_l5 | 57393.035 | 0.011 |
| team_min_lost | 48760.669 | 0.009 |
| passes_made_l5 | 41341.126 | 0.008 |

### fg3m

ridge alpha = 1.0; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 692, 'n_train': 265836, 'refit_rounds': 1016}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

**live**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 8801 | 1.0589 | 1.4174 | -0.0070 | -0.1182 |
| ewm8 | 8801 | 0.8417 | 1.1725 | 0.3110 | 0.1258 |
| ridge | 8801 | 0.8060 | 1.1440 | 0.3440 | 0.0298 |
| lightgbm | 8801 | 0.7766 | 1.1314 | 0.3584 | 0.0103 |
| nn | 8801 | 0.7812 | 1.1310 | 0.3589 | 0.0279 |
| nn+k5 | 8801 | 0.7778 | 1.1294 | 0.3607 | 0.0191 |

Top LightGBM features by gain (fg3m):

| feature | gain | share |
|---|---|---|
| fg3a_ewm8 | 951763.561 | 0.330 |
| fg3m_ewm8 | 652663.437 | 0.226 |
| fg3a_l10 | 405150.189 | 0.141 |
| fg3a_l5 | 226599.417 | 0.079 |
| fg3m_std | 104053.194 | 0.036 |
| fg3m_l10 | 34596.938 | 0.012 |
| fg3a_std | 30745.292 | 0.011 |
| team_min_lost | 22631.874 | 0.008 |
| dist_miles_l5 | 21278.404 | 0.007 |
| min_l5 | 19930.180 | 0.007 |

Total run time: 63.9 min.
