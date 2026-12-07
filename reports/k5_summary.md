# K5 summary: drift fix, final models, predictions for upcoming games

## How to predict (on this machine)

```
python -m src.ingest.update --run       # latest Kaggle version + nba.com game log, schedule, tracking box scores
python -m src.clean.kaggle_tables       # clean tables (about 4 min)
python -m src.predict.run               # today's and tomorrow's games: features here, predictions on Kaggle
python -m src.predict.track             # score earlier predictions once the games are played
```

`src.predict.run --local` predicts on this machine (`.venv-kaggle`) instead of Kaggle. Reports land in
`reports/predictions/<run>.md` (+ `_games.csv`, `_players.csv`) and `reports/k5_live_tracking.md`.
Refit the models (features upload, `kaggle_train final`) only when retraining, e.g. after the season.

## Drift fix (K4 open issue 1)

- Elo home advantage follows the league's recent home-win rate (previous 1,230 games, earlier dates only):
  about 70 Elo points in 2013-19, about 35 since 2020 (fixed 100 before).
- Win and margin models use home-minus-away differences (632 inputs instead of 1,258); total keeps both teams.
- Mean predicted home-win probability of a model fit on 2013-14..2022-23 (no outcomes used):

| season | raw inputs (K4) | home-minus-away (K5) |
|---|---|---|
| 2023-24 | 0.546 | 0.565 |
| 2024-25 | 0.573 | 0.563 |
| 2025-26 | 0.595 | 0.564 |
| 2026-27 | 0.589 | 0.563 |

- Validation 2022-23, home win log loss: logistic 0.6333 (K4 0.6352), Elo 0.6490. Walk-forward better than K4
  in 6 of 7 seasons. Season-relative stats were not needed.

## Final models (fit on 2013-14..2025-26, `configs/k5_choices.json`, private dataset nba-predictor-models)

| target | model | 2026-27 so far (335 games, out of sample) | baseline |
|---|---|---|---|
| home win | logistic regression | log loss 0.626, accuracy 65.4% | Elo 0.629 / 65.1% |
| margin | ridge | RMSE 14.17 | Elo 14.30 |
| total | ridge | RMSE 19.14 (bias +4.7) | season points 19.99 |
| player minutes | LightGBM | RMSE 6.65 | own EWM-8 8.36 |
| player points | LightGBM | RMSE 5.53 | 5.97 |
| player rebounds | LightGBM | RMSE 2.33 | 2.55 |
| player assists | LightGBM | RMSE 1.68 | 1.78 |
| player threes | LightGBM | RMSE 1.13 | 1.17 |

2026-27 so far: home teams have won 51.6% (models and Elo predict about 55-56%) and scoring is 6 points below
2025-26 (225.3 vs 231.2), hence the total bias. Not tuned on: the live season is the only clean check left.

## Who is out for upcoming games (`configs/predict.yaml`)

Sportradar until 2027-01-03, then the official nba.com report (PDF, parsed; both tested live 2026-12-07: 89 and 39
rows, every player matched). Out: Sportradar Out / Out For Season, nba.com Out / Doubtful; Day To Day / Questionable
count as playing and are flagged. Players not on the report: their latest listing in the team's last 3 games.
