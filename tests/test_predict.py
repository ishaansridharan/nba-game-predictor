"""Phase K5: upcoming-game rows, availability rules and injury-report parsing."""
import json
import os
from datetime import date

import numpy as np
import pandas as pd
import pytest
import yaml

from src.predict import injuries as inj
from src.predict.upcoming import availability, with_upcoming

CFG = yaml.safe_load(open("configs/predict.yaml"))
HAVE = os.path.exists("data/processed/game_features.parquet") and os.path.exists("data/clean/games.parquet")


# ------------------------------------------------------------------------------------------------ upcoming rows
@pytest.mark.skipif(not HAVE, reason="clean tables / features not built")
def test_upcoming_path_reproduces_the_stored_features():
    """A past game rebuilt as if it were upcoming (later rows deleted, its own row added through with_upcoming with
    its real out list) gets exactly the features of the full build."""
    from src.features.build import build, load_tables
    tables = load_tables()
    man = pd.read_csv("configs/features_manifest.csv")
    gcols = man[(man.model == "game") & (man.role == "feature")].column.tolist()
    pcols = man[(man.model == "player") & (man.role == "feature")].column.tolist()
    game = pd.read_parquet("data/processed/game_features.parquet")
    player = pd.read_parquet("data/processed/player_features.parquet")
    g = tables["games"]
    picks = g[g.season.isin(["2025-26", "2026-27"])].sample(3, random_state=11)
    for row in picks.itertuples(index=False):
        day = row.game_date
        cut = {n: d[d.game_date < day] for n, d in tables.items() if n != "players"}
        cut["players"] = tables["players"]
        up = g[g.game_id == row.game_id].assign(home_pts=np.nan, away_pts=np.nan, home_win=np.nan)
        listed = tables["player_games"][tables["player_games"].game_id == row.game_id]
        pl = listed[["game_id", "season", "game_date", "team_id", "opponent_team_id", "is_home", "player_id",
                     "first_name", "last_name", "status"]].copy()
        pl["status"] = np.where(pl.status.eq("out"), "out", "active")
        g2, p2 = build(with_upcoming(cut, up, pl), focus=[row.game_id])
        ref = game[game.game_id == row.game_id]
        np.testing.assert_allclose(g2[gcols].astype(float).to_numpy(), ref[gcols].astype(float).to_numpy(),
                                   rtol=1e-5, atol=1e-5, equal_nan=True, err_msg=row.game_id)
        refp = player[player.game_id == row.game_id].sort_values("player_id")
        p2 = p2.sort_values("player_id")
        assert p2.player_id.tolist() == refp.player_id.tolist()
        np.testing.assert_allclose(p2[pcols].astype(float).to_numpy(), refp[pcols].astype(float).to_numpy(),
                                   rtol=1e-5, atol=1e-5, equal_nan=True, err_msg=row.game_id)


def _pg(rows):
    return pd.DataFrame(rows, columns=["game_id", "season", "game_date", "team_id", "player_id", "first_name",
                                       "last_name", "status", "absence_reason"])


def test_availability_rules():
    d = [date(2026, 12, i) for i in (1, 2, 3, 4)]
    s = "2026-27"
    rows = []
    # team 1's games g1..g4; player ids: 1 regular, 2 sent to G League, 3 injured last game, 4 not listed lately,
    # 5 traded to team 2, 6 regular but on the injury report
    for gi, day in enumerate(d, 1):
        gid = f"g{gi}"
        rows += [(gid, s, day, 1, 1, "A", "a", "played", None), (gid, s, day, 1, 6, "F", "f", "played", None)]
        rows.append((gid, s, day, 1, 2, "B", "b", "played" if gi < 4 else "out", None if gi < 4 else "g_league"))
        rows.append((gid, s, day, 1, 3, "C", "c", "played" if gi < 4 else "out",
                     None if gi < 4 else "injury_illness"))
        if gi == 1:
            rows.append((gid, s, day, 1, 4, "D", "d", "played", None))
            rows.append((gid, s, day, 1, 5, "E", "e", "played", None))
    rows.append(("x9", s, d[2], 2, 5, "E", "e", "played", None))           # player 5 now plays for team 2
    rows.append(("g1", s, d[0], 1, 7, "G", "g", "played", None))           # 7: injured since g1, not listed, DTD
    pg = _pg(rows)
    up = pd.DataFrame({"game_id": ["u1"], "season": [s], "game_date": [date(2026, 12, 6)], "home_team_id": [1],
                       "away_team_id": [3]})
    report = pd.DataFrame({"player_id": [6, 3, 7], "status": ["Out", "Day To Day", "Day To Day"],
                           "game_date": [None, None, None]})
    a = availability(pg, up, report, CFG, "sportradar")
    a = a[a.team_id == 1].set_index("player_id")
    assert set(a.index) == {1, 2, 3, 4, 6, 7}                                   # 5 left for team 2
    assert a.loc[1, "status"] == "active"
    assert a.loc[2, "status"] == "out" and "g_league" in a.loc[2, "absence_reason"]
    assert a.loc[3, "status"] == "active" and a.loc[3, "uncertain"]            # injured last game, day to day now
    assert a.loc[4, "status"] == "out" and "not listed" in a.loc[4, "absence_reason"]
    assert a.loc[6, "status"] == "out" and "injury report" in a.loc[6, "absence_reason"]
    assert a.loc[7, "status"] == "active" and a.loc[7, "uncertain"]            # the report decides first


# ------------------------------------------------------------------------------------------------ injury reports
def _w(text, x0, top):
    return {"text": text, "x0": x0, "top": top}


def test_nbacom_report_parsing():
    head = [_w(h, x, 100) for h, x in zip(inj.HEADERS, (23, 119, 200, 264, 425, 585, 666))]
    page1 = [_w("Injury", 288, 45), _w("Report:", 354, 45)] + head + [
        _w("12/07/2026", 24, 128), _w("07:00(ET)", 120, 128), _w("MIA@IND", 201, 128), _w("MiamiHeat", 265, 128),
        _w("Herro,Tyler", 426, 128), _w("Out", 586, 128), _w("Injury/Illness-Ankle", 667, 128),
        _w("ReturntoCompetition", 667, 146),          # wrapped reason: centred on its row (as in the real PDF)
        _w("Smith,Bob", 426, 152), _w("Questionable", 586, 152),
        _w("Reconditioning", 667, 159),
        _w("IndianaPacers", 265, 180), _w("NOTYETSUBMITTED", 426, 180)]
    page2 = [_w("Injury", 288, 45), _w("Report:", 354, 45),
             _w("PierreJr.,Jaron", 426, 70), _w("Probable", 586, 70), _w("Rest", 667, 70)]
    df, missing = inj.parse_report_words([page1, page2])
    assert df.player_name.tolist() == ["Herro,Tyler", "Smith,Bob", "PierreJr.,Jaron"]
    assert df.status.tolist() == ["Out", "Questionable", "Probable"]
    assert df.team.tolist() == ["MiamiHeat", "MiamiHeat", "IndianaPacers"]       # carried onto page 2
    assert df.matchup.tolist() == ["MIA@IND"] * 3
    assert df.reason.tolist() == ["Injury/Illness-Ankle", "ReturntoCompetition Reconditioning", "Rest"]
    assert missing == [{"game_date": "12/07/2026", "matchup": "MIA@IND", "team": "IndianaPacers"}]
    roster = pd.DataFrame({"player_id": [1, 2, 3], "team_id": [10, 10, 11], "first_name": ["Tyler", "Bob", "Jaron"],
                           "last_name": ["Herro", "Smith", "Pierre Jr."]})
    ids = inj.match_players(df.assign(team_id=[10, 10, 11]), roster)
    assert ids.tolist() == [1, 2, 3]


def test_team_names_match():
    ids = inj.team_ids()
    assert inj.match_team("LAClippers", ids) == 1610612746
    assert inj.match_team("PortlandTrailBlazers", ids) == 1610612757
    assert inj.match_team("Philadelphia76ers", ids) == 1610612755


@pytest.mark.skipif(not os.path.exists("data/raw/sportradar/injuries_20261205.json"), reason="no cached response")
def test_sportradar_parsing():
    df = inj.parse_sportradar(json.load(open("data/raw/sportradar/injuries_20261205.json")), "t")
    assert len(df) > 50 and df.player_id.notna().all() and df.team_id.notna().all()
    assert set(df.status) <= {"Out", "Out For Season", "Day To Day"}
    assert not df.player_id.duplicated().any()


def test_tracking_uses_the_last_prediction_before_tip_off():
    from src.predict.track import latest_before_tip, score_games
    tip = "2026-12-08 19:30:00"                                   # US Eastern = 2026-12-09 00:30 UTC
    pred = pd.DataFrame({"game_id": ["1", "1", "1"], "game_datetime_et": pd.to_datetime([tip] * 3),
                         "made_at": ["2026-12-08T15:00:00+00:00", "2026-12-08T23:00:00+00:00",
                                     "2026-12-09T01:00:00+00:00"],       # the last one is after tip-off
                         "home_win": [0.6, 0.7, 0.99], "elo_prob_home": [0.55] * 3,
                         "margin": [3.0, 4.0, 20.0], "total": [220.0] * 3})
    kept = latest_before_tip(pred, ["game_id"], pred.game_datetime_et)
    assert kept.home_win.tolist() == [0.7]
    games = pd.DataFrame({"game_id": ["1"], "home_pts": [110], "away_pts": [100]})
    s, done = score_games(pred, games)
    assert len(done) == 1 and done.margin_actual.iat[0] == 10
    assert s[s.method == "model"].set_index("target").loc["home_win", "accuracy"] == 1.0


def test_push_is_repeated_only_while_an_input_dataset_is_stale(monkeypatch, tmp_path):
    """Kaggle can mount the previous version of a just-uploaded dataset: the notebook's input check stops it, and
    the push is repeated. Any other error is returned at once."""
    import json as _json
    from src.publish import kaggle_train as kt
    logs = iter(["AssertionError: upcoming dataset is run A, expected B", "", "ZeroDivisionError"])
    statuses = iter(["status ERROR", "status COMPLETE", "status ERROR"])
    pushes = []

    def fake_kaggle(*args, check=True):
        if args[:2] == ("kernels", "push"):
            pushes.append(args)
        if args[:2] == ("kernels", "output"):
            open(os.path.join(args[4], "run.log"), "w").write(_json.dumps([{"data": next(logs)}]))
        return type("R", (), {"stdout": "", "stderr": ""})()

    monkeypatch.setattr(kt, "kaggle", fake_kaggle)
    monkeypatch.setattr(kt, "wait", lambda ref, poll: next(statuses))
    monkeypatch.setattr(kt, "OUTPUT", str(tmp_path))
    monkeypatch.setattr(kt.time, "sleep", lambda s: None)
    assert "COMPLETE" in kt.push_and_wait("u", "folder", "u/k")
    assert len(pushes) == 2
    assert "ERROR" in kt.push_and_wait("u", "folder", "u/k")          # a real error: no second push
    assert len(pushes) == 3
