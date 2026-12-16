"""
Decision Tree (ID3) - Click Video
Rules R1-R10 sama persis dengan slide Click_Video_Decision_Tree.
"""

OPTIONS = {
    "thumbnail": ["Very eye-catching", "Average", "Boring"],
    "title_style": ["Clickbait", "Informative", "Funny"],
    "channel": ["Subscribed", "Watched before", "Unknown"],
    "duration": ["Less than 5 min", "5 - 15 min", "15 - 30 min", "More than 30 min"],
}
LABELS = {"thumbnail": "Thumbnail", "title_style": "Title Style",
          "channel": "Channel", "duration": "Duration"}

VEC = ("thumbnail", "Very eye-catching")
AVG = ("thumbnail", "Average")
LONG = ("duration", "More than 30 min")
INFO = ("title_style", "Informative")
FUNNY = ("title_style", "Funny")
CLICK = ("title_style", "Clickbait")
WATCHED = ("channel", "Watched before")

# (id, syarat sesuai urutan cabang pohon, hasil)
RULES = [
    ("R1", [VEC, ("duration", "Less than 5 min")], "Yes"),
    ("R2", [VEC, ("duration", "5 - 15 min")], "Yes"),
    ("R3", [VEC, ("duration", "15 - 30 min")], "Yes"),
    ("R4", [VEC, LONG, CLICK], "Yes"),
    ("R5", [VEC, LONG, INFO, ("channel", "Subscribed")], "No"),
    ("R6", [VEC, LONG, INFO, WATCHED], "Yes"),
    ("R7", [VEC, LONG, FUNNY, WATCHED], "Tie"),
    ("R8", [AVG, INFO], "Yes"),
    ("R9", [AVG, CLICK], "No"),
    ("R10", [("thumbnail", "Boring")], "No"),
]

# Kombinasi yang tidak ada di data training (tidak punya daun di pohon):
# pakai mayoritas jawaban di node induknya.
DEFAULTS = [
    ([VEC, LONG, INFO], "Yes"),
    ([VEC, LONG, FUNNY], "Yes"),
    ([AVG], "Yes"),
]


def rule_text(conditions, result):
    body = " AND ".join(f"{LABELS[k]} = {v}" for k, v in conditions)
    return f"IF {body} THEN Click Video = {result}"


def _match(conditions, data):
    return all(data[k] == v for k, v in conditions)


def all_rules():
    return [{"id": i, "text": rule_text(c, r)} for i, c, r in RULES]


def predict(data):
    for rule_id, conditions, result in RULES:
        if _match(conditions, data):
            return _result(rule_id, conditions, result, "Equal training votes: 1 Yes and 1 No. No tie-break rule was supplied." if result == "Tie" else None)
    for conditions, result in DEFAULTS:
        if _match(conditions, data):
            note = ("This combination is not covered by R1–R10. "
                    "The application uses a fallback prediction.")
            return _result("Default", conditions, result, note)
    raise ValueError("Unrecognized input combination.")


def _result(rule_id, conditions, result, note):
    return {
        "prediction": result,
        "rule_id": rule_id,
        "rule": rule_text(conditions, result),
        "path": [{"attr": LABELS[k], "value": v} for k, v in conditions],
        "note": note,
    }
