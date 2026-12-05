"""Historical availability from the box-score `comment` field (user decision 2026-12-05).

Out:      injury, illness, not with team (NWT), suspension
Not out:  "DNP - Coach's Decision"
Anything that fits neither is "unclassified" and listed for the user; nothing is guessed.

Comment formats seen in the sample games: "DNP - Coach's Decision", "DNP - Injury/Illness",
"DND - Left Foot Stress Fracture", "DND - Sore Shoulder", "NWT - Upper Respiratory Infection",
"NWT_LEAGUE_SUSPENSION", and blank for players who played.
Seen in the Kaggle dataset as well: "Inactive - Injury/Illness", "Inactive - Not With Team", and code forms such as
"DND_COACH", "DNP_PERSONAL", "DND_HEALTH_AND_SAFETY_PROTOCOLS" (code and reason joined by "_").
"""
import re

INJURY_ILLNESS = re.compile(
    r"injur|illness|ill\b|sick|sore|sprain|strain|fractur|contusion|surgery|tear|torn|tendin|bruise|soreness|"
    r"knee|ankle|foot|feet|toe|heel|achilles|calf|hamstring|quad|groin|hip|back|spine|neck|shoulder|elbow|"
    r"wrist|hand|finger|thumb|head|concussion|eye|retina|nose|face|jaw|rib|chest|abdom|oblique|pelvi|leg|"
    r"thigh|shin|arm|infection|virus|flu|respiratory|gastro|stomach|migraine|plantar|fasciitis|"
    r"inflammation|bone|ligament|labrum|meniscus|acl|mcl|disc|lumbar|wound|laceration|blister|cramp|"
    r"hernia|nerve|poison|poision|vertigo|dizz|pneumothorax|append|strep|throat|tooth|dental|cornea|orbital|"
    r"fractu|\bheal\b",
    re.IGNORECASE)


def classify(comment) -> tuple[str, str]:
    """Return (status, reason). status: played | coach_decision | out | unclassified."""
    text = "" if comment is None else str(comment).strip()
    if not text:
        return "played", ""
    up = text.upper()
    if "SUSPENSION" in up or "SUSPENDED" in up:
        return "out", "suspension"
    code, sep, reason = text.partition("-")
    if not sep and "_" in text:  # code form, e.g. DNP_PERSONAL
        code, _, reason = text.partition("_")
        reason = reason.replace("_", " ")
    code = code.strip().upper()
    if code.startswith("NWT") or "NOT WITH TEAM" in up:
        return "out", "not_with_team"
    if "COACH" in up:
        return "coach_decision", ""
    if code in ("DNP", "DND", "INACTIVE") and INJURY_ILLNESS.search(reason):
        return "out", "injury_illness"
    return "unclassified", text
