"""Collectors for Phase 1. Every request goes through src.ingest.http.Fetcher (cached, paced, logged).

    python -m src.ingest.collect games          # step 1.2: LeagueGameLog T and P for every season
    python -m src.ingest.collect boxscores --sample 5   # step 1.3 sample run

If several requests in a row fail, the run stops and says so (no proxy is configured: we pause and tell the user).
"""
from __future__ import annotations

import argparse
import os
import socket
import ssl
import sys
import time
from datetime import date, timedelta

import pandas as pd
import yaml

from src.ingest.http import Fetcher, RequestFailed, result_sets

INTERIM = "data/interim"
MAX_CONSECUTIVE_FAILURES = 3
NEUTRAL_HOST = "www.google.com"  # only a TLS handshake is made; nothing is sent
NETWORK_POLL = 60            # seconds between checks while this machine is offline
NETWORK_MAX_WAIT = 6 * 3600  # give up (pause) if the network is still down after this long


class Paused(Exception):
    pass


def seasons() -> list[str]:
    cfg = yaml.safe_load(open("configs/seasons.yaml"))["seasons"]
    first, last = int(cfg["first"][:4]), int(cfg["last"][:4])
    return [f"{y}-{str(y + 1)[2:]}" for y in range(first, last + 1)]


def current_season() -> str:
    return seasons()[-1]


def yesterday_mdy() -> str:
    return (date.today() - timedelta(days=1)).strftime("%m/%d/%Y")


def local_network_ok(host: str = NEUTRAL_HOST) -> bool:
    """True if this machine can complete a verified HTTPS handshake with a neutral site.

    False means the problem is on our side (offline, DNS down, a Wi-Fi login page, or a network that intercepts
    HTTPS with its own certificate), not stats.nba.com refusing us.
    """
    try:
        with socket.create_connection((host, 443), timeout=10) as sock:
            with ssl.create_default_context().wrap_socket(sock, server_hostname=host):
                return True
    except OSError:  # includes ssl.SSLError and DNS errors
        return False


def wait_for_network(probe=local_network_ok, sleep=time.sleep, poll=NETWORK_POLL, max_wait=NETWORK_MAX_WAIT) -> bool:
    """Wait until the local network works again. Returns False if it is still down after max_wait seconds."""
    waited = 0
    while not probe():
        if waited >= max_wait:
            return False
        sleep(poll)
        waited += poll
    return True


def run(fetcher: Fetcher, jobs: list[tuple[str, dict]], label: str, probe=local_network_ok, sleep=time.sleep):
    """Fetch every job; return ({index: response}, failed).

    A failure while this machine cannot reach a neutral site over verified HTTPS is a local network problem
    (offline, Wi-Fi login page, HTTPS interception), not a block:
    the run waits for the network (up to NETWORK_MAX_WAIT) and retries the same request.
    Otherwise it stops after MAX_CONSECUTIVE_FAILURES failures in a row (possible block: pause and tell the user).
    """
    out, consecutive, failed = {}, 0, []
    todo = sum(not fetcher.is_cached(e, p) for e, p in jobs)
    print(f"[{label}] {len(jobs)} requests, {todo} not cached yet", flush=True)
    i = 0
    while i < len(jobs):
        endpoint, params = jobs[i]
        try:
            out[i] = fetcher.fetch(endpoint, params)
            consecutive = 0
        except RequestFailed as e:
            if not probe():
                print(f"  local network unusable (offline, Wi-Fi login page or HTTPS interception); waiting ...", flush=True)
                if not wait_for_network(probe, sleep):
                    raise Paused(f"this machine has been offline for over {NETWORK_MAX_WAIT // 3600} h. "
                                 f"Stopped at {endpoint} {params}. Cached responses are kept; rerun to resume.")
                print("  network back; retrying", flush=True)
                continue  # same job again; not counted as a failure
            failed.append((endpoint, params))
            consecutive += 1
            print(f"  FAILED {e}", flush=True)
            if consecutive >= MAX_CONSECUTIVE_FAILURES:
                raise Paused(f"{consecutive} requests in a row failed; stats.nba.com may be blocking or throttling. "
                             f"Stopped at {endpoint} {params}. Cached responses are kept; rerun to resume.")
        i += 1
        if i % 250 == 0:
            print(f"  {i}/{len(jobs)} {fetcher.stats}", flush=True)
    print(f"[{label}] done {fetcher.stats}; {len(failed)} failed", flush=True)
    return out, failed


# ----------------------------------------------------------------------------------------- step 1.2
def game_log_params(season: str, kind: str) -> dict:
    p = {"season": season, "season_type_all_star": "Regular Season", "player_or_team_abbreviation": kind}
    if season == current_season():
        p["date_to_nullable"] = yesterday_mdy()  # in progress: through yesterday, and a new cache file each day
    return p


def collect_games(fetcher: Fetcher):
    for kind, name in (("T", "team"), ("P", "player")):
        jobs = [("LeagueGameLog", game_log_params(s, kind)) for s in seasons()]
        res, _ = run(fetcher, jobs, f"LeagueGameLog {kind}")
        frames = []
        for i, resp in res.items():
            ds = result_sets("LeagueGameLog", resp)["LeagueGameLog"]
            df = pd.DataFrame(ds["data"], columns=ds["headers"])
            df.insert(0, "season", jobs[i][1]["season"])
            frames.append(df)
        os.makedirs(INTERIM, exist_ok=True)
        df = pd.concat(frames, ignore_index=True)
        df.to_parquet(f"{INTERIM}/league_game_log_{name}.parquet", index=False)
        print(f"wrote {INTERIM}/league_game_log_{name}.parquet ({len(df)} rows)")


# ----------------------------------------------------------------------------------------- step 1.3
BOX_SCORES = ["BoxScoreTraditionalV3", "BoxScoreAdvancedV3", "BoxScoreFourFactorsV3", "BoxScoreMiscV3",
              "BoxScoreUsageV3", "BoxScoreScoringV3", "BoxScorePlayerTrackV3"]


def neutral_site_ids(team_log: pd.DataFrame) -> set[str]:
    """Games where no row has a home marker ("vs."): both teams are listed as away."""
    has_home = team_log["MATCHUP"].str.contains(" vs. ", regex=False).groupby(team_log["GAME_ID"]).any()
    return set(has_home[~has_home].index)


def game_ids(team_log: pd.DataFrame | None = None) -> pd.DataFrame:
    g = pd.read_parquet(f"{INTERIM}/league_game_log_team.parquet") if team_log is None else team_log
    if yaml.safe_load(open("configs/seasons.yaml")).get("exclude_neutral_site"):
        g = g[~g["GAME_ID"].isin(neutral_site_ids(g))]
    return g.groupby("GAME_ID", as_index=False).agg(season=("season", "first"), date=("GAME_DATE", "first"))


def collect_boxscores(fetcher: Fetcher, ids: list[str], endpoints: list[str] | None = None):
    jobs = [(ep, {"game_id": gid}) for gid in ids for ep in (endpoints or BOX_SCORES)]
    return run(fetcher, jobs, "box scores")


def per_season_sample(n: int, from_season: str, seed: int) -> list[str]:
    """n random games from each season starting at from_season (e.g. a validation sample)."""
    g = game_ids()
    g = g[g.season >= from_season]
    return g.groupby("season", group_keys=False).apply(lambda d: d.sample(min(n, len(d)), random_state=seed)) \
        .sort_values("GAME_ID").GAME_ID.tolist()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["games", "boxscores"])
    ap.add_argument("--sample", type=int, help="box scores: only this many random games (one per era included)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--games", nargs="*", help="box scores: explicit game ids")
    ap.add_argument("--games-file", help="box scores: file with one game id per line (or space separated)")
    ap.add_argument("--per-season", type=int, help="box scores: this many random games per season ...")
    ap.add_argument("--from-season", default="2013-14", help="... from this season on")
    ap.add_argument("--endpoints", nargs="+", choices=BOX_SCORES, help="box scores: only these endpoints")
    a = ap.parse_args(argv)
    f = Fetcher()
    try:
        if a.what == "games":
            collect_games(f)
        else:
            if a.games:
                ids = a.games
            elif a.games_file:
                ids = open(a.games_file).read().split()
            elif a.per_season:
                ids = per_season_sample(a.per_season, a.from_season, a.seed)
            elif a.sample:
                ids = game_ids().sample(a.sample, random_state=a.seed).GAME_ID.tolist()
            else:
                ids = game_ids().GAME_ID.tolist()
            collect_boxscores(f, ids, a.endpoints)
    except Paused as e:
        print("PAUSED:", e, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
