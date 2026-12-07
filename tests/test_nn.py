"""Phase K6 neural networks. Run in the Kaggle-matching environment:

    .venv-kaggle/bin/python -m pytest tests/test_nn.py
"""
import numpy as np
import pytest

pytest.importorskip("torch")
pytest.importorskip("sklearn")

from src.models import nn as N  # noqa: E402

FIXED = {"lr": 0.01, "batch_size": 64, "max_epochs": 60, "patience": 10, "tune_seeds": 2, "refit_seeds": 2}
COMBO = {"width": 32, "depth": 2, "dropout": 0.0, "weight_decay": 0.0}


def test_prep_uses_training_rows_only_and_one_flag_per_missing_pattern():
    X = np.array([[1.0, 10.0, np.nan, 5.0],
                  [3.0, np.nan, np.nan, 5.0],
                  [5.0, 30.0, 7.0, 5.0],
                  [7.0, np.nan, 9.0, 5.0]], np.float32)
    X[:, 1][[1, 3]] = np.nan
    X2 = np.column_stack([X, X[:, 1]])           # same missing rows as column 1 -> no new flag
    p = N.Prep().fit(X2)
    assert p.flag_columns == [1, 2]
    np.testing.assert_allclose(p.median[:3], [4.0, 20.0, 8.0])
    assert p.std[3] == 1.0                        # constant column: no division by zero
    new = np.array([[100.0, np.nan, 8.0, 5.0, 1.0]], np.float32)
    Z = p.transform(new)
    assert Z.shape == (1, 5 + 2)
    assert Z[0, 0] == 5.0                         # far outside the training range: clipped
    assert Z[0, 1] == pytest.approx((20.0 - p.mean[1]) / p.std[1])   # missing -> training median
    np.testing.assert_array_equal(Z[0, 5:], [1.0, 0.0])


def _data(n, seed):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 4)).astype(np.float32)
    y = X[:, 0] * X[:, 1] + 0.1 * r.normal(size=n)            # an interaction: no linear model can fit it
    return X, y


def test_network_learns_an_interaction_and_is_reproducible():
    X, y = _data(3000, 0)
    Xv, yv = _data(1000, 1)
    m = N.fit_nn("regression", {"fixed": FIXED}, COMBO, X, y, epochs=40, seed=0, threads=1)
    pred = m.predict(Xv)
    assert pred.shape == (1000,)
    assert np.sqrt(np.mean((pred - yv) ** 2)) < 0.5 * yv.std()
    again = N.fit_nn("regression", {"fixed": FIXED}, COMBO, X, y, epochs=40, seed=0, threads=1).predict(Xv)
    np.testing.assert_allclose(pred, again, rtol=1e-5, atol=1e-5)


def test_binary_and_several_outputs():
    X, y = _data(2000, 2)
    m = N.fit_nn("binary", {"fixed": FIXED}, COMBO, X, (y > 0).astype(float), epochs=10, seed=0, threads=1)
    p = m.predict(X)
    assert p.shape == (2000,) and ((p >= 0) & (p <= 1)).all() and 0.3 < p.mean() < 0.7
    Y = np.column_stack([y, 100 + 50 * X[:, 2]])              # very different scales: standardised internally
    m2 = N.fit_nn("regression", {"fixed": FIXED}, COMBO, X, Y, epochs=30, seed=0, threads=1)
    P = m2.predict(X)
    assert P.shape == (2000, 2)
    assert abs(P[:, 1].mean() - 100) < 5


def test_tuning_keeps_the_lowest_validation_loss_and_its_best_epoch():
    X, y = _data(2000, 3)
    Xv, yv = _data(500, 4)
    ncfg = {"fixed": FIXED, "grid": {"width": [2, 32], "depth": [1], "dropout": [0.0], "weight_decay": [0.0]}}
    choice, table, model = N.tune_nn("regression", ncfg, X, y, Xv, yv, seed=0, threads=1)
    assert len(table) == 2
    assert choice["combo"] == N.grid(ncfg)[int(table.val_loss.idxmin())]
    assert choice["combo"]["width"] == 32
    assert 1 <= choice["epochs"] <= FIXED["max_epochs"]
    rmse = np.sqrt(np.mean((model.predict(Xv) - yv) ** 2))
    assert rmse == pytest.approx(table.val_loss.min(), rel=1e-5)
