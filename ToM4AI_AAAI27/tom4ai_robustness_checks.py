#!/usr/bin/env python3
"""Robustness checks for the ToM4AI (AAAI-27) extended abstract, v27 (Appendices A and B).

Run from the project root (the folder that contains Results/ and ToM4AI_AAAI27/):
    python3 ToM4AI_AAAI27/tom4ai_robustness_checks.py
Standard-library Python 3 only. Deterministic (no resampling), so no seed is needed.

Parts
  R1  Answer change within each serving platform (Azure: OpenAI; Databricks: all others).
  R2  Shared wrong words by developer and platform: same developer; different developers on the
      same platform (Databricks: Anthropic, Google, Meta); different developers on different
      platforms. Same statistic as tom4ai_extra_stats.py (E3).
  R3  Main results without the Google and Meta models (n = 19).
  R4  Match between the archived administration code (Notebooks/LLM Benchmarks - Images.ipynb)
      and the September raw file: columns, items, word order, key, error labels; and the form of
      every parsable raw response.
  R5  Time over which the five requests for an item were sent (from the raw timestamps).
All analyses are exploratory and not preregistered.
"""
import csv, json, os, re, sys
from collections import defaultdict
from itertools import combinations

root = os.getcwd() if os.path.isdir("Results") else os.path.dirname(os.getcwd())
RAW = os.path.join("Results", "RMET_Results_20260912.csv")
NB = os.path.join("Notebooks", "LLM Benchmarks - Images.ipynb")
OUT = os.path.join("ToM4AI_AAAI27", "outputs", "tom4ai_robustness_checks_results.txt")
HIGGINS_REPEAT_FAIL = {10, 17, 19, 23, 25}   # Higgins et al. 2026
os.chdir(root)
lines = []
def say(s=""):
    print(s); lines.append(s)

nz = lambda s: (s or "").strip().lower()
with open(RAW, newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
header = list(rows[0].keys())
fails = defaultdict(lambda: [0, 0])
for r in rows:
    fails[r["model_label"]][0] += nz(r["parse_error"]) == "api_error"; fails[r["model_label"]][1] += 1
drop = {m for m, (a, t) in fails.items() if a / t > 0.5}
data = [r for r in rows if r["model_label"] not in drop and nz(r["choice"]) not in ("", "na", "nan")]
def dev(m):
    s = re.sub(r"^(azure|databricks)-", "", m)
    return "OpenAI" if s.startswith("gpt") else "Anthropic" if s.startswith("claude") else "Google" if s.startswith("gemma") else "Meta"
plat = lambda m: "Azure" if m.startswith("azure-") else "Databricks"
for r in data:
    r["_c"] = nz(r["choice"]); r["_t"] = nz(r["correct_answer"]); r["_u"] = (r["question_id"], nz(r["definitions_shown"]))
models = sorted({r["model_label"] for r in data})
opts, tgt = {}, {}
for r in data:
    opts.setdefault(r["question_id"], [nz(o) for o in r["options"].split(",")]); tgt[r["question_id"]] = r["_t"]
foils = {i: [o for o in opts[i] if o != tgt[i]] for i in opts}
units = sorted({r["_u"] for r in data})
say(f"Raw file: {RAW}; models after exclusions: {len(models)} (excluded: {', '.join(sorted(drop))}); scored answers: {len(data)}")
say()

# cells
cells = defaultdict(list)
for r in data:
    cells[(r["model_label"], r["_u"])].append(r["_c"])
chg = defaultdict(list); stab = defaultdict(lambda: [0, 0])
for (m, u), a in cells.items():
    chg[m].append(len(set(a)) > 1)
    if any(x != tgt[u[0]] for x in a):
        stab[m][1] += 1; stab[m][0] += len(set(a)) == 1
change = {m: 100 * sum(v) / len(v) for m, v in chg.items()}

# shared wrong words (as E3)
tmp = defaultdict(lambda: defaultdict(int))
for r in data:
    if r["_c"] != r["_t"]:
        tmp[(r["model_label"], r["_u"])][r["_c"]] += 1
q = {k: [d.get(o, 0) / sum(d.values()) for o in foils[k[1][0]]] for k, d in tmp.items()}
def shared(ms, cls):
    num = defaultdict(float); den = defaultdict(int)
    for a, b in combinations(ms, 2):
        c = cls(a, b)
        if c is None:
            continue
        for u in units:
            qa, qb = q.get((a, u)), q.get((b, u))
            if qa is None or qb is None:
                continue
            s = sum(x * y for x, y in zip(qa, qb)); num[c] += s; den[c] += 1
            num["all"] += s; den["all"] += 1
    return {c: (num[c] / den[c], den[c]) for c in den}

# retention rule
cnt = defaultdict(lambda: defaultdict(int))
for r in data:
    cnt[(r["model_label"], r["question_id"], r["_u"][1])][r["_c"]] += 1
def failing(ms):
    out = []
    for it in opts:
        cs = [{o: c / sum(d.values()) for o, c in d.items()} for (m, i, c), d in cnt.items() if m in ms and i == it]
        sh = lambda o: sum(p.get(o, 0) for p in cs) / len(cs)
        if sh(tgt[it]) < .50 or max(sh(o) for o in foils[it]) > .25:
            out.append(int(re.sub(r"\D", "", it)))
    return sorted(out)

say("R1  Answer change (% of item-condition cells with more than one answer), within platform")
for p in ("Azure", "Databricks"):
    v = sorted((change[m], m) for m in models if plat(m) == p)
    say(f"    {p} ({len(v)} models): {v[0][0]:.1f}% ({v[0][1]}) to {v[-1][0]:.1f}% ({v[-1][1]})")
    say("      " + "; ".join(f"{m} {c:.1f}" for c, m in v))
say()

def cls(a, b):
    if dev(a) == dev(b):
        return "same developer"
    return "different developers, same platform" if plat(a) == plat(b) else "different developers, different platforms"
s = shared(models, cls)
say("R2  P(same wrong word | both models erred), by developer and platform (21 models)")
for c in ("all", "same developer", "different developers, same platform", "different developers, different platforms"):
    say(f"    {c}: {s[c][0]:.3f} ({s[c][1]} model-pair x item-condition units)")
same_plat_pairs = [(a, b) for a, b in combinations(models, 2) if dev(a) != dev(b) and plat(a) == plat(b)]
say(f"    same-platform, different-developer pairs: {len(same_plat_pairs)}, all on Databricks, each involving Gemma 3 12B or Llama 4 Maverick")
say()

m19 = [m for m in models if dev(m) in ("OpenAI", "Anthropic")]
st19 = sum(stab[m][0] for m in m19) / sum(stab[m][1] for m in m19)
st21 = sum(stab[m][0] for m in models) / sum(stab[m][1] for m in models)
f19, f21 = failing(m19), failing(models)
say("R3  Without the Google and Meta models (n = 19); all 21 models in brackets")
say(f"    answer change: {min(change[m] for m in m19):.1f}% to {max(change[m] for m in m19):.1f}% "
    f"[{min(change.values()):.1f}% to {max(change.values()):.1f}%]")
say(f"    stable errors (all five answers the same wrong word): {100*st19:.3f}% of cells with a wrong answer [{100*st21:.3f}%]")
say(f"    shared wrong words: {shared(m19, lambda a, b: 'x')['all'][0]:.3f} [{s['all'][0]:.3f}]")
say(f"    items failing the retention rule: {len(f19)} {f19} [{len(f21)} {f21}]")
say(f"    of the five items failing repeatedly in people (10, 17, 19, 23, 25), failing in models: "
    f"{len(HIGGINS_REPEAT_FAIL & set(f19))} [{len(HIGGINS_REPEAT_FAIL & set(f21))}]")
say()

say("R4  Archived administration code against the September raw file")
nb = json.load(open(NB, encoding="utf-8"))
src = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
i = src.find("rows.append({"); j = src.find("})", i)
nb_cols = re.findall(r'"(\w+)":', src[i:j])
say(f"    notebook: {NB}")
say(f"    columns written by the notebook, in order: {nb_cols}")
say(f"    columns of the raw file, in order:         {header}")
say(f"    identical: {nb_cols == header}")
qs = re.findall(r'\{"id": "(rmet-\d+)",\s*"image": "([^"]+)",\s*"options": \[([^\]]+)\],\s*"correct": "([^"]+)"\}', src)
nbq = {a: (b, ", ".join(x.strip().strip('"') for x in c.split(",")), d) for a, b, c, d in qs}
rawq = {r["question_id"]: (r["image"], r["options"], r["correct_answer"]) for r in rows}
say(f"    items, images, word order and key identical ({len(nbq)} items in notebook, {len(rawq)} in raw file): {nbq == rawq}")
labels = sorted({r["parse_error"] for r in rows if r["parse_error"]})
say(f"    error labels in raw file: {labels}; all present in notebook: {all(l in src for l in labels)}")
nrep = re.search(r"N_REPEATS\s*=\s*(\d+)", src).group(1)
say(f"    notebook N_REPEATS: {nrep} (raw file: {len({r['repeat'] for r in rows})} repeats)")
scored = [r for r in rows if r["model_label"] not in drop]
bare = re.compile(r'^\s*\{\s*"choice"\s*:\s*"[^"]*"\s*\}\s*$')
fenced = re.compile(r'^\s*```(?:json)?\s*\{\s*"choice"\s*:\s*"[^"]*"\s*\}\s*```\s*$')
nb_ = sum(bool(bare.match(r["raw_response"])) for r in scored)
nf_ = sum(bool(fenced.match(r["raw_response"])) for r in scored)
valid = sum(nz(r["choice"]) in [nz(o) for o in r["options"].split(",")] for r in scored)
say(f"    scored requests: {len(scored)}; parsable (choice is one of the four words): {valid}")
say(f"    raw response a JSON object {{\"choice\": ...}}: {nb_ + nf_} ({nb_} bare, {nf_} in a code fence)")

say()
from datetime import datetime
import statistics
times = defaultdict(list)
for r in scored:
    times[(r["model_label"], r["question_id"], r["definitions_shown"])].append(datetime.fromisoformat(r["timestamp"]))
spans = sorted((max(v) - min(v)).total_seconds() for v in times.values())
qs_ = statistics.quantiles(spans, n=4)
say("R5  Time from the first to the fifth request for an item (model x item x condition cells)")
say(f"    cells: {len(spans)}; median {statistics.median(spans):.1f} s (quartiles {qs_[0]:.1f} to {qs_[2]:.1f} s)")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"\nWritten: {OUT}")
