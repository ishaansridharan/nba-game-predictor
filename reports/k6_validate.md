# K6 validate stage

Run 2026-12-07 19:37 UTC. Versions: {"python": "3.13.18", "pandas": "2.3.3", "numpy": "2.1.3", "sklearn": "1.6.1", "lightgbm": "4.6.0", "torch": "2.11.0+cpu"}.

Seasons read: 2013-14, 2014-15, 2015-16, 2016-17, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22, 2022-23.

| split | seasons |
|---|---|
| train | 2013-14, 2014-15, 2015-16, 2016-17, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22 |
| validation | 2022-23 |
| test | 2023-24, 2024-25, 2025-26 |
| live | 2026-27 |

Logistic / ridge / LightGBM settings frozen from k5_choices.json (refit on the training seasons, not re-tuned); only the networks are tuned.

## Game model

1258 built features; inputs per target: home_win diff, margin diff, total raw. Fit rows: 10,749 games (2013-14 to 2021-22). validation: 1,230.

### home_win (probability)

logistic: C = 0.0003 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.2, 'min_child_samples': 20, 'num_leaves': 4}, 'rounds': 663, 'n_train': 10749}. Network: {'combo': {'depth': 1, 'dropout': 0.3, 'weight_decay': 1.0, 'width': 32}, 'epochs': 32, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 20 is at the low end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.2 is at the low end of [0.2, 0.5].
- **Edge of the tuning range:** nn width = 32 is at the low end of [32, 64, 128].
- **Edge of the tuning range:** nn depth = 1 is at the low end of [1, 2].
- **Edge of the tuning range:** nn dropout = 0.3 is at the low end of [0.3, 0.5].
- **Edge of the tuning range:** nn weight_decay = 1.0 is at the high end of [0.01, 1.0].
**validation**

| method | n | log_loss | brier | accuracy | ece |
|---|---|---|---|---|---|
| home_rate | 1230 | 0.6803 | 0.2436 | 0.5805 | 0.0089 |
| elo | 1230 | 0.6490 | 0.2283 | 0.6285 | 0.0287 |
| logistic | 1230 | 0.6333 | 0.2214 | 0.6455 | 0.0350 |
| lightgbm | 1230 | 0.6339 | 0.2215 | 0.6496 | 0.0265 |
| nn | 1230 | 0.6285 | 0.2192 | 0.6455 | 0.0284 |
| nn+k5 | 1230 | 0.6300 | 0.2199 | 0.6496 | 0.0250 |

Calibration on validation (games, mean predicted and observed home-win rate, by predicted-probability bin):

| bin | elo games | elo predicted | elo observed | logistic games | logistic predicted | logistic observed | lightgbm games | lightgbm predicted | lightgbm observed | nn games | nn predicted | nn observed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.1-0.2 | 8 | 0.182 | 0.375 | 4 | 0.181 | 0.000 | 3 | 0.189 | 0.333 | 18 | 0.175 | 0.222 |
| 0.2-0.3 | 61 | 0.272 | 0.344 | 57 | 0.256 | 0.298 | 87 | 0.255 | 0.322 | 70 | 0.261 | 0.286 |
| 0.3-0.4 | 121 | 0.352 | 0.372 | 131 | 0.354 | 0.344 | 117 | 0.354 | 0.316 | 154 | 0.355 | 0.383 |
| 0.4-0.5 | 207 | 0.454 | 0.483 | 204 | 0.454 | 0.471 | 220 | 0.453 | 0.477 | 228 | 0.456 | 0.491 |
| 0.5-0.6 | 314 | 0.553 | 0.592 | 276 | 0.551 | 0.594 | 243 | 0.552 | 0.593 | 247 | 0.553 | 0.587 |
| 0.6-0.7 | 286 | 0.646 | 0.650 | 283 | 0.651 | 0.615 | 254 | 0.652 | 0.657 | 240 | 0.650 | 0.662 |
| 0.7-0.8 | 165 | 0.745 | 0.715 | 194 | 0.743 | 0.789 | 214 | 0.744 | 0.738 | 184 | 0.743 | 0.772 |
| 0.8-0.9 | 67 | 0.839 | 0.806 | 77 | 0.837 | 0.792 | 88 | 0.840 | 0.795 | 77 | 0.846 | 0.805 |
| 0.9-1.0 | 1 | 0.907 | 1.000 | 4 | 0.913 | 1.000 | 4 | 0.910 | 1.000 | 12 | 0.926 | 0.917 |

Top LightGBM features by gain (home_win):

| feature | gain | share |
|---|---|---|
| diff_elo | 8663.757 | 0.171 |
| elo_prob_home | 3776.651 | 0.074 |
| diff_plus_minus_std | 2635.034 | 0.052 |
| diff_pie_std | 2516.282 | 0.050 |
| elo_diff | 2273.753 | 0.045 |
| diff_net_rating_std | 1994.660 | 0.039 |
| diff_win_ewm8 | 1804.285 | 0.036 |
| diff_min_lost | 1412.204 | 0.028 |
| diff_plus_minus_ewm8 | 1212.093 | 0.024 |
| diff_win_std | 1179.290 | 0.023 |
| diff_plus_minus_l10 | 1091.225 | 0.021 |
| diff_pie_ewm8 | 1075.213 | 0.021 |
| diff_net_rating_ewm8 | 865.521 | 0.017 |
| diff_min_lost_G | 585.863 | 0.012 |
| diff_secondary_ast_std | 419.885 | 0.008 |

**Walk-forward check (home_win log loss, chosen settings, each season fit on all earlier seasons; the validation season's row is optimistic for the tuned models):**

| season | elo | home_rate | lightgbm | logistic | nn |
|---|---|---|---|---|---|
| 2016-17 | 0.6271 | 0.6791 | 0.6217 | 0.6159 | 0.6261 |
| 2017-18 | 0.6159 | 0.6807 | 0.6187 | 0.6205 | 0.6306 |
| 2018-19 | 0.6153 | 0.6761 | 0.6076 | 0.6082 | 0.6096 |
| 2019-20 | 0.6267 | 0.6899 | 0.6246 | 0.6221 | 0.6230 |
| 2020-21 | 0.6437 | 0.6920 | 0.6435 | 0.6414 | 0.6435 |
| 2021-22 | 0.6324 | 0.6913 | 0.6283 | 0.6272 | 0.6285 |
| 2022-23 | 0.6490 | 0.6803 | 0.6339 | 0.6333 | 0.6295 |

Accuracy:

| season | elo | home_rate | lightgbm | logistic | nn |
|---|---|---|---|---|---|
| 2016-17 | 0.6463 | 0.5837 | 0.6610 | 0.6675 | 0.6569 |
| 2017-18 | 0.6455 | 0.5789 | 0.6585 | 0.6691 | 0.6390 |
| 2018-19 | 0.6480 | 0.5927 | 0.6707 | 0.6577 | 0.6569 |
| 2019-20 | 0.6449 | 0.5515 | 0.6516 | 0.6534 | 0.6506 |
| 2020-21 | 0.6259 | 0.5435 | 0.6241 | 0.6306 | 0.6269 |
| 2021-22 | 0.6618 | 0.5439 | 0.6610 | 0.6455 | 0.6504 |
| 2022-23 | 0.6285 | 0.5805 | 0.6496 | 0.6455 | 0.6480 |

Mean predicted home-win probability (observed = actual home-win rate):

| season | elo | home_rate | lightgbm | logistic | nn | observed |
|---|---|---|---|---|---|---|
| 2016-17 | 0.582 | 0.581 | 0.578 | 0.583 | 0.564 | 0.584 |
| 2017-18 | 0.581 | 0.582 | 0.582 | 0.586 | 0.571 | 0.579 |
| 2018-19 | 0.579 | 0.581 | 0.583 | 0.580 | 0.565 | 0.593 |
| 2019-20 | 0.565 | 0.583 | 0.576 | 0.580 | 0.566 | 0.551 |
| 2020-21 | 0.540 | 0.579 | 0.577 | 0.576 | 0.562 | 0.544 |
| 2021-22 | 0.546 | 0.575 | 0.565 | 0.574 | 0.555 | 0.544 |
| 2022-23 | 0.563 | 0.572 | 0.569 | 0.571 | 0.558 | 0.580 |

### margin (points)

ridge: alpha = 10000.0 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.5, 'min_child_samples': 20, 'num_leaves': 4}, 'rounds': 668, 'n_train': 10749}. Network: {'combo': {'depth': 1, 'dropout': 0.3, 'weight_decay': 1.0, 'width': 64}, 'epochs': 15, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 20 is at the low end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.5 is at the high end of [0.2, 0.5].
- **Edge of the tuning range:** nn depth = 1 is at the low end of [1, 2].
- **Edge of the tuning range:** nn dropout = 0.3 is at the low end of [0.3, 0.5].
- **Edge of the tuning range:** nn weight_decay = 1.0 is at the high end of [0.01, 1.0].
**validation**

| method | n | mae | rmse | r2 | bias | win_accuracy |
|---|---|---|---|---|---|---|
| constant | 1230 | 10.8935 | 13.6651 | -0.0002 | -0.2065 | 0.5805 |
| elo | 1230 | 10.2186 | 12.9811 | 0.0974 | -0.5452 | 0.6276 |
| ridge | 1230 | 9.9645 | 12.7026 | 0.1357 | -0.3144 | 0.6488 |
| lightgbm | 1230 | 9.9309 | 12.6843 | 0.1382 | -0.4005 | 0.6520 |
| nn | 1230 | 9.9004 | 12.6359 | 0.1448 | -0.3849 | 0.6553 |
| nn+k5 | 1230 | 9.9273 | 12.6621 | 0.1412 | -0.3497 | 0.6553 |

Top LightGBM features by gain (margin):

| feature | gain | share |
|---|---|---|
| diff_elo | 1485043.323 | 0.129 |
| elo_prob_home | 1093384.730 | 0.095 |
| diff_plus_minus_std | 1088965.100 | 0.094 |
| diff_plus_minus_ewm8 | 940805.665 | 0.081 |
| diff_net_rating_std | 609867.002 | 0.053 |
| diff_min_lost | 509723.001 | 0.044 |
| elo_diff | 478407.726 | 0.041 |
| diff_net_rating_ewm8 | 443473.959 | 0.038 |
| diff_pie_std | 427705.090 | 0.037 |
| diff_pie_ewm8 | 230640.548 | 0.020 |
| diff_win_std | 183506.949 | 0.016 |
| diff_min_lost_G | 159810.241 | 0.014 |
| diff_b2b | 140761.719 | 0.012 |
| diff_max_min_out | 81583.929 | 0.007 |
| diff_min_lost_F | 78203.089 | 0.007 |

### total (points)

ridge: alpha = 10000.0 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.5, 'min_child_samples': 100, 'num_leaves': 4}, 'rounds': 662, 'n_train': 10749}. Network: {'combo': {'depth': 2, 'dropout': 0.5, 'weight_decay': 0.01, 'width': 64}, 'epochs': 10, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 100 is at the high end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.5 is at the high end of [0.2, 0.5].
- **Edge of the tuning range:** nn depth = 2 is at the high end of [1, 2].
- **Edge of the tuning range:** nn dropout = 0.5 is at the high end of [0.3, 0.5].
- **Edge of the tuning range:** nn weight_decay = 0.01 is at the low end of [0.01, 1.0].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 1230 | 20.2299 | 25.2435 | -0.6783 | -16.0480 |
| season_pts | 1230 | 15.0648 | 19.4266 | 0.0061 | -3.4088 |
| ridge | 1230 | 14.5543 | 18.7236 | 0.0767 | -1.5550 |
| lightgbm | 1230 | 14.6743 | 18.8545 | 0.0637 | -1.3701 |
| nn | 1230 | 14.5589 | 18.6968 | 0.0793 | -0.9080 |
| nn+k5 | 1230 | 14.5432 | 18.6974 | 0.0793 | -1.2315 |

Top LightGBM features by gain (total):

| feature | gain | share |
|---|---|---|
| home_pts_ewm8 | 3992354.937 | 0.102 |
| away_pts_ewm8 | 3284479.373 | 0.084 |
| home_opp_pts_std | 2975248.094 | 0.076 |
| away_opp_pts_ewm8 | 2698993.689 | 0.069 |
| away_pace_ewm8 | 2384613.802 | 0.061 |
| home_pace_std | 2040270.089 | 0.052 |
| home_opp_pts_ewm8 | 1779889.583 | 0.045 |
| away_pts_l10 | 1504328.439 | 0.038 |
| away_opp_pts_std | 1196706.700 | 0.031 |
| home_pts_l10 | 1070895.103 | 0.027 |
| home_pts_std | 907507.701 | 0.023 |
| away_pts_std | 814850.530 | 0.021 |
| away_pace_std | 797528.822 | 0.020 |
| home_pace_ewm8 | 754090.886 | 0.019 |
| away_pace_l10 | 464024.902 | 0.012 |

## Player model

557 features. Rows: players available for the game (played or coach_decision; coach's decision counts as 0). Fit rows: 265,836. validation: 31,012.

### min

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'regression'}, 'rounds': 1084, 'n_train': 265836}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

- **Edge of the tuning range:** ridge = 0.01 is at the low end of [0.01, 0.1, 1, 10, 100, 1000].
- **Edge of the tuning range:** nn width = 512 is at the high end of [256, 512].
- **Edge of the tuning range:** nn depth = 2 is at the low end of [2, 3].
- **Edge of the tuning range:** nn dropout = 0.3 is at the high end of [0.1, 0.3].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 11.1940 | 12.9420 | -0.0007 | 0.3501 |
| ewm8 | 31012 | 6.3605 | 8.1544 | 0.6027 | 1.8287 |
| ridge | 31012 | 5.5755 | 7.2002 | 0.6903 | -0.0088 |
| lightgbm | 31012 | 5.1809 | 6.7560 | 0.7273 | 0.1288 |
| nn | 31012 | 5.2108 | 6.8233 | 0.7218 | 0.0952 |
| nn+k5 | 31012 | 5.1509 | 6.7294 | 0.7294 | 0.1120 |

Top LightGBM features by gain (min):

| feature | gain | share |
|---|---|---|
| min_l5 | 94713643.943 | 0.360 |
| poss_l5 | 48914807.291 | 0.186 |
| min_l10 | 17279269.451 | 0.066 |
| dist_miles_l5 | 12259068.746 | 0.047 |
| min_ewm8 | 12147410.098 | 0.046 |
| poss_l10 | 10823250.242 | 0.041 |
| dist_miles_ewm8 | 10132292.073 | 0.039 |
| dist_miles_l10 | 8379985.197 | 0.032 |
| gp | 2582336.086 | 0.010 |
| team_min_lost | 2197739.318 | 0.008 |

### pts

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 1272, 'n_train': 265836}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

- **Edge of the tuning range:** ridge = 0.01 is at the low end of [0.01, 0.1, 1, 10, 100, 1000].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 7.3013 | 9.2124 | -0.0026 | -0.4717 |
| ewm8 | 31012 | 4.6114 | 5.9240 | 0.5854 | 0.6122 |
| ridge | 31012 | 4.2627 | 5.6794 | 0.6189 | -0.0507 |
| lightgbm | 31012 | 4.1546 | 5.5989 | 0.6297 | -0.1583 |
| nn | 31012 | 4.1360 | 5.5929 | 0.6304 | 0.0018 |
| nn+k5 | 31012 | 4.1267 | 5.5762 | 0.6327 | -0.0783 |

Top LightGBM features by gain (pts):

| feature | gain | share |
|---|---|---|
| pts_ewm8 | 5045512.439 | 0.450 |
| pts_l10 | 1209547.383 | 0.108 |
| pts_l5 | 763437.988 | 0.068 |
| fgm_l10 | 370639.588 | 0.033 |
| fgm_std | 344425.217 | 0.031 |
| fgm_ewm8 | 330660.511 | 0.030 |
| fga_l5 | 233057.880 | 0.021 |
| fga_ewm8 | 228804.377 | 0.020 |
| dist_miles_l5 | 227684.821 | 0.020 |
| poss_l5 | 179272.977 | 0.016 |

### reb

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 15, 'objective': 'poisson'}, 'rounds': 2299, 'n_train': 265836}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

- **Edge of the tuning range:** ridge = 0.01 is at the low end of [0.01, 0.1, 1, 10, 100, 1000].
- **Edge of the tuning range:** num_leaves = 15 is at the low end of [15, 31, 127].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 2.7557 | 3.4881 | -0.0009 | 0.1072 |
| ewm8 | 31012 | 1.9759 | 2.5398 | 0.4693 | 0.3860 |
| ridge | 31012 | 1.8077 | 2.4236 | 0.5167 | 0.0171 |
| lightgbm | 31012 | 1.7577 | 2.3753 | 0.5358 | 0.0003 |
| nn | 31012 | 1.7448 | 2.3789 | 0.5344 | -0.0068 |
| nn+k5 | 31012 | 1.7410 | 2.3665 | 0.5392 | -0.0032 |

Top LightGBM features by gain (reb):

| feature | gain | share |
|---|---|---|
| reb_ewm8 | 1098003.273 | 0.253 |
| reb_l10 | 557396.888 | 0.128 |
| dreb_chances_ewm8 | 468424.886 | 0.108 |
| reb_l5 | 378292.126 | 0.087 |
| reb_chances_ewm8 | 318948.940 | 0.074 |
| reb_chances_l5 | 284586.436 | 0.066 |
| reb_std | 134237.066 | 0.031 |
| dist_miles_l5 | 75964.049 | 0.018 |
| min_l5 | 48386.581 | 0.011 |
| poss_l5 | 42279.002 | 0.010 |

### ast

ridge alpha = 0.01; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 674, 'n_train': 265836}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

- **Edge of the tuning range:** ridge = 0.01 is at the low end of [0.01, 0.1, 1, 10, 100, 1000].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 1.8885 | 2.5558 | -0.0022 | -0.1186 |
| ewm8 | 31012 | 1.2248 | 1.6801 | 0.5669 | 0.1122 |
| ridge | 31012 | 1.1496 | 1.6334 | 0.5907 | -0.0370 |
| lightgbm | 31012 | 1.1280 | 1.6127 | 0.6010 | -0.0239 |
| nn | 31012 | 1.1292 | 1.6131 | 0.6008 | 0.0284 |
| nn+k5 | 31012 | 1.1240 | 1.6073 | 0.6037 | 0.0023 |

Top LightGBM features by gain (ast):

| feature | gain | share |
|---|---|---|
| ast_l10 | 1387270.912 | 0.395 |
| ast_ewm8 | 1039731.935 | 0.296 |
| touches_l5 | 174558.868 | 0.050 |
| ast_std | 170046.637 | 0.048 |
| ast_l5 | 105660.375 | 0.030 |
| touches_l10 | 62877.340 | 0.018 |
| touches_ewm8 | 47651.782 | 0.014 |
| dist_miles_l5 | 35406.179 | 0.010 |
| ast_pct_std | 27718.843 | 0.008 |
| poss_l5 | 24888.127 | 0.007 |

### fg3m

ridge alpha = 1.0; LightGBM: {'combo': {'num_leaves': 31, 'objective': 'poisson'}, 'rounds': 692, 'n_train': 265836}. Network (all stats): {'combo': {'depth': 2, 'dropout': 0.3, 'weight_decay': 0.0001, 'width': 512}, 'epochs': 10, 'n_train': 265836, 'targets': ['min', 'pts', 'reb', 'ast', 'fg3m']}.

**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 31012 | 1.0498 | 1.4319 | -0.0109 | -0.1487 |
| ewm8 | 31012 | 0.7926 | 1.1415 | 0.3575 | 0.0713 |
| ridge | 31012 | 0.7697 | 1.1217 | 0.3796 | 0.0094 |
| lightgbm | 31012 | 0.7496 | 1.1153 | 0.3866 | 0.0028 |
| nn | 31012 | 0.7474 | 1.1131 | 0.3891 | 0.0158 |
| nn+k5 | 31012 | 0.7460 | 1.1120 | 0.3903 | 0.0093 |

Top LightGBM features by gain (fg3m):

| feature | gain | share |
|---|---|---|
| fg3a_ewm8 | 574627.333 | 0.301 |
| fg3m_ewm8 | 474873.596 | 0.249 |
| fg3a_l10 | 253003.307 | 0.133 |
| fg3a_l5 | 192869.421 | 0.101 |
| fg3m_std | 67380.707 | 0.035 |
| fg3m_l10 | 22868.412 | 0.012 |
| fg3a_std | 22392.948 | 0.012 |
| min_l5 | 11416.067 | 0.006 |
| team_min_lost | 10543.935 | 0.006 |
| dist_miles_l5 | 10205.206 | 0.005 |

Total run time: 69.4 min.
