# Recipe Instruction Parser

A small project exploring how recipe instructions can be converted into structured fields: action, ingredients, utensils, time, and temperature or condition. It includes a Node.js API and browser demo, plus a separate Python baseline evaluation with manually prepared labels.

## Live demo

Open the [Recipe Instruction Parser](https://hrishitha26052.github.io/recipe-instruction-parser-api/). You can try the parser and sample instructions from three recipes in your browser. The hosted page uses the shared parser module client-side; the Node.js API can be run locally using the instructions below.

## Run the Node API locally

Requires Node.js 18 or newer. No API key or external service is needed.

```sh
npm start
```

The Node API listens on port 3002 locally. Use the API routes below.

## API

- `GET /health` checks that the server is running.
- `POST /parse` accepts one instruction and returns extracted fields.

Example request:

```sh
curl -X POST http://127.0.0.1:3002/parse \
  -H 'Content-Type: application/json' \
  -d '{"instruction":"Preheat oven to 350 degrees f."}'
```

Example response:

```json
{
  "instruction": "Preheat oven to 350 degrees f.",
  "action": ["preheat"],
  "ingredients": [],
  "utensils": ["oven"],
  "time": null,
  "temperature": {"value": 350, "unit": "°F", "qualitative": null}
}
```

The current API is a rule-based prototype with a limited vocabulary. It does not resolve references across steps, normalize ingredient quantities, or use RecipeDB annotations for training. The output schema should be checked against the lab's schema before further development.

## Evaluation

The `evaluation/` directory contains the sample instructions, manually prepared reference labels, frozen predictions, Python baseline rules, and reports. The initial development sample contains eight steps from [Chinese-Style Five Spice Rub](https://cosylab.iiitd.edu.in/recipedb2/#/recipe/3001) and [Egyptian Lentil Soup](https://cosylab.iiitd.edu.in/recipedb2/#/recipe/2610). A separate 16-step sample from [Moroccan Potato Casserole](https://cosylab.iiitd.edu.in/recipedb2/#/recipe/2774) was used as a held-out diagnostic.

The scores shown in the browser page are for the frozen Python baseline, not the interactive Node API. Labels were manually prepared for this exercise, not provided by CoSyLab. These small samples are not a formal benchmark or a reliable estimate of generalization.

To regenerate the held-out baseline predictions and report from the files in `evaluation/`:

```sh
cd evaluation
python3 run_heldout_baselines.py
python3 evaluate_heldout.py
```

## Project layout

- `index.html` — browser demo with recipe examples and baseline results.
- `server.mjs` — Node.js HTTP server and API routes.
- `parser.mjs` — rule-based instruction parser.
- `evaluation/` — sample data, labels, predictions, baseline scripts, and reports.
- `.github/workflows/pages.yml` — publishes the browser demo to GitHub Pages after pushes to `main`.
