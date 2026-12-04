"""Build configs/stat_catalog.csv: one row per (endpoint, variant, dataset, raw column).

Columns:
  endpoint, variant, dataset, raw_column  - where the column comes from
  entity          player | team | team_starters_bench | shot | league | lineup | schedule
  role            key | label | stat | rank | shot_event | zone_stat
  canonical_name  one snake_case name per stat, shared across endpoints
  naming          alias (configs/column_aliases.csv) | auto (lowercase) | manual (MANUAL below)
  endpoint_group  1 | 2 | 3 | 4 | dead | unassigned   (section 4 of the plan)
  group           endpoint_group, or "drop" when a drop rule removed the column
  keep            y | n | ?   ("?" = waiting for the user's decision; see `note`)
  model           game | player | both | ""            (only for keep != n)
  reason          why keep is n
  note            why keep is "?", or other caveats

Run: python -m src.clean.registry
"""
import csv
import json
import re
from collections import defaultdict

COLUMNS_JSON = "configs/endpoint_columns.json"
ALIASES_CSV = "configs/column_aliases.csv"
OUT_CSV = "configs/stat_catalog.csv"

# ---------------------------------------------------------------- endpoint groups (plan section 4)
GROUP = {
    # group 1: per game. Order = priority when the same stat comes from several box scores.
    "BoxScoreTraditionalV3": "1", "BoxScoreAdvancedV3": "1", "BoxScoreFourFactorsV3": "1",
    "BoxScoreMiscV3": "1", "BoxScoreUsageV3": "1", "BoxScoreScoringV3": "1", "BoxScorePlayerTrackV3": "1",
    "LeagueGameLog": "1",
    "ShotChartDetail": "2",
    "LeagueDashPlayerStats": "3", "LeagueDashTeamStats": "3", "LeagueDashPtStats": "3",
    "LeagueDashPtDefend": "3", "LeagueDashPtTeamDefend": "3", "LeagueDashTeamPtShot": "3",
    "PlayerDashboardByLastNGames": "4", "PlayerNextNGames": "4", "LeagueDashPlayerClutch": "4",
    "LeagueDashTeamClutch": "4", "TeamDashboardByGeneralSplits": "4", "TeamDashboardByShootingSplits": "4",
    "PlayerDashPtPass": "4", "PlayerDashPtReb": "4", "PlayerDashPtShots": "4",
    "LeagueDashPlayerShotLocations": "4", "LeagueDashTeamShotLocations": "4",
    "TeamAndPlayersVsPlayers": "dead", "PlayerDashPtShotDefend": "dead",
    # not in the plan's section 4 table -> the user decides
    # not in the plan's section 4 table; user put them in group 4 on 2026-12-05
    "ShotChartLeagueWide": "4", "ShotChartLineupDetail": "4",
}
SOURCE_PRIORITY = list(GROUP)  # earlier = preferred when deduplicating
VARIANT_PRIORITY = ["Base", "Advanced", "Four Factors", "Misc", "Scoring", "Usage", "Opponent", "Defense",
                    "Drives", "CatchShoot", "PullUpShot", "Passing", "Possessions", "Rebounding", "SpeedDistance",
                    "ElbowTouch", "PostTouch", "PaintTouch", "Efficiency"]

# ---------------------------------------------------------------- camelCase (V3 box score) aliases
# Hand-written. Target names are the stats endpoints' short names, lowercased.
ALIASES = {
    "minutes": "min", "fieldGoalsMade": "fgm", "fieldGoalsAttempted": "fga", "fieldGoalsPercentage": "fg_pct",
    "threePointersMade": "fg3m", "threePointersAttempted": "fg3a", "threePointersPercentage": "fg3_pct",
    "freeThrowsMade": "ftm", "freeThrowsAttempted": "fta", "freeThrowsPercentage": "ft_pct",
    "reboundsOffensive": "oreb", "reboundsDefensive": "dreb", "reboundsTotal": "reb", "assists": "ast",
    "steals": "stl", "blocks": "blk", "turnovers": "tov", "foulsPersonal": "pf", "points": "pts",
    "plusMinusPoints": "plus_minus",
    # Advanced
    "estimatedOffensiveRating": "e_off_rating", "offensiveRating": "off_rating",
    "estimatedDefensiveRating": "e_def_rating", "defensiveRating": "def_rating",
    "estimatedNetRating": "e_net_rating", "netRating": "net_rating", "assistPercentage": "ast_pct",
    "assistToTurnover": "ast_to", "assistRatio": "ast_ratio", "offensiveReboundPercentage": "oreb_pct",
    "defensiveReboundPercentage": "dreb_pct", "reboundPercentage": "reb_pct", "turnoverRatio": "tov_ratio",
    "estimatedTeamTurnoverPercentage": "e_tm_tov_pct", "effectiveFieldGoalPercentage": "efg_pct",
    "trueShootingPercentage": "ts_pct", "usagePercentage": "usg_pct", "estimatedUsagePercentage": "e_usg_pct",
    "estimatedPace": "e_pace", "pace": "pace", "pacePer40": "pace_per40", "possessions": "poss", "PIE": "pie",
    # Four factors
    "freeThrowAttemptRate": "fta_rate", "teamTurnoverPercentage": "tm_tov_pct",
    "oppEffectiveFieldGoalPercentage": "opp_efg_pct", "oppFreeThrowAttemptRate": "opp_fta_rate",
    "oppTeamTurnoverPercentage": "opp_tov_pct", "oppOffensiveReboundPercentage": "opp_oreb_pct",
    # Misc
    "pointsOffTurnovers": "pts_off_tov", "pointsSecondChance": "pts_2nd_chance", "pointsFastBreak": "pts_fb",
    "pointsPaint": "pts_paint", "oppPointsOffTurnovers": "opp_pts_off_tov",
    "oppPointsSecondChance": "opp_pts_2nd_chance", "oppPointsFastBreak": "opp_pts_fb",
    "oppPointsPaint": "opp_pts_paint", "blocksAgainst": "blka", "foulsDrawn": "pfd",
    # Usage
    "percentageFieldGoalsMade": "pct_fgm", "percentageFieldGoalsAttempted": "pct_fga",
    "percentageThreePointersMade": "pct_fg3m", "percentageThreePointersAttempted": "pct_fg3a",
    "percentageFreeThrowsMade": "pct_ftm", "percentageFreeThrowsAttempted": "pct_fta",
    "percentageReboundsOffensive": "pct_oreb", "percentageReboundsDefensive": "pct_dreb",
    "percentageReboundsTotal": "pct_reb", "percentageAssists": "pct_ast", "percentageTurnovers": "pct_tov",
    "percentageSteals": "pct_stl", "percentageBlocks": "pct_blk", "percentageBlocksAllowed": "pct_blka",
    "percentagePersonalFouls": "pct_pf", "percentagePersonalFoulsDrawn": "pct_pfd", "percentagePoints": "pct_pts",
    # Scoring
    "percentageFieldGoalsAttempted2pt": "pct_fga_2pt", "percentageFieldGoalsAttempted3pt": "pct_fga_3pt",
    "percentagePoints2pt": "pct_pts_2pt", "percentagePointsMidrange2pt": "pct_pts_2pt_mr",
    "percentagePoints3pt": "pct_pts_3pt", "percentagePointsFastBreak": "pct_pts_fb",
    "percentagePointsFreeThrow": "pct_pts_ft", "percentagePointsOffTurnovers": "pct_pts_off_tov",
    "percentagePointsPaint": "pct_pts_paint", "percentageAssisted2pt": "pct_ast_2pm",
    "percentageUnassisted2pt": "pct_uast_2pm", "percentageAssisted3pt": "pct_ast_3pm",
    "percentageUnassisted3pt": "pct_uast_3pm", "percentageAssistedFGM": "pct_ast_fgm",
    "percentageUnassistedFGM": "pct_uast_fgm",
    # Player tracking (units checked live 2026-12-05: distance in miles, speed in mph)
    "speed": "avg_speed", "distance": "dist_miles", "reboundChancesOffensive": "oreb_chances",
    "reboundChancesDefensive": "dreb_chances", "reboundChancesTotal": "reb_chances", "touches": "touches",
    "secondaryAssists": "secondary_ast", "freeThrowAssists": "ft_ast", "passes": "passes_made",
    "contestedFieldGoalsMade": "contested_fgm", "contestedFieldGoalsAttempted": "contested_fga",
    "contestedFieldGoalPercentage": "contested_fg_pct", "uncontestedFieldGoalsMade": "uncontested_fgm",
    "uncontestedFieldGoalsAttempted": "uncontested_fga", "uncontestedFieldGoalsPercentage": "uncontested_fg_pct",
    "fieldGoalPercentage": "fg_pct", "defendedAtRimFieldGoalsMade": "def_rim_fgm",
    "defendedAtRimFieldGoalsAttempted": "def_rim_fga", "defendedAtRimFieldGoalPercentage": "def_rim_fg_pct",
    # keys / labels
    "gameId": "game_id", "teamId": "team_id", "personId": "player_id", "position": "position",
    "comment": "comment", "homeTeamId": "home_team_id", "awayTeamId": "away_team_id",
    "teamCity": "team_city", "teamName": "team_name", "teamTricode": "team_abbreviation", "teamSlug": "team_slug",
    "firstName": "first_name", "familyName": "family_name", "nameI": "name_i", "playerSlug": "player_slug",
    "jerseyNum": "jersey_num", "startersBench": "starters_bench",
}

# ---------------------------------------------------------------- manual names for misleading columns
DEF_CAT = {"Overall": "fg", "3 Pointers": "fg3", "2 Pointers": "fg2", "Less Than 6Ft": "lt_06",
           "Less Than 10Ft": "lt_10", "Greater Than 15Ft": "gt_15"}


def manual_name(endpoint, variant, raw):
    """Columns whose usual name means something else in this endpoint. Returns (name, note) or None."""
    if endpoint in ("LeagueDashPtDefend", "LeagueDashPtTeamDefend") and raw not in KEYS and raw not in LABELS:
        cat = DEF_CAT[variant]
        if raw in ("GP", "G"):
            return raw.lower(), ""
        if raw in ("PLUSMINUS", "PCT_PLUSMINUS"):
            return f"dfd_{cat}_pct_diff", "defended FG% minus the shooters' normal FG%"
        if raw == "FREQ":
            return f"dfd_{cat}_freq", ""
        if raw == "NORMAL_FG_PCT":
            return "dfd_ns_fg_pct", ""
        return "dfd_" + raw.lower().removeprefix("d_"), "shots by opponents this player/team defended"
    if raw == "TM_TOV_PCT" and endpoint.startswith(("LeagueDashPlayer", "PlayerDashboard")):
        return "tov_ratio", "player-level TM_TOV_PCT equals box-score turnoverRatio (checked live 2026-12-05)"
    if endpoint == "LeagueDashPtStats" and raw == "POINTS":
        return "pts", ""
    if endpoint == "LeagueDashPtStats" and raw == "DIST_FEET":
        return "dist_feet", "same as dist_miles in other units"
    return None


# ---------------------------------------------------------------- roles
KEYS = {"GAME_ID", "gameId", "PLAYER_ID", "personId", "TEAM_ID", "teamId", "GAME_DATE",
        "CLOSE_DEF_PERSON_ID", "PLAYER_LAST_TEAM_ID"}  # the last two are PtDefend's player and team keys
POSITION = {"position", "PLAYER_POSITION"}
SHOT_EVENT = {"EVENT_TYPE", "ACTION_TYPE", "SHOT_TYPE", "SHOT_ZONE_BASIC", "SHOT_ZONE_AREA", "SHOT_ZONE_RANGE",
              "SHOT_DISTANCE", "LOC_X", "LOC_Y", "SHOT_ATTEMPTED_FLAG", "SHOT_MADE_FLAG", "PERIOD",
              "MINUTES_REMAINING", "SECONDS_REMAINING", "GAME_EVENT_ID", "HTM", "VTM", "GRID_TYPE"}
SHOT_EVENT_FOR_ZONES = {"SHOT_ZONE_BASIC", "SHOT_ATTEMPTED_FLAG", "SHOT_MADE_FLAG", "SHOT_TYPE"}
LABELS_NEEDED_LATER = {  # labels the plan's later phases need; the user decides
    "MATCHUP": "Phase 2 derives home/away from MATCHUP",
    "WL": "game result; needed for targets and Elo",
    "SEASON_ID": "season label for the games table",
    "comment": "Phase 2 needs the DNP reason",
    "homeTeamId": "home/away cross-check for the box scores",
    "awayTeamId": "home/away cross-check for the box scores",
}
ID_RE = re.compile(r"^(?:.*_ID|.*_NAME|.*_ABBREVIATION|.*_CITY|.*_SLUG|.*_NICKNAME|NICKNAME|GROUP_SET|GROUP_VALUE|"
                   r"GROUP_NAME|SEASON_YEAR|SEASON_ID|.*_DATE|GAME_TIME|DESCRIPTION|TITLE_DESCRIPTION|SORT_ORDER|"
                   r"PLAYER_LAST_TEAM_.*|VIDEO_AVAILABLE|CFID|CFPARAMS|MATCHUP|WL|AGE|TEAM_COUNT|"
                   r"GAME_RESULT|TEAM_GAME_LOCATION|TEAM_DAYS_REST_RANGE|SEASON_SEGMENT|SEASON_MONTH_NAME|"
                   r"PLAYER_NAME_LAST_FIRST|GAME_NUMBER|DEFENSE_CATEGORY|OVERALL|PASS_TYPE|PASS_TO|PASS_FROM|"
                   r".*_RANGE|HOME_WL|VISITOR_WL)$")
LABELS = {  # camelCase labels in the V3 box scores
    "teamCity", "teamName", "teamTricode", "teamSlug", "firstName", "familyName", "nameI", "playerSlug",
    "jerseyNum", "comment", "homeTeamId", "awayTeamId", "startersBench"}


def role_of(raw):
    if raw in KEYS:
        return "key"
    if "::" in raw:
        return "zone_stat"
    if raw.endswith("_RANK"):
        return "rank"
    if raw in SHOT_EVENT:
        return "shot_event"
    if raw in POSITION or raw in LABELS or ID_RE.match(raw):
        return "label"
    return "stat"


def entity_of(endpoint, variant, dataset):
    if endpoint == "LeagueDashPtStats":
        return variant.split(" / ")[0].lower()
    if endpoint == "LeagueGameLog":
        return {"T": "team", "P": "player"}[variant]
    if dataset == "TeamStarterBenchStats":
        return "team_starters_bench"
    if endpoint.startswith("ShotChart"):
        return {"ShotChartLeagueWide": "league", "ShotChartLineupDetail": "lineup"}.get(endpoint, "shot")
    if endpoint == "PlayerNextNGames":
        return "schedule"
    if "Player" in dataset or endpoint.startswith(("LeagueDashPlayer", "Player")) or endpoint == "LeagueDashPtDefend":
        return "player"
    return "team"


# ---------------------------------------------------------------- drop rules (plan step 0.2)
DROP_EXACT = {"pace_per40": "overlapping version (PACE_PER40)", "nba_fantasy_pts": "fantasy points",
              "wnba_fantasy_pts": "fantasy points", "fp_high_score": "fantasy points",
              "fantasy_pts": "fantasy points"}


def drop_rule(raw, canon, role):
    if role == "rank":
        return "_RANK column"
    if role == "zone_stat" and raw.split("::")[0] in FIVE_EIGHT_FT_ZONES:
        return "5ft/8ft zone system"
    if canon.startswith("e_") or canon.startswith("sp_work_"):
        return "overlapping version (E_* / sp_work_*)"
    if canon in ("fgm_pg", "fga_pg"):
        return "per-game copy of FGM/FGA (the box scores have per-game values)"
    if canon == "dist_feet":
        return "same as dist_miles in feet"
    if canon in DROP_EXACT:
        return DROP_EXACT[canon]
    return None


FIVE_EIGHT_FT_ZONES = {"Less Than 5 ft.", "5-9 ft.", "10-14 ft.", "15-19 ft.", "20-24 ft.", "25-29 ft.",
                       "30-34 ft.", "35-39 ft.", "40+ ft.", "Less Than 8 ft.", "8-16 ft.", "16-24 ft.", "24+ ft."}

# Observed in live data on 2026-12-05 (game 0022500003), not assumed.
OBSERVED_DROP = {
    ("BoxScorePlayerTrackV3", "TeamStats", "speed"): "always null at team level (observed)",
    ("BoxScoreAdvancedV3", "TeamStats", "turnoverRatio"): "team level equals tm_tov_pct x 100 (observed); "
                                                          "kept from BoxScoreFourFactorsV3",
    ("BoxScoreAdvancedV3", "TeamStats", "usagePercentage"): "1.0 for both teams (observed)",
}
OBSERVED_DROP_DATASET = {
    ("BoxScoreUsageV3", "TeamStats"): "every value is 1.0 at team level (observed)",
}

# Columns I'm not sure about -> keep="?" with the question in `note`.
UNSURE = {
    ("LeagueDashPtStats", "EFF_FG_PCT"): "Likely effective FG% (would duplicate efg_pct) but not confirmed",
    ("LeagueDashPtDefend", "G"): "G next to GP: meaning unclear (games defended?)",
    ("LeagueDashPtTeamDefend", "G"): "G next to GP: meaning unclear",
    ("BoxScoreFourFactorsV3", "PlayerStats"): "Player-level four factors (incl. opp_*) look like team-while-on-"
                                              "court values; differ from player tov_ratio. Keep for player model?",
    ("LeagueDashPlayerStats", "W"): "derivable from game results; recommend n",
    ("LeagueDashPlayerStats", "L"): "derivable from game results; recommend n",
    ("LeagueDashPlayerStats", "W_PCT"): "derivable from game results; recommend n",
    ("LeagueDashTeamStats", "W"): "derivable from game results; recommend n",
    ("LeagueDashTeamStats", "L"): "derivable from game results; recommend n",
    ("LeagueDashTeamStats", "W_PCT"): "derivable from game results; recommend n",
    ("LeagueDashPlayerStats", "DD2"): "double-doubles: derivable per game from box scores; recommend n",
    ("LeagueDashPlayerStats", "TD3"): "triple-doubles: derivable per game from box scores; recommend n",
    ("LeagueDashPlayerStats", "DEF_WS"): "defensive win shares: no per-game equivalent; recommend y",
    ("LeagueDashPlayerStats", "DEF_WS_RAW"): "unscaled DEF_WS: recommend n if DEF_WS is kept",
    ("LeagueDashTeamStats", "Opponent"): "same numbers as the opponent's row in team_games, per game; recommend n",
    ("LeagueDashTeamPtShot", "default"): "unfiltered = all shots, so it repeats box-score FGA/FG3A; its value is in "
                                         "range filters (dribbles, touch time, defender distance, shot clock), "
                                         "which are extra variants. Recommend n unless we add those",
}
# User decisions on the "?" items, 2026-12-05 (all recommendations accepted).
DECIDED = "user decision 2026-12-05"
DECISIONS = {  # same keys as UNSURE -> keep
    ("LeagueDashPlayerStats", "W"): "n", ("LeagueDashPlayerStats", "L"): "n",
    ("LeagueDashPlayerStats", "W_PCT"): "n", ("LeagueDashTeamStats", "W"): "n",
    ("LeagueDashTeamStats", "L"): "n", ("LeagueDashTeamStats", "W_PCT"): "n",
    ("LeagueDashPlayerStats", "DD2"): "n", ("LeagueDashPlayerStats", "TD3"): "n",
    ("LeagueDashPlayerStats", "DEF_WS"): "y", ("LeagueDashPlayerStats", "DEF_WS_RAW"): "n",
    ("LeagueDashPtDefend", "G"): "n", ("LeagueDashPtTeamDefend", "G"): "n",
    ("LeagueDashPtStats", "EFF_FG_PCT"): "n",
    ("LeagueDashTeamStats", "Opponent"): "n", ("LeagueDashTeamPtShot", "default"): "n",
    ("BoxScoreFourFactorsV3", "PlayerStats"): "n",
}
LABELS_DECISION = "y"  # MATCHUP, WL, SEASON_ID, comment, homeTeamId, awayTeamId: keep as labels
MODEL_BOTH_TEAM_STATS = {"pace", "poss", "off_rating", "def_rating", "net_rating"}  # team context for players
MANUAL_CANON = {}  # (endpoint, raw) -> canonical name


def main():
    entries = json.load(open(COLUMNS_JSON))
    rows = []
    for e in entries:
        for ds, d in e["datasets"].items():
            for raw in dict.fromkeys(d["headers"] or []):
                endpoint, variant = e["endpoint"], e["variant"]
                role = role_of(raw)
                m = manual_name(endpoint, variant, raw)
                if (endpoint, raw) in MANUAL_CANON:
                    m = (MANUAL_CANON[(endpoint, raw)], "per-game value of a box-score stat")
                if m:
                    canon, naming, note = m[0], "manual", m[1]
                elif raw in ALIASES:
                    canon, naming, note = ALIASES[raw], "alias", ""
                elif "::" in raw:
                    z, s = raw.split("::")
                    canon, naming, note = re.sub(r"[^a-z0-9]+", "_", z.lower()).strip("_") + "__" + s.lower(), "auto", ""
                elif re.fullmatch(r"[A-Z0-9_]+", raw) or raw.startswith("sp_work_"):
                    canon, naming, note = raw.lower(), "auto", ""
                else:
                    canon, naming, note = raw, "UNMAPPED", "camelCase name with no alias"
                rows.append(dict(endpoint=endpoint, variant=variant, dataset=ds, raw_column=raw,
                                 entity=entity_of(endpoint, variant, ds), role=role, canonical_name=canon,
                                 naming=naming, endpoint_group=GROUP[endpoint], group=GROUP[endpoint],
                                 keep="", model="", reason="", note=note, source=e["source"]))

    # 1. drop rules and endpoint-level exclusions
    for r in rows:
        g, raw, canon, role = r["endpoint_group"], r["raw_column"], r["canonical_name"], r["role"]
        rule = drop_rule(raw, canon, role)
        obs = OBSERVED_DROP.get((r["endpoint"], r["dataset"], raw)) or \
            OBSERVED_DROP_DATASET.get((r["endpoint"], r["dataset"]))
        if g == "dead":
            r.update(keep="n", reason="endpoint returns empty responses")
        elif g == "4":
            r.update(keep="n", reason="group 4: not collected in this task")
        elif g == "unassigned":
            r.update(keep="?", note="endpoint not in the plan's section 4 table: which group?")
        elif rule:
            r.update(keep="n", group="drop", reason=rule)
        elif role == "key":
            r.update(keep="y")
        elif raw in POSITION:
            r.update(keep="y", note="position (categorical)")
        elif raw in LABELS_NEEDED_LATER and role == "label":
            r.update(keep="?", note=f"label outside the drop-rule exceptions, but {LABELS_NEEDED_LATER[raw]}")
        elif role == "label":
            r.update(keep="n", group="drop", reason="identifier/label (not a join key)")
        elif role == "shot_event":
            if raw in SHOT_EVENT_FOR_ZONES:
                r.update(keep="y", note="used to build By Zone shot stats")
            elif raw in ("SHOT_ZONE_AREA", "SHOT_ZONE_RANGE"):
                r.update(keep="n", group="drop", reason="other zone system (By Zone only)")
            else:
                r.update(keep="n", reason="stored in the raw shots table, not used for features")
        elif r["dataset"] == "LeagueAverages":
            r.update(keep="n", reason="season-level league averages (leak future games)")
        elif obs:
            r.update(keep="n", group="drop", reason=obs)
        elif r["naming"] == "UNMAPPED":
            r.update(keep="?")
        else:
            r.update(keep="y")
        u = UNSURE.get((r["endpoint"], raw)) or UNSURE.get((r["endpoint"], r["dataset"])) \
            or UNSURE.get((r["endpoint"], r["variant"]))
        if u and r["keep"] == "y" and r["role"] == "stat":
            r.update(keep="?", note=u)
        if r["endpoint_group"] == "3" and r["canonical_name"] in ("w", "l", "w_pct") and r["keep"] == "y":
            r.update(keep="n", reason=f"derivable from game results [{DECIDED}]")
        if r["keep"] == "?":
            d = DECISIONS.get((r["endpoint"], raw)) or DECISIONS.get((r["endpoint"], r["dataset"])) \
                or DECISIONS.get((r["endpoint"], r["variant"]))
            if d is None and raw in LABELS_NEEDED_LATER:
                d = LABELS_DECISION
            if d is not None:
                r.update(keep=d, note=f"{r['note']} [{DECIDED}]")
                if d == "n":
                    r["reason"] = DECIDED

    # 2. snapshot denominators: GP and MIN turn season totals into per-game/per-minute rates
    for r in rows:
        if r["endpoint_group"] == "3" and r["raw_column"] in ("GP", "MIN") and r["keep"] == "y":
            r["note"] = "denominator for snapshot totals (exempt from deduplication)"

    # 3. deduplicate: one source per (canonical_name, entity); group 1 over group 3; priority order inside
    def prio(r):
        v = r["variant"].split(" / ")[-1]
        return (SOURCE_PRIORITY.index(r["endpoint"]),
                VARIANT_PRIORITY.index(v) if v in VARIANT_PRIORITY else 99, r["dataset"])
    by = defaultdict(list)
    for r in rows:
        if r["keep"] in ("y", "?") and r["role"] not in ("key",) and "denominator" not in r["note"] \
                and r["raw_column"] not in POSITION and r["role"] != "shot_event":
            by[(r["canonical_name"], r["entity"])].append(r)
    for (canon, ent), rs in by.items():
        rs.sort(key=prio)
        best = rs[0]
        for r in rs[1:]:
            r.update(keep="n", reason=f"duplicate of {best['endpoint']}/{best['variant']}/{best['raw_column']}"
                                      + (" (group 1 preferred)" if best["endpoint_group"] == "1"
                                         and r["endpoint_group"] == "3" else ""))

    # 3b. a snapshot variant whose only kept columns are GP/MIN adds nothing: don't snapshot it
    variants = defaultdict(list)
    for r in rows:
        if r["endpoint_group"] == "3":
            variants[(r["endpoint"], r["variant"])].append(r)
    for (ep, var), rs in variants.items():
        useful = [r for r in rs if r["keep"] in ("y", "?") and r["role"] == "stat"
                  and r["raw_column"] not in ("GP", "MIN", "G")]
        if not useful:
            for r in rs:
                if r["keep"] in ("y", "?"):
                    r.update(keep="n", reason="variant adds no stats beyond group 1 (not snapshotted)")

    # 4. model
    for r in rows:
        if r["keep"] == "n":
            continue
        r["model"] = {"player": "player", "team": "game", "team_starters_bench": "game",
                      "shot": "both"}.get(r["entity"], "")
        if r["role"] == "key" or r["role"] == "label":
            r["model"] = "both"
        if r["entity"] == "team" and r["role"] == "stat" and (
                r["canonical_name"] in MODEL_BOTH_TEAM_STATS or r["endpoint"] == "LeagueDashPtTeamDefend"):
            r["model"] = "both"

    fields = ["endpoint", "variant", "dataset", "raw_column", "entity", "role", "canonical_name", "naming",
              "endpoint_group", "group", "keep", "model", "reason", "note", "source"]
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    with open(ALIASES_CSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["raw_column", "canonical_name"])
        w.writerows(sorted(ALIASES.items()))
    print(f"wrote {OUT_CSV} ({len(rows)} rows) and {ALIASES_CSV} ({len(ALIASES)} aliases)")


if __name__ == "__main__":
    main()
