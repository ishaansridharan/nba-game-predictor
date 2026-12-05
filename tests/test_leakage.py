"""Leakage tests (step 3.7), on the built feature tables.

Truncation: for 20 games (2 of them season openers), delete every row dated on or after the game, keep only the
game's pre-game information (teams, date, venue, who is out), rebuild its features and compare with the full build.
Season boundary: with no game yet this season, every window equals last season's value.
Target: no feature column copies a same-game target; the top 20 correlations are written for review
(reports/k2_target_correlations.md). No cut-off is chosen here.
"""
import os

import numpy as np
import pandas as pd
import pytest

from src.features.build import GAME_TARGETS, PLAYER_TARGETS, build, hide_outcomes, load_tables

pytestmark = pytest.mark.skipif(not os.path.exists("data/processed/game_features.parquet"),
                                reason="features not built (python -m src.features.build)")
N_RANDOM, SEED = 18, 7


@pytest.fixture(scope="module")
def full():
    man = pd.read_csv("configs/features_manifest.csv")
    return (load_tables(), pd.read_parquet("data/processed/game_features.parquet"),
            pd.read_parquet("data/processed/player_features.parquet"), man)


def truncate(tables: dict, gid: str) -> dict:
    day = tables["games"].set_index("game_id").loc[gid, "game_date"]
    cut = {n: d[(d.game_date < day) | (d.game_id == gid)] for n, d in tables.items() if n != "players"}
    cut["players"] = tables["players"]
    return hide_outcomes(cut, [gid])


def sample_games(games: pd.DataFrame) -> list[str]:
    openers = games.sort_values("game_date").groupby("season").game_id.first()
    picks = [openers.loc["2014-15"], openers.loc["2021-22"]]
    rest = games[~games.game_id.isin(picks)].sample(N_RANDOM, random_state=SEED).game_id.tolist()
    return picks + rest


def _num(df: pd.DataFrame) -> np.ndarray:
    return df.astype(float).to_numpy()


def test_truncation(full):
    tables, game, player, man = full
    gcols = man[(man.model == "game") & (man.role == "feature")].column.tolist()
    pcols = man[(man.model == "player") & (man.role == "feature")].column.tolist()
    for gid in sample_games(tables["games"]):
        g2, p2 = build(truncate(tables, gid), focus=[gid])
        ref = game[game.game_id == gid]
        np.testing.assert_allclose(_num(g2[gcols]), _num(ref[gcols]), rtol=1e-5, atol=1e-5, equal_nan=True,
                                   err_msg=f"game features of {gid} change when later data is removed")
        refp = player[player.game_id == gid].sort_values("player_id")
        p2 = p2.sort_values("player_id")
        assert p2.player_id.tolist() == refp.player_id.tolist()
        bad = [c for c in pcols if not np.allclose(_num(p2[[c]]), _num(refp[[c]]), rtol=1e-5, atol=1e-5,
                                                   equal_nan=True)]
        assert not bad, f"player features of {gid} change when later data is removed: {bad[:10]}"


def test_season_boundary(full):
    _, game, _, _ = full
    first = game[(game.home_gp == 0) & game.home_has_last_season]
    assert len(first) > 0
    for w in ("l5", "l10", "std", "ewm8"):
        np.testing.assert_allclose(first[f"home_pts_{w}"], first["home_pts_last"], rtol=1e-6)
    s1 = game[(game.season == "2013-14") & (game.home_gp == 0)]
    assert s1.home_pts_l5.isna().all() and (~s1.home_has_last_season).all()   # nothing before 2013-14


def correlations(df: pd.DataFrame, features: list[str], targets: list[str]) -> pd.DataFrame:
    X = df[features].astype("float32")
    rows = []
    for t in targets:
        r = X.corrwith(df[t].astype(float))
        rows.append(pd.DataFrame({"target": t, "feature": r.index, "r": r.to_numpy()}))
    out = pd.concat(rows)
    out["abs_r"] = out.r.abs()
    return out.sort_values(["target", "abs_r"], ascending=[True, False])


def test_target_correlations(full):
    _, game, player, man = full
    gf = man[(man.model == "game") & (man.role == "feature")].column.tolist()
    pf = man[(man.model == "player") & (man.role == "feature")].column.tolist()
    rg = correlations(game, gf, GAME_TARGETS)
    played = player[player.status.isin(["played", "coach_decision"])]
    rp = correlations(played.sample(min(len(played), 150000), random_state=0), pf, PLAYER_TARGETS)
    lines = ["# K2: strongest correlations between features and the same game's targets\n",
             "For review: a leak shows up as a feature far more correlated than its peers. Player rows: played or "
             "coach's decision (150,000-row sample).\n"]
    for name, r in (("Game model", rg), ("Player model", rp)):
        lines.append(f"## {name}\n")
        for t, d in r.groupby("target", sort=False):
            top = d.head(20)
            lines.append(f"### {t}\n\n| feature | r |\n|---|---|")
            lines += [f"| {f} | {v:.3f} |" for f, v in zip(top.feature, top.r)]
            lines.append("")
    os.makedirs("reports", exist_ok=True)
    with open("reports/k2_target_correlations.md", "w") as f:
        f.write("\n".join(lines))
    worst = pd.concat([rg, rp]).abs_r.max()
    assert worst < 0.999, "a feature is a copy of a same-game target"
