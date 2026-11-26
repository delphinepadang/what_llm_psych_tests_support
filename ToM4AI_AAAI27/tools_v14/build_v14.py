#!/usr/bin/env python3
"""v14: built on v13 (same base: the v7 tracked docx), one v1 -> v14 redline.
Abstract and Introduction rewritten to the pattern of the accepted ToM4AI 2026 papers:
abstract = context, gap, design with parameters, results with numbers, meaning;
Introduction = definition, what is known, the exact gap, human grounding with the prediction each
account makes, why the RMET fits, the question, numbered contributions with their headline results.
The Discussion now answers the two predictions set up in the Introduction (shorter, no repetition).
Usage: python3 build_v14.py v7_tracked.docx out_tracked.docx
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_v13 as b13
import build_v12 as b12
import build_v10 as m
from redline_engine import delete_paragraph, q

# ---------------------------------------------------------------- Abstract
m.FULL['This study investigated what a near-human'] = (
    'Large language models (LLMs) have scored at or above adult norms on the Reading the Mind in the Eyes Test (RMET), but a score cannot show whether a model answers the same face the same way again. '
    'In this psychological experiment, 21 LLMs answered the RMET’s 36 items five times each, in separate requests at default settings. '
    'Accuracy was close to a published adult mean (26.7 vs 26.2 of 36) and stable across runs, yet models changed answers on 1.4% to 33.3% of items, even at similar accuracy. '
    'Errors were systematic: models that both erred chose the same wrong word 58% of the time (33% by chance), and 11 items would have failed the human item-selection criteria, including four of the five that fail repeatedly in people. '
    'Near-human scores can thus mask inconsistent answers, which matters for claims that LLMs have theory of mind.')

# ---------------------------------------------------------------- Introduction
# P1: definition -> what is known -> the exact gap
m.FULL['LLMs have performed at or above human levels'] = (
    'Theory of mind (ToM), attributing mental states to oneself and others, was introduced in studies of chimpanzees (Premack and Woodruff 1978); LLMs are now studied with psychological experiments in a similar way (Binz and Schulz 2023). '
    'LLMs have matched or exceeded humans on some ToM tasks but not others (Strachan et al. 2024), and minor task changes can lower performance (reviewed by Ye et al. 2026). '
    'On the revised RMET (Baron-Cohen et al. 2001), GPT-4-class models have scored at or above adult norms (Elyoseph et al. 2024; Strachan et al. 2026). '
    'Such evidence rests on scores, which count correct answers but not whether answers recur.')

# P2: human grounding -> what each account predicts -> why the RMET -> the question
m.FULL['An average score cannot show how a model answers'] = (
    'Human psychology suggests two possibilities. '
    'If mental-state understanding is built partly through language, as mothers’ mental-state talk predicts children’s later ToM (Ruffman, Slade, and Crowe 2002), text-trained models could acquire stable word–face associations and give the same answer at every request, errors included. '
    'If answers are instead constructed from whatever is salient when asked (Zaller and Feldman 1992), they may change while averages hold. '
    'Because RMET items were kept only if adults converged on one answer (Baron-Cohen et al. 2001), model responses can be judged by the same criterion. '
    'We therefore ask: do LLMs read mental states consistently?')
b12._R.ALIAS['In children, ToM, broadly'] = 'Human psychology suggests two possibilities.'

# P3: numbered contributions with their headline results
m.INTRO3 = ('We compare (1) the consistency of scores and of item answers, (2) model responses with the human item-selection criteria and human item data, and (3) errors within and across models.')

b12.METHOD[1] = ('Stage 2: Models. ', b12.METHOD[1][1].replace('from four developers, covering widely used families. ', 'from four developers. '))
b12.METHOD[2] = ('Stage 3: Administration. ', b12.METHOD[2][1].replace('Each request held a one-line system message, the standard instruction, one photograph and its four words, asking for one word (Appendix A). ', 'Each request held a one-line system message, the standard instruction, one photograph and its four words (Appendix A). '))
b12.METHOD[5] = ('Stage 6: What the design can show. ',
     'Comparing items with people needs human item-level data, taken here from published samples (Higgins et al. 2025). '
     'Because the photographs and key are public, partial training exposure cannot be excluded. '
     'The RMET concerns recognising mental states from the eyes, not ToM as a whole (Oakley et al. 2016).')
assert 'covering' not in b12.METHOD[1][1] and 'asking for one word' not in b12.METHOD[2][1]
m.FULL['A near-human average can thus support'] = m.FULL['A near-human average can thus support'].replace(
    'Retrieval of the public key would predict repeated correct answers, not repeated, shared wrong ones. ',
    'Retrieval of the public key would predict near-perfect accuracy and repeated correct answers, not repeated, shared wrong ones. ')
assert 'not repeated, shared wrong ones. ' in m.FULL['A near-human average can thus support']

b12.RES_BEFORE_FIG[1] = ('Item answers were not. ', b12.RES_BEFORE_FIG[1][1].replace(
    'Change was not an artefact of five requests (pairwise measure, ρ = .98) or uniform noise: OpenAI models changed more on items that Anthropic models found hard (ρ = −.43, P = .008; reverse direction ρ = −.07). ',
    'Change was neither an artefact of five requests nor uniform noise: OpenAI models changed more on items that Anthropic models found hard (ρ = −.43, P = .008; Appendix B). '))
assert 'neither an artefact' in b12.RES_BEFORE_FIG[1][1]
b12.RES_AFTER_FIG[1] = ('Many items lacked a consensus answer. ', b12.RES_AFTER_FIG[1][1].replace(
    'and nearly a quarter in a representative US sample (Higgins et al. 2023). ', 'and nearly a quarter in a US sample (Higgins et al. 2023). '))
assert 'in a US sample' in b12.RES_AFTER_FIG[1][1]
b12.METHOD[2] = ('Stage 3: Administration. ', b12.METHOD[2][1].replace(
    'Sampling settings stayed at provider defaults, as in everyday use, because fixed low values',
    'Sampling settings stayed at provider defaults (not recorded), as in everyday use, because fixed low values').replace(
    ' rather than set temperature to 0 (Demszky et al. 2023); defaults were not recorded.', ' rather than set temperature to 0 (Demszky et al. 2023).'))
assert 'defaults were not recorded' not in b12.METHOD[2][1]

# Figure 1 sits after the first Results paragraph, so it fits at the bottom of the left column of page 2
b12.RES_AFTER_FIG.insert(0, b12.RES_BEFORE_FIG.pop(1))
b12.RES_AFTER_FIG[0] = ('Item answers were not. ', b12.RES_AFTER_FIG[0][1].replace(
    'Models changed their answer on', 'Models changed answers on').replace('and accuracy did not predict change across all models', 'and accuracy did not predict change overall').replace(
    'A near-human score thus does not show whether a model would label a face the same way again.', 'A near-human score cannot show whether a model answers consistently.'))
assert 'score cannot show whether a model answers consistently' in b12.RES_AFTER_FIG[0][1]
assert len(b12.RES_BEFORE_FIG) == 1 and b12.RES_AFTER_FIG[0][0] == 'Item answers were not. '

# Shorter wording where a paragraph ends on a short line
b12.RES_AFTER_FIG[1] = ('Errors were systematic. ', b12.RES_AFTER_FIG[1][1].replace(
    'against 33% when wrong words were shuffled within each model (one-sided P = .0005)', 'against 33% by chance (one-sided permutation P = .0005)'))
assert 'permutation P' in b12.RES_AFTER_FIG[1][1]

m.FULL['Figure 1: Accuracy and answer change on the RMET'] = 'Figure 1: Accuracy and answer change for 21 LLMs, averaged over conditions; band: adult mean ± 1 SD.'
m.FIG_SCALE = 0.88

b12.RES_AFTER_FIG[2] = ('Many items lacked a consensus answer. ', b12.RES_AFTER_FIG[2][1].replace(
    'also failed in models (items 10, 17, 19, 25; 1.5 expected, one-sided P = .023). ', 'also failed in models (1.5 expected, one-sided P = .023; Appendix B). '))
assert 'Appendix B). ' in b12.RES_AFTER_FIG[2][1]

b12.METHOD[1] = ('Stage 2: Models. ', b12.METHOD[1][1].replace('OpenAI 8, Anthropic 11, Google 1 and Meta 1 (Table A1).', 'OpenAI 8, Anthropic 11, Google 1, Meta 1 (Table A1).'))
b12.METHOD[2] = ('Stage 3: Administration. ', b12.METHOD[2][1].replace('Each request held a one-line system message,', 'Each request held a system message,').replace(
    'sample repeated responses rather than set temperature to 0', 'sample repeated responses, not set temperature to 0'))
b12.METHOD[5] = ('Stage 6: What the design can show. ', b12.METHOD[5][1].replace(
    'Comparing items with people needs human item-level data, taken here from published samples', 'Comparing items with people needs human item data, here from published samples'))
b12.RES_AFTER_FIG[2] = ('Many items lacked a consensus answer. ', b12.RES_AFTER_FIG[2][1].replace(
    '(9 or 10 within each developer; Appendix B)', '(9–10 per developer; Appendix B)').replace('on 7 of the 11 items,', 'on 7 of 11 items,').replace(
    'Under the human retention rule,', 'Under the retention rule,').replace('Four of the five items that fail repeatedly in adults', 'Four of five items failing repeatedly in the large samples').replace(
    '(1.5 expected, one-sided P = .023; Appendix B)', '(1.5 expected; one-sided P = .023)'))
assert 'Google 1, Meta 1' in b12.METHOD[1][1] and 'held a system message' in b12.METHOD[2][1] and 'human item data, here' in b12.METHOD[5][1] and '9–10 per developer' in b12.RES_AFTER_FIG[2][1]

m.CONCL = ('In sum, for psychological research applying human tests to LLMs, this suggests reporting item-level consistency with scores, checking items against the test’s own criteria and treating same-developer models as related respondents. '
  'Fixed-temperature runs, human item-level data and new photographs would test these accounts.')

m.FULL['A near-human average can thus support'] = m.FULL['A near-human average can thus support'].replace('Alternative accounts explain this only in part. ', '')
assert 'Alternative accounts' not in m.FULL['A near-human average can thus support']

# ---------------------------------------------------------------- Discussion P2: answers the two predictions of the Introduction
m.DISC2 = ('Both possibilities hold in part: errors repeat, as stable associations predict, yet answers change under stable averages, as constructed responding predicts; errors are informative, not noise. '
  'Near-human scores invite, but do not by themselves justify, the attribution of human-like mental-state reading; an average can create that impression. '
  'As with task success in animals (Heyes 1998), similar scores show a human-like ability only if the test measures the same construct in both (Demszky et al. 2023; Li et al. 2026).')


def restructure(R):
    b13._b12_restructure(R)
    delete_paragraph(R, R.find_para('Conclusion'))
    cp = R.find_para('In sum, for psychological research')
    cp.find(q('pPr')).find(q('pStyle')).set(q('val'), 'Text-Indent')
    # Introduction P2 is kept in v14 (rewritten above)


b12.restructure = restructure
b12._R.ALIAS['Whether LLMs read mental states consistently'] = 'Do LLMs read mental states consistently?'

if __name__ == '__main__':
    b12.main(sys.argv[1], sys.argv[2])
