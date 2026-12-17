# Held-out parsing check: Moroccan Potato Casserole

The 16 instructions from RecipeDB 2774 were kept separate from the first two recipes. The original rule sets were run unchanged before the reference labels were compared.

For this sentence-level comparison, only information explicitly present in each instruction is counted. Context carried from earlier steps is recorded in Notes and not scored as if it appeared in the current sentence.

| Field | Exact row matches | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| action | 1/16 | 6.2% | 50.0% | 6.2% | 11.1% |
| ingredients | 7/16 | 43.8% | 100.0% | 15.0% | 26.1% |
| utensil/container | 10/16 | 62.5% | — | 0.0% | — |
| time | 16/16 | 100.0% | 100.0% | 100.0% | 100.0% |
| temperature/condition | 14/16 | 87.5% | — | 0.0% | — |

## Interpretation

This is a useful held-out diagnostic, but it is still a small, manually labeled pilot rather than a formal benchmark. The baseline recognizes few action and ingredient terms beyond those in the first sample. The high time score comes largely from correctly returning an empty value when no duration is stated. The temperature baseline missed both explicit temperature expressions in this recipe because it only recognizes a narrower format. These results show the need for a broader, schema-aligned parser and more independently labeled recipes.

Reference labels are in `heldout_recipe_2774_reference.csv`; frozen predictions are in `heldout_recipe_2774_predictions.csv`.
