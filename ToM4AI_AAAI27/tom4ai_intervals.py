#!/usr/bin/env python3
"""v16: bootstrap 95% intervals over models for the headline error statistics.

Reads Results/RMET_Results_20260912.csv with the same rules as tom4ai_extra_stats.py
(models with more than 50% API failures excluded; empty answers missing).
  S1  Stable errors: share of model-item-condition cells with any wrong answer in which every
      scored answer was the same wrong word (paper: 59%).
  S2  Shared wrong words: probability that two models that both erred on an item-condition chose
      the same wrong word (paper: .58), and same- vs different-developer pairs (.67 vs .52).
Intervals: percentile bootstrap, resampling models with replacement (2,000 resamples); a pair
made of two copies of the same model is skipped, so a model is never compared with itself.
Standard-library Python 3. Run from MS_AAI_ToM: python3 ToM4AI_AAAI27/tom4ai_intervals.py
"""
import csv, os, random, re, statistics
from collections import defaultdict
from itertools import combinations

SEED, B = 20261126, 2000
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
raw = os.path.join(root, 'Results', 'RMET_Results_20260912.csv')
rows = list(csv.DictReader(open(raw, newline='', encoding='utf-8-sig')))
nz = lambda s: (s or '').strip().lower()
fails = defaultdict(lambda: [0, 0])
for r in rows:
    fails[r['model_label']][0] += nz(r.get('parse_error')) == 'api_error'
    fails[r['model_label']][1] += 1
drop = {m for m, (a, t) in fails.items() if a / t > .5}
data = [r for r in rows if r['model_label'] not in drop and nz(r['choice']) not in ('', 'na', 'nan')]
models = sorted({r['model_label'] for r in data})
dev = {}
for r in data:
    s = re.sub(r'^(azure|databricks)-', '', r['model_label'])
    dev[r['model_label']] = ('OpenAI' if s.startswith('gpt') else 'Anthropic' if s.startswith('claude')
                             else 'Google' if s.startswith('gemma') else 'Meta')
foils = {}
for r in data:
    t = nz(r['correct_answer'])
    foils.setdefault(r['question_id'], [o for o in (nz(x) for x in r['options'].split(',')) if o != t])

cell = defaultdict(list)  # (model, item, cond) -> answers
for r in data:
    cell[(r['model_label'], r['question_id'], nz(r['definitions_shown']))].append((nz(r['choice']), nz(r['correct_answer'])))

def stable_counts(m):
    n_err = n_stab = 0
    for (mm, it, c), ans in cell.items():
        if mm != m:
            continue
        wrong = [a for a, t in ans if a != t]
        if wrong:
            n_err += 1
            n_stab += len(set(a for a, _ in ans)) == 1
    return n_err, n_stab
stab = {m: stable_counts(m) for m in models}

q = {}  # (model, unit) -> shares of wrong answers on the three foils
for (m, it, c), ans in cell.items():
    wrong = [a for a, t in ans if a != t]
    if wrong:
        q[(m, (it, c))] = [sum(a == f for a in wrong) / len(wrong) for f in foils[it]]
units = sorted({u for (_, u) in q})

def shared(sample):
    num = defaultdict(float); den = defaultdict(int)
    for i, j in combinations(range(len(sample)), 2):
        a, b = sample[i], sample[j]
        if a == b:
            continue
        cls = 'same' if dev[a] == dev[b] else 'diff'
        for u in units:
            qa, qb = q.get((a, u)), q.get((b, u))
            if qa is None or qb is None:
                continue
            s = qa[0] * qb[0] + qa[1] * qb[1] + qa[2] * qb[2]
            num['all'] += s; den['all'] += 1; num[cls] += s; den[cls] += 1
    return {k: num[k] / den[k] for k in den}

def stable(sample):
    e = sum(stab[m][0] for m in sample); s = sum(stab[m][1] for m in sample)
    return s / e

def ci(v):
    v = sorted(v); return v[int(.025 * (len(v) - 1))], v[int(.975 * (len(v) - 1))]

obs_st = stable(models); obs_sh = shared(models)
rng = random.Random(SEED)
bst, ball, bgap = [], [], []
for _ in range(B):
    smp = [rng.choice(models) for _ in models]
    bst.append(stable(smp))
    sh = shared(smp)
    ball.append(sh['all'])
    if 'same' in sh and 'diff' in sh:
        bgap.append(sh['same'] - sh['diff'])
lines = [
    f'Models: {len(models)} (excluded: {", ".join(sorted(drop)) or "none"}); seed {SEED}; {B} bootstrap resamples of models',
    f'S1  Stable errors: {obs_st:.3f} of {sum(v[0] for v in stab.values())} cells with a wrong answer (check: .591); 95% CI {ci(bst)[0]:.3f} to {ci(bst)[1]:.3f}',
    f'S2  Shared wrong words, all pairs: {obs_sh["all"]:.3f} (check: .58); 95% CI {ci(ball)[0]:.3f} to {ci(ball)[1]:.3f}',
    f'    Same developer {obs_sh["same"]:.3f} (check: .67), different developers {obs_sh["diff"]:.3f} (check: .52); difference {obs_sh["same"] - obs_sh["diff"]:.3f}, 95% CI {ci(bgap)[0]:.3f} to {ci(bgap)[1]:.3f}',
]
print('\n'.join(lines))
out = os.path.join(here, 'outputs', 'tom4ai_intervals_results.txt')
open(out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('Written:', out)
