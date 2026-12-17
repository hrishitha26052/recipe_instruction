"""Compare frozen baseline predictions with sentence-level manual labels."""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).parent
PREDICTIONS = ROOT / "heldout_recipe_2774_predictions.csv"
REFERENCE = ROOT / "heldout_recipe_2774_reference.csv"
REPORT = ROOT / "recipe_instruction_heldout_report.md"
FIELDS = [
    ("Action", "Predicted action", "action", "sequence"),
    ("Ingredients", "Predicted ingredients", "ingredients", "set"),
    ("Utensil/container", "Predicted utensil/container", "utensil/container", "set"),
    ("Time", "Predicted time", "time", "text"),
    ("Temperature/condition", "Predicted temperature/condition", "temperature/condition", "text"),
]


def is_empty(value):
    return value.strip().lower().startswith(("not stated", "not detected")) or not value.strip()


def clean(value):
    value = re.sub(r"\([^)]*\)", "", value.strip().lower())
    value = re.sub(r"\s+", " ", value)
    value = value.replace(" to ", "-").replace("–", "-")
    value = re.sub(r"\s*°\s*", "°", value)
    if value.startswith("not stated") or value == "not detected":
        return ""
    return value


def labels(value):
    if is_empty(value):
        return set()
    parts = [clean(part) for part in value.split(";")]
    aliases = {"tomatoes": "tomato", "potatoes": "potato", "peppers": "pepper"}
    return {aliases.get(part, part) for part in parts if part}

with PREDICTIONS.open(newline="", encoding="utf-8") as f:
    predictions = list(csv.DictReader(f))
with REFERENCE.open(newline="", encoding="utf-8") as f:
    reference = list(csv.DictReader(f))
assert len(predictions) == len(reference) == 16

results = []
for ref_row, pred_row in zip(reference, predictions):
    assert ref_row["Original instruction"] == pred_row["Original instruction"]

for gold_field, pred_field, title, mode in FIELDS:
    correct = 0
    tp = fp = fn = 0
    for ref_row, pred_row in zip(reference, predictions):
        gold = ref_row[gold_field]
        pred = pred_row[pred_field]
        if mode == "set":
            gold_set, pred_set = labels(gold), labels(pred)
            correct += gold_set == pred_set
            tp += len(gold_set & pred_set)
            fp += len(pred_set - gold_set)
            fn += len(gold_set - pred_set)
        else:
            gold_norm, pred_norm = clean(gold), clean(pred)
            correct += gold_norm == pred_norm
            if gold_norm:
                if pred_norm == gold_norm:
                    tp += 1
                else:
                    fn += 1
                    if pred_norm:
                        fp += 1
            elif pred_norm:
                fp += 1
    total = len(reference)
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = (2 * precision * recall / (precision + recall)
          if precision is not None and recall is not None and precision + recall
          else None)
    results.append((title, correct, total, precision, recall, f1))

lines = [
    "# Held-out parsing check: Moroccan Potato Casserole",
    "",
    "The 16 instructions from RecipeDB 2774 were kept separate from the first two recipes. The original rule sets were run unchanged before the reference labels were compared.",
    "",
    "For this sentence-level comparison, only information explicitly present in each instruction is counted. Context carried from earlier steps is recorded in Notes and not scored as if it appeared in the current sentence.",
    "",
    "| Field | Exact row matches | Accuracy | Precision | Recall | F1 |",
    "|---|---:|---:|---:|---:|---:|",
]
for title, correct, total, precision, recall, f1 in results:
    fmt = lambda value: f"{value:.1%}" if value is not None else "—"
    lines.append(f"| {title} | {correct}/{total} | {correct/total:.1%} | {fmt(precision)} | {fmt(recall)} | {fmt(f1)} |")
lines += [
    "",
    "## Interpretation",
    "",
    "This is a useful held-out diagnostic, but it is still a small, manually labeled pilot rather than a formal benchmark. The baseline recognizes few action and ingredient terms beyond those in the first sample. The high time score comes largely from correctly returning an empty value when no duration is stated. The temperature baseline missed both explicit temperature expressions in this recipe because it only recognizes a narrower format. These results show the need for a broader, schema-aligned parser and more independently labeled recipes.",
    "",
    "Reference labels are in `heldout_recipe_2774_reference.csv`; frozen predictions are in `heldout_recipe_2774_predictions.csv`.",
]
REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines[6:12]))
print(f"Report written to: {REPORT}")
