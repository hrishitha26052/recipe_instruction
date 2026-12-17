# Recipe instruction parsing: pilot report

## Sample

This practice sample contains 8 instruction steps from two public RecipeDB recipes:

- [Chinese-Style Five Spice Rub](https://cosylab.iiitd.edu.in/recipedb2/#/recipe/3001), RecipeDB ID 3001 (2 steps)
- [Egyptian Lentil Soup](https://cosylab.iiitd.edu.in/recipedb2/#/recipe/2610), RecipeDB ID 2610 (6 steps)

The reference labels in `recipe_instruction_pilot.csv` were manually written for this exercise from the recipe text. They are not lab-provided annotations.

## Baseline results

| Field | Exact matches | Score | Scoring notes |
|---|---:|---:|---|
| Action | 8 / 8 | 100% | Exact action string match |
| Ingredients | 5 / 5 | 100% | Three rows with inferred ingredients were excluded |
| Utensil/container | 8 / 8 | 100% | Alternative utensils were compared as an unordered set |
| Time | 8 / 8 | 100% | Explicit duration and “until needed” were matched |
| Temperature/condition | 8 / 8 | 100% | Qualitative conditions such as “medium heat” were retained |

## Method

Each field was parsed by a small Python rule set or keyword list. The scripts read the raw instruction text and compare predictions to the manual labels. Prediction files are saved separately from the reference file.

## Limitation

These are development-sample scores, not a valid estimate of performance on new recipes. The rules and ingredient/tool vocabularies were written using these same 8 steps, and the sample covers only 2 recipes. No model was trained. Several ingredient labels are inferred from surrounding steps, and those rows were excluded from the ingredient score.

To evaluate generalization, the next experiment needs more recipes that were not used to write the rules, a consistent annotation guide, and preferably a lab-provided annotated sample. A later model/API should be evaluated on recipes held out by recipe, not on instructions it was tuned against.
