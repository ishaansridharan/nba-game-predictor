# K5 live tracking: predictions made before tip-off, scored after the games

Prediction runs: 1. Games predicted: 6, completed and scored: 4 (latest prediction before tip-off for each).

## Games

| target | method | n | log loss | Brier | accuracy | MAE | RMSE |
|---|---|---|---|---|---|---|---|
| home_win | model | 4 | 0.739 | 0.272 | 0.500 |  |  |
| home_win | Elo only | 4 | 0.835 | 0.316 | 0.500 |  |  |
| margin | model | 4 |  |  |  | 16.964 | 22.475 |
| total | model | 4 |  |  |  | 11.416 | 12.952 |

## Players (played or coach's decision)

| stat | n | MAE | RMSE | bias |
|---|---|---|---|---|
| min | 97 | 5.00 | 6.38 | -0.16 |
| pts | 97 | 4.69 | 6.42 | -0.23 |
| reb | 97 | 1.73 | 2.34 | -0.24 |
| ast | 97 | 1.24 | 1.75 | +0.12 |
| fg3m | 97 | 0.88 | 1.27 | +0.02 |

Players predicted to play who were then out: 1.
