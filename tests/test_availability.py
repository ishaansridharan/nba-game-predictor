import pytest

from src.clean.availability import classify


@pytest.mark.parametrize("comment, expected", [
    ("", ("played", "")), (None, ("played", "")), ("   ", ("played", "")),
    ("DNP - Coach's Decision", ("coach_decision", "")),
    ("DND_COACH", ("coach_decision", "")),
    ("DNP - Injury/Illness", ("out", "injury_illness")),
    ("DND - Injury/Illness", ("out", "injury_illness")),
    ("Inactive - Injury/Illness", ("out", "injury_illness")),
    ("DND - Left Foot Stress Fracture", ("out", "injury_illness")),
    ("DND - Right Retinal Contusion", ("out", "injury_illness")),
    ("DND - Sore Shoulder", ("out", "injury_illness")),
    ("DND - Sports Hernia", ("out", "injury_illness")),
    ("DND - Food Poisioning", ("out", "injury_illness")),
    ("DND - Right Inferior Orbital Wall Fractu", ("out", "injury_illness")),
    ("DND - Left Great Toe Soreness/Rest", ("out", "injury_illness")),   # injury wins over rest
    ("DND - Cold", ("out", "injury_illness")),
    ("NWT - Upper Respiratory Infection", ("out", "injury_illness")),
    ("DND - Concussion Protocol", ("out", "injury_illness")),
    ("DND-Return to Competition Reconditioning", ("out", "injury_management")),
    ("DND - Planned Recovery Day", ("out", "injury_management")),
    ("DND - Rest", ("out", "rest")),
    ("NWT - Rest", ("out", "rest")),
    ("DNP - Personal", ("out", "personal")),
    ("NWT - Personal Reasons", ("out", "personal")),
    ("DNP_PERSONAL", ("out", "personal")),
    ("DND - Trade Pending", ("out", "trade")),
    ("DNP_TRADE", ("out", "trade")),
    ("Inactive - G League - Two-Way", ("out", "g_league")),
    ("NWT - D-League assignment", ("out", "g_league")),
    ("NWT_LEAGUE_SUSPENSION", ("out", "suspension")),
    ("DNP - League Suspension", ("out", "suspension")),
    ("DND_HEALTH_AND_SAFETY_PROTOCOLS", ("out", "health_protocols")),
    ("NWT - Health and Safety Protocols", ("out", "health_protocols")),
    ("Inactive - Not With Team", ("out", "not_with_team")),
    ("NWT", ("out", "not_with_team")),
    ("DND -", ("out", "other")),
    ("Something new", ("out", "other")),
])
def test_classify(comment, expected):
    assert classify(comment) == expected
