#!/usr/bin/env python3
"""Extra statistics for the ToM4AI (AAAI-27) extended abstract, v11.

These analyses are NOT in the HSSC manuscript. They support three conclusions of v11:
  1. accuracy and consistency come apart (model scores are reproducible across runs,
     while item answers change, and accuracy does not predict answer change);
  2. the RMET's own item-selection rule fails for some items in model responses;
  3. errors are shared across models, more among related models.

Run from the project root (the folder that contains Results/ and ToM4AI_AAAI27/):
    python3 ToM4AI_AAAI27/tom4ai_extra_stats.py
Options:
    --project-root PATH   folder that contains Results/ (default: current folder or its parent)
    --output-dir PATH     default ToM4AI_AAAI27/outputs
    --models-csv PATH     default <output-dir>/tom4ai_models.csv (written by tom4ai_analyses.R)
Standard-library Python 3 only (no numpy/scipy needed).

Parts
  E1  Score-level reliability across the five runs (ICC) and accuracy vs answer change
      (Spearman rho with a bootstrap 95% CI). Uses outputs/tom4ai_models.csv.
  E2  Item-retention rule: bootstrap over models for the number of failing items.
      Needs Results/RMET_Results_20260912.csv (skipped if not found).
  E3  Shared wrong words by relationship between models: same family, same developer but
      different family, different developers; permutation tests that relabel the three
      wrong words within each model's item-condition cell (as in the HSSC analysis).
      Needs Results/RMET_Results_20260912.csv (skipped if not found).
All analyses are exploratory and not preregistered.
"""
import argparse, csv, math, os, random, re, statistics, sys
from collections import defaultdict
from itertools import combinations

SEED = 20261121
B_BOOT = 20000      # bootstrap resamples (E1)
B_BOOT_ITEMS = 2000  # bootstrap resamples (E2)
B_PERM = 2000       # permutations (E3), as in the HSSC shared-wrong-word test
MAX_API_FAIL = 0.50

# ---------------------------------------------------------------- helpers
def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x); i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r

def pearson(x, y):
    mx, my = statistics.fmean(x), statistics.fmean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return float('nan') if sx == 0 or sy == 0 else sxy / (sx * sy)

def spearman(x, y):
    return pearson(ranks(x), ranks(y))

def pct_interval(vals, lo=2.5, hi=97.5):
    v = sorted(a for a in vals if not math.isnan(a))
    def q(p):
        k = (len(v) - 1) * p / 100; f = math.floor(k); c = math.ceil(k)
        return v[f] if f == c else v[f] + (v[c] - v[f]) * (k - f)
    return q(lo), q(hi)

def fmt_p(p):
    return f"{p:.1e}" if p < .001 else f"{p:.3f}".lstrip("0")

def icc(mat):
    """Two-way ICCs for an n x k matrix (rows = models, columns = runs)."""
    n, k = len(mat), len(mat[0])
    g = statistics.fmean(v for r in mat for v in r)
    rm = [statistics.fmean(r) for r in mat]
    cm = [statistics.fmean(mat[i][j] for i in range(n)) for j in range(k)]
    ssr = k * sum((m - g) ** 2 for m in rm)
    ssc = n * sum((m - g) ** 2 for m in cm)
    sst = sum((v - g) ** 2 for r in mat for v in r)
    sse = sst - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    icc31 = (msr - mse) / (msr + (k - 1) * mse)
    icc21 = (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)
    icc3k = (msr - mse) / msr
    return icc21, icc31, icc3k

# ---------------------------------------------------------------- paths
ap = argparse.ArgumentParser()
ap.add_argument("--project-root"); ap.add_argument("--output-dir"); ap.add_argument("--models-csv")
args = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
cands = [args.project_root, os.getcwd(), os.path.dirname(os.getcwd()), os.path.dirname(here)]
root = next((c for c in cands if c and os.path.isdir(os.path.join(c, "ToM4AI_AAAI27"))), os.path.dirname(here))
out = args.output_dir or os.path.join(root, "ToM4AI_AAAI27", "outputs")
os.makedirs(out, exist_ok=True)
models_csv = args.models_csv or os.path.join(out, "tom4ai_models.csv")
raw_path = os.path.join(args.project_root or root, "Results", "RMET_Results_20260912.csv")

lines = ["Extra statistics for the ToM4AI extended abstract, v11 (not in the HSSC manuscript)",
         f"Seed {SEED}; bootstrap {B_BOOT} (E1), {B_BOOT_ITEMS} (E2); permutations {B_PERM} (E3)", ""]
def say(s=""):
    lines.append(s); print(s)

# ---------------------------------------------------------------- E1
with open(models_csv, newline="", encoding="utf-8-sig") as f:
    mods = list(csv.DictReader(f))
runs = [[float(m[f"accuracy_run{j}"]) for j in range(1, 6)] for m in mods]
acc = [float(m["accuracy_pct"]) for m in mods]
chg = [float(m["changed_pct"]) for m in mods]
dis = [float(m["disagree_pct"]) for m in mods]
n = len(mods)
i21, i31, i3k = icc(runs)
rng = random.Random(SEED)
boot21, boot31, bootrho = [], [], []
for _ in range(B_BOOT):
    idx = [rng.randrange(n) for _ in range(n)]
    sub = [runs[i] for i in idx]
    a, b, _c = icc(sub); boot21.append(a); boot31.append(b)
    bootrho.append(spearman([acc[i] for i in idx], [chg[i] for i in idx]))
lo21, hi21 = pct_interval(boot21); lo31, hi31 = pct_interval(boot31)
rho = spearman(acc, chg); rlo, rhi = pct_interval(bootrho)
rho_d = spearman(acc, dis)
within_sd = statistics.fmean(statistics.stdev(r) for r in runs)
between_sd = statistics.stdev(acc)
say(f"E1  Model scores across the five runs ({n} models): ICC(2,1) absolute agreement = {i21:.3f} "
    f"(bootstrap 95% CI {lo21:.3f} to {hi21:.3f}); ICC(3,1) consistency = {i31:.3f} ({lo31:.3f} to {hi31:.3f}); "
    f"ICC(3,5) for the mean of five runs = {i3k:.3f}.")
say(f"    Mean SD of a model's accuracy across runs = {within_sd:.2f} points, against an SD of {between_sd:.2f} "
    f"points between models (≈ {within_sd*36/100:.2f} vs {between_sd*36/100:.2f} items).")
say(f"    Accuracy vs answer change: Spearman rho = {rho:.3f} (bootstrap 95% CI {rlo:.2f} to {rhi:.2f}); "
    f"accuracy vs two-request disagreement: rho = {rho_d:.3f}.")
band = [(m["model"], float(m["accuracy_pct"]), float(m["changed_pct"])) for m in mods
        if abs(float(m["accuracy_pct"]) - 100 * 26.2 / 36) <= 100 / 36]
say(f"    Models within one item of the adult mean: {len(band)}; their answer change ranged "
    f"{min(c for _, _, c in band):.1f}% to {max(c for _, _, c in band):.1f}%.")
with open(os.path.join(out, "tom4ai_extra_E1_models.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["model", "accuracy_pct", "changed_pct", "run_sd_points"])
    for m, r in zip(mods, runs):
        w.writerow([m["model"], m["accuracy_pct"], m["changed_pct"], f"{statistics.stdev(r):.3f}"])
say()

# ---------------------------------------------------------------- raw data (E2, E3)
if not os.path.exists(raw_path):
    say("E2/E3 skipped: raw file not found at <project root>/Results/RMET_Results_20260912.csv.")
else:
    import hashlib
    md5 = hashlib.md5(open(raw_path, "rb").read()).hexdigest()
    say(f"Raw file: <project root>/Results/RMET_Results_20260912.csv (md5 {md5})")
    with open(raw_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    nz = lambda s: (s or "").strip().lower()
    fails = defaultdict(lambda: [0, 0])
    for r in rows:
        fails[r["model_label"]][0] += (nz(r.get("parse_error")) == "api_error")
        fails[r["model_label"]][1] += 1
    drop = {m for m, (a, t) in fails.items() if a / t > MAX_API_FAIL}
    data = [r for r in rows if r["model_label"] not in drop and nz(r["choice"]) not in ("", "na", "nan")]
    for r in data:
        r["_c"] = nz(r["choice"]); r["_t"] = nz(r["correct_answer"])
        r["_cond"] = "with" if nz(r["definitions_shown"]) == "true" else "without"
        short = re.sub(r"^(azure|databricks)-", "", r["model_label"])
        r["_dev"] = ("OpenAI" if short.startswith("gpt") else "Anthropic" if short.startswith("claude")
                     else "Google" if short.startswith("gemma") else "Meta")
        fam = re.match(r"(claude-(fable|opus|sonnet|haiku)|gpt-4|gpt-5|gemma|llama)", short)
        r["_fam"] = fam.group(1) if fam else short
    models = sorted({r["model_label"] for r in data})
    items = sorted({r["question_id"] for r in data}, key=lambda s: int(re.sub(r"\D", "", s) or 0))
    say(f"Models after exclusions: {len(models)} (excluded: {', '.join(sorted(drop)) or 'none'}); scored answers: {len(data)}")
    opts = {}
    for r in data:
        opts.setdefault(r["question_id"], [nz(o) for o in r["options"].split(",")])
    target = {r["question_id"]: r["_t"] for r in data}
    foils = {it: [o for o in opts[it] if o != target[it]] for it in items}
    dev = {r["model_label"]: r["_dev"] for r in data}; fam = {r["model_label"]: r["_fam"] for r in data}

    # ---- E2 item-retention rule, bootstrap over models
    # response proportions per model-condition cell, averaged with equal weight (as in the paper)
    cnt = defaultdict(lambda: defaultdict(int))  # (model, item, cond) -> option -> count
    for r in data:
        cnt[(r["model_label"], r["question_id"], r["_cond"])][r["_c"]] += 1
    prop = {}
    for k, d_ in cnt.items():
        t_ = sum(d_.values()); prop[k] = {o: c / t_ for o, c in d_.items()}
    conds = ("without", "with")
    def failing(model_list):
        nf = 0; flags = {}
        for it in items:
            cells = [prop[(m, it, c)] for m in model_list for c in conds if (m, it, c) in prop]
            share = lambda o: sum(pc.get(o, 0) for pc in cells) / len(cells)
            tshare = share(target[it]); fmax = max(share(o) for o in foils[it])
            flags[it] = tshare < .50 or fmax > .25; nf += flags[it]
        return nf, flags
    n_fail, flags = failing(models)
    say(f"E2  Items failing the retention rule with all models: {n_fail} (check: 11 expected).")
    rng = random.Random(SEED)
    bn = []; freq = defaultdict(int)
    for _ in range(B_BOOT_ITEMS):
        sample = [rng.choice(models) for _ in models]
        k, fl = failing(sample); bn.append(k)
        for it, v in fl.items():
            freq[it] += v
    lo, hi = pct_interval(bn)
    say(f"    Bootstrap over models ({B_BOOT_ITEMS} resamples): median {statistics.median(bn):.0f} failing items, "
        f"95% interval {lo:.0f} to {hi:.0f}.")
    say(f"    Items failing in at least 95% of resamples: {sum(freq[it] >= .95 * B_BOOT_ITEMS for it in items)}; "
        f"in at least 50%: {sum(freq[it] >= .50 * B_BOOT_ITEMS for it in items)}.")
    with open(os.path.join(out, "tom4ai_extra_E2_items.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["item", "fails_all_models", "share_of_bootstrap_resamples_failing"])
        for it in items:
            w.writerow([it, flags[it], f"{freq[it] / B_BOOT_ITEMS:.3f}"])

    # ---- E3 shared wrong words by relationship
    units = sorted({(r["question_id"], r["_cond"]) for r in data})
    q = {}  # (model, unit) -> [share of wrong answers on foil 0,1,2]
    tmp = defaultdict(lambda: defaultdict(int))
    for r in data:
        if r["_c"] != r["_t"]:
            tmp[(r["model_label"], (r["question_id"], r["_cond"]))][r["_c"]] += 1
    for (m, u), d_ in tmp.items():
        tot = sum(d_.values()); fl = foils[u[0]]
        q[(m, u)] = [d_.get(o, 0) / tot for o in fl]
    def rel(a, b):
        if dev[a] != dev[b]:
            return "different developer"
        return "same family" if fam[a] == fam[b] else "same developer, other family"
    pairs = [(a, b, rel(a, b)) for a, b in combinations(models, 2)]
    def stat(qq):
        num = defaultdict(float); den = defaultdict(int)
        for u in units:
            for a, b, c in pairs:
                qa = qq.get((a, u)); qb = qq.get((b, u))
                if qa is None or qb is None:
                    continue
                s = qa[0] * qb[0] + qa[1] * qb[1] + qa[2] * qb[2]
                num[c] += s; den[c] += 1; num["all"] += s; den["all"] += 1
                if c != "different developer":
                    num["same developer"] += s; den["same developer"] += 1
        return {c: num[c] / den[c] for c in den}, dict(den)
    obs, den = stat(q)
    say(f"E3  P(same wrong word | both models erred): all pairs {obs['all']:.3f} (check: .58 expected); "
        f"same developer {obs['same developer']:.3f} (.67); different developers {obs['different developer']:.3f} (.52).")
    for c in ("same family", "same developer, other family", "different developer"):
        if c in obs:
            say(f"    {c}: {obs[c]:.3f} ({den[c]} model-pair x item-condition combinations)")
    rng = random.Random(SEED)
    perms = [p for p in __import__("itertools").permutations(range(3))]
    keys = list(q.keys())
    ge_fam = ge_dev = 0
    d_fam = obs.get("same family", float("nan")) - obs.get("same developer, other family", float("nan"))
    d_dev = obs.get("same developer, other family", float("nan")) - obs["different developer"]
    for _ in range(B_PERM):
        qp = {}
        for k in keys:
            p = perms[rng.randrange(6)]; v = q[k]
            qp[k] = [v[p[0]], v[p[1]], v[p[2]]]
        s, _d = stat(qp)
        if s.get("same family", 0) - s.get("same developer, other family", 0) >= d_fam - 1e-12:
            ge_fam += 1
        if s.get("same developer, other family", 0) - s["different developer"] >= d_dev - 1e-12:
            ge_dev += 1
    say(f"    Same family minus same developer/other family = {d_fam:.3f}, one-sided permutation P = {fmt_p((ge_fam + 1) / (B_PERM + 1))}.")
    say(f"    Same developer/other family minus different developers = {d_dev:.3f}, one-sided permutation P = {fmt_p((ge_dev + 1) / (B_PERM + 1))}.")
    say(f"    Families: {', '.join(sorted(set(fam.values())))}")

with open(os.path.join(out, "tom4ai_extra_stats_results.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"\nWritten: {os.path.join(out, 'tom4ai_extra_stats_results.txt')}")
