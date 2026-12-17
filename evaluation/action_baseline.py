"""Tiny rule-based action extractor for the RecipeDB sample.
This is a transparent baseline for a handful of examples"""
import csv
import re
from pathlib import Path

SOURCE = Path(__file__).with_name("recipe_instruction_pilot.csv")
OUTPUT = Path(__file__).with_name("recipe_instruction_action_predictions.csv")

ACTION_PATTERNS = [
    ("remove from heat", re.compile(r"\bremove\s+from\s+heat\b", re.I)),
    ("grind", re.compile(r"\bgrind\b", re.I)),
    ("store", re.compile(r"\bstore\b", re.I)),
    ("place", re.compile(r"(?:^|[.!?]\s*|\band\s+)place\b", re.I)),
    ("cook", re.compile(r"\bcook\b", re.I)),
    ("cool", re.compile(r"(?:^|[.!?]\s*|\band\s+)cool\b", re.I)),
    ("blend", re.compile(r"\bblend\b", re.I)),
    ("stir", re.compile(r"\bstir\b", re.I)),
    ("heat", re.compile(r"(?:^|[.!?]\s*)heat\b", re.I)),
]


def parse_actions(instruction):
    found = []
    for action, pattern in ACTION_PATTERNS:
        if pattern.search(instruction):
            found.append(action)
    return "; ".join(found) if found else "Not detected"


def normalize(value):
    return re.sub(r"\s+", " ", value.strip().lower())


with SOURCE.open(newline="", encoding="utf-8") as source_file:
    rows = list(csv.DictReader(source_file))

correct = 0
for row in rows:
    prediction = parse_actions(row["Original instruction"])
    row["Predicted action"] = prediction
    row["Action exact match"] = str(normalize(prediction) == normalize(row["Action"]))
    correct += row["Action exact match"] == "True"

with OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    columns = list(rows[0].keys())
    writer = csv.DictWriter(output_file, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

print(f"Action exact match: {correct}/{len(rows)} ({correct / len(rows):.0%})")
print(f"Predictions written to: {OUTPUT}")
