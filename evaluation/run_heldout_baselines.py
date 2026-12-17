"""Apply the frozen pilot rules to an unlabelled, held-out recipe."""
import csv
import runpy
from pathlib import Path

ROOT = Path(__file__).parent
SOURCE = ROOT / "heldout_recipe_2774.csv"
OUTPUT = ROOT / "heldout_recipe_2774_predictions.csv"

# The baseline modules define the parser functions used on the original sample.
parsers = {
    "action": runpy.run_path(str(ROOT / "action_baseline.py"))["parse_actions"],
    "ingredients": runpy.run_path(str(ROOT / "ingredient_baseline.py"))["parse_ingredients"],
    "utensil": runpy.run_path(str(ROOT / "utensil_baseline.py"))["parse_utensils"],
    "time": runpy.run_path(str(ROOT / "time_baseline.py"))["parse_time"],
    "temperature": runpy.run_path(str(ROOT / "temperature_baseline.py"))["parse_temperature"],
}

with SOURCE.open(newline="", encoding="utf-8") as source_file:
    rows = list(csv.DictReader(source_file))

for row in rows:
    text = row["Original instruction"]
    row["Predicted action"] = parsers["action"](text)
    row["Predicted ingredients"] = parsers["ingredients"](text)
    row["Predicted utensil/container"] = parsers["utensil"](text)
    row["Predicted time"] = parsers["time"](text)
    row["Predicted temperature/condition"] = parsers["temperature"](text)

with OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    writer = csv.DictWriter(output_file, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated held-out predictions for {len(rows)} instructions: {OUTPUT}")
