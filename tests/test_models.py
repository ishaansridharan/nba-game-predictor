"""Phase K4 training code. Run in the Kaggle-matching environment:

    .venv-kaggle/bin/python -m pytest tests/test_models.py

(the main .venv has no scikit-learn or LightGBM, so these tests skip there).
"""
import json
import os

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("lightgbm")
pytest.importorskip("sklearn")

from sklearn.metrics import brier_score_loss, log_loss, mean_absolute_error, r2_score  # noqa: E402

from src.models import learners as L  # noqa: E402
from src.models import metrics, train  # noqa: E402
from src.models.data import load_config, player_rows, read_features, season_range, splits, stage_seasons  # noqa: E402

CFG = load_config("configs/models.yaml")
HAVE_FEATURES = os.path.exists("data/processed/game_features.parquet")


def test_splits_cover_every_season_once_in_time_order():
    sp = splits(CFG)
    allseasons = [s for k in ("train", "validation", "test", "live") for s in sp[k]]
    assert allseasons == season_range("2013-14", "2026-27")
    assert sp["validation"] == ["2022-23"] and sp["test"] == ["2023-24", "2024-25", "2025-26"]
    v = stage_seasons(CFG, "validate")
    assert not set(v) & set(sp["test"] + sp["live"])


def test_overlapping_split_is_rejected():
    bad = {**CFG, "split": {**CFG["split"], "validation": ["2021-22", "2022-23"]}}
    with pytest.raises(ValueError):
        splits(bad)


@pytest.mark.skipif(not HAVE_FEATURES, reason="features not built")
def test_validate_stage_reads_no_test_rows():
    seasons = stage_seasons(CFG, "validate")
    g = read_features("data/processed/game_features.parquet", seasons, columns=["game_id", "season"])
    assert set(g.season) == set(seasons)
    p = read_features("data/processed/player_features.parquet", seasons, columns=["season", "status"],
                      filters=[("status", "in", ["played"])])
    assert set(p.season) == set(seasons) and set(p.status) == {"played"}


def test_binary_metrics_match_sklearn():
    rng = np.random.default_rng(0)
    p = rng.uniform(0.05, 0.95, 5000)
    y = (rng.uniform(size=5000) < p).astype(float)
    m = metrics.binary(y, p)
    assert m["log_loss"] == pytest.approx(log_loss(y, p), rel=1e-9)
    assert m["brier"] == pytest.approx(brier_score_loss(y, p), rel=1e-9)
    assert m["accuracy"] == pytest.approx(np.mean((p > 0.5) == y))
    assert m["ece"] < 0.03                      # calibrated by construction
    cal = metrics.calibration(y, p)
    assert cal.n.sum() == 5000 and (cal.observed - cal.mean_pred).abs().max() < 0.06
    assert metrics.binary(y, np.clip(p + 0.2, 0, 1))["ece"] > 0.1


def test_regression_metrics_match_sklearn():
    rng = np.random.default_rng(1)
    y = rng.normal(size=1000)
    yhat = y + rng.normal(scale=0.5, size=1000)
    m = metrics.regression(y, yhat)
    assert m["mae"] == pytest.approx(mean_absolute_error(y, yhat))
    assert m["rmse"] == pytest.approx(np.sqrt(np.mean((y - yhat) ** 2)))
    assert m["r2"] == pytest.approx(r2_score(y, yhat))


def test_player_rows_keep_available_players_with_zero_stats_for_coach_decision():
    df = pd.DataFrame({"status": ["played", "coach_decision", "out", "dnp_unknown"],
                       "min": [30.0, 0.0, np.nan, np.nan], "pts": [12.0, np.nan, np.nan, np.nan],
                       "reb": [5.0, np.nan, np.nan, np.nan], "ast": [3.0, np.nan, np.nan, np.nan],
                       "fg3m": [2.0, np.nan, np.nan, np.nan]})
    out = player_rows(df, CFG)
    assert out.status.tolist() == ["played", "coach_decision"]
    assert out.loc[1, ["min", "pts", "reb", "ast", "fg3m"]].tolist() == [0.0] * 5
    broken = df.iloc[:2].assign(pts=[np.nan, np.nan])
    broken.loc[0, "status"] = "played"
    with pytest.raises(AssertionError):
        player_rows(broken.copy(), {**CFG, "player": {**CFG["player"], "statuses": ["played"]}})


def _toy(n=3000, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 6)).astype("float32")
    X[rng.uniform(size=X.shape) < 0.05] = np.nan
    logit = 1.2 * np.nan_to_num(X[:, 0]) - 0.8 * np.nan_to_num(X[:, 1])
    y = (rng.uniform(size=n) < 1 / (1 + np.exp(-logit))).astype(float)
    return X, y


def test_tuning_chooses_lowest_validation_loss():
    X, y = _toy()
    Xtr, ytr, Xva, yva = X[:2000], y[:2000], X[2000:], y[2000:]
    v, table = L.tune_linear("binary", [0.0001, 0.01, 1.0], Xtr, ytr, Xva, yva)
    assert v == table.loc[table.val_loss.idxmin(), "value"]
    lcfg = {"fixed": {"learning_rate": 0.1, "max_rounds": 300, "early_stopping": 20},
            "grid": {"num_leaves": [4, 8], "min_child_samples": [5, 50]}}
    best, gt, booster = L.tune_lgbm("binary", lcfg, Xtr, ytr, Xva, yva, seed=0, threads=2)
    assert len(gt) == 4 and isinstance(best["combo"]["num_leaves"], int)
    assert L.loss("binary", yva, L.predict(booster, Xva)) == pytest.approx(gt.val_loss.min())
    # same settings refit without the validation rows give the same model (deterministic)
    again = L.fit_lgbm(L.lgbm_params("binary", lcfg, best["combo"], 0, 2), Xtr, ytr, best["rounds"])
    np.testing.assert_allclose(L.predict(again, Xva), L.predict(booster, Xva), rtol=1e-6)


def test_refit_rounds_scale_with_rows():
    assert L.refit_rounds(400, 10000, 11000) == 440
    assert L.refit_rounds(1, 10, 1) == 1


@pytest.mark.skipif(not HAVE_FEATURES, reason="features not built")
def test_both_stages_end_to_end(tmp_path):
    """Small grids and 2% of player rows: the validate stage scores only the validation season, the test stage
    refits with its choices and scores the test seasons and the live season."""
    cfg = json.loads(json.dumps(CFG))
    cfg["game"].update(logistic_C=[0.01], ridge_alpha=[1000], walk_forward=["2022-23", "2022-23"])
    cfg["game"]["lightgbm"]["grid"] = {"num_leaves": [8]}
    cfg["game"]["lightgbm"]["fixed"].update(max_rounds=200)
    cfg["player"].update(ridge_alpha=[100])
    cfg["player"]["lightgbm"]["grid"] = {"num_leaves": [15]}
    cfg["player"]["lightgbm"]["fixed"].update(max_rounds=100)
    for part in ("game", "player"):     # networks are tested in the K6 part below
        cfg[part].pop("nn", None)
    v, t = tmp_path / "v", tmp_path / "t"
    ch = train.run("validate", "data/processed", str(v), manifest_path="configs/features_manifest.csv",
                   player_frac=0.02, cfg=cfg)
    assert set(ch["game"]) == {"home_win", "margin", "total"}
    assert set(ch["player"]) == {"min", "pts", "reb", "ast", "fg3m"}
    vm = pd.read_csv(v / "k4_validate_metrics.csv")
    assert set(vm.split) == {"validation"} and (vm.n[vm.model == "game"] == 1230).all()
    assert {"home_rate", "elo", "logistic", "lightgbm"} <= set(vm[vm.target == "home_win"].method)
    train.run("test", "data/processed", str(t), choices_path=str(v / "k4_choices.json"),
              manifest_path="configs/features_manifest.csv", player_frac=0.02, cfg=cfg)
    tm = pd.read_csv(t / "k4_test_metrics.csv")
    assert {"test", "2023-24", "2024-25", "2025-26", "live"} <= set(tm.split)
    assert "validation" not in set(tm.split)
    gp = pd.read_parquet(t / "k4_test_game_test_predictions.parquet")
    assert set(gp.season) == {"2023-24", "2024-25", "2025-26"}
    other = {**ch, "split": {**ch["split"], "test": ["2023-24"]}}
    json.dump(other, open(tmp_path / "bad.json", "w"))
    with pytest.raises(SystemExit):
        train.run("test", "data/processed", str(tmp_path / "x"), choices_path=str(tmp_path / "bad.json"),
                  manifest_path="configs/features_manifest.csv", player_frac=0.02, cfg=cfg)


@pytest.mark.skipif(not HAVE_FEATURES, reason="features not built")
def test_k6_frozen_validate_tunes_only_networks_then_test_refits_them(tmp_path):
    """K6 protocol: validate keeps a choices file's logistic/ridge/LightGBM settings and tunes only the networks;
    test refits all of them on the same rows."""
    pytest.importorskip("torch")
    cfg = json.loads(json.dumps(CFG))
    cfg["game"].update(walk_forward=["2022-23", "2022-23"])
    cfg["game"]["nn"] = {"fixed": {"lr": 0.001, "batch_size": 256, "max_epochs": 3, "patience": 2, "tune_seeds": 1,
                                   "refit_seeds": 1},
                         "grid": {"width": [16], "depth": [1], "dropout": [0.2], "weight_decay": [0.01, 0.1]}}
    cfg["player"]["nn"] = {"fixed": {"lr": 0.001, "batch_size": 512, "max_epochs": 2, "patience": 1, "tune_seeds": 1,
                                     "refit_seeds": 1},
                           "grid": {"width": [16], "depth": [1], "dropout": [0.1], "weight_decay": [0.0001]}}
    frozen = json.load(open("configs/k5_choices.json"))
    for t in frozen["game"]:                       # keep the test fast: fewer LightGBM rounds
        frozen["game"][t]["lightgbm"]["rounds"] = 20
    for t in frozen["player"]:
        frozen["player"][t]["lightgbm"]["rounds"] = 20
    json.dump(frozen, open(tmp_path / "frozen.json", "w"))
    v, t = tmp_path / "v", tmp_path / "t"
    ch = train.run("validate", "data/processed", str(v), manifest_path="configs/features_manifest.csv",
                   player_frac=0.02, cfg=cfg, tag="k6", frozen_path=str(tmp_path / "frozen.json"))
    assert ch["game"]["home_win"]["logistic"] == frozen["game"]["home_win"]["logistic"]
    assert ch["game"]["home_win"]["lightgbm"] == frozen["game"]["home_win"]["lightgbm"]
    assert ch["player"]["pts"]["lightgbm"] == frozen["player"]["pts"]["lightgbm"]
    assert ch["game"]["margin"]["nn"]["combo"]["weight_decay"] in (0.01, 0.1)
    assert ch["player"]["reb"]["nn"] == ch["player"]["pts"]["nn"]          # one network for every stat
    tuning = pd.read_csv(v / "k6_validate_tuning.csv")
    tuned = tuning[tuning.method_kind.isna()]                              # walk-forward rows are not tuning
    assert set(tuned.method) == {"nn"}                                     # nothing else was re-tuned
    assert "nn" in set(tuning[tuning.method_kind.eq("walk_forward")].method)
    vm = pd.read_csv(v / "k6_validate_metrics.csv")
    assert {"nn", "nn+k5", "logistic", "lightgbm", "elo"} <= set(vm[vm.target == "home_win"].method)
    assert {"nn", "nn+k5"} <= set(vm[vm.target == "fg3m"].method)
    with pytest.raises(SystemExit):
        train.run("test", "data/processed", str(tmp_path / "x"), choices_path=str(v / "k6_choices.json"),
                  manifest_path="configs/features_manifest.csv", player_frac=0.02, cfg=cfg, tag="k6",
                  frozen_path=str(tmp_path / "frozen.json"))
    train.run("test", "data/processed", str(t), choices_path=str(v / "k6_choices.json"),
              manifest_path="configs/features_manifest.csv", player_frac=0.02, cfg=cfg, tag="k6")
    tm = pd.read_csv(t / "k6_test_metrics.csv")
    for target in ("home_win", "total", "min", "ast"):
        assert {"nn", "nn+k5"} <= set(tm[(tm.target == target) & (tm.split == "test")].method)
    nn_ll = tm[(tm.target == "home_win") & (tm.split == "test") & (tm.method == "nn")].log_loss.iat[0]
    assert 0.5 < nn_ll < 0.75

    # final stage: saves the networks; predictions average the methods listed in final_methods
    f = tmp_path / "f"
    train.run("final", "data/processed", str(f), choices_path=str(v / "k6_choices.json"),
              manifest_path="configs/features_manifest.csv", player_frac=0.02, cfg=cfg, tag="k6")
    from src.predict.predict import load, predict
    man, fitted = load(str(f / "models"))
    assert man["primary"]["home_win"] == ["logistic", "nn"] and man["primary"]["total"] == "ridge"
    assert man["models"]["player/pts"]["files"]["nn"] == "player_all_nn.joblib"
    assert fitted[("player/pts", "nn")] is fitted[("player/reb", "nn")]          # loaded once
    games = pd.read_parquet("data/processed/game_features.parquet", filters=[("season", "==", "2026-27")]).head(20)
    players = pd.read_parquet("data/processed/player_features.parquet",
                              filters=[("season", "==", "2026-27"), ("status", "==", "played")]).head(200)
    players["status"] = "active"
    g, pl = predict(man, fitted, games, players)
    np.testing.assert_allclose(g.home_win, (g.home_win__logistic + g.home_win__nn) / 2)
    np.testing.assert_allclose(g.total, g.total__ridge)
    np.testing.assert_allclose(pl.pts, (pl.pts__lightgbm + pl.pts__nn) / 2)
    nn_all = fitted[("player/pts", "nn")].predict(
        players[man["models"]["player/pts"]["features"]].astype("float32").to_numpy())
    np.testing.assert_allclose(pl.reb__nn, nn_all[:, man["models"]["player/reb"]["nn_output"]], rtol=1e-6)
    bad = json.loads(json.dumps(cfg))
    bad["final_methods"]["margin"] = ["ridge", "xgboost"]
    with pytest.raises(SystemExit):
        train.run("final", "data/processed", str(tmp_path / "y"), choices_path=str(v / "k6_choices.json"),
                  manifest_path="configs/features_manifest.csv", player_frac=0.02, cfg=bad, tag="k6", only="game")


def test_edge_warnings_flag_choices_at_the_end_of_the_range():
    w = train.edge_warnings({"C": [0.001, 0.01, 0.1], "objective": ["regression", "poisson"], "leaves": [31]},
                            {"C": 0.001, "objective": "poisson", "leaves": 31})
    assert w == ["C = 0.001 is at the low end of [0.001, 0.01, 0.1]"]
    assert train.edge_warnings({"C": [0.001, 0.01, 0.1]}, {"C": 0.01}) == []


def test_diff_view_cancels_league_wide_shifts():
    from src.models.data import game_matrix
    df = pd.DataFrame({"home_pts_l5": [100.0, 110.0], "away_pts_l5": [95.0, 112.0], "home_b2b": [True, False],
                       "away_b2b": [False, False], "elo_prob_home": [0.6, 0.4], "home_only": [1.0, 2.0]})
    cols = list(df.columns)
    names, X = game_matrix(df, cols, "diff")
    assert names == ["diff_pts_l5", "diff_b2b", "elo_prob_home", "home_only"]
    np.testing.assert_allclose(X[:, 0], [5.0, -2.0])
    shifted = df.assign(home_pts_l5=df.home_pts_l5 + 7, away_pts_l5=df.away_pts_l5 + 7)
    np.testing.assert_allclose(game_matrix(shifted, cols, "diff")[1], X)      # league-wide +7: same inputs
    assert game_matrix(df, cols, "raw")[0] == cols
