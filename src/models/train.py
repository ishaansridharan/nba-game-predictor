"""Train and evaluate the game model and the player model (phases K4-K6).

    python -m src.models.train validate --features data/processed --out data/k4/validate
    python -m src.models.train test --features data/processed --choices configs/k4_choices.json --out data/k4/test
    python -m src.models.train final --features data/processed --choices configs/k5_choices.json --out data/k5/final

On Kaggle, kaggle/train/train.ipynb calls run() with the mounted dataset folders.

Stages (settings in configs/models.yaml):
  validate  reads training + validation seasons only. Fits baselines, tunes logistic/ridge regression and LightGBM on
            the training seasons, scores them on the validation season, and writes the chosen settings to
            k4_choices.json. Also a walk-forward check of the home-win models over earlier seasons.
  test      reads every season. Refits the chosen settings (and the baselines) on training + validation, then scores
            the test seasons (once) and the live season so far.
  final     refits the chosen settings on every completed season (training + validation + test), scores the live
            season so far and saves the fitted models with models_manifest.json (for predicting upcoming games).

K6 adds neural networks (src/models/nn.py; settings `nn` in configs/models.yaml): tuned in the validate stage, refit
in test / final when the choices have them. `frozen` (validate only): a choices file whose logistic / ridge / LightGBM
settings are refit as they are instead of re-tuned (K6 keeps the K5 settings and tunes only the networks), e.g.
    python -m src.models.train validate --tag k6 --frozen configs/k5_choices.json --out data/k6/validate
"nn+k5" in the reports = the average of the network and the configs k5_methods method (not tuned).

`only` = "game" or "player" runs one model. Game-model inputs per target: configs/models.yaml game.feature_view.

Game model targets: home_win (probability), margin and total (points). Player model targets: min, pts, reb, ast, fg3m
for players available for the game (played or coach's decision; coach's decision counts as 0).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from src.models import learners as L
from src.models import metrics
from src.models.data import (feature_columns, game_matrix, load_config, matrix, player_rows, read_features,
                             season_range, splits, stage_seasons)

LINEAR = {"binary": "logistic", "regression": "ridge"}


def log(msg: str) -> None:
    print(f"[{datetime.now(timezone.utc):%H:%M:%S}] {msg}", flush=True)


# ------------------------------------------------------------------------------------------------ baselines
def _logit(p):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def game_baselines(task: str, target: str, fit: pd.DataFrame) -> dict:
    """name -> function(df) -> predictions, fitted on `fit` only."""
    y = fit[target].to_numpy(float)
    mean = float(y.mean())
    elo = L.fit_linear(task, 1e6 if task == "binary" else 1e-6, _logit(fit.elo_prob_home).reshape(-1, 1), y)
    out = {"elo": lambda d: L.predict(elo, _logit(d.elo_prob_home).reshape(-1, 1))}
    if task == "binary":
        out = {"home_rate": lambda d: np.full(len(d), mean), **out}
    else:
        out = {"constant": lambda d: np.full(len(d), mean), **out}
        if target == "total":
            del out["elo"]                     # Elo says nothing about how many points are scored
            out["season_pts"] = lambda d: (d.home_pts_std + d.away_pts_std).fillna(mean).to_numpy(float)
    return out


def player_baselines(target: str, fit: pd.DataFrame) -> dict:
    mean = float(fit[target].mean())
    return {"constant": lambda d: np.full(len(d), mean),
            "ewm8": lambda d: d[f"{target}_ewm8"].fillna(mean).to_numpy(float)}


def score(task: str, target: str, d: pd.DataFrame, pred, bins: int) -> dict:
    y = d[target].to_numpy(float)
    if task == "binary":
        return metrics.binary(y, pred, bins)
    m = metrics.regression(y, pred)
    if target == "margin":
        m["win_accuracy"] = float(np.mean((np.asarray(pred) > 0) == (d.home_win.to_numpy() == 1)))
    return m


# ------------------------------------------------------------------------------------------------ helpers
def md_table(df: pd.DataFrame, floats: int = 4) -> str:
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            return "" if np.isnan(v) else f"{v:.{floats}f}"
        return str(v)
    head = "| " + " | ".join(map(str, df.columns)) + " |\n|" + "---|" * len(df.columns)
    return head + "\n" + "\n".join("| " + " | ".join(fmt(v) for v in r) + " |" for r in df.itertuples(index=False))


def versions() -> dict:
    import lightgbm
    import sklearn
    v = {"python": sys.version.split()[0], "pandas": pd.__version__, "numpy": np.__version__,
         "sklearn": sklearn.__version__, "lightgbm": lightgbm.__version__}
    try:
        import torch
        v["torch"] = torch.__version__
    except ImportError:
        pass
    return v


def nn_module():
    from src.models import nn as N   # torch is only needed when networks are trained
    return N


def blend(task: str, a, b) -> np.ndarray:
    """nn+k5: plain average (probabilities for win, amounts otherwise)."""
    return (np.asarray(a, float) + np.asarray(b, float)) / 2


class Out:
    def __init__(self, folder: str, tag: str = "k4"):
        self.folder, self.lines, self.rows, self.tuning, self.cal, self.preds = folder, [], [], [], [], []
        self.tag, self.models = tag, {}
        os.makedirs(folder, exist_ok=True)

    def md(self, *lines: str):
        self.lines.extend(lines)

    def save(self, stage: str):
        f, t = self.folder, self.tag
        open(os.path.join(f, f"{t}_{stage}.md"), "w").write("\n".join(self.lines) + "\n")
        pd.DataFrame(self.rows).to_csv(os.path.join(f, f"{t}_{stage}_metrics.csv"), index=False)
        if self.tuning:
            pd.concat(self.tuning).to_csv(os.path.join(f, f"{t}_{stage}_tuning.csv"), index=False)
        if self.cal:
            pd.concat(self.cal).to_csv(os.path.join(f, f"{t}_{stage}_calibration.csv"), index=False)
        for name, df in self.preds:
            df.to_parquet(os.path.join(f, f"{t}_{stage}_{name}_predictions.parquet"), index=False)

    def save_model(self, model_kind: str, target: str, method: str, model, info: dict):
        """Final stage: write one fitted model under models/ and remember it for models_manifest.json."""
        import joblib
        folder = os.path.join(self.folder, "models")
        os.makedirs(folder, exist_ok=True)
        if method == "lightgbm":
            name = f"{model_kind}_{target}_lightgbm.txt"
            model.save_model(os.path.join(folder, name))
        elif method == "nn" and model_kind == "player":   # one network for every player stat: written once
            name = "player_all_nn.joblib"
            if not os.path.exists(os.path.join(folder, name)):
                joblib.dump(model, os.path.join(folder, name))
        else:
            name = f"{model_kind}_{target}_{method}.joblib"
            joblib.dump(model, os.path.join(folder, name))
        entry = self.models.setdefault(f"{model_kind}/{target}", {**info, "files": {}})
        entry["files"][method] = name


def edge_warnings(values: dict[str, list], chosen: dict) -> list[str]:
    """Numeric settings chosen at the smallest or largest value tried (the best may lie outside the range)."""
    out = []
    for k, vals in values.items():
        nums = [v for v in vals if isinstance(v, (int, float)) and not isinstance(v, bool)]
        if len(nums) > 1 and chosen.get(k) in (min(nums), max(nums)):
            out.append(f"{k} = {chosen[k]} is at the {'low' if chosen[k] == min(nums) else 'high'} end of {nums}")
    return out


def metric_table(rows: list[dict], model: str, target: str, split: str) -> pd.DataFrame:
    df = pd.DataFrame([r for r in rows if r["model"] == model and r["target"] == target and r["split"] == split])
    keep = [c for c in ("method", "n", "log_loss", "brier", "accuracy", "ece", "mae", "rmse", "r2", "bias",
                        "win_accuracy") if c in df.columns and df[c].notna().any()]
    return df[keep]


# ------------------------------------------------------------------------------------------------ stages
def run(stage: str, features_dir: str, out_dir: str, config_path: str = "configs/models.yaml",
        choices_path: str | None = None, manifest_path: str | None = None, player_frac: float | None = None,
        cfg: dict | None = None, only: str | None = None, tag: str = "k4", frozen_path: str | None = None) -> dict:
    t0 = time.time()
    cfg = cfg or load_config(config_path)
    sp = splits(cfg)
    seasons = stage_seasons(cfg, stage)
    man = pd.read_csv(manifest_path or os.path.join(features_dir, "features_manifest.csv"))
    out = Out(out_dir, tag)
    out.md(f"# {tag.upper()} {stage} stage" + (f" ({only} model only)" if only else ""), "",
           f"Run {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Versions: {json.dumps(versions())}.", "",
           "Seasons read: " + ", ".join(seasons) + ".", "",
           "| split | seasons |", "|---|---|",
           *[f"| {k} | {', '.join(v)} |" for k, v in sp.items()], "")
    if player_frac:
        out.md(f"**Player rows sampled: {player_frac:.0%} (smoke run, not a real result).**", "")
    choices = json.load(open(choices_path)) if stage != "validate" else None
    if choices is not None and choices["split"] != sp:
        raise SystemExit(f"choices were made for another split: {choices['split']} vs {sp}")
    frozen = None
    if frozen_path:
        if stage != "validate":
            raise SystemExit("frozen settings are for the validate stage; test / final take them from the choices")
        frozen = json.load(open(frozen_path))
        if frozen["split"] != sp:
            raise SystemExit(f"frozen choices were made for another split: {frozen['split']} vs {sp}")
        out.md(f"Logistic / ridge / LightGBM settings frozen from {os.path.basename(frozen_path)} (refit on the "
               "training seasons, not re-tuned); only the networks are tuned.", "")

    result = {"split": sp, "game": {}, "player": {}}
    if only in (None, "game"):
        game_stage(stage, cfg, sp, seasons, features_dir, man, out, choices, result, frozen)
    if only in (None, "player"):
        player_stage(stage, cfg, sp, seasons, features_dir, man, out, choices, result, player_frac, frozen)

    out.md(f"Total run time: {(time.time() - t0) / 60:.1f} min.")
    out.save(stage)
    if stage == "validate":
        result["made_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        result["player_frac"] = player_frac
        result["only"] = only
        result["frozen_from"] = os.path.basename(frozen_path) if frozen_path else None
        json.dump(result, open(os.path.join(out_dir, f"{tag}_choices.json"), "w"), indent=2)
    if stage == "final":
        for key, entry in out.models.items():
            target = key.split("/")[1]
            wanted = cfg["final_methods"][target]
            missing = [m for m in ([wanted] if isinstance(wanted, str) else wanted) if m not in entry["files"]]
            if missing:
                raise SystemExit(f"{key}: final_methods uses {missing}, which this run did not fit (choices file?)")
        fit_seasons = sp["train"] + sp["validation"] + sp["test"]
        json.dump({"made_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "fit_seasons": fit_seasons,
                   "versions": versions(), "player_frac": player_frac, "primary": cfg["final_methods"],
                   "models": out.models},
                  open(os.path.join(out_dir, "models", "models_manifest.json"), "w"), indent=2)
    log(f"{stage} done in {(time.time() - t0) / 60:.1f} min -> {out_dir}")
    return result


def _fit_and_eval_sets(stage, cfg, sp, df):
    """(fit rows, {split name: rows to score}) for the stage."""
    if stage == "validate":
        return df[df.season.isin(sp["train"])], {"validation": df[df.season.isin(sp["validation"])]}
    if stage == "final":
        live = df[df.season.isin(sp["live"])]
        return (df[df.season.isin(sp["train"] + sp["validation"] + sp["test"])],
                {"live": live} if len(live) else {})
    fit_seasons = sp["train"] + (sp["validation"] if cfg["refit_on_validation"] else [])
    evals = {"test": df[df.season.isin(sp["test"])]}
    evals.update({s: df[df.season == s] for s in sp["test"]})
    evals["live"] = df[df.season.isin(sp["live"])]
    return df[df.season.isin(fit_seasons)], {k: v for k, v in evals.items() if len(v)}


def game_stage(stage, cfg, sp, seasons, features_dir, man, out, choices, result, frozen=None):
    gc, bins, seed, threads = cfg["game"], cfg["calibration_bins"], cfg["seed"], cfg["threads"]
    cols = feature_columns(man, "game")
    g = read_features(os.path.join(features_dir, "game_features.parquet"), seasons)
    fit, evals = _fit_and_eval_sets(stage, cfg, sp, g)
    views = gc.get("feature_view", {})
    out.md("## Game model", "", f"{len(cols)} built features; inputs per target: "
           + ", ".join(f"{t} {views.get(t, 'raw')}" for t in gc["classification"] + gc["regression"])
           + f". Fit rows: {len(fit):,} games ({fit.season.min()} to {fit.season.max()}). "
           + ", ".join(f"{k}: {len(v):,}" for k, v in evals.items()) + ".", "")
    pred_frames = {k: v[["game_id", "season"]].copy() for k, v in evals.items() if k in ("validation", "test", "live")}
    for target in gc["classification"] + gc["regression"]:
        task = "binary" if target in gc["classification"] else "regression"
        view = views.get(target, "raw")
        names, Xfit = game_matrix(fit, cols, view)
        Xev = {k: game_matrix(v, cols, view)[1] for k, v in evals.items()}
        y = fit[target].to_numpy(float)
        log(f"game {target}: baselines")
        methods = {n: f for n, f in game_baselines(task, target, fit).items()}
        lin_name = LINEAR[task]
        first = next(iter(Xev), None)
        if stage == "validate" and frozen is None:
            yv = evals[first][target].to_numpy(float)
            values = gc["logistic_C"] if task == "binary" else gc["ridge_alpha"]
            log(f"game {target}: tuning {lin_name} over {values}")
            best_v, lt = L.tune_linear(task, values, Xfit, y, Xev[first], yv)
            log(f"game {target}: tuning lightgbm ({len(L.grid(gc['lightgbm']))} combinations)")
            best_l, gt, booster = L.tune_lgbm(task, gc["lightgbm"], Xfit, y, Xev[first], yv, seed, threads)
            result["game"][target] = {lin_name: best_v, "lightgbm": {**best_l, "n_train": len(fit)},
                                      "feature_view": view}
            edges = edge_warnings({lin_name: values, **gc["lightgbm"]["grid"]}, {lin_name: best_v, **best_l["combo"]})
            result["game"][target]["edge_warnings"] = edges
            out.tuning += [lt.assign(model="game", target=target, method=lin_name),
                           gt.assign(model="game", target=target, method="lightgbm")]
        else:
            ch = (frozen if stage == "validate" else choices)["game"][target]
            best_v = ch[lin_name]
            rounds = L.refit_rounds(ch["lightgbm"]["rounds"], ch["lightgbm"]["n_train"], len(fit))
            log(f"game {target}: refit {lin_name}={best_v}, lightgbm {ch['lightgbm']['combo']} x {rounds} rounds")
            booster = L.fit_lgbm(L.lgbm_params(task, gc["lightgbm"], ch["lightgbm"]["combo"], seed, threads),
                                 Xfit, y, rounds)
            if ch.get("feature_view", "raw") != view:
                raise SystemExit(f"{target}: choices were tuned on {ch.get('feature_view', 'raw')} inputs, config "
                                 f"says {view}")
            result["game"][target] = {lin_name: best_v, "lightgbm": {**ch["lightgbm"], "refit_rounds": rounds},
                                      "feature_view": view}
            if stage == "validate":    # frozen: the next stage refits these as chosen in the frozen file
                result["game"][target]["lightgbm"] = ch["lightgbm"]
                result["game"][target]["edge_warnings"] = ch.get("edge_warnings", [])
        nnm = None
        if stage == "validate" and "nn" in gc:
            N = nn_module()
            yv = evals[first][target].to_numpy(float)
            log(f"game {target}: tuning nn ({len(N.grid(gc['nn']))} combinations x {gc['nn']['fixed']['tune_seeds']} "
                "seeds)")
            best_n, nt, nnm = N.tune_nn(task, gc["nn"], Xfit, y, Xev[first], yv, seed, threads)
            result["game"][target]["nn"] = {**best_n, "n_train": len(fit)}
            result["game"][target].setdefault("edge_warnings", []).extend(
                f"nn {w}" for w in edge_warnings(gc["nn"]["grid"], best_n["combo"]))
            out.tuning.append(nt.assign(model="game", target=target, method="nn"))
        elif stage != "validate" and "nn" in choices["game"][target]:
            ch_n = choices["game"][target]["nn"]
            log(f"game {target}: refit nn {ch_n['combo']} x {ch_n['epochs']} epochs")
            nnm = nn_module().fit_nn(task, gc["nn"], ch_n["combo"], Xfit, y, ch_n["epochs"], seed, threads)
            result["game"][target]["nn"] = ch_n
        lin = L.fit_linear(task, best_v, Xfit, y)
        if stage == "final":
            info = {"model": "game", "target": target, "task": task, "feature_view": view, "features": cols,
                    "inputs": names, "n_fit": len(fit), "settings": result["game"][target]}
            out.save_model("game", target, lin_name, lin, info)
            out.save_model("game", target, "lightgbm", booster, info)
            if nnm is not None:
                out.save_model("game", target, "nn", nnm, info)
        for split, d in evals.items():
            preds = {n: f(d) for n, f in methods.items()}
            preds[lin_name] = L.predict(lin, Xev[split])
            preds["lightgbm"] = L.predict(booster, Xev[split])
            if nnm is not None:
                preds["nn"] = nnm.predict(Xev[split])
                preds["nn+k5"] = blend(task, preds["nn"], preds[cfg["k5_methods"][target]])
            for n, p in preds.items():
                out.rows.append({"model": "game", "target": target, "split": split, "method": n,
                                 **score(task, target, d, p, bins)})
                if task == "binary" and split in ("validation", "test", "live"):
                    out.cal.append(metrics.calibration(d[target], p, bins).assign(target=target, split=split,
                                                                                  method=n))
                if split in pred_frames:
                    pred_frames[split][f"{target}__{n}"] = np.asarray(p, "float32")
        main = {"validate": "validation", "test": "test", "final": "live"}[stage]
        out.md(f"### {target} ({'probability' if task == 'binary' else 'points'})", "",
               f"{lin_name}: {'C' if task == 'binary' else 'alpha'} = {best_v} "
               f"(converged: {lin.converged_}); "
               f"LightGBM: {result['game'][target]['lightgbm']}."
               + (f" Network: {result['game'][target]['nn']}." if nnm is not None else ""), "")
        for w in result["game"][target].get("edge_warnings", []):
            out.md(f"- **Edge of the tuning range:** {w}.")
        for split in evals:
            out.md(f"**{split}**", "", md_table(metric_table(out.rows, "game", target, split)), "")
        if task == "binary" and any(c.target.iat[0] == target and c.split.iat[0] == main for c in out.cal):
            cal = pd.concat([c for c in out.cal if c.target.iat[0] == target and c.split.iat[0] == main])
            tab = pd.DataFrame({"bin": sorted(cal.bin.unique())})
            for meth in ("elo", lin_name, "lightgbm") + (("nn",) if nnm is not None else ()):
                c = cal[cal.method == meth].set_index("bin")
                tab[f"{meth} games"] = tab.bin.map(c.n).fillna(0).astype(int)
                tab[f"{meth} predicted"] = tab.bin.map(c.mean_pred)
                tab[f"{meth} observed"] = tab.bin.map(c.observed)
            out.md(f"Calibration on {main} (games, mean predicted and observed home-win rate, by predicted-probability "
                   "bin):", "", md_table(tab, 3), "")
        out.md(f"Top LightGBM features by gain ({target}):", "",
               md_table(L.importance(booster, names, 15), 3), "")
        if stage == "validate" and target == "home_win":
            walk_forward(cfg, g, cols, view, result["game"][target], out)
    for split, df in pred_frames.items():
        out.preds.append((f"game_{split}", df))


def walk_forward(cfg, g, cols, view, chosen, out):
    """Home-win models with the chosen settings, each season scored by a fit on every earlier season."""
    gc, bins = cfg["game"], cfg["calibration_bins"]
    rows = []
    for s in season_range(*gc["walk_forward"]):
        fit, ev = g[g.season < s], g[g.season == s]
        log(f"walk-forward {s}: fit {len(fit)} games")
        y = fit.home_win.to_numpy(float)
        preds = {n: f(ev) for n, f in game_baselines("binary", "home_win", fit).items()}
        Xf, Xe = game_matrix(fit, cols, view)[1], game_matrix(ev, cols, view)[1]
        preds["logistic"] = L.predict(L.fit_linear("binary", chosen["logistic"], Xf, y), Xe)
        lg = chosen["lightgbm"]
        rounds = L.refit_rounds(lg["rounds"], lg["n_train"], len(fit))
        b = L.fit_lgbm(L.lgbm_params("binary", gc["lightgbm"], lg["combo"], cfg["seed"], cfg["threads"]),
                       Xf, y, rounds)
        preds["lightgbm"] = L.predict(b, Xe)
        if "nn" in chosen:
            ch_n = chosen["nn"]
            preds["nn"] = nn_module().fit_nn("binary", gc["nn"], ch_n["combo"], Xf, y, ch_n["epochs"],
                                             cfg["seed"], cfg["threads"]).predict(Xe)
        for n, p in preds.items():
            m = metrics.binary(ev.home_win, p, bins)
            rows.append({"season": s, "fit_seasons": f"{fit.season.min()}..{fit.season.max()}", "method": n,
                         "n": m["n"], "log_loss": m["log_loss"], "brier": m["brier"], "accuracy": m["accuracy"],
                         "mean_pred": float(np.mean(p)), "observed": float(ev.home_win.mean())})
    wf = pd.DataFrame(rows)
    out.tuning.append(wf.assign(model="game", target="home_win", method_kind="walk_forward"))
    piv = wf.pivot(index="season", columns="method", values="log_loss")
    out.md("**Walk-forward check (home_win log loss, chosen settings, each season fit on all earlier seasons; "
           "the validation season's row is optimistic for the tuned models):**", "",
           md_table(piv.reset_index()), "",
           "Accuracy:", "", md_table(wf.pivot(index="season", columns="method", values="accuracy").reset_index()),
           "", "Mean predicted home-win probability (observed = actual home-win rate):", "",
           md_table(wf.pivot(index="season", columns="method", values="mean_pred")
                    .join(wf.groupby("season")["observed"].first()).reset_index(), 3), "")


def player_stage(stage, cfg, sp, seasons, features_dir, man, out, choices, result, frac, frozen=None):
    pc, seed, threads = cfg["player"], cfg["seed"], cfg["threads"]
    cols = feature_columns(man, "player")
    need = ["game_id", "season", "player_id", "status"] + pc["targets"]
    missing = [f"{t}_ewm8" for t in pc["targets"] if f"{t}_ewm8" not in cols]
    if missing:
        raise AssertionError(f"baseline columns missing: {missing}")
    log("player: reading")
    p = read_features(os.path.join(features_dir, "player_features.parquet"), seasons,
                      columns=need + [c for c in cols if c not in need], filters=[("status", "in", pc["statuses"])])
    if frac:
        p = p.sample(frac=frac, random_state=seed).sort_index()
    p = player_rows(p, cfg)
    fit, evals = _fit_and_eval_sets(stage, cfg, sp, p)
    del p
    log(f"player: matrices (fit {len(fit):,} rows x {len(cols)} features)")
    Xfit = matrix(fit, cols)
    Xev = {k: matrix(v, cols) for k, v in evals.items()}
    keep_eval = {k: v[need + [f"{t}_ewm8" for t in pc["targets"]]] for k, v in evals.items()}
    fit_small = fit[need].copy()
    n_fit = len(fit)
    del fit, evals
    out.md("## Player model", "",
           f"{len(cols)} features. Rows: players available for the game ({' or '.join(pc['statuses'])}; coach's "
           f"decision counts as 0). Fit rows: {n_fit:,}. " +
           ", ".join(f"{k}: {len(v):,}" for k, v in keep_eval.items()) + ".", "")
    pred_frames = {k: v[["game_id", "season", "player_id", "status"]].copy() for k, v in keep_eval.items()
                   if k in ("validation", "test", "live")}
    nnm, nn_pred, nn_result = None, {}, None
    first = next(iter(Xev), None)
    if stage == "validate" and "nn" in pc:
        N = nn_module()
        log(f"player: tuning one nn for {pc['targets']} ({len(N.grid(pc['nn']))} combinations)")
        best_n, nt, nnm = N.tune_nn("regression", pc["nn"], Xfit, fit_small[pc["targets"]].to_numpy(float),
                                    Xev[first], keep_eval[first][pc["targets"]].to_numpy(float), seed, threads)
        nn_result = {**best_n, "n_train": n_fit, "targets": pc["targets"]}
        nt = nt.rename(columns={f"rmse_{j}": f"rmse_{t}" for j, t in enumerate(pc["targets"])})
        out.tuning.append(nt.assign(model="player", target="all", method="nn"))
    elif stage != "validate" and "nn" in choices["player"][pc["targets"][0]]:
        nn_result = choices["player"][pc["targets"][0]]["nn"]
        if nn_result["targets"] != pc["targets"]:
            raise SystemExit(f"network was tuned for {nn_result['targets']}, config says {pc['targets']}")
        log(f"player: refit nn {nn_result['combo']} x {nn_result['epochs']} epochs")
        nnm = nn_module().fit_nn("regression", pc["nn"], nn_result["combo"], Xfit,
                                 fit_small[pc["targets"]].to_numpy(float), nn_result["epochs"], seed, threads)
    if nnm is not None:
        nn_pred = {k: nnm.predict(v) for k, v in Xev.items()}
    for j, target in enumerate(pc["targets"]):
        y = fit_small[target].to_numpy(float)
        methods = player_baselines(target, fit_small)
        if stage == "validate" and frozen is None:
            yv = keep_eval[first][target].to_numpy(float)
            log(f"player {target}: tuning ridge over {pc['ridge_alpha']}")
            best_v, lt = L.tune_linear("regression", pc["ridge_alpha"], Xfit, y, Xev[first], yv)
            log(f"player {target}: tuning lightgbm ({len(L.grid(pc['lightgbm']))} combinations)")
            best_l, gt, booster = L.tune_lgbm("regression", pc["lightgbm"], Xfit, y, Xev[first], yv, seed, threads)
            result["player"][target] = {"ridge": best_v, "lightgbm": {**best_l, "n_train": n_fit}}
            edges = edge_warnings({"ridge": pc["ridge_alpha"], **pc["lightgbm"]["grid"]},
                                  {"ridge": best_v, **best_l["combo"]})
            result["player"][target]["edge_warnings"] = edges
            out.tuning += [lt.assign(model="player", target=target, method="ridge"),
                           gt.assign(model="player", target=target, method="lightgbm")]
        else:
            ch = (frozen if stage == "validate" else choices)["player"][target]
            best_v = ch["ridge"]
            rounds = L.refit_rounds(ch["lightgbm"]["rounds"], ch["lightgbm"]["n_train"], n_fit)
            log(f"player {target}: refit ridge={best_v}, lightgbm {ch['lightgbm']['combo']} x {rounds} rounds")
            booster = L.fit_lgbm(L.lgbm_params("regression", pc["lightgbm"], ch["lightgbm"]["combo"], seed, threads),
                                 Xfit, y, rounds)
            result["player"][target] = {"ridge": best_v, "lightgbm": {**ch["lightgbm"], "refit_rounds": rounds}}
            if stage == "validate":
                result["player"][target]["lightgbm"] = ch["lightgbm"]
                result["player"][target]["edge_warnings"] = ch.get("edge_warnings", [])
        if nn_result is not None:
            result["player"][target]["nn"] = nn_result
            if stage == "validate" and j == 0:
                result["player"][target].setdefault("edge_warnings", []).extend(
                    f"nn {w}" for w in edge_warnings(pc["nn"]["grid"], nn_result["combo"]))
        lin = L.fit_linear("regression", best_v, Xfit, y)
        if stage == "final":
            info = {"model": "player", "target": target, "task": "regression", "feature_view": "raw",
                    "features": cols, "inputs": cols, "statuses": pc["statuses"], "n_fit": n_fit,
                    "settings": result["player"][target], "nn_output": j}
            out.save_model("player", target, "ridge", lin, info)
            out.save_model("player", target, "lightgbm", booster, info)
            if nnm is not None:
                out.save_model("player", target, "nn", nnm, info)
        for split, d in keep_eval.items():
            preds = {n: f(d) for n, f in methods.items()}
            preds["ridge"] = L.predict(lin, Xev[split])
            preds["lightgbm"] = L.predict(booster, Xev[split])
            if nnm is not None:
                preds["nn"] = nn_pred[split][:, j]
                preds["nn+k5"] = blend("regression", preds["nn"], preds[cfg["k5_methods"][target]])
            for n, pr in preds.items():
                out.rows.append({"model": "player", "target": target, "split": split, "method": n,
                                 **metrics.regression(d[target], pr)})
                if split in pred_frames:
                    pred_frames[split][f"{target}__{n}"] = np.asarray(pr, "float32")
        out.md(f"### {target}", "", f"ridge alpha = {best_v}; LightGBM: {result['player'][target]['lightgbm']}."
               + (f" Network (all stats): {nn_result}." if nn_result else ""), "")
        for w in result["player"][target].get("edge_warnings", []):
            out.md(f"- **Edge of the tuning range:** {w}.")
        for split in keep_eval:
            out.md(f"**{split}**", "", md_table(metric_table(out.rows, "player", target, split)), "")
        out.md(f"Top LightGBM features by gain ({target}):", "", md_table(L.importance(booster, cols, 10), 3), "")
    for split, df in pred_frames.items():
        out.preds.append((f"player_{split}", df))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["validate", "test", "final"])
    ap.add_argument("--features", default="data/processed")
    ap.add_argument("--manifest", default="configs/features_manifest.csv")
    ap.add_argument("--config", default="configs/models.yaml")
    ap.add_argument("--choices", default="configs/k4_choices.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--player-frac", type=float, default=None, help="sample player rows (smoke runs only)")
    ap.add_argument("--only", choices=["game", "player"])
    ap.add_argument("--tag", default="k4", help="prefix of the output files")
    ap.add_argument("--frozen", default=None, help="validate: refit these logistic/ridge/LightGBM settings as they are")
    a = ap.parse_args()
    run(a.stage, a.features, a.out, a.config, a.choices, a.manifest, a.player_frac, only=a.only, tag=a.tag,
        frozen_path=a.frozen)


if __name__ == "__main__":
    main()
