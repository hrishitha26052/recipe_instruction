"""Tiny rule-based time extractor for the RecipeDB pilot sample."""
import csv
import re
from pathlib import Path

SOURCE = Path(__file__).with_name("recipe_instruction_pilot.csv")
OUTPUT = Path(__file__).with_name("recipe_instruction_time_predictions.csv")

DURATION = re.compile(
    r"\b(\d+(?:\s*(?:to|[-–])\s*\d+)?\s*(?:seconds?|secs?|minutes?|mins?|hours?|hrs?))\b",
    re.I,
)


def parse_time(instruction):
    match = DURATION.search(instruction)
    if match:
        return re.sub(r"\s+", " ", match.group(1)).replace(" to ", "–").replace("-", "–")
    if re.search(r"\buntil\s+needed\b", instruction, re.I):
        return "until needed"
    return "Not detected"


def normalize(value):
    value = value.strip().lower().replace("–", "-").replace(" to ", "-")
    value = re.sub(r"\s+", " ", value)
    if value.startswith("not stated") or value == "not detected":
        return "not stated"
    return value


with SOURCE.open(newline="", encoding="utf-8") as source_file:
    rows = list(csv.DictReader(source_file))

correct = 0
for row in rows:
    prediction = parse_time(row["Original instruction"])
    row["Predicted time"] = prediction
    match = normalize(prediction) == normalize(row["Time"])
    row["Time exact match"] = str(match)
    correct += match

with OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"Time exact match: {correct}/{len(rows)} ({correct / len(rows):.0%})")
print(f"Predictions written to: {OUTPUT}")
