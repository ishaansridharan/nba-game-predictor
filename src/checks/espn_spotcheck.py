"""Step 1 spot check: compare our box scores with ESPN's public data feed (an independent display system).

    python -m src.checks.espn_spotcheck <game_id> ...
Compares points, rebounds and assists per player and per team. ESPN responses are cached in data/raw/espn/.
Games are matched by date and final score, players by normalised name.
Writes reports/step1_espn_spotcheck.md.
"""
import json
import os
import re
import sys
import time
import unicodedata

import pandas as pd
import requests

from src.checks.boxscore_sample import tables

ESPN = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
CACHE = "data/raw/espn"


def get(url, path):
    if not os.path.exists(path):
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        open(path, "w").write(r.text)
        time.sleep(2)
    return json.load(open(path))


def norm(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[.'\-]", " ", s)
    s = re.sub(r"\b(jr|sr|ii|iii|iv)\b", " ", s)
    return " ".join(s.split())


def espn_box(game_date, home_pts, away_pts):
    ymd = game_date.replace("-", "")
    sb = get(f"{ESPN}/scoreboard?dates={ymd}", f"{CACHE}/scoreboard_{ymd}.json")
    for e in sb["events"]:
        c = {x["homeAway"]: int(x["score"]) for x in e["competitions"][0]["competitors"]}
        if c == {"home": home_pts, "away": away_pts}:
            s = get(f"{ESPN}/summary?event={e['id']}", f"{CACHE}/summary_{e['id']}.json")
            rows = []
            for t in s["boxscore"]["players"]:
                st = t["statistics"][0]
                ix = {k: st["labels"].index(k) for k in ("PTS", "REB", "AST", "MIN")}
                for a in st["athletes"]:
                    if a.get("didNotPlay") or not a["stats"]:
                        continue
                    rows.append(dict(team=t["team"]["abbreviation"], name=a["athlete"]["displayName"],
                                     key=norm(a["athlete"]["displayName"]),
                                     **{k.lower(): a["stats"][i] for k, i in ix.items()}))
            return e["id"], pd.DataFrame(rows)
    raise LookupError(f"no ESPN game on {game_date} with score {home_pts}-{away_pts}")


def main(ids):
    os.makedirs(CACHE, exist_ok=True)
    log = pd.read_parquet("data/interim/league_game_log_team.parquet")
    L = ["# Step 1 spot check against ESPN\n",
         "Points, rebounds and assists per player (players with minutes) and per team. "
         "Games matched on date and final score; players on normalised full name.\n"]
    total_bad = 0
    for g in ids:
        gl = log[log.GAME_ID == g]
        home = gl[gl.MATCHUP.str.contains(" vs. ")].iloc[0]
        away = gl[~gl.MATCHUP.str.contains(" vs. ")].iloc[0]
        eid, espn = espn_box(home.GAME_DATE, int(home.PTS), int(away.PTS))
        p = tables(g)[("BoxScoreTraditionalV3", "PlayerStats")]
        p = p[p["minutes"].astype(str).str.strip().ne("")].copy()
        p["key"] = (p["firstName"] + " " + p["familyName"]).map(norm)
        m = p.merge(espn, on="key", how="outer", indicator=True)
        both = m[m._merge == "both"]
        diff = both[(both.points != both.pts.astype(int)) | (both.reboundsTotal != both.reb.astype(int))
                    | (both.assists != both.ast.astype(int))]
        unmatched = m[m._merge != "both"]
        # players with 0 minutes may appear on one side only; flag only unmatched players who scored or had REB/AST
        unmatched = unmatched[(unmatched.points.fillna(0) > 0) | (unmatched.pts.fillna("0").astype(int) > 0)
                              | (unmatched.reboundsTotal.fillna(0) > 0) | (unmatched.reb.fillna("0").astype(int) > 0)
                              | (unmatched.assists.fillna(0) > 0) | (unmatched.ast.fillna("0").astype(int) > 0)]
        ours = p.groupby("teamTricode")[["points", "reboundsTotal", "assists"]].sum()
        theirs = espn.assign(**{k: espn[k].astype(int) for k in ("pts", "reb", "ast")}).groupby("team")[
            ["pts", "reb", "ast"]].sum()
        team_line = "; ".join(f"{t} {r.points}/{r.reboundsTotal}/{r.assists}" for t, r in ours.iterrows())
        espn_line = "; ".join(f"{t} {r.pts}/{r.reb}/{r.ast}" for t, r in theirs.iterrows())
        team_ok = sorted(map(tuple, ours.values.tolist())) == sorted(map(tuple, theirs.values.tolist()))
        bad = len(diff) + len(unmatched) + (not team_ok)
        total_bad += bad
        L.append(f"## {g} ({home.GAME_DATE}, {home.MATCHUP}), ESPN event {eid}\n")
        L.append(f"- players compared: {len(both)} (ours {len(p)}, ESPN {len(espn)})")
        L.append(f"- team PTS/REB/AST, ours: {team_line} | ESPN: {espn_line} → {'match' if team_ok else 'MISMATCH'}")
        L.append(f"- player stat mismatches: {len(diff)}; unmatched players with stats: {len(unmatched)}")
        if len(diff):
            L.append("\n" + diff[["nameI", "points", "pts", "reboundsTotal", "reb", "assists", "ast"]].to_string(index=False))
        if len(unmatched):
            L.append("\n" + unmatched[["nameI", "name", "points", "pts"]].to_string(index=False))
        L.append("")
        print(g, "compared", len(both), "| diffs", len(diff), "| unmatched", len(unmatched), "| team", team_ok)
    L.insert(2, f"**Result: {'all match' if total_bad == 0 else f'{total_bad} problems'}** across {len(ids)} games.\n")
    open("reports/step1_espn_spotcheck.md", "w").write("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
