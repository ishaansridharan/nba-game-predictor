"""Loading the feature tables for training: season splits, feature lists, matrices.

The validate stage reads only training and validation seasons (parquet row filter), so the test seasons are never
in memory while settings are chosen.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import yaml

SPLITS = ("train", "validation", "test", "live")


def load_config(path: str) -> dict:
    return yaml.safe_load(open(path))


def season_range(first: str, last: str) -> list[str]:
    a, b = int(first[:4]), int(last[:4])
    if b < a:
        raise ValueError(f"season range {first}..{last} is reversed")
    return [f"{y}-{str(y + 1)[2:]}" for y in range(a, b + 1)]


def splits(cfg: dict) -> dict[str, list[str]]:
    out = {k: season_range(*cfg["split"][k]) for k in SPLITS}
    seen = [s for k in SPLITS for s in out[k]]
    if len(seen) != len(set(seen)):
        raise ValueError(f"splits overlap: {out}")
    ends = [int(out[k][0][:4]) for k in SPLITS]
    if ends != sorted(ends):
        raise ValueError("splits must be in time order: train < validation < test < live")
    return out


def stage_seasons(cfg: dict, stage: str) -> list[str]:
    s = splits(cfg)
    if stage == "validate":
        return s["train"] + s["validation"]
    if stage in ("test", "final"):
        return s["train"] + s["validation"] + s["test"] + s["live"]
    raise ValueError(f"unknown stage {stage!r}")


def feature_columns(manifest: pd.DataFrame, model: str) -> list[str]:
    return manifest[(manifest.model == model) & (manifest.role == "feature")].column.tolist()


def read_features(path: str, seasons: list[str], columns: list[str] | None = None,
                  filters: list | None = None) -> pd.DataFrame:
    df = pd.read_parquet(path, columns=columns, filters=[("season", "in", list(seasons))] + (filters or []))
    got = set(df.season.unique())
    if not got <= set(seasons):
        raise AssertionError(f"read seasons outside the stage: {sorted(got - set(seasons))}")
    return df.reset_index(drop=True)


def player_rows(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Rows the player model uses (available players), with coach's-decision stats set to 0.

    Modifies `df` in place when every row is already an available player (saves a copy of a large table).
    """
    pc = cfg["player"]
    keep = df.status.isin(pc["statuses"])
    out = df if keep.all() else df[keep].copy()
    cd = out.status.eq("coach_decision")
    for t in pc["targets"]:
        out.loc[cd, t] = out.loc[cd, t].fillna(0.0)
    bad = out[pc["targets"]].isna().any(axis=1)
    if bad.any():
        raise AssertionError(f"{int(bad.sum())} available-player rows have a missing target")
    return out.reset_index(drop=True)


def matrix(df: pd.DataFrame, cols: list[str]) -> np.ndarray:
    return df[cols].astype("float32").to_numpy()


def home_away_pairs(cols: list[str]) -> list[tuple[str, str]]:
    have = set(cols)
    return [(c, "away_" + c[5:]) for c in cols if c.startswith("home_") and "away_" + c[5:] in have]


def game_matrix(df: pd.DataFrame, cols: list[str], view: str) -> tuple[list[str], np.ndarray]:
    """Game-model inputs.

    raw   every feature as built (home_x and away_x separately).
    diff  home_x - away_x for every home/away pair (named diff_x), plus the features that have no pair (Elo
          probability and home advantage, day of season, NBA Cup, bubble). A change in a stat's league-wide level
          cancels out, so it cannot move predictions towards either side (K5 drift fix).
    """
    if view == "raw":
        return list(cols), matrix(df, cols)
    if view != "diff":
        raise ValueError(f"unknown feature view {view!r}")
    pairs = home_away_pairs(cols)
    paired = {c for p in pairs for c in p}
    single = [c for c in cols if c not in paired]
    X = np.hstack([matrix(df, [h for h, _ in pairs]) - matrix(df, [a for _, a in pairs]), matrix(df, single)])
    return [f"diff_{h[5:]}" for h, _ in pairs] + single, X
