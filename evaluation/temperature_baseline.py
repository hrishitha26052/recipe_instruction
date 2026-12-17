"""Tiny rule-based temperature/heat-condition extractor for the pilot sample."""
import csv
import re
from pathlib import Path

SOURCE = Path(__file__).with_name("recipe_instruction_pilot.csv")
OUTPUT = Path(__file__).with_name("recipe_instruction_temperature_predictions.csv")

NUMERIC_TEMP = re.compile(r"\b\d+(?:\.\d+)?\s*°\s*[CF]\b", re.I)


def parse_temperature(instruction):
    # Prefer a target temperature over a preceding cooling action.
    match = NUMERIC_TEMP.search(instruction)
    if match:
        return re.sub(r"\s+", "", match.group(0)).replace("°", "°").upper()
    if re.search(r"\blukewarm\b", instruction, re.I):
        return "lukewarm (qualitative)"
    if re.search(r"\bmedium\s+heat\b", instruction, re.I):
        return "medium heat (qualitative)"
    if re.search(r"\bcool\s+dark\s+place\b", instruction, re.I):
        return "cool (qualitative)"
    return "Not detected"


def normalize(value):
    value = re.sub(r"\([^)]*\)", "", value.strip().lower())
    value = re.sub(r"\s+", " ", value)
    if value.startswith("not stated") or value == "not detected":
        return "not stated"
    return value


with SOURCE.open(newline="", encoding="utf-8") as source_file:
    rows = list(csv.DictReader(source_file))

correct = 0
for row in rows:
    prediction = parse_temperature(row["Original instruction"])
    row["Predicted temperature/condition"] = prediction
    match = normalize(prediction) == normalize(row["Temperature/condition"])
    row["Temperature exact match"] = str(match)
    correct += match

with OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"Temperature/condition exact match: {correct}/{len(rows)} ({correct / len(rows):.0%})")
print(f"Predictions written to: {OUTPUT}")
