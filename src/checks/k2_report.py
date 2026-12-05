"""Phase K2 report: feature counts per model and group, null rates (overall and by season), decisions.

    python -m src.checks.k2_report        (after python -m src.features.build and pytest tests/test_leakage.py)

Writes reports/k2_features.md. Long tables: configs/features_manifest.csv, reports/k2_null_rates_by_season.csv.
"""
from __future__ import annotations

import pandas as pd

from src.checks.boxscore_sample import md


def main():
    man = pd.read_csv("configs/features_manifest.csv")
    game = pd.read_parquet("data/processed/game_features.parquet")
    player = pd.read_parquet("data/processed/player_features.parquet")
    f = man[man.role == "feature"]
    L = ["# Phase K2: features\n",
         "Built by `python -m src.features.build` (settings: `configs/features.yaml`). One row per game in "
         "`data/processed/game_features.parquet`, one row per listed player per game in "
         "`data/processed/player_features.parquet`. Every column is described in `configs/features_manifest.csv`.\n"]

    L.append("## 1. Tables\n")
    L.append(md(pd.DataFrame([
        dict(table="game_features", rows=len(game), columns=game.shape[1],
             features=int((f.model == "game").sum()), targets=", ".join(man[(man.model == "game") & (man.role == "target")].column)),
        dict(table="player_features", rows=len(player), columns=player.shape[1],
             features=int((f.model == "player").sum()),
             targets=", ".join(man[(man.model == "player") & (man.role == "target")].column) +
             " (labels: status, absence_reason)")])) + "\n")

    L.append("## 2. Features per group\n")
    cnt = f.groupby(["group", "model"]).size().unstack(fill_value=0).reset_index()
    nul = f.groupby(["group", "model"]).null_rate.mean().unstack().round(3).add_suffix(" mean null rate").reset_index()
    L += [md(cnt.merge(nul, on="group")), ""]

    L.append("## 3. Null rates by season\n")
    L.append("Share of missing values, averaged over each group's columns.\n")
    rows = []
    for model, df in (("game", game), ("player", player)):
        cols = f[f.model == model]
        for grp, c in cols.groupby("group").column:
            r = df[c.tolist()].isna().groupby(df.season).mean().mean(axis=1)
            rows.append(r.rename(f"{model}: {grp}"))
    by = pd.concat(rows, axis=1).round(3)
    by.to_csv("reports/k2_null_rates_by_season.csv")
    keep = [c for c in by.columns if by[c].max() > 0]
    L += [md(by[keep].T.reset_index(names="model: group")), "",
          "Groups not shown have no missing values. Why values are missing:\n",
          "- 2013-14 has no previous season, so `*_last` is empty and windows are empty until a team or player has played.",
          "- Rookies have no `*_last`; a player's first game of a season has empty windows unless he played last season.",
          "- Rates are empty when the window has no attempts (e.g. 3-point % for a player with no 3-point attempts).",
          "- Player rows include players who did not play (coach's decision, out): their targets are empty except "
          "minutes = 0 for coach's decisions.\n"]

    L.append("## 4. Highest null rates\n")
    top = f.sort_values("null_rate", ascending=False).head(15)[["model", "column", "group", "null_rate"]]
    L += [md(top), ""]
    open("reports/k2_features.md", "w").write("\n".join(L))
    print("wrote reports/k2_features.md")


if __name__ == "__main__":
    main()
