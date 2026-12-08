"""Phase K5: predict upcoming games.

    python -m src.ingest.update --run          # 1. data up to date (Kaggle version, nba.com game log/schedule/box scores)
    python -m src.clean.kaggle_tables          # 2. clean tables
    python -m src.predict.run [--days 2]       # 3. this: features for upcoming games -> predictions on Kaggle
    python -m src.predict.run --local          #    same, predicting on this machine (.venv-kaggle, same versions)

Steps of this command:
  a. Upcoming games from nba.com's schedule (today, US Eastern, and the next days-1 days).
  b. Who is out: the injury report (Sportradar until the trial ends, then the official nba.com report;
     configs/predict.yaml) and the players' latest listings.
  c. Feature rows of those games (src.features.build with only completed games before them) -> data/upcoming/<run>/.
  d. Predictions: upload the rows as the private dataset nba-predictor-upcoming and run kaggle/predict/predict.ipynb
     (inputs: nba-predictor-models, nba-predictor-upcoming, nba-predictor-code), or predict locally with --local.
  e. reports/predictions/<run>_games.csv, <run>_players.csv and <run>.md (the log src.predict.track scores).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd
import yaml

from src.features.build import build, load_tables
from src.ingest.collect import current_season
from src.predict import injuries as inj
from src.predict.upcoming import availability, schedule_games, with_upcoming

ET = ZoneInfo("America/New_York")
LOCAL_MODELS = "data/kaggle_output/k6_final/models"
MODELS_UPLOAD = "data/kaggle_upload/models"      # the models last published as nba-predictor-models
UPCOMING_ROOT = "data/upcoming"
REPORTS = "reports/predictions"
GAME_INFO = ["game_id", "game_date", "game_datetime_et", "home_tricode", "away_tricode"]


def build_upcoming(today, days: int, cfg: dict) -> tuple[str, dict]:
    made_at = datetime.now(timezone.utc)
    run_id = made_at.strftime("%Y%m%dT%H%M%SZ")
    season = current_season()
    tables = load_tables()
    data_through = max(tables["games"].game_date)
    games, skipped = schedule_games(season, today, days)
    info = {"run_id": run_id, "made_at": made_at.isoformat(timespec="seconds"), "season": season,
            "today_et": str(today), "data_through": str(data_through), "skipped": skipped,
            "kaggle_source_version": yaml.safe_load(open("configs/kaggle_source.yaml"))["version"]}
    if data_through < today - timedelta(days=1):
        print(f"note: completed games only through {data_through}; run src.ingest.update and the clean build first "
              "if games were played since")
    if games.empty:
        raise SystemExit(f"no upcoming games from {today} for {days} day(s); skipped: {skipped}")
    source = "sportradar" if str(today) <= cfg["injuries"]["sportradar_until"] else "nbacom"
    report = inj.fetch_sportradar() if source == "sportradar" else inj.fetch_nbacom(inj.season_roster(season))
    info.update(injury_source=source, injury_report_time=str(report.report_time.iloc[0]) if len(report) else None,
                not_submitted=report.attrs.get("not_submitted", []), unmatched=report.attrs.get("unmatched", []))
    players = availability(tables["player_games"], games, report, cfg, source)
    g, p = build(with_upcoming(tables, games, players), focus=games.game_id.tolist())
    g = g.merge(games[GAME_INFO[:1] + GAME_INFO[2:]], on="game_id")
    p = p.merge(players[["game_id", "player_id", "first_name", "last_name", "injury_status", "uncertain"]],
                on=["game_id", "player_id"], how="left")
    folder = os.path.join(UPCOMING_ROOT, run_id)
    os.makedirs(folder, exist_ok=True)
    g.to_parquet(os.path.join(folder, "upcoming_games.parquet"), index=False)
    p.to_parquet(os.path.join(folder, "upcoming_players.parquet"), index=False)
    report.to_csv(os.path.join(folder, "injury_report.csv"), index=False)
    info["games"] = [f"{r.game_date} {r.away_tricode}@{r.home_tricode}" for r in g.itertuples()]
    info["players_active"] = int((p.status == "active").sum())
    info["players_out"] = int((p.status == "out").sum())
    json.dump(info, open(os.path.join(folder, "run.json"), "w"), indent=2, default=str)
    print(f"{len(g)} games, {info['players_active']} active and {info['players_out']} out players -> {folder}")
    return folder, info


def predict_local(folder: str) -> str:
    out = os.path.join(folder, "pred")
    subprocess.run([".venv-kaggle/bin/python", "-m", "src.predict.predict", "--models", LOCAL_MODELS,
                    "--upcoming", folder, "--out", out], check=True)
    return out


def predict_kaggle(folder: str, info: dict) -> str:
    from src.publish.kaggle_datasets import kaggle, publish_folder, username, wait_ready
    from src.publish.kaggle_train import collect_output, prepare, push_and_wait, uploaded_commit
    user = username()
    commit = uploaded_commit("predict")
    stage = os.path.join("data/kaggle_upload", "upcoming")
    os.makedirs(stage, exist_ok=True)
    for f in os.listdir(stage):
        os.remove(os.path.join(stage, f))
    for f in ("upcoming_games.parquet", "upcoming_players.parquet", "run.json"):
        os.link(os.path.join(folder, f), os.path.join(stage, f))
    publish_folder(user, "nba-predictor-upcoming", "NBA predictor upcoming games",
                   "Feature rows of upcoming NBA games for the predictor", stage, f"run {info['run_id']}",
                   extra={"run_id": info["run_id"]})
    wait_ready(user, "nba-predictor-upcoming")
    kfolder = "data/kaggle_upload/predict"
    models_made_at = json.load(open(os.path.join(MODELS_UPLOAD, "models_manifest.json")))["made_at"]
    prepare(user, {"EXPECTED_COMMIT": commit, "EXPECTED_RUN": info["run_id"], "EXPECTED_MODELS": models_made_at},
            template="kaggle/predict", folder=kfolder, notebook="predict.ipynb")
    ref = f"{user}/nba-predictor-predict"
    push_and_wait(user, kfolder, ref, poll=20)
    out = os.path.join(folder, "pred")
    collect_output(user, ref, out)
    return out


def write_reports(folder: str, pred_dir: str, info: dict) -> None:
    g = pd.read_parquet(os.path.join(folder, "upcoming_games.parquet"))
    p = pd.read_parquet(os.path.join(folder, "upcoming_players.parquet"))
    gp = pd.read_csv(os.path.join(pred_dir, "predictions_games.csv"), dtype={"game_id": str})
    pp = pd.read_csv(os.path.join(pred_dir, "predictions_players.csv"), dtype={"game_id": str})
    games = g[["game_id", "game_datetime_et", "away_tricode", "home_tricode", "elo_prob_home", "home_n_out",
               "away_n_out"]].merge(gp.drop(columns="game_date"), on="game_id")
    games.insert(0, "made_at", info["made_at"])
    games.insert(1, "run_id", info["run_id"])
    tri = pd.concat([g[["game_id", "home_team_id", "home_tricode", "away_tricode"]]
                     .rename(columns={"home_team_id": "team_id", "home_tricode": "team", "away_tricode": "opp"}),
                     g[["game_id", "away_team_id", "away_tricode", "home_tricode"]]
                     .rename(columns={"away_team_id": "team_id", "away_tricode": "team", "home_tricode": "opp"})])
    players = (pp.merge(p[["game_id", "player_id", "first_name", "last_name", "injury_status", "uncertain"]],
                        on=["game_id", "player_id"]).merge(tri, on=["game_id", "team_id"]))
    players.insert(0, "made_at", info["made_at"])
    players.insert(1, "run_id", info["run_id"])
    os.makedirs(REPORTS, exist_ok=True)
    base = os.path.join(REPORTS, info["run_id"])
    games.to_csv(base + "_games.csv", index=False)
    players.to_csv(base + "_players.csv", index=False)
    lines = [f"# Predictions, run {info['run_id']}", "",
             f"Made {info['made_at']} (completed games through {info['data_through']}, Kaggle source "
             f"v{info['kaggle_source_version']}). Who is out: {info['injury_source']} report "
             f"({info.get('injury_report_time')}) and latest listings (configs/predict.yaml).", "",
             "| tip-off (ET) | game | home win | margin (home) | total | Elo home win | out (away/home) |",
             "|---|---|---|---|---|---|---|"]
    for r in games.sort_values("game_datetime_et").itertuples():
        lines.append(f"| {pd.Timestamp(r.game_datetime_et):%a %d %b %H:%M} | {r.away_tricode} @ {r.home_tricode} | "
                     f"{r.home_win:.0%} | {r.margin:+.1f} | {r.total:.1f} | {r.elo_prob_home:.0%} | "
                     f"{int(r.away_n_out)}/{int(r.home_n_out)} |")
    unc = players[players.uncertain.fillna(False).astype(bool)]
    lines += ["", f"Players predicted: {len(players)} (out players get no prediction). Uncertain status "
              f"(counted as playing): {', '.join(f'{a} {b} ({c})' for a, b, c in zip(unc.first_name, unc.last_name, unc.injury_status)) or 'none'}.",
              "", f"Skipped games: {info['skipped'] or 'none'}.", ""]
    if info.get("not_submitted"):
        lines.append(f"Teams without an injury report yet: {info['not_submitted']}.")
    lines += ["", "Top projected scorers:", "", "| player | team | min | pts | reb | ast | 3pm |", "|---|---|---|---|---|---|---|"]
    for r in players.sort_values("pts", ascending=False).head(15).itertuples():
        lines.append(f"| {r.first_name} {r.last_name} | {r.team} vs {r.opp} | {r.min:.1f} | {r.pts:.1f} | {r.reb:.1f} "
                     f"| {r.ast:.1f} | {r.fg3m:.1f} |")
    open(base + ".md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:len(games) + 6]))
    print(f"-> {base}.md, _games.csv, _players.csv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=None)
    ap.add_argument("--date", help="first day (US Eastern), default today")
    ap.add_argument("--local", action="store_true", help="predict on this machine instead of Kaggle")
    a = ap.parse_args()
    cfg = yaml.safe_load(open("configs/predict.yaml"))
    today = datetime.strptime(a.date, "%Y-%m-%d").date() if a.date else datetime.now(ET).date()
    folder, info = build_upcoming(today, a.days or cfg["days"], cfg)
    pred_dir = predict_local(folder) if a.local else predict_kaggle(folder, info)
    write_reports(folder, pred_dir, info)


if __name__ == "__main__":
    main()
