#!/usr/bin/env python3
"""v13: built on v12 (same base: the v7 tracked docx), one v1 -> v13 redline.
Results: each finding gives the evidence, then the obvious alternative explanation and the data
that bear on it, then the meaning; concrete item examples (tom4ai_item_patterns.py).
Discussion: answers the question, weighs four alternative accounts against the data, gives the
psychological interpretation, and names the tests that would change the conclusion.
Space: Introduction P2 removed (Ruffman and Zaller are carried by the Discussion); Introduction P1
and Conclusion shortened. Method unchanged from v12.
Usage: python3 build_v13.py v7_tracked.docx out_tracked.docx
"""
import sys, os, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
import build_v12 as b12
import build_v10 as m
from redline_engine import Redliner, delete_paragraph

# ---------------------------------------------------------------- Abstract (one line shorter)
m.FULL['This study investigated what a near-human'] = m.FULL['This study investigated what a near-human'].replace(
    'Errors were systematic: wrong answers were often repeated and shared across models, especially within developers,',
    'Errors were systematic: wrong answers were often repeated and shared, especially within developers,')
m.FULL['This study investigated what a near-human'] = m.FULL['This study investigated what a near-human'].replace(
    'Near-human, reproducible scores can coexist with changing answers and systematic errors, bearing on claims that LLMs have theory of mind.',
    'Near-human scores can thus mask inconsistent answers, bearing on claims of LLM theory of mind.')
assert 'repeated and shared, especially' in m.FULL['This study investigated what a near-human'] and 'mask inconsistent' in m.FULL['This study investigated what a near-human']

# ---------------------------------------------------------------- Introduction
m.FULL['LLMs have performed at or above human levels'] = (
    'Theory of mind (ToM), attributing mental states to oneself and others, has been tested in non-human primates through their task choices (Premack and Woodruff 1978), and LLMs are now studied with psychological experiments in a similar way (Binz and Schulz 2023). '
    'LLMs have matched or exceeded humans on some ToM tasks but not others (Strachan et al. 2024), and minor task changes can lower performance (reviewed by Ye et al. 2026). '
    'On the revised RMET (Baron-Cohen et al. 2001), GPT-4-class models have scored at or above adult norms (Elyoseph et al. 2024; Strachan et al. 2026), and the latter found GPT-4o’s errors consistent across trials. '
    'We therefore ask: do LLMs read mental states consistently?')

m.INTRO3 = ('We contribute (1) a comparison of the consistency of scores and of item answers; '
  '(2) the human item-selection criteria applied to model responses, with a human baseline; and '
  '(3) evidence that errors are shared, especially within developers.')

# ---------------------------------------------------------------- Results: evidence -> alternative -> meaning
b12.RES_BEFORE_FIG[:] = [
    ('Scores were near the adult mean and stable. ',
     'Models chose the target on 74% of items (26.7 of 36, SD 3.7), 0.5 items above the adult mean (95% CI −1.3 to 2.3; equivalence not established, P = .073). '
     'A model’s score varied by 0.6 items across runs, against 3.7 items between models (intraclass correlation .97). '
     'By totals alone, models look like stable respondents near the adult average.'),
    ('Item answers were not. ',
     'Models changed their answer on 1.4% to 33.3% of items (Figure 1); this full range occurred among the five models within one item of the adult mean, and accuracy did not predict change across all models (ρ = .05; within OpenAI, ρ = −.83; Table A1). '
     'Change was not an artefact of five requests (pairwise measure, ρ = .98) or uniform noise: OpenAI models changed more on items that Anthropic models found hard (ρ = −.43, P = .008; reverse direction ρ = −.07). '
     'A near-human score thus does not show whether a model would label a face the same way again.'),
]
b12.RES_AFTER_FIG[:] = [
    ('Errors were systematic. ',
     'In 59% of cells with a wrong answer, all five answers gave the same wrong word. '
     'Two models that both erred on an item chose the same wrong word 58% of the time, against 33% when wrong words were shuffled within each model (one-sided P = .0005), and more often within than between developers (67% vs 52%, one-sided P = .0005). '
     'Related models thus share misreadings, extending a single-model finding (Strachan et al. 2026).'),
    ('Many items lacked a consensus answer. ',
     'Under the human retention rule, 11 of 36 items would be excluded (9 or 10 within each developer; Appendix B), all because one foil drew over 25%, against 2–4 per large adult sample (Higgins et al. 2025) and nearly a quarter in a representative US sample (Higgins et al. 2023). '
     'On three items one foil outdrew the target (item 35, ‘nervous’: 9% vs 59%). '
     'Four of the five items that fail repeatedly in adults also failed in models (items 10, 17, 19, 25; 1.5 expected, one-sided P = .023). '
     'Many failures were developer-specific: on 7 of the 11 items, developers’ accuracy differed by over 40 points (item 33, ‘concerned’: OpenAI 100%, Anthropic 30%).'),
]

# ---------------------------------------------------------------- Discussion: answer, alternatives, interpretation, tests
m.FULL['A near-human average can thus support'] = (
    'Do LLMs read mental states consistently? Their scores do; their item answers do not, even among models with near-adult scores. '
    'Totals are steadier than single answers in people too, but similar totals hid very different answer change and items without consensus. '
    'Alternative accounts explain this only in part. '
    'Sampling noise at default settings may contribute, but pure noise would not concentrate on items other models find hard. '
    'Retrieval of the public key would predict repeated correct answers, not repeated, shared wrong ones. '
    'Item ambiguity can account for failures shared with people, not model-specific ones or developer splits.')

m.DISC2 = ('Psychologically, models resemble respondents who construct answers anew at each request (Zaller and Feldman 1992), yet share stable biases. '
  'If mental-state knowledge is built partly through language, as mothers’ mental-state talk predicts children’s later ToM (Ruffman, Slade, and Crowe 2002), models trained on overlapping text may learn shared word–face associations that are right on average but not applied consistently; their errors are informative, not mere noise. '
  'Near-human scores therefore invite, but do not by themselves justify, the attribution of human-like mental-state reading; an average can create that impression. '
  'As task success need not show mental-state attribution in animals (Heyes 1998), similar scores indicate a human-like ability only if the test measures the same construct in models and people (Demszky et al. 2023; Li et al. 2026).')

DISC3 = ('These accounts can be tested directly: a fixed-temperature replication would separate sampling from model behaviour, item-level human response data would show whether models and people prefer the same wrong words, and new photographs would remove any dependence on public materials.')

m.CONCL = ('In sum, for psychological research applying human tests to LLMs, these results suggest reporting item-level consistency alongside scores, checking items against the test’s own criteria, and treating same-developer models as related respondents. '
  'Fixed-temperature runs, human item-level data and new photographs would test these accounts.')

# ---------------------------------------------------------------- Appendix B: item patterns behind the Results examples
m.EDITS.append(('Item level: with all models pooled', [
    ('Item 23 passed in models (target .79, top foil .21).',
     'Item 23 passed in models (target .79, top foil .21). Item patterns (script provided with the code): one foil drew more answers than the target on items 35 (.09 vs .59), 2 (.41 vs .46) and 10 (.44 vs .47); developers’ accuracy differed by more than 40 points on items 8, 10, 17, 20, 25, 27 and 33.'),
]))

m.EDITS[:] = [e for e in m.EDITS if not e[0].startswith('Figure 1: Accuracy and answer change on the RMET')]
m.FULL['Figure 1: Accuracy and answer change on the RMET'] = (
    'Figure 1: Accuracy and answer change for 21 LLMs, averaged over conditions; band: adult mean ± 1 SD (Baron-Cohen et al. 2001).')

_b12_restructure = b12.restructure


def restructure(R):
    _b12_restructure(R)
    # third Discussion paragraph after the second
    d2 = R.find_para('Psychologically, models resemble respondents')
    # Conclusion folded into the Discussion (its heading is removed)
    delete_paragraph(R, R.find_para('Conclusion'))
    # the closing paragraph takes the indented body style (a paragraph-property change; not tracked)
    cp = R.find_para('In sum, for psychological research')
    from redline_engine import q
    st = cp.find(q('pPr')).find(q('pStyle'))
    st.set(q('val'), 'Text-Indent')
    # Introduction P2 removed (its two sources are developed in the Discussion)
    delete_paragraph(R, R.find_para('In children, ToM is shaped'))


b12.restructure = restructure
b12._R.ALIAS['Whether LLMs read mental states consistently'] = 'Do LLMs read mental states consistently?'

if __name__ == '__main__':
    b12.main(sys.argv[1], sys.argv[2])
