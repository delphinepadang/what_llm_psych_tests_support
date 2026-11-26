#!/usr/bin/env python3
"""v16: built on v15 (same base: the v7 tracked docx), one v1 -> v16 redline. No new model runs.
 1. Introduction gap: no exhaustive claim ("seldom", cf. Strachan et al. 2026).
 2. Results R2: the five-request check is attributed to Appendix B, separately from the noise test.
 3. Method Stage 5: unadjusted P values and bootstrap intervals over models stated.
 4. Results: 95% bootstrap intervals over models for stable errors (59%, 48-70), shared wrong words
    (58%, 52-65), the developer gap (15 points, 4-25) and the number of failing items (11, 9-15);
    sharing graded by relatedness (same family 70%); definitions condition used as a control
    (accuracy 74.2% vs 74.1%).
 5. Appendix B: model-family gradient with permutation tests, bootstrap of failing items,
    first-request effect and the June-September comparison (HSSC Supplementary).
Sources: outputs/tom4ai_intervals_results.txt, outputs/tom4ai_extra_stats_results.txt (E2, E3),
HSSC Supplementary Notes.
Usage: python3 build_v16.py v7_tracked.docx out_tracked.docx
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_v15 as b15
import build_v12 as b12
import build_v10 as m
_sub = b15._sub

# 1. Introduction gap
k = 'LLMs have performed at or above human levels'
m.FULL[k] = _sub(m.FULL[k],
    'which count correct answers but not whether answers recur, except for one model’s errors (Strachan et al. 2026).',
    'which count correct answers; whether answers recur is seldom examined (cf. Strachan et al. 2026, for one model’s errors).')

# 2. Results R2
h, t = b12.RES_AFTER_FIG[0]
b12.RES_AFTER_FIG[0] = (h, _sub(t, 'Change was neither an artefact of five requests nor uniform noise:',
                                'Change was not an artefact of five requests (Appendix B) or uniform noise:'))

# 3. Method Stage 5
h, t = b12.METHOD[4]
t = _sub(t, 'and permutation and hypergeometric tests, as models are not a random sample.',
            'permutation and hypergeometric tests, and bootstrap intervals over models, as models are not a random sample.')
t = _sub(t, 'Analyses were exploratory; tests were two-sided unless stated.',
            'Analyses were exploratory; P values are unadjusted and two-sided unless stated.')
b12.METHOD[4] = (h, t)

# 4. Results R3 (errors) and R4 (items)
h, t = b12.RES_AFTER_FIG[1]
b12.RES_AFTER_FIG[1] = (h,
    'In 59% of cells with a wrong answer (95% CI 48–70%), all five answers gave the same wrong word. '
    'Two models that both erred on an item chose the same wrong word 58% of the time (95% CI 52–65%), against 33% by chance (one-sided permutation P = .0005), '
    'more often within than between developers (67% vs 52%; gap 95% CI 4–25 points) and most within a family (70%; Appendix B). '
    'Definitions left accuracy unchanged (74.2% vs 74.1%): errors were not mainly vocabulary gaps.')
h, t = b12.RES_AFTER_FIG[2]
b12.RES_AFTER_FIG[2] = (h, _sub(_sub(t, '(9–10 per developer; Appendix B)', '(95% CI 9–15 over models; 9–10 per developer)'), 'On three items one foil outdrew the target (item 35, ‘nervous’: 9% vs 59%). ', ''))

# 5. Appendix B
m.EDITS.append(('Item level: with all models pooled', [
    ('Item 23 passed in models (target .79, top foil .21).',
     'Item 23 passed in models (target .79, top foil .21). Bootstrap over models (2,000 resamples): 11 failing items (95% interval 9 to 15); 6 items failed in at least 95% of resamples. '
     'Shared wrong words by relatedness: same model family .70, same developer but other family .63, different developers .52 (family vs other family, one-sided permutation P = .009; other family vs different developers, P = .0005). '
     'Bootstrap 95% CIs over models (2,000 resamples, a model never paired with itself): stable errors .48 to .70; shared wrong words .52 to .65; same minus different developer .04 to .25. '
     'Order and time: the first request for an item was 1.1 percentage points less often correct than later ones (P = .015), so runs are not fully exchangeable; '
     'for 17 models also tested in June 2026, mean accuracy changed by 1.1 points by September (P = .14).'),
]))

# Introduction: shorter lead-in and comparison sentence
k = 'An average score cannot show how a model answers'
m.FULL[k] = _sub(m.FULL[k], 'Human psychology suggests two possibilities. If mental-state understanding', 'Two accounts apply. If mental-state understanding')
b12._R.ALIAS['In children, ToM, broadly'] = 'Two accounts apply.'
m.INTRO3 = 'We compare scores with item answers, model responses with the human item criteria and item data, and errors within and across models.'

m.CONCL = ('In sum, psychological research with LLMs could report item-level consistency with scores, check items against the test’s criteria and treat same-developer models as related respondents. '
  'Fixed-temperature runs, human item data and new photographs would test both accounts.')

import build_v13 as b13
from redline_engine import delete_paragraph, q


def restructure(R):
    b13._b12_restructure(R)
    delete_paragraph(R, R.find_para('Conclusion'))
    cp = R.find_para('In sum, psychological research')
    cp.find(q('pPr')).find(q('pStyle')).set(q('val'), 'Text-Indent')


b12.restructure = restructure

h, t = b12.RES_AFTER_FIG[0]
b12.RES_AFTER_FIG[0] = (h, _sub(t, '(ρ = −.43, P = .008; Appendix B)', '(ρ = −.43, P = .008)'))
m.DISC2 = _sub(m.DISC2, 'Both possibilities hold in part:', 'Both accounts hold in part:')

if __name__ == '__main__':
    b12.main(sys.argv[1], sys.argv[2])
