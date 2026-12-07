# K4 validate stage

Run 2026-12-07 12:17 UTC. Versions: {"python": "3.13.18", "pandas": "2.3.3", "numpy": "2.1.3", "sklearn": "1.6.1", "lightgbm": "4.6.0"}.

Seasons read: 2013-14, 2014-15, 2015-16, 2016-17, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22, 2022-23.

| split | seasons |
|---|---|
| train | 2013-14, 2014-15, 2015-16, 2016-17, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22 |
| validation | 2022-23 |
| test | 2023-24, 2024-25, 2025-26 |
| live | 2026-27 |

## Game model

1258 features. Fit rows: 10,749 games (2013-14 to 2021-22). validation: 1,230.

### home_win (probability)

logistic: C = 0.0003 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.2, 'min_child_samples': 100, 'num_leaves': 8}, 'rounds': 453, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 100 is at the high end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.2 is at the low end of [0.2, 0.5].
**validation**

| method | n | log_loss | brier | accuracy | ece |
|---|---|---|---|---|---|
| home_rate | 1230 | 0.6803 | 0.2436 | 0.5805 | 0.0089 |
| elo | 1230 | 0.6470 | 0.2274 | 0.6276 | 0.0271 |
| logistic | 1230 | 0.6352 | 0.2223 | 0.6382 | 0.0385 |
| lightgbm | 1230 | 0.6360 | 0.2226 | 0.6407 | 0.0427 |

Calibration on validation (games, mean predicted and observed home-win rate, by predicted-probability bin):

| bin | elo games | elo predicted | elo observed | logistic games | logistic predicted | logistic observed | lightgbm games | lightgbm predicted | lightgbm observed |
|---|---|---|---|---|---|---|---|---|---|
| 0.1-0.2 | 6 | 0.181 | 0.333 | 11 | 0.181 | 0.182 | 4 | 0.195 | 0.000 |
| 0.2-0.3 | 49 | 0.268 | 0.327 | 90 | 0.258 | 0.289 | 104 | 0.259 | 0.298 |
| 0.3-0.4 | 120 | 0.352 | 0.392 | 148 | 0.351 | 0.466 | 156 | 0.352 | 0.442 |
| 0.4-0.5 | 191 | 0.453 | 0.466 | 214 | 0.454 | 0.463 | 226 | 0.452 | 0.478 |
| 0.5-0.6 | 304 | 0.553 | 0.566 | 294 | 0.550 | 0.571 | 259 | 0.552 | 0.587 |
| 0.6-0.7 | 301 | 0.647 | 0.664 | 253 | 0.651 | 0.704 | 249 | 0.649 | 0.695 |
| 0.7-0.8 | 171 | 0.744 | 0.690 | 169 | 0.741 | 0.769 | 171 | 0.742 | 0.772 |
| 0.8-0.9 | 86 | 0.836 | 0.791 | 49 | 0.836 | 0.816 | 61 | 0.837 | 0.803 |
| 0.9-1.0 | 2 | 0.904 | 1.000 | 2 | 0.912 | 1.000 | 0 |  |  |

Top LightGBM features by gain (home_win):

| feature | gain | share |
|---|---|---|
| elo_prob_home | 8816.780 | 0.137 |
| elo_diff | 4268.776 | 0.066 |
| home_plus_minus_ewm8 | 1744.631 | 0.027 |
| home_net_rating_std | 1463.150 | 0.023 |
| home_elo | 1460.609 | 0.023 |
| away_elo | 1236.118 | 0.019 |
| home_pie_std | 1094.560 | 0.017 |
| home_plus_minus_std | 1082.727 | 0.017 |
| home_win_std | 1076.898 | 0.017 |
| away_plus_minus_ewm8 | 1019.823 | 0.016 |
| home_pie_ewm8 | 915.911 | 0.014 |
| away_net_rating_ewm8 | 763.036 | 0.012 |
| away_net_rating_std | 704.717 | 0.011 |
| away_win_std | 687.921 | 0.011 |
| away_max_min_out | 678.844 | 0.011 |

**Walk-forward check (home_win log loss, chosen settings, each season fit on all earlier seasons; the validation season's row is optimistic for the tuned models):**

| season | elo | home_rate | lightgbm | logistic |
|---|---|---|---|---|
| 2016-17 | 0.6270 | 0.6791 | 0.6234 | 0.6239 |
| 2017-18 | 0.6148 | 0.6807 | 0.6185 | 0.6221 |
| 2018-19 | 0.6150 | 0.6761 | 0.6079 | 0.6102 |
| 2019-20 | 0.6293 | 0.6899 | 0.6235 | 0.6242 |
| 2020-21 | 0.6470 | 0.6920 | 0.6433 | 0.6393 |
| 2021-22 | 0.6351 | 0.6913 | 0.6283 | 0.6285 |
| 2022-23 | 0.6470 | 0.6803 | 0.6360 | 0.6352 |

Accuracy:

| season | elo | home_rate | lightgbm | logistic |
|---|---|---|---|---|
| 2016-17 | 0.6488 | 0.5837 | 0.6488 | 0.6618 |
| 2017-18 | 0.6496 | 0.5789 | 0.6602 | 0.6659 |
| 2018-19 | 0.6472 | 0.5927 | 0.6626 | 0.6504 |
| 2019-20 | 0.6440 | 0.5515 | 0.6412 | 0.6393 |
| 2020-21 | 0.6185 | 0.5435 | 0.6278 | 0.6361 |
| 2021-22 | 0.6480 | 0.5439 | 0.6569 | 0.6472 |
| 2022-23 | 0.6276 | 0.5805 | 0.6407 | 0.6382 |

### margin (points)

ridge: alpha = 10000.0 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.5, 'min_child_samples': 100, 'num_leaves': 8}, 'rounds': 251, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 100 is at the high end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.5 is at the high end of [0.2, 0.5].
**validation**

| method | n | mae | rmse | r2 | bias | win_accuracy |
|---|---|---|---|---|---|---|
| constant | 1230 | 10.8935 | 13.6651 | -0.0002 | -0.2065 | 0.5805 |
| elo | 1230 | 10.1860 | 12.9509 | 0.1016 | -0.1912 | 0.6301 |
| ridge | 1230 | 9.9744 | 12.7350 | 0.1313 | -0.9731 | 0.6472 |
| lightgbm | 1230 | 9.9698 | 12.7079 | 0.1350 | -0.7793 | 0.6528 |

Top LightGBM features by gain (margin):

| feature | gain | share |
|---|---|---|
| elo_prob_home | 3445549.891 | 0.306 |
| elo_diff | 1492689.925 | 0.132 |
| home_plus_minus_std | 255030.404 | 0.023 |
| home_plus_minus_ewm8 | 247313.653 | 0.022 |
| home_net_rating_std | 219377.060 | 0.019 |
| home_elo | 213598.257 | 0.019 |
| home_min_lost | 209298.759 | 0.019 |
| away_plus_minus_std | 197576.488 | 0.018 |
| home_pie_ewm8 | 174316.279 | 0.015 |
| away_max_min_out | 164181.540 | 0.015 |
| home_pie_std | 148662.752 | 0.013 |
| away_min_lost | 139294.659 | 0.012 |
| away_net_rating_std | 134150.358 | 0.012 |
| home_min_lost_G | 130406.141 | 0.012 |
| away_pie_std | 109642.290 | 0.010 |

### total (points)

ridge: alpha = 10000.0 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.5, 'min_child_samples': 100, 'num_leaves': 4}, 'rounds': 698, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 100 is at the high end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.5 is at the high end of [0.2, 0.5].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 1230 | 20.2299 | 25.2435 | -0.6783 | -16.0480 |
| season_pts | 1230 | 15.0648 | 19.4266 | 0.0061 | -3.4088 |
| ridge | 1230 | 14.5543 | 18.7258 | 0.0765 | -1.6109 |
| lightgbm | 1230 | 14.6741 | 18.8545 | 0.0637 | -1.4175 |

Top LightGBM features by gain (total):

| feature | gain | share |
|---|---|---|
| home_pts_ewm8 | 3992341.997 | 0.101 |
| away_pts_ewm8 | 3289022.691 | 0.083 |
| home_opp_pts_std | 2972904.433 | 0.075 |
| away_opp_pts_ewm8 | 2693729.589 | 0.068 |
| away_pace_ewm8 | 2384615.662 | 0.060 |
| home_pace_std | 2036793.588 | 0.051 |
| home_opp_pts_ewm8 | 1779997.492 | 0.045 |
| away_pts_l10 | 1498250.470 | 0.038 |
| away_opp_pts_std | 1196706.700 | 0.030 |
| home_pts_l10 | 1075906.112 | 0.027 |
| home_pts_std | 907507.701 | 0.023 |
| away_pts_std | 814850.530 | 0.021 |
| away_pace_std | 793712.351 | 0.020 |
| home_pace_ewm8 | 754177.688 | 0.019 |
| away_pace_l10 | 460361.162 | 0.012 |

## Player model

557 features. Rows: players available for the game (played or coach_decision; coach's decision counts as 0). Fit rows: 265,836. validation: 31,012.

### min

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'regression'}, 'rounds': 1084, 'n_train': 265836}.

- **Edge of the tuning range:** ridge = 0.01 is at the low end of [0.01, 0.1, 1, 10, 100, 1000].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 11.1940 | 12.9420 | -0.0007 | 0.3501 |
| ewm8 | 31012 | 6.3605 | 8.1544 | 0.6027 | 1.8287 |
| ridge | 31012 | 5.5758 | 7.2002 | 0.6903 | -0.0097 |
| lightgbm | 31012 | 5.1723 | 6.7451 | 0.7282 | 0.1295 |

Top LightGBM features by gain (min):

| feature | gain | share |
|---|---|---|
| min_l5 | 94705361.342 | 0.360 |
| poss_l5 | 48924950.244 | 0.186 |
| min_l10 | 17289680.954 | 0.066 |
| dist_miles_l5 | 12254213.753 | 0.047 |
| min_ewm8 | 12152186.974 | 0.046 |
| poss_l10 | 10813425.729 | 0.041 |
| dist_miles_ewm8 | 10132514.253 | 0.038 |
| dist_miles_l10 | 8363209.179 | 0.032 |
| gp | 2615028.824 | 0.010 |
| team_min_lost | 2167427.737 | 0.008 |

### pts

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 1272, 'n_train': 265836}.

- **Edge of the tuning range:** ridge = 0.01 is at the low end of [0.01, 0.1, 1, 10, 100, 1000].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 7.3013 | 9.2124 | -0.0026 | -0.4717 |
| ewm8 | 31012 | 4.6114 | 5.9240 | 0.5854 | 0.6122 |
| ridge | 31012 | 4.2627 | 5.6794 | 0.6189 | -0.0507 |
| lightgbm | 31012 | 4.1507 | 5.5932 | 0.6304 | -0.1537 |

Top LightGBM features by gain (pts):

| feature | gain | share |
|---|---|---|
| pts_ewm8 | 5044524.641 | 0.450 |
| pts_l10 | 1209970.384 | 0.108 |
| pts_l5 | 761638.993 | 0.068 |
| fgm_l10 | 370459.931 | 0.033 |
| fgm_std | 343936.692 | 0.031 |
| fgm_ewm8 | 331035.135 | 0.030 |
| fga_l5 | 232853.764 | 0.021 |
| fga_ewm8 | 229272.500 | 0.020 |
| dist_miles_l5 | 226501.530 | 0.020 |
| poss_l5 | 179839.961 | 0.016 |

### reb

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 15, 'objective': 'poisson'}, 'rounds': 2299, 'n_train': 265836}.

- **Edge of the tuning range:** ridge = 0.01 is at the low end of [0.01, 0.1, 1, 10, 100, 1000].
- **Edge of the tuning range:** num_leaves = 15 is at the low end of [15, 31, 127].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 2.7557 | 3.4881 | -0.0009 | 0.1072 |
| ewm8 | 31012 | 1.9759 | 2.5398 | 0.4693 | 0.3860 |
| ridge | 31012 | 1.8077 | 2.4236 | 0.5168 | 0.0168 |
| lightgbm | 31012 | 1.7564 | 2.3745 | 0.5361 | -0.0013 |

Top LightGBM features by gain (reb):

| feature | gain | share |
|---|---|---|
| reb_ewm8 | 1098122.798 | 0.253 |
| reb_l10 | 557095.622 | 0.128 |
| dreb_chances_ewm8 | 468328.256 | 0.108 |
| reb_l5 | 378176.738 | 0.087 |
| reb_chances_ewm8 | 319159.607 | 0.074 |
| reb_chances_l5 | 284582.498 | 0.066 |
| reb_std | 134214.997 | 0.031 |
| dist_miles_l5 | 75975.817 | 0.018 |
| min_l5 | 48498.098 | 0.011 |
| poss_l5 | 42450.436 | 0.010 |

### ast

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 674, 'n_train': 265836}.

- **Edge of the tuning range:** ridge = 0.01 is at the low end of [0.01, 0.1, 1, 10, 100, 1000].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 1.8885 | 2.5558 | -0.0022 | -0.1186 |
| ewm8 | 31012 | 1.2248 | 1.6801 | 0.5669 | 0.1122 |
| ridge | 31012 | 1.1495 | 1.6334 | 0.5907 | -0.0369 |
| lightgbm | 31012 | 1.1277 | 1.6125 | 0.6011 | -0.0235 |

Top LightGBM features by gain (ast):

| feature | gain | share |
|---|---|---|
| ast_l10 | 1385450.543 | 0.395 |
| ast_ewm8 | 1039535.227 | 0.296 |
| touches_l5 | 174140.638 | 0.050 |
| ast_std | 170442.172 | 0.049 |
| ast_l5 | 105758.390 | 0.030 |
| touches_l10 | 62731.318 | 0.018 |
| touches_ewm8 | 50152.701 | 0.014 |
| dist_miles_l5 | 35505.520 | 0.010 |
| ast_pct_std | 27234.896 | 0.008 |
| poss_l5 | 24846.713 | 0.007 |

### fg3m

ridge alpha = 1.0; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 692, 'n_train': 265836}.

**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 1.0498 | 1.4319 | -0.0109 | -0.1487 |
| ewm8 | 31012 | 0.7926 | 1.1415 | 0.3575 | 0.0713 |
| ridge | 31012 | 0.7698 | 1.1217 | 0.3796 | 0.0094 |
| lightgbm | 31012 | 0.7487 | 1.1143 | 0.3877 | 0.0018 |

Top LightGBM features by gain (fg3m):

| feature | gain | share |
|---|---|---|
| fg3a_ewm8 | 574323.501 | 0.301 |
| fg3m_ewm8 | 475099.268 | 0.249 |
| fg3a_l10 | 252970.393 | 0.133 |
| fg3a_l5 | 192877.490 | 0.101 |
| fg3m_std | 67568.955 | 0.035 |
| fg3m_l10 | 22815.590 | 0.012 |
| fg3a_std | 22383.346 | 0.012 |
| min_l5 | 11528.745 | 0.006 |
| team_min_lost | 10291.312 | 0.005 |
| dist_miles_l5 | 10229.652 | 0.005 |

Total run time: 174.8 min.
