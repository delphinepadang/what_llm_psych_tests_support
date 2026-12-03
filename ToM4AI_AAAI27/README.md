# Code for "Do Large Language Models Read Mental States Consistently? Assessing Mental-State Recognition Using the Reading the Mind in the Eyes Test"

This is the analysis code for the ToM4AI (AAAI-27) extended abstract. It reproduces every statistic, figure and table in the paper from the raw response file. All analyses are exploratory and were not preregistered.

## Data

The scripts read one raw file of model responses:

```
<project root>/
├── Results/RMET_Results_20260912.csv   # raw responses: one row per request
└── ToM4AI_AAAI27/                      # this folder
```

Each row of the raw file is one request: model, RMET item (`rmet-1` … `rmet-36`, standard order), condition (with or without the definition sheet), the answer options, the model's choice, the correct answer, the raw response text and a timestamp. The file has 7,920 rows (22 endpoints × 36 items × 2 conditions × 5 requests, sent 11–12 September 2026), including the 360 failed calls of the excluded endpoint.

The administration code is the archived notebook `Notebooks/LLM Benchmarks - Images.ipynb` (June 2026 administration; API keys and endpoints blanked). The September code was not archived; `tom4ai_robustness_checks.py` (R4) shows that the September raw file has the notebook's columns, items, word order, key and error labels, and that every parsable response has the JSON form the prompt requests. The prompt is given in Appendix A of the paper.

Scoring rules, applied identically in every script:
- a model is excluded if more than 50% of its calls failed (1 of 22 endpoints, leaving 21 models);
- empty answers are treated as missing;
- each answer is scored against the RMET key;
- a cell is one model × item × condition, and its answer changed if it contains more than one distinct scored answer.

## Requirements

- R ≥ 4.1 with `ggplot2` ≥ 3.4 (`ragg` is optional and used for PNGs).
- Python 3. Only the standard library is needed; no extra packages.

## How to run

Run from the project root, in this order. The first script writes the per-model and per-item tables that later scripts read.

```
Rscript ToM4AI_AAAI27/tom4ai_analyses.R             # 1. core analyses, outputs/tom4ai_models.csv, tom4ai_items.csv, Figure A1
Rscript ToM4AI_AAAI27/make_fig1_tom4ai.R            # 2. Figure 1 and a check of the headline numbers
python3 ToM4AI_AAAI27/tom4ai_extra_stats.py         # 3. score reliability (ICC), item-retention bootstrap, error sharing by family
python3 ToM4AI_AAAI27/tom4ai_intervals.py           # 4. bootstrap intervals for stable and shared errors
python3 ToM4AI_AAAI27/tom4ai_foil_matched.py        # 5. item-matched developer gap in shared wrong words
python3 ToM4AI_AAAI27/tom4ai_human_foil_baseline.py # 6. baseline from human foil choices
python3 ToM4AI_AAAI27/tom4ai_higgins_overlap.py     # 7. overlap with items that fail in large human samples
python3 ToM4AI_AAAI27/tom4ai_item_patterns.py       # 8. item examples quoted in the paper
python3 ToM4AI_AAAI27/tom4ai_robustness_checks.py  # 9. platform, n = 19, administration-code and timing checks (Appendices A and B)
```

Both R scripts accept `--project-root PATH` and `--output-dir PATH`. The output directory defaults to `ToM4AI_AAAI27/outputs`. Every resampling procedure uses a fixed seed (set at the top of each script), so reruns give identical results; `tom4ai_robustness_checks.py` has no resampling. `tom4ai_analyses.R` takes about 30 seconds (20,000 permutations per test); each of the others takes at most about a minute.

A few values in the paper (the comparison with the adult mean, the definitions equivalence test, the developer test, the first-request effect and the June–September comparison) come from the full analysis of the same raw file, `Analysis_script/02_statistical_analysis.R`, whose log is `Analysis_output/stats_log.txt`. The table below gives the table or test number in that log.

## Where each result in the paper comes from

| Result in the paper | Value | Script | Output file |
|---|---|---|---|
| Models, calls, scored answers | 21 models; 7,560 calls; 99.9% parsable | `make_fig1_tom4ai.R` | `Fig1_rmet_tom4ai_numbers.txt` |
| Mean accuracy and score | 74%; 26.7 of 36 (SD 3.7) | `make_fig1_tom4ai.R` | `Fig1_rmet_tom4ai_numbers.txt` |
| Comparison with the adult mean | 0.5 items above 26.2 (Welch 95% CI −1.3 to 2.3); equivalence (±1.8 items) not established, p = .073 | `Analysis_script/02_statistical_analysis.R` | `Analysis_output/stats_log.txt`, Table S2.3 and test T004 |
| Answer change by model | 1.4% (Claude Opus 4.6) to 33.3% (GPT-5) | `make_fig1_tom4ai.R` | `Fig1_rmet_tom4ai_numbers.txt` |
| Answer change by developer | OpenAI 22.9% vs Anthropic 5.8% | `tom4ai_analyses.R` (A4) | `tom4ai_analyses_results.txt` |
| Developer test | permutation p = .0002 (OpenAI vs Anthropic) | `Analysis_script/02_statistical_analysis.R` | `Analysis_output/stats_log.txt`, test T021 (A4 in `tom4ai_analyses_results.txt` gives P = .0001 with its own permutations) |
| Stable errors by developer | 77% (Anthropic) vs 34% (OpenAI) of cells with a wrong answer | `tom4ai_analyses.R` (A5) | `tom4ai_analyses_results.txt` |
| Score reliability across runs | ICC .97 (95% CI .91–.99); within-model SD 0.6 vs 3.7 items between models | `tom4ai_extra_stats.py` (E1) | `tom4ai_extra_stats_results.txt` |
| Accuracy vs answer change, bootstrap | 95% CI −.37 to .43 | `tom4ai_extra_stats.py` (E1) | `tom4ai_extra_stats_results.txt` |
| Accuracy vs answer change | ρ = .05 overall; OpenAI −.83; Anthropic .32; GPT-5 models −.68 | `tom4ai_analyses.R` (A3) | `tom4ai_analyses_results.txt` |
| Run spread and ranking agreement | median 2.8 points; Kendall τb .86 | `tom4ai_analyses.R` (A1) | `tom4ai_analyses_results.txt` |
| Runs on both sides of the adult mean; best vs worst run | GPT-5 and GPT-5.4; 1.4 to 8.3 points; Kendall τb .81 to .93 | `tom4ai_analyses.R` (A1) | `tom4ai_analyses_results.txt` |
| Pairwise-disagreement measure | 0.6% to 16.8% of answer pairs; ranks models like any change (ρ = .98) | `tom4ai_analyses.R` (A2) | `tom4ai_analyses_results.txt` |
| Change tracks items the other developer found hard | ρ = −.43 and −.07 | `tom4ai_analyses.R` (A5) | `tom4ai_analyses_results.txt` |
| Item level, all models (coupled) | ρ = −.78 (Anthropic −.68, OpenAI −.87); failing items changed in 21.4% vs 9.0% of cells; 71.7% of 1,952 wrong answers from stable cells | `tom4ai_analyses.R` (A5) | `tom4ai_analyses_results.txt` |
| Stable errors | 59% of cells with a wrong answer (95% CI 48–70%) | `tom4ai_intervals.py` (S1) | `tom4ai_intervals_results.txt` |
| Bootstrap intervals | stable errors .48 to .70; shared .52 to .65; same minus different developer .04 to .25 | `tom4ai_intervals.py` (S1, S2) | `tom4ai_intervals_results.txt` |
| Shared wrong words | 58% (95% CI 52–65%); 67% within vs 52% between developers | `tom4ai_intervals.py` (S2) | `tom4ai_intervals_results.txt` |
| Sharing by model family | 70% / 63% / 52% | `tom4ai_extra_stats.py` (E3) | `tom4ai_extra_stats_results.txt` |
| Family tests | family vs other family p = .009; other family vs different developers p = .0005 | `tom4ai_extra_stats.py` (E3) | `tom4ai_extra_stats_results.txt` |
| Developer gap on the same items and foils | 17 points (95% CI 7–26), p = .0005, 51 item–condition units | `tom4ai_foil_matched.py` | `tom4ai_foil_matched_results.txt` |
| Baseline from human foil choices | 58% observed vs 43% expected (gap 15 points, 95% CI 6–24); second sample 58% vs 48% | `tom4ai_human_foil_baseline.py` | `tom4ai_human_foil_baseline_results.txt` |
| Items failing the retention rule | 11 of 36 (95% CI 9–15 over models); by developer 9 and 10 | `tom4ai_analyses.R` (A6), `tom4ai_extra_stats.py` (E2) | both result files |
| Retention rule, sensitivity | 10 without and 13 with definitions; 10 to 12 leaving out each model; 6 items with <50% target; 6 items in ≥95% of resamples | `tom4ai_analyses.R` (A6), `make_fig1_tom4ai.R`, `tom4ai_extra_stats.py` (E2) | `tom4ai_analyses_results.txt`, `Fig1_rmet_tom4ai_numbers.txt`, `tom4ai_extra_stats_results.txt` |
| Overlap with items that fail in people | 4 of 5 (1.5 expected; one-sided p = .023) | `tom4ai_higgins_overlap.py` | `tom4ai_higgins_overlap_results.txt` |
| Item 23 in models | passes (target .79, top foil .21) | `tom4ai_higgins_overlap.py` | `tom4ai_higgins_overlap_results.txt` |
| Item examples | items 35, 2 and 10; developer gaps above 40 points on 7 of 11 failing items; item 33 | `tom4ai_item_patterns.py` | `tom4ai_item_patterns_results.txt` |
| Definitions | accuracy 74.2% vs 74.1%; answer change 11.2% vs 14.4% | `make_fig1_tom4ai.R` | `Fig1_rmet_tom4ai_numbers.txt` |
| Definitions equivalence | within ±5 points, TOST p < .001 | `Analysis_script/02_statistical_analysis.R` | `Analysis_output/stats_log.txt`, Table S3.3 and test T010 |
| First request vs later requests | 1.1 points less often correct, p = .015 | `Analysis_script/02_statistical_analysis.R` | `Analysis_output/stats_log.txt`, test T075 |
| June vs September (17 models) | accuracy changed by 1.1 points, p = .14 | `Analysis_script/02_statistical_analysis.R` | `Analysis_output/stats_log.txt`, Table S14.1 and test T229 |
| Answer change within platform | Azure 11.1% to 33.3%; Databricks 1.4% to 16.7% | `tom4ai_robustness_checks.py` (R1) | `tom4ai_robustness_checks_results.txt` |
| Shared wrong words by platform | different developers, same platform 45%; different platforms 53% | `tom4ai_robustness_checks.py` (R2) | `tom4ai_robustness_checks_results.txt` |
| Without Google and Meta (n = 19) | change 1.4% to 33.3%; stable errors 56%; shared 61%; 10 items fail, 4 of 5 repeat human failures | `tom4ai_robustness_checks.py` (R3) | `tom4ai_robustness_checks_results.txt` |
| Archived code matches the raw file | same columns, items, word order, key, error labels; 7,552 parsable responses all JSON | `tom4ai_robustness_checks.py` (R4) | `tom4ai_robustness_checks_results.txt` |
| Time for the five requests of an item | median 14.1 s | `tom4ai_robustness_checks.py` (R5) | `tom4ai_robustness_checks_results.txt` |
| Figure 1 | accuracy vs answer change, 21 models | `make_fig1_tom4ai.R` | `Fig1_rmet_tom4ai.png` |
| Figure A1 | item accuracy in one developer vs answer change in the other | `tom4ai_analyses.R` | `FigA1_items.png` |

## External values used

These values come from published sources, not from our data:
- **Adult norm:** general-population adults, mean 26.2 of 36 (SD 3.6, n = 122). Item-retention rule: at least 50% chose the target, and no foil above 25% (Baron-Cohen et al. 2001).
- **Items that failed repeatedly in large human samples:** items 10, 17, 19, 23 and 25 (Higgins et al. 2026, *Assessment* 33(2), first published online 2025).
- **Human test–retest reliability:** one-year ICC .63 for RMET totals (Fernández-Abascal et al. 2013).
- **Failing items in human samples:** 2–4 items per large sample (Higgins et al. 2026); nearly a quarter of items in a representative US sample (Higgins et al. 2023).
- **Human foil choices:** item-level response counts from the per-response data posted with Higgins et al. (osf.io/cyt6m), for the Dodell-Feder sample (n = 9,267) and the Kidd and Castano sample (n = 1,112; item 3 excluded). The counts are written into `tom4ai_human_foil_baseline.py`.
