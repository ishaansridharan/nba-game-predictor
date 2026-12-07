"""Who is out of upcoming games: injury reports from Sportradar and from nba.com.

    python -m src.predict.injuries sportradar      # fetch once, print the parsed table
    python -m src.predict.injuries nbacom          # latest official nba.com report

Both return one row per (player, report) with columns
    source, report_time, team_id, player_id, player_name, status, reason, game_date (nba.com only)
and the raw response is kept under data/raw/injuries/<source>/ (data only; never executed).

Sportradar (trial, ends 2027-01-03): GET league/injuries.json with the key SPORTSRADAR_API from .env (header only).
  Lists every current injury; player ids are nba.com ids ("reference"). Statuses: Out, Out For Season, Day To Day.
nba.com: the official report every 15 minutes, a PDF linked from https://www.nba.com/players/injury-report (the page
  embeds the list of reports). Lists players for the next games only; statuses Out, Doubtful, Questionable, Probable,
  Available. Teams that have not filed yet are listed as NOT YET SUBMITTED (returned in .attrs["not_submitted"]).
  Players are matched to nba.com ids by name within the team.

Which statuses count as out is set in configs/predict.yaml.
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone

import pandas as pd
import requests

RAW = "data/raw/injuries"
SPORTRADAR_URL = "https://api.sportradar.com/nba/trial/v5/en/league/injuries.json"
NBA_PAGE = "https://www.nba.com/players/injury-report"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
COLUMNS = ["source", "report_time", "team_id", "player_id", "player_name", "status", "reason", "game_date"]


def _env(key: str) -> str:
    if os.environ.get(key):
        return os.environ[key]
    for line in open(".env"):
        k, sep, v = line.partition("=")
        if sep and k.strip() == key:
            return v.strip().strip("'\"")
    raise SystemExit(f"{key} not found in the environment or .env")


def _save(source: str, name: str, content: bytes) -> str:
    folder = os.path.join(RAW, source)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    with open(path, "wb") as f:
        f.write(content)
    return path


# ------------------------------------------------------------------------------------------------ Sportradar
def parse_sportradar(data: dict, report_time: str) -> pd.DataFrame:
    rows = []
    for t in data.get("teams", []):
        for p in t.get("players", []):
            for inj in p.get("injuries", []):
                rows.append({"source": "sportradar", "report_time": report_time,
                             "team_id": int(t["reference"]) if t.get("reference") else None,
                             "player_id": int(p["reference"]) if p.get("reference") else None,
                             "player_name": p.get("full_name"), "status": inj.get("status"),
                             "reason": inj.get("desc"), "game_date": None, "updated": inj.get("update_date")})
    df = pd.DataFrame(rows, columns=COLUMNS + ["updated"])
    # a player with several open injuries: keep the most recently updated one
    return (df.sort_values("updated").drop_duplicates("player_id", keep="last").reset_index(drop=True)
            if len(df) else df)


def fetch_sportradar() -> pd.DataFrame:
    r = requests.get(SPORTRADAR_URL, headers={"accept": "application/json", "x-api-key": _env("SPORTSRADAR_API")},
                     timeout=30)
    r.raise_for_status()
    now = datetime.now(timezone.utc)
    _save("sportradar", f"injuries_{now:%Y%m%dT%H%M%SZ}.json", r.content)
    return parse_sportradar(r.json(), now.isoformat(timespec="seconds"))


# ------------------------------------------------------------------------------------------------ nba.com
HEADERS = ["GameDate", "GameTime", "Matchup", "Team", "PlayerName", "CurrentStatus", "Reason"]


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def name_key(last: str, first: str) -> str:
    last = norm(last)
    last = re.sub(r"(jr|sr|ii|iii|iv|v)$", "", last) or last
    return f"{last},{norm(first)}"


def parse_report_words(pages: list[list[dict]]) -> tuple[pd.DataFrame, list[dict]]:
    """Rows from the words of each page (pdfplumber extract_words: text, x0, top).

    Columns are assigned by the x position of the header words; game date/time/matchup/team carry down; a reason that
    wraps onto other lines is attached to the player row nearest in height.
    """
    rows, not_submitted, carry, edges = [], [], {}, None
    for words in pages:
        head = {w["text"]: w["x0"] for w in words if w["text"] in HEADERS}
        if len(head) == len(HEADERS):
            head_top = min(w["top"] for w in words if w["text"] in HEADERS)
            edges = sorted(head.items(), key=lambda kv: kv[1])
        elif edges is not None:        # later pages repeat only the title: reuse the first page's columns
            title = [w["top"] for w in words if w["text"] == "Report:"]
            head_top = (max(title) if title else 0) + 10
        else:
            continue

        def col(x0):
            name = None
            for h, x in edges:
                if x0 >= x - 3:
                    name = h
            return name

        body = sorted((w for w in words if w["top"] > head_top + 5 and not w["text"].startswith("Page")),
                      key=lambda w: (round(w["top"]), w["x0"]))
        lines: dict[int, dict] = {}
        for w in body:
            key = next((k for k in lines if abs(k - w["top"]) < 2), round(w["top"]))
            lines.setdefault(key, {}).setdefault(col(w["x0"]), []).append(w["text"])
        reasons = []   # (top, text) of reason words on lines without a player
        page_rows = []
        for top in sorted(lines):
            ln = {k: " ".join(v) for k, v in lines[top].items()}
            for h in ("GameDate", "GameTime", "Matchup", "Team"):
                if h in ln:
                    carry[h] = ln[h]
            if "PlayerName" in ln and ln["PlayerName"] == "NOTYETSUBMITTED" or "NOTYETSUBMITTED" in ln.values():
                not_submitted.append({"game_date": carry.get("GameDate"), "matchup": carry.get("Matchup"),
                                      "team": carry.get("Team")})
                continue
            if "PlayerName" in ln and "CurrentStatus" in ln:
                page_rows.append({"top": top, "game_date": carry.get("GameDate"), "game_time": carry.get("GameTime"),
                                  "matchup": carry.get("Matchup"), "team": carry.get("Team"),
                                  "player_name": ln["PlayerName"], "status": ln["CurrentStatus"],
                                  "reason": ln.get("Reason", "")})
            elif "Reason" in ln:
                reasons.append((top, ln["Reason"]))
        for top, text in reasons:      # wrapped reason text: nearest player row on the page
            if page_rows:
                r = min(page_rows, key=lambda r: abs(r["top"] - top))
                r["reason"] = (r["reason"] + " " + text).strip()
        rows += page_rows
    return pd.DataFrame(rows).drop(columns="top", errors="ignore"), not_submitted


def team_ids() -> dict[str, int]:
    """normalised full name and nickname -> nba.com team id."""
    from nba_api.stats.static import teams
    out = {}
    for t in teams.get_teams():
        out[norm(t["full_name"])] = t["id"]
        out[norm(t["nickname"])] = t["id"]
    return out


def match_team(name: str, ids: dict[str, int]) -> int | None:
    n = norm(name)
    if n in ids:
        return ids[n]
    hits = {v for k, v in ids.items() if len(k) > 4 and n.endswith(k)}   # "LAClippers" ends with "clippers"
    return hits.pop() if len(hits) == 1 else None


def match_players(df: pd.DataFrame, roster: pd.DataFrame) -> pd.Series:
    """nba.com player id for each report row: "Last,First" matched by name within the team, then league-wide.

    roster: player_id, team_id, first_name, last_name (players listed for each team this season)."""
    r = roster.assign(key=[name_key(l, f) for l, f in zip(roster.last_name, roster.first_name)])
    by_team = r.drop_duplicates(["team_id", "key"]).set_index(["team_id", "key"]).player_id
    anyteam = r.drop_duplicates("key")
    anyteam = anyteam[~anyteam.key.duplicated(keep=False)].set_index("key").player_id
    out = []
    for team, name in zip(df.team_id, df.player_name):
        last, _, first = str(name).partition(",")
        k = name_key(last, first)
        out.append(by_team.get((team, k), anyteam.get(k)))
    return pd.Series(out, index=df.index, dtype="Int64")


def latest_report_url() -> tuple[str, str]:
    html = requests.get(NBA_PAGE, headers={"User-Agent": UA}, timeout=30).text
    data = json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S).group(1))
    reports = data["props"]["pageProps"]["injuryReports"]["reports"]
    if not reports:
        raise SystemExit("nba.com lists no injury report today")
    last = reports[-1]
    return last["url"], last["label"]


def fetch_nbacom(roster: pd.DataFrame) -> pd.DataFrame:
    import pdfplumber
    url, label = latest_report_url()
    r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
    r.raise_for_status()
    path = _save("nbacom", os.path.basename(url), r.content)
    with pdfplumber.open(path) as pdf:
        pages = [p.extract_words() for p in pdf.pages]
    df, not_submitted = parse_report_words(pages)
    m = re.search(r"Injury-Report_(\d{4}-\d{2}-\d{2})_(\d{2})_(\d{2})(AM|PM)", url)
    report_time = f"{m.group(1)} {m.group(2)}:{m.group(3)} {m.group(4)} ET" if m else label
    ids = team_ids()
    df["team_id"] = [match_team(t, ids) for t in df.team]
    df["player_id"] = match_players(df, roster)
    df["source"], df["report_time"] = "nbacom", report_time
    df["game_date"] = pd.to_datetime(df.game_date, format="%m/%d/%Y").dt.date
    out = df[COLUMNS].copy()
    out.attrs["not_submitted"] = not_submitted
    out.attrs["unmatched"] = df.loc[df.player_id.isna(), ["team", "player_name"]].to_dict("records")
    out.attrs["url"] = url
    return out


def season_roster(season: str | None = None) -> pd.DataFrame:
    pg = pd.read_parquet("data/clean/player_games.parquet",
                        columns=["season", "team_id", "player_id", "first_name", "last_name"])
    season = season or pg.season.max()
    return pg[pg.season == season].drop_duplicates(["team_id", "player_id"])


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "sportradar"
    df = fetch_sportradar() if which == "sportradar" else fetch_nbacom(season_roster())
    pd.set_option("display.width", 200)
    print(df.head(30).to_string())
    print(f"{len(df)} rows; statuses: {df.status.value_counts().to_dict()}")
    for k, v in df.attrs.items():
        print(k, v if not isinstance(v, list) else f"{len(v)}: {v[:10]}")


if __name__ == "__main__":
    main()
