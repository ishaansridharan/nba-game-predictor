"""Read the pinned Kaggle dataset (configs/kaggle_source.yaml): regular-season games of our seasons only.

Regular season = game id prefix 002 (NBA Cup group games have gameType "NBA Emirates Cup" but are regular season).
Game ids are padded to 10 digits ("0022600340") so they join with nba.com ids. Corrections from
configs/kaggle_corrections.csv are applied on load; each must find exactly the documented value.
"""
from __future__ import annotations

import os

import pandas as pd
import yaml


def config() -> dict:
    return yaml.safe_load(open("configs/kaggle_source.yaml"))


def raw_dir() -> str:
    c = config()
    return f"data/raw/kaggle/{c['ref']}/v{c['version']}/"


def season_years() -> tuple[int, int]:
    s = yaml.safe_load(open("configs/seasons.yaml"))["seasons"]
    return int(s["first"][2:4]), int(s["last"][2:4])


def season_of(gid: pd.Series) -> pd.Series:
    y = gid.str[3:5].astype(int)
    return (2000 + y).astype(str) + "-" + (y + 1).map(lambda v: f"{v % 100:02d}")


def apply_corrections(name: str, df: pd.DataFrame) -> pd.DataFrame:
    path = "configs/kaggle_corrections.csv"
    if not os.path.exists(path):
        return df
    cor = pd.read_csv(path, dtype=str)
    for r in cor[cor.file == name].itertuples():
        mask = df.gid == r.game_id
        if isinstance(r.team_id, str) and r.team_id:
            mask &= df["teamId"].astype(str) == r.team_id
        if mask.sum() != 1 or float(df.loc[mask, r.column].iloc[0]) != float(r.kaggle_value):
            raise ValueError(f"correction does not apply cleanly: {r}")
        df.loc[mask, r.column] = type(df.loc[mask, r.column].iloc[0])(float(r.corrected_value))
    return df


def load(name: str, chunksize: int = 200_000) -> pd.DataFrame:
    """One Kaggle file, filtered to regular-season games of our seasons, with `gid` and `season` columns."""
    first, last = season_years()
    parts = []
    for ch in pd.read_csv(raw_dir() + name, chunksize=chunksize, low_memory=False):
        gid = ch["gameId"].astype("int64").astype(str).str.zfill(10)
        keep = (gid.str[2] == "2") & gid.str[3:5].astype(int).between(first, last)
        ch = ch[keep.values].copy()
        ch.insert(0, "gid", gid[keep])
        parts.append(ch)
    df = pd.concat(parts, ignore_index=True)
    df.insert(1, "season", season_of(df["gid"]))
    return apply_corrections(name, df)
