"""Phase K5: bring the raw data up to date (run on this machine; stats.nba.com ignores cloud servers).

    python -m src.ingest.update            # plan: versions, new games and the number of requests; changes nothing
    python -m src.ingest.update --run      # do it

Steps:
  1. Kaggle source: download the live version of every file in configs/kaggle_source.yaml (public, no token) and
     pin it there.
  2. nba.com LeagueGameLog for the current season through yesterday (2 requests; past seasons are cached).
  3. nba.com ScheduleLeagueV2 for the current season, fetched again (1 request): venues, and the upcoming games.
  4. nba.com tracking box score (BoxScorePlayerTrackV3) for every current-season game not cached yet: K1 uses it for
     every game (tracking stats, minutes, the listed players); the other V3 box scores only filled gaps in older
     seasons, and tests/test_clean_tables.py flags any new gap.

Afterwards: python -m src.clean.kaggle_tables, then python -m src.features.build (see src/predict/run.py).
"""
from __future__ import annotations

import argparse
import os
import re
import sys

import pandas as pd
import yaml

from src.ingest import kaggle_download
from src.ingest.collect import (Fetcher, Paused, collect_boxscores, collect_games, current_season, game_ids,
                                game_log_params)
from src.ingest.http import cache_path

SOURCE = "configs/kaggle_source.yaml"
BOX = ["BoxScorePlayerTrackV3"]


def schedule_params(season: str) -> dict:
    return {"league_id": "00", "season": season}


def pin_version(version: int) -> None:
    text = open(SOURCE).read()
    new = re.sub(r"(?m)^version: \d+", f"version: {version}", text)
    if new == text and f"version: {version}" not in text:
        raise SystemExit(f"could not find 'version:' in {SOURCE}")
    open(SOURCE, "w").write(new)


def missing_boxscores(f: Fetcher, season: str) -> list[str]:
    ids = game_ids()
    ids = ids[ids.season == season].GAME_ID.tolist()
    return [g for g in ids if not all(f.is_cached(ep, {"game_id": g}) for ep in BOX)]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    a = ap.parse_args(argv)
    src = yaml.safe_load(open(SOURCE))
    live = kaggle_download.metadata(src["ref"])
    season = current_season()
    f = Fetcher()
    log_cached = [f.is_cached("LeagueGameLog", game_log_params(season, k)) for k in ("T", "P")]
    print(f"Kaggle {src['ref']}: pinned v{src['version']}, live v{live['currentVersionNumber']} "
          f"(updated {live.get('lastUpdated')})")
    print(f"LeagueGameLog {season} through yesterday cached: {all(log_cached)}; "
          f"box scores missing for {len(missing_boxscores(f, season))} games already in the cached game log")
    if not a.run:
        print("plan only: rerun with --run")
        return
    try:
        if live["currentVersionNumber"] != src["version"]:
            v = live["currentVersionNumber"]
            kaggle_download.download(src["ref"], v, src["files"])
            pin_version(v)
            print(f"pinned v{v} in {SOURCE}")
        collect_games(f)                                    # current season through yesterday: a new cache entry
        path = cache_path("ScheduleLeagueV2", schedule_params(season))
        if os.path.exists(path):
            os.replace(path, path + ".previous")
        try:
            f.fetch("ScheduleLeagueV2", schedule_params(season))
        except Exception:
            if os.path.exists(path + ".previous"):
                os.replace(path + ".previous", path)
            raise
        ids = missing_boxscores(f, season)
        print(f"box scores: {len(ids)} games x {len(BOX)} endpoints")
        _, failed = collect_boxscores(f, ids, BOX)
        if failed:
            print(f"{len(failed)} box-score requests failed (listed in data/raw/failures.jsonl); rerun to retry")
    except Paused as e:
        print("PAUSED:", e, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
