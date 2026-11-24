"""N2 (R2): reconcile the RT-tercile accuracy result of the first submitted manuscript (AUC 0.517, one-sided t-test p = 0.030) with the R1 value (0.515).
Three definitions are crossed: normalization batch (all valid trials = first manuscript | retained trials = canonical) x tercile rule (quantile cut points on the analysed trials = first manuscript | within-participant rank thirds = R1)
x inference (one-sided t-test on participant AUCs | permutation of labels within participant x tercile with the whole LOSO re-fitted)."""
import sys, json, numpy as np
sys.path.insert(0, "v2"); from common2 import *
from scipy import stats
D = load(); keep = D["RT"] >= L0 + B0; sub = D["sub"][keep]; rt = D["RT"][keep]; lrt = np.log(rt); T = targets(D, keep)
Xcan = zscore_within(window_mean(D, rows=keep), sub); Xall = zscore_within(window_mean(D), D["sub"])[keep]
def terc_rank(sub):
    t = np.zeros(len(sub), int)
    for s in np.unique(sub):
        m = np.where(sub == s)[0]; t[m] = np.minimum((np.argsort(np.argsort(lrt[m])) * 3) // len(m), 2)
    return t
def terc_quant(sub, valid):
    t = np.full(len(sub), -1)
    for s in np.unique(sub[valid]):
        idx = np.where((sub == s) & valid)[0]; cuts = np.quantile(rt[idx], [1 / 3, 2 / 3]); t[idx] = np.digitize(rt[idx], cuts)
    return t
def strat_auc(sc, y, valid, terc):
    per = []
    for s in np.unique(sub[valid]):
        vals = []
        for q in range(3):
            m = np.where((sub == s) & valid & (terc == q))[0]
            if len(np.unique(y[m])) == 2 and min((y[m] == 0).sum(), (y[m] == 1).sum()) >= 5: vals.append(roc_auc_score(y[m], sc[m]))
        if vals: per.append(np.mean(vals))
    return per
R = {}
for tn in ("accuracy", "choice", "confidence"):
    y, valid = T[tn]; R[tn] = {}
    for nname, X in (("all_trials_batch(first manuscript)", Xall), ("retained_batch(canonical)", Xcan)):
        a, p, full = loso_auc(X, y, sub, valid)
        for tname, terc in (("quantile_cuts(first manuscript)", terc_quant(sub, valid)), ("rank_thirds(R1)", terc_rank(sub))):
            per = strat_auc(full, y, valid, terc); t = stats.ttest_1samp(per, 0.5)
            R[tn][f"{nname} | {tname}"] = dict(mean=float(np.mean(per)), n=len(per), p_t_onesided=float(t.pvalue / 2 if t.statistic > 0 else 1 - t.pvalue / 2), ci95=boot_mean_ci(per))
            print(tn, nname, tname, {k: round(v, 4) if isinstance(v, float) else v for k, v in R[tn][f"{nname} | {tname}"].items() if k != 'ci95'}, flush=True)
json.dump(R, open("v3/results/n2_tercile_reconcile.json", "w"), indent=1)
