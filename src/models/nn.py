"""Phase K6: feed-forward neural networks (PyTorch, CPU) on the same inputs as the K5 models.

Preparation (fitted on the training rows only, like the linear models' imputer and scaler):
  - every input: missing -> training median, then standardised with the training mean / std and clipped to +-5;
  - one 0/1 input per distinct missing-value pattern in the training rows (columns that are missing in exactly the
    same rows share one flag: 7 patterns among the game inputs, 44 among the player inputs), so the network can tell
    "not known yet" (early season, no previous game) from an average value.
Network: `depth` hidden layers of `width` units (Linear -> SiLU -> Dropout), one output per target. Win probability:
binary cross-entropy on the logit. Amounts: mean squared error on targets standardised with the training mean / std
(several targets in one network weigh equally). AdamW with a constant learning rate, mini-batches shuffled per epoch.
Tuning: every grid combination is trained with early stopping on the validation rows (the weights of the best epoch
are kept) for `tune_seeds` seeds; the validation loss is that of the seed-averaged prediction. The refit trains
`refit_seeds` networks for the median best epoch and averages their predictions.
"""
from __future__ import annotations

import copy
import itertools
import time

import numpy as np
import pandas as pd
import torch
from torch import nn

from src.models import metrics


# ------------------------------------------------------------------------------------------------ preparation
class Prep:
    def fit(self, X: np.ndarray) -> "Prep":
        X = np.asarray(X, np.float32)
        miss = np.isnan(X)
        with np.errstate(all="ignore"):
            med = np.nanmedian(X, axis=0)
        self.median = np.where(np.isnan(med), 0.0, med).astype(np.float32)
        filled = np.where(miss, self.median, X)
        self.mean = filled.mean(0).astype(np.float32)
        sd = filled.std(0)
        self.std = np.where(sd > 0, sd, 1.0).astype(np.float32)
        reps, seen = [], set()
        for j in np.flatnonzero(miss.any(0) & ~miss.all(0)):
            key = np.packbits(miss[:, j]).tobytes()
            if key not in seen:
                seen.add(key)
                reps.append(int(j))
        self.flag_columns = reps
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        X = np.asarray(X, np.float32)
        miss = np.isnan(X)
        flags = miss[:, self.flag_columns].astype(np.float32)
        Z = (np.where(miss, self.median, X) - self.mean) / self.std
        np.clip(Z, -5, 5, out=Z)
        return np.hstack([Z, flags]).astype(np.float32, copy=False)


# ------------------------------------------------------------------------------------------------ network
def mlp(d_in: int, d_out: int, width: int, depth: int, dropout: float) -> nn.Sequential:
    layers, k = [], d_in
    for _ in range(depth):
        layers += [nn.Linear(k, width), nn.SiLU(), nn.Dropout(dropout)]
        k = width
    return nn.Sequential(*layers, nn.Linear(k, d_out))


def _loss_fn(task: str):
    return nn.BCEWithLogitsLoss() if task == "binary" else nn.MSELoss()


def _batched(net, X: torch.Tensor, bs: int = 8192) -> torch.Tensor:
    net.eval()
    with torch.no_grad():
        return torch.cat([net(X[i:i + bs]) for i in range(0, len(X), bs)])


def train_net(task: str, combo: dict, fixed: dict, X: torch.Tensor, Y: torch.Tensor, seed: int, epochs: int,
              Xva: torch.Tensor | None = None, Yva: torch.Tensor | None = None) -> tuple[dict, int, list[float]]:
    """Returns (state dict of the kept weights, epochs trained for them, validation loss per epoch).

    With validation rows: early stopping (patience `fixed["patience"]`), keeping the best epoch's weights.
    Without: `epochs` epochs, keeping the last weights.
    """
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    net = mlp(X.shape[1], Y.shape[1], combo["width"], combo["depth"], combo["dropout"])
    opt = torch.optim.AdamW(net.parameters(), lr=fixed["lr"], weight_decay=combo["weight_decay"])
    lf = _loss_fn(task)
    bs, n = fixed["batch_size"], len(X)
    best, best_epoch, best_loss, history = None, 0, np.inf, []
    for epoch in range(1, epochs + 1):
        net.train()
        perm = torch.randperm(n, generator=gen)
        for i in range(0, n, bs):
            idx = perm[i:i + bs]
            opt.zero_grad()
            lf(net(X[idx]), Y[idx]).backward()
            opt.step()
        if Xva is None:
            continue
        vl = float(lf(_batched(net, Xva), Yva))
        history.append(vl)
        if vl < best_loss:
            best, best_epoch, best_loss = copy.deepcopy(net.state_dict()), epoch, vl
        elif epoch - best_epoch >= fixed["patience"]:
            break
    if Xva is None:
        return copy.deepcopy(net.state_dict()), epochs, history
    return best, best_epoch, history


class NNModel:
    """Seed-averaged networks plus their preparation; predict() gives probabilities or amounts in target units."""

    def __init__(self, task: str, combo: dict, prep: Prep, y_mean, y_std, states: list[dict], epochs: list[int],
                 n_out: int):
        self.task, self.combo, self.prep, self.states, self.epochs = task, combo, prep, states, epochs
        self.y_mean, self.y_std, self.n_out = np.asarray(y_mean, np.float32), np.asarray(y_std, np.float32), n_out

    def _nets(self):
        d_in = len(self.prep.mean) + len(self.prep.flag_columns)
        for s in self.states:
            net = mlp(d_in, self.n_out, self.combo["width"], self.combo["depth"], self.combo["dropout"])
            net.load_state_dict(s)
            yield net

    def predict(self, X) -> np.ndarray:
        Xt = torch.from_numpy(self.prep.transform(X))
        outs = []
        for net in self._nets():
            o = _batched(net, Xt)
            outs.append(torch.sigmoid(o.double()).numpy() if self.task == "binary" else o.numpy() * self.y_std + self.y_mean)
        p = np.mean(outs, axis=0)
        return p[:, 0] if self.n_out == 1 else p


def _targets(task: str, Y) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    Y = np.asarray(Y, np.float32)
    Y = Y.reshape(len(Y), -1)
    if task == "binary":
        return Y, np.zeros(Y.shape[1], np.float32), np.ones(Y.shape[1], np.float32)
    mu, sd = Y.mean(0), Y.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    return (Y - mu) / sd, mu, sd


def val_loss(task: str, Y, pred, y_std=None) -> float:
    """Selection loss: log loss (win probability); RMSE (one amount); mean of (RMSE / training std)^2 (several)."""
    Y = np.asarray(Y, float)
    if task == "binary":
        return metrics.binary(Y.ravel(), np.asarray(pred).ravel())["log_loss"]
    if Y.ndim == 1 or Y.shape[1] == 1:
        return metrics.regression(Y.ravel(), np.asarray(pred).ravel())["rmse"]
    return float(np.mean(((np.asarray(pred) - Y) / y_std) ** 2))


def grid(ncfg: dict) -> list[dict]:
    keys = sorted(ncfg["grid"])
    return [dict(zip(keys, vals)) for vals in itertools.product(*(ncfg["grid"][k] for k in keys))]


def fit_nn(task: str, ncfg: dict, combo: dict, X, Y, epochs: int, seed: int, threads: int) -> NNModel:
    """Refit: `refit_seeds` networks for `epochs` epochs on every row given (no early stopping)."""
    torch.set_num_threads(threads)
    fx = ncfg["fixed"]
    prep = Prep().fit(X)
    Ys, mu, sd = _targets(task, Y)
    Xt, Yt = torch.from_numpy(prep.transform(X)), torch.from_numpy(Ys)
    states = [train_net(task, combo, fx, Xt, Yt, seed + k, epochs)[0] for k in range(fx["refit_seeds"])]
    return NNModel(task, combo, prep, mu, sd, states, [epochs] * len(states), Yt.shape[1])


def tune_nn(task: str, ncfg: dict, Xtr, Ytr, Xva, Yva, seed: int,
            threads: int) -> tuple[dict, pd.DataFrame, NNModel]:
    """Returns ({"combo", "epochs"}, table of every combination, the best combination's seed-averaged model)."""
    torch.set_num_threads(threads)
    fx = ncfg["fixed"]
    prep = Prep().fit(Xtr)
    Ys, mu, sd = _targets(task, Ytr)
    Yva_np = np.asarray(Yva, np.float32).reshape(len(Yva), -1)
    Yva_s = Yva_np if task == "binary" else (Yva_np - mu) / sd
    Xt, Yt = torch.from_numpy(prep.transform(Xtr)), torch.from_numpy(Ys)
    Xv, Yv = torch.from_numpy(prep.transform(Xva)), torch.from_numpy(Yva_s.astype(np.float32))
    combos = grid(ncfg)
    rows, best_model, best_loss = [], None, np.inf
    for combo in combos:
        t0 = time.time()
        states, epochs = [], []
        for k in range(fx["tune_seeds"]):
            s, e, _ = train_net(task, combo, fx, Xt, Yt, seed + k, fx["max_epochs"], Xv, Yv)
            states.append(s)
            epochs.append(e)
        m = NNModel(task, combo, prep, mu, sd, states, epochs, Yt.shape[1])
        pred = m.predict(Xva)
        vl = val_loss(task, Yva_np if Yva_np.shape[1] > 1 else Yva_np[:, 0], pred, sd)
        row = {**combo, "epochs": int(np.median(epochs)), "seed_epochs": ",".join(map(str, epochs)), "val_loss": vl,
               "seconds": round(time.time() - t0, 1)}
        if Yva_np.shape[1] > 1:
            row.update({f"rmse_{j}": float(np.sqrt(np.mean((pred[:, j] - Yva_np[:, j]) ** 2)))
                        for j in range(Yva_np.shape[1])})
        rows.append(row)
        print(f"  nn {combo}: val loss {vl:.5f}, epochs {epochs}, {row['seconds']}s", flush=True)
        if vl < best_loss:
            best_model, best_loss = m, vl
    table = pd.DataFrame(rows)
    i = int(table.val_loss.idxmin())
    return {"combo": combos[i], "epochs": int(table.loc[i, "epochs"])}, table, best_model
