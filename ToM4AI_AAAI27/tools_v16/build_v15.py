#!/usr/bin/env python3
"""v15: built on v14 (same base: the v7 tracked docx), one v1 -> v15 redline.
Fixes from the strict mark of v14:
 A. Discussion: sampling at default settings is consistent with change on hard items; the data rule out
    item-independent noise, not sampling.
 B. Introduction: the gap sentence credits Strachan et al. (2026) for one model's repeated errors.
 C. Method Stage 5: the hypergeometric test for item overlap is named.
 D. Method Stage 1: the retention rule is named where it is defined.
Usage: python3 build_v15.py v7_tracked.docx out_tracked.docx
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_v14  # noqa: F401  (applies v14 on top of v13 ... v10)
import build_v12 as b12
import build_v10 as m


def _sub(text, old, new):
    assert text.count(old) == 1, old[:60]
    return text.replace(old, new)


# A. Discussion P1
k = 'A near-human average can thus support'
m.FULL[k] = _sub(m.FULL[k],
    'Sampling noise at default settings may contribute, but pure noise would not concentrate on items other models find hard. ',
    'Sampling at default settings likely contributes, but change tracked items other models found hard, reflecting item ambiguity rather than item-independent noise. ')

# B. Introduction P1 gap
k = 'LLMs have performed at or above human levels'
m.FULL[k] = _sub(m.FULL[k],
    'Such evidence rests on scores, which count correct answers but not whether answers recur.',
    'Such evidence rests on scores, which count correct answers but not whether answers recur, except for one model’s errors (Strachan et al. 2026).')

# C. Method Stage 5
h, t = b12.METHOD[4]
b12.METHOD[4] = (h, _sub(t, 'and permutation tests, as models are not a random sample.',
                         'and permutation and hypergeometric tests, as models are not a random sample.'))

# D. Method Stage 1
h, t = b12.METHOD[0]

# space: three Method paragraphs ended on short lines
h, t = b12.METHOD[0]
b12.METHOD[0] = (h, _sub(t, 'three foils matched in emotional valence where possible.', 'three foils of similar valence where possible.'))
h, t = b12.METHOD[2]
b12.METHOD[2] = (h, _sub(_sub(t, 'Sampling settings stayed at provider defaults', 'Sampling settings were provider defaults'),
                         'sample repeated responses, not set temperature to 0', 'sample repeated responses, not use temperature 0'))
h, t = b12.METHOD[4]
b12.METHOD[4] = (h, _sub(_sub(t, 'an intraclass correlation for stability (Shrout', 'an intraclass correlation (Shrout'),
                         'Analyses were exploratory; tests are two-sided unless stated.', 'Analyses were exploratory; tests were two-sided unless stated.'))

h, t = b12.METHOD[0]
b12.METHOD[0] = (h, _sub(t, 'Items were kept only if, among 225 adults,', 'Its retention rule kept an item only if, among 225 adults,'))
h, t = b12.METHOD[2]
b12.METHOD[2] = (h, _sub(t, '(median 14 s, first to last)', '(over a median 14 s)'))
h, t = b12.METHOD[4]
b12.METHOD[4] = (h, _sub(t, 'We report a Welch 95% CI for the difference and an equivalence test', 'We report a Welch 95% CI and an equivalence test'))

h, t = b12.RES_AFTER_FIG[1]
b12.RES_AFTER_FIG[1] = (h, _sub(t, 'Related models thus share misreadings, extending a single-model finding (Strachan et al. 2026).',
                                'Related models thus share misreadings.'))

k = 'A near-human average can thus support'
m.FULL[k] = _sub(_sub(_sub(m.FULL[k],
    'reflecting item ambiguity rather than item-independent noise. ', 'reflecting item ambiguity, not item-independent noise. '),
    'similar totals hid very different answer change', 'similar totals hid different answer change'),
    'Item ambiguity can account for failures shared with people,', 'Item ambiguity can explain failures shared with people,')

if __name__ == '__main__':
    b12.main(sys.argv[1], sys.argv[2])
