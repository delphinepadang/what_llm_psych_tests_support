# ToM4AI (AAAI-27) extended abstract: handoff for a new chat (22 Nov 2026)

To start a new chat:
- **Connect folders:** `MS_AAI_ToM/ToM4AI_AAAI27`, and also `MS_AAI_ToM/Results` if the extra analyses are wanted.
- **Ask the chat to read this file.** In the claude.ai project it is `claude/handoff-2026-11-22-tom4ai.md`. Locally it is `ToM4AI_AAAI27/HANDOFF.md`.
- **Then continue with section 8 (build v12).**

The previous handoff (v7, 18 Nov) is `archive/HANDOFF_v7_2026-11-18.md`.

---

## 1. Goal and deadline

Get a 2-page extended abstract accepted at **ToM4AI (Advancing AI through Theory of Mind), AAAI-27, Montréal**. If it is accepted, Delphine's supervisor presents.

| Item | Detail |
|---|---|
| Due | **2 Dec 2026 AoE**, on OpenReview |
| Length | At most 2 pages excluding references; appendices permitted |
| Review | Double-blind |
| Format | AAAI template, US Letter, Type 1/TrueType fonts only |
| Basis | The RMET part of the HSSC manuscript, under review at *Humanities and Social Sciences Communications*. Authors: Thi Phuong Anh Dang, Kangning Du, Ming Zhao, Ted Ruffman and Jie Kang |

## 2. Framing: the supervisor's rules, which must be followed

- **This is a psychological experiment on LLMs, not benchmarking or LLM evaluation.** The RMET is given to the models people use every day, at default settings.
  - Do not focus on benchmarking.
  - Give **no practical advice on LLM evaluation**. The Conclusion's implications are worded for *psychological research that applies human tests to LLMs*.
- **The title is fixed (supervisor):** "Do Large Language Models Read Mental States Consistently? Assessing Mental-State Recognition Using the Reading the Mind in the Eyes Test".
- **Limitations are acknowledged but framed with their strengths.** There is no Limitations section; caveats sit beside their claims.
- **Build on Ted Ruffman's paper** (Ruffman, Slade & Crowe 2002), cite it, and do not copy it.
- Use behavioural wording and "mental-state", not "mind-reading". Wording stays neutral, and the audience is psychologists.
- The published adult mean is a descriptive reference point, not a comparison group.

## 3. Non-negotiable rules

1. **Never fabricate a citation, a reference or a number.** One fake reference means a desk reject.
   - Outside references are allowed **only after they are verified at source** (authors, year, title, volume/pages, DOI).
   - Every number must trace to the HSSC manuscript or Supplementary, or to the scripts in `ToM4AI_AAAI27/`.
2. **All ToM4AI work goes in `MS_AAI_ToM/ToM4AI_AAAI27/`.** `Analysis_script/`, `Results/`, `Analysis_output/`, `Figures/` and `Notebooks/` are read-only.
3. **Tracked changes are authored "Delphine Dang".** Every version needs:
   - a tracked copy;
   - a clean copy;
   - a change log, saved to the project as `claude/revision-log-<date>-tom4ai-vN.md`.
4. **Tracked copies are always built on the v7 tracked docx,** so each is a single v1→vN redline. Check: Reject All of vN must equal v1 exactly.
5. **The main text must end on page 2,** with Figure 1 at the bottom of the left column of page 2. Leave about 2 lines of slack, because Word lays out text differently from LibreOffice.

## 4. Where things are

**Local folder `ToM4AI_AAAI27/`:**

| Path | What it is |
|---|---|
| `v11_ToM4AI_extended_abstract_clean.docx` | **Current text** |
| `v11_ToM4AI_extended_abstract_tracked.docx` | v1→v11 tracked copy |
| `v11_…_LibreOffice-render.pdf` | View only |
| `README.md` | Current state, analyses, number sources, citation rule, checklist, version history |
| `tom4ai_analyses.R`, `make_fig1_tom4ai.R` | Analyses A1–A6, Figure 1, Figure A1, and checks of the numbers quoted in the paper |
| `tom4ai_extra_stats.py` | Analyses E1–E3 (Python standard library only) |
| `outputs/` | Figures, `tom4ai_models.csv`, `tom4ai_items.csv`, results files |
| `archive/` | v1, v5–v10 and older figure files |
| `tools_v11/` | `redline_engine.py`, `build_v8.py`–`build_v11.py`, `accept_all.py`, `reject_all.py`, `measure.py` |

**Raw data:**
- `MS_AAI_ToM/Results/RMET_Results_20260912.csv` (md5 36371d4361182db76aa78fdd10dfe291).
- Columns include model_label, question_id, options, correct_answer, choice, repeat, parse_error and definitions_shown.
- It is **outside** the connected folder. The access request was declined on 21 Nov, so Delphine must connect `Results` or attach the CSV.

**Notebooks (read-only):** `Notebooks/LLM Benchmarks - Images.ipynb` holds the RMET question list and answer key. Item numbering is the standard order (rmet-1 playful … rmet-36 suspicious), and the option order matches the original RMET.

**Environment:**
- There is no R on the device VM or in the container.
- The container has Python with pandas, scipy, lxml, python-docx and LibreOffice.
- The device VM has python3 without scipy.

## 5. How to build a new version

1. Stage the v7 tracked copy (`archive/v7/v7_ToM4AI_extended_abstract_tracked.docx`) and `tools_v11/*` into the container.
2. Copy `build_v11.py` to `build_v12.py`. It imports `build_v10` as `m` and overrides `m.FULL[...]`, `m.INTRO3`, `m.DISC2` and `m.CONCL`, and appends to `m.EDITS`.
   - `FULL` keys are **v7** paragraph prefixes. For example, the abstract is `'This study investigated what a near-human'` and Discussion P1 is `'A near-human average can thus support'`.
   - `EDITS` are (paragraph prefix, [(old, new)]) pairs applied to the current text.
   - New references go in `m.NEW_REFS`, which inserts after a given reference.
3. Build and check:
   ```
   python3 build_v12.py v7_tracked.docx v12_tracked.docx
   python3 accept_all.py v12_tracked.docx v12_clean.docx
   soffice --headless --convert-to pdf v12_clean.docx
   python3 measure.py v12_clean.pdf        # last line per column; text area ends at 702 pt, line ≈ 12 pt
   python3 reject_all.py v12_tracked.docx > a.txt
   python3 reject_all.py v7_tracked.docx > b.txt
   cmp a.txt b.txt
   ```
4. Also check:
   - author is "Delphine Dang" only;
   - revision IDs are unique;
   - the clean copy has no ins/del and no highlight;
   - every citation has a reference and every reference is cited.
5. **Page-fit trick:** cut words in paragraphs whose last line is short. Removing a few words there saves a whole line.
6. Commit to the device folder:
   - move vN−1 into `archive/`;
   - update the README (current version, version history);
   - write the change log to the project.

## 6. Current state: v11 (21 Nov)

**Structure:**
- **Abstract.** 147 words.
- **Code line.** "Link omitted for anonymous review".
- **Introduction.**
  - P1: ToM in primates (Premack & Woodruff); LLMs studied with psychological experiments (Binz & Schulz); prior ToM results (Strachan 2024; Ye 2026); the RMET (Baron-Cohen 2001); GPT-4-class scores (Elyoseph 2024; Strachan 2026, which "also found GPT-4o's errors consistent, not random, across trials"). Ends with "We therefore ask: do LLMs read mental states consistently?"
  - P2: Ruffman 2002 (broad view of ToM); Oakley 2016; Zaller & Feldman 1992; Dentella 2024; Wang 2024; RMET item checking.
  - P3: three contributions:
    1. score vs item-answer consistency across 21 models;
    2. the human item-selection criteria applied to model responses;
    3. errors shared across models, more so within developers.
- **Method.**
  - Settings: defaults, not recorded.
  - Definitions: cell, run, Welch CI, equivalence test, stable error, retention rule; exploratory analyses.
- **Results.**
  - Accuracy, with ICC .97 (new).
  - Answer change.
  - Figure 1.
  - Item-level patterns.
- **Discussion.**
  - P1: two levels of consistency; Zaller & Feldman; Ruffman; shared errors beyond Strachan's single-model finding; retrieval clause.
  - P2: "invite, but do not by themselves justify"; Heyes; failing items lack consensus for models.
- **Conclusion.** Takeaway, then three implications for psychological research with LLMs:
  - report item-level consistency;
  - check items against the test's own construction criteria;
  - treat same-developer models as related.
  - It ends with a next question: whether models' preferred wrong words match people's.
- **Appendix A.** Prompt, Table A1.
- **Appendix B.** Exploratory analyses, including ICC and the bootstrap CI.

**References (17):**
- From the HSSC list (12): Baron-Cohen 2001; Barrie 2026; Demszky 2023; Dentella 2024; Elyoseph 2024; Li 2026; Oakley 2016; Ouyang 2025; Strachan 2024; Strachan 2026; Wang 2024; Ye 2026.
- Added and verified (5): Binz & Schulz 2023; Heyes 1998; Premack & Woodruff 1978; Ruffman, Slade & Crowe 2002; Zaller & Feldman 1992.

**Page fit (LibreOffice):** about 2.5 lines spare in the right column of page 2.

## 7. Key numbers (all checked)

| Topic | Numbers |
|---|---|
| Design | 22 endpoints → 21 models (OpenAI 8 via Azure, Anthropic 11 via Databricks, Google 1, Meta 1; Claude Sonnet 4 excluded); 36 items × 5 requests × 2 conditions; 7,560 calls on 11–12 Sept 2026; 99.9% scored |
| Accuracy | 74% (26.7/36, SD 3.7) vs adult mean 26.2 (SD 3.6, n = 122); difference 0.5 items (95% CI −1.3 to 2.3); equivalence P = .073 (±1.8 items) |
| Score stability across runs | ICC(2,1) .97 (bootstrap 95% CI .91–.99; E1); within-model SD 0.6 items vs 3.7 between models; median best–worst run difference 2.8 points; Kendall τb .86 |
| Answer change | 1.4% (Claude Opus 4.6) to 33.3% (GPT-5); both within one item of the adult mean |
| Accuracy vs answer change | ρ = .05 (P = .83; bootstrap CI −.37 to .43); within Anthropic ρ = .32 (P = .32); within OpenAI ρ = −.83 (P = .014) |
| OpenAI vs Anthropic answer change | 22.9% vs 5.8% (P = 2.0 × 10⁻⁴); Appendix B only, with the access-route caveat |
| Item level | Cross-developer ρ = −.43 (P = .008) and −.07 (P = .67) |
| Stable errors | 59% of cells with a wrong answer (Anthropic 77%, OpenAI 34%); 71.7% of the 1,952 wrong answers |
| Shared wrong words | 58% vs 33% chance (one-sided P = 5.0 × 10⁻⁴); within vs between developers 67% vs 52% (one-sided P = 5.0 × 10⁻⁴, from 2,000 permutations, the smallest P attainable) |
| Retention rule | 11 of 36 items fail (range 9–13 across subsets; Anthropic only 9, OpenAI only 10, both 5; leave-one-model-out 10–12). Failing items: 2, 8, 10, 13, 17, 19, 20, 25, 27, 33, 35 |
| Definitions | Accuracy 74.2% vs 74.1%; answer change 11.2% vs 14.4% |

## 8. NEXT TASK: build v12

The strict review of v11 (`claude/strict-review-2026-11-22-tom4ai-v11.md`) scores it 3.7/5, Accept. The v12 changes, in priority order:

1. **Add a published human baseline for the 11 items (biggest gain).**
   - **Higgins, Savalei, Polito & Ross, *Assessment* 33(2), issue year 2026** (first online 29 Mar 2025), DOI 10.1177/10731911251328604.
     - **Verify the page range before citing.**
     - Nine non-clinical samples, n = 558–9,267.
     - Foil criterion: 2–4 items failed in each of the six assessable datasets.
     - Target criterion: 1–3 items failed in four datasets.
     - Repeat failures: Items 19 and 25 (two datasets), 23 (four), 17 (five), 10 (six).
     - Table S2 has item-level response rates; data are at osf.io/cyt6m.
   - **Higgins, Ross, Langdon & Polito 2023, *Assessment* 30(6): 1777–1789**, DOI 10.1177/10731911221124342. In a representative US sample (n = 1,181), "nearly a quarter" of items failed the original criteria.
   - **New result (computed 22 Nov):**
     - 4 of the 5 repeat-failing human items also fail in models (10, 17, 19, 25). Item 23 passes (target .79, top foil .21).
     - Expected by chance: 1.5. One-sided hypergeometric P = .023 (N = 36, K = 11, n = 5).
     - Write it as: part of the models' item failure reflects ambiguity people share, and the rest (7 items) appears specific to models.
     - Be fair about 2023: our count of 11 is above the 2–4 per dataset but close to "nearly a quarter".
     - Put it in Results (item-level), the Discussion P2 sentence and Appendix B (hypergeometric details), and add the reference(s).
2. **Reword the accuracy claim as an existence claim.** The pooled ρ hides ρ = −.83 within OpenAI, and the illustrative pair spans developers.
   - Abstract: replace "and was not predicted by accuracy" with, for example, "even among models with similar accuracy".
   - Discussion P1: replace "and accuracy did not predict consistency" with, for example, "and models with similar accuracy differed widely in consistency".
3. **Aggregation objection.** Add one clause to the Discussion. Totals are steadier than single answers in people too; the point is that models with similar totals differed widely in answer change, and that a near-human score hides which items lack a consensus answer.
4. **Restore the workshop-theme link.** In Discussion P2, write "…the attribution of human-like mental-state reading; an average can create that impression." This links to the CFP topic "Emulation, Emergence, or Anthropomorphic Illusion?".
5. **Appendix B.** Note that the per-developer retention counts avoid treating related models as independent.
6. **Font fix.** Write P values as .0005 and .0002 instead of 5.0 × 10⁻⁴ and 2.0 × 10⁻⁴. The superscript minus is not in Times and falls back to DejaVu.
7. **Space.** These changes add about 4–5 lines against about 2.5 spare, so trim about 2–3 lines. Look for short last lines in the Method settings sentences, Intro P2 and Discussion P1.

## 9. Optional, if Delphine provides the raw CSV

- **Run `python3 ToM4AI_AAAI27/tom4ai_extra_stats.py` from `MS_AAI_ToM`.**
  - E2: bootstrap interval for the number of failing items.
  - E3: shared wrong words by model family vs developer.
  - Check first that it reproduces 11 and .58/.67/.52.
- **Compare models' most-chosen wrong word with people's most-chosen foil** (Higgins et al. Table S2, osf.io/cyt6m). This would turn the Conclusion's next question into a result. Option order is the same as the original RMET.
- **Fixed-temperature control run** (supervisor's decision). For example, 4–6 models at temperature 0 with 5 repeats, which answers "is answer change just sampling noise?". GPT-5 models may not accept a temperature setting.

## 10. Before submission

1. **OpenReview:** every author needs a profile, and new profiles can take days to be approved. Use the same title, and paste the abstract into the form.
2. **Archival status:** email the organisers (tomworkshopaaai@gmail.com) to ask whether the arXiv proceedings volume is optional/archival, and tell the HSSC editor about the submission.
3. **Reviews:** supervisor read; Ted to check that the Ruffman (2002) description is fair.
4. **In Word:**
   - Inspect Document (remove personal information);
   - export a US Letter PDF;
   - check the main text ends on page 2 with Figure 1 at the bottom of the left column;
   - check fonts (pdffonts: Times plus TrueType only);
   - check the PDF metadata is clean;
   - insert the Figure 1 PNG (600 dpi, scaled to 95%).
5. **Anonymity:** do not push `ToM4AI_AAAI27/` to the public repository before review ends.

## 11. Project docs to read if needed

| Doc | What it holds |
|---|---|
| `claude/strict-review-2026-11-22-tom4ai-v11.md` | Latest review, with the Higgins addendum |
| `claude/revision-log-2026-11-21-tom4ai-v11.md` | What changed in v11 |
| `claude/novelty-positioning-tom4ai.md` | What is new vs Strachan 2026, Shao, Muchovej |
| `claude/tom4ai-2026-accepted-papers-analysis.md` | Why the 28 papers were accepted |
| `claude/structure-lessons-tom4ai-accepted-paper.md` | Structure lessons from an accepted paper |
| `claude/handoff-2026-11-18-tom4ai.md` | Older handoff, v7 |
