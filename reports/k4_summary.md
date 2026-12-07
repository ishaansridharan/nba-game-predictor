# K4 summary: models trained on Kaggle, scored once on the test seasons

Settings were chosen on 2022-23 only (validate run 2, `reports/k4_validate.md`), frozen in `configs/k4_choices.json`
(commit f65a2a9), refit on 2013-14..2022-23 and scored once on 2023-24..2025-26 (`reports/k4_test.md`).
"Live" = 2026-27 games played up to source version 566 (324 games).

## Game model: home win probability

| method | test log loss | test Brier | test accuracy | live log loss | live accuracy |
|---|---|---|---|---|---|
| home-court rate | 0.6900 | 0.2484 | 54.7% | 0.6984 | 51.9% |
| Elo only | 0.6069 | 0.2100 | 66.7% | 0.6322 | 62.7% |
| logistic regression | **0.6002** | **0.2068** | **67.5%** | **0.6216** | **66.1%** |
| LightGBM | 0.6024 | 0.2077 | 67.3% | 0.6266 | 65.1% |

By test season, log loss (logistic / LightGBM / Elo): 2023-24 0.604 / 0.603 / 0.613; 2024-25 0.602 / 0.606 / 0.610;
2025-26 0.595 / 0.598 / 0.597.

## Game model: points

| target | constant | baseline | ridge | LightGBM |
|---|---|---|---|---|
| margin RMSE (test) | 15.97 | Elo 14.31 | **14.06** | 14.12 |
| margin: winner picked (test) | 54.7% | Elo 66.7% | **68.0%** | 67.7% |
| total RMSE (test) | 24.52 | season points 19.45 | **18.63** | 18.87 |

## Player model (available players: played or coach's decision), test RMSE

| stat | constant | own EWM-8 average | ridge | LightGBM |
|---|---|---|---|---|
| minutes | 12.72 | 7.83 | 7.05 | **6.65** |
| points | 8.98 | 5.84 | 5.63 | **5.55** |
| rebounds | 3.47 | 2.50 | 2.41 | **2.36** |
| assists | 2.57 | 1.75 | 1.71 | **1.69** |
| threes made | 1.47 | 1.16 | 1.15 | **1.14** |

## Finding: home-win probabilities drift upwards after the training years

Mean predicted vs observed home-win rate:

| season | observed | Elo | logistic | LightGBM |
|---|---|---|---|---|
| 2023-24 | 0.543 | 0.571 | 0.546 | 0.540 |
| 2024-25 | 0.544 | 0.573 | 0.573 | 0.565 |
| 2025-26 | 0.554 | 0.573 | 0.596 | 0.582 |
| 2026-27 (live) | 0.519 | 0.573 | 0.588 | 0.596 |

Diagnosis (logistic refit locally on 2013-14..2022-23, change in each feature's contribution to the log-odds
relative to the fit seasons): the shift (+0.12 to +0.16 by 2024-26) comes from rolling team stats whose league-wide
level changes between eras (secondary assists, rebound chances, defensive rating, ...). Home and away versions of a
stat get coefficients that do not cancel exactly, so a league-wide change moves every game towards one side.
Availability (-0.006..+0.007) and Elo (~0) contribute almost nothing. Elo's own over-prediction comes from its fixed
home advantage (100 points = 0.573 on average) against a league home-win rate that has fallen to 0.52-0.55.

Not a leak and not a data error; fixing it is a modelling choice for the next phase (see the K4 checkpoint questions).
