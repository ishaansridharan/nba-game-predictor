import pytest

from src.clean.availability import classify


@pytest.mark.parametrize("comment, status", [
    ("", "played"), (None, "played"), ("   ", "played"),
    ("DNP - Coach's Decision", "coach_decision"),
    ("DNP - Injury/Illness", "out"),
    ("DND - Injury/Illness", "out"),
    ("DND - Left Foot Stress Fracture", "out"),
    ("DND - Right Retinal Contusion", "out"),
    ("DND - Right Shoulder Injury", "out"),
    ("DND - Sore Shoulder", "out"),
    ("NWT - Upper Respiratory Infection", "out"),
    ("NWT - Personal Reasons", "out"),
    ("NWT_LEAGUE_SUSPENSION", "out"),
    ("Inactive - Injury/Illness", "out"),
    ("Inactive - Not With Team", "out"),
    ("DND_COACH", "coach_decision"),
    ("DND - Sports Hernia", "out"),
    ("DND - Food Poisioning", "out"),
    ("DND - Right Inferior Orbital Wall Fractu", "out"),
    ("DND-Return to Competition Reconditioning", "unclassified"),   # user decision pending
    ("DND_HEALTH_AND_SAFETY_PROTOCOLS", "unclassified"),           # user decision pending
    ("Inactive - G League - Two-Way", "unclassified"),             # user decision pending
    ("DNP_PERSONAL", "unclassified"),
    ("DND - Trade", "unclassified"),
    ("DNP - Rest", "unclassified"),          # neither rule covers rest: left for the user
    ("Something new", "unclassified"),
])
def test_classify(comment, status):
    assert classify(comment)[0] == status


def test_reasons():
    assert classify("NWT_LEAGUE_SUSPENSION") == ("out", "suspension")
    assert classify("NWT - Personal Reasons") == ("out", "not_with_team")
    assert classify("DND - Sore Shoulder") == ("out", "injury_illness")
