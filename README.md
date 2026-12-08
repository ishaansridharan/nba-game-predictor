# NBA game predictor

Predicts NBA regular-season games before tip-off:

- **Games:** the home team's win probability, the margin and the total points.
- **Players:** minutes, points, rebounds, assists and threes for every player expected to be available.

Each prediction uses only what was known before the game. It also takes into account who is out, using the injury
report.

## Results

The final models are trained on 2013-14 through 2025-26. The scores below are for the 2026-27 games played so far
(335 games), which the models never saw:

| Target | Model | Score | Simple baseline |
|---|---|---|---|
| Home win | logistic regression | log loss 0.626, 65.4% correct | Elo ratings: 0.629, 65.1% |
| Margin | ridge regression | RMSE 14.2 points | Elo ratings: 14.3 |
| Total points | ridge regression | RMSE 19.1 points | season scoring averages: 20.0 |
| Player points | LightGBM | RMSE 5.53 | player's recent average: 5.97 |
| Player rebounds | LightGBM | RMSE 2.33 | 2.55 |
| Player assists | LightGBM | RMSE 1.68 | 1.78 |
| Player minutes | LightGBM | RMSE 6.65 | 8.36 |

All the details are in [reports/k5_summary.md](reports/k5_summary.md).

**Neural networks (phase K6):** the networks were compared with these models on 2023-24 to 2025-26.

- On their own, they are about as good as the models above.
- The average of a network and the model above beats that model on 7 of 8 targets, by 0.1-0.7%.
- Total points is the exception.

The details are in [reports/k6_summary.md](reports/k6_summary.md).

Since 2026-12-08, predictions use that average for every target except total points, which still uses ridge
regression alone.

## How it works

1. **Data:** game and player box scores come from the public Kaggle dataset
   [eoinamoore/historical-nba-data-and-player-box-scores](https://www.kaggle.com/datasets/eoinamoore/historical-nba-data-and-player-box-scores)
   (CC0). The version is pinned in `configs/kaggle_source.yaml`. stats.nba.com fills the gaps: the game log, the
   schedule and venues, and player tracking box scores.
2. **Clean tables** (`src/clean/`):
   - one row per game, per team-game and per player-game;
   - every player listed in a box score is marked as played, coach's decision or out, with the reason for an
     absence.
3. **Features** (`src/features/`): pre-game inputs only:
   - rolling team and player stats from earlier games;
   - team Elo ratings;
   - rest, travel and back-to-backs;
   - who is out and the minutes the team loses.

   `tests/test_leakage.py` checks that no feature uses the game's own outcome.
4. **Models** (`src/models/`):
   - The data is split by season:
     - training 2013-14 to 2021-22;
     - validation 2022-23;
     - test 2023-24 to 2025-26;
     - live 2026-27.
   - Settings are chosen on the validation season only. The test seasons are scored once, after the settings are
     frozen in `configs/k*_choices.json`.
   - Training runs in a private Kaggle notebook (`kaggle/train/`).
5. **Predictions** (`src/predict/`):
   - The upcoming games come from the nba.com schedule.
   - Who is out comes from the injury report (Sportradar, or the official nba.com PDF report) and from each
     player's latest box-score listings.
   - The predictions run on Kaggle, or locally with `--local`.
   - `src.predict.track` scores the predictions once the games have been played.

The `reports/` folder records the decisions, results and checks of each phase (K0–K6).

## Setup

You need Python 3.13.

```bash
python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt
python3.13 -m venv .venv-kaggle && .venv-kaggle/bin/pip install -r requirements-kaggle.txt
```

- `.venv` is the main environment: data, features and predictions.
- `.venv-kaggle` mirrors the Kaggle notebook image (scikit-learn, LightGBM, CPU PyTorch). It is used for the
  training code and its tests.

The keys go in a `.env` file in the project root. `.gitignore` excludes it; never commit it.

```
KAGGLE_API_TOKEN=...      # Kaggle API token: datasets, notebooks
SPORTSRADAR_API=...       # Sportradar NBA API key: injury reports
```

`data/` is not in the repository; the commands below rebuild it. The first download of the nba.com data takes many
hours (about 16,000 games, with requests paced and cached).

## Usage

**Update the data and predict today's and tomorrow's games:**

```bash
.venv/bin/python -m src.ingest.update            # show what would be downloaded
.venv/bin/python -m src.ingest.update --run      # download it
.venv/bin/python -m src.clean.kaggle_tables      # clean tables (about 4 min)
.venv/bin/python -m src.predict.run              # predictions on Kaggle; add --local to run them here
.venv/bin/python -m src.predict.track            # score earlier predictions after the games
```

Predictions are written to `reports/predictions/<run>.md`, with `.csv` files of the game and player rows.

**Retrain:**

```bash
.venv/bin/python -m src.features.build                                            # feature tables
.venv/bin/python -m src.publish.kaggle_datasets stage                             # package features + code
.venv/bin/python -m src.publish.kaggle_datasets upload -m "..."                   # private Kaggle datasets
.venv/bin/python -m src.publish.kaggle_train validate --tag k5 --only game        # choose settings (2022-23)
.venv/bin/python -m src.publish.kaggle_train final --tag k5 --choices configs/k5_choices.json   # fit, save models
```

Commit and upload the code dataset again before each Kaggle run. The notebook refuses to run code that doesn't
match the commit it expects.

**Tests:**

```bash
.venv/bin/python -m pytest                                          # data, features, leakage, predictions
.venv-kaggle/bin/python -m pytest tests/test_models.py tests/test_nn.py   # training code
```

## Layout

| Path | Contents |
|---|---|
| `src/ingest/` | Kaggle and stats.nba.com downloads (cached, paced) |
| `src/clean/` | clean tables |
| `src/features/` | rolling stats, Elo, schedule, availability |
| `src/models/` | data splits, metrics, linear models and LightGBM, neural networks, training stages |
| `src/predict/` | upcoming games, injury reports, predictions, tracking |
| `src/publish/` | Kaggle datasets and notebook runs |
| `configs/` | settings for every step, and the chosen model settings |
| `kaggle/` | training and prediction notebooks |
| `reports/` | reports and results of each phase |
| `tests/` | tests |
