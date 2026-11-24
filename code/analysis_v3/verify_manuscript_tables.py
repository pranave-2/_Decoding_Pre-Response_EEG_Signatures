"""Check that the table files of the submitted manuscript (tables/*.csv, written by the manuscript build) agree with the machine-readable results
(results/results_final_r2.json). Checks Table 2 (primary AUCs, permutation p, Holm p) and Table 4 (permutation p / Holm p for the primary, residualized and
incremental analyses) and recomputes the Holm adjustment from the raw permutation p-values. Usage: python code/analysis_v3/verify_manuscript_tables.py"""
import csv, glob, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
R = json.load(open(os.path.join(ROOT, "results", "results_final_r2.json")))["a2_primary"]
TG = ("choice", "accuracy", "confidence")
def table(prefix):
    f = sorted(glob.glob(os.path.join(ROOT, "tables", prefix + "*.csv")))[0]
    return {r[0]: r[1:] for r in list(csv.reader(open(f, encoding="utf-8")))[1:]}
def holm(p):
    o = sorted(range(len(p)), key=lambda i: p[i]); adj = [0.0] * len(p); run = 0.0
    for k, i in enumerate(o): run = max(run, min(1.0, (len(p) - k) * p[i])); adj[i] = run
    return adj
bad = 0
def chk(name, got, want):
    global bad
    ok = got == want
    if not ok: bad += 1
    print(("ok   " if ok else "FAIL ") + f"{name}: table {got} vs results {want}")
t2, t4 = table("table_02"), table("table_04")
for j, t in enumerate(TG):
    u = R[t]["uncorrected"]
    chk(f"T2 mean AUC {t}", t2["LOSO mean (SD)"][j].split()[0], f"{u['mean']:.3f}")
    chk(f"T2 permutation p {t}", t2["Permutation p"][j], f"{u['perm']['p_mean']:.3f}")
    chk(f"T2 Holm p {t}", t2["Holm-adjusted p"][j], f"{u['perm']['p_holm_3targets']:.3f}")
rows = {"Uncorrected": lambda t: R[t]["uncorrected"]["perm"]["p_mean"], "Residualized, linear": lambda t: R[t]["resid_linear"]["perm"]["p_mean"],
        "Residualized, spline": lambda t: R[t]["resid_flex"]["perm"]["p_mean"], "Increment over RT": lambda t: R[t]["increment_eeg_over_rt"]["p_perm_rt_stratified"]}
for name, f in rows.items():
    p = [f(t) for t in TG]; h = holm(p)
    for j, t in enumerate(TG): chk(f"T4 '{name}' {t} (p / Holm p)", t4[name][j], f"{p[j]:.3f} / {h[j]:.3f}")

# ---- recompute from the stored participant-level predictions and null distributions (independent of results_final_r2.json) -------------------------------
import numpy as np, pandas as pd
from scipy.stats import rankdata
def auc(y, s):
    r = rankdata(s); n1 = int(y.sum()); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
D = pd.read_csv(os.path.join(ROOT, "predictions", "participant_level_predictions_primary.csv"))
N = pd.read_csv(os.path.join(ROOT, "permutation", "primary_null_distributions.csv"))
lab = {"choice": (D["choice_right"], np.ones(len(D), bool)), "accuracy": (D["accuracy"], np.ones(len(D), bool)),
       "confidence": ((D["confidence"] >= 7).astype(int), ((D["confidence"] <= 3) | (D["confidence"] >= 7)).values)}
def part_auc(t, col):
    y, m = lab[t]; out = []
    for pid, g in D[m].groupby("participant"):
        yy = y[g.index].values
        if 0 < yy.sum() < len(yy): out.append(auc(yy, g[col].values))
    return np.mean(out)
for j, t in enumerate(TG):
    a = part_auc(t, f"{t}_raw"); null = N[f"{t}_perm_null_means"].values
    chk(f"predictions -> T2 mean AUC {t}", f"{a:.3f}", t2["LOSO mean (SD)"][j].split()[0])
    chk(f"null distribution -> T2 permutation p {t}", f"{(1 + (null >= a - 1e-12).sum()) / (1 + len(null)):.3f}", t2["Permutation p"][j])
    chk(f"null distribution -> T2 95th percentile {t}", f"{np.percentile(null, 95):.3f}", t2["Null 95th percentile"][j])
t3 = table("table_03")
print("Table 3 rows:", list(t3))
inc = {t: (part_auc(t, f"{t}_rt_only_flex"), part_auc(t, f"{t}_eeg_plus_rt")) for t in TG}
for t in TG: print(f"increment from predictions {t}: RT only {inc[t][0]:.3f}, EEG+RT {inc[t][1]:.3f}, difference {inc[t][1] - inc[t][0]:+.3f}")
chk("predictions -> choice RT only (manuscript 0.505)", f"{inc['choice'][0]:.3f}", "0.505"); chk("predictions -> choice EEG+RT (manuscript 0.524)", f"{inc['choice'][1]:.3f}", "0.524")
print("problems:", bad); sys.exit(1 if bad else 0)
