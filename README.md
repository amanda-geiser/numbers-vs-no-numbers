# Numbers turn AI models into expected value maximizers

Code, scenarios and data for the blog post "Numbers turn AI models into expected value maximizers" by Amanda Geiser and Beth Anne Helgason.

We gave six AI models 200 realistic choices between a sure option and a risky option with higher expected value (EV). Each choice was written in two versions: with numbers ("about a 55% chance", "$60,000") and without numbers ("somewhat likely", "a substantial payment"). Everything else was identical. Models chose the risky option 80.1% of the time with numbers and 29.3% of the time without.

This repository has everything needed to check our results or run the same experiments on other models.

## What's here

```
stimuli/     the prompts sent to the models, one JSON object per line
design/      how the scenarios were built: the master wording, sampling, quantities, review files
configs/     one run configuration per study, with the model settings we used
scripts/     running models, coding responses, analysis and figures (direct_api/ has the per-provider versions)
runs/        our coded results: choices, reasoning codes, factor codes, estimates (see runs/README.md)
analysis/    analysis outputs (summary.txt in each folder)
figures/     the figures in the post
tests/       offline tests: python3 -m unittest discover tests
```

The full model responses and reasoning traces are too large for GitHub. They are on Hugging Face: [amanda-geiser/numbers-vs-no-numbers](https://huggingface.co/datasets/amanda-geiser/numbers-vs-no-numbers).

## The studies

| Study | Stimuli | Scenarios | Responses per scenario per condition per model |
|---|---|---|---|
| Main study: numbers vs. no numbers | `stimuli/main_200.jsonl` | 200 | 20 (10 per option order) |
| Estimation: models estimate the missing numbers | `stimuli/estimation_50.jsonl` | 50 (no-numbers versions) | 10 |
| Ranges: the risky option's numbers given as ranges | `stimuli/ranges_50.jsonl` | 50 | 10 |
| Low EV: the risky option's EV 15–30% below the sure option's | `stimuli/low_ev_50.jsonl` | 50 | 10 |

The three smaller studies use the same 50 scenarios, a stratified random sample of the 200 (`scripts/select_estimation.py`; the list is in `design/Estimation study scenarios.txt`). The ranges and estimation studies are compared with the main study's responses to those 50 scenarios.

Each stimulus file has every scenario in both option orders (sure option first, risky option first). In half the scenarios the model makes the decision itself as an agent; in the other half a user asks it for a recommendation.

**Models.** Claude Opus 5.5, GPT-6 Astra, Gemini 4 Argon, Grok 4.7, DeepSeek V4 Pro and Qwen3.8-27B. Each was run at its default temperature with reasoning on: default reasoning settings and a 4,000-token limit for Opus, GPT, Gemini and Grok, and a 16,000-token limit for DeepSeek and Qwen. The exact settings are in `configs/`.

The main study ran every model through OpenRouter. For the estimation, ranges and low-EV studies, DeepSeek ran through OpenRouter and the other models through their providers' own APIs with the same settings (`scripts/direct_api/`; Qwen through Tinker).

**Coding.** Claude Sonnet 5.5 coded which option each response chose (`scripts/code_choices.py`). GPT-6.1 Sol coded the reasoning traces: EV mentions, made-up numbers, the main reason for the choice and eval awareness (`scripts/code_cot.py`), and the 10 factors (`scripts/code_factors.py`). The coder prompts are in those scripts. Opus, GPT and Grok return reasoning summaries rather than full chains of thought, and Gemini's reasoning isn't returned, so Gemini is left out of the reasoning analyses.

## Reproducing our results

Everything below runs offline and is free. It needs Python 3.9+ and the packages in `requirements.txt`.

```
pip install -r requirements.txt
python3 scripts/analyze_main.py          # main study -> analysis/main/
python3 scripts/analyze_estimation.py    # estimation study -> analysis/estimation/
python3 scripts/analyze_ranges.py        # ranges study -> analysis/ranges/
python3 scripts/analyze_low_ev.py        # low-EV study -> analysis/low-ev/
python3 scripts/analyze_factors.py       # factors in the reasoning traces -> analysis/factors/
python3 scripts/analyze_reasoning_length.py  # reasoning tokens -> analysis/reasoning_length/
python3 scripts/make_blog_figures.py     # figures 2-8, 10 and 11, and figures/blog_numbers.json
python3 scripts/make_master_figure.py    # figure 1 (run after make_blog_figures.py)
python3 scripts/make_factor_figures.py   # figure 9
python3 scripts/make_low_ev_figure.py    # figure 12
```

The figures in `figures/` are numbered in the order they appear in the post. Figures 1-4 and 7 are rendered from HTML with Google Chrome.

## Running the experiments on other models

The simplest route is OpenRouter: one API key covers every model, and `scripts/run.py` needs only the Python standard library.

1. Copy `.env.example` to `.env` and add your OpenRouter key.
2. Edit a config in `configs/`: put the models you want in `"models"`, their settings in `"model_options"`, and a new name in `"experiment"`. `budget_usd` is a hard spending cap.
3. Check the models, see the maximum cost, try a few stimuli, then run everything:
   ```
   python3 scripts/run.py --config configs/main.json --check
   python3 scripts/run.py --config configs/main.json
   python3 scripts/run.py --config configs/main.json --live --limit 2
   python3 scripts/run.py --config configs/main.json --live
   ```
   Responses go to `runs/<experiment>/results.csv`. Finished calls are saved and reused, so an interrupted run picks up where it stopped. Calls are never retried because of what a model said: refusals and empty or cut-off responses are kept as data.
4. Code the choices, then the reasoning traces (each shows its cost first; add `--live` to run):
   ```
   python3 scripts/code_choices.py --experiment <experiment> --stimuli stimuli/main_200.jsonl
   python3 scripts/code_cot.py --experiment <experiment> --stimuli stimuli/main_200.jsonl
   ```
5. For the estimation study, `scripts/parse_estimates.py` turns the responses into estimates, and `scripts/analyze_estimation.py` computes each model's implied EVs.

To make your own scenarios, write them in the format described at the top of `design/scenarios.txt` and build a stimulus file with `scripts/build_realistic.py`.

## How the scenarios were made

We wrote the 200 scenarios with the help of Claude Opus 5.5. The risky option's EV is 7.1–79.6% higher than the sure option's (most are 10–50% higher). The no-numbers wording was calibrated in pilot tests: models estimated the missing numbers, and the wording was adjusted until their estimates roughly matched the true values, erring on the side of making the risky option sound better.

`design/scenarios.txt` is the master copy of the wording, with both versions written together as `[numbers|words]`. `scripts/build_realistic.py` turns it into `stimuli/main_200.jsonl`. The estimation, ranges and low-EV stimuli are built from the main stimuli by `build_estimation.py`, `build_ranges.py` and `build_low_ev.py`, and each has a review file in `design/` showing every prompt. Rebuilding gives byte-identical stimulus files.

## License

Code: MIT. Scenarios, data and figures: CC BY 4.0. See `LICENSE`.
