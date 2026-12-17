"""Tiny lexicon-based ingredient extractor for the RecipeDB pilot sample.

It detects ingredient names explicitly present in each instruction. Labels that
we inferred from earlier steps are excluded from the exact-match denominator.
This is a demonstration baseline, not a trained or general-purpose model.
"""
import csv
import re
from pathlib import Path

SOURCE = Path(__file__).with_name("recipe_instruction_pilot.csv")
OUTPUT = Path(__file__).with_name("recipe_instruction_ingredient_predictions.csv")

INGREDIENTS = [
    "vegetable and lentil mixture",
    "chicken bouillon",
    "anise pods",
    "peppercorns",
    "sea salt",
    "vegetables",
    "lentils",
    "tomato",
    "carrot",
    "onion",
    "garlic",
    "water",
    "cumin",
    "pepper",
    "coriander",
    "fennel",
    "cinnamon",
    "cloves",
    "soup",
]


def parse_ingredients(instruction):
    found = []
    for name in INGREDIENTS:
        if re.search(rf"\b{re.escape(name)}\b", instruction, re.I):
            found.append(name)
    return "; ".join(found) if found else "Not detected"


def clean_labels(value):
    # Discard parenthetical context notes while preserving the labeled entities.
    value = re.sub(r"\([^)]*\)", "", value)
    return {part.strip().lower() for part in value.split(";") if part.strip()}


def normalize(value):
    return re.sub(r"\s+", " ", value.strip().lower())


with SOURCE.open(newline="", encoding="utf-8") as source_file:
    rows = list(csv.DictReader(source_file))

scored = 0
correct = 0
for row in rows:
    prediction = parse_ingredients(row["Original instruction"])
    row["Predicted ingredients"] = prediction
    gold = clean_labels(row["Ingredients"])
    predicted = clean_labels(prediction) if prediction != "Not detected" else set()
    if "implied" in row["Ingredients"].lower():
        row["Ingredient exact match"] = "Not scored (reference is inferred)"
    else:
        # Exact set comparison ignores order and explanatory parentheticals.
        row["Ingredient exact match"] = str(predicted == gold)
        scored += 1
        correct += predicted == gold

with OUTPUT.open("w", newline="", encoding="utf-8") as output_file:
    columns = list(rows[0].keys())
    writer = csv.DictWriter(output_file, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

accuracy = correct / scored if scored else 0
print(f"Ingredient exact set match: {correct}/{scored} scored rows ({accuracy:.0%})")
print(f"Inferred-reference rows excluded from score: {len(rows) - scored}")
print(f"Predictions written to: {OUTPUT}")
