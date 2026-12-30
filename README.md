# Green prompting skills experiment

Data Science Master's thesis study on how green prompting changes estimated carbon emissions.

The main study covers structured extraction, data analysis, Python maintenance, document synthesis, and technical writing. Six tasks per skill, three models (GPT-6 Luna, Claude Haiku 5.5, and Gemini 3.5 Flash-Lite), two conditions, and five repetitions give **900 task runs**. The pilot uses one task per skill and one repetition for **30 runs**. [Main tasks](experiment/main_tasks.json) · [Pilot tasks](experiment/pilot_tasks.json) · [Skills](skills/)

EcoLogits estimates task emissions using the US electricity mix. Extraction and data analysis are graded against expected JSON. Gemini 4 Hydrogen grades the other answers without seeing their condition labels.

## Experimental Workflow

![Overview of the experimental workflow](docs/tfm_experiment_diagram.png)

[PDF version](docs/tfm_experiment_diagram.pdf) | [Editable diagram](docs/tfm_experiment_diagram.drawio.png)

## Run the experiment

From the project root, run `uv sync` to install the Python 3.14 environment. For live runs, set `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and `GEMINI_API_KEY` in `.env` or your shell.

```sh
uv run python -m src.main --pilot
uv run python -m src.main --main
```

Add `--dry-run` to either command to preview the schedule offline. Rerunning the same plan reuses completed responses and grades.

For a single task, save a JSON file with `model`, `prompt`, and either `skill` (instructions) or `skill_file` (a path relative to the JSON file). Run it with `uv run python -m src.main path/to/task.json`.

## Analyze results

Each study folder under `results/` contains the schedule in `manifest.json`, responses in `runs/`, and scores in `grades/`. The notebook compares matched standard and green runs and saves separate emissions and quality plots in `analysis/`.

```sh
uv run --with jupyterlab jupyter lab notebooks/experiment_results.ipynb
```
