# ToM4AI (AAAI-27) extended abstract — working folder

Workshop: Advancing AI through Theory of Mind (ToM4AI), AAAI-27, Montréal. Extended abstract, at most 2 pages excluding references; appendices permitted; double-blind review. Submission due 2 December 2026 (AoE) on OpenReview.

Everything for the workshop submission lives in this folder. Nothing outside it (Results/, Analysis_script/, Analysis_output/, Figures/) is changed by these scripts; they only read `Results/RMET_Results_20260912.csv` and, for a check, `Analysis_output/Final_figure_data/Fig4_rmet_by_model.csv`.

## Current version: v16 (26 November 2026)

| File | What it is |
|---|---|
| `v16_ToM4AI_extended_abstract_clean.docx` | **Current text.** Export the submission PDF from this file in Word. |
| `v16_ToM4AI_extended_abstract_tracked.docx` | Same text with every change from v1 tracked (author Delphine Dang). Reject All gives v1 exactly. |
| `v16_ToM4AI_extended_abstract_clean_LibreOffice-render.pdf` | For viewing only. Main text ends on page 2 with about 1.8 lines to spare in the right column; Figure 1 (scaled to 88%) is in the left column of page 2, after the first Results paragraph. Check again in Word. Check again in Word. |
| `tom4ai_extra_stats.py` | Extra statistics (E1–E3, below). Python 3 standard library only. |
| `tom4ai_higgins_overlap.py` | New for v12: overlap of the 11 model-failing items with the items that failed in several large human samples (Higgins et al. 2025); hypergeometric P. Reads `outputs/tom4ai_items.csv`. |
| `tom4ai_item_patterns.py` | New for v13: concrete item patterns quoted in Results (items where one foil outdrew the target; developer accuracy gaps). Reads `outputs/tom4ai_items.csv`. |
| `tom4ai_intervals.py` | New for v16: bootstrap 95% intervals over models (2,000 resamples) for stable errors, shared wrong words and the developer gap; reads `Results/RMET_Results_20260912.csv`. Output `outputs/tom4ai_intervals_results.txt`. |
| `archive/` | Earlier drafts: v1, v5–v15, plus superseded figure files. |
| `tools_v16/` | `build_v16.py` rebuilds the tracked v16 from the v7 tracked copy (imports `build_v15.py`–`build_v10.py`, all in `tools_v16/`). |
| `tools_v15/` | `build_v15.py` rebuilds the tracked v15 from the v7 tracked copy (same usage as below; imports `build_v14.py`–`build_v10.py`, all in `tools_v15/`). |
| `tools_v14/` | `build_v14.py` rebuilds the tracked v14 from the v7 tracked copy: `python3 tools_v14/build_v14.py v7_tracked.docx v14_tracked.docx`, then `python3 tools_v14/accept_all.py v14_tracked.docx v14_clean.docx`. It imports `build_v13.py`–`build_v10.py` (all in `tools_v14/`). |
| `tools_v13/` | `build_v13.py` rebuilds the tracked v13 from the v7 tracked copy: `python3 tools_v13/build_v13.py v7_tracked.docx v13_tracked.docx`, then `python3 tools_v13/accept_all.py v13_tracked.docx v13_clean.docx`. It imports `build_v12.py`, `build_v11.py` and `build_v10.py` (all in `tools_v13/`). |
| `tools_v12/` | `build_v12.py` rebuilds the tracked v12 from the v7 tracked copy (`archive/v7/`): `python3 tools_v12/build_v12.py v7_tracked.docx v12_tracked.docx`, then `python3 tools_v12/accept_all.py v12_tracked.docx v12_clean.docx`. It imports `build_v11.py` and `build_v10.py` (also in `tools_v12/`). |
| `tools_v11/` | `build_v11.py` rebuilds the tracked v11 from the v7 tracked copy (`archive/v7/`): `python3 tools_v11/build_v11.py v7_tracked.docx v11_tracked.docx`, then `python3 tools_v11/accept_all.py v11_tracked.docx v11_clean.docx`. `reject_all.py` prints the v1 text for the check; `measure.py` reports the page fit of a PDF. |
| `tools/` | The v7 build tools (`redline_v7.py`, `build_v7.sh`). |
| `HANDOFF.md` | Handoff for a new chat (22 Nov 2026, v11 state; next task: v12). The v7 handoff is in `archive/HANDOFF_v7_2026-11-18.md`. |

Title (since v9): *Do Large Language Models Read Mental States Consistently? Assessing Mental-State Recognition Using the Reading the Mind in the Eyes Test*

### What v12 argues (v11 arguments plus a published human item baseline)

1. **Accuracy and consistency come apart.** Model scores were reproducible across the five runs (ICC .97), but models changed their answers on 1.4% to 33.3% of items, a range found even among the five models within one item of the adult mean (existence claim since v12; the pooled ρ = .05 hides ρ = −.83 within OpenAI).
2. **The RMET's own item-selection rule fails in model responses.** Responses to 11 of the 36 items would not have met the rule used to keep items for people (9–13 across subsets), all through the single-foil criterion. In large adult samples 2–4 items fail that criterion per sample (Higgins et al. 2025), and nearly a quarter failed in a representative US sample (Higgins et al. 2023). Four of the five items that failed in several adult samples (10, 17, 19, 25) also fail in models (1.5 expected; one-sided hypergeometric P = .023); the other seven appear specific to models.
3. **Errors are stable and shared.** In 59% of cells with any wrong answer, every request gave the same wrong word. Two models that both erred chose the same wrong word 58% of the time (33% by chance), and 67% within developers vs 52% between them. Strachan et al. (2026) are credited with finding consistent, not random, errors in one model (GPT-4o). v11 extends this to 21 models and to sharing between models.
4. **Psychological account.** Survey-response theory (Zaller and Feldman 1992) and the role of mental-state language (Ruffman, Slade, and Crowe 2002).

The Conclusion draws implications for psychological research that gives human tests to LLMs. These are not advice on evaluating LLMs:

- report how consistently each item is answered, alongside the score;
- check whether items meet the test's own construction criteria in model responses;
- treat models from the same developer as related respondents, not independent ones.

As a next question, it proposes comparing the wrong words models prefer with those people choose.

## Scripts (run from the project root, the folder that contains `Results/`)

```
Rscript ToM4AI_AAAI27/make_fig1_tom4ai.R       # Figure 1 + checks of the numbers quoted in the paper
Rscript ToM4AI_AAAI27/tom4ai_analyses.R        # exploratory analyses A1–A6 (main text and Appendix B) + Figure A1
python3 ToM4AI_AAAI27/tom4ai_extra_stats.py    # extra statistics E1–E3 for v11
python3 ToM4AI_AAAI27/tom4ai_higgins_overlap.py # v12: overlap with human item failures (Higgins et al. 2025)
python3 ToM4AI_AAAI27/tom4ai_item_patterns.py   # v13: item examples quoted in Results
```

R scripts: R ≥ 4.1 and ggplot2 (≥ 3.4); `ragg` is used for PNGs when installed. Both accept `--project-root PATH` and `--output-dir PATH` (default `ToM4AI_AAAI27/outputs`). `tom4ai_analyses.R` takes about 30 seconds (20,000 permutations per test, seed 20261118).

`tom4ai_extra_stats.py`: Python 3, no extra packages. It accepts `--project-root`, `--output-dir` and `--models-csv`. It takes about a minute with the raw file and uses seed 20261121. E1 reads `outputs/tom4ai_models.csv`, which `tom4ai_analyses.R` writes. E2 and E3 read the raw RMET file and are skipped if the file is not found.

All scripts recompute from the raw RMET file with the rules of `Analysis_script/15_final_manuscript_figures.R`:

- models with more than 50% API failures are excluded (Claude Sonnet 4);
- empty answers are treated as missing;
- correctness is checked against the answer key;
- answer change means "more than one distinct answer among the available scored answers in a model × item × condition cell".

`make_fig1_tom4ai.R` stops if its per-model values differ from the HSSC Figure 4 data.

### Outputs (`outputs/`)

| File | Contents |
|---|---|
| `Fig1_rmet_tom4ai.png` | Figure 1, 600 dpi, 3.3 × 1.9 in (one AAAI column). **Insert this PNG in Word.** (It is scaled to 95% in v11.) |
| `Fig1_rmet_tom4ai.pdf` | Vector copy for viewing only. Its ± sign is stored as a CID font, which the AAAI template asks authors to avoid inside embedded graphics. |
| `Fig1_rmet_tom4ai_data.csv` | One row per model: plotted values, per-condition values, developer, access route. |
| `Fig1_rmet_tom4ai_numbers.txt` | 17 values quoted in the paper, recomputed and marked OK/MISMATCH. |
| `FigA1_items.png` / `.pdf` | Figure A1, two panels, 3.3 × 3.4 in: item accuracy in one developer's models vs answer change in the other's. |
| `tom4ai_analyses_results.txt` | Results A1–A6 with test statistics and P values. |
| `tom4ai_models.csv` | Per model: accuracy, answer change, two-request disagreement, accuracy in each of the five runs. |
| `tom4ai_items.csv` | Per item: accuracy and answer-change rate (all models and per developer), target share, largest foil share, whether it fails the retention rule. |
| `tom4ai_extra_stats_results.txt` | Results E1–E3. **At present E1 only.** E2 and E3 appear after the script is rerun on the Mac with the raw file. |
| `tom4ai_higgins_overlap_results.txt` | v12: failing items, overlap with Higgins et al. (2025) items 10, 17, 19, 23, 25, expected count 1.53, P = .023; item 23 passes in models (target .79, top foil .21). |
| `tom4ai_item_patterns_results.txt` | v13: one foil outdrew the target on items 35 (.090 vs .586), 2 and 10; developer accuracy gap above 40 points on 7 of 11 failing items (8, 10, 17, 20, 25, 27, 33); item 33 OpenAI 1.000 vs Anthropic .300. |
| `tom4ai_extra_E1_models.csv` | Per model: accuracy, answer change, SD of accuracy across the five runs. |
| `tom4ai_extra_E2_items.csv` | (after rerun) Per item: fails with all models; share of bootstrap resamples in which it fails. |

## Exploratory analyses — not in the HSSC manuscript

All are exploratory and not preregistered. P values are unadjusted permutation values, two-sided unless stated.

### A1–A6 (`tom4ai_analyses.R`)

| Code | Question | Result |
|---|---|---|
| A1 | Do model-level scores change across the five runs? | Best–worst run spread 1.4–8.3 points (median 2.8). Ranking agreement: mean Kendall τb .86 (.81–.93). Only GPT-5 and GPT-5.4 have runs on both sides of the adult mean. |
| A2 | Does the answer-change measure depend on the number of requests? | Two-request disagreement 0.6–16.8% of answer pairs; it ranks models like the any-change measure (ρ = .98). |
| A3 | Accuracy vs answer change within developers | All 21: ρ = .05 (P = .84). Anthropic ρ = .32 (P = .32). OpenAI ρ = −.83 (P = .014). GPT-5 models only (n = 6) ρ = −.68 (P = .16). |
| A4 | OpenAI vs Anthropic answer change | 22.9% vs 5.8%. P = 1.0 × 10⁻⁴ here; the paper quotes the HSSC Supplementary value, 2.0 × 10⁻⁴. |
| A5 | Is answer change tied to item difficulty, and are errors stable? | The paper uses the cross-developer test: Anthropic accuracy vs OpenAI answer change ρ = −.43 (P = .008); OpenAI accuracy vs Anthropic answer change ρ = −.07 (P = .67). Per cell, 59.1% of the 474 cells with any wrong answer gave the same wrong word every time (Anthropic 77.1%, OpenAI 33.7%). |
| A6 | Is the 11-item retention result robust? | Anthropic only 9, OpenAI only 10 (5 fail for both); without definitions 10, with definitions 13; leave-one-model-out 10–12. |

### E1–E3 (`tom4ai_extra_stats.py`, new for v11)

| Code | Question | Result |
|---|---|---|
| E1 | How reproducible are model **scores** across the five runs, compared with item answers? | ICC(2,1) absolute agreement .970 (bootstrap 95% CI .909–.987; 20,000 resamples of models); ICC(3,1) .974; ICC(3,5) .995. A model's accuracy varies across runs by SD 0.56 items on average, against 3.68 items between models. Accuracy vs answer change: ρ = .047 (bootstrap 95% CI −.37 to .43); vs two-request disagreement ρ = −.001. **Used in v11:** Results (ICC .97, CI .91–.99) and Appendix B. |
| E2 | How certain is the count of 11 failing items? | Bootstrap over models (2,000 resamples) gives an interval for the number of failing items and how often each item fails. **Not yet run:** needs the raw file. |
| E3 | Is error sharing explained by model family rather than developer? | Shared-wrong-word rate for pairs from the same family (e.g. two Claude Opus models), the same developer but a different family (e.g. Opus vs Sonnet), and different developers. It uses one-sided permutation tests that relabel the three wrong words within each model's cell, as in the HSSC test. **Not yet run:** needs the raw file. The script also prints the all-pairs, same-developer and different-developer values; check that they reproduce .58, .67 and .52 before using the family split. |

E2 and E3 are optional. v11 does not depend on them. If E2 gives a narrow interval and E3 shows that sharing is higher within families, one sentence can be added to Appendix B.

## Where every number in the paper comes from

- **From the HSSC manuscript or Supplementary:**
  - design: 22 endpoints, 21 models (8/11/1/1), 7,560 calls, 99.9% scored;
  - human norms: adult mean 26.2 (SD 3.6, n = 122), ±1.8-item bounds;
  - accuracy: 74% / 26.7 of 36 / SD 3.7, difference 0.5 (95% CI −1.3 to 2.3), equivalence P = .073;
  - answer change: 1.4% and 33.3%, ρ = .05 (P = .83), 22.9% vs 5.8% (P = .0002; written without a superscript minus since v12 to avoid a font fallback);
  - items and errors: 11 items (all through the foil criterion; six also below 50% target), 58% vs 33% (one-sided P = .0005), 67% vs 52%;
  - procedure: requests for an item sent one after another, median 14 s from first to last (Supplementary Notes);
  - test construction: retention rule applied to 225 adults, 4 of 40 candidate items excluded (Baron-Cohen et al. 2001, p. 244, as cited in the Supplementary Notes);
  - definitions: 74.2/74.1 and 11.2/14.4;
  - Table A1.
- **From `tom4ai_analyses.R`:**
  - median run spread 2.8, τb .86;
  - Anthropic ρ = .32 (P = .32), OpenAI ρ = −.83 (P = .014);
  - cross-developer ρ = −.43 (P = .008) and −.07 (P = .67);
  - stable errors 59% / 77% / 34%, and 9–13 items;
  - the remaining values in Appendix B.
- **From `tom4ai_extra_stats.py` (E1):**
  - ICC .97 (95% CI .91 to .99);
  - within-model SD 0.6 items vs 3.7 between models;
  - bootstrap CI for ρ, −.37 to .43;
  - five models within one item of the adult mean, answer change 1.4% to 33.3% among them.
- **From `tom4ai_item_patterns.py` (v13):** three items where one foil outdrew the target (item 35: 9% vs 59%); developer gap > 40 points on 7 of 11 failing items; item 33 OpenAI 100% vs Anthropic 30%.
- **From `tom4ai_higgins_overlap.py` (v12):** overlap 4 of 5, expected 1.5, one-sided P = .023; item 23 target .79, top foil .21.
- **From published sources (checked at source 26 Nov):** Higgins et al. 2025, items 10 (6 datasets), 17 (5), 23 (4), 19 and 25 (2 each), foil criterion failed by 2–4 items in each of six assessable datasets; Higgins et al. 2023, "nearly a quarter" of items, n = 1,181.
- **Checks:** `make_fig1_tom4ai.R` re-checks 17 of the quoted values against the raw data (`outputs/Fig1_rmet_tom4ai_numbers.txt`), including "least and most changeable models within one item of the adult mean" (0.80 and 0.30 items away).

## Citation rule

The abstract has 21 references (v12).

- **12 from the HSSC manuscript's reference list.**
- **5 added and checked at source:**
  - Binz and Schulz 2023, PNAS e2218523120;
  - Heyes 1998, BBS 21(1): 101–114;
  - Premack and Woodruff 1978, BBS 1(4): 515–526;
  - Ruffman, Slade, and Crowe 2002, Child Development 73(3): 734–751;
  - Zaller and Feldman 1992, AJPS 36(3): 579–616.
- **4 added in v12 and checked at Crossref (26 Nov 2026):**
  - Higgins, Ross, Langdon and Polito 2023, Assessment 30(6): 1777–1789;
  - Higgins, Savalei, Polito and Ross 2025, Assessment 33(2): 204–220 (online 29 Mar 2025; issue 2026);
  - Lakens 2017, Social Psychological and Personality Science 8(4): 355–362;
  - Shrout and Fleiss 1979, Psychological Bulletin 86(2): 420–428.
- **Full author lists (v12):** Demszky, both Strachan papers and Wang, from Crossref.
- **Removed since v7:** Röttger, Shu and Tosato.
- **Strachan et al. (2026), new claim:** the statement that GPT-4o's errors were consistent rather than random across trials comes from the published abstract (Computers in Human Behavior 181: 108992).
- **Ye et al. (2026)** is cited for "minor changes to ToM tasks can lower LLM performance", which that review states.

Never add a reference that has not been checked against the source.

## Before submitting

1. The code link in the paper already reads "Link omitted for anonymous review". If you add an anonymised link (e.g. anonymous.4open.science), include `tom4ai_analyses.R`, `make_fig1_tom4ai.R` and `tom4ai_extra_stats.py`, since Appendix B says the scripts are provided with the code.
2. Use the same title in OpenReview, and paste the paper's abstract into the OpenReview abstract field.
3. In Word:
   - run Inspect Document and remove personal information;
   - export to PDF (US Letter);
   - check that the main text still ends on page 2 and Figure 1 stays at the bottom of the left column on page 2;
   - check that fonts are embedded and the PDF metadata (Author/Title) is clean.
4. Ask the organisers (tomworkshopaaai@gmail.com) whether the arXiv proceedings volume is optional/archival, and tell the HSSC editor about the workshop submission.
5. Supervisor read of v16 (rewritten abstract and Introduction; also from v13: Conclusion folded into the Discussion (staged Method; Results and Discussion rewritten as evidence, alternatives and argument; Conclusion folded into the Discussion).

## Do not publish this folder before review ends

`.gitignore` excludes `_private/` but **not** `ToM4AI_AAAI27/`. Committing and pushing this folder to the public repository would reveal the authors of a double-blind submission. Keep it uncommitted, move it under `_private/`, or add `ToM4AI_AAAI27/` to `.gitignore`.

## Version history

- **v1:** Delphine's draft.
- **v2:** anonymity, the Strachan citation, a Discussion overclaim, the figure at column width.
- **v3:** strict review, an appendix, a short abstract.
- **v4:** limitations aligned with HSSC §4.5, manuscript wording for default settings, the R figure.
- **v5:** abstract in the supervisors' style.
- **v6:** model-level vs item-level framing; exploratory analyses (Appendix B).
- **v7:**
  - item-level test decoupled across developers;
  - error stability counted per cell;
  - both developers' correlations reported;
  - aim sentence and a ToM interpretation added.
- **v8:**
  - settings paragraph from the archived notebook code;
  - definitions of cell and run;
  - Welch CI and equivalence test described;
  - same-developer result;
  - clarity fixes.
- **v9:**
  - framed as a psychological experiment (not benchmarking) with the supervisor's title;
  - ToM literature built on Ruffman, Slade, and Crowe (2002);
  - Zaller and Feldman (1992) as the account of changing answers;
  - Röttger, Shu and Tosato removed;
  - limitations framed with their strengths.
- **v10:**
  - restructured after the 28 accepted ToM4AI 2026 papers;
  - comparative framing (Premack and Woodruff; Heyes) and a numbered contributions paragraph;
  - Conclusion section;
  - developer differences moved to Appendix B with the access-route caveat;
  - Limitations paragraph removed;
  - code link anonymised.
- **v11:**
  - focused on the novelty conclusions;
  - Strachan et al. (2026) credited for consistent errors in one model, and v11 positioned as extending this to 21 models and to sharing between models;
  - contributions rewritten;
  - ICC for score reproducibility (new analysis E1);
  - Discussion interprets shared errors and the failing items, and notes that retrieving the public answer key would predict correct answers;
  - Conclusion states the takeaway, three implications for psychological research with LLMs, and a next question;
  - small cuts to keep two pages.

- **v12:**
  - Method rewritten in six stages (test, models, administration, measures, analysis, what the design can show), each choice with its reason and, where available, a source (Dentella, Wang, Barrie, Ouyang, Demszky, Lakens, Shrout and Fleiss);
  - limits from HSSC (no direct human item comparison, public answer key and partial retrieval, RMET ≠ ToM as a whole) moved into Method stage 6;
  - Results rewritten as finding → number → what it means, for a ToM audience;
  - published human item baseline (Higgins et al. 2025, 2023) and new script `tom4ai_higgins_overlap.py`;
  - accuracy claim made an existence claim; aggregation objection answered; workshop-theme link restored;
  - Appendix B: per-developer note, foil-criterion detail, Higgins details; P values without superscript minus (font fix);
  - Introduction shortened (RMET item check and Oakley moved to Method).
- **v13:**
  - Results: each finding gives the evidence, the obvious alternative and the data that bear on it, then the meaning; concrete item examples (items 35 and 33) from new script `tom4ai_item_patterns.py`;
  - Discussion argues: answers the question, weighs sampling noise, retrieval and item ambiguity against the data, gives the psychological reading (Zaller; Ruffman; Heyes; bias as a window), and names the tests that would change the conclusion;
  - Conclusion heading removed; its implications close the Discussion ("In sum");
  - space: Introduction P2 removed (Ruffman and Zaller developed in the Discussion), Introduction P1, abstract and Figure 1 caption shortened; Method unchanged.
- **v14:**
  - abstract rewritten as context → gap → design with parameters → results with numbers (26.7 vs 26.2; 1.4–33.3%; 58% vs 33%; 11 items; 4 of 5 human-failing items) → meaning (144 words);
  - Introduction rewritten as definition → what is known → the exact gap (scores count correct answers, not whether answers recur) → two human accounts with the prediction each makes (Ruffman; Zaller and Feldman) → why the RMET fits (items kept by adult consensus) → the question → what we compare;
  - Discussion P2 now answers the two predictions; retrieval caveat stated once in Method Stage 6;
  - Figure 1 placed after the first Results paragraph and scaled to 88% so it sits in the left column of page 2;
  - small cuts in Method wording, Results numbers moved to Appendix B where already reported (pairwise ρ = .98, reverse ρ = −.07, overlapping item list).
- **v15:** fixes from the strict mark of v14: (A) Discussion: sampling at default settings likely contributes, and change tracking items other models found hard reflects item ambiguity, not item-independent noise; (B) Introduction gap credits Strachan et al. (2026) for one model's errors (the duplicate credit in Results removed); (C) Stage 5 names the hypergeometric test; (D) Stage 1 names the retention rule; small wording trims for fit.
- **v16 (no new model runs):** E2 and E3 run on the raw file (all checks reproduced: 11 items; .581/.668/.518); new `tom4ai_intervals.py`; Results now give bootstrap 95% CIs over models for stable errors (59%, 48–70), shared wrong words (58%, 52–65), the developer gap (4–25 points) and failing items (11, 9–15), the family gradient (.70/.63/.52) and the definitions condition as a control (74.2% vs 74.1%); Introduction gap no longer exhaustive; Stage 5 states unadjusted P and bootstrap; Appendix B adds the family gradient with permutation tests, the first-request effect and June–September stability (HSSC Supplementary); item 35 example moved to Appendix B; closing paragraph shortened.

Change logs and reviews are in the claude.ai project ("AAI paper_AI Psychological bias").
