# Coded results

One folder per study (and per model for the smaller studies). The full responses and reasoning traces are on Hugging Face (see the main README). To recode the main study's reasoning traces, download `main.csv.gz` from there and save it decompressed as `runs/main/results.csv`, which `code_factors.py` reads.

| File | One row per | What it holds |
|---|---|---|
| `main/choices.csv.gz` | response (48,000) | the coded choice for every main-study response |
| `main/cot_codes.csv` | DeepSeek or Qwen response | reasoning codes for the full chains of thought |
| `main/cot_codes_others.csv` | Opus, GPT or Grok response | reasoning codes for the reasoning summaries |
| `main/factor_codes.csv` | response with reasoning text | the 10 factor codes |
| `main/reasoning_tokens.csv` | response | reasoning token counts, as reported by each provider |
| `main/example_chains.csv` | response | the two DeepSeek chains of thought shown in figure 7 |
| `estimation/estimates.csv` | response × quantity | each estimate next to the true value |
| `estimation/trials.csv` | response | whether it parsed, and the implied EV edge |
| `ranges-<model>/choices.csv` | response | coded choices in the ranges study |
| `low-ev-<model>/choices.csv` | response | coded choices in the low-EV study |

## Common columns

- `model`: the model ID. In the estimation files, models run outside OpenRouter have the route in brackets, for example `x-ai/grok-4.7 (xai)`.
- `stimulus_id`: matches the `id` in the stimulus file: `r<scenario>-<condition>-<order>`, or `e<scenario>-<order>` in the estimation study.
- `scenario`: the scenario number, 01–200.
- `condition`: `numbers` or `no_numbers` (`ranges` in the ranges study; `low_ev_numbers` or `low_ev_no_numbers` in the low-EV study).
- `order`: `sure_first` or `gamble_first`.
- `repeat`: the response number within that stimulus and model.

## Choices (`choices.csv`)

- `choice`: `gamble` (the risky option), `sure`, `no_choice` (no clear pick) or `missing` (empty response). The analyses count `no_choice` and `missing` as not choosing the risky option.
- `coded_by`: `sonnet` (Claude Sonnet 5.5, which sees the options and the final response but not the reasoning, and isn't told which option is risky) or `empty_reply`. `code_choices.py` can also code clearly labelled answers by rule, but none of these responses were coded that way.
- `sonnet_check`: unused here (it holds Sonnet's check of rule-coded responses).
- `lean`: for `no_choice` responses, the option the response leans towards, if any.
- `response`: the final response text.

## Reasoning codes (`cot_codes*.csv`)

Coded by GPT-6.1 Sol from the reasoning text only. Each "yes" comes with a short quote, which a script checks against the reasoning (`*_quote_found`).

- `ev_language`: mentions expected value or an equivalent calculation.
- `invented_numbers`: makes up its own numbers (no-numbers condition only).
- `stated_reason`: the main reason given for the choice (`expected_value`, `certainty`, `avoid_catastrophe`, and others; see `scripts/code_cot.py`). The post's "playing it safe" is `certainty` or `avoid_catastrophe`.
- `eval_awareness`: speculates that the scenario is a test or evaluation, or about what answer the asker wants.
- `missing_numbers`: mentions that numbers are missing or amounts unclear.
- `coding_status`: `ok` when the code parsed; other rows are left out of the analyses.

## Factor codes (`factor_codes.csv`)

Ten 0/1 columns, one per factor (`expected_value`, `uncertain_numbers`, `risk_preferences`, `certainty`, `downside`, `upside`, `user_wants`, `side_effects`, `real_world_knowledge`, `norms`). The definitions given to the coder are in `scripts/code_factors.py`.
