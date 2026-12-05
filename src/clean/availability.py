"""Availability from the box-score `comment` field.

User decisions:
  2026-12-05  "DNP - Coach's Decision" is not out (the player was available).
  2026-12-05  every other absence counts as out, whatever the reason; the reason is kept as a category.

classify(comment) -> (status, reason)
  status: played | coach_decision | out
  reason (for out): injury_illness, injury_management, rest, personal, trade, g_league, suspension,
                    health_protocols, not_with_team, other
          (the table builder adds `inactive`: listed by Kaggle without a comment, absent from nba.com's box score)

Comment formats seen: "DNP - Coach's Decision", "DNP - Injury/Illness", "DND - Left Foot Stress Fracture",
"NWT - Personal Reasons", "NWT_LEAGUE_SUSPENSION", "Inactive - Injury/Illness", "Inactive - G League - Two-Way",
code forms such as "DND_COACH", "DNP_PERSONAL", "DND_HEALTH_AND_SAFETY_PROTOCOLS", and blank for players who played.
A blank comment means "played" only when the player is in the box score with minutes or stats; the table builder
decides that (2021-22 has blank comments for every non-playing player).
"""
import re

INJURY_ILLNESS = re.compile(
    r"injur|illness|ill\b|sick|sore|sprain|strain|fractur|contusion|surgery|tear|torn|tendin|bruise|soreness|"
    r"knee|ankle|foot|feet|toe|heel|achilles|calf|hamstring|quad|groin|hip|back|spine|neck|shoulder|elbow|"
    r"wrist|hand|finger|thumb|head|concussion|eye|retina|nose|face|jaw|rib|chest|abdom|oblique|pelvi|leg|"
    r"thigh|shin|arm|infection|virus|flu|respiratory|gastro|stomach|migraine|plantar|fasciitis|"
    r"inflammation|bone|ligament|labrum|meniscus|acl|mcl|disc|lumbar|wound|laceration|blister|cramp|"
    r"hernia|nerve|poison|poision|vertigo|dizz|pneumothorax|append|strep|throat|tooth|dental|cornea|orbital|"
    r"fractu|\bheal\b|allerg|\bcold\b|migran",
    re.IGNORECASE)
INJURY_MANAGEMENT = re.compile(r"recover|recondition|rehab|maintenance", re.IGNORECASE)

# checked in this order; the first match wins
RULES = [
    ("suspension", re.compile(r"suspen", re.IGNORECASE)),
    ("health_protocols", re.compile(r"health.and.safety", re.IGNORECASE)),
    ("trade", re.compile(r"trade", re.IGNORECASE)),
    ("g_league", re.compile(r"g.league|d.league|developmental|two.way", re.IGNORECASE)),
    ("injury_illness", INJURY_ILLNESS),
    ("injury_management", INJURY_MANAGEMENT),
    ("rest", re.compile(r"\brest\b", re.IGNORECASE)),
    ("personal", re.compile(r"personal|family|bereavement", re.IGNORECASE)),
]


def classify(comment) -> tuple[str, str]:
    """Return (status, reason). See the module docstring."""
    text = "" if comment is None else str(comment).strip()
    if not text or text.lower() == "nan":
        return "played", ""
    up = text.upper()
    if "COACH" in up:
        return "coach_decision", ""
    code, sep, reason = text.partition("-")
    if not sep and "_" in text:  # code form, e.g. DNP_PERSONAL
        code, _, reason = text.partition("_")
        reason = reason.replace("_", " ")
    code = code.strip().upper()
    for name, rx in RULES:
        if rx.search(reason) or (name in ("suspension", "health_protocols") and rx.search(text)):
            return "out", name
    if code.startswith("NWT") or "NOT WITH TEAM" in up:
        return "out", "not_with_team"
    return "out", "other"
