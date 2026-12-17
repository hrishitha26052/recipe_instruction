"""Tiny lexicon-based utensil/container extractor for the pilot sample."""
import csv
import re
from pathlib import Path

SOURCE = Path(__file__).with_name("recipe_instruction_pilot.csv")
OUTPUT = Path(__file__).with_name("recipe_instruction_utensil_predictions.csv")

UTENSILS = ["mortar and pestle", "immersion blender", "spice mill", "sealed container", "stockpot"]


def parse_utensils(instruction):
    found = [name for name in UTENSILS if re.search(rf"\b{re.escape(name)}\b", instruction, re.I)]
    return "; ".join(found) if found else "Not detected"


def normalize(value):
    value = re.sub(r"\([^)]*\)", "", value.strip().lower())
    value = re.sub(r"\s+", " ", value)
    if value.startswith("not stated") or value == "not detected":
        return "not stated"
    # Compare alternatives as an unordered set: "A OR B" means either tool is valid.
    return "; ".join(sorted(part.strip() for part in re.split(r"\s+or\s+|\s*;\s*", value) if part.strip()))


with SOURCE.open(newline="", encoding="utf-8") as source_file:
    rows = list(csv.DictReader(source_file))

correct = 0
for row in rows:
    prediction = parse_utensils(row["Original instruction"])
    row["Predicted utensil/container"] = prediction
    match = normalize(prediction) == normalize(row["Utensil/container"])
    row["Utensil exact match"] = str(match)
    correct += match

with OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"Utensil/container exact match: {correct}/{len(rows)} ({correct / len(rows):.0%})")
print(f"Predictions written to: {OUTPUT}")
