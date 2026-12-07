"""Metrics: log loss, Brier score, accuracy and calibration for win probabilities; MAE, RMSE and R² for amounts."""
from __future__ import annotations

import numpy as np
import pandas as pd

EPS = 1e-15


def binary(y, p, bins: int = 10) -> dict:
    y, p = np.asarray(y, float), np.clip(np.asarray(p, float), EPS, 1 - EPS)
    cal = calibration(y, p, bins)
    ece = float((cal.n * (cal.mean_pred - cal.observed).abs()).sum() / len(y))
    return {"n": len(y), "log_loss": float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))),
            "brier": float(np.mean((p - y) ** 2)), "accuracy": float(np.mean((p > 0.5) == (y == 1))),
            "ece": ece}


def calibration(y, p, bins: int = 10) -> pd.DataFrame:
    """Equal-width probability bins: games, mean predicted home-win probability, observed home-win rate."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, bins - 1)
    rows = [{"bin": f"{edges[i]:.1f}-{edges[i + 1]:.1f}", "n": int((idx == i).sum()),
             "mean_pred": float(p[idx == i].mean()) if (idx == i).any() else np.nan,
             "observed": float(y[idx == i].mean()) if (idx == i).any() else np.nan} for i in range(bins)]
    return pd.DataFrame(rows).query("n > 0").reset_index(drop=True)


def regression(y, yhat) -> dict:
    y, yhat = np.asarray(y, float), np.asarray(yhat, float)
    err = yhat - y
    ss = float(((y - y.mean()) ** 2).sum())
    return {"n": len(y), "mae": float(np.abs(err).mean()), "rmse": float(np.sqrt((err ** 2).mean())),
            "r2": float(1 - (err ** 2).sum() / ss) if ss > 0 else np.nan, "bias": float(err.mean())}
