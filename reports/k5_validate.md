# K5 validate stage (game model only)

Run 2026-12-07 17:27 UTC. Versions: {"python": "3.13.18", "pandas": "2.3.3", "numpy": "2.1.3", "sklearn": "1.6.1", "lightgbm": "4.6.0"}.

Seasons read: 2013-14, 2014-15, 2015-16, 2016-17, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22, 2022-23.

| split | seasons |
|---|---|
| train | 2013-14, 2014-15, 2015-16, 2016-17, 2017-18, 2018-19, 2019-20, 2020-21, 2021-22 |
| validation | 2022-23 |
| test | 2023-24, 2024-25, 2025-26 |
| live | 2026-27 |

## Game model

1258 built features; inputs per target: home_win diff, margin diff, total raw. Fit rows: 10,749 games (2013-14 to 2021-22). validation: 1,230.

### home_win (probability)

logistic: C = 0.0003 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.2, 'min_child_samples': 20, 'num_leaves': 4}, 'rounds': 663, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 20 is at the low end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.2 is at the low end of [0.2, 0.5].
**validation**

| method | n | log_loss | brier | accuracy | ece |
|---|---|---|---|---|---|
| home_rate | 1230 | 0.6803 | 0.2436 | 0.5805 | 0.0089 |
| elo | 1230 | 0.6490 | 0.2283 | 0.6285 | 0.0287 |
| logistic | 1230 | 0.6333 | 0.2214 | 0.6455 | 0.0350 |
| lightgbm | 1230 | 0.6339 | 0.2215 | 0.6496 | 0.0265 |

Calibration on validation (games, mean predicted and observed home-win rate, by predicted-probability bin):

| bin | elo games | elo predicted | elo observed | logistic games | logistic predicted | logistic observed | lightgbm games | lightgbm predicted | lightgbm observed |
|---|---|---|---|---|---|---|---|---|---|
| 0.1-0.2 | 8 | 0.182 | 0.375 | 4 | 0.181 | 0.000 | 3 | 0.189 | 0.333 |
| 0.2-0.3 | 61 | 0.272 | 0.344 | 57 | 0.256 | 0.298 | 87 | 0.255 | 0.322 |
| 0.3-0.4 | 121 | 0.352 | 0.372 | 131 | 0.354 | 0.344 | 117 | 0.354 | 0.316 |
| 0.4-0.5 | 207 | 0.454 | 0.483 | 204 | 0.454 | 0.471 | 220 | 0.453 | 0.477 |
| 0.5-0.6 | 314 | 0.553 | 0.592 | 276 | 0.551 | 0.594 | 243 | 0.552 | 0.593 |
| 0.6-0.7 | 286 | 0.646 | 0.650 | 283 | 0.651 | 0.615 | 254 | 0.652 | 0.657 |
| 0.7-0.8 | 165 | 0.745 | 0.715 | 194 | 0.743 | 0.789 | 214 | 0.744 | 0.738 |
| 0.8-0.9 | 67 | 0.839 | 0.806 | 77 | 0.837 | 0.792 | 88 | 0.840 | 0.795 |
| 0.9-1.0 | 1 | 0.907 | 1.000 | 4 | 0.913 | 1.000 | 4 | 0.910 | 1.000 |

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

| season | elo | home_rate | lightgbm | logistic |
|---|---|---|---|---|
| 2016-17 | 0.6271 | 0.6791 | 0.6217 | 0.6159 |
| 2017-18 | 0.6159 | 0.6807 | 0.6187 | 0.6205 |
| 2018-19 | 0.6153 | 0.6761 | 0.6076 | 0.6082 |
| 2019-20 | 0.6267 | 0.6899 | 0.6246 | 0.6221 |
| 2020-21 | 0.6437 | 0.6920 | 0.6435 | 0.6414 |
| 2021-22 | 0.6324 | 0.6913 | 0.6283 | 0.6272 |
| 2022-23 | 0.6490 | 0.6803 | 0.6339 | 0.6333 |

Accuracy:

| season | elo | home_rate | lightgbm | logistic |
|---|---|---|---|---|
| 2016-17 | 0.6463 | 0.5837 | 0.6610 | 0.6675 |
| 2017-18 | 0.6455 | 0.5789 | 0.6585 | 0.6691 |
| 2018-19 | 0.6480 | 0.5927 | 0.6707 | 0.6577 |
| 2019-20 | 0.6449 | 0.5515 | 0.6516 | 0.6534 |
| 2020-21 | 0.6259 | 0.5435 | 0.6241 | 0.6306 |
| 2021-22 | 0.6618 | 0.5439 | 0.6610 | 0.6455 |
| 2022-23 | 0.6285 | 0.5805 | 0.6496 | 0.6455 |

Mean predicted home-win probability (observed = actual home-win rate):

| season | elo | home_rate | lightgbm | logistic | observed |
|---|---|---|---|---|---|
| 2016-17 | 0.582 | 0.581 | 0.578 | 0.583 | 0.584 |
| 2017-18 | 0.581 | 0.582 | 0.582 | 0.586 | 0.579 |
| 2018-19 | 0.579 | 0.581 | 0.583 | 0.580 | 0.593 |
| 2019-20 | 0.565 | 0.583 | 0.576 | 0.580 | 0.551 |
| 2020-21 | 0.540 | 0.579 | 0.577 | 0.576 | 0.544 |
| 2021-22 | 0.546 | 0.575 | 0.565 | 0.574 | 0.544 |
| 2022-23 | 0.563 | 0.572 | 0.569 | 0.571 | 0.580 |

### margin (points)

ridge: alpha = 10000.0 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.5, 'min_child_samples': 20, 'num_leaves': 4}, 'rounds': 668, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 20 is at the low end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.5 is at the high end of [0.2, 0.5].
**validation**

| method | n | mae | rmse | r2 | bias | win_accuracy |
|---|---|---|---|---|---|---|
| constant | 1230 | 10.8935 | 13.6651 | -0.0002 | -0.2065 | 0.5805 |
| elo | 1230 | 10.2186 | 12.9811 | 0.0974 | -0.5452 | 0.6276 |
| ridge | 1230 | 9.9645 | 12.7026 | 0.1357 | -0.3144 | 0.6488 |
| lightgbm | 1230 | 9.9309 | 12.6843 | 0.1382 | -0.4005 | 0.6520 |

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

ridge: alpha = 10000.0 (converged: True); LightGBM: {'combo': {'feature_fraction': 0.5, 'min_child_samples': 100, 'num_leaves': 4}, 'rounds': 662, 'n_train': 10749}.

- **Edge of the tuning range:** min_child_samples = 100 is at the high end of [20, 100].
- **Edge of the tuning range:** feature_fraction = 0.5 is at the high end of [0.2, 0.5].
**validation**

| method | n | mae | rmse | r2 | bias |
|---|---|---|---|---|---|
| constant | 1230 | 20.2299 | 25.2435 | -0.6783 | -16.0480 |
| season_pts | 1230 | 15.0648 | 19.4266 | 0.0061 | -3.4088 |
| ridge | 1230 | 14.5543 | 18.7236 | 0.0767 | -1.5550 |
| lightgbm | 1230 | 14.6743 | 18.8545 | 0.0637 | -1.3701 |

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

Total run time: 10.3 min.
