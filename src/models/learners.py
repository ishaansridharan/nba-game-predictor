"""Learners and tuning: logistic / ridge regression (median imputation + scaling) and LightGBM.

Tuning fits on the training rows and scores on the validation rows only; the lowest validation loss wins
(log loss for win probability, RMSE for amounts). LightGBM's number of rounds comes from early stopping on the same
validation rows.
"""
from __future__ import annotations

import itertools
import time
import warnings

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.models import metrics


def loss(task: str, y, pred) -> float:
    return metrics.binary(y, pred)["log_loss"] if task == "binary" else metrics.regression(y, pred)["rmse"]


# ------------------------------------------------------------------------------------------------ linear
def fit_linear(task: str, value: float, X, y):
    est = LogisticRegression(C=value, max_iter=10000) if task == "binary" else Ridge(alpha=value)
    model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), est)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always", ConvergenceWarning)
        model.fit(X, y)
    model.converged_ = not any(issubclass(x.category, ConvergenceWarning) for x in w)
    return model


def predict(model, X) -> np.ndarray:
    if isinstance(model, lgb.Booster):
        best = model.best_iteration if model.best_iteration > 0 else None
        return model.predict(X, num_iteration=best)
    if hasattr(model, "predict_proba"):
        return model.predict_proba(X)[:, 1]
    return model.predict(X)


def tune_linear(task: str, values: list[float], Xtr, ytr, Xva, yva) -> tuple[float, pd.DataFrame]:
    rows = []
    for v in values:
        t0 = time.time()
        m = fit_linear(task, v, Xtr, ytr)
        rows.append({"value": v, "val_loss": loss(task, yva, predict(m, Xva)), "converged": m.converged_,
                     "seconds": round(time.time() - t0, 1)})
    table = pd.DataFrame(rows)
    return float(table.loc[table.val_loss.idxmin(), "value"]), table


# ------------------------------------------------------------------------------------------------ LightGBM
def lgbm_params(task: str, lcfg: dict, combo: dict, seed: int, threads: int) -> dict:
    p = {k: v for k, v in lcfg["fixed"].items() if k not in ("max_rounds", "early_stopping")}
    p.update(combo)
    p.setdefault("objective", "binary" if task == "binary" else "regression")
    p.update(metric="binary_logloss" if task == "binary" else "rmse", seed=seed, num_threads=threads,
             deterministic=True, force_row_wise=True, verbosity=-1)
    return p


def grid(lcfg: dict) -> list[dict]:
    keys = sorted(lcfg["grid"])
    return [dict(zip(keys, vals)) for vals in itertools.product(*(lcfg["grid"][k] for k in keys))]


def fit_lgbm(params: dict, X, y, rounds: int, Xva=None, yva=None, early_stopping: int | None = None,
             dtrain: lgb.Dataset | None = None) -> lgb.Booster:
    dtr = dtrain if dtrain is not None else lgb.Dataset(X, y, free_raw_data=False,
                                                        params={"feature_pre_filter": False})
    if Xva is None:
        return lgb.train(params, dtr, num_boost_round=rounds)
    dva = lgb.Dataset(Xva, yva, reference=dtr)   # shares the training bins
    with warnings.catch_warnings():               # "Overriding the parameters from Reference Dataset": intended
        warnings.filterwarnings("ignore", message="Overriding the parameters from Reference Dataset")
        return lgb.train(params, dtr, num_boost_round=rounds, valid_sets=[dva],
                         callbacks=[lgb.early_stopping(early_stopping, verbose=False)])


def tune_lgbm(task: str, lcfg: dict, Xtr, ytr, Xva, yva, seed: int,
              threads: int) -> tuple[dict, pd.DataFrame, lgb.Booster]:
    """Returns ({"combo", "rounds"}, table of every combination's validation loss, the best booster)."""
    fx = lcfg["fixed"]
    # one binned Dataset for every combination; no pre-filtering, so min_child_samples can vary
    dtr = lgb.Dataset(Xtr, ytr, free_raw_data=False,
                      params={"seed": seed, "verbosity": -1, "feature_pre_filter": False})
    combos = grid(lcfg)
    rows, best_b, best_loss = [], None, np.inf
    for combo in combos:
        t0 = time.time()
        b = fit_lgbm(lgbm_params(task, lcfg, combo, seed, threads), None, None, fx["max_rounds"], Xva, yva,
                     fx["early_stopping"], dtrain=dtr)
        vl = loss(task, yva, predict(b, Xva))
        rows.append({**combo, "rounds": int(b.best_iteration or fx["max_rounds"]), "val_loss": vl,
                     "seconds": round(time.time() - t0, 1)})
        if vl < best_loss:
            best_b, best_loss = b, vl
    table = pd.DataFrame(rows)
    i = int(table.val_loss.idxmin())
    return {"combo": combos[i], "rounds": int(table.loc[i, "rounds"])}, table, best_b


def refit_rounds(rounds: int, n_train: int, n_refit: int) -> int:
    """Rounds for a refit on more rows: early-stopped rounds scaled by the row ratio."""
    return max(1, int(round(rounds * n_refit / n_train)))


def importance(booster: lgb.Booster, names: list[str], top: int = 20) -> pd.DataFrame:
    gain = booster.feature_importance("gain")
    df = pd.DataFrame({"feature": names, "gain": gain})
    df["share"] = df.gain / df.gain.sum()
    return df.sort_values("gain", ascending=False).head(top).reset_index(drop=True)

