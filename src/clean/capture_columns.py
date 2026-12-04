"""One-off: record the live column headers of every catalogued endpoint/variant/data set.

Writes configs/endpoint_columns.json, the source of truth for configs/stat_catalog.csv.

Inputs:
  --catalog-cache DIR  raw header captures made when docs/nba_api_stat_catalog.* was generated
  --expected FILE      the package's expected_data for endpoints that returned nothing live
The endpoints added after the catalog (section 4 of the plan, plus the three box scores
approved on 2026-12-05) are requested live here.
"""
import argparse
import glob
import json
import os
import time

from nba_api.stats import endpoints as E
from nba_api.stats.library.http import NBAStatsHTTP

VARIANT_KEYS = ("player_or_team", "pt_measure_type", "measure_type_detailed_defense", "measure_type_detailed",
                "defense_category", "distance_range", "measure_type_simple", "player_or_team_abbreviation")

GAME_ID = "0022500003"  # a 2025-26 regular-season game (CLE), already used for the catalog
NEW = [
    ("BoxScoreTraditionalV3", dict(game_id=GAME_ID)),
    ("BoxScoreAdvancedV3", dict(game_id=GAME_ID)),
    ("BoxScoreFourFactorsV3", dict(game_id=GAME_ID)),
    ("BoxScoreUsageV3", dict(game_id=GAME_ID)),
    ("BoxScoreScoringV3", dict(game_id=GAME_ID)),
    ("LeagueGameLog", dict(season="2025-26", season_type_all_star="Regular Season", player_or_team_abbreviation="T")),
    ("LeagueGameLog", dict(season="2025-26", season_type_all_star="Regular Season", player_or_team_abbreviation="P")),
]
DEAD = ["TeamAndPlayersVsPlayers", "PlayerDashPtShotDefend"]


def variant_of(params):
    return " / ".join(str(params[k]) for k in VARIANT_KEYS if k in params) or "default"


def fetch(cls, params):
    ep = getattr(E, cls)(timeout=30, get_request=False, **params)
    ep.nba_response = NBAStatsHTTP().send_api_request(endpoint=ep.endpoint, parameters=ep.parameters,
                                                      proxy=None, headers=None, timeout=30)
    v3 = cls.startswith("BoxScore") and cls.endswith("V3")
    dsets = ep.nba_response.get_data_sets(ep.endpoint) if v3 else ep.nba_response.get_data_sets()
    return {name: {"headers": d["headers"], "rows": len(d.get("data") or [])} for name, d in dsets.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog-cache", required=True)
    ap.add_argument("--expected", required=True)
    ap.add_argument("--out", default="configs/endpoint_columns.json")
    a = ap.parse_args()

    rows = []
    for f in sorted(glob.glob(os.path.join(a.catalog_cache, "*.json"))):
        r = json.load(open(f))
        if r["endpoint"] == "LeagueGameFinder":
            continue
        rows.append({"endpoint": r["endpoint"], "variant": variant_of(r["params"]), "source": "live (catalog run)",
                     "datasets": r["datasets"]})
    expected = json.load(open(a.expected))
    for cls in DEAD:
        rows.append({"endpoint": cls, "variant": "default", "source": "expected_data (endpoint returned empty)",
                     "datasets": {k: {"headers": v, "rows": None} for k, v in expected[cls].items()}})
    for cls, params in NEW:
        rows.append({"endpoint": cls, "variant": variant_of(params), "source": f"live {time.strftime('%Y-%m-%d')}",
                     "datasets": fetch(cls, params)})
        print("ok", cls, variant_of(params), {k: (len(v["headers"]), v["rows"]) for k, v in rows[-1]["datasets"].items()})
        time.sleep(0.8)
    json.dump(rows, open(a.out, "w"), indent=1)
    print("wrote", a.out, len(rows), "endpoint/variant entries")


if __name__ == "__main__":
    main()
