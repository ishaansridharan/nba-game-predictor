# K6 summary: neural networks against the K5 models

## What was compared

- **Networks:** feed-forward networks (PyTorch, CPU) built on exactly the K5 inputs. Game targets: one network per
  target. Player stats: one network with five outputs (`src/models/nn.py`, settings `nn` in `configs/models.yaml`).
- **Validate stage:** the networks were tuned on 2022-23. The K5 settings stayed frozen
  (`--frozen configs/k5_choices.json`): refit, not re-tuned. Choices are in `configs/k6_choices.json`.
- **Test stage:** every model was refit on 2013-14..2022-23 and scored on 2023-24..2025-26 (3,680 games, 93,455
  player rows) and on the live 2026-27 games so far. Nothing was changed after this run.
- **"nn+k5":** the plain average of the network and the K5 method (logistic for home win, ridge for margin and total,
  LightGBM for player stats). It was never tuned.

## Test seasons 2023-24..2025-26

The difference column is against K5. Negative = better. The standard error (SE) comes from a paired bootstrap over
rows.

| target | metric | K5 | network | nn+k5 | nn+k5 − K5 (SE) | nn+k5 better in |
|---|---|---|---|---|---|---|
| home win | log loss | 0.5948 | 0.5934 | **0.5932** | −0.0017 (0.0007) | 3 of 3 seasons |
| margin | RMSE | 13.987 | **13.964** | 13.968 | −0.018 (0.007) | 3 of 3 |
| total | RMSE | **18.633** | 18.682 | 18.642 | +0.009 (0.013) | 1 of 3 |
| player minutes | RMSE | 6.647 | 6.695 | **6.599** | −0.048 (0.004) | 3 of 3 |
| player points | RMSE | 5.551 | 5.557 | **5.533** | −0.018 (0.002) | 3 of 3 |
| player rebounds | RMSE | 2.360 | 2.364 | **2.352** | −0.008 (0.001) | 3 of 3 |
| player assists | RMSE | 1.687 | 1.684 | **1.680** | −0.008 (0.001) | 3 of 3 |
| player threes | RMSE | 1.137 | 1.135 | **1.134** | −0.003 (0.000) | 3 of 3 |

The player-row standard errors are too small. Rows from the same game and the same player are not independent. The
season-by-season consistency is the better evidence.

Live 2026-27 so far (335 games, 8,801 player rows; models fit through 2022-23):

| target | K5 | nn+k5 | result |
|---|---|---|---|
| home win | 0.628 | 0.625 | better |
| margin | 14.14 | 14.13 | better |
| player minutes | 6.69 | 6.73 | worse |
| player points | 5.54 | 5.54 | the same |
| player rebounds | 2.33 | 2.33 | the same |
| player assists | 1.69 | 1.68 | better |
| player threes | 1.13 | 1.13 | the same |

## Conclusions

- **On its own, a network is about as good as K5.**
  - Slightly better: home win, margin, assists and threes.
  - Worse: total and minutes.
  - On the earlier seasons the networks lost to logistic regression (walk-forward check, `reports/k6_validate.md`).
  - The game networks chose the simplest settings in their grids: the data favours near-linear models.
- **Averaging the network with K5 is the best result.** It beats K5 on 7 of 8 targets, in every test season. The
  gains are small:
  - about 0.3% in home-win log loss;
  - 0.1% in margin RMSE;
  - 0.3-0.7% in player RMSE.
- **Total:** the average did not help, so ridge regression stays.
- **Running cost:** the networks add about 25 minutes to a training run on Kaggle (CPU). Prediction cost is negligible.

## Adopted (2026-12-08, user: "continue with recommendations")

- **What predictions use:** the average of the network and the K5 model, for every target except total points (ridge
  alone). See `final_methods` in `configs/models.yaml`.
- **Final models:** fitted on 2013-14..2025-26 (`reports/k6_final.md`, 64 min on Kaggle) and published as
  `nba-predictor-models`.
- **Live 2026-27 games for these final models (335 games):**

  | target | average | K5 |
  |---|---|---|
  | home win (log loss) | 0.623 | 0.626 |
  | margin | 14.19 | 14.17 |
  | player minutes | 6.71 | 6.65 |
  | player points | 5.53 | 5.53 |
  | player rebounds | 2.33 | 2.33 |
  | player assists | 1.68 | 1.68 |
  | player threes | 1.13 | 1.13 |

  Minutes was worse on the live games in both runs. Watch it in `reports/k5_live_tracking.md`. If it stays worse,
  set minutes back to LightGBM alone. That needs a config change only; the saved models already include it.
- **First prediction run with these models:** `reports/predictions/20261208T172606Z.md`.
- **Edge-of-grid choices:** the networks' choices at the edge of their ranges were left alone. Widening the grid would
  mean tuning further on 2022-23, and the walk-forward check already suggests the validation gains are partly luck.
