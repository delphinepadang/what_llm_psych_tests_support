#!/usr/bin/env python3
"""v11: build on v10 (same base: v7 tracked docx), focusing on the novelty conclusions.
Usage: python3 build_v11.py v7_tracked.docx out_tracked.docx
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_v10 as m

# ---------------- Abstract
m.FULL['This study investigated what a near-human'] = (
    'Large language models (LLMs) have scored at or above adult norms on the Reading the Mind in the Eyes Test (RMET), but a score alone cannot show whether a model reads mental states consistently. '
    'In this psychological experiment, 21 LLMs completed the RMET at default settings, each item presented five times in separate requests. '
    'Mean accuracy was near a published adult mean and scores changed little between administrations, yet answer change ranged from 1.4% to 33.3% of items and was not predicted by accuracy. '
    'Errors were systematic rather than random: wrong answers were often repeated across requests and shared across models, especially within developers, and responses to 11 of the 36 items would not have met the criteria used to select the items for people. '
    'Near-human, reproducible scores can thus coexist with changing answers and systematic errors, which bears on claims that LLMs have theory of mind.')

# ---------------- Introduction P1: credit Strachan et al. (2026) for consistent errors in one model
m.FULL['LLMs have performed at or above human levels'] = (
    'Theory of mind (ToM), attributing mental states to oneself and others, has been tested in non-human primates through their task choices (Premack and Woodruff 1978), and LLMs are now studied with psychological experiments in a similar way (Binz and Schulz 2023). '
    'LLMs have performed at or above human levels on some ToM tasks but not others (Strachan et al. 2024), and minor task changes can lower performance (reviewed by Ye et al. 2026). '
    'On the revised RMET, in which respondents choose which of four mental-state words best describes a photograph of the eye region (Baron-Cohen et al. 2001), GPT-4-class models have scored at or above adult norms (Elyoseph et al. 2024; Strachan et al. 2026); the latter also found GPT-4o’s errors consistent, not random, across trials. '
    'Such scores invite the attribution of human-like mental-state reading, yet a score records correct answers, not whether they would recur. '
    'We therefore ask: do LLMs read mental states consistently?')

m.INTRO3 = ('In this psychological experiment, 21 LLMs from widely used model families completed the RMET five times per item. '
  'Our contributions are (1) a comparison of the consistency of scores and of item answers across 21 models; '
  '(2) the application of the human RMET item-selection criteria to model responses; and '
  '(3) evidence that errors are shared across models, more so within developers.')

# ---------------- Results
m.FULL['Accuracy. Models chose the target word'] = (
    'Accuracy. Models chose the target word on 74% of items (26.7 of 36, SD 3.7 across models), 0.5 items above the adult mean (95% CI −1.3 to 2.3), but equivalence was not established (P = .073). '
    'Scores were reproducible across runs (intraclass correlation .97, 95% CI .91 to .99; Appendix B).')

# ---------------- Discussion: psychological account (P1), systematic errors and claims (P2)
m.FULL['A near-human average can thus support'] = (
    'Whether LLMs read mental states consistently depends on the level examined: scores were consistent, but item answers were not always, and accuracy did not predict consistency. '
    'Most errors were repeated, as a stable response to each item would predict, yet some answers changed while averages held, as expected if answers are generated anew at each request (Zaller and Feldman 1992). '
    'If mental-state knowledge is built partly through language (Ruffman, Slade, and Crowe 2002), models trained largely on text may learn which words fit a face on average without applying them consistently to every face. '
    'The systematic errors are informative: beyond the single-model finding of Strachan et al. (2026), wrong words were shared across models, more so within developers, pointing to regularities in how models map faces to mental-state words. '
    'Retrieval of the public answer key would predict correct, not repeated wrong, answers.')

m.DISC2 = ('Near-human scores therefore invite, but do not by themselves justify, the attribution of human-like mental-state reading. '
  'As in comparative research, where task success need not show mental-state attribution (Heyes 1998), similar scores would indicate a human-like ability only if the test measured the same construct in models as in people (Demszky et al. 2023; Li et al. 2026); items failing the retention rule lack, for models, the consensus that justified their use with people.')

m.CONCL = ('Asking whether LLMs score like people on the RMET differs from asking whether they read mental states consistently: near-human, reproducible scores coexisted with changing item answers and shared, systematic errors. '
  'For psychological research applying human tests to LLMs, this suggests reporting item-level consistency alongside scores, checking whether items meet the test’s own construction criteria in model responses, and treating models from the same developer as related, not independent, respondents. '
  'Whether the wrong words models prefer match those people choose is a natural next question.')

m.FULL['Item-level patterns.'] = m.FULL['Item-level patterns.'].replace(', each because one wrong word drew over 25% of responses (Appendix B).', ' (Appendix B).')
assert 'each because' not in m.FULL['Item-level patterns.']
m.EDITS.append(('We assessed 22 multimodal LLM endpoints', [
    ('We did not specify temperature, top-p or random seed, allowing each provider’s default settings to apply; the temperature was therefore not necessarily set to 0. We used these defaults to reflect common usage. Fixing sampling parameters at low values does not guarantee identical outputs (Barrie et al. 2026; Ouyang et al. 2025), and Demszky et al. (2023) advise against setting temperature to 0 because it may discard the diversity of model language. Default parameter values were not recorded and may have differed between providers.',
     'We did not specify temperature, top-p or random seed, so provider defaults applied (temperature not necessarily 0), as in common usage. Fixed low values do not guarantee identical outputs (Barrie et al. 2026; Ouyang et al. 2025), and temperature 0 may discard the diversity of model language (Demszky et al. 2023). Defaults were not recorded and may have differed by provider.'),
]))

m.FULL['Answer change. Individual answers'] = ('Answer change. Item answers were less consistent than scores (Figure 1): models changed answers on 1.4% to 33.3% of items, and the least and most changeable models scored within one item of the adult mean. '
    'Accuracy was not reliably related to answer change (ρ = .05, P = .83).')
m.EDITS[-1][1].append(('which mirror the optional glossary available to human respondents', 'mirroring the optional glossary for human respondents'))
m.EDITS[-1][1].append(('99.9% of them scored;', '99.9% scored;'))

# ---------------- Appendix B: score reliability (ICC) and interval for accuracy vs answer change
m.EDITS.append(('These analyses were run after the main analyses', [
    ('with the analysis script provided with the code (20,000 permutations; two-sided unless stated).',
     'with the analysis scripts provided with the code (20,000 permutations or bootstrap resamples of models; two-sided unless stated).'),
    ('Run-level accuracy: a model’s best and worst runs differed by 1.4 to 8.3 percentage points (median 2.8);',
     'Run-level accuracy: the absolute-agreement intraclass correlation of model scores across the five runs, ICC(2,1), was .97 (95% CI .91 to .99), and the SD of a model’s score across runs averaged 0.6 items, against an SD of 3.7 items between models; a model’s best and worst runs differed by 1.4 to 8.3 percentage points (median 2.8);'),
    ('ranked models like the any-change measure (ρ = .98).',
     'ranked models like the any-change measure (ρ = .98). The bootstrap 95% CI for the correlation between accuracy and answer change was −.37 to .43.'),
]))

if __name__ == '__main__':
    m.main(sys.argv[1], sys.argv[2])
