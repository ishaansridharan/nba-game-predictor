"""Phase K5: predictions for upcoming games from the saved final models.

    python -m src.predict.predict --models <dir with models_manifest.json> --upcoming <dir> --out <dir>

Runs in the Kaggle image (kaggle/predict/predict.ipynb) or locally in .venv-kaggle (same versions).
Inputs (written by src/predict/run.py): upcoming_games.parquet and upcoming_players.parquet, feature rows built
with src.features.build for games not played yet. Every target is predicted by every saved method; the
"primary" method per target (configs/models.yaml final_methods) gives the headline numbers; a list of methods there
means the average of their predictions (K6: network + K5 model). The player network predicts every stat at once
(one file, column `nn_output` of each player target).
Players are predicted only when status == "active" (out players get no prediction).
"""
from __future__ import annotations

import argparse
import json
import os

import lightgbm as lgb
import numpy as np
import pandas as pd

from src.models import learners as L
from src.models.data import game_matrix, matrix


def load(models_dir: str) -> tuple[dict, dict]:
    import joblib
    man = json.load(open(os.path.join(models_dir, "models_manifest.json")))
    fitted, by_file = {}, {}
    for key, entry in man["models"].items():
        for method, name in entry["files"].items():
            if name not in by_file:                     # the player network is shared by every player target
                path = os.path.join(models_dir, name)
                by_file[name] = lgb.Booster(model_file=path) if name.endswith(".txt") else joblib.load(path)
            fitted[(key, method)] = by_file[name]
    return man, fitted


def _check(df: pd.DataFrame, cols: list[str], what: str) -> None:
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise SystemExit(f"{what}: {len(missing)} model features missing from the upcoming rows: {missing[:5]}")


def predict(man: dict, fitted: dict, games: pd.DataFrame, players: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    g_out = games[["game_id", "game_date"]].copy()
    p_act = players[players.status == "active"].reset_index(drop=True)
    p_out = p_act[["game_id", "team_id", "player_id"]].copy()
    for key, entry in man["models"].items():
        kind, target = key.split("/")
        df = games if kind == "game" else p_act
        if not len(df):
            continue
        _check(df, entry["features"], key)
        X = game_matrix(df, entry["features"], entry["feature_view"])[1] if kind == "game" else \
            matrix(df, entry["features"])
        out = g_out if kind == "game" else p_out
        shared = {}
        for method in entry["files"]:
            model = fitted[(key, method)]
            if method == "nn" and kind == "player":
                if id(model) not in shared:
                    shared[id(model)] = model.predict(X)
                p = shared[id(model)][:, entry["nn_output"]]
            else:
                p = L.predict(model, X)
            out[f"{target}__{method}"] = np.asarray(p, float)
        primary = man["primary"][target]
        methods = [primary] if isinstance(primary, str) else list(primary)
        out[target] = out[[f"{target}__{m}" for m in methods]].mean(axis=1)
    return g_out, p_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True)
    ap.add_argument("--upcoming", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    man, fitted = load(a.models)
    games = pd.read_parquet(os.path.join(a.upcoming, "upcoming_games.parquet"))
    players = pd.read_parquet(os.path.join(a.upcoming, "upcoming_players.parquet"))
    g, p = predict(man, fitted, games, players)
    os.makedirs(a.out, exist_ok=True)
    g.to_csv(os.path.join(a.out, "predictions_games.csv"), index=False)
    p.to_csv(os.path.join(a.out, "predictions_players.csv"), index=False)
    print(f"predicted {len(g)} games and {len(p)} players -> {a.out}")


if __name__ == "__main__":
    main()
