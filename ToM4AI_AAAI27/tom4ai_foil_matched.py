#!/usr/bin/env python3
"""v18: foil-controlled test of shared wrong words (same vs different developer).

Same data rules as tom4ai_intervals.py. For each item-condition unit, the agreement of two
models that both erred is the probability they chose the same wrong word (as in S2). The pooled
same/different comparison (.67 vs .52) can mix items, because same-developer pairs may fall on
different items. Here the comparison is made WITHIN each unit (only units with at least one
same-developer and one different-developer erring pair), then averaged over units, so each
item's foil popularity is held fixed. Null: developer labels permuted across models (group sizes
kept), which leaves every unit's answers unchanged. One-sided P = share of permutations with a
difference >= observed. Standard-library Python 3. Run from MS_AAI_ToM.
"""
import csv, os, random, re
from collections import defaultdict
from itertools import combinations

SEED, B = 20261201, 2000
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
rows = list(csv.DictReader(open(os.path.join(root, 'Results', 'RMET_Results_20260912.csv'), newline='', encoding='utf-8-sig')))
nz = lambda s: (s or '').strip().lower()
fails = defaultdict(lambda: [0, 0])
for r in rows:
    fails[r['model_label']][0] += nz(r.get('parse_error')) == 'api_error'; fails[r['model_label']][1] += 1
drop = {m for m, (a, t) in fails.items() if a / t > .5}
data = [r for r in rows if r['model_label'] not in drop and nz(r['choice']) not in ('', 'na', 'nan')]
models = sorted({r['model_label'] for r in data})
def devof(m):
    s = re.sub(r'^(azure|databricks)-', '', m)
    return 'OpenAI' if s.startswith('gpt') else 'Anthropic' if s.startswith('claude') else 'Google' if s.startswith('gemma') else 'Meta'
dev = {m: devof(m) for m in models}
foils = {}
for r in data:
    t = nz(r['correct_answer']); foils.setdefault(r['question_id'], [o for o in (nz(x) for x in r['options'].split(',')) if o != t])
cell = defaultdict(list)
for r in data:
    cell[(r['model_label'], r['question_id'], nz(r['definitions_shown']))].append((nz(r['choice']), nz(r['correct_answer'])))
q = {}
for (m, it, c), ans in cell.items():
    wrong = [a for a, t in ans if a != t]
    if wrong:
        q[(m, (it, c))] = [sum(a == f for a in wrong) / len(wrong) for f in foils[it]]
units = sorted({u for (_, u) in q})
byunit = {u: [m for m in models if (m, u) in q] for u in units}

def matched(d):
    diffs = []; ns = []
    for u in units:
        ms = byunit[u]; same = []; diff = []
        for a, b in combinations(ms, 2):
            qa, qb = q[(a, u)], q[(b, u)]
            s = sum(x * y for x, y in zip(qa, qb))
            (same if d[a] == d[b] else diff).append(s)
        if same and diff:
            diffs.append(sum(same) / len(same) - sum(diff) / len(diff)); ns.append(1)
    return sum(diffs) / len(diffs), len(diffs)

obs, n_units = matched(dev)
rng = random.Random(SEED); labels = [dev[m] for m in models]; ge = 0
for _ in range(B):
    rng.shuffle(labels); d = dict(zip(models, labels))
    if matched(d)[0] >= obs - 1e-12:
        ge += 1
p = (ge + 1) / (B + 1)
# bootstrap over units for an interval on the item-matched difference
diffs_u = []
for u in units:
    ms = byunit[u]; same = []; diff = []
    for a, b in combinations(ms, 2):
        s = sum(x * y for x, y in zip(q[(a, u)], q[(b, u)]))
        (same if dev[a] == dev[b] else diff).append(s)
    if same and diff:
        diffs_u.append(sum(same) / len(same) - sum(diff) / len(diff))
bs = []
for _ in range(B):
    smp = [rng.choice(diffs_u) for _ in diffs_u]; bs.append(sum(smp) / len(smp))
bs.sort(); lo, hi = bs[int(.025 * (B - 1))], bs[int(.975 * (B - 1))]
lines = [f'Models: {len(models)}; seed {SEED}; {B} permutations of developer labels; {B} bootstrap resamples of units',
         f'F1  Item-matched same- minus different-developer agreement on wrong words: {obs:.3f} over {n_units} item-condition units; 95% CI (units) {lo:.3f} to {hi:.3f}; one-sided permutation P = {p:.4f}']
print('\n'.join(lines))
open(os.path.join(here, 'outputs', 'tom4ai_foil_matched_results.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
