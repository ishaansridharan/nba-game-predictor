"""Phase K4: train and evaluate the game model and the player model.

    python -m src.models.train validate --features data/processed --out data/k4/validate
    python -m src.models.train test --features data/processed --choices configs/k4_choices.json --out data/k4/test

On Kaggle, kaggle/train/train.ipynb calls run() with the mounted dataset folders.

Stages (settings in configs/models.yaml):
  validate  reads training + validation seasons only. Fits baselines, tunes logistic/ridge regression and LightGBM on
            the training seasons, scores them on the validation season, and writes the chosen settings to
            k4_choices.json. Also a walk-forward check of the home-win models over earlier seasons.
  test      reads every season. Refits the chosen settings (and the baselines) on training + validation, then scores
            the test seasons (once) and the live season so far.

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
from src.models.data import (feature_columns, load_config, matrix, player_rows, read_features, season_range, splits,
                             stage_seasons)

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
    return {"python": sys.version.split()[0], "pandas": pd.__version__, "numpy": np.__version__,
            "sklearn": sklearn.__version__, "lightgbm": lightgbm.__version__}


class Out:
    def __init__(self, folder: str):
        self.folder, self.lines, self.rows, self.tuning, self.cal, self.preds = folder, [], [], [], [], []
        os.makedirs(folder, exist_ok=True)

    def md(self, *lines: str):
        self.lines.extend(lines)

    def save(self, stage: str):
        f = self.folder
        open(os.path.join(f, f"k4_{stage}.md"), "w").write("\n".join(self.lines) + "\n")
        pd.DataFrame(self.rows).to_csv(os.path.join(f, f"k4_{stage}_metrics.csv"), index=False)
        if self.tuning:
            pd.concat(self.tuning).to_csv(os.path.join(f, f"k4_{stage}_tuning.csv"), index=False)
        if self.cal:
            pd.concat(self.cal).to_csv(os.path.join(f, f"k4_{stage}_calibration.csv"), index=False)
        for name, df in self.preds:
            df.to_parquet(os.path.join(f, f"k4_{stage}_{name}_predictions.parquet"), index=False)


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
        cfg: dict | None = None) -> dict:
    t0 = time.time()
    cfg = cfg or load_config(config_path)
    sp = splits(cfg)
    seasons = stage_seasons(cfg, stage)
    man = pd.read_csv(manifest_path or os.path.join(features_dir, "features_manifest.csv"))
    out = Out(out_dir)
    out.md(f"# K4 {stage} stage", "",
           f"Run {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. Versions: {json.dumps(versions())}.", "",
           "Seasons read: " + ", ".join(seasons) + ".", "",
           "| split | seasons |", "|---|---|",
           *[f"| {k} | {', '.join(v)} |" for k, v in sp.items()], "")
    if player_frac:
        out.md(f"**Player rows sampled: {player_frac:.0%} (smoke run, not a real result).**", "")
    choices = json.load(open(choices_path)) if stage == "test" else None
    if stage == "test" and choices["split"] != sp:
        raise SystemExit(f"choices were made for another split: {choices['split']} vs {sp}")

    result = {"split": sp, "game": {}, "player": {}}
    game_stage(stage, cfg, sp, seasons, features_dir, man, out, choices, result)
    player_stage(stage, cfg, sp, seasons, features_dir, man, out, choices, result, player_frac)

    out.md(f"Total run time: {(time.time() - t0) / 60:.1f} min.")
    out.save(stage)
    if stage == "validate":
        result["made_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        result["player_frac"] = player_frac
        json.dump(result, open(os.path.join(out_dir, "k4_choices.json"), "w"), indent=2)
    log(f"{stage} done in {(time.time() - t0) / 60:.1f} min -> {out_dir}")
    return result


def _fit_and_eval_sets(stage, cfg, sp, df):
    """(fit rows, {split name: rows to score}) for the stage."""
    if stage == "validate":
        return df[df.season.isin(sp["train"])], {"validation": df[df.season.isin(sp["validation"])]}
    fit_seasons = sp["train"] + (sp["validation"] if cfg["refit_on_validation"] else [])
    evals = {"test": df[df.season.isin(sp["test"])]}
    evals.update({s: df[df.season == s] for s in sp["test"]})
    evals["live"] = df[df.season.isin(sp["live"])]
    return df[df.season.isin(fit_seasons)], {k: v for k, v in evals.items() if len(v)}


def game_stage(stage, cfg, sp, seasons, features_dir, man, out, choices, result):
    gc, bins, seed, threads = cfg["game"], cfg["calibration_bins"], cfg["seed"], cfg["threads"]
    cols = feature_columns(man, "game")
    g = read_features(os.path.join(features_dir, "game_features.parquet"), seasons)
    fit, evals = _fit_and_eval_sets(stage, cfg, sp, g)
    Xfit = matrix(fit, cols)
    Xev = {k: matrix(v, cols) for k, v in evals.items()}
    out.md("## Game model", "", f"{len(cols)} features. Fit rows: {len(fit):,} games ({fit.season.min()} to "
           f"{fit.season.max()}). " + ", ".join(f"{k}: {len(v):,}" for k, v in evals.items()) + ".", "")
    pred_frames = {k: v[["game_id", "season"]].copy() for k, v in evals.items() if k in ("validation", "test", "live")}
    for target in gc["classification"] + gc["regression"]:
        task = "binary" if target in gc["classification"] else "regression"
        y = fit[target].to_numpy(float)
        log(f"game {target}: baselines")
        methods = {n: f for n, f in game_baselines(task, target, fit).items()}
        lin_name = LINEAR[task]
        if stage == "validate":
            first = next(iter(Xev))
            yv = evals[first][target].to_numpy(float)
            values = gc["logistic_C"] if task == "binary" else gc["ridge_alpha"]
            log(f"game {target}: tuning {lin_name} over {values}")
            best_v, lt = L.tune_linear(task, values, Xfit, y, Xev[first], yv)
            log(f"game {target}: tuning lightgbm ({len(L.grid(gc['lightgbm']))} combinations)")
            best_l, gt, booster = L.tune_lgbm(task, gc["lightgbm"], Xfit, y, Xev[first], yv, seed, threads)
            result["game"][target] = {lin_name: best_v, "lightgbm": {**best_l, "n_train": len(fit)}}
            edges = edge_warnings({lin_name: values, **gc["lightgbm"]["grid"]}, {lin_name: best_v, **best_l["combo"]})
            result["game"][target]["edge_warnings"] = edges
            out.tuning += [lt.assign(model="game", target=target, method=lin_name),
                           gt.assign(model="game", target=target, method="lightgbm")]
        else:
            ch = choices["game"][target]
            best_v = ch[lin_name]
            rounds = L.refit_rounds(ch["lightgbm"]["rounds"], ch["lightgbm"]["n_train"], len(fit))
            log(f"game {target}: refit {lin_name}={best_v}, lightgbm {ch['lightgbm']['combo']} x {rounds} rounds")
            booster = L.fit_lgbm(L.lgbm_params(task, gc["lightgbm"], ch["lightgbm"]["combo"], seed, threads),
                                 Xfit, y, rounds)
            result["game"][target] = {lin_name: best_v, "lightgbm": {**ch["lightgbm"], "refit_rounds": rounds}}
        lin = L.fit_linear(task, best_v, Xfit, y)
        for split, d in evals.items():
            preds = {n: f(d) for n, f in methods.items()}
            preds[lin_name] = L.predict(lin, Xev[split])
            preds["lightgbm"] = L.predict(booster, Xev[split])
            for n, p in preds.items():
                out.rows.append({"model": "game", "target": target, "split": split, "method": n,
                                 **score(task, target, d, p, bins)})
                if task == "binary" and split in ("validation", "test", "live"):
                    out.cal.append(metrics.calibration(d[target], p, bins).assign(target=target, split=split,
                                                                                  method=n))
                if split in pred_frames:
                    pred_frames[split][f"{target}__{n}"] = np.asarray(p, "float32")
        main = "validation" if stage == "validate" else "test"
        out.md(f"### {target} ({'probability' if task == 'binary' else 'points'})", "",
               f"{lin_name}: {'C' if task == 'binary' else 'alpha'} = {best_v} "
               f"(converged: {lin.converged_}); "
               f"LightGBM: {result['game'][target]['lightgbm']}.", "")
        for w in result["game"][target].get("edge_warnings", []):
            out.md(f"- **Edge of the tuning range:** {w}.")
        for split in evals:
            out.md(f"**{split}**", "", md_table(metric_table(out.rows, "game", target, split)), "")
        if task == "binary":
            cal = pd.concat([c for c in out.cal if c.target.iat[0] == target and c.split.iat[0] == main])
            tab = pd.DataFrame({"bin": sorted(cal.bin.unique())})
            for meth in ("elo", lin_name, "lightgbm"):
                c = cal[cal.method == meth].set_index("bin")
                tab[f"{meth} games"] = tab.bin.map(c.n).fillna(0).astype(int)
                tab[f"{meth} predicted"] = tab.bin.map(c.mean_pred)
                tab[f"{meth} observed"] = tab.bin.map(c.observed)
            out.md(f"Calibration on {main} (games, mean predicted and observed home-win rate, by predicted-probability "
                   "bin):", "", md_table(tab, 3), "")
        out.md(f"Top LightGBM features by gain ({target}):", "",
               md_table(L.importance(booster, cols, 15), 3), "")
        if stage == "validate" and target == "home_win":
            walk_forward(cfg, g, cols, result["game"][target], out)
    for split, df in pred_frames.items():
        out.preds.append((f"game_{split}", df))


def walk_forward(cfg, g, cols, chosen, out):
    """Home-win models with the chosen settings, each season scored by a fit on every earlier season."""
    gc, bins = cfg["game"], cfg["calibration_bins"]
    rows = []
    for s in season_range(*gc["walk_forward"]):
        fit, ev = g[g.season < s], g[g.season == s]
        log(f"walk-forward {s}: fit {len(fit)} games")
        y = fit.home_win.to_numpy(float)
        preds = {n: f(ev) for n, f in game_baselines("binary", "home_win", fit).items()}
        preds["logistic"] = L.predict(L.fit_linear("binary", chosen["logistic"], matrix(fit, cols), y),
                                      matrix(ev, cols))
        lg = chosen["lightgbm"]
        rounds = L.refit_rounds(lg["rounds"], lg["n_train"], len(fit))
        b = L.fit_lgbm(L.lgbm_params("binary", gc["lightgbm"], lg["combo"], cfg["seed"], cfg["threads"]),
                       matrix(fit, cols), y, rounds)
        preds["lightgbm"] = L.predict(b, matrix(ev, cols))
        for n, p in preds.items():
            m = metrics.binary(ev.home_win, p, bins)
            rows.append({"season": s, "fit_seasons": f"{fit.season.min()}..{fit.season.max()}", "method": n,
                         "n": m["n"], "log_loss": m["log_loss"], "brier": m["brier"], "accuracy": m["accuracy"]})
    wf = pd.DataFrame(rows)
    out.tuning.append(wf.assign(model="game", target="home_win", method_kind="walk_forward"))
    piv = wf.pivot(index="season", columns="method", values="log_loss")
    out.md("**Walk-forward check (home_win log loss, chosen settings, each season fit on all earlier seasons; "
           "the validation season's row is optimistic for the tuned models):**", "",
           md_table(piv.reset_index()), "",
           "Accuracy:", "", md_table(wf.pivot(index="season", columns="method", values="accuracy").reset_index()),
           "")


def player_stage(stage, cfg, sp, seasons, features_dir, man, out, choices, result, frac):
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
    for target in pc["targets"]:
        y = fit_small[target].to_numpy(float)
        methods = player_baselines(target, fit_small)
        if stage == "validate":
            first = next(iter(Xev))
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
            ch = choices["player"][target]
            best_v = ch["ridge"]
            rounds = L.refit_rounds(ch["lightgbm"]["rounds"], ch["lightgbm"]["n_train"], n_fit)
            log(f"player {target}: refit ridge={best_v}, lightgbm {ch['lightgbm']['combo']} x {rounds} rounds")
            booster = L.fit_lgbm(L.lgbm_params("regression", pc["lightgbm"], ch["lightgbm"]["combo"], seed, threads),
                                 Xfit, y, rounds)
            result["player"][target] = {"ridge": best_v, "lightgbm": {**ch["lightgbm"], "refit_rounds": rounds}}
        lin = L.fit_linear("regression", best_v, Xfit, y)
        for split, d in keep_eval.items():
            preds = {n: f(d) for n, f in methods.items()}
            preds["ridge"] = L.predict(lin, Xev[split])
            preds["lightgbm"] = L.predict(booster, Xev[split])
            for n, pr in preds.items():
                out.rows.append({"model": "player", "target": target, "split": split, "method": n,
                                 **metrics.regression(d[target], pr)})
                if split in pred_frames:
                    pred_frames[split][f"{target}__{n}"] = np.asarray(pr, "float32")
        out.md(f"### {target}", "", f"ridge alpha = {best_v}; LightGBM: {result['player'][target]['lightgbm']}.", "")
        for w in result["player"][target].get("edge_warnings", []):
            out.md(f"- **Edge of the tuning range:** {w}.")
        for split in keep_eval:
            out.md(f"**{split}**", "", md_table(metric_table(out.rows, "player", target, split)), "")
        out.md(f"Top LightGBM features by gain ({target}):", "", md_table(L.importance(booster, cols, 10), 3), "")
    for split, df in pred_frames.items():
        out.preds.append((f"player_{split}", df))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["validate", "test"])
    ap.add_argument("--features", default="data/processed")
    ap.add_argument("--manifest", default="configs/features_manifest.csv")
    ap.add_argument("--config", default="configs/models.yaml")
    ap.add_argument("--choices", default="configs/k4_choices.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--player-frac", type=float, default=None, help="sample player rows (smoke runs only)")
    a = ap.parse_args()
    run(a.stage, a.features, a.out, a.config, a.choices, a.manifest, a.player_frac)


if __name__ == "__main__":
    main()
