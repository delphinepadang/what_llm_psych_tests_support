#!/usr/bin/env python3
"""v12: overlap between items failing the RMET retention rule in model responses
and items that failed the consensus criteria in multiple large human datasets
(Higgins, Savalei, Polito & Ross 2025, Assessment 33(2): 204-220; Results:
items 10, 17, 19, 23, 25). Reads outputs/tom4ai_items.csv. Standard library only.
Run from MS_AAI_ToM: python3 ToM4AI_AAAI27/tom4ai_higgins_overlap.py
"""
import csv, os
from math import comb
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, 'outputs', 'tom4ai_items.csv'))))
fail = sorted(int(r['item_number']) for r in rows if r['fails'] == 'TRUE')
foil = sorted(int(r['item_number']) for r in rows if float(r['max_foil_share']) > .25)
human = [10, 17, 19, 23, 25]
N, K, n = len(rows), len(fail), len(human)
k = len(set(fail) & set(human))
p = sum(comb(K, i) * comb(N - K, n - i) for i in range(k, min(K, n) + 1)) / comb(N, n)
print(f'Items failing in model responses (K = {K} of N = {N}): {fail}')
print(f'Of these, failing the single-foil criterion (foil > 25%): {len(foil)} -> {foil}')
print(f'Human repeat-failing items (Higgins et al. 2025): {human}')
print(f'Overlap: {k} ({sorted(set(fail) & set(human))}); expected by chance {n*K/N:.2f}; one-sided hypergeometric P = {p:.3f}')
for r in rows:
    if int(r['item_number']) in set(human) - set(fail):
        print(f"Item {r['item_number']} passes in models: target {float(r['target_share']):.2f}, top foil {float(r['max_foil_share']):.2f}")
