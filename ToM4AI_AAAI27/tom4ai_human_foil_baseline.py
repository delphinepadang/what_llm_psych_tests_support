#!/usr/bin/env python3
"""v20: human foil-choice baseline for shared wrong words.

Observed (as in tom4ai_foil_matched.py / S2): for every pair of models that both erred in an
item-condition unit, the probability that they chose the same wrong word = sum_f qa_f * qb_f, where
q is each model's share of wrong answers on foil f; pooled over all erring pairs (= .58).
Baseline: replace each pair's value by sum_f h_f^2, where h is the share of each foil among
HUMAN wrong answers on that item, i.e. the agreement expected if both models chose wrong words
as often as people do. Pairs are weighted exactly as in the observed value.

Human data: per-response RMET data posted by Higgins et al. (2025) on OSF (osf.io/cyt6m,
folder 'Data for calculating item level response percentages'):
  Dodell-Feder et al. (n = 9,267; primary) and Kidd & Castano (n = 1,112; check, item 3 excluded
  because its response codes follow a different option order). Counts are by option position
  (1-4) in the standard RMET order, which matches the 'options' order in our data (checked: the
  most chosen Dodell-Feder option is the target on every item).
Interval: bootstrap over the 36 items (2,000 resamples, seed 20261201). Standard-library Python 3.
"""
import csv, os, random, re
from collections import defaultdict
from itertools import combinations

DOD = [[6199,707,2133,228],[630,7125,325,1187],[154,404,8036,673],[135,6765,902,1465],[656,866,7674,71],[272,7223,1621,151],[368,1709,6199,991],[8017,601,500,149],[632,579,214,7842],[5723,1999,987,558],[401,1241,6899,726],[936,345,7717,269],[716,6813,319,1419],[1042,472,194,7559],[6887,521,954,905],[578,6638,372,1679],[5394,2359,987,527],[6363,1051,677,1176],[834,1746,794,5893],[501,8088,653,25],[1204,7422,590,51],[6891,96,413,1867],[572,695,5642,2358],[6648,1138,274,1207],[655,1816,800,5996],[620,591,6828,1228],[114,6959,1245,949],[6469,262,1323,1213],[1681,297,1815,5474],[293,8066,578,330],[1034,5486,816,1931],[7332,467,990,478],[504,1923,271,6569],[443,1639,6578,607],[816,6986,670,795],[131,203,8149,784]]
KID = [[978,47,68,19],[256,805,5,46],[73,714,124,201],[57,829,113,113],[52,40,1017,3],[34,739,297,42],[30,217,817,48],[959,88,39,26],[222,58,61,771],[583,387,74,68],[73,42,971,26],[86,27,967,32],[41,910,20,141],[192,22,75,823],[866,38,63,145],[56,833,67,156],[739,246,90,37],[757,121,32,202],[92,291,113,616],[168,832,108,4],[125,905,77,5],[849,13,41,209],[78,151,575,308],[766,219,24,103],[89,243,98,682],[61,128,772,151],[11,873,157,71],[914,21,118,59],[218,16,252,626],[14,904,134,60],[81,749,140,142],[873,36,103,100],[66,209,51,786],[29,172,882,29],[120,755,130,107],[13,30,1007,62]]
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
opts, tpos = {}, {}
for r in data:
    it = r['question_id']
    if it not in opts:
        o = [nz(x) for x in r['options'].split(',')]; opts[it] = o; tpos[it] = o.index(nz(r['correct_answer']))
num = lambda it: int(it.split('-')[-1])
# check coding: Dodell-Feder modal option = target position
bad = [it for it in opts if max(range(4), key=lambda k: DOD[num(it)-1][k]) != tpos[it]]
foils = {it: [o for k, o in enumerate(opts[it]) if k != tpos[it]] for it in opts}
def hshare(C, it):
    c = C[num(it)-1]; w = [c[k] for k in range(4) if k != tpos[it]]; W = sum(w); return [x / W for x in w]
H = {it: hshare(DOD, it) for it in opts}
HK = {it: hshare(KID, it) for it in opts if num(it) != 3}
cell = defaultdict(list)
for r in data:
    cell[(r['model_label'], r['question_id'], nz(r['definitions_shown']))].append((nz(r['choice']), nz(r['correct_answer'])))
q = {}
for (m, it, c), ans in cell.items():
    wrong = [a for a, t in ans if a != t]
    if wrong:
        q[(m, (it, c))] = [sum(a == f for a in wrong) / len(wrong) for f in foils[it]]
units = sorted({u for (_, u) in q}); byunit = {u: [m for m in models if (m, u) in q] for u in units}
pairs = defaultdict(list)  # item -> list of (observed, baseline)
for u in units:
    it = u[0]; ssq = sum(x * x for x in H[it]); ssqk = sum(x * x for x in HK[it]) if it in HK else None
    for a, b in combinations(byunit[u], 2):
        pairs[it].append((sum(x * y for x, y in zip(q[(a, u)], q[(b, u)])), ssq, ssqk))
allp = [p for v in pairs.values() for p in v]
obs = sum(p[0] for p in allp) / len(allp); base = sum(p[1] for p in allp) / len(allp)
kp = [p for p in allp if p[2] is not None]
obs_k = sum(p[0] for p in kp) / len(kp); base_k = sum(p[2] for p in kp) / len(kp)
eq = 1 / 3
items = sorted(pairs); rng = random.Random(SEED); bs = []
for _ in range(B):
    smp = [p for it in (rng.choice(items) for _ in items) for p in pairs[it]]
    bs.append(sum(p[0] - p[1] for p in smp) / len(smp))
bs.sort(); lo, hi = bs[int(.025 * (B - 1))], bs[int(.975 * (B - 1))]
pboot = (sum(d <= 0 for d in bs) + 1) / (B + 1)
mean_item_ssq = sum(sum(x * x for x in H[it]) for it in opts) / len(opts)
lines = [f'Models: {len(models)}; erring pairs: {len(allp)} over {len(units)} item-condition units, {len(items)} items',
 f'Coding check (Dodell-Feder modal option != target): {bad or "none"}',
 f'H1  Observed shared wrong words: {obs:.3f}',
 f'H2  Expected if both models chose wrong words like people (Dodell-Feder, n = 9,267): {base:.3f} (equal foils: {eq:.3f}); mean over items, unweighted: {mean_item_ssq:.3f}',
 f'H3  Observed minus human baseline: {obs-base:.3f}; 95% CI (bootstrap over items) {lo:.3f} to {hi:.3f}; one-sided bootstrap P (difference <= 0) = {pboot:.4f}',
 f'H4  Check with Kidd & Castano (n = 1,112; item 3 excluded): observed {obs_k:.3f}, baseline {base_k:.3f}']
print('\n'.join(lines))
open(os.path.join(here, 'outputs', 'tom4ai_human_foil_baseline_results.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
