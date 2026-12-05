"""Step 1.3 sample report: parse the cached V3 box scores of the sample games and summarise them.

    python -m src.checks.boxscore_sample <game_id> ...
Writes reports/step1_3_boxscore_sample.md.
"""
import glob
import json
import sys
from datetime import datetime

import pandas as pd

from src.ingest.collect import BOX_SCORES
from src.ingest.http import Fetcher, result_sets

IDS = {"gameId", "teamId", "teamCity", "teamName", "teamTricode", "teamSlug", "personId", "firstName", "familyName",
       "nameI", "playerSlug", "position", "comment", "jerseyNum", "homeTeamId", "awayTeamId", "startersBench"}


def tables(game_id):
    f = Fetcher(client=None)  # cache only: a missing file would raise instead of calling the network
    out = {}
    for ep in BOX_SCORES:
        for name, ds in result_sets(ep, f.fetch(ep, {"game_id": game_id})).items():
            out[(ep, name)] = pd.DataFrame(ds["data"], columns=ds["headers"])
    return out


def md(df):
    cols = [str(c) for c in df.columns]
    rows = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    rows += ["| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(rows)


def main(ids):
    seasons = pd.read_parquet("data/interim/league_game_log_team.parquet").drop_duplicates("GAME_ID") \
        .set_index("GAME_ID")[["season", "GAME_DATE", "MATCHUP"]]
    L = ["# Step 1.3: box-score sample\n"]
    L.append("Games: " + ", ".join(f"{g} ({seasons.loc[g, 'season']}, {seasons.loc[g, 'MATCHUP']})" for g in ids) + "\n")

    # rows and null share of stat columns, per game and box score
    summary = []
    all_t = {}
    for g in ids:
        t = tables(g)
        all_t[g] = t
        for (ep, name), df in t.items():
            stat_cols = [c for c in df.columns if c not in IDS]
            played = df
            if name == "PlayerStats" and "minutes" in df:
                played = df[df["minutes"].astype(str).str.strip().ne("") & df["minutes"].notna()]
            nulls = played[stat_cols].isna().mean().mean() if len(played) else float("nan")
            all_null = [c for c in stat_cols if len(played) and played[c].isna().all()]
            summary.append(dict(season=seasons.loc[g, "season"], game=g, box=ep.removeprefix("BoxScore"),
                                table=name, rows=len(df), rows_played=len(played),
                                null_share=round(nulls, 3), all_null_cols=", ".join(all_null)))
    s = pd.DataFrame(summary)
    L.append("## Rows and missing values\n")
    L.append("`null_share`: share of empty stat cells among players who have minutes. "
             "`all_null_cols`: stat columns empty for every such row.\n")
    L.append(md(s) + "\n")

    first = ids[0]
    L.append(f"## Parsed team tables, game {first} ({seasons.loc[first, 'season']})\n")
    for (ep, name), df in all_t[first].items():
        if name == "TeamStats":
            keep = [c for c in df.columns if c not in IDS - {"teamTricode"}]
            L.append(f"**{ep}**\n\n" + md(df[keep]) + "\n")
    last = ids[-1]
    L.append(f"## Parsed player table (first 6 rows), BoxScoreTraditionalV3, game {last}\n")
    df = all_t[last][("BoxScoreTraditionalV3", "PlayerStats")]
    L.append(md(df[["nameI", "position", "comment", "minutes", "points", "reboundsTotal", "assists",
                    "fieldGoalsAttempted"]].head(6)) + "\n")
    L.append("## DNP comments and minutes formats seen\n")
    pl = pd.concat([t[("BoxScoreTraditionalV3", "PlayerStats")] for t in all_t.values()])
    L.append("- comments: " + "; ".join(sorted(pl["comment"].astype(str).str.strip().replace("", "(blank)").unique())))
    L.append("- minutes values that are not MM:SS with seconds < 60: " +
             ", ".join(sorted({m for m in pl["minutes"].astype(str) if m and not (
                 m.count(":") == 1 and m.split(":")[1].isdigit() and int(m.split(":")[1]) < 60)})) + "\n")

    # timing from the cache files written in this run
    stamps = []
    for g in ids:
        for p in glob.glob("data/raw/BoxScore*/*.json"):
            d = json.load(open(p))
            if d["params"].get("game_id") == g:
                stamps.append(datetime.fromisoformat(d["fetched_at"]))
    span = (max(stamps) - min(stamps)).total_seconds()
    L.append(f"## Timing\n\n{len(stamps)} requests fetched over {span:.0f} s → {span / max(len(stamps) - 1, 1):.2f} s "
             "per request (including the 0.8 s pacing).\n")
    open("reports/step1_3_boxscore_sample.md", "w").write("\n".join(L))
    print(s.to_string(index=False))
    print(f"timing: {len(stamps)} requests in {span:.0f}s")


if __name__ == "__main__":
    main(sys.argv[1:])
