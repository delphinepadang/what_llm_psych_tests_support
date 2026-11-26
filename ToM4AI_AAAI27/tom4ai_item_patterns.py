#!/usr/bin/env python3
"""v13: concrete item-level patterns for the Results. Reads outputs/tom4ai_items.csv
(written by tom4ai_analyses.R). Standard library only.
Run from MS_AAI_ToM: python3 ToM4AI_AAAI27/tom4ai_item_patterns.py
Item numbers follow the standard RMET order (rmet-1 playful ... rmet-36 suspicious)."""
import csv, os
here = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(here, 'outputs', 'tom4ai_items.csv'))))
F = lambda r, k: float(r[k])
fail = [r for r in rows if r['fails'] == 'TRUE']
print('Items failing the retention rule:', sorted(int(r['item_number']) for r in fail))
over = [r for r in fail if F(r, 'max_foil_share') > F(r, 'target_share')]
print(f'Items on which one foil drew more answers than the target: {len(over)}')
for r in sorted(over, key=lambda r: F(r, 'target_share')):
    print(f"  item {r['item_number']}: target {F(r,'target_share'):.3f}, top foil {F(r,'max_foil_share'):.3f}")
print('Developer accuracy on each failing item (Anthropic vs OpenAI; mean over models, conditions, requests):')
for r in sorted(fail, key=lambda r: -abs(F(r,'acc_anthropic') - F(r,'acc_openai'))):
    print(f"  item {r['item_number']}: Anthropic {F(r,'acc_anthropic'):.3f}, OpenAI {F(r,'acc_openai'):.3f}, gap {abs(F(r,'acc_anthropic')-F(r,'acc_openai')):.3f}")
big = [r for r in fail if abs(F(r,'acc_anthropic') - F(r,'acc_openai')) > .40]
print(f'Failing items with a developer accuracy gap above 40 points: {len(big)} of {len(fail)} -> {sorted(int(r["item_number"]) for r in big)}')
